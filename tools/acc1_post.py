"""食事・AI（アカウント1）の Instagram・Facebook ページの自動投稿（12/21 社長「朝から本番同様で試して」）。

content/account1/queue.json の投稿を、予定の日時（日本時間）になったら出す。
- platform: "instagram"（INSTAGRAM_ACCESS_TOKEN_ACC1・INSTAGRAM_USER_ID_ACC1）
            "facebook"（FACEBOOK_PAGE_TOKEN_ACC1・FACEBOOK_PAGE_ID_ACC1）
- kind（12/23）：feed（既定・image 1枚）／story（image か video・本文なし）／reel（video・text）／carousel（images 2〜10枚・text）
- 画像・動画はリポジトリの中のファイル。公開URL（raw.githubusercontent.com）で渡す
- 予定から3時間を過ぎても出せなかった物は出さず、ChatWork に知らせる（古い告知を出さないため）
- 同じ文が最近の投稿にあれば出さない（二重投稿を防ぐ）
- 2回続けて失敗した媒体は、その日の残りを止める（12/19 会議：自動が2回続けて失敗したら手に戻す）
- 鍵を作り直した時は、ログに ok=reset の行（id=key-日付）を1行足すと、その日の数え直しになる（12/21）
結果は data/insights/acc1_posts.csv。鍵の値は出さない。

  python3 tools/acc1_post.py            # 本番
  python3 tools/acc1_post.py --check    # 予定表の確認だけ（送らない）
"""
import csv, json, os, sys, time, datetime, urllib.request, urllib.parse, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stop_guard  # noqa: E402

JST = datetime.timezone(datetime.timedelta(hours=9))
QUEUE = "content/account1/queue.json"
LOG = "data/insights/acc1_posts.csv"
API = "https://graph.facebook.com/v21.0"
RAW = "https://raw.githubusercontent.com/kiichi4268/-ai_employees-/main/"
KEYS = {"instagram": ("INSTAGRAM_ACCESS_TOKEN_ACC1", "INSTAGRAM_USER_ID_ACC1"),
        "facebook": ("FACEBOOK_PAGE_TOKEN_ACC1", "FACEBOOK_PAGE_ID_ACC1")}
NAMES = {"instagram": "Instagram 食事・AI", "facebook": "Facebook 食事・AI"}
WINDOW = datetime.timedelta(hours=3)
LINE_NG = ["lin.ee/T93OXDF", "lin.ee/YBb7Xtb", "lin.ee/QuIhlkl"]  # スポーツ用。食事・AI は lin.ee/UygRk3H
KINDS = ("feed", "story", "reel", "carousel")
FIELDS = ["posted_at", "id", "platform", "planned", "ok", "url", "note"]


def load():
    return json.load(open(QUEUE, encoding="utf-8"))


def when(p):
    return datetime.datetime.strptime(f'{p["date"]} {p["time"]}', "%Y-%m-%d %H:%M").replace(tzinfo=JST)


def check(items):
    bad, ids = [], set()
    for p in items:
        i = p.get("id", "?")
        kd = p.get("kind", "feed")
        if kd not in KINDS:
            bad.append(f"{i}: kind は feed・story・reel・carousel のどれか")
        need = ["id", "date", "time", "platform"] + ([] if kd == "story" else ["text"])
        need += {"feed": ["image"], "story": [], "reel": ["video"], "carousel": ["images"]}.get(kd, [])
        for k in need:
            if not p.get(k):
                bad.append(f"{i}: {k} が無い")
        if kd == "story" and not (p.get("image") or p.get("video")):
            bad.append(f"{i}: ストーリーは image か video が要る")
        if kd != "feed" and p.get("platform") != "instagram":
            bad.append(f"{i}: ストーリー・リール・カルーセルは instagram だけ")
        if kd == "carousel" and not (2 <= len(p.get("images", [])) <= 10):
            bad.append(f"{i}: カルーセルは2〜10枚")
        for m in ([p["video"]] if p.get("video") else []) + list(p.get("images", [])):
            if not os.path.exists(m):
                bad.append(f"{i}: ファイルが無い {m}")
        if i in ids:
            bad.append(f"{i}: id が重複")
        ids.add(i)
        if p.get("platform") not in KEYS:
            bad.append(f"{i}: platform は instagram か facebook")
        try:
            when(p)
        except Exception:
            bad.append(f"{i}: 日付か時刻の形がちがう（2026-12-21 / 09:00）")
        t = p.get("text", "") or ""
        if len(t) > 2200:
            bad.append(f"{i}: 2,200字を超えている（{len(t)}字）")
        if any(u in t for u in LINE_NG):
            bad.append(f"{i}: スポーツ用の LINE URL が入っている（食事・AI は lin.ee/UygRk3H）")
        if p.get("platform") == "instagram" and "http" in t:
            bad.append(f"{i}: Instagram の本文に URL は書かない")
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


def same_text(a, b):
    return (a or "").strip() == (b or "").strip()


def wait(c, tok, tries=30):
    for _ in range(tries):
        st = call("GET", f"{API}/{c}", {"fields": "status_code", "access_token": tok}).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram の処理に失敗（{st}）")
        time.sleep(10)
    raise RuntimeError("Instagram の処理が時間内に終わらない")


def url(path):
    return RAW + urllib.parse.quote(path)


