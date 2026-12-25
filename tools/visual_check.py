"""見た目の機械チェック（12/24 社長「④は実行して欲しい」・0円・使用量0）。

quality_check.py（文のルール）とは別に、画像・動画そのものを見る。点数は付けず「注意」を出すだけ
（2週間ためて当たり外れを見てから、減点にするか決める）。見る物：
  1. 形：縦横の大きさ・動画の長さ・音があるか・容量（Instagram の上限）
  2. 文字の行：画像の中の文字らしい並びを探し（OpenCV の MSER）、
     - 一番小さい文字の高さ（スマホで読めるか。ストーリー 34px・フィード 30px より小さいと注意）
     - 文字と後ろの色の差（明るさの比が 3 より小さいと注意）
     - 画面の端（ストーリー・リールの上 220px・下 260px・右 60px）に文字があるか
使い方:
  python3 tools/visual_check.py --since 2026-12-24        # スポーツ（content/instagram）と食事・AI（content/account1）
  python3 tools/visual_check.py --draw 画像.jpg            # 見つけた文字の行を枠で描いた画像を scratch に出す（調整用）
"""
import argparse, glob, json, os, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = {"carousel": (1080, 1350), "feed": (1080, 1350), "story": (1080, 1920), "reel": (1080, 1920)}
MIN_H = {"story": 34, "reel": 34, "feed": 30, "carousel": 30}
EDGE = {"top": 220, "bottom": 260, "right": 60}


def lum(c):
    c = np.asarray(c, float) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[..., 2] + 0.7152 * c[..., 1] + 0.0722 * c[..., 0]  # BGR


