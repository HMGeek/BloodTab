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

This measures when the page becomes readable. For a full load, `waitUntil: "load"` still timed out at 15 s and succeeded at 17.06 s with `timeout: 22000`. The timeout applies to the readiness check after Chrome accepts the navigation. Both speed comparisons below use full loads. The original live errors did not record the blocking resource, so the local test demonstrates a failure mode without identifying the cause of those two errors.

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
| 1 | BloodTab | 10/10 | 7.450 | 3.531 | +3.919 |
| 2 | Official | 10/10 | 7.041 | 4.238 | +2.803 |
| 3 | BloodTab | 10/10 | 8.249 | 4.202 | +4.047 |
| 4 | Official | 10/10 | 6.990 | 3.162 | +3.828 |
| 5 | BloodTab | 10/10 | 8.149 | 4.249 | +3.900 |
| 6 | Official | 10/10 | 7.639 | 3.198 | +4.440 |
| 7 | BloodTab | 10/10 | 9.456 | 5.127 | +4.329 |
| 8 | Official | 10/10 | 8.239 | 4.167 | +4.071 |
| 9 | BloodTab | 10/10 | 8.171 | 3.968 | +4.203 |
| 10 | Official | 10/10 | 7.891 | 5.938 | +1.954 |

Times in seconds sum all attempts, including failures. No retries or outlier removal. Positive differences favor BloodTab. We withhold an overall speedup when any pair fails or differs. These ten pages on one site do not represent the wider web.

Both tools completed all 100 reads. The 100 paired results matched. BloodTab finished first on 93 individual pages and in all 10 rounds. The average time for ten pages fell from 7.93 s to 4.18 s (47.3%). In the [0.1.0 run](https://github.com/HMGeek/BloodTab/blob/3e30d2fd194bff06d865f6901c494aee2b65b01b/results/4399.json), two reads failed. Network conditions varied between runs, so this comparison cannot isolate the effect of the patch.

## Chrome permission prompts · 0.1.0

Enable remote debugging in a fresh Chrome profile. Replace the file paths below with your profile's actual paths. Run each group separately, record the window and approve the prompts manually. Wait until all five clients disconnect before starting the next group.

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

We saw five prompts for [Google](../results/permission-official.json) and one for [BloodTab](../results/permission-bt.json). Three Google clients timed out waiting for approval. All five BloodTab clients connected. Manual response times affect these results.
