"""ストーリーの「①から②・③へ進んだ割合」（M・12/26 社長「お願いします」）。

  python3 tools/story_flow.py [日数=14]
media.csv のストーリーを、20分以内に続けて出た物を1組（①②③）にまとめ、②÷①・③÷① を出す。
①の見出しを2種類で試す時は `tools/ab.py add M-<週> A|B "Instagram スポーツ" "<①の日時>" "<①の見出し>"`。
ab.py は M の組では閲覧ではなく「②まで進んだ割合」でくらべる。
"""
import csv, os, sys, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INS = os.path.join(ROOT, "data", "insights")


def sets(file="media.csv", days=None):
    p = os.path.join(INS, file)
    if not os.path.exists(p): return []
    last = {}
    for r in csv.DictReader(open(p, encoding="utf-8")):
        if r["kind"] == "story": last[r["id"]] = r
    rows = sorted(last.values(), key=lambda r: r["posted_at"])
    if days: rows = [r for r in rows if r["posted_at"][:10] >= (dt.date.today() - dt.timedelta(days=days)).isoformat()]
    out, cur = [], []
    for r in rows:
        t = dt.datetime.strptime(r["posted_at"][:16], "%Y-%m-%d %H:%M")
        if cur and (t - cur[-1][0]).total_seconds() > 20 * 60: out.append(cur); cur = []
        cur.append((t, float(r["views"] or 0)))
    if cur: out.append(cur)
    return [{"at": s[0][0], "views": [v for _, v in s]} for s in out]


def ratio(s, n=2):
    v = s["views"]
    return round(v[n - 1] / v[0], 2) if len(v) >= n and v[0] else None


def find(at, file="media.csv"):
    t = dt.datetime.strptime(at, "%Y-%m-%d %H:%M")
    near = [s for s in sets(file) if abs((s["at"] - t).total_seconds()) <= 40 * 60]
    return near[0] if near else None


if __name__ == "__main__":
    days = int(sys.argv[1]) if len(sys.argv) > 1 else 14
    ss = sets(days=days)
    for s in ss[-12:]:
        print(f"{s['at']:%m/%d %H:%M}  ①{s['views'][0]:.0f}  ②÷① {ratio(s, 2)}  ③÷① {ratio(s, 3)}")
    r2 = [ratio(s, 2) for s in ss if ratio(s, 2) is not None]
    if r2: print(f"平均 ②÷① {sum(r2) / len(r2):.2f}（{len(r2)}組）")
