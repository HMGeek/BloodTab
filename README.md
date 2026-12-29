# BloodTab

**English** · [简体中文](docs/README.zh-CN.md) · [繁體中文](docs/README.zh-TW.md) · [日本語](docs/README.ja.md) · [한국어](docs/README.ko.md)<br>
[Español](docs/README.es.md) · [Português](docs/README.pt-BR.md) · [Français](docs/README.fr.md) · [Deutsch](docs/README.de.md) · [Русский](docs/README.ru.md)

Share one Chrome connection across AI agents. Each agent controls its own tabs.

**[Download for Windows x64](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [Benchmarks](bench/README.md) · [Raw data](results/)

## BloodTab vs. Google Chrome DevTools MCP

| Task | Google | BloodTab | Saved |
|---|---:|---:|---:|
| Fill and confirm a form in 10 steps | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| Order page snapshot (tokens) | 11,024 | 5,834 | **5,190 (47.1%)** |
| Peak memory, 10 clients | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

Both tools completed all 30 runs on the same 250-row test page. Times are averages. Memory excludes Chrome.

## Quick start

Unzip the download to `C:\Tools\BloodTab`. In PowerShell, launch Chrome with a separate profile and register BloodTab with Codex. Adjust the paths if needed.

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Restart Codex. All clients share cookies and sign-ins. Connect only agents you trust.

<details>
<summary>Other MCP clients</summary>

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

[MIT](LICENSE) · [Third-party licenses](THIRD_PARTY.md)
