#pragma once
#include "chrome.hpp"
#include <algorithm>
#include "snapshot.hpp"

// 将文本或错误包装为 MCP 内容。
static J answer(string s,bool error=false){
    return {{"isError",error},{"content",J::array({{{"type","text"},{"text",s}}})}};
}

struct Tab {
    string target,sid;
    map<string,int> ids;

};

struct Agent {
    Chrome& c;
    map<int,Tab> tabs;
    int selected=0, next=1;
    map<string,int> external;

    // 断开客户端时释放会话，保留用户未显式关闭的标签页。
    ~Agent(){
        for(auto& [id,t]:tabs){
            try{c.call("Target.detachFromTarget",{{"sessionId",t.sid}});}
            catch(const exception& e){cerr<<e.what()<<endl;}
        }
    }

    // 默认只列出本客户端持有的页面，星号表示逻辑选择。
    J pages(bool all){
        auto result=c.call("Target.getTargets");
        string out;
        for(auto& p:result.at("targetInfos")){
            if(p.at("type")!="page") continue;
            string id=p.at("targetId");
            int local=0;
            for(auto& [i,t]:tabs) if(t.target==id) local=i;
            if(!local && all && !external.count(id)) external[id]=int(external.size())+1;
            if(local||all) out+=(local?to_string(local):"@"+to_string(external.at(id)))+(local && local==selected?"* ":" ")+p.at("url").get<string>()+"\n";
        }
        return answer(out);
    }

    // 传递独立的扁平化 CDP 会话标识。
    J send(string method,J params=J::object()){
        return c.call(method,params,tabs.at(selected).sid);
    }

    // 等待 Promise，显式报告网页异常。
    J eval(string expr){
        auto r=send("Runtime.evaluate",{{"expression",expr},{"awaitPromise",true},{"returnByValue",true}});
        if(r.contains("exceptionDetails")) throw runtime_error(r.at("exceptionDetails").value("text","Script failed"));
        return r.at("result").value("value",J(nullptr));
    }

    // 限制顶层导航协议。
    static string urlOf(const J& a){
        string url=a.at("url");
        if(url!="about:blank" && url.rfind("http://",0)!=0 && url.rfind("https://",0)!=0)
            throw runtime_error("Use HTTP(S) or about:blank");
        return url;
    }

    // 提交新文档后只查询主页面。interactive 可能早于 defer 脚本执行结束。
    void ready(const string& until,const string& loader,int timeout){
        tabs.at(selected).ids.clear();
        if(until=="none") return;
        auto stop=Clock::now()+chrono::milliseconds(timeout);
        bool committed=loader.empty();
        const char* probe=until=="load"
            ? "document.readyState==='complete'"
            : "document.readyState==='complete'||performance.getEntriesByType('navigation')[0]?.domContentLoadedEventEnd>0";
        int delay=4;
        do{
            if(!committed) committed=send("Page.getFrameTree").at("frameTree").at("frame").at("loaderId")!=loader;
            if(committed && eval(probe)==true) return;
            Sleep(delay);
            delay=min(delay*2,32);
        }while(Clock::now()<stop);
        throw runtime_error("Navigation timeout waiting for "+(committed?until:string("document commit"))+
                            " ("+to_string(timeout)+" ms)");
    }

    // 使用浏览器历史进行前进、后退或刷新。
    void navigate(const J& a){
        string type=a.value("type","url"), wait=a.value("waitUntil","domcontentloaded");
        if(wait!="none" && wait!="load" && wait!="domcontentloaded") throw runtime_error("Invalid waitUntil");
        int timeout=a.value("timeout",15000);
        if(timeout<1 || timeout>60000) throw runtime_error("Expected timeout in 1..60000 ms");
        string prev=send("Page.getFrameTree").at("frameTree").at("frame").at("loaderId");
        if(type=="url"){
            auto r=send("Page.navigate",{{"url",urlOf(a)}});
            if(r.contains("errorText")) throw runtime_error(r.at("errorText").get<string>());
            if(!r.contains("loaderId")) prev.clear();
        }else if(type=="reload") send("Page.reload");
        else if(type=="back"||type=="forward"){
            auto h=send("Page.getNavigationHistory");
            int i=h.at("currentIndex").get<int>()+(type=="back"?-1:1);
            auto& current=h.at("entries").at(h.at("currentIndex").get<int>());
            auto& dest=h.at("entries").at(i);
            string x=current.at("url"),y=dest.at("url");
            if(x.substr(0,x.find('#'))==y.substr(0,y.find('#'))) prev.clear();
            send("Page.navigateToHistoryEntry",{{"entryId",dest.at("id")}});
        }else throw runtime_error("Invalid navigation");
        ready(wait,prev,timeout);
    }

    // 保留辅助功能树中的名称、值和操作状态，跳过纯布局节点。
    string snapshot(){
        auto& t=tabs.at(selected);
        auto tree=send("Page.getFrameTree");
        vector<J> frames{tree.at("frameTree")};
        map<string,int> ids;
        string out;
        for(size_t i=0;i<frames.size();i++){
            auto frame=frames[i];
            if(frame.contains("childFrames")) for(auto& child:frame.at("childFrames")) frames.push_back(child);
            auto data=c.exchangeMessage("Accessibility.getFullAXTree",{{"frameId",frame.at("frame").at("id")}},t.sid);
            appendTree(data,selected,ids,out);
        }
        t.ids.swap(ids);
        return out;
    }

