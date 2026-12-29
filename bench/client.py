import json
import os
from pathlib import Path
import queue
import shutil
import subprocess as sp
import threading
import time
import urllib.request
import uuid
import sys

import websocket

ROOT = Path(__file__).resolve().parents[1]
EXE = Path(os.getenv("BT_EXE", ROOT / "build" / ("bloodtab.exe" if os.name == "nt" else "bloodtab"))).resolve()
NODE = Path(shutil.which("node"))
MCP = ROOT / "build/baseline/node_modules/chrome-devtools-mcp"
CLI = MCP / "out/Default/gen/src/bin/chrome-devtools-mcp.js"

# 查找浏览器的真实安装路径，优先使用用户显式指定的可执行文件。
def browser_path(browser):
    if os.environ.get("CHROME"):
        return os.environ["CHROME"]
    if sys.platform == "darwin":
        app = {"chrome": "Google Chrome", "edge": "Microsoft Edge"}[browser]
        for root in (Path("/Applications"), Path.home() / "Applications"):
            binary = root / f"{app}.app" / "Contents" / "MacOS" / app
            if binary.is_file():
                return str(binary)
        raise FileNotFoundError(f"Cannot find {app}. Set CHROME to its executable path.")
    import winreg
    app = {"chrome": "chrome.exe", "edge": "msedge.exe"}[browser]
    key = rf"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\{app}"
    for hive in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            path = winreg.QueryValue(hive, key).strip('"')
        except FileNotFoundError:
            continue
        if Path(path).is_file():
            return path
    raise FileNotFoundError(f"Cannot find {app}. Set CHROME to its executable path.")


CHROME = browser_path(os.getenv("BT_BENCH_BROWSER", "chrome").lower())
NOW = time.perf_counter


# 为本次运行创建全新的 Chrome 配置，避免读取用户标签。
class Browser:
    # 在随机端口启动同场对照浏览器。
    def __init__(self, visible=False):
        profile = ROOT / ".playwright-mcp" / uuid.uuid4().hex
        profile.mkdir(parents=True)
        self.proc = sp.Popen([CHROME, f"--user-data-dir={profile}", "--no-first-run",
                              "--disable-default-apps", "--no-default-browser-check",
                              "--disable-background-timer-throttling", "--window-size=1280,900",
                              *(["--enable-automation"] if visible else ["--headless=new"]),
                              "--remote-debugging-port=0", "about:blank"], stderr=sp.DEVNULL)
        file = profile / "DevToolsActivePort"
        self.file = file
        for _ in range(150):
            if file.exists() and len(file.read_text().splitlines()) >= 2:
                break
            time.sleep(.1)
        self.port = file.read_text().splitlines()[0]
        self.url = "http://127.0.0.1:" + self.port
        with urllib.request.urlopen(self.url + "/json/version", timeout=5) as response:
            info = json.load(response)
        self.version = info["Browser"]
        self.ws = info["webSocketDebuggerUrl"]
        self.serial = 0

    # 仅用于测试前置与回收，计时区间不保留控制连接。
    def control(self, method, **params):
        self.serial += 1
        sock = websocket.create_connection(self.ws, suppress_origin=True, timeout=8)
        try:
            sock.send(json.dumps(dict(id=self.serial, method=method, params=params)))
            while True:
                r = json.loads(sock.recv())
                if r.get("id") == self.serial:
                    return r["result"]
        finally:
            sock.close()

    # 关闭专用浏览器。
    def close(self):
        try:
            self.control("Browser.close")
        except websocket.WebSocketConnectionClosedException:
            self.proc.wait(timeout=8)


# 双方共用的逐行 JSON-RPC 客户端。
class Client:
    # 启动进程并执行标准握手。
    def __init__(self, app, browser, group, *, discovery=None):
        self.app = app
        self.seq = 0
        self.inbox = queue.Queue()
        self.start = NOW()
        opts = ["--browserUrl", browser.url] if browser.url else ["--wsEndpoint", browser.ws]
        cmd = [EXE, "mcp"] if app == "bt" else [NODE, CLI, *opts, "--no-usage-statistics", "--no-performance-crux"]
        env = dict(os.environ, BLOODTAB_PORT=browser.port, BLOODTAB_GROUP=group)
        env.pop("BLOODTAB_ACTIVE_PORT", None)
        env.pop("BLOODTAB_BROWSER", None)
        if discovery:
            env.pop("BLOODTAB_PORT")
            env["HOME" if sys.platform == "darwin" else "LOCALAPPDATA"], env["BLOODTAB_BROWSER"] = discovery
        if not browser.url:
            env["BLOODTAB_ACTIVE_PORT"] = str(browser.file)
        self.p = sp.Popen(cmd, stdin=sp.PIPE, stdout=sp.PIPE, stderr=sp.DEVNULL, env=env)
        threading.Thread(target=self.read, daemon=True).start()
        try:
            self.info = self.rpc("initialize", dict(protocolVersion="2025-06-18",
                                 clientInfo=dict(name="bt-bench", version="1"), capabilities={}))
            self.send(dict(jsonrpc="2.0", method="notifications/initialized"))
            self.tools = self.rpc("tools/list")["tools"]
        except Exception:
            self.close()
            raise

    # 将阻塞式标准输出转换成带超时的消息队列。
    def read(self):
        for line in self.p.stdout:
            self.inbox.put(line)
        self.inbox.put(None)

    # 写入一帧。
    def send(self, msg):
        self.p.stdin.write(json.dumps(msg).encode() + b"\n")
        self.p.stdin.flush()

    # 跳过通知并报告工具错误。
    def rpc(self, method, params=None):
        self.seq += 1
        self.send(dict(jsonrpc="2.0", method=method, id=self.seq, params=params or {}))
        while True:
            line = self.inbox.get(timeout=40)
            if line is None:
                raise RuntimeError("MCP exited")
            r = json.loads(line)
            if r.get("id") != self.seq:
                continue
            if "error" in r:
                raise RuntimeError(str(r["error"]))
            result = r["result"]
            if result.get("isError"):
                raise RuntimeError(str(result["content"])[:300])
            return result

    # 提取工具返回的实际文本或图片。
    def call(self, name, **args):
        blocks = self.rpc("tools/call", dict(name=name, arguments=args))["content"]
        return "\n".join(b.get("text", b.get("data", "")) for b in blocks)

    # 标准输入 EOF 通知 MCP 结束。
    def close(self):
        self.p.stdin.close()
        try:
            self.p.wait(timeout=4)
        except sp.TimeoutExpired:
            self.p.kill()
            self.p.wait()
