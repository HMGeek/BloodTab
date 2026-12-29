**English** · [简体中文](README.zh-CN.md)

# Build and benchmark

Use Windows x64, Blood 0.0.25, VS 2022 C++ Build Tools and the Windows SDK. The benchmark also requires Python 3.12, Node.js 24, npm and Chrome. Run from the repository root.

```powershell
.\build.cmd
.\benchmark.cmd
```

Set `CHROME` to the full executable path if Chrome is installed elsewhere. Running the benchmark updates [results](../results/).

## Reading the numbers

Both tools waited for full page load and completed all 30 form tasks. BloodTab was faster in every pair.

- **Time**. BloodTab 0.1.1 and Chrome DevTools MCP 1.15.0 each ran 30 times in Chrome 159, alternating order. Each run opened a tab, navigated, captured a snapshot, filled a field, clicked, waited, captured a second snapshot, clicked again, read the result and closed the tab. The README reports the mean of [flow_ms](../results/trials.jsonl), excluding model inference, browser startup and consent.
- **Tokens**. We counted the first snapshot with o200k_base. Both tools returned IDs for all 254 target controls. The task clicked two buttons.
- **Memory**. Once 10 clients connected, we sampled their [process trees](../results/processes.jsonl) once a second for 60 seconds. We report peak combined private bytes, including the BloodTab daemon and excluding Chrome. One MB is 1,000,000 bytes.
- **Savings**. We divided the difference by the Google baseline before rounding.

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
