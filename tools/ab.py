"""2案くらべ（H：冒頭の1行の A・B を両方出して比べる／J：ストーリー③の言葉と QR の大きさ）（12/26 社長）。

  python3 tools/ab.py add <組> <A|B> <媒体> "<出す日時 YYYY-MM-DD HH:MM>" "<違う所>"   # 制作の時に1行
  python3 tools/ab.py report                                                         # 日曜の週次PDCA
data/ab_tests.csv に貯める。結果は、出す日時に一番近い投稿の閲覧（media.csv・acc1_media.csv・threads_media.csv、±40分）。
J（ストーリー③）は閲覧に加えて、その日に増えた LINE の友だち（line_daily.csv）もくらべる。
A・B の差が 20% 未満なら「差なし」（もう1組やる）。勝った方の言い方を次の制作の決まりに入れ、負けた方は使わない。
"""
import csv, os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INS = os.path.join(ROOT, "data", "insights")
CSV = os.path.join(ROOT, "data", "ab_tests.csv")
COLS = ["group", "variant", "media", "at", "what"]
FILES = {"Instagram スポーツ": ("media.csv", None), "Instagram 食事・AI": ("acc1_media.csv", None),
         "Threads スポーツ": ("threads_media.csv", "sports"), "Threads 食事・AI": ("threads_media.csv", "ai")}


def read(name):
    p = os.path.join(INS, name)
    if not os.path.exists(p): return []
    last = {}
    for r in csv.DictReader(open(p, encoding="utf-8")): last[r.get("id") or r.get("date")] = r
    return list(last.values())


def views(media, at):
    f, acc = FILES.get(media, (None, None))
    if not f: return None
    t = dt.datetime.strptime(at, "%Y-%m-%d %H:%M")
    best = None
    for r in read(f):
        if acc and r.get("account") != acc: continue
        if not r.get("posted_time") and len(r["posted_at"]) == 10:  # 時刻の無い古い Threads の行は、同じ日なら合うとみなす
            gap = 39 if r["posted_at"] == at[:10] else 999
        else:
            stamp = r["posted_at"] + (" " + r["posted_time"] if r.get("posted_time") else "")
            try: p = dt.datetime.strptime(stamp[:16], "%Y-%m-%d %H:%M")
            except ValueError: continue
            gap = abs((p - t).total_seconds()) / 60
        if gap <= 40 and (best is None or gap < best[0]): best = (gap, float(r.get("views") or 0))
    return best[1] if best else None


def line_new(day):
    for r in read("line_daily.csv"):
        if r["date"] == day: return float(r.get("new_friends") or 0)
    return None


def add(group, var, media, at, what):
    new = not os.path.exists(CSV)
    with open(CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS)
        if new: w.writeheader()
        w.writerow({"group": group, "variant": var.upper(), "media": media, "at": at, "what": what})
    print("足した")


def report():
    if not os.path.exists(CSV): print("まだ2案くらべが無い"); return
    g = defaultdict(dict)
    for r in csv.DictReader(open(CSV, encoding="utf-8")): g[r["group"]][r["variant"]] = r
    for name, v in g.items():
        if set(v) != {"A", "B"}: print(f"■ {name}：片方だけ（{'・'.join(v)}）"); continue
        if name.startswith("M"):  # ストーリー①の見出し：②まで進んだ割合でくらべる
            import story_flow
            a, b = ((lambda st: story_flow.ratio(st) if st else None)(story_flow.find(v[x]["at"], "acc1_media.csv" if "食事" in v[x]["media"] else "media.csv")) for x in "AB")
        else:
            a, b = (views(v[x]["media"], v[x]["at"]) for x in "AB")
        line = ""
        if name.startswith("J"):
            la, lb = (line_new(v[x]["at"][:10]) for x in "AB")
            line = f"／LINE 友だち A {la if la is not None else '不明'}・B {lb if lb is not None else '不明'}"
        if a is None or b is None: res = "数字がまだ"
        elif max(a, b) == 0 or (abs(a - b) < 0.08 if name.startswith("M") else abs(a - b) / max(a, b) < 0.2): res = "差なし（もう1組）"
        else: res = "A の勝ち" if a > b else "B の勝ち"
        print(f"■ {name}：{res}　A {a}「{v['A']['what']}」／B {b}「{v['B']['what']}」{line}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["add"] and len(a) == 6: add(*a[1:])
    elif a[:1] == ["report"]: report()
    else: sys.exit(__doc__)
