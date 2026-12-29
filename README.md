# BloodTab

**English** · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md)<br>
[Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Русский](docs/README.ru.md)

**Share one Chrome connection across AI agents. Each agent controls its own tabs.**

A Windows MCP server for Chrome. One 567 KiB executable, built with Blood and C++. No Node.js required.

![BloodTab vs. Google Chrome DevTools MCP](docs/bloodtab.webp)

[Video with sound · 1080p · MP4 · 0:36](docs/bloodtab.mp4?raw=1)

## BloodTab vs. Google Chrome DevTools MCP

| Task | Google | BloodTab | Saved |
|---|---:|---:|---:|
| Fill and confirm a form in 10 steps | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| Order page snapshot (tokens) | 11,024 | 5,834 | **5,190 (47.1%)** |
| Peak memory, 10 clients | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

Both tools completed all 30 runs on the same 250-row test page. Times are averages. Memory excludes Chrome.

| [Read 10 live 4399 game pages](bench/README.md#4399-live-pages) | Chrome DevTools MCP | BloodTab |
|---|---:|---:|
| Successful reads | 100/100 | 98/100 |
| Total time | 87.27 s | 95.92 s |

10 paired rounds with separate Chrome profiles. Total time includes failed reads and network waits. The tools completed different numbers of reads, so no speedup is claimed.

Chrome 159 · BloodTab 0.1.0 · Chrome DevTools MCP 1.15.0 · [Benchmarks](bench/README.md) · [Raw data](results/)

### What happens with five agents?

In one test, five clients triggered one Chrome approval prompt with BloodTab and five with Google. Approval time depends on the user. The last client disconnecting starts a 10-second idle timer. Chrome can ask again after the background process exits.

## Quick start · Windows x64

Run this block once in PowerShell to download, verify and extract BloodTab. Register it with Codex in the same window.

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

Start Chrome with a separate profile each time you need it. Adjust the Chrome path if necessary.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

Restart Codex. All clients share cookies and sign-ins. Connect only agents you trust.

**Try it**

> Open example.com in a background tab, read the heading, take a WebP screenshot, then close only the tab you opened.

<details>
<summary>Use a running Chrome session instead</summary>

Enable remote debugging at `chrome://inspect/#remote-debugging`. Register with the command below instead of the default one. Set the path to your profile’s DevToolsActivePort and approve the Chrome prompt.

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

</details>

<details>
<summary>Manual download · Other MCP clients</summary>

[Download for Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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
