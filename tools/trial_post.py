"""試しの投稿（12/17 社長「今日から・Muse と並行で・3日大丈夫なら Claude Code へ」）。
content/trial/queue.json のうち、日付が今日（日本時間）以前で、まだ出していない物を出す。
結果は data/insights/trial_posts.csv（出した時刻・どこ・成功か・URL かエラー）。鍵の値は出さない。"""
import csv, json, os, time, datetime, urllib.request, urllib.parse, urllib.error

JST = datetime.timezone(datetime.timedelta(hours=9))
now = datetime.datetime.now(JST)
today = now.strftime("%Y-%m-%d")
LOG = "data/insights/trial_posts.csv"

def call(method, url, params):
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        url, data = url + "?" + data.decode(), None
    with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
        return json.load(r)

def err(e):
    if isinstance(e, urllib.error.HTTPError):
        try:
            return json.load(e).get("error", {}).get("message", "")[:150]
        except Exception:
            return f"HTTP {e.code}"
    return type(e).__name__

def fb_why(tok, page):
    """失敗した時だけ、鍵がどの種類か・ID と同じページかを出す（値は出さない・12/28）"""
    try:
        me = call("GET", "https://graph.facebook.com/v21.0/me", {"fields": "id,name,category", "access_token": tok})
    except Exception as e:
        return "鍵の確認：" + err(e)
    kind = "ページの鍵" if me.get("category") else "人（ユーザー）の鍵＝ページの鍵ではない"
    same = "ID と同じページ" if me.get("id") == page else "ID と違うページ（または ID が人の ID）"
    return f"鍵の確認：{kind}・名前「{me.get('name', '')}」・{same}"

done = set()
if os.path.exists(LOG):
    with open(LOG, encoding="utf-8") as f:
        done = {r["id"] for r in csv.DictReader(f) if r["ok"] == "yes"}

rows = []
for p in json.load(open("content/trial/queue.json", encoding="utf-8")):
    if p["date"] > today or p["id"] in done:
        continue
    tok = os.environ.get(p["token"], "")
    row = {"posted_at": now.strftime("%Y-%m-%d %H:%M"), "id": p["id"], "to": p["to"], "ok": "no", "url": "", "note": ""}
    try:
        if not tok:
            raise RuntimeError("鍵が未設定")
        if p["to"] == "threads":
            api = "https://graph.threads.net/v1.0"
            # 二重投稿を防ぐ：最近の投稿に同じ文があれば、出し済みとして記録だけする（12/18）
            recent = call("GET", f"{api}/me/threads", {"fields": "text,permalink", "limit": 10, "access_token": tok}).get("data", [])
            same = [r for r in recent if (r.get("text") or "").strip() == p["text"].strip()]
            if same:
                row.update(ok="yes", url=same[0].get("permalink", ""), note="出し済みを見つけた（出し直していない）")
                rows.append(row); print(row); continue
            c = call("POST", f"{api}/me/threads", {"media_type": "TEXT", "text": p["text"], "access_token": tok})["id"]
            time.sleep(10)  # 箱ができるのを待ってから出す
            mid = None
            for i in range(3):
                try:
                    mid = call("POST", f"{api}/me/threads_publish", {"creation_id": c, "access_token": tok})["id"]
                    break
                except urllib.error.HTTPError:
                    if i == 2:
                        raise
                    time.sleep(20)
            row["ok"] = "yes"  # 出せた。URL が取れなくても成功に数える
            try:
                row["url"] = call("GET", f"{api}/{mid}", {"fields": "permalink", "access_token": tok}).get("permalink", mid)
            except Exception:
                row["url"] = mid
        elif p["to"] == "facebook":
            page = os.environ.get(p["page"], "")
            if not page:
                raise RuntimeError("ページID が未設定")
            mid = call("POST", f"https://graph.facebook.com/v21.0/{page}/feed", {"message": p["text"], "access_token": tok})["id"]
            row["url"] = call("GET", f"https://graph.facebook.com/v21.0/{mid}", {"fields": "permalink_url", "access_token": tok}).get("permalink_url", mid)
        row["ok"] = "yes"
    except Exception as e:
        row["note"] = err(e) if not isinstance(e, RuntimeError) else str(e)
        if p["to"] == "facebook" and tok:
            row["note"] += "／" + fb_why(tok, os.environ.get(p["page"], ""))
    rows.append(row)
    print(row)

if rows:
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        if new:
            w.writeheader()
        w.writerows(rows)
else:
    print("今日の分は無し（出し済みか、まだ先）")
