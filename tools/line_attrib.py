"""公式LINE に入った人の数を、投稿ごとに結び付ける（I・12/26 社長「お願い。進めて欲しい」）。

  python3 tools/line_attrib.py [日数=28]
公式LINE は「どの投稿から来たか」を教えてくれないので、目安で分ける：
その日に増えた友だち（line_daily.csv の new_friends）を、その日と前の日に出た投稿（Instagram 2つ・Threads 2つ）に、
「プロフィールを見た数（無ければ閲覧）」の割合で分ける。何日分も足すと、LINE につながりやすい形・媒体が見えてくる。
目安なので、決める時は Muse の「他SNS結果」・プロラインの流入元（分かる時）と合わせて見る。
"""
import csv, os, sys, datetime as dt
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INS = os.path.join(ROOT, "data", "insights")


def read(name):
    p = os.path.join(INS, name)
    if not os.path.exists(p): return []
    last = {}
    for r in csv.DictReader(open(p, encoding="utf-8")): last[r.get("id") or r.get("date")] = r
    return list(last.values())


def num(x):
    try: return float(x or 0)
    except ValueError: return 0.0


def posts():
    out = []
    for f, media in (("media.csv", "Instagram スポーツ"), ("acc1_media.csv", "Instagram 食事・AI")):
        for r in read(f):
            out.append({"media": media, "kind": r["kind"], "day": r["posted_at"][:10], "w": num(r.get("profile_visits")) * 10 or num(r["views"]),
                        "head": (r.get("caption_head") or "")[:24], "url": r["permalink"]})
    for r in read("threads_media.csv"):
        out.append({"media": "Threads " + ("スポーツ" if r["account"] == "sports" else "食事・AI"), "kind": "文", "day": r["posted_at"][:10],
                    "w": num(r["views"]), "head": (r.get("text") or "")[:24], "url": r["permalink"]})
    return out


def run(days=28):
    since = (dt.date.today() - dt.timedelta(days=days)).isoformat()
    ps = posts(); got = defaultdict(float)
    for d in read("line_daily.csv"):
        n = num(d.get("new_friends"))
        if d["date"] < since or n <= 0: continue
        prev = (dt.date.fromisoformat(d["date"]) - dt.timedelta(days=1)).isoformat()
        cand = [p for p in ps if p["day"] in (d["date"], prev) and p["w"] > 0]
        tot = sum(p["w"] for p in cand)
        for p in cand: got[id(p)] += n * p["w"] / tot
    by_post = sorted(((v, p) for p in ps for k, v in got.items() if k == id(p)), key=lambda x: -x[0])
    if not by_post: print("まだ結び付けられる日がない（友だちが増えた日と投稿の数字が要る）"); return
    print(f"LINE につながった目安（ここ{days}日・人）")
    for v, p in by_post[:8]: print(f"  {v:4.1f}人  {p['media']}・{p['kind']}・{p['day']}  {p['head']}")
    kinds = defaultdict(float)
    for v, p in by_post: kinds[f"{p['media']}・{p['kind']}"] += v
    print("媒体と形の合計")
    for k, v in sorted(kinds.items(), key=lambda x: -x[1]): print(f"  {v:4.1f}人  {k}")


if __name__ == "__main__":
    run(int(sys.argv[1]) if len(sys.argv) > 1 else 28)
