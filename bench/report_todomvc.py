"""离线复算 TodoMVC 配对测试，仅需 Python 标准库。"""
import argparse
import json
from pathlib import Path
from statistics import mean, median


# 分开报告网页加载和界面操作。配对缺失或结果错误时不计算提速。
def report(data):
    runs = data["runs"]
    paired = []
    print("round  first     official_ms   bt_ms    official_load_ms   bt_load_ms")
    for n in range(1, 11):
        rows = [r for r in runs if r["round"] == n]
        pair = {r["app"]: r for r in rows}
        if (len(rows) != 2 or set(pair) != {"bt", "official"}
                or any(not r["ok"] or len(r["steps"]) != 12
                       or r["added"] != ["Plan", "Build", "Ship"]
                       or r["remaining"] != [["Plan", False], ["Build", False]] for r in rows)):
            print(n, "incomplete or invalid")
            continue
        a, b = pair["official"], pair["bt"]
        paired.append((a, b))
        print(f"{n:5}  {rows[0]['app']:8} {a['ms']:10.3f} {b['ms']:9.3f}"
              f" {a['load_ms']:16.3f} {b['load_ms']:12.3f}")
    if len(paired) != 10 or len(runs) != 20:
        return
    for i, name in enumerate(("official", "bt")):
        t = [p[i]["ms"] for p in paired]
        print(name, "action mean/median/min/max (ms)", *(round(f(t), 3) for f in (mean, median, min, max)))
    for label, include_load in (("actions", False), ("load + actions", True)):
        series = [[p[i]["ms"] + (p[i]["load_ms"] if include_load else 0)
                   for p in paired] for i in (0, 1)]
        a, b = map(mean, series)
        print(label, "official / bt (ms)", round(a, 3), round(b, 3),
              "saved (ms, %)", round(a-b, 3), round(100*(1-b/a), 2),
              "bt faster in", sum(x > y for x, y in zip(*series)), "pairs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path, nargs="?",
                        default=Path(__file__).resolve().parents[1]/"results/todomvc.json")
    report(json.loads(parser.parse_args().file.read_text(encoding="utf8")))
