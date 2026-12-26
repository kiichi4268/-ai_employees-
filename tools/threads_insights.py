"""Threads の数字を毎晩保存する（12/18 社長「本日の投稿分から」）。

2つのアカウント（sports＝@macachette_sports／ai＝@kkbirthday0129）について、
- data/insights/threads_daily.csv：日ごとのフォロワー・閲覧・いいね・返信・再投稿・引用
- data/insights/threads_media.csv：直近7日の投稿ごとの閲覧・いいね・返信・再投稿・引用・シェア（毎晩の最新で上書き）
鍵は THREADS_ACCESS_TOKEN / THREADS_ACCESS_TOKEN_ACC1（値は出さない）。数字が取れない所は空欄＋note に理由。
使い方: python3 tools/threads_insights.py [--date YYYY-MM-DD] ／ --self-test
"""
import csv, datetime as dt, json, os, sys, urllib.parse, urllib.request

API = "https://graph.threads.net/v1.0"
DAILY = "data/insights/threads_daily.csv"
MEDIA = "data/insights/threads_media.csv"
JST = dt.timezone(dt.timedelta(hours=9))
ACCOUNTS = {"sports": "THREADS_ACCESS_TOKEN", "ai": "THREADS_ACCESS_TOKEN_ACC1"}
USER_METRICS = ["views", "likes", "replies", "reposts", "quotes"]
POST_METRICS = ["views", "likes", "replies", "reposts", "quotes", "shares"]
D_COLS = ["date", "account", "followers", "views", "likes", "replies", "reposts", "quotes", "posts", "fetched_at", "note"]
M_COLS = ["account", "id", "posted_at", "permalink", "text"] + POST_METRICS + ["fetched_at", "posted_time"]


def get(path, params, tok):
    q = urllib.parse.urlencode({**params, "access_token": tok})
    with urllib.request.urlopen(f"{API}/{path}?{q}", timeout=30) as r:
        return json.load(r)


def why(e):
    try:
        m = json.loads(e.read().decode()).get("error", {})
        return f"{m.get('code')}:{(m.get('message') or '')[:60]}"
    except Exception:
        return type(e).__name__


def total(res):
    """insights の答えから合計の数を出す（total_value か values の合計）。"""
    out = {}
    for d in res.get("data", []):
        if "total_value" in d:
            out[d["name"]] = d["total_value"].get("value")
        elif d.get("values"):
            out[d["name"]] = sum(v.get("value") or 0 for v in d["values"])
    return out


def account_day(tok, day, getf=get):
    since = int(dt.datetime.combine(day, dt.time(), JST).timestamp())
    until = since + 86400
    row, notes = {}, []
    try:
        row.update(total(getf("me/threads_insights", {"metric": "followers_count"}, tok)))
    except Exception as e:
        notes.append("followers " + why(e))
    for m in USER_METRICS:  # 1つずつ聞く（1つ失敗しても他は残す）
        try:
            row.update(total(getf("me/threads_insights", {"metric": m, "since": since, "until": until}, tok)))
        except Exception as e:
            notes.append(f"{m} " + why(e))
    posts = []
    try:
        posts = getf("me/threads", {"fields": "id,text,timestamp,permalink", "limit": 50}, tok).get("data", [])
    except Exception as e:
        notes.append("posts " + why(e))
    return row, posts, notes


def post_metrics(tok, pid, getf=get):
    try:
        return total(getf(f"{pid}/insights", {"metric": ",".join(POST_METRICS)}, tok))
    except Exception:
        return {}


def posted_hm(ts):  # 投稿の時刻（日本時間）。勝ちパターン表に使う（12/26）
    return dt.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).astimezone(JST).strftime("%H:%M")


def posted_day(ts):
    return dt.datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).astimezone(JST).date()


