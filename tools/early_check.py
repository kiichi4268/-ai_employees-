"""出して1時間後の数字を見る（G・12/26 社長「お願い。進めて欲しい」）。

  python3 tools/early_check.py         # Actions が毎時 35分に動かす（8:00〜22:59 だけ）
  python3 tools/early_check.py --self-test
出してから 50〜110分の投稿（Instagram 2つ・Threads 2つ・ストーリーは除く）の閲覧を data/insights/early_views.csv に1回だけ残す。
「低め」＝同じ媒体・形の、今までの1時間後の閲覧の中央値の半分より下（5本たまるまでは、その媒体の1日の平均閲覧の15%より下）。
低めの時は ChatWork に「ストーリーでシェアして後押し（手で・1分）」と送る。ストーリーへのシェアは API で出来ないので手。
23:55 の会議で、1時間後の数字と1日の数字をくらべ、後押しが効いたかを見る。
"""
import csv, json, os, statistics, sys, urllib.parse, urllib.request, datetime as dt
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INS = os.path.join(ROOT, "data", "insights")
CSV = os.path.join(INS, "early_views.csv")
COLS = ["media", "id", "kind", "posted_at", "minutes", "views", "base", "low", "checked_at", "url"]
JST = ZoneInfo("Asia/Tokyo")
FB, TH = "https://graph.facebook.com/v21.0", "https://graph.threads.net/v1.0"


def get(url, params, opener=None):
    if opener: return opener(url, params)
    return json.load(urllib.request.urlopen(url + "?" + urllib.parse.urlencode(params), timeout=60))


def ts(s):  # 2026-12-26T10:00:00+0000 → JST
    return dt.datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).astimezone(JST)


def recent(env, now, opener):
    out = []
    for name, tk, uk in (("Instagram スポーツ", "INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_USER_ID"), ("Instagram 食事・AI", "INSTAGRAM_ACCESS_TOKEN_ACC1", "INSTAGRAM_USER_ID_ACC1")):
        tok, uid = env.get(tk), env.get(uk)
        if not (tok and uid): continue
        try:
            for m in get(f"{FB}/{uid}/media", {"fields": "id,timestamp,media_product_type,permalink", "limit": 5, "access_token": tok}, opener).get("data", []):
                mins = (now - ts(m["timestamp"])).total_seconds() / 60
                if 50 <= mins <= 110:
                    v = get(f"{FB}/{m['id']}/insights", {"metric": "views", "access_token": tok}, opener).get("data", [{}])
                    out.append((name, m["id"], (m.get("media_product_type") or "").lower(), ts(m["timestamp"]), mins, int(v[0].get("values", [{}])[0].get("value", 0)), m.get("permalink", "")))
        except Exception as e: print(f"{name}：{str(e)[:80]}")
    for name, tk in (("Threads スポーツ", "THREADS_ACCESS_TOKEN"), ("Threads 食事・AI", "THREADS_ACCESS_TOKEN_ACC1")):
        tok = env.get(tk)
        if not tok: continue
        try:
            for m in get(f"{TH}/me/threads", {"fields": "id,timestamp,permalink", "limit": 5, "access_token": tok}, opener).get("data", []):
                mins = (now - ts(m["timestamp"])).total_seconds() / 60
                if 50 <= mins <= 110:
                    v = get(f"{TH}/{m['id']}/insights", {"metric": "views", "access_token": tok}, opener).get("data", [{}])
                    out.append((name, m["id"], "文", ts(m["timestamp"]), mins, int(v[0].get("values", [{}])[0].get("value", 0)), m.get("permalink", "")))
        except Exception as e: print(f"{name}：{str(e)[:80]}")
    return out


def day_avg(name):  # 1日の平均閲覧（5本たまるまでの目安）
    vals = []
    if name.startswith("Instagram"):
        f = os.path.join(INS, "media.csv" if "スポーツ" in name else "acc1_media.csv")
        if os.path.exists(f): vals = [float(r["views"] or 0) for r in csv.DictReader(open(f, encoding="utf-8")) if r["kind"] != "story"]
    else:
        f = os.path.join(INS, "threads_media.csv")
        acc = "sports" if "スポーツ" in name else "ai"
        if os.path.exists(f): vals = [float(r["views"] or 0) for r in csv.DictReader(open(f, encoding="utf-8")) if r["account"] == acc]
    return sum(vals) / len(vals) if vals else 0


