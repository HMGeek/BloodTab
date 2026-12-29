# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · [繁體中文](README.zh-TW.md) · **日本語** · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**いつもの Chrome のまま、小さなツールで AI のブラウザ操作を高速化。**

BloodTab は [Blood](https://blood.so/) と C++ で開発した 568.5 KiB の Windows 用 MCP サーバーです。接続を許可すると、複数の AI がログイン状態を共有し、それぞれのバックグラウンドタブで作業できます。Node.js は不要です。

[![BloodTab · 5つの操作を録画](agents.webp)](agents.mp4?raw=1)

[5つの操作を録画 · 0:28](agents.mp4?raw=1) · [8項目の測定結果](../bench/README.md#browser-tasks) · [音声付き動画 · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## Google 公式 Chrome DevTools MCP との比較

両ツールとも80回すべて正しい結果を返しました。ローカルページの読み込み後に各項目を10回測定した平均です。AIの推論時間は含みません。

| 測定項目 | Chrome DevTools MCP | BloodTab | 削減量 |
|---|---:|---:|---:|
| ドキュメントを検索してショートカットを確認 | 832.9 ms | 81.8 ms | **751.0 ms (90.2%)** |
| 未解決の課題を投票順に並べ替え | 561.8 ms | 18.1 ms | **543.7 ms (96.8%)** |
| 3ページの経費12件を合計 | 577.7 ms | 22.2 ms | **555.6 ms (96.2%)** |
| 3タブで手数料込みの運賃を比較 | 34.4 ms | 23.9 ms | **10.6 ms (30.7%)** |
| レポートの生成を待つ（600 ms） | 679.0 ms | 629.0 ms | **50.0 ms (7.4%)** |
| 商品を追加して送料と合計を確認 | 1202.9 ms | 20.9 ms | **1182.0 ms (98.3%)** |
| 60件から9つのリンクを抽出 | 221.9 ms | 1.6 ms | **220.3 ms (99.3%)** |
| ダークモードに切り替えてPNGを撮影 | 571.7 ms | 97.4 ms | **474.3 ms (83.0%)** |

<details>
<summary>その他の測定 · フォーム、トークン、メモリ、並列実行、TodoMVC</summary>

| 測定項目 | Chrome DevTools MCP | BloodTab | 削減量 |
|---|---:|---:|---:|
| フォーム入力から確認までの 10 ステップ | 1.86 s | 0.28 s | **1.58 s (85.0%)** |
| 注文ページのスナップショット（トークン数） | 11,024 | 5,834 | **5,190 (47.1%)** |
| クライアント 10 台接続時の最大メモリ使用量 | 1395.5 MB | 34.3 MB | **1361.2 MB (97.5%)** |
| [注文1,000件・4回の呼び出し合計](../bench/README.md#from-25-to-1000-orders) | 1,052.0 ms | 449.7 ms | **602.3 ms (57.3%)** |
| [注文1,000件のスナップショット（トークン）](../bench/README.md#from-25-to-1000-orders) | 47,965 | 24,798 | **23,167 (48.3%)** |
| [10クライアント同時実行・1バッチ](../bench/README.md#concurrent-clients) | 1,189.7 ms | 39.4 ms | **1,150.3 ms (96.7%)** |

250 行の注文表がある同じテストページで、両ツールとも 30 回すべて成功しました。所要時間は平均値で、メモリ使用量は Chrome を除きます。

各ツールで12回ずつ、スナップショットと画像を取得し、最終行をクリックして注文番号を読み取りました。PNG は全画素が一致し、容量は **29.8% 減**、取得時間は平均 **16.4 ms 増**。並列テストは各10バッチで、双方とも100回すべて正しく読み取れました。Google では3バッチが2秒を超えました。

| [Playwright · TodoMVC](../bench/README.md#todomvc) | Chrome DevTools MCP | BloodTab | 削減量 |
|---|---:|---:|---:|
| 読み込み後の 12 操作 | 2.34 s | 0.27 s | **2.07 s (88.4%)** |
| 読み込み＋12 操作 | 2.65 s | 0.56 s | **2.09 s (78.9%)** |

Playwright のデモでタスクを 3 件追加し、3 件目を完了にして削除。両ツールとも 10 回すべてで残りの 2 件を正しく取得しました。表は平均時間です。

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [測定方法](../bench/README.md) · [測定データ](../results/)

### 5 クライアントの同時接続 · v0.1.0

今回の許可ダイアログは BloodTab が 1 回、Google が 5 回でした。手動操作の時間は速度比較から除外しています。最後の切断から約 10 秒後にプロセスが終了し、再接続時に再び許可を求められる場合があります。

## 使い方 · Windows x64

PowerShell で BloodTab をダウンロードして検証・展開し、同じウィンドウで次の接続方法のいずれかを選びます。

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

### 起動中の Chrome に接続する場合

Chrome で `chrome://inspect/#remote-debugging` を開き、リモートデバッグを有効にします。必要に応じてパスを変更し、接続時に Chrome の許可を求める画面で承認します。

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>専用の Chrome プロファイルを使う</summary>

専用の Chrome を起動するときに実行します。必要に応じてパスを変更してください。

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

Codex を再起動します。Cookie とログイン状態が共有されるため、信頼できるエージェントだけを接続してください。

**使用例**

> example.com をバックグラウンドで開き、見出しを読み、WebP で画面を保存して、今開いたタブだけを閉じてください。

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