def run(day, env=os.environ, getf=get, now=None):
    now = now or dt.datetime.now(JST).strftime("%Y-%m-%d %H:%M")
    daily, media = [], []
    for acc, key in ACCOUNTS.items():
        tok = env.get(key)
        if not tok:
            daily.append({"date": day.isoformat(), "account": acc, "fetched_at": now, "note": "鍵なし"})
            continue
        row, posts, notes = account_day(tok, day, getf)
        recent = [p for p in posts if p.get("timestamp") and (day - posted_day(p["timestamp"])).days in range(0, 7)]
        for p in recent:
            m = post_metrics(tok, p["id"], getf)
            media.append({"account": acc, "id": p["id"], "posted_at": posted_day(p["timestamp"]).isoformat(), "posted_time": posted_hm(p["timestamp"]),
                          "permalink": p.get("permalink", ""), "text": (p.get("text") or "")[:30].replace("\n", " "),
                          **{k: m.get(k, "") for k in POST_METRICS}, "fetched_at": now})
        daily.append({"date": day.isoformat(), "account": acc, "followers": row.get("followers_count", ""),
                      **{k: row.get(k, "") for k in USER_METRICS},
                      "posts": sum(1 for p in recent if posted_day(p["timestamp"]) == day),
                      "fetched_at": now, "note": " / ".join(notes)})
    return daily, media


def save(daily, media):
    os.makedirs(os.path.dirname(DAILY), exist_ok=True)
    old = []
    if os.path.exists(DAILY):
        with open(DAILY, encoding="utf-8") as f:
            keys = {(r["date"], r["account"]) for r in daily}
            old = [r for r in csv.DictReader(f) if (r["date"], r["account"]) not in keys]
    with open(DAILY, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, D_COLS); w.writeheader(); w.writerows(sorted(old + daily, key=lambda r: (r["date"], r["account"])))
    with open(MEDIA, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, M_COLS); w.writeheader(); w.writerows(sorted(media, key=lambda r: (r["posted_at"], r["account"])))


def self_test():
    day = dt.date(2026, 12, 19)
    def fake(path, params, tok):
        if tok == "bad":
            raise ValueError("x")
        if path == "me/threads":
            return {"data": [{"id": "1", "text": "今日のお昼、卓球です", "timestamp": "2026-12-18T23:00:00+0000", "permalink": "p1"},
                             {"id": "2", "text": "old", "timestamp": "2026-12-01T00:00:00+0000"}]}
        if path.endswith("/insights"):
            return {"data": [{"name": m, "values": [{"value": 3}]} for m in POST_METRICS]}
        m = params["metric"]
        if m == "followers_count":
            return {"data": [{"name": m, "total_value": {"value": 120}}]}
        return {"data": [{"name": m, "values": [{"value": 5}, {"value": 2}]}]}
    d, m = run(day, {"THREADS_ACCESS_TOKEN": "ok", "THREADS_ACCESS_TOKEN_ACC1": "bad"}, fake, "t")
    assert d[0]["followers"] == 120 and d[0]["views"] == 7 and d[0]["posts"] == 1, d[0]
    assert len(m) == 1 and m[0]["likes"] == 3 and m[0]["posted_at"] == "2026-12-19", m
    assert d[1]["followers"] == "" and "followers" in d[1]["note"], d[1]
    d, m = run(day, {}, fake, "t")
    assert all(r["note"] == "鍵なし" for r in d)
    print("self-test OK")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test(); sys.exit(0)
    now = dt.datetime.now(JST)
    # 12/26：23:46 の予定が GitHub の遅れで翌朝5時ごろに動く。その時は「今日の0〜5時」だけを数えていたので、昼前なら前の日を数える
    day = now.date() - dt.timedelta(days=1) if now.hour < 12 else now.date()
    if "--date" in sys.argv:
        day = dt.date.fromisoformat(sys.argv[sys.argv.index("--date") + 1])
    daily, media = run(day)
    # 12/26：数字に印を付ける。「使わない」が入った行は exp_daily.py・week_avg.py がくらべない
    mark = ""
    if "--date" not in sys.argv:
        if day < now.date():
            mark = "遅れて動いたので前の日を数えた"
        elif now.hour < 23:
            mark = f"{now:%H:%M} までの途中の数字・使わない"
    for r in daily:
        if mark: r["note"] = (r.get("note", "") + " " + mark).strip()
    save(daily, media)
    for r in daily:
        print(r["account"], "followers", r.get("followers", ""), "views", r.get("views", ""), "posts", r.get("posts", ""), r.get("note", ""))
