"""社長が GitHub Secrets に入れた SNS の鍵が使えるかを、まとめて確かめる（12/17）。
鍵の値は表示も保存もしない。結果（入っているか・使えるか・アカウント名・IDが合うか）だけを
data/insights/acc1_check.csv に残す。鍵が入っていない物は「未設定」とだけ書く。"""
import csv, json, os, urllib.request, urllib.error, urllib.parse, datetime

JST = datetime.timezone(datetime.timedelta(hours=9))
now = datetime.datetime.now(JST).strftime("%Y-%m-%d %H:%M")

def get(url, tok):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def err(e):
    if isinstance(e, urllib.error.HTTPError):
        try:
            return json.load(e).get("error", {}).get("message", "")[:120]
        except Exception:
            return str(e.code)
    return type(e).__name__

# (名前, 鍵の変数, IDの変数, 確かめ先のURL（{id} はIDに置きかえ）, 名前の項目, IDの項目)
CHECKS = [
    ("Instagram 食事・AI", "INSTAGRAM_ACCESS_TOKEN_ACC1", "INSTAGRAM_USER_ID_ACC1",
     ["https://graph.instagram.com/v21.0/me?fields=user_id,username",
      "https://graph.facebook.com/v21.0/{id}?fields=id,username"], "username", ("user_id", "id")),
    ("Threads スポーツ", "THREADS_ACCESS_TOKEN", "",
     ["https://graph.threads.net/v1.0/me?fields=id,username"], "username", ("id",)),
    ("Threads 食事・AI", "THREADS_ACCESS_TOKEN_ACC1", "",
     ["https://graph.threads.net/v1.0/me?fields=id,username"], "username", ("id",)),
    ("Facebook スポーツ", "FACEBOOK_PAGE_TOKEN", "FACEBOOK_PAGE_ID",
     ["https://graph.facebook.com/v21.0/{id}?fields=id,name"], "name", ("id",)),
    ("Facebook 食事・AI", "FACEBOOK_PAGE_TOKEN_ACC1", "FACEBOOK_PAGE_ID_ACC1",
     ["https://graph.facebook.com/v21.0/{id}?fields=id,name"], "name", ("id",)),
]

rows = []
for label, tk, ik, urls, namek, idks in CHECKS:
    tok, uid = os.environ.get(tk, ""), os.environ.get(ik, "") if ik else ""
    row = {"checked_at": now, "what": label, "secret": tk, "token_set": "yes" if tok else "no",
           "id_set": ("yes" if uid else "no") if ik else "-", "ok": "", "account": "", "id_match": "", "note": ""}
    if not tok:
        row["ok"] = "未設定"
    else:
        row["ok"] = "no"
        for u in urls:
            if "{id}" in u and not uid:
                continue
            try:
                d = get(u.replace("{id}", uid), tok)
                got = next((str(d[k]) for k in idks if d.get(k)), "")
                row.update(ok="yes", account=d.get(namek, ""), note=u.split("/")[2],
                           id_match=("yes" if got == uid else "no") if uid else "-")
                break
            except Exception as e:
                row["note"] = f"{u.split('/')[2]}: {err(e)}"
    rows.append(row)
    print({k: v for k, v in row.items() if k != "checked_at"})

# YouTube スポーツ（12/20 社長）：3つの鍵で一時的な鍵をもらい、自分のチャンネル名を読むだけ（投稿はしない）
yt = {k: os.environ.get(k, "") for k in ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN")}
row = {"checked_at": now, "what": "YouTube スポーツ", "secret": "YOUTUBE_REFRESH_TOKEN",
       "token_set": "yes" if all(yt.values()) else "no", "id_set": "-", "ok": "", "account": "", "id_match": "-",
       "note": "未設定：" + "・".join(k for k, v in yt.items() if not v) if not all(yt.values()) else ""}
if not all(yt.values()):
    row["ok"] = "未設定"
else:
    row["ok"] = "no"
    try:
        body = urllib.parse.urlencode({"client_id": yt["YOUTUBE_CLIENT_ID"], "client_secret": yt["YOUTUBE_CLIENT_SECRET"],
                                       "refresh_token": yt["YOUTUBE_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
        with urllib.request.urlopen(urllib.request.Request("https://oauth2.googleapis.com/token", data=body), timeout=30) as r:
            t = json.load(r)
        scope = t.get("scope", "")
        d = get("https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", t["access_token"])
        items = d.get("items", [])
        row.update(ok="yes" if items else "no", account=items[0]["snippet"]["title"] if items else "",
                   note=("投稿できる" if any(x.endswith(("/auth/youtube", "/auth/youtube.upload", "/auth/youtube.force-ssl")) for x in scope.split())
                         else "投稿の許可なし") + ("" if items else "・チャンネルが見つからない"))
    except Exception as e:
        if isinstance(e, urllib.error.HTTPError):
            try:
                j = json.load(e)
                msg = j.get("error_description") or (j.get("error", {}).get("message") if isinstance(j.get("error"), dict) else j.get("error"))
            except Exception:
                msg = str(e.code)
        else:
            msg = type(e).__name__
        row["note"] = f"google: {str(msg)[:120]}"
rows.append(row)
print({k: v for k, v in row.items() if k != "checked_at"})

path = "data/insights/acc1_check.csv"
os.makedirs(os.path.dirname(path), exist_ok=True)
new = not os.path.exists(path)
with open(path, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    if new:
        w.writeheader()
    w.writerows(rows)

# 食事・AI のフォロワーが見ている時間（12/24 社長「05 視聴者分析を Claude Code だけで」）。読むだけ・取れなければ何もしない
tok, uid = os.environ.get("INSTAGRAM_ACCESS_TOKEN_ACC1", ""), os.environ.get("INSTAGRAM_USER_ID_ACC1", "")
if tok and uid:
    try:
        d = get(f"https://graph.facebook.com/v21.0/{uid}/insights?metric=online_followers&period=lifetime", tok)
        vals = ((d.get("data") or [{}])[0].get("values") or [{}])[-1].get("value") or {}
        if vals:
            p2 = "data/insights/acc1_online_followers.csv"
            with open(p2, "w", newline="", encoding="utf-8") as f:
                w = csv.writer(f); w.writerow(["hour", "followers", "fetched_at"])
                for h, v in sorted(vals.items(), key=lambda x: int(x[0])):
                    w.writerow([f"{int(h):02d}", v, now])
            print("acc1 online_followers:", len(vals), "時間分")
        else:
            print("acc1 online_followers: 空（フォロワー100人未満などで出ないことがある）")
    except Exception as e:
        print("acc1 online_followers: 取れない", err(e))

# 食事・AI のフォロワー数（12/24 社長「4つの媒体でレベルアップ促進」・EXP の計算に使う）
if tok and uid:
    try:
        d = get(f"https://graph.facebook.com/v21.0/{uid}?fields=followers_count,media_count", tok)
        p3 = "data/insights/acc1_daily.csv"; new3 = not os.path.exists(p3)
        with open(p3, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new3: w.writerow(["date", "followers", "media_count", "fetched_at"])
            w.writerow([now[:10], d.get("followers_count", ""), d.get("media_count", ""), now])
        print("acc1 followers:", d.get("followers_count"))
    except Exception as e:
        print("acc1 followers: 取れない", err(e))
