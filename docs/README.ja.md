# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**複数の AI エージェントが Chrome への接続を共有し、それぞれ自分のタブを操作します。**

Blood と C++ で開発した Windows 用 Chrome MCP サーバーです。実行ファイルは 568.5 KiB で、Node.js は不要です。

![BloodTab · Google 公式 Chrome DevTools MCP との比較](bloodtab.webp)

[音声付き動画 · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## Google 公式 Chrome DevTools MCP との比較

| 測定項目 | Google | BloodTab | 削減量 |
|---|---:|---:|---:|
| フォーム入力から確認までの 10 ステップ | 1.86 s | 0.28 s | **1.58 s (85.0%)** |
| 注文ページのスナップショット（トークン数） | 11,024 | 5,834 | **5,190 (47.1%)** |
| クライアント 10 台接続時の最大メモリ使用量 | 1395.5 MB | 34.3 MB | **1361.2 MB (97.5%)** |

250 行の注文表がある同じテストページで、両ツールとも 30 回すべて成功しました。所要時間は平均値で、メモリ使用量は Chrome を除きます。

| [4399 のゲーム紹介 10 ページの読み取り](../bench/README.md#4399-live-pages) | Chrome DevTools MCP | BloodTab | 削減量 |
|---|---:|---:|---:|
| 読み取り成功 | 100/100 | 100/100 | — |
| 合計時間 | 79.27 s | 41.78 s | **37.49 s (47.3%)** |

別々の Chrome プロファイルで各ツールが 5 回ずつ先行。完全な読み込みを待ち、再試行なしで 100 組すべてが一致しました。所要時間は通信環境に依存します。

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [測定方法](../bench/README.md) · [測定データ](../results/)

### 5 クライアントの同時接続 · v0.1.0

今回の許可ダイアログは BloodTab が 1 回、Google が 5 回でした。手動操作の時間は速度比較から除外しています。最後の切断から約 10 秒後にプロセスが終了し、再接続時に再び許可を求められる場合があります。

## 使い方 · Windows x64

PowerShell で次のコマンドを実行し、ダウンロード、検証、展開します。同じウィンドウで Codex に一度だけ登録します。

```powershell
$dir = "$env:LOCALAPPDATA\BloodTab\0.1.1"
& {
    $ErrorActionPreference = "Stop"
    $zip = "$env:TEMP\BloodTab-0.1.1.zip"
    Invoke-WebRequest -UseBasicParsing "https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip" -OutFile $zip
    if ((Get-FileHash $zip -Algorithm SHA256).Hash -ne "eae85d263aea33f86e5034b6ad32814fe74f56cfdacc550a1c65992e21bccb49") { throw "SHA-256 mismatch" }
    Expand-Archive -LiteralPath $zip -DestinationPath $dir -Force
    codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
}
```

専用の Chrome を起動するときに実行します。必要に応じてパスを変更してください。

```powershell
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

Codex を再起動します。Cookie とログイン状態が共有されるため、信頼できるエージェントだけを接続してください。

**使用例**

> example.com をバックグラウンドで開き、見出しを読み、WebP で画面を保存して、今開いたタブだけを閉じてください。

<details>
<summary>起動中の Chrome に接続する場合</summary>

開いている Chrome で `chrome://inspect/#remote-debugging` からリモートデバッグを有効にします。通常の登録コマンドの代わりに、実際の DevToolsActivePort のパスを指定して以下を実行し、接続を許可します。

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

</details>

<details>
<summary>手動ダウンロード · その他の MCP クライアントの設定</summary>

[Windows x64 版をダウンロード](https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## ツール一覧

| MCP | 説明 |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | バックグラウンドで開き、自分のタブを一覧表示、選択、終了します。`all: true` で表示した他のタブは読み取り専用です。 |
| `navigate_page` · `wait_for` | 移動、戻る、再読み込み、メイン文書の文字列待機。 |
| `take_snapshot` · `take_screenshot` | テキストと操作対象の ID を取得し、表示領域を WebP、JPEG、PNG で保存します。 |
| `click` · `fill` · `press_key` | 最新の UID で入力やクリックを行い、キーやショートカットを送ります。 |
| `evaluate_script` | 引数なしの JavaScript 関数を実行し、JSON で返します。 |

`new_page` と `navigate_page` は既定で `DOMContentLoaded` を待ちます。画像も待つには `waitUntil: "load"` を指定します。待ち時間の既定値は 15,000 ミリ秒です。

## 接続設定

| 接続設定 | 説明 |
|---|---|
| `BLOODTAB_PORT` | ローカル専用ポート。既定値は 9222 です。 |
| `BLOODTAB_ACTIVE_PORT` | Chrome のポートファイル。ポート番号より優先されます。 |
| `BLOODTAB_GROUP` | 同じグループと接続先で接続を共有します。グループを分けてもログイン状態は共有されます。 |

## ソースからビルド

Blood 0.0.25、Visual Studio 2022 C++ Build Tools、Windows SDK が必要です。リポジトリのルートで実行します。

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [サードパーティのライセンス](../THIRD_PARTY.md)
