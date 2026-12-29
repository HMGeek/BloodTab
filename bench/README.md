**English** · [简体中文](README.zh-CN.md)

# Build and benchmark

Use Windows x64, Blood 0.0.25, VS 2022 C++ Build Tools and the Windows SDK. The benchmark also requires Python 3.12, Node.js 24, npm and Chrome. Run from the repository root.

```powershell
.\build.cmd
.\benchmark.cmd
```

Set `CHROME` to the full executable path if Chrome is installed elsewhere. Running the benchmark updates [results](../results/).

## Reading the numbers

- **Time**. BloodTab 0.1.0 and Chrome DevTools MCP 1.15.0 each ran 30 times in Chrome 159, alternating order. Each run opened a tab, navigated, captured a snapshot, filled a field, clicked, waited, captured a second snapshot, clicked again, read the result and closed the tab. The README reports the mean of [flow_ms](../results/trials.jsonl), excluding model inference, browser startup and consent.
- **Tokens**. We counted the first snapshot with o200k_base. Both tools returned IDs for all 254 target controls. The task clicked two buttons.
- **Memory**. Once 10 clients connected, we sampled their [process trees](../results/processes.jsonl) once a second for 60 seconds. We report peak combined private bytes, including the BloodTab daemon and excluding Chrome. One MB is 1,000,000 bytes.
- **Savings**. We divided the difference by the Google baseline before rounding.

## 4399 live pages

[Raw reads](../results/4399.json) · [Runner and page IDs](live4399.py) · [Offline report](report4399.py)

```powershell
python -X utf8 bench/report4399.py
.\benchmark.cmd --live4399
```

The first command recomputes the published results offline with Python 3.12. The second makes 200 live page visits and writes `.playwright-mcp/live4399.json`. It leaves the published sample intact.

Each round starts two separate Chrome profiles. After an untimed MCP handshake and blank-tab warmup, the clients visit the same URL back to back before moving on. Each tool goes first in five rounds. A seeded rotation puts each of the ten fixed pages in each position once. Caches can warm within a round. DNS, network and server conditions can still vary.

Time runs from the navigation request through the MCP response to the same JavaScript read. Both tools wait for page load with a 15 s navigation limit. A valid read requires a completed load, exact URL, expected title prefix and nonempty intro. Each pair compares SHA-256 over the title, URL and first 94 characters after the intro marker. The task excludes search, game launch and AI inference.

| Round | First | Matches | Official (s) | BloodTab (s) | Official − BloodTab (s) |
|---:|---|---:|---:|---:|---:|
| 1 | BloodTab | 10/10 | 10.004 | 10.564 | -0.559 |
| 2 | Official | 10/10 | 8.938 | 4.011 | +4.927 |
| 3 | BloodTab | 8/10 | 9.110 | 50.080 | — |
| 4 | Official | 10/10 | 7.994 | 4.942 | +3.052 |
| 5 | BloodTab | 10/10 | 7.555 | 4.244 | +3.311 |
| 6 | Official | 10/10 | 9.211 | 4.464 | +4.747 |
| 7 | BloodTab | 10/10 | 8.837 | 4.419 | +4.418 |
| 8 | Official | 10/10 | 9.882 | 4.986 | +4.897 |
| 9 | BloodTab | 10/10 | 8.025 | 3.589 | +4.436 |
| 10 | Official | 10/10 | 7.713 | 4.627 | +3.086 |

Times in seconds sum all attempts, including failures. No retries or outlier removal. Positive differences favor BloodTab. We withhold an overall speedup when any pair fails or differs. These ten pages on one site do not represent the wider web.

Chrome DevTools MCP completed 100/100 reads in 87.27 s. BloodTab completed 98/100 in 95.92 s. The 98 successful pairs matched. BloodTab was faster in eight of the nine complete rounds. In round 3, its reads of pages 268925 and 247881 failed after 15.06 s and 15.02 s. The log records the exceptions, but cannot establish their cause.

## Chrome permission prompts

Enable remote debugging in a fresh Chrome profile. Replace the file paths below with your profile's actual paths. Run each group separately, record the window and approve the prompts manually. Wait until all five clients disconnect before starting the next group.

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

We saw five prompts for [Google](../results/permission-official.json) and one for [BloodTab](../results/permission-bt.json). Three Google clients timed out waiting for approval. All five BloodTab clients connected. Manual response times affect these results.
