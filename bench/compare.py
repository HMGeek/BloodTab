import argparse
import hashlib
import json
import platform
import re
import subprocess
import threading
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import tiktoken
from client import Browser, Client, EXE, MCP, NODE, NOW, ROOT
from memory import memory

DEST = ROOT / "results"
ROWS = 250
NAMES = {"Query", "Search", "Confirm", "IframeAction"} | {f"Edit{i:03}" for i in range(ROWS)}
HTML = """<!doctype html><meta charset=utf-8><title>Orders</title>
<input aria-label="Query" id="q"><button onclick="statusLine.textContent='Ready'">Search</button>
<button onclick="statusLine.textContent='Saved '+q.value">Confirm</button>
<output id="statusLine"></output>
<iframe title="Actions" srcdoc="<button>IframeAction</button>"></iframe>
<table><thead><tr><th>Order</th><th>Price</th><th>Status</th><th>Action</th></tr></thead><tbody>""" + "".join(
    f"<tr><td>ORDER-{i:04}</td><td>{i * 7}.99</td><td>Paid</td><td><button>Edit{i:03}</button></td></tr>"
    for i in range(ROWS)) + "</tbody></table>"


# 本机静态夹具，不访问任何登录账户。
class Handler(BaseHTTPRequestHandler):
    # 所有请求只返回固定测试页或轻量标签。
    def do_GET(self):
        body = HTML if self.path == "/orders" else "<title>Tab</title>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    # 保持每轮的控制台输出简洁。
    def log_message(self, *args):
        return


# 记录每一个阶段，包含失败轮次与原始耗时。
def timed(row, key, fn, *args, **kwargs):
    start = NOW()
    try:
        return fn(*args, **kwargs)
    finally:
        row[key] = round((NOW()-start)*1000, 3)


# 提取双方各自的选择标记和可操作节点。
def page_id(text):
    return int(re.search(r"(?m)^(\d+)(?:\* |: [^\n]*\[selected\])", text).group(1))


# 只把返回了可操作 UID 的控件计入覆盖率。
def controls(s):
    return {m[1]: m[0] for m in re.findall(r'(?:uid=)?([\d_]+) (?:textbox|button) "([^"]+)"', s)}


# 不计入客户端分词耗时，保存每一步的耗时与最终表单读数。
def flow(c, row, url):
    start = NOW()
    pid = None
    steps = {}
    row["steps"] = steps
    target = {}

    # 每一步严格使用 MCP，不使用独立 CDP 连接辅助操作。
    def call(name, **args):
        return timed(steps, str(len(steps)+1)+"_"+name, c.call, name, **target, **args)

    try:
        pid = page_id(call("new_page", url="about:blank"))
        if c.app == "official":
            target["pageId"] = pid
        call("navigate_page", url=url, type="url", **({"waitUntil": "load"} if c.app == "bt" else {}))
        snap = call("take_snapshot")
        available = controls(snap)
        row["covered"] = len(NAMES.intersection(available))
        row["expected"] = len(NAMES)
        call("fill", uid=available["Query"], value="BT-42")
        call("click", uid=available["Search"])
        call("wait_for", text=["Ready"], timeout=5000)
        after = call("take_snapshot")
        call("click", uid=controls(after)["Confirm"])
        result = call("evaluate_script", function="()=>document.getElementById('statusLine').textContent")
        row["result"] = result
    finally:
        if pid is not None:
            target["pageId"] = pid
            call("close_page")
        row["flow_ms"] = round((NOW()-start)*1000, 3)
    return snap


# 对同一批标签分别测默认视图和完整列表，避免把过滤收益算成压缩收益。
def trial(b, app, i, base, enc, row):
    c = Client(app, b, uuid.uuid4().hex)
    try:
        first = c.call("list_pages")
        row["cold_ms"] = round((NOW()-c.start)*1000, 3)
        row["tools"] = len(c.tools)
        row["first_tokens"] = len(enc.encode(first))
        listing = timed(row, "list_ms", c.call, "list_pages", **({"all": True} if app=="bt" else {}))
        row["list_tokens"] = len(enc.encode(listing))
        row["urls"] = len(set(re.findall(r"/tab/\d+", listing)))
        row["ids"] = len(set(re.findall(r"(?m)^(@?\w+)[ :*]", listing)))
        row["selected"] = listing.count("[selected]") + listing.count("* ")
        snap = flow(c, row, base+"/orders")
        row["snapshot_ms"] = row["steps"]["3_take_snapshot"]
        row["snapshot_tokens"] = len(enc.encode(snap))
        row["ok"] = ("Saved BT-42" in row["result"] and row["urls"] == 45
                     and row["ids"] == 45 and row["covered"] >= .98*row["expected"]
                     and row["selected"] == (1 if app=="official" else 0))
        if i == 0:
            for name, data in (("pages", listing), ("snapshot", snap)):
                (ROOT / ".playwright-mcp" / f"{app}-{name}.txt").write_text(data, encoding="utf-8")
    finally:
        c.close()


# 交替顺序并在每轮独立启动 MCP 与代理，浏览器保持不变。
def run(b, rounds):
    enc = tiktoken.get_encoding("o200k_base")
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    initial = [p for p in b.control("Target.getTargets")["targetInfos"] if p["type"]=="page"]
    for i in range(45):
        b.control("Target.createTarget", url=f"{base}/tab/{i:02}", background=True)
    for p in initial:
        b.control("Target.closeTarget", targetId=p["targetId"])
    time.sleep(1)
    meta = dict(chrome=b.version, os=platform.platform(), node=subprocess.check_output([NODE,"-v"],text=True).strip(),
                official=json.loads((MCP/"package.json").read_text())["version"],
                official_bytes=sum(p.stat().st_size for p in MCP.rglob("*") if p.is_file()),
                exe_bytes=EXE.stat().st_size, exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(),
                node_bytes=NODE.stat().st_size, tokenizer=enc.name, rounds=rounds, fixture_rows=ROWS)
    (DEST/"environment.json").write_text(json.dumps(meta, indent=2)+"\n")
    print("READY", meta)
    with (DEST/"trials.jsonl").open("w", encoding="utf-8") as log:
        for i in range(rounds):
            for app in (["bt","official"] if i%2==0 else ["official","bt"]):
                row = dict(app=app, round=i+1, ok=False)
                try:
                    trial(b, app, i, base, enc, row)
                except Exception as e:
                    row["error"] = f"{type(e).__name__}: {e}"[:300]
                print(i+1, app, row["ok"], row.get("flow_ms"), row.get("error", ""), flush=True)
                log.write(json.dumps(row)+"\n")
                log.flush()
    server.shutdown()
    b.control("Target.createTarget", url="about:blank")
    for t in b.control("Target.getTargets")["targetInfos"]:
        if t["type"]=="page" and t["url"].startswith(base + "/"):
            b.control("Target.closeTarget", targetId=t["targetId"])
    time.sleep(11)


# 一键执行两套测量。
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rounds", type=int, default=30)
    parser.add_argument("--skip-memory", action="store_true")
    args = parser.parse_args()
    DEST.mkdir(exist_ok=True)
    browser = Browser()
    try:
        run(browser, args.rounds)
        if not args.skip_memory:
            memory(browser)
    finally:
        browser.close()
