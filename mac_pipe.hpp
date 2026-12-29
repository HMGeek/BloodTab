#pragma once
#include <crt_externs.h>
#include <mach-o/dyld.h>
#include <sys/file.h>
#include <limits.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <spawn.h>
#include <poll.h>
#include <unistd.h>
#include <signal.h>
#include <cerrno>
#include <cstring>

static constexpr int INVALID_HANDLE_VALUE=-1;
static int client=-1;
static sockaddr_un endpoint{};
static atomic<int> active{0};

// 仅接受当前用户的本地连接。
static bool sameUser(int fd){
    uid_t user;
    gid_t group;
    return getpeereid(fd,&user,&group)==0 && user==geteuid();
}

// 套接字可能发生短读或短写，信号中断时继续原有帧。
static bool transfer(int fd,char* data,size_t left,bool writing){
    while(left){
        ssize_t count=writing?send(fd,data,left,0):recv(fd,data,left,0);
        if(count<0 && errno==EINTR) continue;
        if(count<=0) return false;
        data+=count;
        left-=size_t(count);
    }
    return true;
}

// 与 Windows 保持一致的长度前缀和消息大小上限。
static bool frame(int fd,string& msg,bool writing){
    if(writing && msg.size()>limitBytes) return false;
    uint32_t n=writing?uint32_t(msg.size()):0;
    if(!transfer(fd,reinterpret_cast<char*>(&n),sizeof n,writing)||!n||n>limitBytes) return false;
    if(!writing) msg.resize(n);
    return transfer(fd,msg.data(),n,writing);
}

// 每个客户端有独立的标签租约，所有客户端复用浏览器连接。
static void serve(int fd){
    {
        Agent agent{chrome};
        string msg;
        while(frame(fd,msg,false)){
            @autoreleasepool {
                try{msg=agent.run(J::parse(msg)).dump();}
                catch(const exception& e){msg=answer(e.what(),true).dump(-1,' ',false,J::error_handler_t::replace);}
            }
            if(!frame(fd,msg,true)) break;
        }
    }
    close(fd);
    --active;
}

// 通过文件锁选出唯一代理，回收上一次退出遗留的套接字。
static void daemonMain(){
    string lockPath=string(endpoint.sun_path)+".lock";
    int lockFd=open(lockPath.c_str(),O_CREAT|O_RDWR|O_NOFOLLOW,0600);
    if(lockFd<0 || flock(lockFd,LOCK_EX|LOCK_NB)!=0) _exit(1);
    int listener=socket(AF_UNIX,SOCK_STREAM,0);
    if(listener<0) _exit(1);
    struct stat info{};
    if(lstat(endpoint.sun_path,&info)==0 && S_ISSOCK(info.st_mode) && info.st_uid==geteuid())
        unlink(endpoint.sun_path);
    if(::bind(listener,(sockaddr*)&endpoint,sizeof endpoint)<0 || listen(listener,64)<0) _exit(1);
    auto last=Clock::now();
    for(;;){
        pollfd event{listener,POLLIN,0};
        int ready=poll(&event,1,500);
        if(ready<0 && errno!=EINTR) break;
        if(ready>0 && (event.revents&POLLIN)){
            int fd=accept(listener,nullptr,nullptr);
            if(fd<0) continue;
            if(!sameUser(fd) || active>=64){close(fd);continue;}
            ++active;
            thread(serve,fd).detach();
        }
        if(active || ready>0) last=Clock::now();
        else if(Clock::now()-last>chrono::seconds(10)) break;
    }
    close(listener);
    unlink(endpoint.sun_path);
    _exit(0);
}

// 使用本进程的完整路径启动代理，避免代理继承 MCP 标准输入输出。
static void spawnDaemon(){
    char exe[PATH_MAX];
    uint32_t len=sizeof exe;
    if(_NSGetExecutablePath(exe,&len)) throw runtime_error("Executable path too long");
    char role[]="daemon";
    char* args[]={exe,role,nullptr};
    posix_spawn_file_actions_t actions;
    if(posix_spawn_file_actions_init(&actions)) throw runtime_error("Cannot set daemon stdio");
    pid_t pid;
    int status=posix_spawn_file_actions_addopen(&actions,0,"/dev/null",O_RDONLY,0) ||
               posix_spawn_file_actions_addopen(&actions,1,"/dev/null",O_WRONLY,0) ||
               posix_spawn_file_actions_addopen(&actions,2,"/dev/null",O_WRONLY,0) ||
               posix_spawn(&pid,exe,&actions,nullptr,args,*_NSGetEnviron());
    posix_spawn_file_actions_destroy(&actions);
    if(status) throw runtime_error("Cannot start daemon");
}

// 只在代理未启动或旧套接字失效时启动新实例。
static int openPipe(){
    for(int i=0;i<200;i++){
        int fd=socket(AF_UNIX,SOCK_STREAM,0);
        if(fd<0) throw runtime_error("Cannot create local socket");
        if(connect(fd,(sockaddr*)&endpoint,sizeof endpoint)==0){
            if(sameUser(fd)) return fd;
            close(fd);throw runtime_error("Socket user mismatch");
        }
        int code=errno;
        close(fd);
        if(code!=ENOENT && code!=ECONNREFUSED && code!=EINTR)
            throw runtime_error("Cannot connect local socket");
        if(i==0) spawnDaemon();
        this_thread::sleep_for(chrono::milliseconds(15));
    }
    throw runtime_error("Local socket timeout");
}

// 同 UID、连接配置、版本与分组才能复用代理。
extern "C" int bt_init(){
    signal(SIGPIPE,SIG_IGN);
    signal(SIGCHLD,SIG_IGN);
    string key;
    for(auto name:{"BLOODTAB_ACTIVE_PORT","BLOODTAB_PORT","BLOODTAB_BROWSER","BLOODTAB_GROUP","HOME"}){
        auto p=getenv(name);
        key+=p?to_string(strlen(p))+":"+p:"-";
    }
    string dir="/tmp/bloodtab-"+to_string(geteuid());
    struct stat st{};
    if((mkdir(dir.c_str(),0700)!=0 && errno!=EEXIST) || lstat(dir.c_str(),&st)!=0 ||
       !S_ISDIR(st.st_mode) || st.st_uid!=geteuid() || (st.st_mode&077)!=0){
        cerr<<"Unsafe local socket directory"<<endl;
        return 1;
    }
    string path=dir+"/v0.2-"+to_string(hash<string>{}(key))+".sock";
    if(path.size()>=sizeof endpoint.sun_path) return 1;
    endpoint.sun_len=sizeof endpoint;
    endpoint.sun_family=AF_UNIX;
    memcpy(endpoint.sun_path,path.c_str(),path.size()+1);
    if(*_NSGetArgc()>1 && string((*_NSGetArgv())[1])=="daemon") daemonMain();
    return 0;
}

// 下次新请求再建立连接。
static void closeClient(){close(client);client=-1;}
