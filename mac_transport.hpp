#pragma once
#import <Foundation/Foundation.h>

// 只允许本机端点，拒绝 HTTP 和 WebSocket 重定向。
@interface BTLocalDelegate : NSObject <NSURLSessionTaskDelegate>
@end
@implementation BTLocalDelegate
- (void)URLSession:(NSURLSession *)session task:(NSURLSessionTask *)task
 willPerformHTTPRedirection:(NSHTTPURLResponse *)response newRequest:(NSURLRequest *)request
 completionHandler:(void (^)(NSURLRequest *))completion {
    completion(nil);
}
@end

// 自动模式只在唯一的默认用户配置已开启调试时选择浏览器。
static string activeFile(){
    if(auto path=getenv("BLOODTAB_ACTIVE_PORT")){
        if(!*path) throw runtime_error("Empty BLOODTAB_ACTIVE_PORT");
        return path;
    }
    auto browser=getenv("BLOODTAB_BROWSER");
    if(!browser || getenv("BLOODTAB_PORT")) return {};
    auto home=getenv("HOME");
    if(!home || !*home) throw runtime_error("HOME unavailable");
    string root=string(home)+"/Library/Application Support/";
    string chrome=root+"Google/Chrome/DevToolsActivePort";
    string edge=root+"Microsoft Edge/DevToolsActivePort";
    if(!strcasecmp(browser,"chrome")) return chrome;
    if(!strcasecmp(browser,"edge")) return edge;
    if(strcasecmp(browser,"auto")) throw runtime_error("Expected BLOODTAB_BROWSER=chrome, edge or auto");
    bool first=ifstream(chrome).good(),second=ifstream(edge).good();
    if(first && second) throw runtime_error("Multiple debug profiles; set BLOODTAB_BROWSER=chrome or edge");
    if(!first && !second) throw runtime_error("No DevToolsActivePort; enable remote debugging or set BLOODTAB_PORT");
    return first?chrome:edge;
}

struct MacChannel {
    NSURLSession* session=nil;
    NSURLSessionWebSocketTask* socket=nil;

    // 端口模式仅向回环地址查询浏览器级端点，不采用响应里的主机名。
    string queryPath(int port){
        NSURL* url=[NSURL URLWithString:[NSString stringWithFormat:@"http://127.0.0.1:%d/json/version",port]];
        auto done=dispatch_semaphore_create(0);
        __block NSData* data=nil;
        NSURLSessionDataTask* task=[session dataTaskWithURL:url completionHandler:
            ^(NSData* body, NSURLResponse* response, NSError* error){
                if(!error && body.length<=65536 && [(NSHTTPURLResponse*)response statusCode]==200) data=body;
                dispatch_semaphore_signal(done);
            }];
        [task resume];
        if(dispatch_semaphore_wait(done,dispatch_time(DISPATCH_TIME_NOW,5*NSEC_PER_SEC)) || !data.length){
            [task cancel];
            throw runtime_error("Cannot read local browser endpoint");
        }
        string endpoint=J::parse(string((const char*)data.bytes,data.length)).at("webSocketDebuggerUrl");
        auto pos=endpoint.find("/devtools/browser/");
        if(pos==string::npos) throw runtime_error("Invalid browser endpoint");
        return endpoint.substr(pos);
    }

    // 创建不使用系统代理和 Cookie 的独立会话。
    MacChannel(){
        @autoreleasepool {
            string file=activeFile(),path,port;
            if(file.empty()) port=getenv("BLOODTAB_PORT")?getenv("BLOODTAB_PORT"):"9222";
            else{
                ifstream in(file);
                getline(in,port);getline(in,path);
                if(path.empty()) throw runtime_error("DevToolsActivePort unavailable");
            }
            int number=portOf(port);
            auto config=[NSURLSessionConfiguration ephemeralSessionConfiguration];
            config.connectionProxyDictionary=@{@"HTTPEnable":@NO,@"HTTPSEnable":@NO,@"SOCKSEnable":@NO};
            config.HTTPShouldSetCookies=NO;
            config.HTTPCookieStorage=nil;
            config.URLCache=nil;
            session=[NSURLSession sessionWithConfiguration:config delegate:[BTLocalDelegate new] delegateQueue:nil];
            try{
                if(path.empty()) path=queryPath(number);
                const string prefix="/devtools/browser/";
                if(path.rfind(prefix,0)!=0 || path.size()==prefix.size() ||
                   path.find_first_not_of("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-_",prefix.size())!=string::npos)
                    throw runtime_error("Invalid browser endpoint");
                NSString* url=[NSString stringWithFormat:@"ws://127.0.0.1:%d%s",number,path.c_str()];
                socket=[session webSocketTaskWithURL:[NSURL URLWithString:url]];
                socket.maximumMessageSize=limitBytes;
                [socket resume];
            }catch(...){
                [session invalidateAndCancel];
                throw;
            }
        }
    }

    // 释放系统连接池和异步回调。
    ~MacChannel(){[session invalidateAndCancel];}

    // 等待发送完成，连接失败时不重放命令。
    bool sendMessage(const string& body){
        @autoreleasepool {
            auto done=dispatch_semaphore_create(0);
            __block bool sent=false;
            NSString* text=[[NSString alloc] initWithBytes:body.data() length:body.size() encoding:NSUTF8StringEncoding];
            auto message=[[NSURLSessionWebSocketMessage alloc] initWithString:text];
            [socket sendMessage:message completionHandler:^(NSError* error){
                sent=error==nil;
                dispatch_semaphore_signal(done);
            }];
            if(dispatch_semaphore_wait(done,dispatch_time(DISPATCH_TIME_NOW,10*NSEC_PER_SEC)) || !sent){
                [session invalidateAndCancel];
                return false;
            }
            return true;
        }
    }

    // 在独立接收线程等待完整的 CDP 消息，不阻塞其他客户端发包。
    string readMessage(){
        @autoreleasepool {
            auto done=dispatch_semaphore_create(0);
            __block NSString* text=nil;
            [socket receiveMessageWithCompletionHandler:^(NSURLSessionWebSocketMessage* message,NSError* error){
                if(!error) text=message.string;
                dispatch_semaphore_signal(done);
            }];
            dispatch_semaphore_wait(done,DISPATCH_TIME_FOREVER);
            if(!text.length) throw runtime_error("Browser disconnected or oversized response");
            return string(text.UTF8String);
        }
    }
};
using BrowserChannel=shared_ptr<MacChannel>;
