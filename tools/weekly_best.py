"""伸びた投稿を分解する・曜日と時間の勝ちパターン表（12/26 社長「全媒体のね。それぞれを」「よろしくお願いします」）。

  python3 tools/weekly_best.py best [日数=7]   # 媒体ごとに一番見られた投稿（自動の4媒体）。手の媒体は Muse の「他SNS結果」から足す
  python3 tools/weekly_best.py table [日数=28] # 曜日×時間帯×形（リール・カルーセル・ストーリー・文）の平均閲覧。上位と下位
日曜の週次PDCA で使う。best の投稿は画面（画像・動画のコマ）を自分の目で見て、
「冒頭1秒・字の大きさと量・色・長さ・型・時刻」を書き出し、次の週の制作の見本にする。
"""
import csv, os, sys, datetime as dt
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INS = os.path.join(ROOT, "data", "insights")
WD = "月火水木金土日"


def band(h):
    return "朝(8-11)" if 8 <= h < 12 else "昼(12-15)" if h < 16 else "夕(16-19)" if h < 20 else "夜(20-23)" if h < 24 and h >= 20 else "深夜"


def latest(path, key="id"):
    if not os.path.exists(path): return []
    rows = {}
    for r in csv.DictReader(open(path, encoding="utf-8")):
        rows[r[key]] = r  # 後の行ほど新しい
    return list(rows.values())


def posts(days):
    since = (dt.datetime.now() - dt.timedelta(days=days)).strftime("%Y-%m-%d")
    out = []
    for r in latest(os.path.join(INS, "media.csv")):
        if r["posted_at"][:10] < since: continue
        out.append({"media": "Instagram スポーツ", "kind": r["kind"], "at": r["posted_at"], "views": int(float(r["views"] or 0)),
                    "saves": r.get("saved") or "0", "head": (r.get("caption_head") or "")[:40], "url": r["permalink"]})
    for r in latest(os.path.join(INS, "threads_media.csv")):
        if r["posted_at"][:10] < since: continue
        out.append({"media": "Threads " + ("スポーツ" if r["account"] == "sports" else "食事・AI"), "kind": "文",
                    "at": (r["posted_at"] + " " + r["posted_time"]) if r.get("posted_time") else r["posted_at"],
                    "views": int(float(r["views"] or 0)), "saves": "-", "head": (r.get("text") or "")[:40], "url": r["permalink"]})
    for r in latest(os.path.join(INS, "acc1_media.csv")):
        if r["posted_at"][:10] < since: continue
        out.append({"media": "Instagram 食事・AI", "kind": r["kind"], "at": r["posted_at"], "views": int(float(r["views"] or 0)),
                    "saves": r.get("saved") or "0", "head": (r.get("caption_head") or "")[:40], "url": r["permalink"]})
    return out


def best(days=7):
    by = defaultdict(list)
    for p in posts(days): by[p["media"]].append(p)
    for m, ps in sorted(by.items()):
        p = max(ps, key=lambda x: x["views"]); avg = sum(x["views"] for x in ps) / len(ps)
        print(f"■ {m}（{len(ps)}本・平均{avg:.0f}）\n  1位：閲覧{p['views']}・保存{p['saves']}・{p['kind']}・{p['at']}（{WD[dt.date.fromisoformat(p['at'][:10]).weekday()]}）\n  冒頭：{p['head']}\n  {p['url']}")
    print("■ X／note／YouTube／TikTok：数字は Muse の「他SNS結果」と連絡帳の「気づき」から1位を足す（ここには無い）")


def table(days=28):
    cell = defaultdict(list)
    for p in posts(days):
        if not p["at"][11:13].isdigit(): continue
        d = dt.date.fromisoformat(p["at"][:10])
        cell[(p["media"], WD[d.weekday()], band(int(p["at"][11:13])), p["kind"])].append(p["views"])
    rows = sorted(((sum(v) / len(v), len(v), k) for k, v in cell.items() if len(v) >= 2), reverse=True)
    if not rows: print("まだ数が足りない（同じ組み合わせが2本以上で出す）"); return
    print("上位（平均閲覧・本数・媒体・曜日・時間帯・形）")
    for a, n, k in rows[:8]: print(f"  {a:6.0f}  {n}本  " + "・".join(k))
    print("下位")
    for a, n, k in rows[-5:]: print(f"  {a:6.0f}  {n}本  " + "・".join(k))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["best"]: best(int(a[1]) if len(a) > 1 else 7)
    elif a[:1] == ["table"]: table(int(a[1]) if len(a) > 1 else 28)
    else: sys.exit(__doc__)
