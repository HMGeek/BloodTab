"""同步录制两个独立 Chrome 实例的订单页，保留原始画面时间戳和 MCP 读数。"""
import base64
import json
import threading
import time
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import websocket

from client import Browser, Client, EXE, MCP, NOW, ROOT
from compare import controls, page_id

PAGE = Path(__file__).with_name("orders.html").read_bytes()
APPS = ("official", "bt")
OUTPUT = ROOT / ".playwright-mcp" / ("orders-" + uuid.uuid4().hex[:10])


class Orders(BaseHTTPRequestHandler):
    # 两边从同一地址加载完全相同的本地页面。
    def do_GET(self):
        self.send_response(200 if self.path == "/" else 404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        if self.path == "/":
            self.wfile.write(PAGE)

    # 录制日志只保留工具调用数据。
    def log_message(self, *args):
        return


# 单独监听测试页的画面变化，绝不读取日常浏览器的窗口。
def record(sock, frames, ready, stop):
    options = dict(width=864, height=696, deviceScaleFactor=1, mobile=False)
    sock.send(json.dumps(dict(id=1, method="Emulation.setDeviceMetricsOverride", params=options)))
    sock.send(json.dumps(dict(id=2, method="Page.startScreencast", params=dict(format="png", everyNthFrame=1))))
    sock.settimeout(0.5)
    try:
        while not stop.is_set():
            try:
                event = json.loads(sock.recv())
            except websocket.WebSocketTimeoutException:
                continue
            if "error" in event:
                raise RuntimeError(event["error"])
            if event.get("method") != "Page.screencastFrame":
                continue
            params = event["params"]
            frames.append((params["metadata"]["timestamp"], params["data"]))
            sock.send(json.dumps(dict(id=2 + len(frames), method="Page.screencastFrameAck",
                                      params=dict(sessionId=params["sessionId"]))))
            ready.set()
    finally:
        sock.close()


# 每笔都重新识别输入框与按钮，按相同顺序发出四个 MCP 调用。
def orders(client, pid, barrier, start):
    results = []
    barrier.wait(timeout=10)
    offset = (NOW() - start["tick"]) * 1000
    for n in range(101, 111):
        code = f"BT-{n}"
        snap = client.call("take_snapshot", pageId=pid)
        ids = controls(snap)
        client.call("fill", pageId=pid, uid=ids["Order ID"], value=code)
        client.call("click", pageId=pid, uid=ids["Save"])
        text = client.call("evaluate_script", pageId=pid, function=(
            f"()=>[document.getElementById('{code}').innerText,document.querySelector('output').value]"))
        end = round((NOW() - start["tick"]) * 1000, 3)
        if client.app == "official":
            text = text.split("```json", 1)[1].split("```", 1)[0]
        results.append(dict(order=code, returned=json.loads(text), elapsed_ms=end))
    return dict(start_ms=round(offset, 3), orders=results, end_ms=end)


# 两端就绪后统一起跑，最后一次读回结果即为各自终点。
def run():
    OUTPUT.mkdir(parents=True)
    frames = {app: [] for app in APPS}
    start = {}
    jobs = {}
    videos = []
    stop = threading.Event()

    # 分别记录精确计时和 Chrome 画面时间戳使用的时钟。
    def mark():
        start.update(epoch=time.time(), tick=NOW())

    with ExitStack() as stack:
        server = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), Orders))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        stack.callback(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}/"
        pool = stack.enter_context(ThreadPoolExecutor(4))
        stack.callback(stop.set)
        for app in APPS:
            browser = stack.enter_context(closing(Browser()))
            client = stack.enter_context(closing(Client(app, browser, uuid.uuid4().hex)))
            pid = page_id(client.call("new_page", url="about:blank",
                                      **({"background": False} if app == "bt" else {})))
            client.call("navigate_page", pageId=pid, type="url", url=url,
                        **({"waitUntil": "load"} if app == "bt" else {}))
            with urllib.request.urlopen(browser.url + "/json/list", timeout=5) as response:
                tab = next(p for p in json.load(response) if p["url"] == url and p["type"] == "page")
            sock = websocket.create_connection(tab["webSocketDebuggerUrl"], suppress_origin=True, timeout=5)
            ready = threading.Event()
            videos.append(pool.submit(record, sock, frames[app], ready, stop))
            if not ready.wait(6):
                if videos[-1].done():
                    videos[-1].result()
                raise TimeoutError("No Chrome frames")
            jobs[app] = (client, pid)
        time.sleep(1)
        barrier = threading.Barrier(2, action=mark)
        runs = {a: pool.submit(orders, *jobs[a], barrier, start) for a in APPS}
        results = {a: job.result() for a, job in runs.items()}
        time.sleep(1)
        stop.set()
        for video in videos:
            video.result()
        for app, (client, pid) in jobs.items():
            client.call("close_page", pageId=pid)
            results[app]["frame_ms"] = [round((ts - start["epoch"]) * 1000, 3) for ts, _ in frames[app]]
            for i, (_, png) in enumerate(frames[app]):
                (OUTPUT / f"{app}-{i:04}.png").write_bytes(base64.b64decode(png))
            print(app, results[app]["start_ms"], results[app]["orders"][-1], len(frames[app]), "frames")
        data = dict(chrome=browser.version, official=json.loads((MCP / "package.json").read_text(
            encoding="utf-8"))["version"], exe_bytes=EXE.stat().st_size, results=results)
        (OUTPUT / "record.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        print(OUTPUT)


if __name__ == "__main__":
    run()
