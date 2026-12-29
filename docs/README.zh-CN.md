# BloodTab

[English](../README.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**不用换 Blood Browser，保留谷歌浏览器，用 BloodTab 就能提速。**

BloodTab 是用 [Blood](https://blood.so/) 和 C++ 写的 MCP 服务，支持 macOS 和 Windows，无需 Node.js。授权后，多个 AI 可以沿用你的登录状态，各自在后台标签页里工作。

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [本地实测 · v0.2.0](../results/compatibility-0.2.0.json)

[![BloodTab · 宣传片](agents.zh-CN.webp)](agents.zh-CN.mp4?raw=1)

[宣传片 · 0:20](agents.zh-CN.mp4?raw=1) · [4 项原速实录 · 0:12](tasks.zh-CN.mp4?raw=1) · [8 项实测数据](../bench/README.zh-CN.md#浏览器任务)

## 与 Google 官方 Chrome DevTools MCP 对比

8 项任务中，以下 6 项用 BloodTab 平均省时 80% 以上。双方在本地网页加载后各跑 10 轮，不含 AI 推理时间。

| 测试项目 | Chrome DevTools MCP | BloodTab | 节省 |
|---|---:|---:|---:|
| 搜索文档，打开指南查快捷键 | 832.9 毫秒 | 81.8 毫秒 | **751.0 毫秒 (90.2%)** |
| 筛选未解决的问题，按票数排序 | 561.8 毫秒 | 18.1 毫秒 | **543.7 毫秒 (96.8%)** |
| 翻 3 页，合计 12 笔费用 | 577.7 毫秒 | 22.2 毫秒 | **555.6 毫秒 (96.2%)** |
| 加购两种商品，核对运费和总价 | 1202.9 毫秒 | 20.9 毫秒 | **1182.0 毫秒 (98.3%)** |
| 从 60 条记录中提取 9 个链接 | 221.9 毫秒 | 1.6 毫秒 | **220.3 毫秒 (99.3%)** |
| 切换深色模式，截取 PNG | 571.7 毫秒 | 97.4 毫秒 | **474.3 毫秒 (83.0%)** |

<details>
<summary>更多实测 · 表单、Token、内存、并发和待办清单</summary>

| 测试项目 | Chrome DevTools MCP | BloodTab | 节省 |
|---|---:|---:|---:|
| 填表并确认结果，共 10 步 | 1.86 s | 0.28 s | **1.58 s (85.0%)** |
| 250 行表单快照（Token） | 11,024 | 5,834 | **5,190 (47.1%)** |
| 10 个客户端空闲时的峰值内存 | 1,395.5 MB | 34.3 MB | **1,361.2 MB (97.5%)** |
| [1,000 行订单表，4 次调用合计](../bench/README.zh-CN.md#订单表从-25-行增加到-1000-行) | 1,052.0 ms | 449.7 ms | **602.3 ms (57.3%)** |
| [1,000 行快照（Token）](../bench/README.zh-CN.md#订单表从-25-行增加到-1000-行) | 47,965 | 24,798 | **23,167 (48.3%)** |
| [10 个客户端并发，整批耗时](../bench/README.zh-CN.md#多个客户端同时操作) | 1,189.7 ms | 39.4 ms | **1,150.3 ms (96.7%)** |

同一张 250 行订单测试页，双方各跑 30 次，全部成功。耗时取平均值，内存不含 Chrome。

| [Playwright · TodoMVC](../bench/README.zh-CN.md#todomvc) | Chrome DevTools MCP | BloodTab | 节省 |
|---|---:|---:|---:|
| 加载后操作 12 步 | 2.34 s | 0.27 s | **2.07 s (88.4%)** |
| 加载页面 + 12 步 | 2.65 s | 0.56 s | **2.09 s (78.9%)** |

在 Playwright 演示页新增 3 条待办，勾选并清除第 3 条，读回剩余 2 条。双方各跑 10 轮，结果全部正确，表中为平均耗时。

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [测试方法](../bench/README.zh-CN.md) · [原始数据](../results/)

### 5 个 AI 同时连接，弹几次授权？ · v0.1.0

这次实测中，BloodTab 弹了 1 次，Google 官方弹了 5 次。人工点击耗时不计入速度对比。最后一个客户端断开约 10 秒后，后台进程会退出。下次连接可能再次要求授权。

<a id="macos"></a>

## 快速开始 · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · 使用临时签名，未经 Apple 公证。

[macOS 15 & 26 · Chrome + Edge · 32 次任务全部通过](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

在 Chrome 打开 `chrome://inspect/#remote-debugging`，启用远程调试。在终端运行以下命令，重启 Codex，在 Chrome 中允许连接。

```bash
(
  set -eu
  dir="$HOME/.local/share/bloodtab/0.2.0"
  mkdir -p "$dir"
  cd "$dir"
  curl -fsSL "https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz" -o bloodtab.tar.gz
  echo "a056a2834377bc3d1734b3f19622cc8717aebb829fc911071065d2077c988eac  bloodtab.tar.gz" | shasum -a 256 -c -
  tar -xzf bloodtab.tar.gz
  codesign --verify --strict ./bloodtab
  codex mcp add bloodtab --env BLOODTAB_BROWSER=chrome -- "$dir/bloodtab" mcp
)
```

<a id="windows"></a>

## 快速开始 · Windows x64

在 PowerShell 里下载、校验并解压 BloodTab。接着在同一个窗口里，任选下方一种连接方式。

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.2.0"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.2.0.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "01d6ee1f7ff0c4feb26bbd7874744cbe186c559aa5b7a51d93758f7463cf536a") { throw "SHA-256 mismatch" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
}
```

### 连接已经打开的 Chrome

在 Chrome 打开 `chrome://inspect/#remote-debugging`，开启远程调试。若使用自定义用户数据目录，请调整下方路径。连接时，按 Chrome 提示确认授权。

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>使用独立的 Chrome 配置</summary>

每次需要启动专用 Chrome 时运行这条命令。安装位置不同请修改路径。

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

重启 Codex。各客户端共享 Cookie 和登录状态，请只连接受信任的 AI。

**试一句**

> 后台打开 example.com，读出标题，截一张 WebP 图，然后只关掉刚打开的标签页。

<details>
<summary>手动下载 · 其他 MCP 客户端配置</summary>

[下载 Windows x64 版](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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
| `navigate_page` · `wait_for` | 等待页面、同源嵌入页或开放的 Shadow DOM 出现指定文字。 |
| `take_snapshot` · `take_screenshot` | 读取文本和控件编号，截取可视区域，支持 WebP、JPEG 和 PNG。 |
| `interactiveOnly` · `contains` · `clip` | 只看可操作控件、按文字筛选，或截取屏幕中的指定区域。 |
| `click` · `fill` · `press_key` | 用最新快照里的 UID 填表、点击，或发送按键和组合键。 |
| `evaluate_script` | 执行无参 JavaScript 函数，返回 JSON 结果。 |
| `hover` · `scroll` · `batch` | 悬停、滚动或连续执行最多 32 步。某一步失败后立即停止。 |

`new_page` 和 `navigate_page` 默认等到 `DOMContentLoaded`。需要等图片加载时用 `waitUntil: "load"`，就绪等待时间 `timeout` 默认 15,000 毫秒。

## 连接设置

| 连接设置 | 说明 |
|---|---|
| `BLOODTAB_PORT` | 本地调试端口，默认 9222。请勿暴露到公网。 |
| `BLOODTAB_ACTIVE_PORT` | Chrome 端口文件路径，优先于端口号。 |
| `BLOODTAB_GROUP` | 同组且连接地址相同的客户端共用一条连接。不同组仍共享浏览器登录状态。 |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. 未指定端口文件或端口时生效。`auto` 仅在找到一个调试配置时连接。 |

## 从源码构建

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · 需要 Blood 0.0.25、Visual Studio 2022 C++ Build Tools 和 Windows SDK。在仓库根目录运行。

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [第三方许可](../THIRD_PARTY.md)
