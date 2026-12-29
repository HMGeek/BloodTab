"""用有延迟的图片和 defer 脚本观察真实 Chrome 的导航完成时机。"""
import json
import threading
import time
import uuid
from contextlib import ExitStack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from client import Browser, Client, NOW
from compare import page_id


class Handler(BaseHTTPRequestHandler):
    # 页面标题先由延迟脚本修改，图片再推迟 load 事件。
    def do_GET(self):
        if self.path == "/script.js":
            time.sleep(.35)
            mime, body = "text/javascript", b"document.title='ready'"
        elif self.path == "/slow.svg":
            time.sleep(17)
            mime, body = "image/svg+xml", b'<svg xmlns="http://www.w3.org/2000/svg"/>'
        else:
            mime = "text/html"
            body = (b'<title>pending</title><script defer src="/script.js"></script>'
                    b'<p>order BT-42</p><img src="/slow.svg">')
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            return

    # 只输出测量结果。
    def log_message(self, *args):
        return


# 输出默认和严格等待模式的耗时、文档内容及事件时间，保留错误。
def run():
    with ExitStack() as stack:
        server = stack.enter_context(ThreadingHTTPServer(("127.0.0.1", 0), Handler))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        stack.callback(server.shutdown)
        browser = Browser()
        stack.callback(browser.close)
        client = Client("bt", browser, uuid.uuid4().hex)
        stack.callback(client.close)
        url = f"http://127.0.0.1:{server.server_port}/"
        tab = page_id(client.call("new_page", url="about:blank"))
        cases = [{}, {"waitUntil": "load"}]
        if client.info["serverInfo"]["version"] != "0.1.0":
            cases.append({"waitUntil": "load", "timeout": 22000})
        for options in cases:
            row = dict(version=client.info["serverInfo"]["version"], options=options)
            start = NOW()
            try:
                client.call("navigate_page", pageId=tab, url=url, **options)
            except RuntimeError as exc:
                row["error"] = str(exc)
            row["ms"] = round((NOW()-start)*1000, 2)
            row["page"] = json.loads(client.call("evaluate_script", pageId=tab, function="""() => {
              const n = performance.getEntriesByType('navigation')[0];
              return {title:document.title, text:document.body.innerText,
                      dom:n.domContentLoadedEventEnd, load:n.loadEventEnd};
            }"""))
            print(json.dumps(row), flush=True)
        client.call("close_page", pageId=tab)


if __name__ == "__main__":
    run()
