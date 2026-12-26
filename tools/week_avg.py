"""日曜の見直し用：7日平均を前の週とくらべる（12/24 社長「7日平均もくらべる」）。
使い方: python3 tools/week_avg.py [最後の日 YYYY-MM-DD]（省略＝昨日）
閲覧・プロフィールは7日の平均、フォロワー・LINE は7日の終わりの数をくらべる。"""
import csv, sys, datetime as dt
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data" / "insights"
end = dt.date.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.date.today() - dt.timedelta(days=1)
def rows(n):
    p = D / n
    rs = list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []
    return [r for r in rs if "使わない" not in (r.get("note") or "")]  # 12/26：印の付いた数字はくらべない
def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None
def week(rs, key, flt, a, b, mode):
    by = {}
    for r in rs:
        if flt and not flt(r): continue
        d, v = r.get("date", "")[:10], num(r.get(key))
        if v is not None and a <= d <= b: by[d] = v
    if not by: return None
    return sum(by.values()) / len(by) if mode == "avg" else by[max(by)]
t0, t1 = (end - dt.timedelta(days=6)).isoformat(), end.isoformat()
p0, p1 = (end - dt.timedelta(days=13)).isoformat(), (end - dt.timedelta(days=7)).isoformat()
ai = lambda r: r.get("account") == "ai"; sp = lambda r: r.get("account") == "sports"
items = [("IG スポーツ 閲覧（1日平均）", "account_daily.csv", "views", None, "avg"),
         ("IG スポーツ プロフィール（1日平均）", "account_daily.csv", "profile_views", None, "avg"),
         ("Threads 食事・AI 閲覧（1日平均）", "threads_daily.csv", "views", ai, "avg"),
         ("Threads スポーツ 閲覧（1日平均）", "threads_daily.csv", "views", sp, "avg"),
         ("IG スポーツ フォロワー（週の終わり）", "account_daily.csv", "followers", None, "last"),
         ("Threads 食事・AI フォロワー（週の終わり）", "threads_daily.csv", "followers", ai, "last"),
         ("公式LINE 友だち（週の終わり）", "line_daily.csv", "followers", None, "last"),
         ("EXP（1人・1日平均）", "exp_daily.csv", "per_person", None, "avg")]
print(f"7日平均くらべ：今週 {t0}〜{t1} ／ 前の週 {p0}〜{p1}")
up = down = 0
for label, f, k, flt, mode in items:
    rs = rows(f); now = week(rs, k, flt, t0, t1, mode); pre = week(rs, k, flt, p0, p1, mode)
    if now is None or pre is None:
        print(f"・{label}：不明（数字が足りない）"); continue
    ok = now > pre; up += ok; down += not ok
    print(f"・{label}：{pre:.0f} → {now:.0f}　{'超えた' if ok else '超えられず'}")
print(f"→ 超えた {up}つ・超えられず {down}つ。超えられずは日曜の会議で「①何が足りなかったか ②何があれば超えられたか」→ 来週の変更1つ")
