"""1月カレンダー（2027・12/4 社長）：12月版を元に。元の説明：11月カレンダー画像を元に日程を差し替え（12/29 港区スポーツセンター・12/30 麻布運動場は 11/13・11/14 加藤さん確定）"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from make_1101 import brush, D

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cal", "cal11_original.png")
OUT = os.path.join(D, "out", "jan"); os.makedirs(OUT, exist_ok=True)
BLK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "NotoSansCJK-Black.ttc")
BLD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "NotoSansCJK-Bold.ttc")
MED = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "NotoSansCJK-Medium.ttc")
def F(p, s): return ImageFont.truetype(p, s)
INK = (22, 28, 36)
GREEN, ORANGE, BLUE = (17, 151, 65), (245, 95, 9), (21, 101, 192)
GRAY = (150, 160, 165)

im = Image.open(SRC).convert("RGBA")
d = ImageDraw.Draw(im)

def pin(x, y, col, s=22):
    d.ellipse((x, y, x + s, y + s), fill=col)
    d.polygon([(x + 3, y + s * .62), (x + s - 3, y + s * .62), (x + s / 2, y + s * 1.25)], fill=col)
    d.ellipse((x + s * .32, y + s * .3, x + s * .68, y + s * .66), fill="white")

def date_pill(x, y, date, wd, col, h=40):
    a = F(BLK, 27); b = F(BLD, 18)
    wa = d.textlength(date, font=a); wb = d.textlength(f"({wd})", font=b)
    w = wa + wb + 34
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=col)
    d.text((x + 17, y + h / 2), date, font=a, fill="white", anchor="lm")
    d.text((x + 17 + wa + 1, y + h / 2 + 2), f"({wd})", font=b, fill="white", anchor="lm")
    return x + w

def kari(x, y, txt="仮・調整中"):
    f = F(BLK, 15); w = d.textlength(txt, font=f) + 16
    d.rounded_rectangle((x, y, x + w, y + 26), 8, fill=(226, 60, 60))
    d.text((x + 8, y + 13), txt, font=f, fill="white", anchor="lm")
    return x + w

def dotted(x0, x1, y, col):
    for x in range(x0, x1, 8): d.line((x, y, x + 3, y), fill=col, width=2)

# ---------- title 11月 -> 12月 ----------
br = brush(270, 175, (2, 130, 228, 255), seed=21, rough=16)
im.alpha_composite(br, (-5, 55)); d = ImageDraw.Draw(im)
t = Image.new("RGBA", (330, 220), (0, 0, 0, 0)); td = ImageDraw.Draw(t)
td.text((60, 10), "1", font=F(BLK, 150), fill=(252, 238, 80), stroke_width=7, stroke_fill=(15, 45, 110))
td.text((150, 62), "月", font=F(BLK, 98), fill=(252, 238, 80), stroke_width=6, stroke_fill=(15, 45, 110))
t = t.transform(t.size, Image.AFFINE, (1, 0.18, -30, 0, 1, 0), Image.BICUBIC).rotate(4, expand=False, resample=Image.BICUBIC)
im.alpha_composite(t, (18, 40)); d = ImageDraw.Draw(im)

# ---------- badminton column (6 rows) ----------
d.rectangle((24, 582, 344, 1098), fill=(241, 250, 236))
bad = [("1/6", "水", "18:00-21:00", "代々木の杜"),
       ("1/9", "土", "18:00-21:00", "雑司が谷体育館"),
       ("1/15", "金", "13:00-15:00", "代々木の杜"),
       ("1/20", "水", "18:00-21:00", "代々木の杜"),
       ("1/28", "木", "18:00-21:00", "まもり山テラス")]
y = 600
for i, (dt, wd, tm, vn) in enumerate(bad):
    xe = date_pill(34, y, dt, wd, GREEN)
    d.text((xe + 12, y + 20), tm, font=F(MED, 21), fill=INK, anchor="lm")
    pin(156, y + 48, GREEN, 20)
    fv = F(BLD, 20)
    while d.textlength(vn, font=fv) > 152: fv = F(BLD, fv.size - 1)
    d.text((184, y + 58), vn, font=fv, fill=INK, anchor="lm")
    if i < len(bad) - 1: dotted(40, 330, y + 92, (140, 205, 120))
    y += 101

# ---------- volleyball column ----------
d.rectangle((364, 588, 662, 968), fill=(254, 247, 234))
y = 600
date_pill(378, y, "1/10", "日", ORANGE)
d.text((432, y + 66), "16:15-18:15", font=F(MED, 21), fill=INK, anchor="lm")
pin(404, y + 88, ORANGE, 21)
d.text((432, y + 99), "中野区中部", font=F(BLD, 19), fill=INK, anchor="lm")
d.text((432, y + 124), "コミュニティプラザ", font=F(BLD, 19), fill=INK, anchor="lm")
dotted(378, 650, y + 152, (245, 180, 120))
# fee card
d.rounded_rectangle((380, 770, 646, 950), 18, fill="white", outline=ORANGE, width=3)
d.text((513, 806), "参加費", font=F(BLK, 28), fill=ORANGE, anchor="mm")
d.text((513, 856), "1,500円", font=F(BLK, 44), fill=INK, anchor="mm")
d.text((513, 906), "申込は公式LINEから", font=F(BLD, 20), fill=INK, anchor="mm")  # 12/14 社長：1月は内訳・当日払いを書かない

# ---------- table tennis column ----------
d.rectangle((692, 596, 1000, 1024), fill=(237, 248, 253))
tt = [("1/9", "土", "12:20-15:20", "卓球＠大久保プラザ"),
      ("1/16", "土", "12:20-15:20", "卓球＠大久保プラザ")]
y = 606
for i, (dt, wd, tm, vn) in enumerate(tt):
    xe = date_pill(700, y, dt, wd, BLUE)
    d.text((xe + 10, y + 20), tm, font=F(MED, 20), fill=INK, anchor="lm")
    d.ellipse((706, y + 52, 728, y + 74), fill=BLUE); d.line((717, y + 72, 714, y + 86), fill=BLUE, width=5)
    d.text((740, y + 66), vn, font=F(BLD, 19), fill=INK, anchor="lm")
    if i < len(tt) - 1: dotted(706, 990, y + 98, (130, 190, 230))
    y += 104

# header: 1月は野球なし → 「卓球」だけに
for yy in range(300, 373):
    t_ = (yy - 300) / 72
    d.line((762, yy, 1000, yy), fill=(0, int(113 + 34 * t_), int(199 + 31 * t_)))
d.text((880, 338), "卓球", font=F(BLK, 42), fill="white", anchor="mm", stroke_width=3, stroke_fill=(10, 60, 130))
# 1月のまとめカード
d.rounded_rectangle((706, 830, 988, 1004), 18, fill="white", outline=BLUE, width=3)
d.text((847, 866), "1月は全11回！", font=F(BLK, 32), fill=BLUE, anchor="mm")
d.text((847, 908), "バド5・卓球2・バレー1", font=F(BLD, 20), fill=INK, anchor="mm")
d.text((847, 936), "野球 1/10・1/24", font=F(BLD, 20), fill=INK, anchor="mm"); d.text((847, 958), "フットサル 1/24", font=F(BLD, 18), fill=INK, anchor="mm")  # 12/11 追加分
d.text((847, 984), "日程はまだ増えます！", font=F(BLD, 18), fill=ORANGE, anchor="mm")

# ---------- how-to box ----------
boxes = [(284, 444, ["プロフィールの", "リンクから", "公式LINEを追加"]),
         (463, 589, ["イベント", "カレンダーから", "予約・フォーム入力"]),
         (608, 734, ["受付で名前を", "伝えて支払う！"])]  # 12/14 社長：参加受付証は廃止
for i, (x0, x1, lines) in enumerate(boxes):
    y1 = 1270 if i == 2 else 1318
    d.rectangle((x0 + 4, 1227, x1 - 4, y1), fill=(232, 244, 252))
    cy = 1246 if i < 2 else 1240
    for j, l in enumerate(lines):
        f = F(BLD, 17)
        while d.textlength(l, font=f) > (x1 - x0 - 12): f = F(BLD, f.size - 1)
        d.text(((x0 + x1) / 2, cy + j * 24), l, font=f, fill=INK, anchor="mm")

im = im.convert("RGB")
p1 = os.path.join(OUT, "1月カレンダー_1024x1536.png"); im.save(p1)
# 1080x1350 (fit with blurred fill)
bgimg = im.resize((1080, 1620)).crop((0, 135, 1080, 1485)).filter(ImageFilter.GaussianBlur(18))
fg = im.resize((900, 1350), Image.LANCZOS)
c = bgimg.copy(); c.paste(fg, (90, 0)); c.save(os.path.join(OUT, "1月カレンダー_1080x1350.png"))
print(p1)
