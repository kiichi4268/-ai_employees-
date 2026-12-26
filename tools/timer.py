"""どの手順に時間がかかっているかを測る（12/26 社長「お願いします」）。

  python3 tools/timer.py start 制作 素材探し   # 手順の始め
  python3 tools/timer.py stop                    # その手順の終わり（次の start でも自動で終わる）
  python3 tools/timer.py report                  # 回ごとに、時間がかかった順
記録：data/step_times.csv。日曜の週次PDCA で一番遅い手順を1つ選んで速くする。
"""
import csv, os, sys, datetime as dt
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "data", "step_times.csv")
COLS = ["date", "run", "step", "start", "end", "minutes"]
fmt = "%Y-%m-%d %H:%M:%S"


def rows():
    return list(csv.DictReader(open(F, encoding="utf-8"))) if os.path.exists(F) else []


def write(rs):
    with open(F, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(rs)


def stop(rs, now):
    for r in rs:
        if not r["end"]:
            r["end"] = now.strftime(fmt)
            r["minutes"] = f"{(now - dt.datetime.strptime(r['start'], fmt)).total_seconds() / 60:.1f}"
            print(f"終わり：{r['run']}／{r['step']} {r['minutes']}分")


def main(a):
    now, rs = dt.datetime.now(), rows()
    if a[:1] == ["start"] and len(a) >= 3:
        stop(rs, now)
        rs.append({"date": now.strftime("%Y-%m-%d"), "run": a[1], "step": " ".join(a[2:]), "start": now.strftime(fmt), "end": "", "minutes": ""})
        write(rs); print(f"始め：{a[1]}／{' '.join(a[2:])}"); return
    if a[:1] == ["stop"]:
        stop(rs, now); write(rs); return
    if a[:1] == ["report"]:
        tot = defaultdict(float)
        for r in rs:
            if r["minutes"]: tot[(r["run"], r["step"])] += float(r["minutes"])
        for (run, step), m in sorted(tot.items(), key=lambda x: -x[1])[:15]:
            print(f"{m:6.1f}分  {run}／{step}")
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