def text_lines(path):
    """文字らしい行を返す [(x, y, w, h, 明るさの比)]"""
    import cv2
    im = cv2.imread(path)
    if im is None: return None, []
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    m = cv2.MSER_create(); m.setMinArea(40); m.setMaxArea(12000); m.setDelta(8)
    regs, bb = m.detectRegions(g)
    L = lum(im)
    chars = []
    for pts, (x, y, w, h) in zip(regs, bb):
        if not (14 <= h <= 260 and 0.12 < w / h < 2.2): continue
        inside = L[pts[:, 1], pts[:, 0]].mean()
        pad = max(2, h // 6); y0, y1, x0, x1 = max(0, y - pad), y + h + pad, max(0, x - pad), x + w + pad
        ring = L[y0:y1, x0:x1]; mask = np.ones(ring.shape, bool)
        mask[(pts[:, 1] - y0).clip(0, ring.shape[0] - 1), (pts[:, 0] - x0).clip(0, ring.shape[1] - 1)] = False
        if not mask.any(): continue
        out = np.median(ring[mask])
        hi, lo = max(inside, out), min(inside, out); ratio = (hi + 0.05) / (lo + 0.05)
        if ratio < 1.8: continue  # 模様（床・写真）を外す
        chars.append((x, y, w, h, ratio))
    # 同じ高さ・同じ行に3文字以上並んだ物だけを「文字の行」にする
    chars.sort(key=lambda c: (c[1] + c[3] / 2, c[0])); used = [False] * len(chars); lines = []
    for i, c in enumerate(chars):
        if used[i]: continue
        row = [c]; used[i] = True; cy = c[1] + c[3] / 2
        for j in range(i + 1, len(chars)):
            d = chars[j]
            if used[j]: continue
            if abs(d[1] + d[3] / 2 - cy) < c[3] * 0.35 and 0.7 < d[3] / c[3] < 1.4:
                if any(abs(d[0] - (r[0] + r[2])) < c[3] * 1.6 or abs(r[0] - (d[0] + d[2])) < c[3] * 1.6 for r in row):
                    row.append(d); used[j] = True
        xs = {r[0] // 4 for r in row}
        if len(xs) >= 3:
            x0 = min(r[0] for r in row); y0 = min(r[1] for r in row)
            x1 = max(r[0] + r[2] for r in row); y1 = max(r[1] + r[3] for r in row)
            lines.append((x0, y0, x1 - x0, y1 - y0, float(np.median([r[4] for r in row]))))
    return im, lines


def probe(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration",
                              "-of", "json", path], capture_output=True, text=True, timeout=30).stdout
        j = json.loads(out); st = j.get("streams", [])
        v = next((s for s in st if s["codec_type"] == "video"), {})
        return v.get("width"), v.get("height"), float(j.get("format", {}).get("duration", 0)), any(s["codec_type"] == "audio" for s in st)
    except Exception:
        return None, None, 0, False


def check_file(path, kind):
    notes = []
    if not os.path.exists(path): return ["素材がない"]
    mb = os.path.getsize(path) / 1e6
    if path.lower().endswith((".mp4", ".mov")):
        w, h, dur, audio = probe(path)
        if (w, h) != (1080, 1920): notes.append(f"動画の大きさ {w}×{h}（1080×1920）")
        if not audio: notes.append("動画に音がない（ストーリーは曲・リールは声と曲）")
        if kind == "story" and dur > 60: notes.append(f"ストーリーの動画が {dur:.0f}秒（60秒まで）")
        if kind == "reel" and not 3 <= dur <= 90: notes.append(f"リールが {dur:.0f}秒（3〜90秒）")
        if mb > 100: notes.append(f"容量 {mb:.0f}MB（100MB まで）")
        return notes
    if mb > 8: notes.append(f"容量 {mb:.1f}MB（画像は 8MB まで）")
    im, lines = text_lines(path)
    if im is None: return notes + ["画像が開けない"]
    H, W = im.shape[:2]
    if kind in SIZES and (W, H) != SIZES[kind]: notes.append(f"大きさ {W}×{H}（{SIZES[kind][0]}×{SIZES[kind][1]}）")
    if not lines: return notes
    small = [l for l in lines if l[3] < MIN_H.get(kind, 30)]
    if small:
        s = min(small, key=lambda l: l[3]); notes.append(f"小さい文字 {len(small)}行（一番小さい高さ {s[3]}px・y={s[1]}。{MIN_H.get(kind, 30)}px 以上に）")
    low = [l for l in lines if l[4] < 3.0]
    if low: notes.append(f"後ろの色と差が少ない文字 {len(low)}行（比 {min(l[4] for l in low):.1f}。3 以上に）")
    if kind in ("story", "reel"):
        edge = [l for l in lines if l[1] < EDGE["top"] or l[1] + l[3] > H - EDGE["bottom"] or l[0] + l[2] > W - EDGE["right"]]
        if edge: notes.append(f"画面の端に文字 {len(edge)}行（上{EDGE['top']}・下{EDGE['bottom']}・右{EDGE['right']}px は名前や返信の欄で隠れる）")
    return notes


def items(since):
    for f in sorted(glob.glob(os.path.join(ROOT, "content", "instagram", "posts", "*.json"))):
        p = json.load(open(f, encoding="utf-8"))
        if since and p.get("scheduled_at", "")[:10] < since: continue
        for m in p.get("media", []):
            yield "スポーツ", p["id"], p["type"], os.path.join(ROOT, "content", "instagram", "media", m)
    q = os.path.join(ROOT, "content", "account1", "queue.json")
    if os.path.exists(q):
        for p in json.load(open(q, encoding="utf-8")):
            if since and p.get("date", "") < since: continue
            kind = p.get("kind", "story")
            files = p.get("media") or p.get("images") or [p[k] for k in ("video", "image") if p.get(k)]
            for m in files:
                yield "食事・AI", p.get("id"), kind, m if os.path.isabs(m) else os.path.join(ROOT, m)


GATE_FROM = "2027-01-01"  # 案B（12/25 社長）：12/31 までは注意だけ。1/1 から止める（quality_check.py と同じ日）


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--since"); ap.add_argument("--draw")
    ap.add_argument("--gate", action="store_true", help="Merge の関所：1/1 から注意が1枚でもあれば止める")
    a = ap.parse_args()
    if a.draw:
        import cv2
        im, lines = text_lines(a.draw)
        for x, y, w, h, r in lines:
            cv2.rectangle(im, (x, y), (x + w, y + h), (0, 0, 255) if r < 3 else (0, 200, 0), 3)
            cv2.putText(im, f"{h}px {r:.1f}", (x, max(20, y - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "visual_check_draw.jpg"); cv2.imwrite(out, im); print(out, len(lines), "行"); return
    n = bad = 0
    for acc, pid, kind, path in items(a.since):
        n += 1; notes = check_file(path, kind)
        if notes:
            bad += 1; print(f"【注意】{acc} {pid} {os.path.basename(path)}：" + "／".join(notes))
    print(f"見た目チェック：{n}枚・注意 {bad}枚")
    if a.gate and bad:
        import datetime
        if datetime.date.today().isoformat() >= GATE_FROM: print("関所：注意があるので Merge しない"); sys.exit(1)
        print("関所：今は案B（12/31 まで注意だけ）")


if __name__ == "__main__":
    main()
