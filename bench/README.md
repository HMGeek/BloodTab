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

## Chrome permission prompts

Enable remote debugging in a fresh Chrome profile. Replace the file paths below with your profile's actual paths. Run each group separately, record the window and approve the prompts manually. Wait until all five clients disconnect before starting the next group.

```powershell
.\build\venv\Scripts\python.exe bench\permission.py official C:\TestProfile\DevToolsActivePort
.\build\venv\Scripts\python.exe bench\permission.py bt C:\TestProfile\DevToolsActivePort
```

We saw five prompts for [Google](../results/permission-official.json) and one for [BloodTab](../results/permission-bt.json). Three Google clients timed out waiting for approval. All five BloodTab clients connected. Manual response times affect these results.
