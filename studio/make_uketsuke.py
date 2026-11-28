"""参加受付証の使い方（リール・声とBGMつき）。参考＝参加の流れ③当日の受付（make_flow.py）を、もっとわかりやすく。
AI社員の分担：コピー部＝台本／デザイン部＝図解（顔なし・後ろ姿）／音楽AI No.33＝BGM／品質管理部・30 監督＝チェック。"""
import os, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_1101 import W, H, FPS, BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, text_img, pill, shadowed, place, headline, yellow_band, appear, D
from make_flow import BG, SH, FRAME, MASK, PX, PY, PW, PH, receipt_phone, icon_circle, hl_box, fit, LINE_GREEN
from tools.audio import add_voice_and_bgm

# 背景（11/28 加藤さん「紺の背景はやだ」）：明るいクリーム地に、コートの線と水玉をうすく
def make_bg():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): d.line([(0, y), (W, y)], fill=(255 - int(6 * y / H), 250 - int(14 * y / H), 236 - int(26 * y / H)))
    o = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(o)
    lc = TEAL + (60,)
    g.rectangle((90, 1180, W - 90, H + 200), outline=lc, width=10); g.line((90, 1500, W - 90, 1500), fill=lc, width=10)
    g.line((W // 2, 1180, W // 2, H), fill=lc, width=10)
    for (x, y, r, c) in [(60, 80, 120, YEL + (110,)), (1010, 380, 160, TEAL + (45,)), (980, 1020, 70, YEL + (120,)), (70, 860, 60, TEAL + (60,))]:
        g.ellipse((x - r, y - r, x + r, y + r), fill=c)
    im = im.convert("RGBA"); im.alpha_composite(o); return im
BG_LIGHT = make_bg()

OUT = os.path.join(D, "out", "uketsuke"); os.makedirs(OUT, exist_ok=True)
RED, PAYPAY, SKIN, GRAY = (226, 60, 60), (255, 0, 51), (238, 200, 170), (70, 80, 100)
MASCOT = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")

def mascot(s): return MASCOT.resize((s, s), Image.LANCZOS)
def sub(t, size=44): return fit(shadowed(pill([text_img(t, F(BOLD, size), WHITE)], h=int(size * 2), bg=(20, 42, 92, 235))))
def big(t, size=62, bg=WHITE, col=NAVY):
    im = pill([text_img(t, F(BLACK, size), col)], h=int(size * 2), bg=bg)
    if bg == WHITE: ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, outline=NAVY, width=5)
    return fit(shadowed(im, a=60))

# ---------- 上の進み具合（①②③のどこにいるか） ----------
def progress(cur):
    im = Image.new("RGBA", (900, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    labels = ["着いたら", "見せる", "払う"]
    d.line((150, 45, 750, 45), fill=NAVY + (90,), width=6)
    for i in range(3):
        x = 150 + 300 * i; on = i + 1 <= cur
        d.ellipse((x - 40, 5, x + 40, 85), fill=YEL if i + 1 == cur else (TEAL if on else (170, 180, 195)), outline=NAVY, width=4)
        n = text_img(str(i + 1), F(BLACK, 46), NAVY if i + 1 == cur else WHITE); im.alpha_composite(n, (x - n.width // 2, 45 - n.height // 2 - 2))
        l = text_img(labels[i], F(BOLD, 30), NAVY); im.alpha_composite(l, (x - l.width // 2, 90))
    return im

# ---------- 図解（デザイン部）：顔は描かない ----------
def ill_venue():
    im = Image.new("RGBA", (760, 620), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(80, 230), (380, 70), (680, 230)], fill=TEAL)
    d.rectangle((110, 230, 650, 560), fill=(235, 240, 248), outline=NAVY, width=6); d.rectangle((110, 230, 650, 270), fill=(200, 210, 225))
    for x in (150, 520): d.rectangle((x, 310, x + 90, 400), fill=(150, 200, 230))
    d.rectangle((310, 380, 450, 560), fill=NAVY)
    s = text_img("体育館", F(BLACK, 54), WHITE); d.rounded_rectangle((380 - s.width // 2 - 24, 150, 380 + s.width // 2 + 24, 222), 14, fill=NAVY)
    im.alpha_composite(s, (380 - s.width // 2, 152))
    d.rectangle((40, 560, 720, 590), fill=(90, 110, 140))
    return shadowed(im)

def person_back(d, cx, top, scale=1.0, shirt=TEAL):
    """後ろ姿（顔なし）"""
    r = int(52 * scale)
    d.ellipse((cx - r, top, cx + r, top + 2 * r), fill=(40, 30, 30))
    d.rounded_rectangle((cx - int(110 * scale), top + 2 * r - 6, cx + int(110 * scale), top + 2 * r + int(200 * scale)), int(60 * scale), fill=shirt)

def ill_desk():
    """受付の主催者（向こう側・シルエット）に、手前の参加者（後ろ姿）がスマホの受付証を見せる"""
    im = Image.new("RGBA", (900, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((560, 40, 700, 180), fill=(60, 75, 110)); d.rounded_rectangle((490, 170, 770, 380), 70, fill=(60, 75, 110))
    d.rounded_rectangle((380, 320, 880, 410), 16, fill=(205, 160, 110)); d.rectangle((410, 410, 450, 620), fill=(160, 120, 80)); d.rectangle((810, 410, 850, 620), fill=(160, 120, 80))
    s = text_img("受付", F(BLACK, 52), WHITE); d.rounded_rectangle((630 - s.width // 2 - 26, 334, 630 + s.width // 2 + 26, 398), 14, fill=RED)
    im.alpha_composite(s, (630 - s.width // 2, 336))
    person_back(d, 210, 330, 1.0, shirt=YEL)
    d.line((290, 470, 400, 300), fill=YEL, width=56); d.ellipse((370, 262, 440, 332), fill=SKIN)  # 腕と手
    ph = receipt_phone().resize((150, 325), Image.LANCZOS)
    d.rounded_rectangle((330, 60, 500, 405), 24, fill=(15, 15, 18), outline=WHITE, width=4); im.paste(ph, (340, 70))
    for i in range(3):  # 「見せてる」線
        d.line((520, 110 + 50 * i, 560 + 10 * i, 95 + 50 * i), fill=YEL, width=10)
    return shadowed(im)

def ill_show():
    """手に持ったスマホに受付証"""
    im = Image.new("RGBA", (700, 980), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pw, ph = 420, 860; x0, y0 = 140, 20
    d.rounded_rectangle((x0 - 14, y0 - 14, x0 + pw + 14, y0 + ph + 14), 46, fill=(15, 15, 18), outline=(90, 100, 120), width=4)
    scr = receipt_phone().resize((pw, ph), Image.LANCZOS); m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw - 1, ph - 1), 32, fill=255)
    im.paste(scr, (x0, y0), m)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 600, 220, 960), 70, fill=SKIN)  # 親指側の手
    for i in range(4): d.rounded_rectangle((520, 380 + 95 * i, 640, 460 + 95 * i), 40, fill=SKIN)  # 指
    return shadowed(im)

def ill_pay():
    im = Image.new("RGBA", (900, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    l = text_img("現金", F(BLACK, 56), NAVY); im.alpha_composite(l, (200 - l.width // 2, 20))
    d.rounded_rectangle((30, 120, 370, 310), 18, fill=(225, 235, 215), outline=(120, 150, 110), width=6)
    t = text_img("1,000", F(BLACK, 60), (80, 110, 70)); im.alpha_composite(t, (200 - t.width // 2, 180))
    d.ellipse((130, 340, 260, 470), fill=(230, 190, 80), outline=(170, 130, 40), width=6)
    c = text_img("500", F(BLACK, 40), (120, 90, 20)); im.alpha_composite(c, (195 - c.width // 2, 380))
    o = text_img("or", F(BLACK, 64), RED); im.alpha_composite(o, (450 - o.width // 2, 220))
    l2 = text_img("キャッシュレス", F(BLACK, 44), NAVY); im.alpha_composite(l2, (710 - l2.width // 2, 30))
    d.rounded_rectangle((540, 120, 880, 470), 40, fill=WHITE, outline=NAVY, width=6)
    p = text_img("PayPay", F(BLACK, 70), PAYPAY); im.alpha_composite(p, (710 - p.width // 2, 250))
    return shadowed(im)

# ---------- 場面 ----------
HANDLE = shadowed(pill([text_img("@macachette_sports", F(BOLD, 40), WHITE)], h=84, bg=NAVY))

def scene(sec, draw):
    def gen():
        for k in range(int(sec * FPS)):
            c = BG_LIGHT.copy(); draw(c, k / FPS); yield c
    return gen

def s_hook(c, t):
    place(c, mascot(380), W / 2, 260, appear(t, 0))
    place(c, fit(shadowed(headline("参加受付証", "の使い方", seed=4, size=118))), W / 2, 700, appear(t, .2), slide=-250)
    place(c, big("当日は「見せて → 払う」だけ！", 58), W / 2, 1000, appear(t, .7))
    place(c, sub("はじめての方も安心の3ステップ"), W / 2, 1150, appear(t, 1.1))
    place(c, HANDLE, W / 2, 1640)

def s_what(c, t):
    place(c, big("参加受付証ってなに？", 64), W / 2, 110, appear(t, 0))
    place(c, sub("予約が終わると公式LINEに届く画像です"), W / 2, 260, appear(t, .3))
    c.alpha_composite(SH); c.alpha_composite(FRAME); c.paste(receipt_phone(), (PX, PY), MASK)
    if t > 1.4: hl_box(c, (40, 380, 1130, 2100), t)
    place(c, fit(shadowed(yellow_band("これが受付証！", size=80))), W / 2, 1720, appear(t, 1.2))

def s_keep(c, t):
    place(c, big("当日まで残しておこう", 64), W / 2, 150, appear(t, 0))
    place(c, sub("公式LINEのトークを開けば、すぐに出せます"), W / 2, 300, appear(t, .3))
    place(c, ill_show(), W / 2, 470, appear(t, .5))
    place(c, mascot(300), 900, 1500, appear(t, 1.0))

def step_scene(n, title, note, ill, extra=None):
    pr = progress(n)
    def draw(c, t):
        place(c, pr, W / 2, 40)
        place(c, big(f"{'①②③'[n - 1]} {title}", 66), W / 2, 210, appear(t, .1))
        place(c, sub(note), W / 2, 360, appear(t, .4))
        place(c, ill, W / 2, 520, appear(t, .6))
        if extra: extra(c, t)
    return draw

def pay_extra(c, t):
    place(c, icon_circle("¥1,500", RED, 280, 62), W / 2, 1220, appear(t, 1.2))
    place(c, sub("受付証を見せたあとに払います"), W / 2, 1560, appear(t, 1.6))

def show_extra(c, t):
    place(c, big("見せるだけでOK！", 56, bg=LINE_GREEN, col=WHITE), W / 2, 1600, appear(t, 1.4))

def walk_extra(c, t):
    place(c, mascot(300), 860 - int(140 * min(t / 3, 1)), 1230, appear(t, .8))
    place(c, sub("受付で主催者が待っています"), W / 2, 1640, appear(t, 1.2))

def s_done(c, t):
    place(c, progress(4), W / 2, 40)
    place(c, icon_circle("OK!", LINE_GREEN, 300, 90), W / 2, 260, appear(t, 0))
    place(c, fit(shadowed(yellow_band("受付完了！", size=110))), W / 2, 620, appear(t, .3))
    place(c, sub("このあとの流れ（例）"), W / 2, 900, appear(t, .7))
    for i, s in enumerate(["ストレッチ・基礎練習", "シャッフルゲーム（試合）", "片付け → 解散"]):
        place(c, big(s, 50), W / 2, 1030 + 140 * i, appear(t, 1.0 + .3 * i))

def s_help(c, t):
    place(c, big("受付証が見つからない…？", 62), W / 2, 380, appear(t, 0))
    place(c, mascot(420), W / 2, 620, appear(t, .3))
    place(c, big("詳しくはDMでお気軽にどうぞ", 54, bg=NAVY, col=WHITE), W / 2, 1120, appear(t, .7))
    place(c, HANDLE, W / 2, 1640)

def s_end(c, t):
    place(c, fit(shadowed(headline("当日は", "これだけ！", seed=6, size=110))), W / 2, 250, appear(t, 0), slide=-250)
    for i, s in enumerate(["① 会場に着いたら受付へ", "② 参加受付証を見せる", "③ 1,500円を払う（現金・PayPay）"]):
        place(c, big(s, 50), W / 2, 620 + 150 * i, appear(t, .3 + .3 * i))
    place(c, big("プロフィールのリンクから公式LINEへ", 46, bg=LINE_GREEN, col=WHITE), W / 2, 1150, appear(t, 1.4))
    place(c, sub("まだまだ募集中！"), W / 2, 1310, appear(t, 1.7))
    place(c, HANDLE, W / 2, 1640)

# (秒, 描画, 読み上げ)
SCENES = [
    (3.2, s_hook, "参加受付証の使い方。当日は、見せて、払うだけです。"),
    (4.6, s_what, "参加受付証は、予約が終わると、公式ラインに届く画像です。"),
    (3.8, s_keep, "当日まで残しておけば、トークを開いてすぐ出せます。"),
    (4.2, step_scene(1, "会場に着いたら受付へ", "主催者のところに行きます", ill_venue(), walk_extra), "まず、会場に着いたら、受付の主催者のところへ。"),
    (4.4, step_scene(2, "参加受付証を見せる", "スマホの画面を見せるだけ", ill_desk(), show_extra), "次に、参加受付証の画面を見せます。見せるだけでオーケー。"),
    (4.8, step_scene(3, "参加費を払う", "1,500円｜現金 または PayPay", ill_pay(), pay_extra), "最後に、参加費1500円を、現金かペイペイで払います。"),
    (4.2, s_done, "これで受付完了。あとは思いきり楽しむだけです。"),
    (3.4, s_help, "受付証が見つからないときは、ディーエムでお気軽にどうぞ。"),
    (4.4, s_end, "プロフィールのリンクから、公式ラインへどうぞ。"),
]

def write(path):
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    last = cur = None
    for sec, draw, _ in SCENES:
        for i, fr in enumerate(scene(sec, draw)()):
            fr = fr.convert("RGB")
            if last is not None and i < 6: fr = Image.blend(last, fr, (i + 1) / 7)
            proc.stdin.write(fr.tobytes()); cur = fr
        last = cur
    proc.stdin.close(); proc.wait()

if __name__ == "__main__":
    from tools.audio import narrate
    SP = 1.35  # 声の長さに合わせて場面の秒数を決める（ずれないように）
    SCENES[:] = [(max(sec, narrate([(0, v)], speed=SP)[1] + 0.9), dr, v) for sec, dr, v in SCENES]
    raw = os.path.join(OUT, "参加受付証の使い方_無音.mp4"); write(raw)
    lines, t0 = [], 0.0
    for sec, _, v in SCENES: lines.append((t0 + 0.3, v)); t0 += sec
    print(round(t0, 1), add_voice_and_bgm(raw, lines, out=os.path.join(OUT, "参加受付証の使い方.mp4"), mood="pop_bright", bgm_level=0.2, speed=SP))
