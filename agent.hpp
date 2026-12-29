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
            this_thread::sleep_for(chrono::milliseconds(delay));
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
    string snapshot(const J& a){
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
        if(a.value("interactiveOnly",false) || a.contains("contains")){
            bool controls=a.value("interactiveOnly",false);
            auto match=a.value("contains",string());
            string filtered;
            map<string,int> visible;
            for(size_t i=0;i<out.size();){
                size_t end=out.find('\n',i);
                string line=out.substr(i,end-i);
                auto id=ids.find(line.substr(0,line.find(' ')));
                if((!controls || id!=ids.end()) && line.find(match)!=string::npos){
                    filtered+=line+"\n";
                    if(id!=ids.end()) visible.insert(*id);
                }
                if(end==string::npos) break;
                i=end+1;
            }
            ids.swap(visible);
            out.swap(filtered);
        }
        t.ids.swap(ids);
        return out;
    }

    // 仅在浏览器中匹配文本，依次检查主文档、可访问的子页面及开放的影子树。
    J waitText(const J& a){
        int timeout=a.value("timeout",5000);
        auto words=a.at("text").get<vector<string>>();
        if(timeout<1 || timeout>60000 || words.empty() ||
           any_of(words.begin(),words.end(),[](const string& s){return s.empty();}))
            throw runtime_error("Expected non-empty text and timeout in 1..60000 ms");
        string expr=R"JS((words=>{
            const roots=[document];
            for(const root of roots){
                const body=root.body||root;
                if(body.nodeType===1 && !body.checkVisibility({visibilityProperty:true})) continue;
                const text=body.innerText;
                if(text){
                    const match=words.find(w=>text.includes(w));
                    if(match) return match;
                }
                for(const el of body.querySelectorAll('*')){
                    if(el.shadowRoot && el.checkVisibility({visibilityProperty:true})){
                        roots.push(el.shadowRoot);
                    }
                    if((el.localName==='iframe'||el.localName==='frame') &&
                       el.contentDocument && el.checkVisibility({visibilityProperty:true})){
                        roots.push(el.contentDocument);
                    }
                }
                if(root.host){
                    for(const el of root.children){
                        if(!el.checkVisibility({visibilityProperty:true})) continue;
                        const match=words.find(w=>el.innerText?.includes(w));
                        if(match) return match;
                    }
                }
            }
            return null;
        })()JS"+J(words).dump()+")";
        auto stop=Clock::now()+chrono::milliseconds(timeout);
        int delay=8;
        do{
            auto match=eval(expr);
            if(match.is_string()) return answer(match.get<string>());
            auto left=chrono::duration_cast<chrono::milliseconds>(stop-Clock::now()).count();
            if(left<=0) break;
            this_thread::sleep_for(chrono::milliseconds(min(delay,int(left))));
            delay=min(50,delay*2);
        }while(Clock::now()<stop);
        throw runtime_error("Text timeout");
    }

    // 校验输入焦点和可编辑性，点击时允许按钮内部元素但拒绝无关遮挡。
    void validateTarget(int backend,int hit,bool fill){
        const char* group="bloodtab-action";
        // 临时对象只在当前标签页的本次操作内有效。
        auto resolve=[&](int id){
            return send("DOM.resolveNode",{{"backendNodeId",id},{"objectGroup",group}}).at("object").at("objectId").get<string>();
        };
        string id=resolve(backend);
        J result;
        try{
            J args=J::array({{{"value",fill}}});
            if(hit!=backend) args.push_back({{"objectId",resolve(hit)}});
            const char* check=R"JS(function(fill,hit){
                if(!this.isConnected || this.matches(':disabled') || this.closest('[inert],[aria-disabled="true"]')) return false;
                // 后台标签不匹配 :focus，按文档或影子根中的活动元素核对输入目标。
                if(fill){
                    if(this.getRootNode().activeElement!==this) return false;
                    // 后台标签可能收不到全选快捷键，直接选中目标内容，再交给浏览器输入。
                    if(this.isContentEditable) this.ownerDocument.getSelection().selectAllChildren(this);
                    else if(this.matches('input,textarea') && !this.readOnly &&
                        !/^(button|checkbox|color|file|hidden|image|radio|range|reset|submit)$/.test(this.type))
                        this.select();
                    else return false;
                    return this.getRootNode().activeElement===this;
                }
                if(!hit) return true;
                for(let node=hit;node;node=node.assignedSlot||node.parentNode||node.host){
                    if(node===this) return true;
                    if(node.matches?.('a[href],button,input,textarea,select,[role=button],[role=link]')) return false;
                }
                return false;
            })JS";
            result=send("Runtime.callFunctionOn",{{"objectId",id},{"functionDeclaration",check},
                        {"arguments",args},{"returnByValue",true}});
        }catch(...){
            send("Runtime.releaseObjectGroup",{{"objectGroup",group}});
            throw;
        }
        send("Runtime.releaseObjectGroup",{{"objectGroup",group}});
        if(result.contains("exceptionDetails") || result.at("result").value("value",false)!=true)
            throw runtime_error(fill?"Target is not focused and editable":"Target is disabled or covered");
    }

    // 通过真实焦点与输入事件操作最近快照中的节点。
    void interact(string tool,const J& a){
        auto& ids=tabs.at(selected).ids;
        string uid=a.at("uid");
        if(!ids.count(uid)) throw runtime_error("Unknown uid; take a fresh snapshot");
        J node={{"backendNodeId",ids.at(uid)}};
        send("DOM.scrollIntoViewIfNeeded",node);
        if(tool=="fill"){
            string value=a.at("value");
            send("DOM.focus",node);
            validateTarget(ids.at(uid),ids.at(uid),true);
            send("Input.insertText",{{"text",value}});
        }else{
            auto q=send("DOM.getBoxModel",node).at("model").at("border");
            int x=int(round((q.at(0).get<double>()+q.at(4).get<double>())/2));
            int y=int(round((q.at(1).get<double>()+q.at(5).get<double>())/2));
            // 命中测试使用文档坐标，鼠标派发使用视口坐标，滚动后两者不同。
            auto viewport=send("Page.getLayoutMetrics").at("cssVisualViewport");
            if(x<0 || y<0 || x>=viewport.at("clientWidth").get<double>() || y>=viewport.at("clientHeight").get<double>())
                throw runtime_error("Target outside viewport");
            J point={{"x",int(round(x+viewport.at("pageX").get<double>()))},
                     {"y",int(round(y+viewport.at("pageY").get<double>()))}};
            int hit=send("DOM.getNodeForLocation",point).at("backendNodeId");
            validateTarget(ids.at(uid),hit,false);
            if(send("DOM.getNodeForLocation",point).at("backendNodeId")!=hit)
                throw runtime_error("Target moved before interaction");
            if(tool=="hover"){
                send("Input.dispatchMouseEvent",{{"type","mouseMoved"},{"x",x},{"y",y}});
                return;
            }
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
#ifdef __APPLE__
        if(mods==4 && code=='A') e["commands"]=J::array({"selectAll"});
#endif
        if(!mods && (s.size()==1||s=="Enter"||s=="Space")) e["text"]=s=="Enter"?"\r":s=="Space"?" ":s;
        send("Input.dispatchKeyEvent",e);
        e.erase("text");e["type"]="keyUp";send("Input.dispatchKeyEvent",e);
    }

    // 以视口左上角为原点裁剪截图，拒绝越界区域。
    J screenshot(const J& a){
        string fmt=a.value("format","webp");
        if(fmt!="webp" && fmt!="jpeg" && fmt!="png") throw runtime_error("Invalid image format");
        auto vp=send("Page.getLayoutMetrics").at("cssVisualViewport");
        double w=vp.at("clientWidth"),h=vp.at("clientHeight");
        double x=vp.at("pageX"),y=vp.at("pageY");
        if(a.contains("clip")){
            const auto& r=a.at("clip");
            int dx=r.at("x").get<int>(),dy=r.at("y").get<int>();
            int width=r.at("width").get<int>(),height=r.at("height").get<int>();
            if(dx<0||dy<0||width<=0||height<=0||width>w-dx||height>h-dy)
                throw runtime_error("Clip must fit the viewport");
            x+=dx; y+=dy; w=width; h=height;
        }
        double scale=min(1.0,max(1,a.value("maxWidth",1280))/w);
        J args={{"format",fmt},{"clip",{{"x",x},{"y",y},{"width",w},{"height",h},{"scale",scale}}}};
        if(fmt!="png") args["quality"]=clamp(a.value("quality",75),0,100);
        // 后台标签页可能暂停合成，用临时小尺寸帧订阅唤醒渲染，不切换用户前台窗口。
        bool hidden=eval("document.hidden")==true;
        if(hidden) send("Page.startScreencast",{{"format","png"},{"maxWidth",10},{"maxHeight",10}});
        J r;
        try{r=send("Page.captureScreenshot",args);}
        catch(...){
            if(hidden) try{send("Page.stopScreencast");}catch(const exception& e){cerr<<e.what()<<endl;}
            throw;
        }
        if(hidden) send("Page.stopScreencast");
        return {{"content",J::array({{{"type","image"},{"mimeType","image/"+fmt},{"data",r.at("data")}}})}};
    }

    // 一次调用顺序执行同一页面的操作，失败时返回中断位置，绝不重放已执行的步骤。
    J batch(const J& a){
        auto& steps=a.at("steps");
        if(!steps.is_array() || steps.empty() || steps.size()>32)
            throw runtime_error("Expected 1..32 steps");
        static const set<string> allowed{"click","hover","fill","press_key","wait_for","scroll"};
        for(auto& step:steps){
            auto action=step.at("action").get<string>();
            if(!allowed.count(action) || step.contains("pageId"))
                throw runtime_error("Invalid batch action or page override");
            if(action=="click"||action=="hover"||action=="fill"){
                if(!tabs.at(selected).ids.count(step.at("uid").get<string>()))
                    throw runtime_error("Unknown uid; take a fresh snapshot");
                if(action=="fill" && !step.at("value").is_string()) throw runtime_error("Expected value");
            }else if(action=="press_key"){
                if(!step.at("key").is_string()) throw runtime_error("Expected key");
            }else if(action=="scroll"){
                if(!step.at("dy").is_number_integer()) throw runtime_error("Expected dy");
            }else if(step.at("text").get<vector<string>>().empty()) throw runtime_error("Expected text");
        }
        size_t done=0;
        for(auto& step:steps){
            try{run({{"name",step.at("action")},{"arguments",step}});}
            catch(const exception& e){
                return answer("Stopped at step "+to_string(done+1)+" after "+to_string(done)+" completed: "+e.what(),true);
            }
            ++done;
        }
        return answer("OK: "+to_string(done)+" steps");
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
        else if(tool=="take_snapshot") return answer(snapshot(a));
        else if(tool=="take_screenshot") return screenshot(a);
        else if(tool=="batch") return batch(a);
        else if(tool=="scroll"){
            int dx=a.value("dx",0),dy=a.at("dy").get<int>();
            eval("window.scrollBy({behavior:'instant',left:"+to_string(dx)+",top:"+to_string(dy)+"})");
        }
        else if(tool=="click"||tool=="fill"||tool=="hover") interact(tool,a);
        else if(tool=="press_key") key(a.at("key"));
        else if(tool=="evaluate_script") return answer(eval("("+a.at("function").get<string>()+")()").dump());
        else if(tool=="wait_for") return waitText(a);
        else throw runtime_error("Unknown tool");
        return answer("OK");
    }
};