def run(env=os.environ, now=None, opener=None, send=None):
    now = now or dt.datetime.now(JST)
    if not 8 <= now.hour <= 22: print("8:00〜22:59 だけ見る"); return []
    old = list(csv.DictReader(open(CSV, encoding="utf-8"))) if os.path.exists(CSV) else []
    seen, lows, new = {r["id"] for r in old}, [], 0
    for name, mid, kind, at, mins, views, url in recent(env, now, opener):
        if mid in seen: continue
        new += 1
        past = [int(r["views"]) for r in old if r["media"] == name and r["kind"] == kind]
        base = statistics.median(past) * 0.5 if len(past) >= 5 else day_avg(name) * 0.15
        low = base > 0 and views < base
        old.append({"media": name, "id": mid, "kind": kind, "posted_at": at.strftime("%Y-%m-%d %H:%M"), "minutes": int(mins), "views": views,
                    "base": round(base, 1), "low": "yes" if low else "", "checked_at": now.strftime("%Y-%m-%d %H:%M"), "url": url})
        if low: lows.append(old[-1])
    os.makedirs(INS, exist_ok=True)
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(old)
    for r in lows:
        msg = (f"[info][title]【後押し】{r['media']}：出して{r['minutes']}分で閲覧{r['views']}（目安{r['base']:.0f}）[/title]"
               f"ストーリーでシェアして後押ししてください（手で1分・「新しい投稿」のスタンプ）。\n{r['url']}[/info]")
        (send or tell)(msg)
    print(f"見た投稿 {new} 件・低め {len(lows)} 件")
    if now.hour == 9:  # 12/27 会議①：8:00 の Merge が漏れて追加のストーリーが出ない日を、9:35 に1回だけ見つける
        import night
        for x in night.missing_slots(night.posts_of(now.date().isoformat())):
            (send or tell)("[info][title]【Merge 漏れ？】今日のストーリー[/title]" + x + "[/info]")
            print(x)
    return lows


def tell(text):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import chatwork_notify
    tok = os.environ.get("CHATWORK_API_TOKEN")
    if not tok: print(text); return
    try: chatwork_notify.send({"room_id": chatwork_notify.room_id(), "body": text}, tok)
    except Exception as e: print("ChatWork 失敗：" + chatwork_notify.mask(str(e)))


def self_test():
    global CSV, INS
    import tempfile
    INS = tempfile.mkdtemp(); CSV = INS + "/e.csv"
    now = dt.datetime(2026, 12, 27, 10, 0, tzinfo=JST)
    posted = (now - dt.timedelta(minutes=70)).astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+0000")
    with open(INS + "/media.csv", "w") as f: f.write("id,kind,views\n1,reels,200\n2,reels,100\n")
    def fake(url, p):
        if url.endswith("/media"): return {"data": [{"id": "m1", "timestamp": posted, "media_product_type": "REELS", "permalink": "u"}]}
        if url.endswith("/me/threads"): return {"data": [{"id": "t1", "timestamp": posted, "permalink": "t"}]}
        if "m1" in url: return {"data": [{"values": [{"value": 10}]}]}
        return {"data": [{"values": [{"value": 50}]}]}
    sent = []
    env = {"INSTAGRAM_ACCESS_TOKEN": "x", "INSTAGRAM_USER_ID": "1", "THREADS_ACCESS_TOKEN": "x"}
    lows = run(env, now, fake, sent.append)
    assert len(lows) == 1 and lows[0]["id"] == "m1" and len(sent) == 1, (lows, sent)  # 10 < 150×0.15=22.5
    assert run(env, now, fake, sent.append) == [] and len(sent) == 1  # 二度見ない
    assert run(env, now.replace(hour=23), fake, sent.append) == []
    print("self-test OK：1時間後を1回だけ残す・低めだけ知らせる・夜は見ない")


if __name__ == "__main__":
    self_test() if sys.argv[1:] == ["--self-test"] else run()
