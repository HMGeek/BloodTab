"""在固定的本地网页上对比两种 MCP 的八种浏览器任务。"""
import argparse
import hashlib
import json
import re
import threading
import time
import uuid
from contextlib import closing
from http.server import ThreadingHTTPServer
from pathlib import Path
from statistics import mean

from client import Browser, Client, EXE, MCP, NOW, ROOT
from compare import Handler, controls, page_id
from scale import capture

HTML = Path(__file__).with_suffix(".html").read_bytes()
APPS = ("official", "bt")
EXPECTED = {
    "docs": "Ctrl + Shift + E",
    "issues": ["#211 Export timeout", "#209 Offline sync", "#212 Text clipping", "#207 Keyboard focus"],
    "pages": [62, 25, 90, 81, 39, 17, 46, 84, 21, 79, 31, 65],
    "fare": [["North", 135], ["Coast", 129], ["West", 141]],
    "report": "1,284 visits",
    "cart": ["1 bag · 2 mugs · Shipping $0", "$54"],
    "extract": [[f"Release {i}", f"/release/{i}"] for i in (1, 8, 15, 22, 29, 36, 43, 50, 57)],
    "theme": "night",
}


class Site(Handler):
    # 测试只使用本机页面，不请求外部服务。
    def do_GET(self):
        if self.path == "/favicon.ico":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(HTML)


# 等待双方都完成页面加载，准备阶段不计入任务时间。
def prepare(client, base, task):
    tabs = []
    for route in (["fare?0", "fare?1", "fare?2"] if task == "fare" else [task]):
        args = {"waitUntil": "load", "background": False} if client.app == "bt" else {}
        tabs.append(page_id(client.call("new_page", url=base + route, **args)))
    return tabs


# 计算从第一次发出任务指令到最后一次读回的用时，逐步保留往返记录。
def perform(client, tabs, row):
    task = row["task"]
    steps = row["steps"]
    tab = tabs[0]

    # 即使某一步出错也记录该次调用和耗时。
    def call(tool, **args):
        if tool != "list_pages":
            args["pageId"] = tab
        before = NOW()
        try:
            return client.call(tool, **args)
        finally:
            steps.append([tool, round((NOW() - before) * 1000, 3)])

    # 两边使用完全相同的只读表达式，由调用方解析返回的 JSON。
    def read(expr):
        text = call("evaluate_script", function="() => " + expr)
        if client.app == "official":
            text = text.split("```json", 1)[1].split("```", 1)[0]
        return json.loads(text)

    # 只使用最新页面快照中该工具自己返回的定位编号。
    def click(name):
        call("click", uid=controls(call("take_snapshot"))[name])

    start = NOW()
    try:
        if task == "docs":
            field = controls(call("take_snapshot"))["Search docs"]
            call("fill", uid=field, value="workspace")
            call("press_key", key="Enter")
            snapshot = call("take_snapshot")
            uid = re.search(r'([\d_]+) link "Export a workspace"', snapshot)[1]
            call("click", uid=uid)
            call("wait_for", text=["Choose Settings"], timeout=5000)
            row["value"] = re.search(r'"(Ctrl [^"]+)"', call("take_snapshot"))[1]
        elif task == "issues":
            click("Open only")
            click("Most votes")
            row["value"] = re.findall(r'"(#[0-9]+ [^"]+)"', call("take_snapshot"))
        elif task == "pages":
            values = []
            for page in range(3):
                if page:
                    click("Next page")
                values.extend(map(int, re.findall(r'"\$(\d+)"', call("take_snapshot"))))
            row.update(value=values, total=sum(values))
        elif task == "fare":
            listing = call("list_pages")
            offers = []
            for tab in tabs:
                if not re.search(rf"(?m)^{tab}(?:\*|:|\s)", listing):
                    raise ValueError("Quote tab missing from list")
                call("select_page")
                snapshot = call("take_snapshot")
                name = re.search(r'heading "([^"]+)"', snapshot)[1]
                price, fee = map(int, re.findall(r'"\$(\d+)"', snapshot))
                offers.append([name, price+fee])
            row.update(value=offers, cheapest=min(offers, key=lambda item: item[1]))
        elif task == "report":
            click("Run report")
            call("wait_for", text=["Report complete"], timeout=5000)
            row["value"] = re.search(r'"([\d,]+ visits)"', call("take_snapshot"))[1]
        elif task == "cart":
            for name in ("Add bag", "Add mug", "Add mug"):
                click(name)
            row["value"] = read("[document.querySelector('section').innerText,document.querySelector('output').value]")
        elif task == "extract":
            row["value"] = read("Array.from(document.querySelectorAll('article')).filter(x=>x.lastChild.innerText==='Stable').map(x=>[x.firstChild.innerText,x.firstChild.pathname])")
        elif task == "theme":
            click("Dark mode")
            row["value"] = read("document.body.className")
            before = NOW()
            try:
                capture(client, {"pageId": tab}, row)
            finally:
                steps.append(["take_screenshot", row.get("png_ms", (NOW()-before)*1000)])
    finally:
        end = NOW()
        if task == "theme" and "png_ms" in row:
            end = before + row["png_ms"]/1000
        row["ms"] = round((end-start)*1000, 3)
    row["ok"] = row["value"] == EXPECTED[task]
    if task == "pages":
        row["ok"] = row["ok"] and row["total"] == 640
    if task == "fare":
        row["ok"] = row["ok"] and row["cheapest"] == ["Coast", 129]


