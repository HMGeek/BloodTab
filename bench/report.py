import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "results"


# 原样保留失败记录，分位数采用最近秩。
def quantile(rows, field, p):
    nums = sorted(r[field] for r in rows if r["ok"] and field in r)
    return nums[math.ceil(len(nums)*p)-1] if nums else None


# 汇总 MCP 耗时及每一档进程树内存峰值。
def report():
    trials = [json.loads(s) for s in (ROOT/"trials.jsonl").read_text().splitlines()]
    samples = [json.loads(s) for s in (ROOT/"processes.jsonl").read_text().splitlines()]
    for app in ("bt", "official"):
        data = [r for r in trials if r["app"] == app]
        print(app, len(data), "failures", sum(not r["ok"] for r in data))
        for key in ("cold_ms", "list_ms", "list_tokens", "snapshot_ms", "snapshot_tokens",
                    "covered", "flow_ms"):
            print(key, *[quantile(data, key, p) for p in (.50, .95)])
        for n in (1, 5, 10):
            rows = [s for s in samples if s["count"] == n and s["app"] == app]
            if rows:
                print(n, "clients", len(rows), "samples", "connected", min(r["connected"] for r in rows),
                      "peak MiB (MCP private, RSS, Chrome private, RSS)",
                      *[round(max(r[group][i] for r in rows)/2**20, 1)
                        for group in ("mcp", "chrome") for i in (1, 2)])


if __name__ == "__main__":
    report()
