# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

複数の AI エージェントが Chrome への接続を共有し、それぞれ自分のタブを操作します。

**[Windows x64 版をダウンロード](https://raw.githubusercontent.com/HMGeek/BloodTab/9b53cb04a39b6272dbcc75ce5838d95f8a745b44/BloodTab-v0.1.0-windows-x64.zip)** · 567 KiB EXE · [測定方法](../bench/README.md) · [測定データ](../results/)

## Google 公式 Chrome DevTools MCP との比較

| 測定項目 | Google | BloodTab | 削減量 |
|---|---:|---:|---:|
| フォーム入力から確認までの 10 ステップ | 1.80 s | 0.26 s | **1.54 s (85.5%)** |
| 注文ページのスナップショット（トークン数） | 11,024 | 5,834 | **5,190 (47.1%)** |
| クライアント 10 台接続時の最大メモリ使用量 | 1,397.3 MB | 34.5 MB | **1,362.8 MB (97.5%)** |

250 行の注文表がある同じテストページで、両ツールとも 30 回すべて成功しました。所要時間は平均値で、メモリ使用量は Chrome を除きます。

## 使い方

ZIP を `C:\Tools\BloodTab` に展開します。PowerShell で専用プロファイルの Chrome を起動し、BloodTab を Codex に登録します。パスは環境に合わせて変更してください。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
codex mcp add bloodtab -- C:\Tools\BloodTab\bloodtab.exe mcp
```

Codex を再起動します。Cookie とログイン状態が共有されるため、信頼できるエージェントだけを接続してください。

<details>
<summary>その他の MCP クライアントの設定</summary>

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

[MIT](../LICENSE) · [サードパーティのライセンス](../THIRD_PARTY.md)
