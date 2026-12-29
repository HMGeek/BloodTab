# BloodTab

[English](../README.md) · [简体中文](README.zh-CN.md) · **繁體中文** · [日本語](README.ja.md) · [한국어](README.ko.md)<br>
[Español](README.es.md) · [Português](README.pt-BR.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Русский](README.ru.md)

**不用換瀏覽器。一個小工具，就能讓 AI 更快地操作你每天用的 Chrome。**

BloodTab 是以 [Blood](https://blood.so/) 和 C++ 開發的 Windows MCP 伺服器，只有 568.5 KiB，不需要 Node.js。授權後，多個 AI 可以沿用你的登入狀態，各自在背景分頁中工作。

[![BloodTab · 5 項操作實錄](agents.webp)](agents.mp4?raw=1)

[5 項操作實錄 · 0:28](agents.mp4?raw=1) · [8 項實測數據](../bench/README.md#browser-tasks) · [有聲影片 · 1080p · MP4 · 0:36](bloodtab.mp4?raw=1)

## 與 Google 官方 Chrome DevTools MCP 比較

雙方各完成 80 次任務，結果全部正確。下表為本機網頁載入後每項 10 輪的平均耗時，不含 AI 推理。

| 測試項目 | Chrome DevTools MCP | BloodTab | 節省 |
|---|---:|---:|---:|
| 搜尋文件並查詢快捷鍵 | 832.9 毫秒 | 81.8 毫秒 | **751.0 毫秒 (90.2%)** |
| 篩選未解決的問題並依票數排序 | 561.8 毫秒 | 18.1 毫秒 | **543.7 毫秒 (96.8%)** |
| 翻 3 頁，加總 12 筆費用 | 577.7 毫秒 | 22.2 毫秒 | **555.6 毫秒 (96.2%)** |
| 切換 3 個分頁比較含手續費的票價 | 34.4 毫秒 | 23.9 毫秒 | **10.6 毫秒 (30.7%)** |
| 等待報表生成（延遲 600 毫秒） | 679.0 毫秒 | 629.0 毫秒 | **50.0 毫秒 (7.4%)** |
| 加入購物車並確認運費與總價 | 1202.9 毫秒 | 20.9 毫秒 | **1182.0 毫秒 (98.3%)** |
| 從 60 筆記錄擷取 9 個連結 | 221.9 毫秒 | 1.6 毫秒 | **220.3 毫秒 (99.3%)** |
| 切換深色模式並擷取 PNG | 571.7 毫秒 | 97.4 毫秒 | **474.3 毫秒 (83.0%)** |

<details>
<summary>更多測試 · 表單、Token、記憶體、並行與待辦清單</summary>

| 測試項目 | Chrome DevTools MCP | BloodTab | 節省 |
|---|---:|---:|---:|
| 填寫表單並確認結果，共 10 步 | 1.86 s | 0.28 s | **1.58 s (85.0%)** |
| 訂單頁面快照（Token） | 11,024 | 5,834 | **5,190 (47.1%)** |
| 10 個用戶端的記憶體用量峰值 | 1395.5 MB | 34.3 MB | **1361.2 MB (97.5%)** |
| [1,000 筆訂單，4 次呼叫合計](../bench/README.md#from-25-to-1000-orders) | 1,052.0 ms | 449.7 ms | **602.3 ms (57.3%)** |
| [1,000 筆訂單快照（Token）](../bench/README.md#from-25-to-1000-orders) | 47,965 | 24,798 | **23,167 (48.3%)** |
| [10 個用戶端同時操作，整批耗時](../bench/README.md#concurrent-clients) | 1,189.7 ms | 39.4 ms | **1,150.3 ms (96.7%)** |

在同一個含 250 筆訂單的測試頁面上，雙方各執行 30 次，全數成功。耗時取平均值，記憶體用量不含 Chrome。

1,000 筆訂單各測 12 輪，依序讀取快照、截圖、點選最後一列並讀回訂單編號。截圖像素相同，檔案**縮小 29.8%**，但平均**多花 16.4 毫秒**。並行測試各跑 10 批，雙方各 100 次讀取都正確，官方有 3 批超過 2 秒。

| [Playwright · TodoMVC](../bench/README.zh-CN.md#todomvc) | Chrome DevTools MCP | BloodTab | 節省 |
|---|---:|---:|---:|
| 載入後操作 12 步 | 2.34 s | 0.27 s | **2.07 s (88.4%)** |
| 載入頁面 + 12 步 | 2.65 s | 0.56 s | **2.09 s (78.9%)** |

在 Playwright 示範頁新增 3 項待辦，勾選並清除第 3 項，再讀取剩下的 2 項。雙方各跑 10 輪，結果全對，表中為平均耗時。

</details>

Chrome 159 · BloodTab 0.1.1 · Chrome DevTools MCP 1.15.0 · [測試方法](../bench/README.zh-CN.md) · [原始資料](../results/)

### 5 個 AI 同時連線時要授權幾次？ · v0.1.0

本次測試中，BloodTab 顯示 1 次授權提示，Google 官方顯示 5 次。速度比較不含人工授權時間。最後一個用戶端中斷連線約 10 秒後，背景程式會結束，再次連線可能需要重新授權。

## 快速開始 · Windows x64

在 PowerShell 下載、驗證並解壓縮 BloodTab。接著在同一個視窗中選擇以下一種連線方式。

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

### 連線至已開啟的 Chrome

開啟 Chrome 的 `chrome://inspect/#remote-debugging` 並啟用遠端偵錯。若使用自訂使用者資料夾，請調整路徑。連線時依 Chrome 提示授權。

```powershell
codex mcp add bloodtab --env "BLOODTAB_ACTIVE_PORT=$env:LOCALAPPDATA\Google\Chrome\User Data\DevToolsActivePort" -- "$dir\bloodtab.exe" mcp
```

<details>
<summary>使用獨立的 Chrome 設定檔</summary>

需要啟動專用 Chrome 時執行此命令，請依安裝位置調整路徑。

```powershell
codex mcp add bloodtab -- "$dir\bloodtab.exe" mcp
& "$env:ProgramFiles\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 "--user-data-dir=$env:LOCALAPPDATA\BloodTab-Chrome"
```

</details>

重新啟動 Codex。各用戶端共用 Cookie 和登入狀態，請只連接受信任的 AI。

**試試這句話**

> 在背景開啟 example.com，讀出標題，擷取 WebP 畫面，最後只關閉剛開啟的分頁。

<details>
<summary>手動下載 · 其他 MCP 用戶端設定</summary>

[下載 Windows x64 版](https://raw.githubusercontent.com/HMGeek/BloodTab/e7836cacd6eda32969002509cbd5f29e084cdd72/BloodTab-v0.1.1-windows-x64.zip) → `C:\Tools\BloodTab\bloodtab.exe`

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

## 工具用法

| MCP | 說明 |
|---|---|
| `new_page` · `list_pages` · `select_page` · `close_page` | 在背景開啟分頁，列出及切換自己的分頁，依編號關閉。`all: true` 顯示的其他分頁僅供檢視。 |
| `navigate_page` · `wait_for` | 前往網址、返回或重新整理，等待主頁面出現指定文字。 |
| `take_snapshot` · `take_screenshot` | 讀取文字和控制項編號，擷取可視區域，支援 WebP、JPEG 和 PNG。 |
| `click` · `fill` · `press_key` | 使用最新快照的 UID 填寫欄位、點擊或傳送按鍵組合。 |
| `evaluate_script` | 執行無參數 JavaScript 函式並傳回 JSON 結果。 |

`new_page` 和 `navigate_page` 預設等到 `DOMContentLoaded`。需等待圖片時用 `waitUntil: "load"`，預設等待 15,000 毫秒。

## 連線設定

| 連線設定 | 說明 |
|---|---|
| `BLOODTAB_PORT` | 本機偵錯連接埠，預設為 9222。請勿對外開放。 |
| `BLOODTAB_ACTIVE_PORT` | Chrome 連接埠檔案路徑，優先於連接埠號碼。 |
| `BLOODTAB_GROUP` | 相同群組與端點共用連線。不同群組仍共用瀏覽器登入狀態。 |

## 從原始碼建置

需要 Blood 0.0.25、Visual Studio 2022 C++ Build Tools 和 Windows SDK。在儲存庫根目錄執行。

```powershell
.\build.cmd
```

[MIT](../LICENSE) · [第三方授權](../THIRD_PARTY.md)
