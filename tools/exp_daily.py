#!/usr/bin/env python3
"""毎晩の EXP の計算（12/24 社長「自動化できている4つの媒体でもっとレベルアップ促進」）。
配点は ai_employees/GROWTH.md 1.4（12/2 社長）のまま。数えるのを4つの媒体（Instagram 2・Threads 2）＋公式LINE に広げた。
33人は制作の回ごとに全員が「毎回1つ」を出す（CARDS.md 12/24）ので、投稿の加点は全員に入る。
使い方: python3 tools/exp_daily.py [日付]  → 1人あたりの今日の EXP と内訳を出し、data/insights/exp_daily.csv に1行足す。
シートの「AI社員のレベル」E列には、23:55 の回でこの数を全員に足す（読むだけ・推測しない。数字が無い所は 0）。"""
import csv, os, sys, datetime as dt

D = "data/insights"
def rows(name):
    p = os.path.join(D, name)
    rs = list(csv.DictReader(open(p, encoding="utf-8"))) if os.path.exists(p) else []
    return [r for r in rs if "使わない" not in (r.get("note") or "")]  # 12/26：印の付いた数字はくらべない
def num(v):
    try: return int(float(v))
    except (TypeError, ValueError): return 0
def last_two(rs, key="followers", flt=None):
    rs = [r for r in rs if (flt is None or flt(r)) and str(r.get(key, "")).strip() != ""]
    by = {}
    for r in rs: by[r["date"]] = num(r[key])
    prev = max([d for d in by if d < day], default=None)
    return (by[prev], by[day], day) if prev and day in by else (None, None, day)

day = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else (dt.date.today() - dt.timedelta(days=1)).isoformat()
out, total = [], 0
def add(label, pts):
    global total
    if pts: out.append(f"{label} +{pts}"); total += pts

add("毎日の仕事（33人の毎回1つ）", 10)
add("会議で発言", 10)
# フォロワー（4つの媒体）
for name, rs, flt in [("IG スポーツ", rows("account_daily.csv"), None),
                      ("IG 食事・AI", rows("acc1_daily.csv"), None),
                      ("Threads 食事・AI", rows("threads_daily.csv"), lambda r: r.get("account") == "ai"),
                      ("Threads スポーツ", rows("threads_daily.csv"), lambda r: r.get("account") == "sports")]:
    a, b, _ = last_two(rs, flt=flt)
    if a is not None and b > a: add(f"{name} フォロワー+{b-a}", 5 * (b - a))
# 公式LINE
ln = rows("line_daily.csv")
for r in ln:
    if r.get("date") == day and num(r.get("new_friends")) > 0: add(f"LINE 友だち+{num(r['new_friends'])}", 10 * num(r["new_friends"]))
# 投稿ごとの加点（前の日に出た投稿）
posts = [r for r in rows("media.csv") if r.get("posted_at", "")[:10] == day] + \
        [r for r in rows("threads_media.csv") if r.get("posted_at", "")[:10] == day]
seen = {}
for r in posts: seen[r.get("id")] = r  # 同じ投稿は最後の数字だけ
for r in seen.values():
    for k, lab in [("likes", "いいね"), ("comments", "コメント"), ("replies", "返信"), ("saved", "保存"), ("shares", "シェア"), ("reposts", "再投稿")]:
        if num(r.get(k)) > 0: add(f"{lab}（{r.get('id','')[-4:]}）", 10)
    if r.get("kind") == "story" and num(r.get("views")) >= 100: add(f"ストーリー閲覧100超（{r.get('id','')[-4:]}）", 20)
    # 12/26 社長「結果でも」：リール・カルーセル・Threads の投稿も、見られた数で足す
    elif r.get("kind") != "story" and num(r.get("views")) >= 300: add(f"閲覧300超（{r.get('id','')[-4:]}）", 20)
    elif r.get("kind") != "story" and num(r.get("views")) >= 100: add(f"閲覧100超（{r.get('id','')[-4:]}）", 10)
# 失敗0（4つの媒体の自動投稿が全部出た日）
fails = [r for r in rows("acc1_posts.csv") if r.get("posted_at", "")[:10] == day and r.get("ok") != "yes"]
if not fails and any(r.get("posted_at", "")[:10] == day for r in rows("acc1_posts.csv")): pass  # 失敗0 は配点に無いので数えない（記録だけ）

# 昨日を超える（12/24 社長「目標として、昨日の数字を超える形で・今後も常に」）
prev_exp = [r for r in rows("exp_daily.csv") if r.get("date", "") < day]
pe = num(prev_exp[-1]["per_person"]) if prev_exp else None
print(f"{day}：1人あたり +{total} EXP（33人全員）" + (f"／前の日 +{pe} → {'超えた' if total > pe else '超えられず'}" if pe is not None else ""))
print(f"  明日の目標：+{max(total, pe or 0) + 10} 以上（12/24 社長「毎回+10」）")
def vs(label, rs, key, flt=None):
    a, b, _ = last_two(rs, key=key, flt=flt)
    up = 100 if key == "views" else 10  # 12/24 社長「閲覧は＋100、フォロー・追加系は＋10」
    if a is not None: print(f"  {label}：{a}→{b}（{'超えた' if b > a else '同じ' if b == a else '下がった'}・明日の目標 {max(a, b) + up}）")
print("数字の前の日くらべ：")
vs("IG スポーツ 閲覧", rows("account_daily.csv"), "views")
vs("IG スポーツ プロフィール", rows("account_daily.csv"), "profile_views")
vs("Threads 食事・AI 閲覧", rows("threads_daily.csv"), "views", lambda r: r.get("account") == "ai")
vs("Threads スポーツ 閲覧", rows("threads_daily.csv"), "views", lambda r: r.get("account") == "sports")
vs("IG スポーツ フォロワー", rows("account_daily.csv"), "followers")
vs("Threads 食事・AI フォロワー", rows("threads_daily.csv"), "followers", lambda r: r.get("account") == "ai")
vs("公式LINE 友だち", rows("line_daily.csv"), "followers")
print("下がった・同じ数字は、会議で2つ答える：①何が足りなかったか ②何があれば超えられたか（→明日の変更1つ）")
for o in out: print(" -", o)
if "--dry" in sys.argv: sys.exit()  # 見るだけ（書かない）
# --auto（12/26 社長 D）：5:00 の night.yml が、23:50 の数字がそろった後に前の日を計算し直して別のファイルに残す（同じ日は書き直す）
p = os.path.join("data", "morning", "exp_auto.csv") if "--auto" in sys.argv else os.path.join(D, "exp_daily.csv")
os.makedirs(os.path.dirname(p), exist_ok=True)
old = [r for r in csv.reader(open(p, encoding="utf-8"))][1:] if os.path.exists(p) else []
if "--auto" in sys.argv: old = [r for r in old if r and r[0] != day]
with open(p, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["date", "per_person", "detail"])
    w.writerows(old + [[day, total, " / ".join(out)]])
