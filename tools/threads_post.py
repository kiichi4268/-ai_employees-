"""Threads の自動投稿（本番・12/18 社長「試しは辞めて本格的に」）。

content/threads/queue.json の投稿を、予定の日時（日本時間）になったら出す。
- account: "sports"（@macachette_sports・THREADS_ACCESS_TOKEN）／"ai"（@kkbirthday0129・THREADS_ACCESS_TOKEN_ACC1）
- 予定から 3時間を過ぎても出せなかった物は出さず、ChatWork に知らせる（古い告知を出さないため）
- 同じ文が最近の投稿にあれば出さない（二重投稿を防ぐ）
- image（任意）：リポジトリの中の画像のパス。公開URL（raw.githubusercontent.com）で Threads に渡す
結果は data/insights/threads_posts.csv。鍵の値は出さない。

  python3 tools/threads_post.py            # 本番
  python3 tools/threads_post.py --check    # 予定表の確認だけ（送らない）
"""
import csv, json, os, sys, time, datetime, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stop_guard  # noqa: E402

JST = datetime.timezone(datetime.timedelta(hours=9))
QUEUE = "content/threads/queue.json"
LOG = "data/insights/threads_posts.csv"
API = "https://graph.threads.net/v1.0"
RAW = "https://raw.githubusercontent.com/kiichi4268/-ai_employees-/main/"
TOKENS = {"sports": "THREADS_ACCESS_TOKEN", "ai": "THREADS_ACCESS_TOKEN_ACC1"}
NAMES = {"sports": "スポーツ", "ai": "食事・AI"}
WINDOW = datetime.timedelta(hours=3)
LINE_OK = "https://lin.ee/QuIhlkl"   # Instagram 以外の公式LINE（11/18）
LINE_NG = ["lin.ee/T93OXDF", "lin.ee/YBb7Xtb"]  # Instagram 用。Threads には使わない


def load():
    return json.load(open(QUEUE, encoding="utf-8"))


def when(p):
    return datetime.datetime.strptime(f'{p["date"]} {p["time"]}', "%Y-%m-%d %H:%M").replace(tzinfo=JST)


def check(items):
    bad, ids = [], set()
    for p in items:
        i = p.get("id", "?")
        for k in ("id", "date", "time", "account", "text"):
            if not p.get(k):
                bad.append(f"{i}: {k} が無い")
        if i in ids:
            bad.append(f"{i}: id が重複")
        ids.add(i)
        if p.get("account") not in TOKENS:
            bad.append(f"{i}: account は sports か ai")
        try:
            when(p)
        except Exception:
            bad.append(f"{i}: 日付か時刻の形がちがう（2026-12-19 / 08:00）")
        t = p.get("text", "")
        if len(t) > 500:
            bad.append(f"{i}: 500字を超えている（{len(t)}字）")
        if any(u in t for u in LINE_NG):
            bad.append(f"{i}: Instagram 用の LINE URL が入っている（{LINE_OK} を使う）")
        if "合言葉" in t or "参加受付証" in t:
            bad.append(f"{i}: 合言葉・参加受付証は書かない")
        if p.get("image") and not os.path.exists(p["image"]):
            bad.append(f"{i}: 画像が無い {p['image']}")
    return bad


def call(method, url, params):
    data = urllib.parse.urlencode(params).encode()
    if method == "GET":
        url, data = url + "?" + data.decode(), None
    with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method), timeout=60) as r:
        return json.load(r)


def err(e):
    if isinstance(e, urllib.error.HTTPError):
        try:
            j = json.load(e).get("error", {})
            m = j.get("message", "")[:150]
            return ("鍵の期限切れか貼り間違い：" if j.get("code") == 190 else "") + m
        except Exception:
            return f"HTTP {e.code}"
    return str(e)[:150] if isinstance(e, RuntimeError) else type(e).__name__


