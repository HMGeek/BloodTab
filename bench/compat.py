"""用隔离配置记录点击命中、嵌入页、过滤快照和多客户端操作的真实结果。"""
import base64
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import hashlib
import io
import json
import os
import shutil
import sys
import threading
import time
from http.server import ThreadingHTTPServer
import uuid

from PIL import Image
import tiktoken

from client import Browser, Client, EXE, ROOT
from scale import orders
from workflows import EXPECTED, Site, trial


# 仅复制本次临时浏览器的端点文件，不读取个人配置。
def discover(browser, folder, kind):
    with closing(Client("bt", browser, uuid.uuid4().hex, discovery=(str(folder), kind))) as cli:
        return attempt(cli, "new_page", url="about:blank")


# 同时记录正常响应和浏览器拒绝原因，便于复查阻挡场景。
def attempt(cli, tool, **args):
    try:
        return cli.call(tool, **args)
    except RuntimeError as error:
        return str(error)


# 使用现场快照定位真实的控件编号。
def uid(snapshot, name):
    return next(line.split()[0] for line in snapshot.splitlines() if f'"{name}"' in line)


# 在同一浏览器中记录两条独立租约的可见状态。
def observe(browser):
    rows = {}
    group = uuid.uuid4().hex
    with closing(Client("bt", browser, group)) as a, closing(Client("bt", browser, group)) as b:
        rows["tools"] = [t["name"] for t in a.rpc("tools/list")["tools"]]
        rows["server"] = a.info["serverInfo"]
        a.call("new_page", url="about:blank")
        rows["peer_pages"] = b.call("list_pages")
        rows["peer_close"] = attempt(b, "close_page", pageId=1)
        b.call("new_page", url="about:blank")
        # 在任何点击之前直接填后台标签，记录覆盖和清空后的实际值。
        b.call("evaluate_script", function="""()=>{
            document.body.innerHTML='<input aria-label="Background" value="original">';
        }""")
        field = uid(b.call("take_snapshot"), "Background")
        rows["background_fill"] = []
        for value in ("中文替换", ""):
            action = attempt(b, "fill", uid=field, value=value)
            state = b.call("evaluate_script", function="""()=>[
                document.visibilityState, document.querySelector('input').value]""")
            rows["background_fill"].append(dict(action=action, state=state))
        a.call("evaluate_script", function="""()=>{
            window.events=[];
            document.body.innerHTML='<button id="go"><span>Confirm</span></button>'
              +'<button disabled>Disabled</button><input aria-label="Query" value="old text">'
              +'<input readonly aria-label="Lock" value="untouched">'
              +'<div id="cover" style="position:fixed;inset:0;z-index:9">Cover</div>'
              +'<iframe></iframe><div id="host"></div><div style="height:3000px"></div>';
            document.querySelector('#go').onclick=()=>events.push('button');
            document.querySelector('#cover').onclick=()=>events.push('cover');
            const f=document.querySelector('iframe').contentDocument;
            f.body.innerHTML='<iframe></iframe>';
            const inner=f.querySelector('iframe').contentDocument;
            inner.body.innerHTML='<button>Inside</button>';
            inner.querySelector('button').onclick=()=>events.push('inside');
            const root=document.querySelector('#host').attachShadow({mode:'open'});
            root.innerHTML='<button>Shadow</button>';
            root.querySelector('button').onclick=()=>events.push('shadow');
        }""")
        snap = a.call("take_snapshot")
        go = uid(snap, "Confirm")
        rows["blocked"] = attempt(a, "click", uid=go)
        rows["events_while_covered"] = a.call("evaluate_script", function="()=>events")
        a.call("evaluate_script", function="()=>document.querySelector('#cover').remove()")
        rows["hover"] = attempt(a, "hover", uid=go)
        rows["nested_icon"] = attempt(a, "click", uid=go)
        rows["disabled"] = attempt(a, "click", uid=uid(snap, "Disabled"))
        rows["frame"] = attempt(a, "wait_for", text=["Inside"], timeout=1000)
        rows["frame_click"] = attempt(a, "click", uid=uid(snap, "Inside"))
        rows["shadow"] = attempt(a, "wait_for", text=["Shadow"], timeout=1000)
        rows["shadow_click"] = attempt(a, "click", uid=uid(snap, "Shadow"))
        rows["events"] = a.call("evaluate_script", function="()=>events")
        rows["readonly"] = attempt(a, "fill", uid=uid(snap, "Lock"), value="changed")
        rows["steps"] = attempt(a, "batch", steps=[
            {"action": "fill", "uid": uid(snap, "Query"), "value": "中文输入"},
            {"action": "click", "uid": uid(snap, "Disabled")},
            {"action": "click", "uid": go},
        ])
        rows["after_stop"] = a.call("evaluate_script", function="""()=>[
            ...Array.from(document.querySelectorAll('input'),x=>x.value),events]""")
        rows["clear"] = attempt(a, "fill", uid=uid(snap, "Query"), value="")
        rows["cleared_value"] = a.call("evaluate_script", function="()=>document.querySelector('input').value")
        # 让第一个标签等待异步结果，同时读取第二个标签，记录实际返回顺序。
        with ThreadPoolExecutor(max_workers=1) as executor:
            slow = executor.submit(a.call, "evaluate_script", function="""()=>{
                window.waiting=true;
                return new Promise(resolve=>setTimeout(()=>resolve('first'),1200))
            }""")
            time.sleep(.15)
            rows["second_result"] = b.call("evaluate_script", function="()=>window.waiting||'second'")
            rows["first_still_pending"] = not slow.done()
            rows["first_result"] = slow.result()
        rows["filtered"] = a.call("take_snapshot", interactiveOnly=True, contains="Query")
        rows["former_uid"] = attempt(a, "click", uid=go)
        rows["peer_events"] = b.call("evaluate_script", function="()=>window.events||[]")
        a.call("evaluate_script", function="""()=>{
            setTimeout(()=>document.querySelector('iframe').contentDocument
                .querySelector('iframe').contentDocument.body.append('异步加载完成'),100)
        }""")
        rows["delayed"] = attempt(a, "wait_for", text=["异步加载完成"], timeout=2000)
        rows["scroll"] = attempt(a, "scroll", dy=540)
        rows["offset"] = a.call("evaluate_script", function="()=>window.scrollY")
        image = a.call("take_screenshot", format="png", clip=dict(x=20, y=25, width=310, height=121))
        with Image.open(io.BytesIO(base64.b64decode(image))) as png:
            png.load()
            rows["crop"] = png.size
        # 滚到长表末尾后，实际读回按钮回执，避免把调试协议返回成功当作点对了。
        doc = json.dumps(orders(1000).decode("utf8"))
        a.call("evaluate_script", function="()=>{document.open();document.write(" + doc + ");document.close()}")
        tokenizer = tiktoken.get_encoding("o200k_base")
        rows["tokens"] = {}
        for label, opts in (("full", {}), ("controls", {"interactiveOnly": True}),
                            ("target", {"interactiveOnly": True, "contains": "Edit1000"})):
            current = a.call("take_snapshot", **opts)
            rows["tokens"][label] = len(tokenizer.encode(current))
        rows["order"] = attempt(a, "batch", steps=[
            {"action": "click", "uid": uid(current, "Edit1000")},
            {"action": "wait_for", "text": ["ORDER-1000"]},
        ])
        rows["receipt"] = a.call("evaluate_script", function="()=>document.querySelector('output').textContent")
        for cli in (a, b):
            cli.call("close_page", pageId=1)
    return rows


