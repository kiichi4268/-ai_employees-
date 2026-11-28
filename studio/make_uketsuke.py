"""参加受付証の使い方（リール・声とBGMつき）。参考＝参加の流れ③当日の受付（make_flow.py）を、もっとわかりやすく。
11/28 加藤さん：背景は全種目の実写を強くぼかして後ろで流す／人の役はキャラクター（マカスポくん）が主催者として／動きはなめらかに。
AI社員の分担：コピー部＝台本／デザイン部＝図解／動画部＝キャラの動き／音楽AI No.33＝BGM／品質管理部・30 監督＝チェック。"""
import os, math, subprocess, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_1101 import W, H, FPS, BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, text_img, pill, shadowed, place, headline, yellow_band, appear, D
from make_flow import receipt_phone, fit, LINE_GREEN
from tools.audio import add_voice_and_bgm, narrate

OUT = os.path.join(D, "out", "uketsuke"); os.makedirs(OUT, exist_ok=True)
RED, PAYPAY = (226, 60, 60), (255, 0, 51)
CL = os.path.join(D, "clips")

# ---------- 背景：実写（全種目）を強くぼかして流す。顔はわからない ----------
def bg_frames(clip, start, sec):
    vf = (f"fps={FPS},scale=360:640:force_original_aspect_ratio=increase,crop=360:640,gblur=sigma=10,"
          f"scale={W}:{H},eq=brightness=0.04:saturation=1.1")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", str(start), "-i", os.path.join(CL, clip), "-t", str(sec + 1),
                          "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wash = Image.new("RGBA", (W, H), (255, 250, 240, 70))
    n = W * H * 3; last = None
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        im = Image.frombuffer("RGB", (W, H), b).convert("RGBA"); im.alpha_composite(wash); last = im; yield im
    p.stdout.close(); p.wait()
    while True: yield last

# ---------- キャラクター（主催者の役）：なめらかに動かす ----------
MASCOT = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")
_mc = {}
def mascot_img(s):
    if s not in _mc: _mc[s] = MASCOT.resize((s, s), Image.LANCZOS)
    return _mc[s]

