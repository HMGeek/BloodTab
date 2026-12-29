[English](README.md) · **简体中文**

# 构建与复测

Windows x64 需要 Blood 0.0.25、VS 2022 C++ Build Tools 和 Windows SDK。复测另需 Python 3.12、Node.js 24、npm 和 Chrome。在仓库根目录运行以下命令。

```powershell
.\build.cmd
.\benchmark.cmd
```

Chrome 安装在非默认目录时，先将环境变量 `CHROME` 设为程序的完整路径。复测会更新 [results](../results)。

## 首页数据怎么算

表单实测 30 轮，双方全部成功。每轮都等页面完整加载，BloodTab 30 轮耗时均更短。

- **耗时**。Chrome 159 上交替运行 BloodTab 0.1.1 和 Chrome DevTools MCP 1.15.0，各 30 次。每次新建标签、导航、读取快照、填表、点击、等待、再读快照、再次点击、读回结果、关闭。首页取 [flow_ms](../results/trials.jsonl) 的平均值，不含 AI 推理、启动 Chrome 和授权。
- **快照**。用 o200k_base 统计第一次快照的文本。双方都识别出 254 个带操作编号的控件，实际点击了两个按钮。
- **内存**。10 个客户端完成首次调用后，每秒记录一次，持续 60 秒。取 [MCP 进程树私有字节](../results/processes.jsonl) 的最大值，含代理，不含 Chrome。1 MB 按 1,000,000 字节计算。
- **节省比例**。用两者差值除以官方原值，最后四舍五入。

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