def post_instagram(p, tok, uid):
    kd = p.get("kind", "feed")
    if kd != "story":  # ストーリーは本文が無いので、同じ文での二重確認はフィード・リール・カルーセルだけ
        recent = call("GET", f"{API}/{uid}/media", {"fields": "caption,permalink", "limit": 15, "access_token": tok}).get("data", [])
        hit = [r for r in recent if same_text(r.get("caption"), p["text"])]
        if hit:
            return hit[0].get("permalink", ""), "出し済みを見つけた（出し直していない）"
    if kd == "carousel":
        kids = []
        for m in p["images"]:
            k = call("POST", f"{API}/{uid}/media", {"image_url": url(m), "is_carousel_item": "true", "access_token": tok})["id"]
            wait(k, tok); kids.append(k)
        params = {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": p["text"]}
    elif kd == "reel":
        params = {"media_type": "REELS", "video_url": url(p["video"]), "caption": p["text"], "share_to_feed": "true"}
    elif kd == "story":
        params = {"media_type": "STORIES"} | ({"video_url": url(p["video"])} if p.get("video") else {"image_url": url(p["image"])})
    else:
        params = {"image_url": url(p["image"]), "caption": p["text"]}
    c = call("POST", f"{API}/{uid}/media", params | {"access_token": tok})["id"]
    wait(c, tok, 60 if kd == "reel" or p.get("video") else 18)
    mid = call("POST", f"{API}/{uid}/media_publish", {"creation_id": c, "access_token": tok})["id"]
    try:
        return call("GET", f"{API}/{mid}", {"fields": "permalink", "access_token": tok}).get("permalink", mid), ""
    except Exception:
        return mid, ""


def post_facebook(p, tok, pid):
    recent = call("GET", f"{API}/{pid}/posts", {"fields": "message,permalink_url", "limit": 15, "access_token": tok}).get("data", [])
    hit = [r for r in recent if same_text(r.get("message"), p["text"])]
    if hit:
        return hit[0].get("permalink_url", ""), "出し済みを見つけた（出し直していない）"
    r = call("POST", f"{API}/{pid}/photos", {"url": RAW + urllib.parse.quote(p["image"]), "message": p["text"],
                                             "published": "true", "access_token": tok})
    post_id = r.get("post_id") or r.get("id")
    try:
        return call("GET", f"{API}/{post_id}", {"fields": "permalink_url", "access_token": tok}).get("permalink_url", post_id), ""
    except Exception:
        return post_id, ""


POST = {"instagram": post_instagram, "facebook": post_facebook}


def chatwork(lines):
    tok = os.environ.get("CHATWORK_API_TOKEN")
    if not tok or not lines:
        return
    try:
        sys.path.insert(0, "tools")
        import chatwork_notify
        chatwork_notify.send({"room_id": chatwork_notify.room_id(),
                              "body": "[食事・AI Instagram・Facebook 自動投稿]\n" + "\n".join(lines)}, tok)
    except Exception as e:
        print("ChatWork への通知に失敗:", type(e).__name__)


def read_log():
    if not os.path.exists(LOG):
        return []
    with open(LOG, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    items = load()
    bad = check(items)
    if "--check" in sys.argv:
        print("\n".join(bad) if bad else f"OK（{len(items)}件）")
        for p in sorted(items, key=when):
            print(p["date"], p["time"], NAMES.get(p["platform"], "?"), p.get("kind", "feed"), p["id"], len(p.get("text") or ""), "字", p.get("image") or p.get("video") or f'{len(p.get("images", []))}枚')
        sys.exit(1 if bad else 0)
    if bad:
        chatwork(["予定表にまちがいがあるため止めました"] + bad[:10])
        sys.exit("予定表のまちがい:\n" + "\n".join(bad))

    now = datetime.datetime.now(JST)
    log = read_log()
    done = {r["id"] for r in log if r["ok"] in ("yes", "skip")}
    rows, notes = [], []
    for p in sorted(items, key=when):
        if p["id"] in done or when(p) > now:
            continue
        plat = p["platform"]
        row = {"posted_at": now.strftime("%Y-%m-%d %H:%M"), "id": p["id"], "platform": plat,
               "planned": f'{p["date"]} {p["time"]}', "ok": "no", "url": "", "note": ""}
        fails = [r for r in log + rows if r["platform"] == plat and r["posted_at"][:10] == row["posted_at"][:10] and r["ok"] != "skip"]
        if len(fails) >= 2 and all(r["ok"] == "no" for r in fails[-2:]):
            print(f"- {p['id']}: {NAMES[plat]} は今日2回続けて失敗したため止めている（手に戻す）")
            continue
        why = stop_guard.reason(p.get("text"), now.date().isoformat())
        if why:  # 12/26 社長：中止・募集終了の回は出さない
            row.update(ok="skip", note=why + " のため出していない")
            notes.append(f"✗ 出さなかった {NAMES[plat]} {row['planned']} {p['id']}（{why}）")
        elif now - when(p) > WINDOW:
            row.update(ok="skip", note="予定から3時間を過ぎたので出していない")
            notes.append(f"✗ 出さなかった {NAMES[plat]} {row['planned']} {p['id']}（3時間を過ぎた）")
        else:
            tk, ik = KEYS[plat]
            tok, uid = os.environ.get(tk, ""), os.environ.get(ik, "")
            try:
                if not tok or not uid:
                    raise RuntimeError(f"鍵 {tk if not tok else ik} が未設定")
                row["url"], row["note"] = POST[plat](p, tok, uid)
                row["ok"] = "yes"
                notes.append(f"✓ {NAMES[plat]} {row['planned']} {row['url']}")
            except Exception as e:
                row["note"] = err(e)
                notes.append(f"✗ 失敗 {NAMES[plat]} {row['planned']} {p['id']}：{row['note']}")
        rows.append(row)
        print({k: v for k, v in row.items()})
    if rows:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        new = not os.path.exists(LOG)
        with open(LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            if new:
                w.writeheader()
            w.writerows(rows)
    chatwork(notes)
    if any(r["ok"] == "no" for r in rows):
        sys.exit(1)


if __name__ == "__main__":
    main()