    // 通过真实焦点与输入事件操作最近快照中的节点。
    void interact(string tool,const J& a){
        auto& ids=tabs.at(selected).ids;
        string uid=a.at("uid");
        if(!ids.count(uid)) throw runtime_error("Unknown uid; take a fresh snapshot");
        J node={{"backendNodeId",ids.at(uid)}};
        send("DOM.scrollIntoViewIfNeeded",node);
        if(tool=="fill"){
            send("DOM.focus",node);
            key("Control+A");
            if(a.at("value")=="") key("Backspace");
            else send("Input.insertText",{{"text",a.at("value")}});
        }else{
            auto q=send("DOM.getBoxModel",node).at("model").at("content");
            double x=(q.at(0).get<double>()+q.at(4).get<double>())/2;
            double y=(q.at(1).get<double>()+q.at(5).get<double>())/2;
            for(auto type:{"mousePressed","mouseReleased"})
                send("Input.dispatchMouseEvent",{{"type",type},{"x",x},{"y",y},{"button","left"},{"clickCount",1}});
        }
    }

    // 将常用组合键转换为 CDP 键盘事件。
    void key(string s){
        int mods=0;
        const map<string,int> mod={{"Control",2},{"Shift",8},{"Alt",1},{"Meta",4}};
        while(s.find('+')!=string::npos){
            auto pos=s.find('+'); mods|=mod.at(s.substr(0,pos)); s.erase(0,pos+1);
        }
        const map<string,int> vk={{"Enter",13},{"Tab",9},{"Escape",27},{"Backspace",8},{"Delete",46},
            {"ArrowLeft",37},{"ArrowUp",38},{"ArrowRight",39},{"ArrowDown",40},{"Space",32}};
        int code=s.size()==1?toupper((unsigned char)s[0]):vk.at(s);
        J e={{"type","keyDown"},{"key",s},{"modifiers",mods},{"windowsVirtualKeyCode",code}};
        if(!mods && (s.size()==1||s=="Enter"||s=="Space")) e["text"]=s=="Enter"?"\r":s=="Space"?" ":s;
        send("Input.dispatchKeyEvent",e);
        e.erase("text");e["type"]="keyUp";send("Input.dispatchKeyEvent",e);
    }

    // 以视口宽度为上限生成压缩截图。
    J screenshot(const J& a){
        string fmt=a.value("format","webp");
        if(fmt!="webp" && fmt!="jpeg" && fmt!="png") throw runtime_error("Invalid image format");
        auto vp=send("Page.getLayoutMetrics").at("cssVisualViewport");
        double w=vp.at("clientWidth"),h=vp.at("clientHeight");
        double scale=min(1.0,max(1,a.value("maxWidth",1280))/w);
        J args={{"format",fmt},{"clip",{{"x",vp.at("pageX")},{"y",vp.at("pageY")},{"width",w},{"height",h},{"scale",scale}}}};
        if(fmt!="png") args["quality"]=clamp(a.value("quality",75),0,100);
        auto r=send("Page.captureScreenshot",args);
        return {{"content",J::array({{{"type","image"},{"mimeType","image/"+fmt},{"data",r.at("data")}}})}};
    }

    // 只为新建的页面建立租约，外部页面不能被选中或关闭。
    J run(const J& req){
        string tool=req.at("name");
        J a=req.value("arguments",J::object());
        if(tool=="list_pages") return pages(a.value("all",false));
        if(tool=="new_page"){
            string url=urlOf(a);
            string target=c.call("Target.createTarget",{{"url","about:blank"},{"background",a.value("background",true)}}).at("targetId");
            int old=selected;
            try{
                string sid=c.call("Target.attachToTarget",{{"targetId",target},{"flatten",true}}).at("sessionId");
                selected=next++; tabs.emplace(selected,Tab{target,sid});
                if(url!="about:blank") navigate(a);
                return answer(to_string(selected)+"* "+url);
            }catch(...){
                if(selected!=old) tabs.erase(selected);
                selected=old;
                c.call("Target.closeTarget",{{"targetId",target}});
                throw;
            }
        }
        int id=a.value("pageId",selected);
        if(!tabs.count(id)) throw runtime_error("No leased page; use new_page");
        if(tool=="select_page"){selected=id;return pages(false);}
        if(tool!="close_page") selected=id;
        if(tool=="close_page"){
            c.call("Target.closeTarget",{{"targetId",tabs.at(id).target}});
            tabs.erase(id);
            if(selected==id) selected=tabs.empty()?0:tabs.begin()->first;
        }else if(tool=="navigate_page") navigate(a);
        else if(tool=="take_snapshot") return answer(snapshot());
        else if(tool=="take_screenshot") return screenshot(a);
        else if(tool=="click"||tool=="fill") interact(tool,a);
        else if(tool=="press_key") key(a.at("key"));
        else if(tool=="evaluate_script") return answer(eval("("+a.at("function").get<string>()+")()").dump());
        else if(tool=="wait_for"){
            auto stop=Clock::now()+chrono::milliseconds(clamp(a.value("timeout",5000),1,60000));
            auto words=a.at("text").get<vector<string>>();
            do{
                string text=eval("document.body?.innerText || ''");
                for(auto& word:words) if(text.find(word)!=string::npos) return answer(word);
                Sleep(50);
            }while(Clock::now()<stop);
            throw runtime_error("Text timeout");
        }else throw runtime_error("Unknown tool");
        return answer("OK");
    }
};
