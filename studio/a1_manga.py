"""アカウント1（AI）の漫画ストーリー（12/28 社長「AI系を漫画系にすることで次の楽しみを感じさせる」）。
1話＝ストーリー3枚（1枚に2コマ）。3枚目の最後に「つづく／次回◯◯」と公式LINE。
人（社長）は後ろ姿だけで顔は描かない。AI 社員はロボット（人ではない）。9:16・上 0〜220px に字を置かない。"""
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
BLK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc"); BLD = os.path.join(D, "fonts", "NotoSansCJK-Bold.ttc")
W, H = 1080, 1920
NAVY, TEAL, YEL, WHITE, INK, PAPER = (20, 42, 92), (24, 160, 178), (255, 236, 30), (255, 255, 255), (24, 24, 28), (250, 247, 238)
TOP, BOT = 250, 1640          # コマを置く範囲（上は安全な所をあける）
GAP = 34


def f(path, size): return ImageFont.truetype(path, size)


def wrap(text, font, maxw, d):
    out = []
    for para in text.split("\n"):
        line = ""
        for ch in para:
            if d.textlength(line + ch, font=font) > maxw and line:
                out.append(line); line = ch
            else:
                line += ch
        out.append(line)
    return out


def boss(d, x, y, s=1.0):
    """社長＝後ろ姿（頭と肩だけ・顔なし）"""
    r = int(70 * s)
    d.rounded_rectangle([x - int(130 * s), y + int(40 * s), x + int(130 * s), y + int(260 * s)], radius=int(90 * s), fill=NAVY)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(46, 36, 30))  # 髪（後ろから）
    d.ellipse([x - int(78 * s), y - int(8 * s), x - int(58 * s), y + int(26 * s)], fill=(232, 196, 160))  # 耳だけ
    d.ellipse([x + int(58 * s), y - int(8 * s), x + int(78 * s), y + int(26 * s)], fill=(232, 196, 160))


def robot(d, x, y, s=1.0, mood="ok"):
    """AI 社員＝ロボット"""
    d.line([x, y - int(110 * s), x, y - int(80 * s)], fill=INK, width=int(8 * s))
    d.ellipse([x - int(16 * s), y - int(132 * s), x + int(16 * s), y - int(100 * s)], fill=YEL, outline=INK, width=int(5 * s))
    d.rounded_rectangle([x - int(95 * s), y - int(80 * s), x + int(95 * s), y + int(70 * s)], radius=int(34 * s), fill=TEAL, outline=INK, width=int(7 * s))
    d.rounded_rectangle([x - int(70 * s), y - int(50 * s), x + int(70 * s), y + int(40 * s)], radius=int(22 * s), fill=(220, 248, 250))
    if mood == "oops":   # あせり：目が ×
        for ex in (x - int(32 * s), x + int(32 * s)):
            d.line([ex - 12 * s, y - 22 * s, ex + 12 * s, y + 2 * s], fill=INK, width=int(7 * s))
            d.line([ex - 12 * s, y + 2 * s, ex + 12 * s, y - 22 * s], fill=INK, width=int(7 * s))
        d.ellipse([x + int(80 * s), y - int(70 * s), x + int(100 * s), y - int(40 * s)], fill=(120, 190, 255))  # 汗
    else:
        for ex in (x - int(32 * s), x + int(32 * s)):
            d.ellipse([ex - int(13 * s), y - int(24 * s), ex + int(13 * s), y + int(2 * s)], fill=INK)
        if mood == "happy":
            d.arc([x - int(30 * s), y - int(10 * s), x + int(30 * s), y + int(28 * s)], 20, 160, fill=INK, width=int(6 * s))
    d.rounded_rectangle([x - int(80 * s), y + int(80 * s), x + int(80 * s), y + int(240 * s)], radius=int(40 * s), fill=TEAL, outline=INK, width=int(7 * s))


def bubble(im, d, text, cx, cy, maxw, tail, size=50, shout=False, narr=False):
    font = f(BLK, size)
    rows = wrap(text, font, maxw, d); lh = int(size * 1.3)
    tw = max(d.textlength(r, font=font) for r in rows); th = lh * len(rows)
    pad = 34; x0, y0 = int(cx - tw / 2 - pad), int(cy - th / 2 - pad); x1, y1 = int(cx + tw / 2 + pad), int(cy + th / 2 + pad)
    if narr:   # ナレーション＝四角
        d.rectangle([x0, y0, x1, y1], fill=YEL, outline=INK, width=6)
    else:
        if tail:
            tx, ty = tail
            d.polygon([(cx - 30, y1 - 8 if ty > cy else y0 + 8), (cx + 30, y1 - 8 if ty > cy else y0 + 8), (tx, ty)], fill=WHITE, outline=INK)
        d.rounded_rectangle([x0, y0, x1, y1], radius=60 if not shout else 18, fill=WHITE, outline=INK, width=7)
        if tail:
            tx, ty = tail
            d.polygon([(cx - 24, y1 - 10 if ty > cy else y0 + 10), (cx + 24, y1 - 10 if ty > cy else y0 + 10), (tx, ty)], fill=WHITE)
    for i, r in enumerate(rows):
        d.text((cx - d.textlength(r, font=font) / 2, y0 + pad + i * lh), r, font=font, fill=INK)


