**English** · [简体中文](README.zh-CN.md)

# Build and benchmark

Use Windows x64, Blood 0.0.25, VS 2022 C++ Build Tools and the Windows SDK. The benchmark also requires Python 3.12, Node.js 24, npm and Chrome. Run from the repository root.

```powershell
.\build.cmd
.\benchmark.cmd
```

Set `CHROME` to the full executable path if Chrome is installed elsewhere. Running the benchmark updates [results](../results/).

## Browser tasks

[Highlights](../README.md#bloodtab-vs-google-chrome-devtools-mcp) · [All 160 runs and per-call timings](../results/workflows.json) · [Local pages](workflows.html) · [Runner](workflows.py)

Each tool returned 80 correct results with no retries. BloodTab finished first in 79 of 80 pairs. In round 3, comparing fares took Google 25.6 ms and BloodTab 64.0 ms. The cart mean includes Google's 2.76 s run in round 8.

| Task | Chrome DevTools MCP | BloodTab | Saved |
|---|---:|---:|---:|
| Search docs and open a guide | 832.9 ms | 81.8 ms | **751.0 ms (90.2%)** |
| Filter and rank issues | 561.8 ms | 18.1 ms | **543.7 ms (96.8%)** |
| Total 12 receipts across 3 pages | 577.7 ms | 22.2 ms | **555.6 ms (96.2%)** |
| Compare fares in 3 tabs | 34.4 ms | 23.9 ms | **10.6 ms (30.7%)** |
| Wait for a report (600 ms delay) | 679.0 ms | 629.0 ms | **50.0 ms (7.4%)** |
| Add items and check shipping | 1202.9 ms | 20.9 ms | **1182.0 ms (98.3%)** |
| Extract 9 links from 60 entries | 221.9 ms | 1.6 ms | **220.3 ms (99.3%)** |
| Switch to dark mode and save a PNG | 571.7 ms | 97.4 ms | **474.3 ms (83.0%)** |


| Task | Calls | Verified result | Faster rounds, Google / BloodTab |
|---|---:|---|---:|
| Search docs, press Enter, follow a link | 7 | Export shortcut Ctrl + Shift + E | 0 / 10 |
| Filter and rank open issues | 5 | #211, #209, #212, #207 in order | 0 / 10 |
| Read three expense pages | 7 | All 12 amounts, total $640 | 0 / 10 |
| Switch among three open tabs | 7 | Three fares with fees, Coast cheapest at $129 | 1 / 9 |
| Start a report and wait for the result | 4 | 1,284 visits after a 600 ms page delay | 0 / 10 |
| Add a bag and two mugs | 7 | Correct quantities, free shipping, $54 total | 0 / 10 |
| Extract stable releases | 1 | All 9 titles and paths out of 60 entries | 0 / 10 |
| Switch to dark mode and capture a PNG | 4 | Dark mode active, identical decoded RGB pixels | 0 / 10 |

**Method**

Run `.\benchmark.cmd --workflows` from the repository root. Each tool gets a fresh headless Chrome 159 profile per round. The tools run one at a time, alternating which starts first. Task order rotates each round. Initial tabs load locally and settle for 500 ms before timing. The timer runs from the first MCP call through the last response, including any navigation and waits within the task. PNG decoding, initial setup, public network latency and model inference are excluded.

Both tools use the same call sequence per task. The first five tasks use page snapshots. The other three use the same read-only JavaScript for each tool. Link extraction measures a single script call. The table reports means over pairs where both results were correct. Savings use unrounded times.

[4 tasks at real speed](../docs/tasks.mp4?raw=1) · [Recording data](../results/workflow-clips.json) · [Recorder](film_workflows.py) · [Earlier demo](../docs/bloodtab.mp4?raw=1)

The animated demo uses ten-run averages for the six tasks that saved over 80% of the time. The separate 12-second recording shows four of five recorded tasks, aligned at the first command and played at normal speed. Those timers include capture overhead. To record again, run `.\build\venv\Scripts\python.exe -X utf8 bench\film_workflows.py`.

## Order recording

The [raw comparison](../docs/orders.mp4?raw=1) and [18-second cut](../docs/sprint.mp4?raw=1) show run 1 at normal speed. Both tools verified all 50 orders. BloodTab took **7.15 seconds less per batch of 10** on average (89.9%).

| Run | Chrome DevTools MCP 1.15.0 (s) | BloodTab 0.1.1 (s) |
|---|---:|---:|
| 1 | 7.396 | 0.517 |
| 2 | 7.397 | 0.776 |
| 3 | 7.783 | 1.062 |
| 4 | 7.557 | 0.786 |
| 5 | 9.620 | 0.879 |
| **Mean** | **7.951** | **0.804** |

Two fresh headless Chrome 159 instances loaded the same [local order form](orders.html). Both timers started together after loading. For each order, the script read the page, filled in the ID, clicked Save and read back the row and count. Each timer stopped on the tenth readback. The 40 calls per side include recording overhead and exclude startup, page loads and model inference.

[Chrome frames](record.py) are [played back](render.py) using their capture timestamps. The timers use [recorded MCP response times](../results/recordings.json). To reproduce after setup, install FFmpeg and replace `orders-XXXXXXXXXX` with the folder printed by the recorder.

```powershell
$py = '.\build\venv\Scripts\python.exe'
& $py -X utf8 bench\record.py
& $py -X utf8 bench\render.py .playwright-mcp\orders-XXXXXXXXXX
```

## Reading the numbers

Both tools waited for full page load and completed all 30 form tasks. BloodTab was faster in every pair.

- **Time**. BloodTab 0.1.1 and Chrome DevTools MCP 1.15.0 each ran 30 times in Chrome 159, alternating order. Each run opened a tab, navigated, captured a snapshot, filled a field, clicked, waited, captured a second snapshot, clicked again, read the result and closed the tab. The README reports the mean of [flow_ms](../results/trials.jsonl), excluding model inference, browser startup and consent.
- **Tokens**. We counted the first snapshot with o200k_base. Both tools returned IDs for all 254 target controls. The task clicked two buttons.
- **Memory**. Once 10 clients connected, we sampled their [process trees](../results/processes.jsonl) once a second for 60 seconds. We report peak combined private bytes, including the BloodTab daemon and excluding Chrome. One MB is 1,000,000 bytes.
- **Savings**. We divided the difference by the Google baseline before rounding.

## From 25 to 1,000 orders

[Runner](scale.py) · [Raw measurements](../results/scale.json)

After full load, each tool took a snapshot, captured a PNG, clicked the last row and read back the order ID. Each time below sums the four mean MCP round trips across 12 runs per size. Both tools found every button and returned the right order in all 36 runs each. Loading, token counting and PNG decoding are excluded.

| Rows | Chrome DevTools MCP | BloodTab | Saved |
|---:|---:|---:|---:|
| 25 | 557.6 ms | 207.9 ms | 349.7 ms (62.7%) |
| 250 | 689.5 ms | 274.8 ms | 414.6 ms (60.1%) |
| 1,000 | 1,052.0 ms | 449.7 ms | 602.3 ms (57.3%) |

Each cell shows **Google → BloodTab**. Times are in milliseconds and tokens cover the snapshot text only. This table has one button per row. The separate form test above also includes a text field, other buttons and an iframe.

| Rows | Snapshot | Snapshot tokens | PNG | Click | Read back |
|---:|---:|---:|---:|---:|---:|
| 25 | 19.9 → 15.6 | 1,199 → 613 | 64.7 → 186.3 | 256.9 → 5.0 | 216.1 → 1.1 |
| 250 | 129.7 → 100.5 | 11,214 → 6,048 | 60.0 → 163.5 | 280.2 → 9.7 | 219.5 → 1.2 |
| 1,000 | 481.9 → 361.1 | 47,965 → 24,798 | 58.2 → 74.6 | 284.5 → 11.3 | 227.5 → 2.7 |

**Smaller screenshots took longer.** All 36 pairs matched pixel for pixel at 1,264 × 805. At 1,000 rows the PNG shrank from 92,972 to 65,249 bytes (29.8%) and took 16.4 ms longer on average. BloodTab took longer to capture a PNG in all 36 pairs and returned a snapshot faster in 34.

Each tool used a fresh headless Chrome profile per round. The tools alternated going first. Each size ran first four times. We hid scrollbars to equalize the capture area and took the screenshot before clicking. Timings include the first capture and each tool’s default waits.

## Concurrent clients

[Runner](parallel.py) · [Batch times, memory and returned values](../results/parallel.json)

Each client took a snapshot, clicked its own counter and read the tab label and updated count. Each tool ran two sessions of five batches per client count, reversing tool order between sessions. Clients shared one fresh Chrome instance per session. Timing starts at dispatch and ends when the last result returns, excluding setup. Both tools returned all 160 expected values each.

| Clients | Google mean (min–max) | BloodTab mean (min–max) | Time saved | Mean memory after each batch, Google → BloodTab |
|---:|---:|---:|---:|---:|
| 1 | 475.1 ms (464–499) | 8.9 ms (3–23) | 98.1% | 144.2 → 11.0 MB |
| 5 | 966.1 ms (494–2,976) | 27.5 ms (15–59) | 97.1% | 716.8 → 21.5 MB |
| 10 | 1,189.7 ms (508–2,887) | 39.4 ms (27–87) | 96.7% | 1,406.1 → 34.7 MB |

With 10 clients, seven Google batches finished in 508–641 ms. Three took over two seconds, pulling the mean up. Memory here averages MCP process-tree private bytes after each batch, excluding Chrome. The front page also reports a separate 60-second idle peak.

With dependencies installed, the first two commands summarize the published data offline. The last two run live and write to `.playwright-mcp/`, preserving the published files.

```powershell
python -X utf8 bench/scale.py
python -X utf8 bench/parallel.py
.\benchmark.cmd --scale
.\benchmark.cmd --parallel
```

## Listing 45 tabs

From process launch to the first default response, Google took 764.1 ms and BloodTab took 61.5 ms on average. Their default views differ. Google listed all 45 tabs, while the new BloodTab client owned none. The comparison below requests all 45 from both tools.

Across [30 form runs](../results/trials.jsonl), listing the same 45 tabs after connecting took 4.32 ms on average with Google and 2.09 ms with BloodTab (51.8% less). Text output fell from 906 to 810 tokens. BloodTab used `all: true` to include other clients’ tabs as read-only entries.

## Slow image test

[Script](slow_resource.py) · [Observed timings](../results/slow-resource.json)

Run `.\build\venv\Scripts\python.exe bench\slow_resource.py` after setup. The local page delays a deferred script by 350 ms and an image by 17 seconds. On the default settings, 0.1.0 reported a timeout after 15.09 s. In 0.1.1, the text and the title set by the script were available after 0.45 s while the image was still loading.

This measures when the page becomes readable. For a full load, `waitUntil: "load"` still timed out at 15 s and succeeded at 17.06 s with `timeout: 22000`. The timeout applies to the readiness check after Chrome accepts the navigation. The form and TodoMVC tests both wait for full load.

## TodoMVC

[Playwright demo](https://demo.playwright.dev/todomvc/) · [Runner](todomvc.py) · [Raw data](../results/todomvc.json) · [Offline report](report_todomvc.py)

Each tool starts with a fresh Chrome profile in every round. The order alternates, so each goes first five times. Both wait for the page to load. The 12 MCP calls include three snapshots, three fills, three Enter presses, two clicks and a read-only JavaScript call. The browser adds Plan, Build and Ship. The tool checks Ship, clicks Clear completed and reads back Plan and Build, both unchecked.

All 20 runs returned the expected list. No retries or discarded runs. BloodTab took less time in all ten pairs, both with and without navigation. The table shows milliseconds per run. The README uses arithmetic means, with savings calculated before rounding. Browser startup, MCP connection, blank-tab creation and model inference are excluded. The public demo and network conditions can change.

| Round | First | Official actions | BloodTab actions | Official load | BloodTab load |
|---:|---|---:|---:|---:|---:|
| 1 | BloodTab | 2242.6 | 215.1 | 255.7 | 392.2 |
| 2 | Official | 2270.8 | 219.8 | 290.9 | 249.1 |
| 3 | BloodTab | 2284.5 | 93.8 | 280.4 | 233.0 |
| 4 | Official | 2257.4 | 67.1 | 275.2 | 222.2 |
| 5 | BloodTab | 2390.8 | 276.2 | 282.4 | 258.9 |
| 6 | Official | 2410.5 | 184.2 | 307.3 | 312.6 |
| 7 | BloodTab | 2388.4 | 692.1 | 458.3 | 369.1 |
| 8 | Official | 2323.4 | 174.9 | 279.4 | 244.6 |
| 9 | BloodTab | 2421.5 | 412.0 | 313.2 | 255.0 |
| 10 | Official | 2439.3 | 389.1 | 278.7 | 328.8 |

From the repository root, run the first command to recompute the published results offline. The second runs the live demo and writes `.playwright-mcp/todomvc.json`.

```powershell
python -X utf8 bench/report_todomvc.py
.\benchmark.cmd --todomvc
```

## Chrome permission prompts · 0.1.0

Enable remote debugging in a fresh Chrome profile. Replace the file paths below with your profile's actual paths. Run each group separately, record the window and approve the prompts manually. Wait until all five clients disconnect before starting the next group.

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

We saw five prompts for [Google](../results/permission-official.json) and one for [BloodTab](../results/permission-bt.json). Three Google clients timed out waiting for approval. All five BloodTab clients connected. Manual response times affect these results.
