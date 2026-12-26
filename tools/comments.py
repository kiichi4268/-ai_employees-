"""コメントを集めて企画に使い、返事をする（12/26 社長「それでお願いします。返答もお願いしたい」）。

  python3 tools/comments.py fetch     # Actions：Instagram 2つ・Threads 2つの、ここ14日の投稿へのコメントを data/comments.csv へ
  python3 tools/comments.py reply     # Actions：data/comment_replies.json の返事を出す（出したら replied_at を入れる）
  python3 tools/comments.py themes    # 23:55：質問が多い言葉の上位（次の投稿のテーマ）
  python3 tools/comments.py --self-test
返事の文は Claude Code が 23:55 に書く（comment_replies.json）。翌朝 8:10 に Actions が出す（8:00 より前には出さない）。
公開リポジトリなので、相手の名前（ユーザー名）は保存しない。文の中の @名前 は @＊＊＊ に変える。
返事の決まり：短く（120字まで）・URL を書かない・合言葉／受付証／当日の支払い方は書かない・申込は「公式LINE から」・
分からない事は「詳しくはDMでお気軽にどうぞ」。悪口・売り込み・出会い目的のコメントには返さない（skip）。
"""
import csv, json, os, re, sys, urllib.parse, urllib.request, datetime as dt
from zoneinfo import ZoneInfo
JST = ZoneInfo("Asia/Tokyo")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "comments.csv")
REP = os.path.join(ROOT, "data", "comment_replies.json")
COLS = ["platform", "account", "comment_id", "media_id", "posted_at", "text", "is_ours", "fetched_at"]
FB, TH = "https://graph.facebook.com/v21.0", "https://graph.threads.net/v1.0"
IG = {"sports": ("INSTAGRAM_ACCESS_TOKEN", "INSTAGRAM_USER_ID"), "ai": ("INSTAGRAM_ACCESS_TOKEN_ACC1", "INSTAGRAM_USER_ID_ACC1")}
THR = {"sports": "THREADS_ACCESS_TOKEN", "ai": "THREADS_ACCESS_TOKEN_ACC1"}
NG = [r"https?://", r"lin\.ee", r"合言葉", r"受付証", r"現金", r"PayPay", r"一律"]


def http(method, url, params, opener=None):
    if opener: return opener(method, url, params)
    data = urllib.parse.urlencode(params).encode()
    req = urllib.request.Request(url + ("?" + data.decode() if method == "GET" else ""), data=None if method == "GET" else data, method=method)
    return json.load(urllib.request.urlopen(req, timeout=60))


def mask(t): return re.sub(r"@[A-Za-z0-9_.]+", "@＊＊＊", (t or "").replace("\n", " "))[:500]


def load():
    return list(csv.DictReader(open(CSV, encoding="utf-8"))) if os.path.exists(CSV) else []


def fetch(env=os.environ, opener=None, now=None):
    now = now or dt.datetime.now(JST).strftime("%Y-%m-%d %H:%M")
    since = (dt.datetime.now(JST) - dt.timedelta(days=14)).isoformat()
    old = {r["comment_id"]: r for r in load()}
    got, notes = [], []
    for acc, (tk, uk) in IG.items():
        tok, uid = env.get(tk), env.get(uk)
        if not (tok and uid): notes.append(f"Instagram {acc}：鍵なし"); continue
        try:
            for m in http("GET", f"{FB}/{uid}/media", {"fields": "id,timestamp,comments_count", "limit": 25, "access_token": tok}, opener).get("data", []):
                if m.get("timestamp", "") < since[:10] or not m.get("comments_count"): continue
                for c in http("GET", f"{FB}/{m['id']}/comments", {"fields": "id,text,timestamp,from", "access_token": tok}, opener).get("data", []):
                    ours = str((c.get("from") or {}).get("id", "")) == str(uid)
                    got.append({"platform": "instagram", "account": acc, "comment_id": c["id"], "media_id": m["id"],
                                "posted_at": c.get("timestamp", "")[:16], "text": mask(c.get("text")), "is_ours": "yes" if ours else "", "fetched_at": now})
        except Exception as e: notes.append(f"Instagram {acc}：{str(e)[:80]}")
    for acc, tk in THR.items():
        tok = env.get(tk)
        if not tok: notes.append(f"Threads {acc}：鍵なし"); continue
        try:
            me = http("GET", f"{TH}/me", {"fields": "id", "access_token": tok}, opener).get("id")
            for m in http("GET", f"{TH}/me/threads", {"fields": "id,timestamp", "since": since[:10], "limit": 25, "access_token": tok}, opener).get("data", []):
                for c in http("GET", f"{TH}/{m['id']}/replies", {"fields": "id,text,timestamp,is_reply_owned_by_me", "access_token": tok}, opener).get("data", []):
                    got.append({"platform": "threads", "account": acc, "comment_id": c["id"], "media_id": m["id"],
                                "posted_at": c.get("timestamp", "")[:16], "text": mask(c.get("text")),
                                "is_ours": "yes" if c.get("is_reply_owned_by_me") else "", "fetched_at": now})
        except Exception as e: notes.append(f"Threads {acc}：{str(e)[:80]}")
    for r in got: old[r["comment_id"]] = r
    os.makedirs(os.path.dirname(CSV), exist_ok=True)
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); w.writerows(sorted(old.values(), key=lambda r: r["posted_at"]))
    new = [r for r in got if r["is_ours"] != "yes"]
    print(f"コメント {len(new)} 件（自分の返事は除く）" + ("／" + "・".join(notes) if notes else ""))
    return got


