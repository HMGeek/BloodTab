# BloodTab

[English](../README.md) · **简体中文** · [繁體中文](README.zh-TW.md) · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

多个 AI 共用一条 Chrome 连接，各自操作自己的标签页。

**[下载 Windows x64 版](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [测试方法](../bench/README.zh-CN.md) · [原始数据](../results/)

## 与 Google 官方 Chrome DevTools MCP 对比

| 测试项目 | Google | BloodTab | 节省 |
|---|---:|---:|---:|
| 填表并确认结果，共 10 步 | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| 订单页快照（Token） | 11,024 | 5,834 | **5,190 (47.1%)** |
| 10 个客户端的峰值内存 | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

同一张 250 行订单测试页，双方各跑 30 次，全部成功。耗时取平均值，内存不含 Chrome。

## 快速开始

解压到 `C:\Tools\BloodTab`，在 PowerShell 中用独立配置启动 Chrome，再注册到 Codex。路径按实际安装位置修改。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

重启 Codex。各客户端共享 Cookie 和登录状态，请只连接受信任的 AI。

<details>
<summary>其他 MCP 客户端配置</summary>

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

[MIT](../LICENSE) · [第三方许可](../THIRD_PARTY.md)