def publish(p, tok):
    recent = call("GET", f"{API}/me/threads", {"fields": "text,permalink", "limit": 15, "access_token": tok}).get("data", [])
    same = [r for r in recent if (r.get("text") or "").strip() == p["text"].strip()]
    if same:
        return same[0].get("permalink", ""), "出し済みを見つけた（出し直していない）"
    params = {"media_type": "TEXT", "text": p["text"], "access_token": tok}
    if p.get("image"):
        params.update(media_type="IMAGE", image_url=RAW + urllib.parse.quote(p["image"]))
    c = call("POST", f"{API}/me/threads", params)["id"]
    time.sleep(30 if p.get("image") else 10)  # 箱ができるのを待つ
    for i in range(3):
        try:
            mid = call("POST", f"{API}/me/threads_publish", {"creation_id": c, "access_token": tok})["id"]
            break
        except urllib.error.HTTPError:
            if i == 2:
                raise
            time.sleep(20)
    try:
        return call("GET", f"{API}/{mid}", {"fields": "permalink", "access_token": tok}).get("permalink", mid), ""
    except Exception:
        return mid, ""


def chatwork(lines):
    tok = os.environ.get("CHATWORK_API_TOKEN")
    if not tok or not lines:
        return
    try:
        sys.path.insert(0, "tools")
        import chatwork_notify
        chatwork_notify.send({"room_id": chatwork_notify.room_id(), "body": "[Threads 自動投稿]\n" + "\n".join(lines)}, tok)
    except Exception as e:
        print("ChatWork への通知に失敗:", type(e).__name__)


def main():
    items = load()
    bad = check(items)
    if "--check" in sys.argv:
        print("\n".join(bad) if bad else f"OK（{len(items)}件）")
        for p in sorted(items, key=when):
            print(p["date"], p["time"], NAMES.get(p["account"], "?"), p["id"], len(p["text"]), "字")
        sys.exit(1 if bad else 0)
    if bad:
        chatwork(["予定表にまちがいがあるため止めました"] + bad[:10])
        sys.exit("予定表のまちがい:\n" + "\n".join(bad))

    now = datetime.datetime.now(JST)
    done = set()
    if os.path.exists(LOG):
        with open(LOG, encoding="utf-8") as f:
            done = {r["id"] for r in csv.DictReader(f) if r["ok"] in ("yes", "skip")}
    rows, notes = [], []
    for p in sorted(items, key=when):
        if p["id"] in done or when(p) > now:
            continue
        row = {"posted_at": now.strftime("%Y-%m-%d %H:%M"), "id": p["id"], "account": p["account"],
               "planned": f'{p["date"]} {p["time"]}', "ok": "no", "url": "", "note": ""}
        why = stop_guard.reason(p.get("text"), now.date().isoformat())
        if why:  # 12/26 社長：中止・募集終了の回は出さない
            row.update(ok="skip", note=why + " のため出していない")
            notes.append(f"✗ 出さなかった {NAMES[p['account']]} {row['planned']} {p['id']}（{why}）")
        elif now - when(p) > WINDOW:
            row.update(ok="skip", note="予定から3時間を過ぎたので出していない")
            notes.append(f"✗ 出さなかった {NAMES[p['account']]} {row['planned']} {p['id']}（3時間を過ぎた）")
        else:
            tok = os.environ.get(TOKENS[p["account"]], "")
            try:
                if not tok:
                    raise RuntimeError(f"鍵 {TOKENS[p['account']]} が未設定")
                row["url"], row["note"] = publish(p, tok)
                row["ok"] = "yes"
                notes.append(f"✓ {NAMES[p['account']]} {row['planned']} {row['url']}")
            except Exception as e:
                row["note"] = err(e)
                notes.append(f"✗ 失敗 {NAMES[p['account']]} {row['planned']} {p['id']}：{row['note']}（次の回でもう一度）")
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
        chatwork(notes)
    else:
        print("今の時間に出す物は無し")
    left = [p for p in items if when(p) > now]
    if left and max(when(p) for p in left) - now < datetime.timedelta(days=2):
        print("予定表の残りが2日を切っています（金曜21:30の回で足す）")


if __name__ == "__main__":
    main()
