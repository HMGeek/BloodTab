"""只用标准库，从逐页记录复算配对结果，不访问网络。"""
import argparse
import json
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parents[1]
APPS = ("official", "bt")


# 一个页面只有双方都读到预期内容且摘要一致才算匹配。
def matched(pair):
    return (len(pair) == 2 and {p["app"] for p in pair} == set(APPS)
            and all(p["ok"] and p.get("sha256") for p in pair)
            and pair[0]["game"] == pair[1]["game"]
            and pair[0]["sha256"] == pair[1]["sha256"])


# 以十页为单位汇总，遇到失败或缺失则不发布全程速度结论。
def report(data):
    reads = data["reads"]
    rounds = []
    page_diffs = []
    print("round  first     matched   official_s    bt_s    official_minus_bt_s")
    for n in range(1, 11):
        rows = [r for r in reads if r["round"] == n]
        if not rows:
            continue
        pairs = [[r for r in rows if r["position"] == pos] for pos in range(1, 11)]
        count = sum(matched(pair) for pair in pairs)
        first = rows[0]["app"]
        print(f"{n:5}  {first:8}  {count:2}/10", end="")
        google, bt = [sum(r["ms"] for r in rows if r["app"] == a)/1000 for a in APPS]
        if count != 10 or len(rows) != 20 or len({r["game"] for r in rows}) != 10:
            print(f"     {google:10.3f} {bt:8.3f}    incomplete")
            continue
        rounds.append((first, google, bt, google-bt))
        for pair in pairs:
            times = {r["app"]: r["ms"] for r in pair}
            page_diffs.append(times["official"] - times["bt"])
        print(f"     {google:10.3f} {bt:8.3f} {google-bt:+12.3f}")
    for app in APPS:
        sample = [r for r in reads if r["app"] == app]
        print(app, "valid", sum(r["ok"] for r in sample), "/", len(sample),
              "all attempts (s)", round(sum(r["ms"] for r in sample)/1000, 6))
        for r in sample:
            if not r["ok"]:
                print("  failed", r["round"], r["game"], r["ms"], r.get("error", "content"))
    print("complete paired rounds", len(rounds), "/ 10")
    if len(rounds) != 10 or len(reads) != 200:
        print("No aggregate speed comparison: incomplete or unmatched pairs.")
        return
    for app, index in zip(APPS, (1, 2)):
        times = [r[index] for r in rounds]
        print(app, "mean/median/min/max (s)", *(round(f(times), 5) for f in (mean, median, min, max)))
        for key in ("load_ms", "nav_ms", "read_ms", "ms"):
            print(key, "median per page", round(median(r[key] for r in reads if r["app"] == app), 3))
        subset = [r[3] for r in rounds if r[0] == app]
        print(app, "first: mean paired difference (s)", round(mean(subset), 5))
    diffs = [r[3] for r in rounds]
    print("mean difference (s)", round(mean(diffs), 5))
    print("difference / official mean (%)", round(100*mean(diffs)/mean(r[1] for r in rounds), 3))
    print("paired difference median/min/max (s)", median(diffs), min(diffs), max(diffs))
    print("bt faster / tied / official faster", sum(d > 0 for d in diffs),
          diffs.count(0), sum(d < 0 for d in diffs))
    print("pages: bt faster / tied / official faster", sum(d > 0 for d in page_diffs),
          page_diffs.count(0), sum(d < 0 for d in page_diffs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path, default=ROOT/"results/4399.json")
    report(json.loads(parser.parse_args().file.read_text(encoding="utf8")))