def panel(im, box, p):
    """1コマ。コマの中だけに描く（はみ出さない）。p = dict(who, say=[(誰, 文)], mood, fx)"""
    import math
    x0, y0, x1, y1 = box; pw, ph = x1 - x0, y1 - y0
    c = Image.new("RGBA", (pw, ph), PAPER + (255,)); d = ImageDraw.Draw(c)
    if p.get("fx"):   # 集中線
        cx, cy = pw // 2, ph // 2 + 60
        for a in range(0, 360, 8):
            d.line([cx + 150 * math.cos(math.radians(a)), cy + 150 * math.sin(math.radians(a)),
                    cx + 900 * math.cos(math.radians(a)), cy + 900 * math.sin(math.radians(a))], fill=(222, 218, 204), width=4)
    who = p.get("who", "both"); s = 0.78; base = ph + 30
    bx, rx = (pw // 2, pw // 2) if who != "both" else (int(pw * 0.27), int(pw * 0.73))
    if who in ("boss", "both"): boss(d, bx, base - int(250 * s), s)
    if who in ("ai", "both"): robot(d, rx, base - int(240 * s), s, p.get("mood", "ok"))
    says = p.get("say", []); people = [x for x in says if x[0] != "narr"]
    for sp, tx in says:
        if sp == "narr":
            bubble(c, d, tx, pw // 2, 70 if people else ph // 2 - 120, pw - 120, None, size=42, narr=True)
    n = len(people)
    for i, (sp, tx) in enumerate(people):
        hx = bx if sp == "boss" else rx
        cx = hx if n > 1 else pw // 2
        if n > 1: cx = int(pw * (0.27 if sp == "boss" else 0.73))
        cy = 120 if not any(x[0] == "narr" for x in says) else 210
        bubble(c, d, tx, cx, cy, pw // 2 - 110 if n > 1 else pw - 220, (hx, base - int(330 * s)), size=44, shout=p.get("fx", False))
    d.rectangle([0, 0, pw - 1, ph - 1], outline=INK, width=10)
    im.alpha_composite(c, (x0, y0))


def page(ep, title, panels, k, foot=None, nxt=None):
    """1枚＝見出し＋2コマ（＋3枚目は つづく）"""
    im = Image.new("RGBA", (W, H), NAVY + (255,)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(20 - 10 * t), int(42 - 20 * t), int(92 - 40 * t)))
    tag = f"AI社員の毎日　第{ep}話"
    ft = f(BLK, 44); tw = d.textlength(tag, font=ft)
    d.rounded_rectangle([(W - tw) / 2 - 30, 236, (W + tw) / 2 + 30, 306], radius=35, fill=YEL); d.text(((W - tw) / 2, 242), tag, font=ft, fill=NAVY)
    fb = f(BLK, 64); tw = d.textlength(title, font=fb); d.text(((W - tw) / 2, 320), title, font=fb, fill=WHITE)
    top = 430; bot = 1500 if nxt else 1640
    h = (bot - top - GAP) // 2
    for i, p in enumerate(panels):
        panel(im, (60, top + i * (h + GAP), W - 60, top + i * (h + GAP) + h), p)
    d = ImageDraw.Draw(im)
    pg = f"{k + 1}/3"; d.text((W - 60 - d.textlength(pg, font=f(BLD, 36)), 1840), pg, font=f(BLD, 36), fill=(200, 210, 230))
    d.text((60, 1840), "@kkbirthday0129", font=f(BLD, 32), fill=(200, 210, 230))
    if nxt:
        fz = f(BLK, 58); s = "つづく"; d.text((W - 60 - d.textlength(s, font=fz), 1515), s, font=fz, fill=YEL)
        fn = f(BLD, 42); s = f"次回「{nxt}」"; d.text((60, 1530), s, font=fn, fill=WHITE)
        s = "公式LINEはプロフィールのリンクから"; fl = f(BLD, 36)
        d.text(((W - d.textlength(s, font=fl)) / 2, 1640), s, font=fl, fill=(230, 236, 246))
    return im.convert("RGB")


def episode(ep, title, panels6, nxt):
    """6コマ → 3枚"""
    return [page(ep, title, panels6[i * 2:i * 2 + 2], i, nxt=nxt if i == 2 else None) for i in range(3)]


if __name__ == "__main__":
    import sys
    from a1_episodes import EPISODES
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, "out", "manga")
    os.makedirs(out, exist_ok=True)
    for e in EPISODES:
        for i, im in enumerate(episode(*e)):
            im.save(os.path.join(out, f"ep{e[0]}_{i + 1}.jpg"), quality=90)
    print("ok", out)
