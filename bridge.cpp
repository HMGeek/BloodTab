#include "chrome.hpp"
#ifdef _WIN32
#include <sddl.h>
#endif

#include "agent.hpp"

static string buffer;
static Chrome chrome;
#ifdef _WIN32
static wstring endpoint;
static HANDLE client=INVALID_HANDLE_VALUE;
static atomic<int> active{0};
static atomic<ULONGLONG> lastUse{0};

// 读取进程令牌中的用户 SID，用于管道权限与对端校验。
static wstring userSid(HANDLE process){
    HANDLE tok;
    if(!OpenProcessToken(process,TOKEN_QUERY,&tok)) throw runtime_error("Cannot read token");
    DWORD n=0;
    GetTokenInformation(tok,TokenUser,nullptr,0,&n);
    vector<char> data(n);
    BOOL ok=GetTokenInformation(tok,TokenUser,data.data(),n,&n);
    CloseHandle(tok);
    LPWSTR ptr=nullptr;
    if(!ok || !ConvertSidToStringSidW(reinterpret_cast<TOKEN_USER*>(data.data())->User.Sid,&ptr))
        throw runtime_error("Cannot read SID");
    wstring result(ptr); LocalFree(ptr); return result;
}

// 双端只接受同一用户的本地进程。
static bool sameUser(HANDLE pipe,bool server) {
    ULONG pid=0;
    if(!(server?GetNamedPipeClientProcessId(pipe,&pid):GetNamedPipeServerProcessId(pipe,&pid))) return false;
    HANDLE peer=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION,FALSE,pid);
    if(!peer) return false;
    bool ok=false;
    try {ok=userSid(peer)==userSid(GetCurrentProcess());} catch(const exception& e){cerr<<e.what()<<endl;}
    CloseHandle(peer);
    return ok;
}

// 处理管道短读和短写。
static bool transfer(HANDLE pipe,void* buf,DWORD n,bool write){
    auto p=static_cast<char*>(buf);
    while(n){
        DWORD got=0;
        if(!(write?WriteFile(pipe,p,n,&got,nullptr):ReadFile(pipe,p,n,&got,nullptr)) || !got) return false;
        p+=got; n-=got;
    }
    return true;
}

// 每帧由四字节长度和一段 JSON 组成。
static bool frame(HANDLE pipe,string& s,bool write){
    DWORD n=write?DWORD(s.size()):0;
    if(!transfer(pipe,&n,sizeof n,write)||!n||n>limitBytes) return false;
    if(!write) s.resize(n);
    return transfer(pipe,s.data(),n,write);
}

// 每条管道只持有自己的页面租约。
static void serve(HANDLE pipe){
    if(sameUser(pipe,true)){
        Agent a{chrome};
        string msg;
        while(frame(pipe,msg,false)){
            try {msg=a.run(J::parse(msg)).dump();}
            catch(const exception& e){msg=answer(e.what(),true).dump(-1,' ',false,J::error_handler_t::replace);}
            if(!frame(pipe,msg,true)) break;
        }
    }
    DisconnectNamedPipe(pipe); CloseHandle(pipe);
    lastUse=GetTickCount64(); --active;
}

// 闲置后自动退出，避免后台长期占用调试连接。
static void idle(){
    for(;;){
        Sleep(500);
        if(active==0 && GetTickCount64()-lastUse>10000) ExitProcess(0);
    }
}

// 首个管道实例独占名称，拒绝远程访问。
static void daemonMain(wstring sid){
    PSECURITY_DESCRIPTOR sd=nullptr;
    wstring dacl=L"D:P(A;;GA;;;"+sid+L")";
    if(!ConvertStringSecurityDescriptorToSecurityDescriptorW(dacl.c_str(),SDDL_REVISION_1,&sd,nullptr))
        throw runtime_error("Cannot secure named pipe");
    SECURITY_ATTRIBUTES sa={sizeof(sa),sd,FALSE};
    lastUse=GetTickCount64();
    thread(idle).detach();
    DWORD first=FILE_FLAG_FIRST_PIPE_INSTANCE;
    for(;;){
        auto h=CreateNamedPipeW(endpoint.c_str(),PIPE_ACCESS_DUPLEX|first,PIPE_TYPE_BYTE|PIPE_REJECT_REMOTE_CLIENTS,
                                 64,65536,65536,0,&sa);
        if(h==INVALID_HANDLE_VALUE) {
            if(first) return;
            Sleep(50); continue;
        }
        first=0;
        if(ConnectNamedPipe(h,nullptr)||GetLastError()==ERROR_PIPE_CONNECTED){
            ++active; thread(serve,h).detach();
        } else CloseHandle(h);
    }
}

