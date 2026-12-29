"""在 Playwright 的公开 TodoMVC 页面执行成对的 MCP 操作。"""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import platform
import re
import subprocess
import uuid

from client import Browser, Client, EXE, NODE, NOW, ROOT
from compare import page_id

URL = "https://demo.playwright.dev/todomvc/"
ITEMS = ["Plan", "Build", "Ship"]
READ = """() => Array.from(document.querySelectorAll('.todo-list li'),
    el => [el.querySelector('label').textContent, el.querySelector('input').checked])"""


# 用同一组操作和同一条只读脚本检查最终页面，计时不含结果解析。
def task(c, tab, row):
    steps = row["steps"]

    # 每次 MCP 往返都计时，包括失败的调用。
    def call(tool, **args):
        row["stage"] = tool
        start = NOW()
        try:
            return c.call(tool, pageId=tab, **args)
        finally:
            steps.append([tool, round(1000*(NOW()-start), 3)])

    start = NOW()
    try:
        initial = call("take_snapshot")
        field = re.search(r'([\d_]+) textbox "What needs to be done\?"', initial)[1]
        for item in ITEMS:
            call("fill", uid=field, value=item)
            call("press_key", key="Enter")
        added = call("take_snapshot")
        boxes = re.findall(r'([\d_]+) checkbox "Toggle Todo"', added)
        row["added"] = re.findall(r'"(Plan|Build|Ship)"', added)
        call("click", uid=boxes[2])
        marked = call("take_snapshot")
        clear = re.search(r'([\d_]+) button "Clear completed"', marked)[1]
        call("click", uid=clear)
        text = call("evaluate_script", function=READ)
    finally:
        row["ms"] = round(1000*(NOW()-start), 3)
    row["stage"] = "readback"
    if c.app == "official":
        text = text.split("```json", 1)[1].split("```", 1)[0]
    row["remaining"] = json.loads(text)
    row["ok"] = (len(boxes) == 3 and row["added"] == ITEMS
                 and row["remaining"] == [["Plan", False], ["Build", False]])
    if row["ok"]:
        row.pop("stage")


# 每次新建浏览器配置，页面加载单独计时。失败不重试。
def trial(app, number, data):
    row = dict(round=number, app=app, ok=False, stage="setup", steps=[])
    data["runs"].append(row)
    try:
        with ExitStack() as stack:
            browser = Browser()
            stack.callback(browser.close)
            data["chrome"] = browser.version
            c = Client(app, browser, uuid.uuid4().hex)
            stack.callback(c.close)
            data[app] = c.info["serverInfo"]["version"]
            tab = page_id(c.call("new_page", url="about:blank", background=False))
            row["stage"] = "navigation"
            options = {"waitUntil": "load"} if app == "bt" else {}
            start = NOW()
            try:
                c.call("navigate_page", type="url", url=URL, pageId=tab, timeout=15000, **options)
            finally:
                row["load_ms"] = round(1000*(NOW()-start), 3)
            task(c, tab, row)
    except Exception as exc:
        row.update(ok=False, error=type(exc).__name__)
        row.setdefault("stage", "cleanup")
    print(number, app, row["ok"], row.get("ms"), row.get("stage", ""), row.get("error", ""))


# 先后顺序交替，保存每次结果，默认不覆盖已发布数据。
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", required=True)
    parser.parse_args()
    dest = ROOT/".playwright-mcp/todomvc.json"
    dest.parent.mkdir(exist_ok=True)
    data = dict(url=URL, started_utc=datetime.now(timezone.utc).isoformat(),
                os=platform.platform(), python=platform.python_version(),
                node=subprocess.check_output([NODE, "-v"], text=True).strip(),
                exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(), runs=[])
    for n in range(1, 11):
        for app in (("bt", "official") if n % 2 else ("official", "bt")):
            trial(app, n, data)
            meta = {k: v for k, v in data.items() if k != "runs"}
            rows = ",\n".join("    " + json.dumps(r) for r in data["runs"])
            body = json.dumps(meta, indent=2)[:-2] + ',\n  "runs": [\n' + rows + "\n  ]\n}\n"
            dest.write_text(body, encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
