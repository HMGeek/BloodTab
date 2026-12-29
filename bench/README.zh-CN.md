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

这里测的是页面何时可读。指定 `waitUntil: "load"` 时，15 秒仍会超时，设为 `timeout: 22000` 后在 17.06 秒完成。超时从 Chrome 接受导航后的就绪检查开始计算。表单和公网对比都等完整加载。旧版公网记录没有具体的阻塞资源，无法据此认定两次失败的原因。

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
| 1 | BloodTab | 10/10 | 7.450 | 3.531 | +3.919 |
| 2 | 官方 | 10/10 | 7.041 | 4.238 | +2.803 |
| 3 | BloodTab | 10/10 | 8.249 | 4.202 | +4.047 |
| 4 | 官方 | 10/10 | 6.990 | 3.162 | +3.828 |
| 5 | BloodTab | 10/10 | 8.149 | 4.249 | +3.900 |
| 6 | 官方 | 10/10 | 7.639 | 3.198 | +4.440 |
| 7 | BloodTab | 10/10 | 9.456 | 5.127 | +4.329 |
| 8 | 官方 | 10/10 | 8.239 | 4.167 | +4.071 |
| 9 | BloodTab | 10/10 | 8.171 | 3.968 | +4.203 |
| 10 | 官方 | 10/10 | 7.891 | 5.938 | +1.954 |

耗时单位为秒，包含失败的尝试。全程不重试、不剔除慢样本。差值为正表示 BloodTab 用时更少。任何一对失败或内容不一致，都不计算整体提速比例。结果只反映这个网站的 10 个页面。

双方各成功读取 100 次，100 对内容全部一致。BloodTab 有 93 次单页读取更快，10 轮总耗时均更短。每轮 10 页的平均耗时从 7.93 秒降到 4.18 秒，减少 47.3%。[0.1.0 的记录](https://github.com/HMGeek/BloodTab/blob/3e30d2fd194bff06d865f6901c494aee2b65b01b/results/4399.json)中有两次失败。两次测试的网络环境不同，不能把变化全部归因于修复。

## 单独测授权弹窗 · 0.1.0

在空白 Chrome 配置中启用远程调试。把路径换成该配置的实际文件路径，分别运行以下命令，每组并发 5 个客户端。手动确认授权，等上一组断开再测下一组。

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

本次观察到官方 5 个请求，BloodTab 1 个。[官方](../results/permission-official.json)有 3 个请求等待授权超时，[BloodTab](../results/permission-bt.json) 全部完成。结果受人工点击时机影响。
