"""AI社員会議の図解（毎晩・11/28 加藤さん「会議の内容を図解で。毎回お願いね」）
使い方: python3 studio/make_meeting_zu.py content/meeting/図解_2026-11-28.json → studio/out/meeting/会議_図解_日付.png"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_1101 import BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, D

W, H = 1080, 2600
CREAM, GRAY, RED, GREEN = (255, 250, 238), (90, 100, 120), (226, 60, 60), (6, 170, 85)

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > maxw and ch not in "、。」）・ー": lines.append(cur); cur = ch
        else: cur += ch
    return lines + [cur] if cur else lines

def box(d, xy, fill, outline=NAVY, r=26, w=5): d.rounded_rectangle(xy, r, fill=fill, outline=outline, width=w)

def text_block(d, x, y, text, font, fill, maxw, gap=8):
    for ln in wrap(d, text, font, maxw):
        d.text((x, y), ln, font=font, fill=fill); y += font.size + gap
    return y

def render(m, out):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    mascot = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA").resize((150, 150))
    # 見出し
    d.rectangle((0, 0, W, 150), fill=NAVY)
    d.text((40, 28), f"AI社員会議 {m['date']}", font=F(BLACK, 54), fill=WHITE)
    d.text((40, 96), "毎晩23:55・明日の改善を1つ決める", font=F(BOLD, 30), fill=YEL)
    im.paste(mascot, (W - 170, 2), mascot)
    # 課題
    y = 180
    il = wrap(d, m["issue"], F(BLACK, 38), W - 160); ih = 90 + len(il) * 48
    box(d, (40, y, W - 40, y + ih), (255, 236, 236), RED)
    d.text((70, y + 18), "今夜の課題", font=F(BLACK, 32), fill=RED)
    text_block(d, 70, y + 66, m["issue"], F(BLACK, 38), NAVY, W - 160)
    # ファネル（どこで止まっているか）
    y += ih + 30
    steps = m["funnel"]; n = len(steps); bw = (W - 80 - 20 * (n - 1)) // n
    for i, (name, val, bad) in enumerate(steps):
        x = 40 + i * (bw + 20)
        box(d, (x, y, x + bw, y + 130), RED if bad else WHITE, RED if bad else NAVY)
        c = WHITE if bad else NAVY
        d.text((x + bw / 2, y + 38), name, font=F(BOLD, 28), fill=c, anchor="mm")
        d.text((x + bw / 2, y + 90), val, font=F(BLACK, 40), fill=c, anchor="mm")
        if i < n - 1: d.polygon([(x + bw + 2, y + 55), (x + bw + 18, y + 65), (x + bw + 2, y + 75)], fill=NAVY)
    # 発言の流れ
    y += 170
    d.text((40, y), "話し合いの流れ", font=F(BLACK, 36), fill=NAVY); y += 56
    for i, (who, say) in enumerate(m["talk"]):
        f = F(BOLD, 30); lines = wrap(d, say, f, W - 400)
        h = max(90, 30 + len(lines) * 40)
        box(d, (40, y, 280, y + h), TEAL, TEAL, r=20, w=0)
        d.text((160, y + h / 2), who, font=F(BLACK, 28), fill=WHITE, anchor="mm")
        box(d, (300, y, W - 40, y + h), WHITE, NAVY, r=20, w=3)
        yy = y + (h - len(lines) * 40) / 2
        for ln in lines: d.text((325, yy), ln, font=f, fill=NAVY); yy += 40
        y += h + 14
        if i < len(m["talk"]) - 1: d.polygon([(150, y - 12), (170, y - 12), (160, y)], fill=TEAL)
    # 決定
    y += 10
    fdec = F(BLACK, 38); dl = wrap(d, m["decision"], fdec, W - 160)
    hh = 80 + len(dl) * 50
    box(d, (40, y, W - 40, y + hh), YEL, NAVY, w=6)
    d.text((70, y + 18), "30 監督の決定（明日やること）", font=F(BLACK, 30), fill=RED)
    yy = y + 62
    for ln in dl: d.text((70, yy), ln, font=fdec, fill=NAVY); yy += 50
    y += hh + 20
    # 確かめ方・答え合わせ
    half = (W - 100) // 2
    for k, (title, body, col) in enumerate([("確かめ方", m["check"], GREEN), ("前の晩の答え合わせ", m["review"], GRAY)]):
        x = 40 + k * (half + 20)
        lines = wrap(d, body, F(BOLD, 28), half - 50)
        box(d, (x, y, x + half, y + 70 + len(lines) * 38), WHITE, col)
        d.text((x + 24, y + 16), title, font=F(BLACK, 30), fill=col)
        yy = y + 60
        for ln in lines: d.text((x + 24, yy), ln, font=F(BOLD, 28), fill=NAVY); yy += 38
        bottom = max(locals().get("bottom", 0), y + 70 + len(lines) * 38)
    im = im.crop((0, 0, W, bottom + 40))
    os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out); return out

if __name__ == "__main__":
    src = sys.argv[1]; m = json.load(open(src, encoding="utf-8"))
    print(render(m, os.path.join(D, "out", "meeting", f"会議_図解_{m['date']}.png")))
