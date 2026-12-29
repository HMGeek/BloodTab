# BloodTab

**English** · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md)<br>
[Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Русский](docs/README.ru.md)

**Keep Google Chrome and speed up AI tasks with BloodTab. No need to switch to Blood Browser.**

BloodTab is an MCP server for macOS and Windows built with [Blood](https://blood.so/) and C++. Once you approve the connection, agents can use your existing sign-ins and work in their own background tabs. No Node.js required.

[macOS 15+ · Apple Silicon · 573.8 KiB](#macos) · [Windows x64 · 631 KiB](#windows) · [Local runs · v0.2.0](results/compatibility-0.2.0.json)

[![BloodTab · Watch the demo](docs/agents.webp)](docs/agents.mp4?raw=1)

[Watch the demo · 0:20](docs/agents.mp4?raw=1) · [4 tasks at real speed · 0:12](docs/tasks.mp4?raw=1) · [All 8 benchmarks](bench/README.md#browser-tasks)

## BloodTab vs. Google Chrome DevTools MCP

These 6 of 8 tasks took at least 80% less time with BloodTab. Times are averages of 10 runs per tool on local pages after loading, excluding model inference.

| Task | Chrome DevTools MCP | BloodTab | Saved |
|---|---:|---:|---:|
| Search docs and open a guide | 832.9 ms | 81.8 ms | **751.0 ms (90.2%)** |
| Filter and rank issues | 561.8 ms | 18.1 ms | **543.7 ms (96.8%)** |
| Total 12 receipts across 3 pages | 577.7 ms | 22.2 ms | **555.6 ms (96.2%)** |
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

| [Playwright · TodoMVC](bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | Saved |
|---|---:|---:|---:|
| 12 calls after load | 2.34 s | 0.27 s | **2.07 s (88.4%)** |
| Load + 12 calls | 2.65 s | 0.56 s | **2.09 s (78.9%)** |

On the Playwright demo, each tool added three tasks, marked the third as done and cleared it. Both returned the correct two tasks in all 10 runs. Times are averages.

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [Benchmarks](bench/README.md) · [Raw data](results/)

### What happens with five agents? · v0.1.0

In one test, five clients triggered one Chrome approval prompt with BloodTab and five with Google. Approval time depends on the user. The last client disconnecting starts a 10-second idle timer. Chrome can ask again after the background process exits.

<a id="macos"></a>

## Quick start · macOS 15+ · Apple Silicon

[BloodTab 0.2.0 · macOS arm64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-macos-arm64.tar.gz) · Ad hoc signed, without Apple notarization.

[macOS 15 & 26 · Chrome + Edge · 32/32 tasks passed](https://github.com/HMGeek/BloodTab/actions/runs/52477622312)

Enable remote debugging in Chrome at `chrome://inspect/#remote-debugging`. Run these commands in Terminal, restart Codex and approve the connection in Chrome.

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

## Quick start · Windows x64

Download and verify BloodTab in PowerShell. Choose one connection mode below in the same window.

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

[Download for Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/485a5fd12a88b414d998d649528df8c3bf3a81cb/BloodTab-v0.2.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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
| `navigate_page` · `wait_for` | Wait for text on the page, in same-origin frames or in open shadow roots. |
| `take_snapshot` · `take_screenshot` | Read text and control IDs. Capture the viewport as WebP, JPEG or PNG. |
| `interactiveOnly` · `contains` · `clip` | Filter controls and text. Crop a screenshot to a viewport rectangle. |
| `click` · `fill` · `press_key` | Use the latest snapshot’s UID to fill a field or click. Send a key or shortcut. |
| `evaluate_script` | Run a JavaScript function with no arguments and return its JSON value. |
| `hover` · `scroll` · `batch` | Hover, scroll or run up to 32 steps. A failed step stops the batch. |

`new_page` and `navigate_page` wait for `DOMContentLoaded` by default. For images, use `waitUntil: "load"`. The readiness timeout defaults to 15,000 ms.

## Connection settings

| Connection settings | Description |
|---|---|
| `BLOODTAB_PORT` | Local port, default 9222. Keep it private. |
| `BLOODTAB_ACTIVE_PORT` | Path to Chrome’s port file. Takes priority over the port number. |
| `BLOODTAB_GROUP` | Use the same group and endpoint to share a connection. Different groups still share profile data. |
| `BLOODTAB_BROWSER` | `chrome` · `edge` · `auto`. Used when neither a port file nor a port is set. `auto` requires a single detected profile. |

## Build from source

**macOS** · [Blood 0.0.25](https://github.com/anomalyco/blood/releases/tag/v0.0.25) + Xcode Command Line Tools · `bash build-macos.sh`

**Windows** · Requires Blood 0.0.25, Visual Studio 2022 C++ Build Tools and the Windows SDK. Run from the repository root.

```powershell
.\build.cmd
```

[MIT](LICENSE) · [Third-party licenses](THIRD_PARTY.md)
