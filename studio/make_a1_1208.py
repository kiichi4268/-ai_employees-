"""アカウント1（食事・AI）12/8：AI の話 1本を 画像（Instagram）と縦動画（TikTok・YouTube）に。
顔なし・文字だけ。31 逆張り：「AI で楽になった」ではなく「確かめる時間が増えた」。"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, "tools"))
BLK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc"); BLD = os.path.join(D, "fonts", "NotoSansCJK-Bold.ttc")
NAVY, TEAL, YEL, WHITE = (20, 42, 92), (24, 160, 178), (255, 236, 30), (255, 255, 255)
OUT = os.path.join(D, "..", "content", "account1", "2026-12-08"); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(D, "out", "a1_1208"); os.makedirs(TMP, exist_ok=True)

def F(p, s): return ImageFont.truetype(p, s)
def ctext(d, y, t, f, fill, W):
    w = d.textbbox((0, 0), t, font=f)[2]; d.text(((W - w) // 2, y), t, font=f, fill=fill)

def post_image():
    W, H = 1080, 1350
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 14], fill=TEAL)
    ctext(d, 110, "AI に投稿を任せたら、", F(BLD, 58), WHITE, W)
    ctext(d, 200, "増えたのは", F(BLD, 58), WHITE, W)
    d.rounded_rectangle([110, 300, 970, 450], 28, fill=YEL)
    ctext(d, 318, "確かめる時間", F(BLK, 100), NAVY, W)
    ctext(d, 485, "スポーツイベントの Instagram を、毎日15本ほど回している話", F(BLD, 32), (200, 220, 240), W)
    rows = [("AI", "文と画像の候補を出す"), ("人", "顔が写っていないか・日時・値段を確かめる"), ("予約", "決めた時刻に自動で出る")]
    y = 590
    for i, (a, b) in enumerate(rows):
        d.rounded_rectangle([90, y, 990, y + 150], 24, fill=WHITE)
        d.ellipse([120, y + 30, 210, y + 120], fill=TEAL); ctext_x = 165
        w = d.textbbox((0, 0), a, font=F(BLK, 34 if len(a) > 1 else 44))[2]
        d.text((ctext_x - w // 2, y + 50 if len(a) > 1 else y + 44), a, font=F(BLK, 34 if len(a) > 1 else 44), fill=WHITE)
        f = F(BLD, 40 if len(b) <= 14 else 34)
        d.text((240, y + 50), b, font=f, fill=NAVY)
        y += 180
    ctext(d, 1150, "速くなった分を、人の確認に回す。", F(BLK, 48), YEL, W)
    ctext(d, 1240, "やり方はプロフィールから", F(BLD, 34), WHITE, W)
    p = os.path.join(OUT, "a1_1208_instagram.jpg"); im.save(p, quality=92); return p

CARDS = [  # (見出し, 小さい文, 秒)
    (["AI に投稿を", "任せたら"], "", 3.0),
    (["増えたのは", "確かめる時間"], "", 3.2),
    (["AI", "文と画像の候補"], "人：顔・日時・値段を確かめる", 4.2),
    (["毎日15本ほど", "決めた時刻に自動で"], "スポーツイベントの Instagram", 4.2),
    (["速くなった分を", "人の確認に回す"], "やり方はプロフィールから", 4.0),
]
VOICE = ["AIに投稿を任せたら、", "増えたのは、確かめる時間でした。", "文と画像の候補はAI。顔や日時、値段の確認は人。",
         "毎日15本ほどを、決めた時刻に自動で出しています。", "速くなった分を、人の確認に回す。やり方はプロフィールから。"]

def card(i, big, small):
    W, H = 1080, 1920
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 16], fill=TEAL)
    y = 700
    for j, t in enumerate(big):
        f = F(BLK, 110 if len(t) <= 7 else 86)
        if j == 1:
            w = d.textbbox((0, 0), t, font=f)[2]; d.rounded_rectangle([(W - w) // 2 - 40, y - 10, (W + w) // 2 + 40, y + 150], 26, fill=YEL)
            ctext(d, y, t, f, NAVY, W)
        else:
            ctext(d, y, t, f, WHITE, W)
        y += 190
    if small: ctext(d, y + 40, small, F(BLD, 50), (200, 220, 240), W)
    ctext(d, 1700, f"{i+1}/5", F(BLD, 36), (140, 160, 200), W)
    p = os.path.join(TMP, f"c{i}.png"); im.save(p); return p

def video():
    from audio import add_voice_and_bgm
    lst = os.path.join(TMP, "list.txt"); t = 0.0; lines = []
    with open(lst, "w") as fh:
        for i, (big, small, sec) in enumerate(CARDS):
            fh.write(f"file '{card(i, big, small)}'\nduration {sec}\n"); lines.append((t + 0.2, VOICE[i])); t += sec
        fh.write(f"file '{os.path.join(TMP, 'c4.png')}'\n")
    raw = os.path.join(TMP, "raw.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-vf", "fps=30,format=yuv420p", raw], check=True)
    out = os.path.join(OUT, "a1_1208_short.mp4")
    add_voice_and_bgm(raw, lines, out=out, mood="lofi_evening")
    return out

if __name__ == "__main__":
    print(post_image()); print(video())
