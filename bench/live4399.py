"""4399 公开详情页配对测试。仅显式传入 --live 才访问网站。"""
import argparse
import hashlib
import json
import platform
import random
import subprocess
import uuid
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path

from client import Browser, Client, EXE, NODE, NOW, ROOT
from compare import page_id

PAGES = {
    242276: "俄罗斯方块无尽版", 256234: "方块堆成沙2", 248637: "堆叠俄罗斯方块",
    246344: "方块拼图", 247881: "六角形俄罗斯方块", 251108: "俄罗斯方块滑动3",
    257223: "木制方块消除", 250243: "反向消除方块", 268925: "数独方块爆炸",
    251173: "方块连线消除",
}
SEED = 4399
READ = """() => {
  const nav = performance.getEntriesByType('navigation')[0];
  return [document.title, location.href,
          document.body.innerText.split('介绍：')[1]?.trim().slice(0, 94),
          document.readyState, nav.loadEventEnd, nav.responseStart];
}"""


# 使用同一固定种子，十轮中每页恰好处于每个位置一次，双方各先跑五轮。
def schedule():
    rng = random.Random(SEED)
    pages = list(PAGES)
    rng.shuffle(pages)
    offsets = list(range(len(pages)))
    rng.shuffle(offsets)
    for i, offset in enumerate(offsets):
        order = ("bt", "official") if i % 2 == 0 else ("official", "bt")
        yield i + 1, order, pages[offset:] + pages[:offset]


# 只解析协议包装，双方执行的页面函数完全相同。
def decode(app, text):
    if app == "official":
        text = text.split("```json", 1)[1].split("```", 1)[0]
    return json.loads(text)


# 计时从发送导航请求前开始，到 MCP 返回页面读数为止；失败也写入记录。
def visit(client, tab, game):
    url = f"https://www.4399.com/flash/{game}.htm"
    options = {"waitUntil": "load"} if client.app == "bt" else {"timeout": 15000}
    row = dict(app=client.app, game=game, ok=False)
    split = None
    start = NOW()
    try:
        client.call("navigate_page", pageId=tab, type="url", url=url, **options)
        split = NOW()
        text = client.call("evaluate_script", pageId=tab, function=READ)
        end = NOW()
    except Exception as exc:
        row.update(ms=round((NOW()-start)*1000, 3), error=type(exc).__name__,
                   stage="navigate_page" if split is None else "evaluate_script")
        # 仅记录可公开的超时类别，避免写入网页内容或本机路径。
        for reason in ("Navigation timeout waiting for load", "Navigation timeout waiting for document commit",
                       "Navigation timeout", "TimeoutError", "net::ERR_TIMED_OUT"):
            if reason in str(exc):
                row["reason"] = reason
                break
        return row
    row.update(ms=round((end-start)*1000, 3), nav_ms=round((split-start)*1000, 3),
               read_ms=round((end-split)*1000, 3))
    try:
        title, href, intro, state, load, first = decode(client.app, text)
        payload = json.dumps([title, href, intro], ensure_ascii=False, separators=(",", ":"))
        row.update(sha256=hashlib.sha256(payload.encode()).hexdigest(),
                   load_ms=load, first_byte_ms=first, chars=len(intro or ""),
                   ok=bool(title.startswith(PAGES[game]+"_") and href == url and intro
                           and state == "complete" and load > 0))
    except (ValueError, IndexError, TypeError, AttributeError) as exc:
        row["error"] = type(exc).__name__
    return row


# 每轮分别启动两个独立配置，握手、标签创建和空白页预热不计时。
def pair(number, order, pages, out):
    sessions = {}
    with ExitStack() as stack:
        for app in order:
            browser = Browser()
            stack.callback(browser.close)
            client = Client(app, browser, uuid.uuid4().hex)
            stack.callback(client.close)
            client.call("list_pages")
            tab = page_id(client.call("new_page", url="about:blank", background=False))
            client.call("evaluate_script", pageId=tab, function="() => document.readyState")
            sessions[app] = (client, tab)
            out["chrome"] = browser.version
            out[app] = client.info["serverInfo"]["version"]
        for pos, game in enumerate(pages, 1):
            for app in order:
                row = visit(*sessions[app], game)
                row.update(round=number, position=pos)
                out["reads"].append(row)
                print(number, pos, app, game, row["ms"], row["ok"], row.get("error", ""))
        for client, tab in sessions.values():
            client.call("close_page", pageId=tab)


# 每条读取记录独占一行，便于逐页核对和比较版本。
def save(data, path):
    meta = {k: v for k, v in data.items() if k != "reads"}
    rows = ",\n".join("    " + json.dumps(r) for r in data["reads"])
    body = json.dumps(meta, indent=2)[:-2] + ',\n  "reads": [\n' + rows + "\n  ]\n}\n"
    path.write_text(body, encoding="utf8", newline="\n")


# 逐轮保存，默认输出到忽略目录，保留仓库中发布的样本。
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", required=True)
    parser.add_argument("--out", type=Path, default=ROOT/".playwright-mcp/live4399.json")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    data = dict(seed=SEED, started_utc=datetime.now(timezone.utc).isoformat(),
                os=platform.platform(), python=platform.python_version(),
                node=subprocess.check_output([NODE, "-v"], text=True).strip(),
                exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(), reads=[])
    for number, order, pages in schedule():
        try:
            pair(number, order, pages, data)
        finally:
            save(data, args.out)


if __name__ == "__main__":
    main()
