"""社長が GitHub Secrets に入れた SNS の鍵が使えるかを、まとめて確かめる（12/17）。
鍵の値は表示も保存もしない。結果（入っているか・使えるか・アカウント名・IDが合うか）だけを
data/insights/acc1_check.csv に残す。鍵が入っていない物は「未設定」とだけ書く。"""
import csv, json, os, urllib.request, urllib.error, datetime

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

path = "data/insights/acc1_check.csv"
os.makedirs(os.path.dirname(path), exist_ok=True)
new = not os.path.exists(path)
with open(path, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    if new:
        w.writeheader()
    w.writerows(rows)
