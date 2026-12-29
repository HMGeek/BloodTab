# BloodTab

[English](../README.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**多个 AI 共用一条 Chrome 连接，各自操作自己的标签页。**

BloodTab 是让 AI 操作 Chrome 的 Windows MCP 服务。它用 Blood 和 C++ 编写，只有一个 567 KiB 的可执行文件，无需 Node.js。

![BloodTab · 与 Google 官方 Chrome DevTools MCP 对比](bloodtab.webp)

[有声视频 · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## 与 Google 官方 Chrome DevTools MCP 对比

| 测试项目 | Google | BloodTab | 节省 |
|---|---:|---:|---:|
| 填表并确认结果，共 10 步 | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| 订单页快照（Token） | 11,024 | 5,834 | **5,190 (47.1%)** |
| 10 个客户端的峰值内存 | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

同一张 250 行订单测试页，双方各跑 30 次，全部成功。耗时取平均值，内存不含 Chrome。

| [读取 4399 的 10 个游戏详情页](../bench/README.zh-CN.md#4399-公开网页复测) | Chrome DevTools MCP | BloodTab |
|---|---:|---:|
| 成功读取 | 100/100 | 98/100 |
| 总耗时 | 87.27 s | 95.92 s |

双方各用独立的 Chrome 配置，配对跑了 10 轮。总耗时包含网络等待和失败的尝试。两边成功次数不同，不计算提速比例。

Chrome 159 · BloodTab 0.1.0 · Chrome DevTools MCP 1.15.0 · [测试方法](../bench/README.zh-CN.md) · [原始数据](../results/)

### 5 个 AI 同时连接，弹几次授权？

这次实测中，BloodTab 弹了 1 次，Google 官方弹了 5 次。人工点击耗时不计入速度对比。最后一个客户端断开约 10 秒后，后台进程会退出。下次连接可能再次要求授权。

## 快速开始 · Windows x64

在 PowerShell 中运行以下命令，自动下载、校验并解压 BloodTab。接着在同一个窗口注册到 Codex，只需一次。

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.1.0"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.1.0.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "42cf081a2c3fe1f99c1af1b76db1eab9f498a6cec972e3ad9ccca6aa2ba0a081") { throw "SHA-256 mismatch" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
    codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
}
```

每次需要启动专用 Chrome 时运行这条命令。安装位置不同请修改路径。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

重启 Codex。各客户端共享 Cookie 和登录状态，请只连接受信任的 AI。

**试一句**

> 后台打开 example.com，读出标题，截一张 WebP 图，然后只关掉刚打开的标签页。

<details>
<summary>连接已经打开的 Chrome</summary>

在 `chrome://inspect/#remote-debugging` 开启远程调试。将下面的路径改为实际使用的 DevToolsActivePort 文件，用这条命令替代默认注册命令，首次连接时在 Chrome 中确认授权。

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

</details>

<details>
<summary>手动下载 · 其他 MCP 客户端配置</summary>

[下载 Windows x64 版](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

</details>

## 工具用法

| MCP | 说明 |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | 默认后台新建，列出和切换自己的页面，按编号关闭。用 `all: true` 看到的其他页面只读。 |
| `navigate_page` · `wait_for` | 跳转、后退或刷新，等待主页面出现指定文字。 |
| `take_snapshot` · `take_screenshot` | 读取文本和控件编号，截取可视区域，支持 WebP、JPEG 和 PNG。 |
| `click` · `fill` · `press_key` | 用最新快照里的 UID 填表、点击，或发送按键和组合键。 |
| `evaluate_script` | 执行无参 JavaScript 函数，返回 JSON 结果。 |

## 连接设置

| 连接设置 | 说明 |
|---|---|
| `BLOODTAB_PORT` | 本地调试端口，默认 9222。请勿暴露到公网。 |
| `BLOODTAB_ACTIVE_PORT` | Chrome 端口文件路径，优先于端口号。 |
| `BLOODTAB_GROUP` | 同组且连接地址相同的客户端共用一条连接。不同组仍共享浏览器登录状态。 |

## 从源码构建

需要 Blood 0.0.25、Visual Studio 2022 C++ Build Tools 和 Windows SDK。在仓库根目录运行。

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [第三方许可](../THIRD_PARTY.md)
