"""出す前に数字を予想し、あとで答え合わせをする（12/26 社長「数字が伸びるほどよくなる」）。

  python3 tools/predict.py add 1227-a1 threads_ai 300 0 "AIのコツ型・朝8時"   # 出す前（予想の閲覧・保存・理由）
  python3 tools/predict.py check            # 23:55：自動の媒体（Instagram 2つ・Threads 2つ）の実際を入れる
  python3 tools/predict.py set 1227-x1 120 0 "Muse1 他SNS結果"  # 手の媒体（X・note・YouTube・TikTok）は Muse の数字で
  python3 tools/predict.py report           # 当たり外れ（予想÷実際）を型ごとに

記録：data/predictions.csv。外れが大きい型（2倍以上ずれ）は、次の予想と制作で直す。
"""
import csv, os, sys, datetime as dt, json, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, "data", "predictions.csv")
COLS = ["made_at", "key", "platform", "pred_views", "pred_saves", "reason", "url", "views", "saves", "ratio", "source"]
INS = os.path.join(ROOT, "data", "insights")


def load():
    if not os.path.exists(F): return []
    return list(csv.DictReader(open(F, encoding="utf-8")))


def save(rows):
    with open(F, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS); w.writeheader(); [w.writerow({c: r.get(c, "") for c in COLS}) for r in rows]


def norm(u): return (u or "").strip().rstrip("/").replace("threads.net", "threads.com")


def url_of(key):
    for n in ("acc1_posts.csv", "threads_posts.csv"):
        p = os.path.join(INS, n)
        if os.path.exists(p):
            for r in csv.DictReader(open(p, encoding="utf-8")):
                if r.get("id") == key and r.get("ok") == "yes" and r.get("url"): return r["url"]
    for p in glob.glob(os.path.join(ROOT, "content", "instagram", "posts", "*.json")):
        try: d = json.load(open(p, encoding="utf-8"))
        except Exception: continue
        if d.get("id") == key or os.path.basename(p)[:-5] == key:
            return d.get("permalink") or d.get("url") or ""
    return ""


def actual(url):
    u, best = norm(url), None
    for n, vk, sk in (("threads_media.csv", "views", None), ("media.csv", "views", "saved")):
        p = os.path.join(INS, n)
        if not os.path.exists(p): continue
        for r in csv.DictReader(open(p, encoding="utf-8")):
            if norm(r.get("permalink")) == u:
                best = (r.get(vk) or "0", (r.get(sk) or "0") if sk else "0")  # 後の行ほど新しい
    return best


def ratio(r):
    try: return f"{float(r['views']) / max(float(r['pred_views']), 1):.2f}"
    except Exception: return ""


def main(a):
    rows = load()
    if not a or a[0] not in ("add", "check", "set", "report"): sys.exit(__doc__)
    if a[0] == "add":
        rows.append({"made_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "key": a[1], "platform": a[2],
                     "pred_views": a[3], "pred_saves": a[4], "reason": " ".join(a[5:])}); save(rows); print("予想を入れた"); return
    if a[0] == "set":
        for r in rows:
            if r["key"] == a[1]:
                r.update(views=a[2], saves=a[3], source=" ".join(a[4:]) or "手"); r["ratio"] = ratio(r)
        save(rows); print("実際を入れた"); return
    if a[0] == "check":
        n = 0
        for r in rows:
            r["url"] = r.get("url") or url_of(r["key"])
            got = actual(r["url"]) if r["url"] else None
            if got:
                r["views"], r["saves"], r["source"] = got[0], got[1], "自動"; r["ratio"] = ratio(r); n += 1
        save(rows); print(f"答え合わせ {n} 件"); return
    done = [r for r in rows if r.get("ratio")]
    if not done: print("まだ答え合わせが無い"); return
    for r in done:
        x = float(r["ratio"]); mark = "◎" if 0.7 <= x <= 1.4 else ("↑上ぶれ" if x > 1.4 else "↓下ぶれ")
        print(f"{r['key']}\t{r['platform']}\t予想{r['pred_views']}→実際{r['views']}\t{mark}\t{r['reason']}")


if __name__ == "__main__":
    main(sys.argv[1:])
