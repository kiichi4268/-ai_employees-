"""効いた型・効かなかった型を、担当の指示文に1行ずつ足す（12/26 社長「直せる所は直して」・毎週日曜21:00）。

data/insights の投稿ごとの数字（Threads＝threads_media.csv、Instagram＝media.csv）から、
直近7日の上位2本・下位2本の書き出しと閲覧を1行にまとめて、下の指示文の最後に足す。
  python3 tools/learn_types.py 2026-12-27          # 足す
  python3 tools/learn_types.py 2026-12-27 --dry    # 見るだけ
"""
import csv, datetime, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(ROOT, "data", "insights")
TO = ["ai_employees/02_planning/idea_generation.md", "ai_employees/03_content_creation/caption_writer.md",
      "ai_employees/03_content_creation/hook_creator.md"]
SETS = [("Threads 食事・AI", "threads_media.csv", lambda r: r["account"] == "ai", "text"),
        ("Threads スポーツ", "threads_media.csv", lambda r: r["account"] == "sports", "text"),
        ("Instagram スポーツ（リール・カルーセル）", "media.csv", lambda r: r["kind"] != "story", "caption_head")]


def latest(path):
    """同じ投稿は一番新しく取った行だけ"""
    out = {}
    if os.path.exists(path):
        for r in csv.DictReader(open(path, encoding="utf-8")):
            out[r["id"]] = r
    return list(out.values())


def views(r):
    try: return int(float(r.get("views") or 0))
    except ValueError: return 0


def lines(day):
    a = (day - datetime.timedelta(days=7)).isoformat()
    out = []
    for name, f, flt, col in SETS:
        rs = [r for r in latest(os.path.join(D, f)) if flt(r) and a <= r["posted_at"][:10] <= day.isoformat()]
        if len(rs) < 4: continue
        rs.sort(key=views, reverse=True)
        cut = lambda r: (r.get(col) or "").replace("\n", " ").strip()[:20]
        top = "／".join(f"「{cut(r)}」{views(r)}" for r in rs[:2])
        low = "／".join(f"「{cut(r)}」{views(r)}" for r in rs[-2:])
        out.append(f"{name}：効いた {top}　効かなかった {low}")
    return out


def main():
    day = datetime.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else datetime.date.today()
    ls = lines(day)
    if not ls: print("7日分の数字が足りないので足さない"); return
    text = f"- （{day:%m/%d} の週の数字で身につけた型・閲覧の数）" + "／".join(ls) + "。効いた書き出しに寄せ、効かなかった型は続けない。\n"
    print(text)
    if "--dry" in sys.argv: return
    for f in TO:
        p = os.path.join(ROOT, f)
        s = open(p, encoding="utf-8").read()
        if f"（{day:%m/%d} の週の数字" in s: continue
        open(p, "a", encoding="utf-8").write(("" if s.endswith("\n") else "\n") + text)
    print("足した：" + "・".join(TO))


if __name__ == "__main__":
    main()
