import argparse
import concurrent.futures
import json
import time
import uuid
from pathlib import Path
from types import SimpleNamespace

from client import Client, ROOT


# 使用 Chrome 交互授权端点并发发起五次真实 MCP 请求。
def measure(app, file):
    port, endpoint = file.read_text().splitlines()[:2]
    b = SimpleNamespace(url=None, ws=f"ws://127.0.0.1:{port}{endpoint}", port=port, file=file)
    group = uuid.uuid4().hex
    clients = []
    start = time.perf_counter()

    # 返回每个客户端的成功状态，不记录标签内容和授权端点。
    def request(i):
        try:
            c = Client(app, b, group)
            clients.append(c)
            c.call("list_pages")
            status = "ok"
        except Exception as e:
            status = type(e).__name__
        return dict(client=i, status=status, elapsed=round(time.perf_counter()-start, 3))

    try:
        with concurrent.futures.ThreadPoolExecutor(5) as pool:
            rows = list(pool.map(request, range(5)))
            print(json.dumps(rows))
            (ROOT/"results"/f"permission-{app}.json").write_text(json.dumps(rows,indent=2)+"\n")
            time.sleep(2)
    finally:
        for c in clients:
            c.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("app", choices=["bt", "official"])
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    measure(args.app, args.file)
