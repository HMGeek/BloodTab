# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

多個 AI 共用一條 Chrome 連線，各自操作自己的分頁。

**[下載 Windows x64 版](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [測試方法](../bench/README.zh-CN.md) · [原始資料](../results/)

## 與 Google 官方 Chrome DevTools MCP 比較

| 測試項目 | Google | BloodTab | 節省 |
|---|---:|---:|---:|
| 填寫表單並確認結果，共 10 步 | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| 訂單頁面快照（Token） | 11,024 | 5,834 | **5,190 (47.1%)** |
| 10 個用戶端的記憶體用量峰值 | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

在同一個含 250 筆訂單的測試頁面上，雙方各執行 30 次，全數成功。耗時取平均值，記憶體用量不含 Chrome。

## 快速開始

解壓縮至 `C:\Tools\BloodTab`，在 PowerShell 中使用獨立設定檔啟動 Chrome，再將 BloodTab 加入 Codex。請依安裝位置調整路徑。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

重新啟動 Codex。各用戶端共用 Cookie 和登入狀態，請只連接受信任的 AI。

<details>
<summary>其他 MCP 用戶端設定</summary>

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

[MIT](../LICENSE) · [第三方授權](../THIRD_PARTY.md)
