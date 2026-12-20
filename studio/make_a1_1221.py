"""アカウント1（食事・AI）12/21：Instagram・Facebook 自動投稿の本番試し用の画像2枚（顔なし・文字だけ）。
① 12/21 9:00 今週のカレー会3回 ② 12/22 18:00 明日 12/23(水) お昼のカレー会。
31 逆張り：料理写真を並べず「行く日を1つ選ぶだけ」にした。"""
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
BLK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc"); BLD = os.path.join(D, "fonts", "NotoSansCJK-Bold.ttc")
NAVY, TEAL, YEL, WHITE = (20, 42, 92), (24, 160, 178), (255, 236, 30), (255, 255, 255)
OUT = os.path.join(D, "..", "content", "account1", "2026-12-21"); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350


def F(p, s): return ImageFont.truetype(p, s)


def ct(d, y, t, f, fill):
    w = d.textbbox((0, 0), t, font=f)[2]; d.text(((W - w) // 2, y), t, font=f, fill=fill)


def base():
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im); d.rectangle([0, 0, W, 14], fill=TEAL); return im, d


def foot(d):
    ct(d, 1170, "BAR Macachette（新宿区百人町2-10-9）", F(BLD, 36), WHITE)
    ct(d, 1240, "ご予約・お問い合わせは公式LINEへ", F(BLD, 34), YEL)


def week():
    im, d = base()
    ct(d, 110, "今週のカレー会は3回", F(BLD, 58), WHITE)
    d.rounded_rectangle([110, 210, 970, 360], 28, fill=YEL)
    ct(d, 228, "行く日を1つ選ぶだけ", F(BLK, 80), NAVY)
    rows = [("昼", "12/23(水)", "12:30-14:00", "合計2,500円"), ("夜", "12/24(木)", "20:00-22:00", "合計4,000円"),
            ("昼", "12/27(日)", "12:30-14:00", "合計2,500円")]
    y = 430
    for a, day, tm, fee in rows:
        d.rounded_rectangle([90, y, 990, y + 200], 24, fill=WHITE)
        d.ellipse([120, y + 55, 210, y + 145], fill=TEAL)
        w = d.textbbox((0, 0), a, font=F(BLK, 44))[2]; d.text((165 - w // 2, y + 68), a, font=F(BLK, 44), fill=WHITE)
        d.text((240, y + 30), day, font=F(BLK, 56), fill=NAVY)
        d.text((240, y + 115), f"{tm}　{fee}", font=F(BLD, 40), fill=NAVY)
        y += 230
    foot(d)
    p = os.path.join(OUT, "a1_1221_week.jpg"); im.save(p, quality=92); return p


def tomorrow():
    im, d = base()
    ct(d, 130, "明日のお昼、", F(BLD, 62), WHITE)
    ct(d, 220, "予定はありますか？", F(BLD, 62), WHITE)
    d.rounded_rectangle([110, 340, 970, 500], 28, fill=YEL)
    ct(d, 358, "昼カレー会", F(BLK, 100), NAVY)
    d.rounded_rectangle([90, 580, 990, 1020], 24, fill=WHITE)
    ct(d, 630, "12/23(水)", F(BLK, 96), NAVY)
    ct(d, 780, "12:30-14:00", F(BLK, 72), TEAL)
    ct(d, 900, "合計2,500円", F(BLD, 52), NAVY)
    foot(d)
    p = os.path.join(OUT, "a1_1222_tomorrow.jpg"); im.save(p, quality=92); return p


if __name__ == "__main__":
    print(week()); print(tomorrow())
