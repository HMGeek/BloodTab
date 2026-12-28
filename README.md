# BloodTab

[下载 Windows x64 版（ZIP，263 KiB）](https://raw.githubusercontent.com/aaa1223aaa/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip) · [仓库内的构建包](https://github.com/aaa1223aaa/BloodTab/tree/downloads) · [原始数据](results)

给 AI 用的轻量 Chrome MCP。Windows x64 单文件 **567 KiB**，有 Chrome 就能用。多个 AI 客户端共享一条浏览器连接，各自操作自己的标签页。

## 填一张订单，平均少等 1.54 秒

在同一台电脑上，Google 官方 Chrome DevTools MCP 和 BloodTab 各跑了 30 次。两边都完成了全部 30 次操作，也都识别出页面上的 254 个控件。

| 用 Chrome 做同一件事 | Google 官方 | BloodTab | 每次少等 | 耗时减少 |
|---|---:|---:|---:|---:|
| 打开页面、填表、确认结果并关闭，共 10 步 | 1.80 秒 | 0.26 秒 | **1.54 秒** | **85.5%** |
| 读取 250 行订单表的页面内容 | 126 毫秒 | 87 毫秒 | **39 毫秒** | **30.7%** |
| 列出全部 45 个标签页 | 3.75 毫秒 | 1.81 毫秒 | **1.94 毫秒** | **51.8%** |

每行单独比较，不能相加。10 步操作已经包含两次读取页面。耗时取 30 次平均值，不含启动 Chrome、人工授权和 AI 思考时间。

## AI 要读多少内容

Token 是 AI 处理文本时的计量单位。读取同一张订单表时，BloodTab 每次少返回 **5,190 个 Token**。

| 返回给 AI 的内容 | Google 官方 | BloodTab | 少了多少 | 减少比例 |
|---|---:|---:|---:|---:|
| 订单页快照 | 11,024 | 5,834 | **5,190** | **47.1%** |
| 45 个标签页的列表 | 906 | 810 | **96** | **10.6%** |

## 同时开多个 AI，能省多少内存

| 同时连接的 AI 客户端 | Google 官方 | BloodTab | 节省内存 | 减少比例 |
|---|---:|---:|---:|---:|
| 1 个 | 140.2 MB | 11.0 MB | **129.2 MB** | **92.2%** |
| 5 个 | 698.5 MB | 21.4 MB | **677.2 MB** | **96.9%** |
| 10 个 | 1,397.3 MB | 34.5 MB | **1,362.8 MB** | **97.5%** |

每组连接成功后观察 60 秒，每秒记录一次。表中只算工具及其子进程独占的内存峰值，包含 BloodTab 后台进程，不含 Chrome。

<details>
<summary>查看启动速度、文件大小和测试条件</summary>

- **启动到首次列出标签页**平均从 712 毫秒降到 57 毫秒，少等 655 毫秒（92.0%）。首次调用时，官方默认列出全部 45 页，BloodTab 默认只列出自己的页面，刚启动时为 0 页。上面的列表测速另测了双方都列出 45 页的情况。
- **工具文件大小**从 11.58 MB 降到 0.58 MB，少约 11 MB（95.0%）。官方包另需 Node.js，未计入体积。
- **测试环境**为 Windows、Chrome 159、Chrome DevTools MCP 1.15.0 和 BloodTab 0.1.0。两边使用同一张本地模拟订单页，交替运行。官方提供 33 个工具，BloodTab 提供 12 个，等待策略和返回内容有所不同。
- **计算方法**为节省量除以官方原值。差值和百分比均用原始数据计算后再四舍五入。1 MB 按 1,000,000 字节计算。

[30 轮操作记录](results/trials.jsonl) · [366 条内存记录](results/processes.jsonl) · [测试环境](results/environment.json) · [复现脚本](benchmark.cmd)

</details>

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

脚本创建独立 Chrome 配置，使用同一个 Python MCP 客户端、同一 Chrome 和 o200k_base 分词器。每轮都启动新进程，BloodTab 使用不同的组名，避免复用上轮代理。首页展示 30 次的平均耗时，命令行报告另列耗时分布。完整十步为新建、导航、快照、填表、点击、等待、快照、点击、读回 Saved BT-42、关闭。测试页含表单、同源 iframe 和 250 行表格。统计控件时，按名称核对快照中带有操作编号的控件。流程实际点击了两个按钮。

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
