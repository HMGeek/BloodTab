#pragma once
#ifdef _WIN32
#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <sddl.h>
#include <winhttp.h>
#endif
#include <cmath>
#include <fstream>
#include <iostream>
#include <thread>
#include <mutex>
#include <atomic>
#include <map>
#include <set>
#include <chrono>
#include <memory>
#include <algorithm>
#include <future>
#include "json.hpp"
#include "yyjson.h"

using namespace std;
using J = nlohmann::json;
using Clock = chrono::steady_clock;
constexpr size_t limitBytes = 32 * 1024 * 1024;
#ifdef _WIN32
using Http = unique_ptr<void, decltype(&WinHttpCloseHandle)>;

// 将 WinHTTP 错误转成可读的工具失败。
static Http checked(HINTERNET h) {
    if (!h) throw runtime_error("WinHTTP " + to_string(GetLastError()));
    return Http(h, WinHttpCloseHandle);
}

#endif

// 仅允许本地调试端口。
static int portOf(string s) {
    if (s.empty() || s.size()>5 || s.find_first_not_of("0123456789")!=string::npos)
        throw runtime_error("Invalid BLOODTAB_PORT");
    int p=stoi(s);
    if (p<1 || p>65535) throw runtime_error("Invalid port");
    return p;
}

#ifdef _WIN32
// 仅查找显式选择的浏览器默认配置，不启动浏览器，也不读取其他用户的数据。
static wstring activeFile(){
    if(auto p=_wgetenv(L"BLOODTAB_ACTIVE_PORT")){
        if(!*p) throw runtime_error("Empty BLOODTAB_ACTIVE_PORT");
        return p;
    }
    auto b=_wgetenv(L"BLOODTAB_BROWSER");
    if(!b || _wgetenv(L"BLOODTAB_PORT")) return {};
    auto local=_wgetenv(L"LOCALAPPDATA");
    if(!local || !*local) throw runtime_error("LOCALAPPDATA unavailable");
    wstring root=local, chrome=root+L"\\Google\\Chrome\\User Data\\DevToolsActivePort",
            edge=root+L"\\Microsoft\\Edge\\User Data\\DevToolsActivePort";
    if(!_wcsicmp(b,L"chrome")) return chrome;
    if(!_wcsicmp(b,L"edge")) return edge;
    if(_wcsicmp(b,L"auto")) throw runtime_error("Expected BLOODTAB_BROWSER=chrome, edge or auto");
    bool hasChrome=GetFileAttributesW(chrome.c_str())!=INVALID_FILE_ATTRIBUTES;
    bool hasEdge=GetFileAttributesW(edge.c_str())!=INVALID_FILE_ATTRIBUTES;
    if(hasChrome && hasEdge) throw runtime_error("Multiple debug profiles; set BLOODTAB_BROWSER=chrome or edge");
    if(!hasChrome && !hasEdge) throw runtime_error("No DevToolsActivePort; enable remote debugging or set BLOODTAB_PORT");
    return hasChrome?chrome:edge;
}

using BrowserChannel=shared_ptr<void>;
#else
#include "mac_transport.hpp"
#endif

struct Chrome {
#ifdef _WIN32
    Http http{nullptr,WinHttpCloseHandle}, conn{nullptr,WinHttpCloseHandle};
#endif
    BrowserChannel ws;
    mutex lock;
    uint64_t seq=0;
    map<uint64_t,promise<string>> pending;

#ifdef _WIN32
    // 查询专用 Chrome 的浏览器级端点，或连接用户指定的授权端点。
    void connectLocal() {
        string path, port;
        auto file=activeFile();
        if(!file.empty()){
            ifstream in(file.c_str());
            getline(in,port);
            getline(in,path);
            if(path.empty()) throw runtime_error("DevToolsActivePort unavailable; check the browser profile and remote debugging");
        } else port=getenv("BLOODTAB_PORT")?getenv("BLOODTAB_PORT"):"9222";
        http=checked(WinHttpOpen(L"BloodTab/0.1",WINHTTP_ACCESS_TYPE_NO_PROXY,nullptr,nullptr,0));
        WinHttpSetTimeouts(http.get(),3000,3000,5000,30000);
        conn=checked(WinHttpConnect(http.get(),L"127.0.0.1",portOf(port),0));
        if(path.empty()){
            auto r=request(L"/json/version",false);
            string body;
            char buf[4096]; DWORD n=0;
            while(WinHttpReadData(r.get(),buf,sizeof buf,&n) && n && body.size()<65536) body.append(buf,n);
            string url=J::parse(body).at("webSocketDebuggerUrl");
            auto start=url.find("/devtools/browser/");
            if(start==string::npos) throw runtime_error("Invalid browser endpoint");
            path=url.substr(start);
        }
        const string prefix="/devtools/browser/";
        if(path.rfind(prefix,0)!=0 || path.size()==prefix.size() ||
           path.find_first_not_of("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_",prefix.size())!=string::npos)
            throw runtime_error("Invalid browser endpoint");
        auto r=request(wstring(path.begin(),path.end()),true);
        auto channel=shared_ptr<void>(checked(WinHttpWebSocketCompleteUpgrade(r.get(),0)));
        thread(&Chrome::receive,this,channel).detach();
        ws=move(channel);
    }

