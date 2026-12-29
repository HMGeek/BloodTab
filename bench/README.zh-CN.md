[English](README.md) · **简体中文**

# 构建与复测

Windows x64 需要 Blood 0.0.25、VS 2022 C++ Build Tools 和 Windows SDK。复测另需 Python 3.12、Node.js 24、npm 和 Chrome。在仓库根目录运行以下命令。

```powershell
.\build.cmd
.\benchmark.cmd
```

Chrome 安装在非默认目录时，先将环境变量 `CHROME` 设为程序的完整路径。复测会更新 [results](../results)。

## 订单实录

[视频](../docs/orders.zh-CN.mp4?raw=1)按原速播放第 1 轮。双方各核对了 50 笔订单，全部正确。每处理 10 笔，BloodTab 平均**节省 7.15 秒（89.9%）**。

| 轮次 | Chrome DevTools MCP 1.15.0（秒） | BloodTab 0.1.1（秒） |
|---|---:|---:|
| 1 | 7.396 | 0.517 |
| 2 | 7.397 | 0.776 |
| 3 | 7.783 | 1.062 |
| 4 | 7.557 | 0.786 |
| 5 | 9.620 | 0.879 |
| **平均** | **7.951** | **0.804** |

两个独立的无头 Chrome 159 实例加载同一份[本地订单页](orders.html)，就绪后同时开始计时。每笔订单都要读取页面、填单号、点保存、读回订单状态和累计数量。每边调用 40 次 MCP，收到第 10 笔的核对结果时停表。计时包含录屏开销，不含浏览器启动、页面加载和 AI 推理。

[录制脚本](record.py)采集 Chrome 画面，[合成脚本](render.py)按原始时间戳回放，计时器取自 [MCP 实测记录](../results/recordings.json)。完成上方环境配置后，安装 FFmpeg，将最后一行的 `orders-XXXXXXXXXX` 换成录制脚本输出的目录名。

```powershell
$py = '.\build\venv\Scripts\python.exe'
& $py -X utf8 bench\record.py
& $py -X utf8 bench\render.py .playwright-mcp\orders-XXXXXXXXXX --zh
```

## 首页数据怎么算

表单实测 30 轮，双方全部成功。每轮都等页面完整加载，BloodTab 30 轮耗时均更短。

- **耗时**。Chrome 159 上交替运行 BloodTab 0.1.1 和 Chrome DevTools MCP 1.15.0，各 30 次。每次新建标签、导航、读取快照、填表、点击、等待、再读快照、再次点击、读回结果、关闭。首页取 [flow_ms](../results/trials.jsonl) 的平均值，不含 AI 推理、启动 Chrome 和授权。
- **快照**。用 o200k_base 统计第一次快照的文本。双方都识别出 254 个带操作编号的控件，实际点击了两个按钮。
- **内存**。10 个客户端完成首次调用后，每秒记录一次，持续 60 秒。取 [MCP 进程树私有字节](../results/processes.jsonl) 的最大值，含代理，不含 Chrome。1 MB 按 1,000,000 字节计算。
- **节省比例**。用两者差值除以官方原值，最后四舍五入。

## 订单表从 25 行增加到 1,000 行

[测试脚本](scale.py) · [逐次记录](../results/scale.json)

每档各跑 12 轮。完整加载后，读取快照、截取首屏 PNG、点击最后一行、读回订单号。下表为四次工具调用的平均耗时之和，不含加载、分词和图片解码。两边各完成 36 次，所有按钮都有操作编号，每次都点对了订单。

| 行数 | Chrome DevTools MCP | BloodTab | 节省 |
|---:|---:|---:|---:|
| 25 | 557.6 ms | 207.9 ms | 349.7 ms（62.7%） |
| 250 | 689.5 ms | 274.8 ms | 414.6 ms（60.1%） |
| 1,000 | 1,052.0 ms | 449.7 ms | 602.3 ms（57.3%） |

每格按「官方 → BloodTab」排列。耗时单位为毫秒。Token 只统计快照文本。这里每行只有一个操作按钮，和上方包含输入框及内嵌页面的表单不同。

| 行数 | 快照耗时 | 快照 Token | 截图耗时 | 点击耗时 | 读回耗时 |
|---:|---:|---:|---:|---:|---:|
| 25 | 19.9 → 15.6 | 1,199 → 613 | 64.7 → 186.3 | 256.9 → 5.0 | 216.1 → 1.1 |
| 250 | 129.7 → 100.5 | 11,214 → 6,048 | 60.0 → 163.5 | 280.2 → 9.7 | 219.5 → 1.2 |
| 1,000 | 481.9 → 361.1 | 47,965 → 24,798 | 58.2 → 74.6 | 284.5 → 11.3 | 227.5 → 2.7 |

**截图更小，生成更慢。** 36 组首屏截图均为 1,264 × 805，解码后像素完全一致。1,000 行时，PNG 从 92,972 字节降到 65,249 字节，少了 29.8%，但平均多等 16.4 毫秒。36 组里 BloodTab 截图都更慢，快照有 34 组更快。

每轮各用全新的无界面 Chrome，交替先跑，每档各有 4 次排在第一位。关闭滚动条以统一截图范围，点击前截图。保留首次截图开销。所有时间均为本机 MCP 往返时间，包含工具各自默认的等待行为。

## 多个客户端同时操作

[测试脚本](parallel.py) · [每批耗时、内存与读数](../results/parallel.json)

