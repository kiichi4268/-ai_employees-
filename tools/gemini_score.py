#!/usr/bin/env python3
"""ほかの AI（Gemini・無料枠）に、出す前の投稿を採点してもらう（12/24 社長 ③。決定シート 522・523 行）。
- 見る物：投稿の1枚目（動画は 1.5 秒目の1コマ）。ぼかし済みの完成品だけ（公開リポジトリに入っている物）。
- 採点：10点満点×5項目（ひと目で何か／文字の読みやすさ／AIっぽさの少なさ／顔が分からないか／行きたくなるか）と、直す所3つ。
- 最初の2週間は「注意」だけ（止めない）。7点未満の投稿は 23:55 の会議で 30 監督・31 逆張りが見る。
- 鍵は GitHub Secrets の GEMINI_API_KEY（社長が入れる）。無ければ何もしないで終わる。
使い方: python3 tools/gemini_score.py --since 2026-12-25 [--max 20]"""
import argparse, base64, csv, json, os, subprocess, sys, tempfile, time, urllib.error, urllib.request, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from visual_check import items  # 同じ投稿の集め方を使う

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
PROMPT = """あなたは日本の Instagram 運用の厳しい審査員です。この投稿を作った人ではありません。
アカウント：{acc}（スポーツ＝20〜40代の社会人・1人参加・初心者7割の練習会／食事・AI＝新大久保の BAR のカレー会と AI の使い方）。形式：{kind}。
次の5項目を1〜10点で採点（5＝ふつう、7＝プロ並み、9＝とても良い。甘くしない）：
glance（1秒で何の投稿か分かる）/ readable（スマホで文字が読める・大きさと色の差）/ human（AIっぽさ・よくある感じが少ない）/ face_hidden（人の顔が分からない。顔が分かれば1点）/ want（行きたい・保存したいと思う）。
そして、効く順に直す所を3つ（どこを・どう直す、を短い日本語で）。
JSON だけで答える：{{"glance":0,"readable":0,"human":0,"face_hidden":0,"want":0,"fixes":["","",""]}}"""

def frame(path):
    if path.lower().endswith((".jpg", ".jpeg", ".png")): return path
    out = os.path.join(tempfile.mkdtemp(), "f.jpg")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", "1.5", "-i", path, "-frames:v", "1", "-vf", "scale=720:-2", out], check=True)
    return out

def ask(key, img, acc, kind):
    mime = "image/png" if img.lower().endswith(".png") else "image/jpeg"
    body = {"contents": [{"parts": [{"text": PROMPT.format(acc=acc, kind=kind)},
                                    {"inline_data": {"mime_type": mime, "data": base64.b64encode(open(img, "rb").read()).decode()}}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
    d = json.load(urllib.request.urlopen(req, timeout=40))
    return json.loads(d["candidates"][0]["content"]["parts"][0]["text"])


def pick_model(key, skip=""):
    """MODEL が無くなった時（404）に、今使える flash の型を1つ選ぶ（12/27：鍵は入ったのに全部 HTTPError だった）。"""
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", headers={"x-goog-api-key": key})
    ms = json.load(urllib.request.urlopen(req, timeout=30)).get("models", [])
    ok = [m["name"].split("/")[-1] for m in ms if "generateContent" in m.get("supportedGenerationMethods", [])]
    return choose([n for n in ok if n != skip])


def choose(names):
    fl = [n for n in names if "flash" in n and not any(w in n for w in ("image", "tts", "live", "lite", "exp", "preview", "thinking", "audio"))]
    fl = fl or [n for n in names if "flash" in n and "image" not in n and "tts" not in n]
    return sorted(fl, key=lambda n: [int(x) if x.isdigit() else 0 for x in n.replace("-", ".").split(".")], reverse=True)[0] if fl else None


def why(e):
    """HTTPError の番号と中身の始めだけ（鍵は出さない）。"""
    if isinstance(e, urllib.error.HTTPError):
        try: body = json.load(e).get("error", {}).get("message", "")[:120]
        except Exception: body = ""
        return f"HTTP {e.code} {body}"
    return type(e).__name__

GATE_FROM = "2027-01-01"  # 案B（12/25 社長）：12/31 までは注意だけ。1/1 から止める（quality_check.py と同じ日）


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--since", default=dt.date.today().isoformat()); ap.add_argument("--max", type=int, default=20)
    ap.add_argument("--gate", action="store_true", help="Merge の関所：1/1 から 7点未満・顔隠し8点未満があれば止める")
    a = ap.parse_args()
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key:
        print("GEMINI_API_KEY がないので採点しない（社長が GitHub Secrets に入れたら動く・鍵が無い間は止めない）"); return
    seen, rows, fails = set(), [], 0
    for acc, pid, kind, path in items(a.since):
        if pid in seen or not os.path.exists(path): continue  # 1投稿1枚目だけ
        seen.add(pid)
        if len(rows) >= a.max: break
        try:
            try:
                r = ask(key, frame(path), acc, kind)
            except urllib.error.HTTPError as e:
                if e.code not in (404, 503): raise  # 503＝混んでいる（12/27 夜の Merge の関所で多発）→ 別の flash へ
                global MODEL
                m = pick_model(key, MODEL)
                if not m or m == MODEL: raise
                print(f"型 {MODEL} が使えないので {m} で採点する（GEMINI_MODEL で変えられる）"); MODEL = m
                r = ask(key, frame(path), acc, kind)
            avg = round(sum(int(r.get(k, 0)) for k in ("glance", "readable", "human", "face_hidden", "want")) / 5, 1)
            rows.append([dt.datetime.now().strftime("%Y-%m-%d %H:%M"), acc, pid, kind, avg, r.get("glance"), r.get("readable"), r.get("human"), r.get("face_hidden"), r.get("want"), " / ".join(r.get("fixes", []))])
            print(f"{'注意 ' if avg < 7 or int(r.get('face_hidden', 10)) < 8 else ''}{acc} {pid} {avg}点  {' / '.join(r.get('fixes', [])[:1])}")
        except Exception as e:
            print(f"{acc} {pid}: 採点できない（{why(e)}）"); fails += 1
            if fails >= 3 and not rows:
                print("3回続けて採点できないので、今回はここで止める（混雑か回数の枠。止めずに Merge の関所は通す）"); break
            continue
        fails = 0
        time.sleep(7)  # 無料枠の1分あたりの回数を超えない
    low = [r for r in rows if r[4] < 7 or int(r[8] or 10) < 8]
    if not rows: return
    p = os.path.join(ROOT, "data", "review", "gemini_scores.csv"); os.makedirs(os.path.dirname(p), exist_ok=True)
    new = not os.path.exists(p)
    with open(p, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new: w.writerow(["scored_at", "account", "id", "kind", "avg", "glance", "readable", "human", "face_hidden", "want", "fixes"])
        w.writerows(rows)
    s = os.environ.get("GITHUB_STEP_SUMMARY")
    if s:
        with open(s, "a", encoding="utf-8") as f:
            f.write(f"Gemini：{len(rows)}件・7点未満か顔隠し8点未満 {len(low)}件\n\n")
            f.write("| 投稿 | 点 | 一番の直し |\n|---|---|---|\n" + "".join(f"| {r[1]} {r[2]} | {r[4]} | {r[10].split(' / ')[0]} |\n" for r in rows))
    if a.gate and low:
        if dt.date.today().isoformat() >= GATE_FROM: print("関所：Gemini の点が足りないので Merge しない"); sys.exit(1)
        print("関所：今は案B（12/31 まで注意だけ）")

if __name__ == "__main__": main()
