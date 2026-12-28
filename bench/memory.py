import concurrent.futures as futures
import json
import time
import uuid

import psutil
from client import Browser, Client, NOW, ROOT


# 对进程树去重，单列专用 Chrome；私有字节与工作集使用同一采样时刻。
def sample(roots):
    unique = {}
    for pid in roots:
        try:
            root = psutil.Process(pid)
            for p in [root] + root.children(recursive=True):
                if p.pid not in unique:
                    unique[p.pid] = p.memory_info()
        except psutil.NoSuchProcess:
            continue
    return [len(unique), sum(p.private for p in unique.values()), sum(p.rss for p in unique.values())]


# 首次工具调用成功后再开始计时，记录并发连接的成功数。
def measure(b, app, n, seconds, log):
    group = uuid.uuid4().hex
    clients = []

    # 同时启动一个客户端并读取页面。
    def connect(_):
        c = Client(app, b, group)
        try:
            c.call("list_pages")
            return c
        except Exception:
            c.close()
            raise

    try:
        with futures.ThreadPoolExecutor(n) as pool:
            tasks = [pool.submit(connect, i) for i in range(n)]
            for task in tasks:
                try:
                    clients.append(task.result())
                except Exception as e:
                    print(type(e).__name__, str(e)[:150])
        start = NOW()
        print(app, n, "connected", len(clients), flush=True)
        for i in range(seconds + 1):
            time.sleep(max(0, start + i - NOW()))
            row = dict(app=app, count=n, connected=len(clients), sec=round(NOW()-start, 3),
                       mcp=sample([c.p.pid for c in clients]), chrome=sample([b.proc.pid]))
            log.write(json.dumps(row) + "\n")
            log.flush()
    finally:
        for c in clients:
            c.close()


# 分组串行测量，避免两种实现共享客户端进程树。
def memory(b, seconds=60):
    with (ROOT / "results/processes.jsonl").open("w") as log:
        for n in (1, 5, 10):
            for app in ("bt", "official"):
                measure(b, app, n, seconds, log)


if __name__ == "__main__":
    browser = Browser()
    try:
        print(browser.version)
        memory(browser)
    finally:
        browser.close()
