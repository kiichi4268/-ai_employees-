"""AI社員会議を「ビデオ通話の画面」の動画にする（12/11 社長「実際の動画の内容みたいに行いたい」）。
毎週日曜 21:00 の会議のあとに1本。中身は会議の図解と同じ json（content/meeting/図解_日付.json）。
画面：司会（社長＝マカスポくん）と発言した AI 社員の枠が並び、話している人の枠が光る。下に字幕、声は1人ずつ高さを変えた読み上げ、曲は自作。
見本の画面・ロゴはまねない（うちの色と形で描く）。
使い方: python3 studio/make_meeting_call.py content/meeting/図解_2026-12-10.json  → studio/out/meeting/会議通話_日付.mp4
"""
import json, os, subprocess, sys, tempfile, textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from tools.audio import SR, _write, bgm
from make_1101 import BLACK, BOLD
W, H = 1080, 1920
TEAL, YEL, NAVY, BG, TILE = (24, 160, 178), (255, 236, 30), (20, 42, 92), (14, 20, 34), (34, 44, 66)
PAL = [(24, 160, 178), (229, 72, 77), (224, 184, 0), (28, 111, 209), (110, 190, 90), (240, 140, 60), (150, 110, 210), (60, 170, 150)]
F = lambda p, s: ImageFont.truetype(p, s)
MASCOT = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")


def short(name):
    """「27 数値分析」→ 円の中の文字「27」。Muse 1 → 「M1」。"""
    if name.startswith("Muse"): return "M" + name.split()[-1]
    head = name.split()[0]
    return head if head.isdigit() else name[:2]


def frame(people, speaker, theme, cap, clock, rest):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((W // 2, 70), "マカシェット AI社員会議", font=F(BLACK, 46), fill="white", anchor="mm")
    d.text((W // 2, 125), f"{len(people) + rest}人参加 ・ {clock}", font=F(BOLD, 30), fill=(170, 180, 200), anchor="mm")
    d.rounded_rectangle([40, 165, W - 40, 265], 18, fill=NAVY)
    d.text((W // 2, 215), textwrap.shorten(theme, 30, placeholder="…"), font=F(BOLD, 34), fill=YEL, anchor="mm")
    cols, tw, th, gap, x0, y0 = 3, 320, 250, 20, 40, 290
    tiles = [("社長", "host")] + [(p, "ai") for p in people]
    if rest: tiles.append((f"ほか {rest}人", "rest"))
    for i, (name, kind) in enumerate(tiles[:15]):
        x, y = x0 + (i % cols) * (tw + gap), y0 + (i // cols) * (th + gap)
        on = name == speaker
        d.rounded_rectangle([x, y, x + tw, y + th], 18, fill=TILE, outline=(90, 220, 120) if on else TILE, width=8 if on else 1)
        if kind == "host":
            m = MASCOT.resize((150, 150)); im.paste(m, (x + tw // 2 - 75, y + 22), m); label = "社長（司会）"
        elif kind == "rest":
            d.text((x + tw // 2, y + 100), "…", font=F(BLACK, 80), fill="white", anchor="mm"); label = name
        else:
            c = PAL[sum(map(ord, name)) % len(PAL)]
            d.ellipse([x + tw // 2 - 70, y + 25, x + tw // 2 + 70, y + 165], fill=c)
            d.text((x + tw // 2, y + 95), short(name), font=F(BLACK, 56), fill="white", anchor="mm"); label = name
        d.text((x + 16, y + th - 22), textwrap.shorten(label, 13, placeholder="…"), font=F(BOLD, 26), fill="white", anchor="lm")
        if on: d.text((x + tw - 18, y + 22), "●", font=F(BOLD, 26), fill=(90, 220, 120), anchor="rm")
    # 字幕
    d.rounded_rectangle([40, 1570, W - 40, 1790], 20, fill=(0, 0, 0))
    who, txt = cap
    d.text((70, 1605), who, font=F(BLACK, 32), fill=YEL, anchor="lm")
    for k, ln in enumerate([txt[j:j + 30] for j in range(0, len(txt), 30)][:4]):
        d.text((70, 1650 + k * 36), ln, font=F(BOLD, 30), fill="white", anchor="lm")
    # 下のボタン（自分の形で）
    for k, c in enumerate([(60, 70, 95)] * 5 + [(229, 72, 77)]):
        cx = 140 + k * 160; d.ellipse([cx - 45, 1820, cx + 45, 1910], fill=c)
    return im


def voice(text, idx):
    import pyopenjtalk
    x, sr = pyopenjtalk.tts(text, speed=1.35, half_tone=[0, 2, -2, 3, -1, 1, -3][idx % 7])
    x = x.astype(np.float32) / 32768.0
    return np.interp(np.linspace(0, len(x), int(len(x) * SR / sr), endpoint=False), np.arange(len(x)), x)


def main(path, limit=None):
    m = json.load(open(path, encoding="utf-8"))
    segs = []  # (話す人, 字幕の人, 文, テーマ)
    segs.append(("社長", "社長（司会）", f"{m['date']} の会議を始めます。テーマは{len(m['themes'])}つ。", "開始"))
    for th in m["themes"]:
        for who, txt, kind in th["talk"]:
            segs.append((who, f"{who}【{kind}】", txt, th["title"]))
        land = th.get("landing", "")
        segs.append(("社長", "社長（司会）・33人全員合意", land.replace("【着地】", "着地。"), th["title"]))
    segs.append(("社長", "社長（司会）", "全員同じ気持ちになりました。今日はここまで。", "終わり"))
    if limit: segs = segs[:limit]
    people = []
    for s in segs:
        if s[0] != "社長" and s[0] not in people: people.append(s[0])
    rest = max(0, 33 + 3 - len(people))
    os.makedirs("studio/out/meeting", exist_ok=True)
    out = f"studio/out/meeting/会議通話_{m['date']}.mp4"
    with tempfile.TemporaryDirectory() as t:
        clips, lst, t0 = [], open(f"{t}/l.txt", "w"), 0.0
        for i, (who, label, txt, theme) in enumerate(segs):
            a = voice(txt, people.index(who) + 1 if who in people else 0)
            dur = len(a) / SR + 0.5
            clock = f"{int(t0 // 60):02d}:{int(t0 % 60):02d}"
            frame(people, who, theme, (label, txt), clock, rest).save(f"{t}/{i:03d}.png")
            lst.write(f"file '{t}/{i:03d}.png'\nduration {dur:.2f}\n")
            clips.append((t0, a)); t0 += dur
        lst.write(f"file '{t}/{len(segs) - 1:03d}.png'\n"); lst.close()
        v = np.zeros(int((t0 + 0.5) * SR), dtype=np.float32)
        for s, a in clips: v[int(s * SR):int(s * SR) + len(a)] += a
        v = v / (np.abs(v).max() or 1) * 0.9
        mus = bgm(len(v) / SR, mood="lofi", seed=12)
        if isinstance(mus, tuple): mus = mus[0]
        mix = v + np.asarray(mus[:len(v)], dtype=np.float32) * 0.12
        _write(f"{t}/a.wav", mix)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{t}/l.txt", "-i", f"{t}/a.wav",
                        "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-c:a", "aac", "-shortest", out], check=True)
    print(out, f"{t0:.0f}秒", f"{len(segs)}発言")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None)
