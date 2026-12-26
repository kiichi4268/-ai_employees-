"""報告を1枚の画像にする（12/26 社長「それで助かる。修正が必要であれば伝えるね」）。

  python3 tools/report_card.py card.json out.png
card.json：{"title": "...", "results": ["...", ...], "look": "見る物1つ", "question": "答えてほしい1つ", "options": ["A ...", "B ..."]}
1080×1350（スマホで1画面）。字は日本語（Noto Sans CJK）、色はマカシェットの色。答えてほしい所は黄色の枠で目立たせる。
"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEAL, YEL, NAVY, WHITE, GRAY = (24, 160, 178), (255, 236, 30), (20, 42, 92), (255, 255, 255), (235, 242, 245)
W, H, PAD = 1080, 1350, 64


def font(w, size):
    for p in [os.path.join(ROOT, f"studio/fonts/NotoSansCJK-{w}.ttc"), f"/usr/share/fonts/opentype/noto/NotoSansCJK-{w}.ttc"]:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def wrap(d, text, f, width):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=f) > width: lines.append(cur); cur = ch
        else: cur += ch
    return lines + ([cur] if cur else [])


def make(card, out):
    im = Image.new("RGB", (W, H), GRAY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 170], fill=NAVY)
    d.text((PAD, 50), card.get("title", "報告"), font=font("Black", 58), fill=WHITE)
    y = 210
    def section(label, color):
        nonlocal y
        d.rounded_rectangle([PAD, y, PAD + 150, y + 52], radius=26, fill=color)
        d.text((PAD + 75, y + 26), label, font=font("Bold", 30), fill=WHITE if color != YEL else NAVY, anchor="mm")
        y += 72
    fb = font("Medium", 36)
    section("結果", TEAL)
    for r in card.get("results", [])[:5]:
        for i, ln in enumerate(wrap(d, r, fb, W - PAD * 2 - 40)):
            if i == 0: d.ellipse([PAD + 4, y + 16, PAD + 20, y + 32], fill=TEAL)
            d.text((PAD + 40, y), ln, font=fb, fill=NAVY); y += 50
        y += 10
    if card.get("look"):
        y += 10; section("見る物", TEAL)
        for ln in wrap(d, card["look"], fb, W - PAD * 2 - 40): d.text((PAD + 40, y), ln, font=fb, fill=NAVY); y += 50
    if card.get("question"):
        y += 30; top = y
        fq = font("Bold", 40)
        qs = wrap(d, card["question"], fq, W - PAD * 2 - 80)
        opts = [ln for o in card.get("options", []) for ln in wrap(d, o, fb, W - PAD * 2 - 100)]
        h = 100 + len(qs) * 56 + len(opts) * 52
        d.rounded_rectangle([PAD, top, W - PAD, top + h], radius=28, fill=WHITE, outline=YEL, width=10)
        d.rounded_rectangle([PAD + 30, top - 26, PAD + 330, top + 26], radius=26, fill=YEL)
        d.text((PAD + 180, top), "答えてほしい1つ", font=font("Black", 30), fill=NAVY, anchor="mm")
        y = top + 50
        for ln in qs: d.text((PAD + 40, y), ln, font=fq, fill=NAVY); y += 56
        y += 10
        for ln in opts: d.text((PAD + 60, y), ln, font=fb, fill=TEAL); y += 52
    d.text((W - PAD, H - 40), "マカシェット・Claude Code", font=font("Medium", 24), fill=(120, 130, 150), anchor="rs")
    im.save(out); print("作った：" + out)


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    make(json.load(open(sys.argv[1], encoding="utf-8")), sys.argv[2])
