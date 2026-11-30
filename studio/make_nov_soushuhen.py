"""11月総集編（リール・声とBGM）。11/30 加藤さん「9月総集編 完成系 の内容で 11月総集編 完成系」。
9月総集編の流れ：表紙 → カレンダー → 種目ごとの実写 → 参加者の声 → 次の月の告知 → 公式LINE。
人数・盛り上がりなど見ていない数字は書かない（9月版の「100名」「30名」は入れない）。実写は全体を強くぼかす。"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
from tools.audio import add_voice_and_bgm
from tools import mascot_overlay as MO

W, H, FPS = 1080, 1920, 30
BLACK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc"); BOLD = os.path.join(D, "fonts", "NotoSansCJK-Bold.ttc")
OUT = os.path.join(D, "out", "nov"); os.makedirs(OUT, exist_ok=True)
RAW = os.path.join(OUT, "11月総集編_無音.mp4")
CL = os.path.join(D, "clips")
YEL, NAVY, ORANGE = (255, 236, 30), (20, 42, 92), (245, 120, 20)

def clip(name, start, sec):
    vf = f"fps={FPS},scale=360:640:force_original_aspect_ratio=increase,crop=360:640,gblur=sigma=9,scale={W}:{H},eq=brightness=-0.03"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "-1", "-ss", str(start), "-i", os.path.join(CL, name), "-t", str(sec + .2),
                          "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    n = len(raw) // (W * H * 3)
    return [Image.frombuffer("RGB", (W, H), raw[i * W * H * 3:(i + 1) * W * H * 3]).copy() for i in range(n)]

def cap(main, sub=None, tag=None, size=96, col=(78, 170, 255)):
    im = Image.new("RGBA", (W, 440), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 70
    if tag:
        f = ImageFont.truetype(BLACK, 40); tw = d.textlength(tag, font=f)
        d.rectangle(((W - tw) / 2 - 26, 14, (W + tw) / 2 + 26, 78), fill=(226, 38, 38)); d.text((W / 2, 46), tag, font=f, fill="white", anchor="mm"); y = 104
    f = ImageFont.truetype(BLACK, size)
    while d.textlength(main, font=f) > W - 70: size -= 4; f = ImageFont.truetype(BLACK, size)
    d.text((W / 2 + 4, y + 8 + size / 2), main, font=f, fill=(0, 0, 0, 170), anchor="mm", stroke_width=11, stroke_fill=(0, 0, 0, 170))
    d.text((W / 2, y + size / 2), main, font=f, fill=col, anchor="mm", stroke_width=10, stroke_fill="white")
    if sub:
        fs = ImageFont.truetype(BOLD, 46)
        while d.textlength(sub, font=fs) > W - 60: fs = ImageFont.truetype(BOLD, fs.size - 2)
        d.text((W / 2 + 2, y + size + 68), sub, font=fs, fill=(0, 0, 0, 160), anchor="mm"); d.text((W / 2, y + size + 66), sub, font=fs, fill="white", anchor="mm")
    return im

def put(fr, c, t, y):
    p = min(1.0, t / 0.3); s = 0.85 + 0.15 * (p * p * (3 - 2 * p))
    cc = c.resize((int(W * s), int(440 * s)), Image.LANCZOS)
    if p < 1: cc.putalpha(cc.split()[3].point(lambda v: int(v * p)))
    fr.paste(cc, ((W - cc.width) // 2, y + (440 - cc.height) // 2), cc)

def card_img(path, w=900):
    im = Image.open(path).convert("RGB"); h = int(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=255)
    return im, m
CAL11 = card_img(os.path.join(D, "cal", "cal11_fixed.png"), 820)
CAL12 = card_img(os.path.join(D, "out", "dec", "12月カレンダー_1024x1536.png"), 820)

def seg_clip(frames, c, y=1300, card=None, dark=0.0):
    def fn(k, t):
        f = frames[min(k, len(frames) - 1)]
        if dark: f = Image.blend(f, Image.new("RGB", (W, H), (10, 22, 52)), dark)
        f = f.copy()
        if card:
            im, m = card; s = 0.92 + 0.08 * min(1, t / 0.6); im2 = im.resize((int(im.width * s), int(im.height * s))); m2 = m.resize(im2.size)
            f.paste(im2, ((W - im2.width) // 2, 400 + (im.height - im2.height) // 2), m2)
        put(f, c, t, y); return f
    return fn

def quote_card():
    im = Image.new("RGBA", (920, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 919, 519), 40, fill=(255, 255, 255, 240))
    d.text((460, 80), "参加者の声", font=ImageFont.truetype(BLACK, 54), fill=ORANGE, anchor="mm")
    d.text((460, 220), "「気がついたら自然と", font=ImageFont.truetype(BLACK, 62), fill=NAVY, anchor="mm")
    d.text((460, 310), "笑顔になれました」", font=ImageFont.truetype(BLACK, 62), fill=NAVY, anchor="mm")
    d.text((460, 440), "（つなげーとのレビューより）", font=ImageFont.truetype(BOLD, 36), fill=(110, 118, 135), anchor="mm")
    return im

def seg_quote(frames):
    q = quote_card()
    def fn(k, t):
        f = Image.blend(frames[min(k, len(frames) - 1)], Image.new("RGB", (W, H), (10, 22, 52)), 0.35).convert("RGBA")
        a = min(1, t / 0.4); qq = q.copy(); qq.putalpha(qq.split()[3].point(lambda v: int(v * a)))
        f.alpha_composite(qq, ((W - q.width) // 2, 700)); return f.convert("RGB")
    return fn

# (秒, 作る関数, 読み上げ)
S = []
def add(sec, maker, voice, mo=None): S.append((sec, maker, voice, mo))
COVER = Image.open(os.path.join(D, "out", "covers", "nov_cover.jpg")).convert("RGB")
def seg_cover(k, t):
    z = 1 + 0.03 * t; im = COVER.resize((int(W * z), int(H * z)), Image.LANCZOS)
    return im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
add(1.6, lambda: seg_cover, "11月の全12回、まとめました。")
add(2.6, lambda: seg_clip(clip("96bd7101d80345dea32585cc72954439.MOV", 10, 2.6), cap("11月イベント総集編", "まとめて振り返り！", tag="11月の振り返り", col=YEL), y=700), "まとめて振り返り！", ("いっしょに見よう！", "bottom"))
add(3.4, lambda: seg_clip(clip("IMG_3757.MOV", 0, 3.4), cap("11月は全12回", "初心者・1人参加 大歓迎"), y=20, card=CAL11, dark=0.45), "11月は全部で12回、開催しました。", ("12回もあったよ", "bottom"))
add(3.0, lambda: seg_clip(clip("b1129_200531.mp4", 0.5, 3.0), cap("バドミントン 6回", "目黒・まもりやま・代々木・初台・巣鴨")), "バドミントンは6回。", ("昨日の巣鴨！", "top"))
add(3.0, lambda: seg_clip(clip("29da73e9795845e4aea114b14fb8c95c.MOV", 20, 3.0), cap("バレーボール 3回", "巣鴨・中野")), "バレーボールは3回。", ("バレーも！", "top"))
add(3.0, lambda: seg_clip(clip("t23_4861.mov", 0.3, 3.0), cap("卓球 2回", "大久保プラザ")), "卓球は2回。", ("11/23 の大久保！", "top"))
add(3.0, lambda: seg_clip(clip("IMG_4093.MOV", 0, 3.0), cap("野球 1回", "芝公園野球場")), "野球は1回、芝公園で。", ("外でも！", "top"))
add(3.4, lambda: seg_clip(clip("p23_4860.mov", 0, 3.4), cap("初心者〜経験者まで", "ほとんどが1人参加")), "初心者から経験者まで、ほとんどが1人参加です。", ("1人でも大丈夫", "top"))
add(3.8, lambda: seg_quote(clip("b1114_IMG_4806.MOV", 0, 3.8)), "参加した方の声。気がついたら自然と笑顔になれました。")
add(3.6, lambda: seg_clip(clip("96bd7101d80345dea32585cc72954439.MOV", 30, 3.6), cap("12月もイベント開催！", "全10回・年末も開催"), y=20, card=CAL12, dark=0.45), "12月も、全10回開催します。", ("12月も待ってるね", "bottom"))
add(3.6, lambda: seg_clip(clip("IMG_4096.MOV", 0, 3.6), cap("予約は公式LINEから", "プロフィールのリンクから1タップ"), y=760), "予約は、プロフィールのリンクから公式ラインへ。", ("プロフィールから1タップ！", "bottom"))

proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", RAW], stdin=subprocess.PIPE)
last = None; lines = []; t0 = 0.0
for sec, maker, voice, mo in S:
    fn = maker(); lines.append((t0 + 0.25, voice)); cur = None
    for k in range(int(sec * FPS)):
        fr = fn(k, k / FPS).convert("RGB")
        if mo: fr = MO.draw(fr, k / FPS, mo[0], size=280, y=(620 if mo[1] == "top" else H - 90))
        if last is not None and k < 8: fr = Image.blend(last, fr, (k + 1) / 9)
        proc.stdin.write(fr.tobytes()); cur = fr
    last = cur; t0 += sec
proc.stdin.close(); proc.wait()
print(add_voice_and_bgm(RAW, lines, out=os.path.join(OUT, "11月総集編_完成系.mp4"), mood="pop_bright", bgm_level=0.22, speed=1.4), round(t0, 1))