# 每轮使用独立 Chrome 配置，轮换任务顺序。错误计入该任务，不补跑。
def trial(base, app, number, tasks, rows):
    with closing(Browser()) as browser, closing(Client(app, browser, uuid.uuid4().hex)) as client:
        for task in tasks:
            row = dict(round=number, app=app, task=task, steps=[], ok=False)
            rows.append(row)
            tabs = []
            try:
                tabs = prepare(client, base, task)
                time.sleep(0.5)
                perform(client, tabs, row)
            except Exception as exc:
                row["error"] = type(exc).__name__ + ": " + str(exc)[:160]
            finally:
                for tab in tabs:
                    client.call("close_page", pageId=tab)
            print(number, app, task, row["ok"], row.get("ms"), row.get("error", ""), flush=True)
        return browser.version


# 截图按成对的解码像素比较，两个工具返回不同图像时均不给通过。
def collect(rows, task):
    group = [r for r in rows if r["task"] == task]
    if task == "theme":
        for i in {r["round"] for r in group}:
            pair = [r for r in group if r["round"] == i]
            if len(pair) != 2 or not all(r.get("rgb_sha256") for r in pair) or len({r.get("rgb_sha256") for r in pair}) != 1:
                for r in pair:
                    r.update(ok=False, pixel_mismatch=True)
    paired = [i for i in {r["round"] for r in group} if sum(r["ok"] for r in group if r["round"] == i) == 2]
    result = {"pairs": len(paired)}
    for app in APPS:
        own = [r for r in group if r["app"] == app]
        times = [r["ms"] for r in own if r["round"] in paired]
        result[app] = dict(success=sum(r["ok"] for r in own), mean_ms=round(mean(times), 3) if times else None)
    return result


# 保留可读的汇总和每次任务的完整步骤，每条记录占一行，方便查看差异。
def save_results(output, data):
    header = {key: value for key, value in data.items() if key != "runs"}
    lines = [f'  "{key}": {json.dumps(value, ensure_ascii=False)}' for key, value in header.items()]
    rows = [json.dumps(row, ensure_ascii=False) for row in data["runs"]]
    lines.append('  "runs": [\n    ' + ',\n    '.join(rows) + '\n  ]')
    output.write_text("{\n" + ",\n".join(lines) + "\n}\n", encoding="utf8")


# 默认复测十轮，试跑结果只写入临时目录。
def run(rounds, output):
    rows = []
    with ThreadingHTTPServer(("127.0.0.1", 0), Site) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            for i in range(rounds):
                tasks = list(EXPECTED)
                shift = i % len(tasks)
                for app in APPS[::1 if i%2 == 0 else -1]:
                    chrome = trial(f"http://127.0.0.1:{server.server_port}/", app, i+1, tasks[shift:]+tasks[:shift], rows)
        finally:
            server.shutdown()
    data = dict(chrome=chrome, chrome_devtools_mcp=json.loads((MCP/"package.json").read_text(encoding="utf8"))["version"],
                exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(), rounds=rounds,
                summary={task: collect(rows, task) for task in EXPECTED}, runs=rows)
    save_results(output, data)
    print(json.dumps(data["summary"], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    run(1 if args.pilot else 10, ROOT / (".playwright-mcp/pilot.json" if args.pilot else "results/workflows.json"))