def check_text(t):
    if len(t) > 120: return "120字より長い"
    for p in NG:
        if re.search(p, t): return f"書かない言葉（{p}）"
    return ""


def reply(env=os.environ, opener=None, now=None):
    if not os.path.exists(REP): print("返事の予定なし"); return []
    if (now or dt.datetime.now(JST)).hour < 8: print("8:00 より前なので出さない"); return []
    plan, done = json.load(open(REP, encoding="utf-8")), []
    for r in plan:
        if r.get("replied_at") or r.get("skip"): continue
        why = check_text(r.get("text", ""))
        if why: r["error"] = why; continue
        try:
            if r["platform"] == "instagram":
                tok = env.get(IG[r["account"]][0])
                if not tok: r["error"] = "鍵なし"; continue
                http("POST", f"{FB}/{r['comment_id']}/replies", {"message": r["text"], "access_token": tok}, opener)
            else:
                tok = env.get(THR[r["account"]])
                if not tok: r["error"] = "鍵なし"; continue
                cid = http("POST", f"{TH}/me/threads", {"media_type": "TEXT", "text": r["text"], "reply_to_id": r["comment_id"], "access_token": tok}, opener)["id"]
                http("POST", f"{TH}/me/threads_publish", {"creation_id": cid, "access_token": tok}, opener)
            r["replied_at"] = (now or dt.datetime.now(JST)).strftime("%Y-%m-%d %H:%M"); r.pop("error", None); done.append(r)
        except Exception as e: r["error"] = str(e)[:120]
    json.dump(plan, open(REP, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"返事 {len(done)} 件")
    return done


def themes(top=10):
    words = {}
    for r in load():
        if r["is_ours"] == "yes": continue
        for w in re.findall(r"[一-龥ァ-ヴー]{2,6}", r["text"]):
            words[w] = words.get(w, 0) + 1
    for w, n in sorted(words.items(), key=lambda x: -x[1])[:top]: print(f"{n}\t{w}")


def self_test():
    global CSV, REP
    import tempfile
    d = tempfile.mkdtemp(); CSV, REP = d + "/c.csv", d + "/r.json"
    def fake(method, url, p):
        if url.endswith("/media"): return {"data": [{"id": "m1", "timestamp": dt.date.today().isoformat(), "comments_count": 2}]}
        if url.endswith("/m1/comments"): return {"data": [{"id": "c1", "text": "初心者でも大丈夫？ @someone", "timestamp": "2026-12-26T10:00", "from": {"id": "x"}},
                                                           {"id": "c2", "text": "ありがとうございます", "timestamp": "2026-12-26T11:00", "from": {"id": "u1"}}]}
        if url.endswith("/me"): return {"id": "me"}
        if url.endswith("/me/threads") and method == "GET": return {"data": [{"id": "t1"}]}
        if url.endswith("/t1/replies"): return {"data": [{"id": "r1", "text": "何を持っていけばいい？", "is_reply_owned_by_me": False}]}
        if method == "POST": sent.append((url, p)); return {"id": "new"}
        return {"data": []}
    sent = []
    env = {"INSTAGRAM_ACCESS_TOKEN": "t", "INSTAGRAM_USER_ID": "u1", "THREADS_ACCESS_TOKEN": "t"}
    got = fetch(env, fake)
    assert len(got) == 3 and "@＊＊＊" in got[0]["text"] and got[1]["is_ours"] == "yes", got
    json.dump([{"platform": "instagram", "account": "sports", "comment_id": "c1", "text": "初心者7割・経験者3割くらいなので大丈夫です！詳しくはDMでお気軽にどうぞ"},
               {"platform": "threads", "account": "sports", "comment_id": "r1", "text": "公式LINE https://lin.ee/x から"},
               {"platform": "threads", "account": "ai", "comment_id": "r9", "text": "鍵が無い"}], open(REP, "w"), ensure_ascii=False)
    early = reply(env, fake, dt.datetime(2026, 12, 27, 7, 0)); assert early == [] and not sent
    done = reply(env, fake, dt.datetime(2026, 12, 27, 8, 10))
    plan = json.load(open(REP))
    assert len(done) == 1 and len(sent) == 1 and "URL" not in plan[0] and plan[1]["error"].startswith("書かない") and plan[2]["error"] == "鍵なし", plan
    assert reply(env, fake, dt.datetime(2026, 12, 27, 9, 0)) == []  # 二度出さない
    print("self-test OK：名前を隠す・自分の返事を分ける・8時前は出さない・URL を止める・鍵なしを止める・二度出さない")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]: self_test()
    elif a[:1] == ["fetch"]: fetch()
    elif a[:1] == ["reply"]: reply()
    elif a[:1] == ["themes"]: themes()
    else: sys.exit(__doc__)
