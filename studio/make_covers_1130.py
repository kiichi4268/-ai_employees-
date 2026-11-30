"""リールの表紙（11/30 加藤さん「本でいうと表紙」＝グリッドに残る1枚）。
11月総集編：11/29 巣鴨の写真（全体ぼかし）＋大きな言葉＋マカスポくん。12月スケジュール：加藤さんの画像を真ん中に。
グリッドは 4:5 で切られるので、大事な文字は上下 285px の内側に置く。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
BLACK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc"); BOLD = os.path.join(D, "fonts", "NotoSansCJK-Bold.ttc")
YEL, NAVY, TEAL, RED = (255, 236, 30), (20, 42, 92), (24, 160, 178), (226, 60, 60)
OUT = os.path.join(D, "out", "covers"); os.makedirs(OUT, exist_ok=True)
F = lambda p, s: ImageFont.truetype(p, s)

def cover_fill(im):
    r = max(W / im.width, H / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2; return im.crop((x, y, x + W, y + H))

def text_c(d, y, s, f, fill, stroke=0, sf=None):
    d.text((W / 2, y), s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)

def nov():
    ph = ImageOps.exif_transpose(Image.open(os.path.join(D, "photos", "b1129_200357.jpg"))).convert("RGB")
    bg = cover_fill(ph).filter(ImageFilter.GaussianBlur(14))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (10, 22, 52)), 0.45).convert("RGBA"); d = ImageDraw.Draw(bg)
    d.rounded_rectangle((300, 330, 780, 410), 40, fill=RED); text_c(d, 370, "社会人スポーツ", F(BLACK, 46), "white")
    text_c(d, 520, "11月の", F(BLACK, 130), "white", 10, NAVY)
    text_c(d, 690, "全12回", F(BLACK, 230), YEL, 14, NAVY)
    text_c(d, 870, "まとめ", F(BLACK, 130), "white", 10, NAVY)
    d.rounded_rectangle((90, 990, 990, 1110), 30, fill="white"); text_c(d, 1050, "1人参加って、実際どう？", F(BLACK, 62), NAVY)
    m = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA").resize((470, 470), Image.LANCZOS)
    bg.alpha_composite(m, (W - 520, 1150))
    for i, s in enumerate(["バド 6回", "バレー 3回", "卓球 2回", "野球 1回"]):
        d.rounded_rectangle((80, 1180 + i * 100, 520, 1260 + i * 100), 40, fill=TEAL); d.text((300, 1220 + i * 100), s, font=F(BLACK, 46), fill="white", anchor="mm")
    p = os.path.join(OUT, "nov_cover.jpg"); bg.convert("RGB").save(p, quality=93); return p

def dec():
    im = Image.open(os.path.join(D, "photos", "dec_cover_kato.webp")).convert("RGB")
    bg = cover_fill(im).filter(ImageFilter.GaussianBlur(24)).convert("RGBA")
    fg = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    bg.paste(fg, (0, (H - fg.height) // 2))
    p = os.path.join(OUT, "dec_cover.jpg"); bg.convert("RGB").save(p, quality=93); return p

if __name__ == "__main__":
    print(nov(), dec())
