import json
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "results"


# 用首页的平均值和十进制 MB 汇总，另列实际范围与失败次数。
def report():
    trials = [json.loads(s) for s in (ROOT/"trials.jsonl").read_text().splitlines()]
    samples = [json.loads(s) for s in (ROOT/"processes.jsonl").read_text().splitlines()]
    for app in ("official", "bt"):
        data = [r for r in trials if r["app"] == app]
        print(app, len(data), "failures", sum(not r["ok"] for r in data))
        for key in ("cold_ms", "list_ms", "list_tokens", "snapshot_ms", "snapshot_tokens",
                    "covered", "flow_ms"):
            nums = [r[key] for r in data if r["ok"] and key in r]
            if nums:
                print(f"{key:16} mean {mean(nums):.3f}   range {min(nums)} - {max(nums)}")
        for n in (1, 5, 10):
            rows = [s for s in samples if s["count"] == n and s["app"] == app]
            if rows:
                print(n, "clients", len(rows), "samples", "connected", min(r["connected"] for r in rows),
                      "peak MB (MCP private, RSS, Chrome private, RSS)",
                      *[round(max(r[group][i] for r in rows)/1_000_000, 1)
                        for group in ("mcp", "chrome") for i in (1, 2)])


if __name__ == "__main__":
    report()
