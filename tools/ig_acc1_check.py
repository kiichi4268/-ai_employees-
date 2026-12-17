"""食事・AI（アカウント1）の Instagram の鍵が使えるかを確かめる（12/17 社長が Secrets に入れた分）。
鍵の値は表示も保存もしない。結果（使えるか・アカウント名・IDが合うか）だけを data/insights/acc1_check.csv に残す。"""
import csv, json, os, sys, urllib.request, urllib.error, datetime

tok = os.environ.get("INSTAGRAM_ACCESS_TOKEN_ACC1", "")
uid = os.environ.get("INSTAGRAM_USER_ID_ACC1", "")
now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")
row = {"checked_at": now, "token_set": "yes" if tok else "no", "id_set": "yes" if uid else "no",
       "ok": "no", "username": "", "id_match": "", "note": ""}

if tok:
    tries = [("graph.instagram.com", "https://graph.instagram.com/v21.0/me?fields=user_id,username"),
             ("graph.facebook.com", "https://graph.facebook.com/v21.0/me?fields=id,name")]
    for host, url in tries:
        try:
            req = urllib.request.Request(url, headers={"Authorization": "Bearer " + tok})
            with urllib.request.urlopen(req, timeout=30) as r:
                d = json.load(r)
            row["ok"] = "yes"
            row["username"] = d.get("username") or d.get("name") or ""
            got = str(d.get("user_id") or d.get("id") or "")
            row["id_match"] = ("yes" if uid and got == uid else "no") if uid else "ID未設定"
            row["note"] = host
            break
        except urllib.error.HTTPError as e:
            try:
                msg = json.load(e).get("error", {}).get("message", "")[:120]
            except Exception:
                msg = str(e.code)
            row["note"] = f"{host}: {msg}"
        except Exception as e:
            row["note"] = f"{host}: {type(e).__name__}"

path = "data/insights/acc1_check.csv"
os.makedirs(os.path.dirname(path), exist_ok=True)
new = not os.path.exists(path)
with open(path, "a", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(row))
    if new:
        w.writeheader()
    w.writerow(row)
print({k: v for k, v in row.items()})
sys.exit(0)
