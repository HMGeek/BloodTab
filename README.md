# BloodTab

让多个 AI 共用一条 Chrome 连接，各自操作自己的标签页。Windows 单文件，567 KiB。

[下载 Windows x64 版（ZIP）](https://raw.githubusercontent.com/aaa1223aaa/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip) · [测试方法](bench/README.md) · [原始数据](results)

## 比 Google 官方 Chrome DevTools MCP 省多少？

| 测试项目 | Google 官方 | BloodTab | 节省 |
|---|---:|---:|---:|
| 填表并确认结果，10 步 | 1.80 秒 | 0.26 秒 | **1.54 秒（85.5%）** |
| 读取订单页快照 | 11,024 Token | 5,834 Token | **5,190 Token（47.1%）** |
| 10 个 AI 同时连接时的峰值内存 | 1,397.3 MB | 34.5 MB | **1,362.8 MB（97.5%）** |

同一台电脑、同一张 250 行订单表，双方各跑 30 次，全部成功。耗时取平均值，内存不含 Chrome。

## 快速开始

解压后，在 PowerShell 中启动独立的 Chrome，再按实际路径注册到 Codex。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

重启 Codex 即可使用。各客户端共享登录状态，请只连接受信任的 AI。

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

[MIT](LICENSE) · [第三方许可](THIRD_PARTY.md)
