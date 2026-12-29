"""在不同规模的订单页比较快照、末行点击和 PNG 截图。"""
import argparse
import base64
import hashlib
import io
import json
import platform
import subprocess
import threading
import uuid
from contextlib import closing
from http.server import ThreadingHTTPServer
from statistics import mean

import tiktoken
from PIL import Image

from client import Browser, Client, EXE, MCP, NODE, ROOT
from compare import Handler, controls, page_id, timed

SIZES = (25, 250, 1000)
OUTPUT = ROOT / ".playwright-mcp/scale.json"
PUBLISHED = ROOT / "results/scale.json"


# 每行使用独立按钮，只有实际点击后才在页面上显示回执。
def orders(size):
    rows = "".join(
        f'<tr><td>ORDER-{i:04}</td><td>{i * 7}.99</td><td>Paid</td>'
        f'<td><button onclick="receipt.textContent=this.name" name="ORDER-{i:04}">'
        f'Edit{i:04}</button></td></tr>' for i in range(1, size + 1)
    )
    return ('<!doctype html><meta charset=utf-8><title>Orders</title>'
            '<style>html{scrollbar-width:none}body{font:16px Arial}td{padding:3px 20px}</style>'
            '<output id="receipt">Select an order</output><table>'
            '<tr><th>Order</th><th>Price</th><th>Status</th><th>Action</th></tr>'
            + rows + '</table>').encode()


class Orders(Handler):
    pages = {f"/{n}": orders(n) for n in SIZES}

    # 固定返回本地内容，每次打开都禁用缓存。
    def do_GET(self):
        body = self.pages.get(self.path, b"")
        self.send_response(200 if body else 404)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


# 在点击导致滚动前截取首屏，比较解码后的像素，排除 PNG 压缩差异。
def capture(client, target, row):
    blocks = timed(row, "png_ms", client.rpc, "tools/call",
                   dict(name="take_screenshot", arguments=dict(format="png", **target)))["content"]
    image = next(b for b in blocks if b["type"] == "image")
    png = base64.b64decode(image["data"], validate=True)
    with Image.open(io.BytesIO(png), formats=["PNG"]) as view:
        row["png_bytes"] = len(png)
        row["viewport"] = view.size
        row["rgb_sha256"] = hashlib.sha256(view.convert("RGB").tobytes()).hexdigest()


# 每次只测一个工具，截图解码和分词均放在计时区间外。
def measure(client, url, row, enc):
    size = row["rows"]
    bt = client.app == "bt"
    pid = page_id(client.call("new_page", url="about:blank", **({"background": False} if bt else {})))
    target = {} if bt else {"pageId": pid}
    try:
        client.call("navigate_page", type="url", url=url, **target, **({"waitUntil": "load"} if bt else {}))
        snap = timed(row, "snapshot_ms", client.call, "take_snapshot", **target)
        buttons = controls(snap)
        row["found"] = sum(f"Edit{i:04}" in buttons for i in range(1, size + 1))
        row["tokens"] = len(enc.encode(snap))
        capture(client, target, row)
        uid = buttons[f"Edit{size:04}"]
        timed(row, "click_ms", client.call, "click", uid=uid, **target)
        result = timed(row, "read_ms", client.call, "evaluate_script",
                       function="()=>document.getElementById('receipt').textContent", **target)
        if not bt:
            result = result.split("```json", 1)[1].split("```", 1)[0]
        row["receipt"] = json.loads(result)
        row["ok"] = row["receipt"] == f"ORDER-{size:04}" and row["found"] == size
    finally:
        client.call("close_page", pageId=pid)


# 每端每轮新建专用 Chrome，轮换工具和页面顺序，平衡首次截图开销。
def collect(rounds):
    enc = tiktoken.get_encoding("o200k_base")
    records = []
    data = dict(os=platform.platform(), node=subprocess.check_output([NODE, "-v"], text=True).strip(),
                official=json.loads((MCP / "package.json").read_text(encoding="utf-8"))["version"],
                exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(), tokenizer=enc.name,
                rounds=rounds, records=records)
    with ThreadingHTTPServer(("127.0.0.1", 0), Orders) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for i in range(rounds):
                for app in (("bt", "official") if i % 2 == 0 else ("official", "bt")):
                    with closing(Browser()) as browser:
                        data["chrome"] = browser.version
                        with closing(Client(app, browser, uuid.uuid4().hex)) as client:
                            client.call("list_pages")
                            for n in SIZES[i % 3:] + SIZES[:i % 3]:
                                row = dict(round=i + 1, app=app, rows=n, ok=False)
                                try:
                                    measure(client, f"http://127.0.0.1:{server.server_port}/{n}", row, enc)
                                except Exception as exc:
                                    row["error"] = f"{type(exc).__name__}: {exc}"[:240]
                                records.append(row)
                                print(i + 1, app, n, row.get("receipt"), row.get("error", ""), flush=True)
                                OUTPUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        finally:
            server.shutdown()
    return data


# 按相同轮次配对，单列失败和截图差异，节省比例从未取整的均值计算。
def report(data):
    for size in SIZES:
        rows = [r for r in data["records"] if r["rows"] == size]
        google, bt = [{r["round"]: r for r in rows if r["app"] == app and r["ok"]}
                      for app in ("official", "bt")]
        pairs = google.keys() & bt.keys()
        print(size, "rows | complete pairs", len(pairs), "/", data["rounds"],
              "| matching pixels", sum(google[i]["rgb_sha256"] == bt[i]["rgb_sha256"]
                                       and google[i]["viewport"] == bt[i]["viewport"] for i in pairs))
        if not pairs:
            continue
        for side in (google, bt):
            for i in pairs:
                side[i]["four_calls_ms"] = sum(side[i][k] for k in
                                                ("snapshot_ms", "png_ms", "click_ms", "read_ms"))
        for key in ("snapshot_ms", "tokens", "click_ms", "read_ms", "png_ms", "png_bytes", "four_calls_ms"):
            a, b = (mean(side[i][key] for i in pairs) for side in (google, bt))
            direction = "less" if b < a else "more" if b > a else "unchanged"
            print(f"{key:14} {a:.3f} -> {b:.3f}  {abs(a-b):.3f} {direction} ({abs(a-b)/a:.1%})")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--rounds", type=int, default=12)
    args = parser.parse_args()
    report(collect(args.rounds) if args.live else json.loads(PUBLISHED.read_text(encoding="utf-8")))
