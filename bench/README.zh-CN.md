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

## 4399 公开网页复测

[逐页数据](../results/4399.json) · [测试脚本和页面清单](live4399.py) · [离线汇总脚本](report4399.py)

```powershell
python -X utf8 bench/report4399.py
.\benchmark.cmd --live4399
```

第一条命令用 Python 3.12 离线复算已发布的数据。第二条实际访问 200 次，结果写入 `.playwright-mcp/live4399.json`，不覆盖仓库样本。

每轮启动两个独立的 Chrome 配置。双方都先连接 MCP，打开空白标签页预热，再依次访问同一个网址，读完才换下一页。两边各先跑 5 轮。固定种子轮换顺序，10 个页面分别在第 1 到第 10 位各出现一次。轮内会积累缓存，DNS、网络和网站响应仍可能波动。

从发出导航请求开始计时，到 MCP 返回同一段 JavaScript 的读取结果为止。双方都等页面加载完成，导航限时 15 秒。成功要求加载完成、网址完全一致、标题前缀正确、简介非空。再比对标题、网址和“介绍：”后前 94 个字符的 SHA-256。测试不含搜索、游戏启动和 AI 推理。

| 轮次 | 先跑 | 内容一致 | 官方（秒） | BloodTab（秒） | 官方减 BloodTab（秒） |
|---:|---|---:|---:|---:|---:|
| 1 | BloodTab | 10/10 | 10.004 | 10.564 | -0.559 |
| 2 | 官方 | 10/10 | 8.938 | 4.011 | +4.927 |
| 3 | BloodTab | 8/10 | 9.110 | 50.080 | — |
| 4 | 官方 | 10/10 | 7.994 | 4.942 | +3.052 |
| 5 | BloodTab | 10/10 | 7.555 | 4.244 | +3.311 |
| 6 | 官方 | 10/10 | 9.211 | 4.464 | +4.747 |
| 7 | BloodTab | 10/10 | 8.837 | 4.419 | +4.418 |
| 8 | 官方 | 10/10 | 9.882 | 4.986 | +4.897 |
| 9 | BloodTab | 10/10 | 8.025 | 3.589 | +4.436 |
| 10 | 官方 | 10/10 | 7.713 | 4.627 | +3.086 |

耗时单位为秒，包含失败的尝试。全程不重试、不剔除慢样本。差值为正表示 BloodTab 用时更少。任何一对失败或内容不一致，都不计算整体提速比例。结果只反映这个网站的 10 个页面。

官方工具成功 100/100 次，累计 87.27 秒。BloodTab 成功 98/100 次，累计 95.92 秒。双方都成功的 98 对内容全部一致。9 轮完整对照里，BloodTab 有 8 轮更快。第 3 轮 BloodTab 读取页面 268925 和 247881 时分别在 15.06 秒和 15.02 秒后失败。现有记录无法确认失败原因。

## 单独测授权弹窗

在空白 Chrome 配置中启用远程调试。把路径换成该配置的实际文件路径，分别运行以下命令，每组并发 5 个客户端。手动确认授权，等上一组断开再测下一组。

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

本次观察到官方 5 个请求，BloodTab 1 个。[官方](../results/permission-official.json)有 3 个请求等待授权超时，[BloodTab](../results/permission-bt.json) 全部完成。结果受人工点击时机影响。
