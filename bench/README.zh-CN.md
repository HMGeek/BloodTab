[English](README.md) · **简体中文**

# 构建与复测

Windows x64 需要 Blood 0.0.25、VS 2022 C++ Build Tools 和 Windows SDK。复测另需 Python 3.12、Node.js 24、npm 和 Chrome。在仓库根目录运行以下命令。

```powershell
.\build.cmd
.\benchmark.cmd
```

Chrome 安装在非默认目录时，先将环境变量 `CHROME` 设为程序的完整路径。复测会更新 [results](../results)。

## 首页数据怎么算

- **耗时**。Chrome 159 上交替运行 BloodTab 0.1.0 和 Chrome DevTools MCP 1.15.0，各 30 次。每次新建标签、导航、读取快照、填表、点击、等待、再读快照、再次点击、读回结果、关闭。首页取 [flow_ms](../results/trials.jsonl) 的平均值，不含 AI 推理、启动 Chrome 和授权。
- **快照**。用 o200k_base 统计第一次快照的文本。双方都识别出 254 个带操作编号的控件，实际点击了两个按钮。
- **内存**。10 个客户端完成首次调用后，每秒记录一次，持续 60 秒。取 [MCP 进程树私有字节](../results/processes.jsonl) 的最大值，含代理，不含 Chrome。1 MB 按 1,000,000 字节计算。
- **节省比例**。用两者差值除以官方原值，最后四舍五入。

## 单独测授权弹窗

在空白 Chrome 配置中启用远程调试。把路径换成该配置的实际文件路径，分别运行以下命令，每组并发 5 个客户端。手动确认授权，等上一组断开再测下一组。

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

本次观察到官方 5 个请求，BloodTab 1 个。[官方](../results/permission-official.json)有 3 个请求等待授权超时，[BloodTab](../results/permission-bt.json) 全部完成。结果受人工点击时机影响。
