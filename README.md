# BloodTab

**English** · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md)<br>
[Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Русский](docs/README.ru.md)

**Keep using Chrome. Speed up your AI workflow with one small tool.**

BloodTab is a 568.5 KiB Windows MCP server built with [Blood](https://blood.so/) and C++. Once you approve the connection, agents can use your existing sign-ins and work in their own background tabs. No Node.js required.

[![BloodTab · Watch 5 tasks](docs/agents.webp)](docs/agents.mp4?raw=1)

[Watch 5 tasks · 0:28](docs/agents.mp4?raw=1) · [All 8 benchmarks](bench/README.md#browser-tasks) · [Watch the full demo · 1080p · 0:36](docs/bloodtab.mp4?raw=1)

## BloodTab vs. Google Chrome DevTools MCP

Each tool completed all 80 tasks correctly. Times are averages of 10 runs per task on local pages, after initial load. Model inference is excluded.

| Task | Chrome DevTools MCP | BloodTab | Saved |
|---|---:|---:|---:|
| Search docs and open a guide | 832.9 ms | 81.8 ms | **751.0 ms (90.2%)** |
| Filter and rank issues | 561.8 ms | 18.1 ms | **543.7 ms (96.8%)** |
| Total 12 receipts across 3 pages | 577.7 ms | 22.2 ms | **555.6 ms (96.2%)** |
| Compare fares in 3 tabs | 34.4 ms | 23.9 ms | **10.6 ms (30.7%)** |
| Wait for a report (600 ms delay) | 679.0 ms | 629.0 ms | **50.0 ms (7.4%)** |
| Add items and check shipping | 1202.9 ms | 20.9 ms | **1182.0 ms (98.3%)** |
| Extract 9 links from 60 entries | 221.9 ms | 1.6 ms | **220.3 ms (99.3%)** |
| Switch to dark mode and save a PNG | 571.7 ms | 97.4 ms | **474.3 ms (83.0%)** |

<details>
<summary>More tests · forms, tokens, memory, concurrency and TodoMVC</summary>

| Task | Chrome DevTools MCP | BloodTab | Saved |
|---|---:|---:|---:|
| Fill and confirm a form in 10 steps | 1.86 s | 0.28 s | **1.58 s (85.0%)** |
| 250-row form · snapshot tokens | 11,024 | 5,834 | **5,190 (47.1%)** |
| Peak idle memory, 10 clients | 1,395.5 MB | 34.3 MB | **1,361.2 MB (97.5%)** |
| [1,000 orders · 4 calls](bench/README.md#from-25-to-1000-orders) | 1,052.0 ms | 449.7 ms | **602.3 ms (57.3%)** |
| [1,000 orders · snapshot tokens](bench/README.md#from-25-to-1000-orders) | 47,965 | 24,798 | **23,167 (48.3%)** |
| [10 clients · one batch](bench/README.md#concurrent-clients) | 1,189.7 ms | 39.4 ms | **1,150.3 ms (96.7%)** |

Both tools completed all 30 runs on the same 250-row test page. Times are averages. Memory excludes Chrome.

Each tool ran 12 rounds on 1,000 orders. The four calls took a snapshot, captured a PNG, clicked the last row and read back the ID. The PNG had identical pixels and was **29.8% smaller**, but took **16.4 ms longer**. In 10 concurrent batches, all 100 reads per tool were correct. Three Google batches took over 2 s.

| [Playwright · TodoMVC](bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Saved |
|---|---:|---:|---:|
| 12 calls after load | 2.34 s | 0.27 s | **2.07 s (88.4%)** |
| Load + 12 calls | 2.65 s | 0.56 s | **2.09 s (78.9%)** |

On the Playwright demo, each tool added three tasks, marked the third as done and cleared it. Both returned the correct two tasks in all 10 runs. Times are averages.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Benchmarks](bench/README.md) · [Raw data](results/)

### What happens with five agents? · v0.1.0

In one test, five clients triggered one Chrome approval prompt with BloodTab and five with Google. Approval time depends on the user. The last client disconnecting starts a 10-second idle timer. Chrome can ask again after the background process exits.

## Quick start · Windows x64

Download and verify BloodTab in PowerShell. Choose one connection mode below in the same window.

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.1.1"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.1.1.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "eae85d263aea33f86e5034b6ad32814fe74f56cfdacc550a1c65992e21bccb49") { throw "SHA-256 mismatch" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
}
```

### Connect to the Chrome you already use

Open `chrome://inspect/#remote-debugging` in Chrome and enable remote debugging. Adjust the path if your user data lives elsewhere. Approve the prompt when Chrome asks.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>Use a separate Chrome profile instead</summary>

Start Chrome with a separate profile each time you need it. Adjust the Chrome path if necessary.

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Restart Codex. All clients share cookies and sign-ins. Connect only agents you trust.

**Try it**

> Open example.com in a background tab, read the heading, take a WebP screenshot, then close only the tab you opened.

<details>
<summary>Manual download · Other MCP clients</summary>

[Download for Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## Tool reference

| MCP | Description |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | Open in the background, list or select your own tabs, then close by ID. Other tabs shown by `all: true` are read-only. |
| `navigate_page` · `wait_for` | Navigate, go back or reload. Wait for text in the main document. |
| `take_snapshot` · `take_screenshot` | Read text and control IDs. Capture the viewport as WebP, JPEG or PNG. |
| `click` · `fill` · `press_key` | Use the latest snapshot’s UID to fill a field or click. Send a key or shortcut. |
| `evaluate_script` | Run a JavaScript function with no arguments and return its JSON value. |

`new_page` and `navigate_page` wait for `DOMContentLoaded` by default. For images, use `waitUntil: "load"`. The readiness timeout defaults to 15,000 ms.

## Connection settings

| Connection settings | Description |
|---|---|
| `BLOODTAB_PORT` | Local port, default 9222. Keep it private. |
| `BLOODTAB_ACTIVE_PORT` | Path to Chrome’s port file. Takes priority over the port number. |
| `BLOODTAB_GROUP` | Use the same group and endpoint to share a connection. Different groups still share profile data. |

## Build from source

Requires Blood 0.0.25, Visual Studio 2022 C++ Build Tools and the Windows SDK. Run from the repository root.

```powershell
.\build.cmd
```

[MIT](LICENSE) · [Third-party licenses](THIRD_PARTY.md)