# 记录独立端口、自动发现和多配置冲突时的结果。
def run():
    kind = os.getenv("BT_BENCH_BROWSER", "chrome").lower()
    paths = {"edge": "Microsoft/Edge/User Data", "chrome": "Google/Chrome/User Data"}
    if sys.platform == "darwin":
        paths = {"edge": "Library/Application Support/Microsoft Edge",
                 "chrome": "Library/Application Support/Google/Chrome"}
    with closing(Browser()) as browser:
        result = dict(browser=browser.version, exe=hashlib.sha256(EXE.read_bytes()).hexdigest())
        result.update(observe(browser))
        root = browser.file.parent / "isolated"
        for label in (kind, "edge" if kind == "chrome" else "chrome"):
            folder = root / paths[label]
            folder.mkdir(parents=True)
            shutil.copyfile(browser.file, folder / browser.file.name)
            result["auto" if label == kind else "ambiguous"] = discover(browser, root, "auto")
        result["selected"] = discover(browser, root, kind)
    # 只跑 BloodTab 自己的本地工作流，不改动历史速度对比结果。
    result["tasks"] = []
    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            trial(f"http://127.0.0.1:{server.server_port}/", "bt", 1, list(EXPECTED), result["tasks"])
        finally:
            server.shutdown()
    data = json.dumps(result, indent=2, ensure_ascii=False)
    print(data)
    (ROOT / ".playwright-mcp" / f"compat-{kind}-v02.json").write_text(data + "\n", encoding="utf8")


if __name__ == "__main__":
    run()