def ease_out_back(x):
    x = min(max(x, 0), 1); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def ease_io(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def draw_mascot(c, s, cx, by, t, t0=0.0, enter_from=None, hop=0.0, tilt=4.0, nod_at=None):
    """cx,by＝足元の中心。ふわっと上下（呼吸）・左右に少し揺れる・入場は ease-out-back。nod_at＝うなずく時刻"""
    if t < t0: return
    k = ease_out_back((t - t0) / 0.7)
    x = cx if enter_from is None else enter_from + (cx - enter_from) * ease_io((t - t0) / 0.9)
    lift = 10 * math.sin(2 * math.pi * 1.1 * t) + hop * abs(math.sin(2 * math.pi * 1.6 * t))
    ang = tilt * math.sin(2 * math.pi * 0.7 * t)
    sy = 1 + 0.025 * math.sin(2 * math.pi * 2.2 * t)
    if nod_at is not None and 0 <= t - nod_at < 0.6:
        u = math.sin(math.pi * (t - nod_at) / 0.6); sy -= 0.08 * u; lift -= 25 * u
    sz = max(int(s * k), 2)
    im = mascot_img(s).resize((sz, max(int(sz * sy), 2)), Image.BILINEAR).rotate(ang, resample=Image.BICUBIC, expand=True)
    sh = Image.new("RGBA", (max(int(sz * .7), 2), 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, 39), fill=(0, 0, 0, 60))
    c.alpha_composite(sh, (int(x - sh.width / 2), int(by - 30)))
    c.alpha_composite(im, (int(x - im.width / 2), int(by - im.height - lift - 10)))

def bubble(text, size=48):
    t = text_img(text, F(BLACK, size), NAVY)
    w, h = t.width + 70, t.height + 50
    im = Image.new("RGBA", (w, h + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=WHITE, outline=NAVY, width=5)
    d.polygon([(w // 2 - 26, h - 4), (w // 2 + 26, h - 4), (w // 2, h + 32)], fill=WHITE)
    d.line((w // 2 - 26, h - 2, w // 2, h + 32, w // 2 + 26, h - 2), fill=NAVY, width=5)
    im.alpha_composite(t, (35, 22)); return shadowed(im, a=70)

def pop(c, im, cx, y, t, t0):
    """ぽんっと出る（拡大＋フェード）"""
    if t < t0: return
    k = ease_out_back((t - t0) / 0.45)
    s = max(k, 0.01); im2 = im.resize((max(int(im.width * s), 1), max(int(im.height * s), 1)), Image.BILINEAR)
    if t - t0 < 0.25:
        a = (t - t0) / 0.25; im2.putalpha(im2.split()[3].point(lambda v: int(v * a)))
    c.alpha_composite(im2, (int(cx - im2.width / 2), int(y + im.height / 2 - im2.height / 2)))

# ---------- 文字の札 ----------
def sub(t, size=44): return fit(shadowed(pill([text_img(t, F(BOLD, size), WHITE)], h=int(size * 2), bg=(20, 42, 92, 240))))
def big(t, size=62, bg=WHITE, col=NAVY):
    im = pill([text_img(t, F(BLACK, size), col)], h=int(size * 2), bg=bg)
    if bg == WHITE: ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), im.height // 2, outline=NAVY, width=5)
    return fit(shadowed(im, a=80))
def role(t): return shadowed(pill([text_img(t, F(BLACK, 36), NAVY)], h=70, bg=YEL), a=80)
HANDLE = shadowed(pill([text_img("@macachette_sports", F(BOLD, 40), WHITE)], h=84, bg=NAVY))

def progress(cur):
    im = Image.new("RGBA", (900, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 0, 840, 136), 40, fill=(255, 255, 255, 215))
    labels = ["着いたら", "見せる", "払う"]
    d.line((210, 50, 690, 50), fill=NAVY + (120,), width=6)
    for i in range(3):
        x = 210 + 240 * i; on = i + 1 <= cur; now = i + 1 == cur
        d.ellipse((x - 36, 14, x + 36, 86), fill=YEL if now else (TEAL if on else (180, 188, 200)), outline=NAVY, width=4)
        n = text_img(str(i + 1), F(BLACK, 42), NAVY if now else WHITE); im.alpha_composite(n, (x - n.width // 2, 50 - n.height // 2 - 2))
        l = text_img(labels[i], F(BLACK, 28), NAVY); im.alpha_composite(l, (x - l.width // 2, 94))
    return im

# ---------- 図解 ----------
def phone_small(w=330):
    r = receipt_phone(); h = int(r.height * w / r.width); r = r.resize((w, h), Image.LANCZOS)
    im = Image.new("RGBA", (w + 28, h + 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w + 27, h + 27), 36, fill=(15, 15, 18), outline=WHITE, width=4)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255); im.paste(r, (14, 14), m)
    return shadowed(im)
PHONE_L, PHONE_S = phone_small(470), phone_small(250)

def desk():
    im = Image.new("RGBA", (760, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 759, 90), 18, fill=(205, 160, 110), outline=NAVY, width=5)
    d.rectangle((40, 90, 80, 290), fill=(160, 120, 80)); d.rectangle((680, 90, 720, 290), fill=(160, 120, 80))
    s = text_img("受付", F(BLACK, 54), WHITE); d.rounded_rectangle((380 - s.width // 2 - 30, 12, 380 + s.width // 2 + 30, 80), 16, fill=RED)
    im.alpha_composite(s, (380 - s.width // 2, 14)); return shadowed(im, a=70)
DESK = desk()

def venue():
    im = Image.new("RGBA", (620, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(40, 180), (310, 40), (580, 180)], fill=TEAL, outline=NAVY)
    d.rectangle((70, 180, 550, 450), fill=(240, 244, 250), outline=NAVY, width=6)
    for x in (110, 430): d.rectangle((x, 240, x + 80, 320), fill=(150, 200, 230), outline=NAVY, width=3)
    d.rectangle((250, 300, 370, 450), fill=NAVY)
    s = text_img("体育館", F(BLACK, 48), WHITE); d.rounded_rectangle((310 - s.width // 2 - 22, 110, 310 + s.width // 2 + 22, 172), 12, fill=NAVY)
    im.alpha_composite(s, (310 - s.width // 2, 112)); return shadowed(im, a=70)
VENUE = venue()

def pay_cards():
    cash = Image.new("RGBA", (330, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(cash)
    d.rounded_rectangle((0, 0, 329, 249), 30, fill=WHITE, outline=NAVY, width=5)
    a = text_img("現金", F(BLACK, 64), NAVY); cash.alpha_composite(a, (165 - a.width // 2, 40))
    b = text_img("1,000＋500", F(BOLD, 38), (80, 110, 70)); cash.alpha_composite(b, (165 - b.width // 2, 150))
    pp = Image.new("RGBA", (330, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(pp)
    d.rounded_rectangle((0, 0, 329, 249), 30, fill=WHITE, outline=NAVY, width=5)
    a = text_img("PayPay", F(BLACK, 70), PAYPAY); pp.alpha_composite(a, (165 - a.width // 2, 80))
    return shadowed(cash, a=70), shadowed(pp, a=70)
CASH, PP = pay_cards()

# ---------- 場面 ----------
def s_hook(c, t):
    draw_mascot(c, 420, W / 2, 640, t, 0, hop=14)
    pop(c, bubble("こんにちは！"), W / 2 + 230, 170, t, 0.5)
    place(c, fit(shadowed(headline("参加受付証", "の使い方", seed=4, size=118))), W / 2, 720, appear(t, .3), slide=-250)
    place(c, big("当日は「見せて → 払う」だけ！", 58), W / 2, 1010, appear(t, .8))
    place(c, sub("はじめての方も安心の3ステップ"), W / 2, 1160, appear(t, 1.2))
    place(c, HANDLE, W / 2, 1660)

def s_what(c, t):
    place(c, big("参加受付証ってなに？", 64), W / 2, 110, appear(t, 0))
    place(c, sub("予約が終わると公式LINEに届く画像です"), W / 2, 260, appear(t, .3))
    pop(c, PHONE_L, 400, 420, t, 0.4)
    draw_mascot(c, 330, 880, 1560, t, 0.9, enter_from=1300)
    pop(c, bubble("これが受付証！", 44), 820, 1060, t, 1.6)

def s_keep(c, t):
    place(c, big("当日まで残しておこう", 64), W / 2, 150, appear(t, 0))
    place(c, sub("公式LINEのトークを開けば、すぐに出せます"), W / 2, 300, appear(t, .3))
    y = 1800 - (1800 - 470) * ease_out_back((t - 0.3) / 0.9) if t > 0.3 else 2000
    c.alpha_composite(PHONE_L, (int(W / 2 - PHONE_L.width / 2 - 120), int(y)))
    draw_mascot(c, 320, 860, 1620, t, 0.8, hop=8)
    pop(c, bubble("消さないでね", 42), 830, 1140, t, 1.4)

def step(n, title, note, body):
    pr = progress(n)
    def draw(c, t):
        place(c, pr, W / 2, 30)
        place(c, big(f"{'①②③'[n - 1]} {title}", 64), W / 2, 210, appear(t, .1))
        place(c, sub(note), W / 2, 360, appear(t, .35))
        body(c, t)
    return draw

def b_arrive(c, t):
    pop(c, VENUE, 380, 540, t, 0.4)
    draw_mascot(c, 330, 820, 1340, t, 0.7, enter_from=1250, tilt=6)   # 主催者（キャラ）が入口の前で待つ
    pop(c, role("主催者"), 820, 960, t, 1.3)
    pop(c, bubble("こっちだよ！", 46), 560, 1100, t, 1.6)
    place(c, sub("受付で主催者が待っています"), W / 2, 1640, appear(t, 1.8))

def b_show(c, t):
    draw_mascot(c, 360, W / 2, 1060, t, 0.0, nod_at=2.3)       # 机のうしろの主催者
    c.alpha_composite(DESK, (int(W / 2 - DESK.width / 2), 960))
    pop(c, role("主催者"), W / 2, 560, t, 0.3)
    y = 1950 - (1950 - 1180) * ease_io((t - 0.8) / 0.9) if t > 0.8 else 2100   # 見ている人のスマホが下から
    c.alpha_composite(PHONE_S, (int(W - 190 - PHONE_S.width / 2), int(y)))
    pop(c, bubble("確認しました！OK！", 44), W / 2 - 170, 1330, t, 2.3)
    place(c, big("見せるだけでOK！", 52, bg=LINE_GREEN, col=WHITE), W / 2 - 190, 1560, appear(t, 2.8))

def b_pay(c, t):
    draw_mascot(c, 340, W / 2, 1000, t, 0.0)
    c.alpha_composite(DESK, (int(W / 2 - DESK.width / 2), 900))
    pop(c, bubble("参加費は1,500円です", 44), W / 2, 470, t, 0.4)
    pop(c, CASH, W / 2 - 245, 1260, t, 1.1)
    pop(c, text_img("or", F(BLACK, 70), RED, stroke=6, stroke_fill=WHITE), W / 2, 1330, t, 1.3)
    pop(c, PP, W / 2 + 245, 1260, t, 1.5)
    place(c, sub("受付証を見せたあとに払います"), W / 2, 1620, appear(t, 2.0))

def s_done(c, t):
    place(c, progress(4), W / 2, 30)
    draw_mascot(c, 380, W / 2, 760, t, 0, hop=40)
    pop(c, bubble("いってらっしゃい！", 50), W / 2, 220, t, 0.4)
    place(c, fit(shadowed(yellow_band("受付完了！", size=110))), W / 2, 790, appear(t, .5))
    place(c, sub("このあとの流れ（例）"), W / 2, 1060, appear(t, .9))
    for i, s in enumerate(["ストレッチ・基礎練習", "シャッフルゲーム（試合）", "片付け → 解散"]):
        place(c, big(s, 50), W / 2, 1180 + 140 * i, appear(t, 1.1 + .3 * i))

def s_help(c, t):
    place(c, big("受付証が見つからない…？", 62), W / 2, 300, appear(t, 0))
    draw_mascot(c, 420, W / 2, 1100, t, 0.2, tilt=9)
    pop(c, bubble("だいじょうぶ！", 46), W / 2 + 200, 520, t, 0.8)
    place(c, big("詳しくはDMでお気軽にどうぞ", 54, bg=NAVY, col=WHITE), W / 2, 1190, appear(t, 1.1))
    place(c, HANDLE, W / 2, 1660)

def s_end(c, t):
    place(c, fit(shadowed(headline("当日は", "これだけ！", seed=6, size=110))), W / 2, 180, appear(t, 0), slide=-250)
    for i, s in enumerate(["① 会場に着いたら受付へ", "② 参加受付証を見せる", "③ 1,500円を払う（現金・PayPay）"]):
        place(c, big(s, 50), W / 2, 520 + 150 * i, appear(t, .3 + .3 * i))
    place(c, big("プロフィールのリンクから公式LINEへ", 46, bg=LINE_GREEN, col=WHITE), W / 2, 1010, appear(t, 1.4))
    place(c, sub("まだまだ募集中！"), W / 2, 1160, appear(t, 1.7))
    draw_mascot(c, 300, W / 2, 1600, t, 1.0, hop=12)
    place(c, HANDLE, W / 2, 1680)

# (秒, 描画, 読み上げ, 背景の実写, 何秒目から)：バド・バレー・卓球・野球を順番に
SCENES = [
    (3.2, s_hook, "参加受付証の使い方。当日は、見せて、払うだけです。", "IMG_3757.MOV", 0),
    (4.6, s_what, "参加受付証は、予約が終わると、公式ラインに届く画像です。", "29da73e9795845e4aea114b14fb8c95c.MOV", 5),
    (3.8, s_keep, "当日まで残しておけば、トークを開いてすぐ出せます。", "tt_story.mp4", 4),
    (4.2, step(1, "会場に着いたら受付へ", "主催者のところに行きます", b_arrive), "まず、会場に着いたら、受付の主催者のところへ。", "IMG_4093.MOV", 0),
    (4.4, step(2, "参加受付証を見せる", "スマホの画面を見せるだけ", b_show), "次に、参加受付証の画面を見せます。見せるだけでオーケー。", "b1114_IMG_4809.MOV", 0),
    (4.8, step(3, "参加費を払う", "1,500円｜現金 または PayPay", b_pay), "最後に、参加費1500円を、現金かペイペイで払います。", "p23_4860.mov", 0),
    (4.2, s_done, "これで受付完了。あとは思いきり楽しむだけです。", "96bd7101d80345dea32585cc72954439.MOV", 10),
    (3.4, s_help, "受付証が見つからないときは、ディーエムでお気軽にどうぞ。", "IMG_4096.MOV", 0),
    (4.4, s_end, "プロフィールのリンクから、公式ラインへどうぞ。", "b1114_IMG_4806.MOV", 0),
]

def write(path):
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    last = cur = None
    for sec, draw, _, clip, st in SCENES:
        bg = bg_frames(clip, st, sec)
        for i in range(int(sec * FPS)):
            c = next(bg).copy(); draw(c, i / FPS); fr = c.convert("RGB")
            if last is not None and i < 8: fr = Image.blend(last, fr, (i + 1) / 9)
            proc.stdin.write(fr.tobytes()); cur = fr
        last = cur
    proc.stdin.close(); proc.wait()

if __name__ == "__main__":
    SP = 1.35  # 声の長さに合わせて場面の秒数を決める（ずれないように）
    SCENES[:] = [(max(sec, narrate([(0, v)], speed=SP)[1] + 0.9), dr, v, cl, st) for sec, dr, v, cl, st in SCENES]
    raw = os.path.join(OUT, "参加受付証の使い方_無音.mp4"); write(raw)
    lines, t0 = [], 0.0
    for sec, _, v, _, _ in SCENES: lines.append((t0 + 0.3, v)); t0 += sec
    print(round(t0, 1), add_voice_and_bgm(raw, lines, out=os.path.join(OUT, "参加受付証の使い方.mp4"), mood="pop_bright", bgm_level=0.2, speed=SP))
