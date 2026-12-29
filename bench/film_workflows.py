"""另录一次五个可见的页面变化，演示素材不参与十轮基准统计。"""
import base64
import json
import threading
import time
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from http.server import ThreadingHTTPServer

import websocket

from client import Browser, Client, ROOT
from record import record
from workflows import APPS, Site, perform, prepare

SCENES = ("docs", "issues", "pages", "cart", "report")


# 按实测任务使用相同的 MCP 操作，只从独立测试标签采集画面。
def film(client, browser, base, task, folder):
    tabs = prepare(client, base, task)
    row = dict(task=task, app=client.app, steps=[], ok=False)
    try:
        with urllib.request.urlopen(browser.url + "/json/list", timeout=5) as response:
            page = next(p for p in json.load(response) if p["url"] == base + task and p["type"] == "page")
        ready = threading.Event()
        stop = threading.Event()
        frames = []
        with ThreadPoolExecutor(1) as pool:
            sock = websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True, timeout=5)
            video = pool.submit(record, sock, frames, ready, stop)
            try:
                if not ready.wait(6):
                    if video.done():
                        video.result()
                    raise TimeoutError("Chrome did not emit a frame")
                time.sleep(0.5)
                epoch = time.time()
                perform(client, tabs, row)
                time.sleep(0.4)
            finally:
                stop.set()
            video.result()
        # 快速点击可能在相邻绘制帧之间结束，停表后再采一次最终页面。
        with closing(websocket.create_connection(page["webSocketDebuggerUrl"], suppress_origin=True, timeout=5)) as final:
            final.send(json.dumps(dict(id=1, method="Emulation.setDeviceMetricsOverride",
                                       params=dict(width=864, height=696, deviceScaleFactor=1, mobile=False))))
            reply = json.loads(final.recv())
            if "error" in reply:
                raise RuntimeError(reply["error"])
            final.send(json.dumps(dict(id=2, method="Page.captureScreenshot", params=dict(format="png"))))
            frame = json.loads(final.recv())["result"]["data"]
            frames.append((time.time(), frame))
        # 浏览器编码结束顺序可能不同于实际绘制顺序。
        frames.sort(key=lambda item: item[0])
        row["frame_ms"] = [round((ts - epoch)*1000, 3) for ts, _ in frames]
        for i, (_, png) in enumerate(frames):
            (folder / f"{task}-{client.app}-{i:04}.png").write_bytes(base64.b64decode(png))
        print(task, client.app, row["ok"], row["ms"], len(frames), flush=True)
        return row
    finally:
        client.call("close_page", pageId=tabs[0])


# 分开录制以避免资源争用，回放时按每个任务的第一条命令对齐。
def run():
    folder = ROOT / ".playwright-mcp" / ("workflows-" + uuid.uuid4().hex[:10])
    folder.mkdir(parents=True)
    rows = {}
    with ExitStack() as stack:
        server = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), Site))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        stack.callback(server.shutdown)
        base = f"http://127.0.0.1:{server.server_port}/"
        for app in APPS:
            with closing(Browser()) as browser, closing(Client(app, browser, uuid.uuid4().hex)) as client:
                rows[app] = {task: film(client, browser, base, task, folder) for task in SCENES}
    (folder / "clips.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf8")
    print(folder)


if __name__ == "__main__":
    run()
