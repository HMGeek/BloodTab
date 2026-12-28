#pragma once
#define NOMINMAX
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <sddl.h>
#include <winhttp.h>
#include <fstream>
#include <iostream>
#include <thread>
#include <mutex>
#include <atomic>
#include <map>
#include <set>
#include <chrono>
#include <memory>
#include "json.hpp"
#include "yyjson.h"

using namespace std;
using J = nlohmann::json;
using Clock = chrono::steady_clock;
constexpr size_t limitBytes = 32 * 1024 * 1024;
using Http = unique_ptr<void, decltype(&WinHttpCloseHandle)>;

// 将 WinHTTP 错误转成可读的工具失败。
static Http checked(HINTERNET h) {
    if (!h) throw runtime_error("WinHTTP " + to_string(GetLastError()));
    return Http(h, WinHttpCloseHandle);
}

// 仅允许本地调试端口。
static int portOf(string s) {
    if (s.empty() || s.size()>5 || s.find_first_not_of("0123456789")!=string::npos)
        throw runtime_error("Invalid BLOODTAB_PORT");
    int p=stoi(s);
    if (p<1 || p>65535) throw runtime_error("Invalid port");
    return p;
}

struct Chrome {
    Http http{nullptr,WinHttpCloseHandle}, conn{nullptr,WinHttpCloseHandle}, ws{nullptr,WinHttpCloseHandle};
    mutex lock;
    int seq=0;

    // 查询专用 Chrome 的浏览器级端点，或连接用户指定的授权端点。
    void connectLocal() {
        string path, port;
        if (auto f=_wgetenv(L"BLOODTAB_ACTIVE_PORT")) {
            ifstream in(f);
            getline(in,port);
            getline(in,path);
            if(path.empty()) throw runtime_error("DevToolsActivePort unavailable");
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
            path=url.substr(url.find("/devtools/browser/"));
        }
        if(path.rfind("/devtools/browser/",0)!=0 || path.find_first_of("\r\n?#")!=string::npos)
            throw runtime_error("Invalid browser endpoint");
        auto r=request(wstring(path.begin(),path.end()),true);
        ws=checked(WinHttpWebSocketCompleteUpgrade(r.get(),0));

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

    // 串行分配请求号，跳过异步事件，断开后不重放有副作用的命令。
    string exchangeMessage(string method,J args,string sid) {
        lock_guard<mutex> guard(lock);
        if(!ws) connectLocal();
        J msg={{"id",++seq},{"method",method},{"params",args}};
        if(!sid.empty()) msg["sessionId"]=sid;
        auto body=msg.dump();
        if(WinHttpWebSocketSend(ws.get(),WINHTTP_WEB_SOCKET_UTF8_MESSAGE_BUFFER_TYPE,body.data(),DWORD(body.size()))){
            ws.reset(); throw runtime_error("Chrome send failed");
        }
        for(;;){
            string data;
            WINHTTP_WEB_SOCKET_BUFFER_TYPE type;
            do{
                char buf[32768]; DWORD n=0;
                if(WinHttpWebSocketReceive(ws.get(),buf,sizeof buf,&n,&type) ||
                   type==WINHTTP_WEB_SOCKET_CLOSE_BUFFER_TYPE || data.size()+n>limitBytes){
                    ws.reset(); throw runtime_error("Chrome disconnected or oversized response");
                }
                data.append(buf,n);
            }while(type==WINHTTP_WEB_SOCKET_UTF8_FRAGMENT_BUFFER_TYPE);
            if(data.rfind("{\"id\":"+to_string(seq)+",",0)==0) return data;
            auto other=J::parse(data);
            if(other.value("id",-1)==seq) return data;
        }
    }
    // 解析普通命令的响应，大型 AX 结果使用专用的只读解析路径。
    J call(string method,J args=J::object(),string sid=""){
        auto reply=J::parse(exchangeMessage(method,args,sid));
        if(reply.contains("error")) throw runtime_error(reply.at("error").dump());
        return reply.at("result");
    }
};