每个客户端在自己的标签页读取快照，点击计数按钮，再读回标签名和计数。每档各跑两组，每组连续 5 批，交换先后顺序。每组用全新的 Chrome，组内共享浏览器。计时从分发任务到所有结果返回，不含进程启动和建页。双方各 160 次读数全部正确。

| 客户端 | 官方平均耗时（最快–最慢） | BloodTab 平均耗时（最快–最慢） | 平均节省 | 批后平均内存，官方 → BloodTab |
|---:|---:|---:|---:|---:|
| 1 | 475.1 ms（464–499） | 8.9 ms（3–23） | 98.1% | 144.2 → 11.0 MB |
| 5 | 966.1 ms（494–2,976） | 27.5 ms（15–59） | 97.1% | 716.8 → 21.5 MB |
| 10 | 1,189.7 ms（508–2,887） | 39.4 ms（27–87） | 96.7% | 1,406.1 → 34.7 MB |

10 个客户端时，官方有 7 批在 508–641 毫秒内完成，另 3 批超过 2 秒，拉高了均值。内存取每批结束后 MCP 进程树私有字节的平均值，不含 Chrome，与首页的 60 秒空闲峰值分开统计。

安装依赖后可离线复算。后两条命令会重新实测，结果写入 `.playwright-mcp/`，保留本次发布的数据。

```powershell
python -X utf8 bench/scale.py
python -X utf8 bench/parallel.py
.\benchmark.cmd --scale
.\benchmark.cmd --parallel
```

## 列出 45 个标签页

从启动 MCP 进程到首次收到默认列表，官方平均用时 764.1 毫秒，BloodTab 为 61.5 毫秒。官方默认列出 45 个标签，新连接的 BloodTab 客户端还没有自己的标签，返回空列表。下面单独对比返回同样 45 个标签的耗时。

[原表单测试的 30 轮记录](../results/trials.jsonl)中，连接后列出相同的 45 个标签页，官方平均 4.32 毫秒，BloodTab 平均 2.09 毫秒，耗时少了 51.8%。返回文本从 906 降至 810 Token。BloodTab 使用 `all: true`，其他客户端的标签只读。

## 慢图片测试

[测试脚本](slow_resource.py) · [实测记录](../results/slow-resource.json)

安装依赖后执行 `.\build\venv\Scripts\python.exe bench\slow_resource.py`。本地页面让延迟脚本等待 350 毫秒，图片等待 17 秒。使用默认设置，0.1.0 在 15.09 秒后报超时，0.1.1 在 0.45 秒时已读到正文和脚本改写的标题，此时图片仍在加载。

这里测的是页面何时可读。指定 `waitUntil: "load"` 时，15 秒仍会超时，设为 `timeout: 22000` 后在 17.06 秒完成。超时从 Chrome 接受导航后的就绪检查开始计算。表单和公网对比都等完整加载。

## TodoMVC

[Playwright 演示页](https://demo.playwright.dev/todomvc/) · [测试脚本](todomvc.py) · [逐步数据](../results/todomvc.json) · [离线汇总](report_todomvc.py)

两边每轮都用全新的 Chrome 配置，轮流先跑，各先跑 5 次。完整加载后，新增 Plan、Build、Ship 三条待办，勾选 Ship，清除已完成项，读回 Plan 和 Build，确认两项都未勾选。共调用 MCP 12 次，包括 3 次快照、3 次填入、3 次回车、2 次点击和 1 次只读脚本。

20 次结果全部正确，没有重试或剔除样本。无论是否计入页面加载，BloodTab 的 10 轮用时都更短。下表单位为毫秒，首页取算术平均值，先计算节省比例再四舍五入。不含 Chrome 启动、MCP 连接、新建空白页和模型推理。公网环境和演示页变化会影响结果。

| 轮次 | 先跑 | 官方操作 | BloodTab 操作 | 官方加载 | BloodTab 加载 |
|---:|---|---:|---:|---:|---:|
| 1 | BloodTab | 2242.6 | 215.1 | 255.7 | 392.2 |
| 2 | 官方 | 2270.8 | 219.8 | 290.9 | 249.1 |
| 3 | BloodTab | 2284.5 | 93.8 | 280.4 | 233.0 |
| 4 | 官方 | 2257.4 | 67.1 | 275.2 | 222.2 |
| 5 | BloodTab | 2390.8 | 276.2 | 282.4 | 258.9 |
| 6 | 官方 | 2410.5 | 184.2 | 307.3 | 312.6 |
| 7 | BloodTab | 2388.4 | 692.1 | 458.3 | 369.1 |
| 8 | 官方 | 2323.4 | 174.9 | 279.4 | 244.6 |
| 9 | BloodTab | 2421.5 | 412.0 | 313.2 | 255.0 |
| 10 | 官方 | 2439.3 | 389.1 | 278.7 | 328.8 |

在仓库根目录执行第一条命令可离线复算，第二条会实际访问演示页并写入 `.playwright-mcp/todomvc.json`。

```powershell
python -X utf8 bench/report_todomvc.py
.\benchmark.cmd --todomvc
```

## 单独测授权弹窗 · 0.1.0

在空白 Chrome 配置中启用远程调试。把路径换成该配置的实际文件路径，分别运行以下命令，每组并发 5 个客户端。手动确认授权，等上一组断开再测下一组。

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

本次观察到官方 5 个请求，BloodTab 1 个。[官方](../results/permission-official.json)有 3 个请求等待授权超时，[BloodTab](../results/permission-bt.json) 全部完成。结果受人工点击时机影响。