// 默认使用同一可执行文件启动短寿命代理，也允许手动运行 daemon。
static HANDLE openPipe(){
    for(int i=0;i<150;i++){
        auto h=CreateFileW(endpoint.c_str(),GENERIC_READ|GENERIC_WRITE,0,nullptr,OPEN_EXISTING,
                           SECURITY_SQOS_PRESENT|SECURITY_IDENTIFICATION,nullptr);
        if(h!=INVALID_HANDLE_VALUE){
            if(sameUser(h,false)) return h;
            CloseHandle(h); throw runtime_error("Pipe user mismatch");
        }
        if(i==0 && GetLastError()==ERROR_FILE_NOT_FOUND){
            wchar_t exe[32768]={};
            GetModuleFileNameW(nullptr,exe,32768);
            wstring cmd=L"\""+wstring(exe)+L"\" daemon";
            STARTUPINFOW si={sizeof(si)}; PROCESS_INFORMATION pi{};
            if(!CreateProcessW(exe,cmd.data(),nullptr,nullptr,FALSE,CREATE_NO_WINDOW,nullptr,nullptr,&si,&pi))
                throw runtime_error("Cannot start daemon");
            CloseHandle(pi.hThread); CloseHandle(pi.hProcess);
        }
        Sleep(10);
    }
    throw runtime_error("Pipe timeout");
}

// 从进程参数和显式环境变量确定角色与连接范围。
extern "C" int bt_init(){
    try {
        auto sid=userSid(GetCurrentProcess());
        wstring key;
        for(auto name:{L"BLOODTAB_ACTIVE_PORT",L"BLOODTAB_PORT",L"BLOODTAB_BROWSER",L"BLOODTAB_GROUP",L"LOCALAPPDATA"}){
            auto p=_wgetenv(name);
            key+=p?to_wstring(wcslen(p))+L":"+p:L"-";
        }
        endpoint=L"\\\\.\\pipe\\BloodTab-v0.2-"+sid+L"-"+to_wstring(hash<wstring>{}(key));
        if(__argc>1 && string(__argv[1])=="daemon"){daemonMain(sid); return 1;}
        return 0;
    }catch(const exception& e){cerr<<e.what()<<endl;return 1;}
}

// 清除已中断的客户端句柄。
static void closeClient(){CloseHandle(client);client=INVALID_HANDLE_VALUE;}
#else
#include "mac_pipe.hpp"
#endif

// 按行读取 MCP 请求。
extern "C" size_t bt_read(){
    while(getline(cin,buffer)) if(!buffer.empty()) return buffer.size();
    return 0;
}

// 拷贝上一条完整消息至 Blood 所有的缓冲区。
extern "C" void bt_copy(char* dst,size_t n){
    if(n==buffer.size()) memcpy(dst,buffer.data(),n);
}

// 连接中断仅报告错误，下一次请求重新连接。
extern "C" size_t bt_call(const char* data,size_t n){
    try {
        if(client==INVALID_HANDLE_VALUE) client=openPipe();
        buffer.assign(data,n);
        if(!frame(client,buffer,true)||!frame(client,buffer,false)){
            closeClient();
            throw runtime_error("Daemon disconnected");
        }
    }catch(const exception& e){buffer=answer(e.what(),true).dump();}
    return buffer.size();
}

// 标准输出仅发送 JSON-RPC 帧。
extern "C" void bt_write(const char* s,size_t n){cout.write(s,n)<<endl;}
