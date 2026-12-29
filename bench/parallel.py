"""多个 MCP 进程在同一个 Chrome 中同时读、点、核对各自的计数器。"""
import argparse
import hashlib
import json
import platform
import subprocess
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack, closing
from statistics import mean

from client import Browser, Client, EXE, MCP, NODE, NOW, ROOT
from compare import controls, page_id
from memory import sample

OUTPUT = ROOT / ".playwright-mcp/parallel.json"
PUBLISHED = ROOT / "results/parallel.json"
COUNTS = (1, 5, 10)


# 给各客户端绑定独立的标签和计数器，初始化不计时。
def prepare(client, index):
    pid = page_id(client.call("new_page", url="about:blank"))
    name = f"Agent{index:02}"
    html = (f'<button onclick="counter.value++">{name}</button>'
            '<output id="counter">0</output>')
    client.call("evaluate_script", pageId=pid,
                function=f"()=>{{document.body.innerHTML={json.dumps(html)}}}")
    return client, pid, name


# 从本次快照选择自己的按钮，返回真实标签和递增计数。
def work(job):
    client, pid, name = job
    try:
        snap = client.call("take_snapshot", pageId=pid)
        client.call("click", pageId=pid, uid=controls(snap)[name])
        text = client.call("evaluate_script", pageId=pid, function=(
            "()=>document.querySelector('button').textContent+'='+document.getElementById('counter').value"))
        if client.app == "official":
            text = text.split("```json", 1)[1].split("```", 1)[0]
        return json.loads(text)
    except Exception as exc:
        return f"{type(exc).__name__}: {exc}"[:180]


# 等本批所有进程完成后再开始下一批，内存采样放在计时区间外。
def session(app, count, series, data):
    with ExitStack() as stack:
        browser = stack.enter_context(closing(Browser()))
        data["chrome"] = browser.version
        group = uuid.uuid4().hex
        clients = [stack.enter_context(closing(Client(app, browser, group))) for _ in range(count)]
        jobs = [prepare(client, i) for i, client in enumerate(clients)]
        pool = stack.enter_context(ThreadPoolExecutor(count))
        for batch in range(1, 6):
            start = NOW()
            values = list(pool.map(work, jobs))
            ms = round((NOW() - start) * 1000, 3)
            expected = [f"{name}={batch}" for _, _, name in jobs]
            row = dict(app=app, count=count, series=series, batch=batch, ms=ms,
                       values=values, ok=values == expected, private_bytes=sample([c.p.pid for c in clients])[1])
            data["records"].append(row)
            print(app, count, series, batch, ms, values, flush=True)
            OUTPUT.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


# 每档分别以两种顺序运行，所有进程共享该组专属浏览器。
def collect():
    data = dict(os=platform.platform(), node=subprocess.check_output([NODE, "-v"], text=True).strip(),
                official=json.loads((MCP / "package.json").read_text(encoding="utf-8"))["version"],
                exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(), records=[])
    for count in COUNTS:
        for series, order in enumerate([("bt", "official"), ("official", "bt")], 1):
            for app in order:
                session(app, count, series, data)
    return data


# 分别报告任务成功率、批次平均耗时和批次结束后的内存读数。
def report(data):
    for n in COUNTS:
        for app in ("official", "bt"):
            rows = [r for r in data["records"] if r["count"] == n and r["app"] == app]
            if rows:
                print(n, app, "batches ok", sum(r["ok"] for r in rows), "/", len(rows),
                      "mean ms", round(mean(r["ms"] for r in rows), 3),
                      "range ms", min(r["ms"] for r in rows), max(r["ms"] for r in rows),
                      "mean MB", round(mean(r["private_bytes"] for r in rows) / 1e6, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    report(collect() if parser.parse_args().live else json.loads(PUBLISHED.read_text(encoding="utf-8")))