    // 禁用重定向，避免本地地址被重定向至外部主机。
    Http request(wstring path,bool upgrade) {
        auto r=checked(WinHttpOpenRequest(conn.get(),L"GET",path.c_str(),nullptr,nullptr,nullptr,0));
        DWORD policy=WINHTTP_OPTION_REDIRECT_POLICY_NEVER;
        if(!WinHttpSetOption(r.get(),WINHTTP_OPTION_REDIRECT_POLICY,&policy,sizeof policy) ||
           (upgrade && !WinHttpSetOption(r.get(),WINHTTP_OPTION_UPGRADE_TO_WEB_SOCKET,nullptr,0)) ||
           !WinHttpSendRequest(r.get(),nullptr,0,nullptr,0,0,0) || !WinHttpReceiveResponse(r.get(),nullptr))
            throw runtime_error("Chrome connection failed: "+to_string(GetLastError()));
        return r;
    }

#else
    // macOS 使用系统 WebSocket，保留相同的请求分发和连接隔离规则。
    void connectLocal(){
        auto channel=make_shared<MacChannel>();
        thread(&Chrome::receive,this,channel).detach();
        ws=move(channel);
    }
#endif

    // 当前通道断开时通知所有等待方，禁止自动重放任何操作。
    void disconnect(exception_ptr error){
        ws.reset();
        for(auto& entry:pending) entry.second.set_exception(error);
        pending.clear();
    }

    // 一个通道仅有一个接收者，按请求号归还响应，忽略事件和已超时的回包。
    void receive(BrowserChannel channel){
        try{
            for(;;){
#ifdef _WIN32
                string data;
                WINHTTP_WEB_SOCKET_BUFFER_TYPE type;
                do{
                    char buf[32768]; DWORD n=0;
                    if(WinHttpWebSocketReceive(channel.get(),buf,sizeof buf,&n,&type) ||
                       type==WINHTTP_WEB_SOCKET_CLOSE_BUFFER_TYPE || data.size()+n>limitBytes)
                        throw runtime_error("Browser disconnected or oversized response");
                    data.append(buf,n);
                }while(type==WINHTTP_WEB_SOCKET_UTF8_FRAGMENT_BUFFER_TYPE);
#else
                string data=channel->readMessage();
#endif
                uint64_t id=0;
                if(data.rfind("{\"id\":",0)==0) id=stoull(data.substr(6,20));
                else if(data.rfind("{\"method\":",0)!=0) id=J::parse(data).value("id",uint64_t{});
                if(!id) continue;
                lock_guard<mutex> guard(lock);
                if(channel!=ws) return;
                auto it=pending.find(id);
                if(it==pending.end()) continue;
                it->second.set_value(move(data));
                pending.erase(it);
            }
        }catch(...){
            lock_guard<mutex> guard(lock);
            if(channel==ws) disconnect(current_exception());
        }
    }

    // 只在发包时持锁，某个页面迟迟不响应时，其他客户端仍可操作。
    string exchangeMessage(string method,J args,string sid){
        unique_lock<mutex> guard(lock);
        if(!ws) connectLocal();
        uint64_t id=++seq;
        J msg={{"id",id},{"method",method},{"params",move(args)}};
        if(!sid.empty()) msg["sessionId"]=sid;
        auto body=msg.dump();
        auto response=pending[id].get_future();
#ifdef _WIN32
        if(WinHttpWebSocketSend(ws.get(),WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE,body.data(),DWORD(body.size()))){
#else
        if(!ws->sendMessage(body)){
#endif
            disconnect(make_exception_ptr(runtime_error("Browser send failed")));
        }
        guard.unlock();
        int seconds=method=="Page.captureScreenshot"?8:30;
        if(response.wait_for(chrono::seconds(seconds))==future_status::timeout){
            guard.lock();
            if(pending.erase(id)) throw runtime_error("Browser response timeout: "+method);
        }
        return response.get();
    }
    // 解析普通命令的响应，大型 AX 结果使用专用的只读解析路径。
    J call(string method,J args=J::object(),string sid=""){
        auto reply=J::parse(exchangeMessage(method,args,sid));
        if(reply.contains("error")) throw runtime_error(reply.at("error").dump());
        return reply.at("result");
    }
};
