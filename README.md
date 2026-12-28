# BloodTab

[下载 Windows x64 版（ZIP，263 KiB）](https://raw.githubusercontent.com/aaa1223aaa/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip) · [仓库内的构建包](https://github.com/aaa1223aaa/BloodTab/tree/downloads) · [原始数据](results)

给 AI 用的轻量 Chrome MCP。Windows x64 单文件 **567 KiB**，有 Chrome 就能用。多个 AI 客户端共享一条浏览器连接，各自操作自己的标签页。

在 250 行订单表里，AI 要找到输入框、填入订单号、点击两次、读回结果，再关掉页面。本机连续跑了 30 轮，BloodTab 和官方 Chrome DevTools MCP 都完成了 30 次。**10 步操作耗时中位数为 259 ms 和 1,785 ms。**

| 同一个 Chrome 159，30 轮交替 | BloodTab 0.1.0 | Chrome DevTools MCP 1.15.0 |
|---|---:|---:|
| 启动至首次列页 P50 / P95 | 54 / 76 ms | 700 / 764 ms |
| 列出全部 45 页 P50 / P95 | 1.14 / 4.82 ms | 3.28 / 5.82 ms |
| 45 页列表 Token | 810 | 906 |
| 订单页快照 P50 / P95 | 85 / 99 ms | 119 / 155 ms |
| 快照 Token | 5,834 | 11,024 |
| 带 UID 的目标控件 | 254 / 254 | 254 / 254 |
| 10 步 P50 / P95 | 259 / 287 ms | 1,785 / 1,923 ms |
| 文件大小 | 567 KiB | npm 包 11.04 MiB，另需 Node.js |

这是本机合成页面的 MCP 工具耗时，不包含大模型推理、启动 Chrome 或人工授权。BloodTab 提供 12 个工具，官方提供 33 个。官方工具的等待策略与输出内容不同。首个列页调用使用各自默认值，BloodTab 初始没有租用页面，官方列出 45 页。上表的 45 页行另外调用了全量列表。

[逐轮原始数据](results/trials.jsonl) · [测试环境与 SHA-256](results/environment.json) · [复现脚本](benchmark.cmd)

## 内存实测

同一浏览器完成 30 轮后关闭测试页，仅留一张空白页。每组完成首次调用再计时，连续 60 秒每秒记录一次，共 61 个样本。下表为进程树各时刻总和的最大值，单位为 MiB。工作集包含共享页，私有字节指进程独占的提交量。Chrome 单独列出。

| 客户端数 | BloodTab 私有 / 工作集 | 官方私有 / 工作集 | Chrome 私有（BloodTab / 官方） |
|---|---:|---:|---:|
| 1 | 10.5 / 22.4 | 133.7 / 119.2 | 311.3 / 630.4 |
| 5 | 20.4 / 38.6 | 666.2 / 592.6 | 327.4 / 307.7 |
| 10 | 32.9 / 58.9 | 1,332.5 / 1,194.3 | 307.7 / 308.0 |

[366 条采样记录](results/processes.jsonl)中 mcp 和 chrome 各自依次记录进程数、私有字节、工作集字节。每组所有客户端均完成首次调用。

## 快速开始

1. 下载顶部的 Windows x64 压缩包（未签名）并解压，或运行下文的构建命令。
2. 启动一份独立的 Chrome。PowerShell 示例使用专用配置目录，修改 Chrome 路径即可。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

3. 将可执行文件路径填入支持 stdio 的 MCP 客户端，重启客户端。

```json
{
  "mcpServers": {
    "bloodtab": {
      "command": "C:\\Tools\\BloodTab\\bloodtab.exe",
      "args": ["mcp"],
      "env": { "BLOODTAB_PORT": "9222" }
    }
  }
}
```

在 Codex CLI 中也可以直接注册默认端口。

```powershell
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

试着让 AI 执行这句任务。

> 用 BloodTab 后台打开 https://example.com ，读取页面标题，截图，然后关闭刚才打开的标签页。

已有 Chrome 交互授权环境时，在 Chrome 的 chrome://inspect/#remote-debugging 页面启用远程调试，把 `BLOODTAB_ACTIVE_PORT` 设为该专用用户数据目录下 `DevToolsActivePort` 文件的绝对路径。该变量优先于端口。首次连接需要在 Chrome 中确认授权。不要把调试端口暴露到公网。

下载包 SHA-256 为 `42cf081a2c3fe1f99c1af1b76db1eab9f498a6cec972e3ad9ccca6aa2ba0a081`。

## AI 能做什么

| 工具 | 用法 |
|---|---|
| `new_page`、`list_pages` | 后台新建页面，默认只列自己的页面。星号表示当前选择。传 `all: true` 可看其他页面的 URL，@ 编号为只读。 |
| `select_page`、`close_page` | 按数字 pageId 切换或关闭自己创建的页面，不抢前台焦点。 |
| `navigate_page` | 支持 url、reload、back、forward。waitUntil 可取 load、domcontentloaded、none。 |
| `take_snapshot`、`take_screenshot` | 取可访问性树或截图。默认 WebP、质量 75、最大宽度 1280 CSS 像素。 |
| `fill`、`click`、`press_key` | 用最新快照的 uid 操作控件，支持 Enter、Control+A 等常用按键。 |
| `wait_for`、`evaluate_script` | 等待主文档出现任一指定文本，或运行无参 JavaScript 函数并读回 JSON。 |

## 工作原理和边界

Blood 处理 stdio MCP 请求、协议协商和工具发现。C++ 实现浏览器操作、AX 压缩及 Windows 传输层。首次浏览器调用会拉起同一个 exe 的代理进程。当前 Windows 用户的命名管道连接各客户端，代理通过 WinHTTP 连接本机 Chrome。最后一个客户端退出约 10 秒后，代理自动结束。

同一端点的客户端共享 Chrome 配置、Cookie 和站点存储。页面租约防止误操作，不能隔离互不信任的客户端。仅连接受信任的 AI。客户端退出时释放会话，未主动关闭的标签仍留在浏览器中。断线后需重新建立页面租约。复杂跨站 iframe、遮挡点击、文件上传和性能分析不在本次验收范围。

## 构建与复现

使用 Windows x64、Blood 0.0.25（02fef4fd）、VS 2022 Build Tools 的 C++ 工具和 Windows SDK。可在已加载 MSVC 的 x64 开发者命令行运行。构建脚本下载并校验 nlohmann/json 3.12.0 与 yyjson 0.12.0，输出 `build\bloodtab.exe`。

```powershell
.\build.cmd
```

基准测试另需 Python 3.12、Node.js 24、npm 和 Chrome。Chrome 不在系统默认目录时先设置环境变量 `CHROME` 为可执行文件绝对路径。

```powershell
.\benchmark.cmd
```

脚本创建独立 Chrome 配置，使用同一个 Python MCP 客户端、同一 Chrome 和 o200k_base 分词器。每轮都启动新进程，BloodTab 使用不同的组名，避免复用上轮代理。统计采用最近秩。完整十步为新建、导航、快照、填表、点击、等待、快照、点击、读回 Saved BT-42、关闭。夹具含表单、同源 iframe 和 250 行表格。覆盖按名称匹配带 UID 的目标控件，实际点击两个按钮。

[五客户端隔离记录](results/isolated.json)包含每个客户端两个页面的选择、读回、按键、截图与关闭结果。测试产物和独立浏览器配置保存在 .playwright-mcp 目录。复跑会更新 results 目录。

## 交互授权测试

单独使用同一份空白、有界面的 Chrome 配置，启用远程调试，关闭上一组连接后再测下一组。每组同时启动 5 个 MCP 客户端。官方使用 wsEndpoint，BloodTab 从同一文件读取端点。录屏和窗口控件计数观察到官方 5 个授权请求，BloodTab 1 个。官方有 2 个客户端完成、3 个等待超过 40 秒，BloodTab 5 个都完成。人工点击时机影响完成数，这组结果只描述本次操作。

[官方调用记录](results/permission-official.json) · [BloodTab 调用记录](results/permission-bt.json)

使用独立配置，在录屏期间手动确认弹窗。将下方路径换成测试配置的实际文件路径。等待上一组完全断开，再运行下一条命令。

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

[MIT](LICENSE) · [第三方许可](THIRD_PARTY.md)
