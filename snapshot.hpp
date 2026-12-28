#pragma once
#include "chrome.hpp"
#include <unordered_map>

// 获取 AX 字段的内部值。
static yyjson_val* axValue(yyjson_val* node,const char* key){
    return yyjson_obj_get(yyjson_obj_get(node,key),"value");
}

// 字符串缺省为空，布尔值和数字保留原语义。
static string axText(yyjson_val* v){
    if(auto p=yyjson_get_str(v)) return string(p,yyjson_get_len(v));
    if(yyjson_is_bool(v)) return yyjson_get_bool(v)?"true":"false";
    if(yyjson_is_num(v)) return J(yyjson_get_num(v)).dump();
    return "";
}

// 按子节点顺序展开，避免广度优先输出把表格数据与操作按钮分离。
static void appendTree(string& data,int page,map<string,int>& ids,string& out){
    unique_ptr<yyjson_doc,decltype(&yyjson_doc_free)> doc(yyjson_read(data.data(),data.size(),0),yyjson_doc_free);
    auto nodes=yyjson_obj_get(yyjson_obj_get(yyjson_doc_get_root(doc.get()),"result"),"nodes");
    if(!yyjson_is_arr(nodes)) throw runtime_error("AX tree unavailable");
    unordered_map<string,yyjson_val*> lookup;
    size_t i,n; yyjson_val* v;
    yyjson_arr_foreach(nodes,i,n,v) lookup[axText(yyjson_obj_get(v,"nodeId"))]=v;
    vector<pair<yyjson_val*,string>> pending{{yyjson_arr_get_first(nodes),""}};
    size_t remaining=lookup.size();
    while(!pending.empty() && remaining--){
        auto [node,parent]=move(pending.back()); pending.pop_back();
        string role=axText(axValue(node,"role")), name=axText(axValue(node,"name"));
        auto kids=yyjson_obj_get(node,"childIds");
        bool ignored=yyjson_get_bool(yyjson_obj_get(node,"ignored"));
        bool layout=role=="none"||role=="generic"||role=="row"||role=="rowgroup"||role=="cell";
        bool action=role=="button"||role=="link"||role=="textbox"||role=="combobox"||
                    role=="checkbox"||role=="radio"||role=="slider"||role=="menuitem"||role=="tab";
        string flags;
        auto props=yyjson_obj_get(node,"properties");
        yyjson_arr_foreach(props,i,n,v){
            auto key=axText(yyjson_obj_get(v,"name"));
            auto value=axValue(v,"value");
            if(key=="focusable" && yyjson_get_bool(value)) action=true;
            if(key=="checked"||key=="expanded"||key=="selected"||key=="pressed"||
               ((key=="disabled"||key=="required") && yyjson_get_bool(value)))
                flags+=" "+key+"="+axText(value);
        }
        bool emit=!ignored && role!="InlineTextBox" && (action || (!layout && !(role=="StaticText" && name==parent))
                    || (layout && !name.empty() && !yyjson_arr_size(kids)));
        for(size_t k=yyjson_arr_size(kids);k>0;k--){
            auto it=lookup.find(axText(yyjson_arr_get(kids,k-1)));
            if(it!=lookup.end()) pending.emplace_back(it->second,emit?name:parent);
        }
        if(!emit) continue;
        int backend=yyjson_get_int(yyjson_obj_get(node,"backendDOMNodeId"));
        if(action && backend){
            string uid=to_string(page)+"_"+to_string(backend);
            ids[uid]=backend;
            out+=uid+" ";
        }
        if(role!="StaticText") out+=role+" ";
        if(!name.empty()) out+=J(name).dump();
        if(auto val=axValue(node,"value")) out+=" "+J(axText(val)).dump();
        out+=flags+"\n";
    }
}
