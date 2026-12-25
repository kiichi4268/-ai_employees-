"""ストーリーの時刻を数字で決める（12/25 社長「時刻と本数は固定しない・変えたら理由を1行」）。

data/insights/online_followers.csv（フォロワーが見ている時間）から、8:00・12:00 以外の追加枠を
見ている人の多い順に選び、data/story_times.json に「時刻・人数・理由」を書く。
  python3 tools/story_times.py [追加の本数=3]
作る回（23:55 の日次PDCA）はこの時刻で作り、違う時刻にした時は note に「時刻：理由」を1行。
quality_check は、ここに無い時刻で note に「時刻」の理由が無いと減点する。
"""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = ["08:00", "12:00"]          # 金曜にまとめて作る比べる基準
NIGHT = range(2, 6)                # 2〜5時は見ている人が少ない


def pick(rows, n=3):
    cand = [(int(r["followers"]), int(r["hour"])) for r in rows
            if int(r["hour"]) not in NIGHT and f"{int(r['hour']):02d}:00" not in BASE and 7 <= int(r["hour"]) <= 23]
    cand.sort(reverse=True)
    out = []
    for f, h in cand:
        if all(abs(h - x) >= 2 for _, x in out): out.append((f, h))   # 2時間あける（同じ人に続けて出さない）
        if len(out) == n: break
    return sorted(out, key=lambda x: x[1])


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 3
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data/insights/online_followers.csv"), encoding="utf-8")))
    got = pick(rows, n)
    data = {"fetched_at": rows[0].get("fetched_at", "") if rows else "", "base": BASE,
            "extra": [{"time": f"{h:02d}:00", "followers": f, "why": f"フォロワーが見ている人数 {f}人（上位・2時間あけて選んだ）"} for f, h in got]}
    json.dump(data, open(os.path.join(ROOT, "data/story_times.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in data["extra"]: print(x["time"], x["why"])
