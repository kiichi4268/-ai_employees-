"""マカスポくんを動画の上に重ねる（11/30 加藤さん「動画の中にキャラクターを入れて」）。
なめらかに：入場は ease-out-back・ふわっと上下・左右に少し揺れる・吹き出しはぽんっと出る（make_uketsuke.py と同じ動き）。"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLACK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc")
NAVY = (20, 42, 92)
_M = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")
_cache = {}


def _img(s):
    if s not in _cache: _cache[s] = _M.resize((s, s), Image.LANCZOS)
    return _cache[s]


def _eob(x):
    x = min(max(x, 0), 1); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def bubble(text, size=40):
    f = ImageFont.truetype(BLACK, size)
    tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(text, font=f))
    w, h = tw + 60, size + 44
    im = Image.new("RGBA", (w, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill="white", outline=NAVY, width=5)
    d.polygon([(w - 90, h - 4), (w - 50, h - 4), (w - 40, h + 28)], fill="white")
    d.line((w - 90, h - 2, w - 40, h + 28, w - 50, h - 2), fill=NAVY, width=5)
    d.text((30, 18), text, font=f, fill=NAVY)
    return im


def draw(frame, t, text=None, size=300, x=None, y=None, t0=0.0):
    """frame: RGB/RGBA の1枚。t: その場面の中の秒。右下に立って、text があれば吹き出し。"""
    W, H = frame.size
    fr = frame.convert("RGBA")
    if t < t0: return fr.convert("RGB")
    k = _eob((t - t0) / 0.6)
    lift = 12 * math.sin(2 * math.pi * 1.1 * t)
    ang = 4 * math.sin(2 * math.pi * 0.7 * t)
    sy = 1 + 0.025 * math.sin(2 * math.pi * 2.2 * t)
    sz = max(int(size * k), 2)
    m = _img(size).resize((sz, max(int(sz * sy), 2)), Image.BILINEAR).rotate(ang, resample=Image.BICUBIC, expand=True)
    cx = x if x is not None else W - size * 0.55
    by = y if y is not None else H - 120
    sh = Image.new("RGBA", (int(sz * .7) + 2, 36), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, 35), fill=(0, 0, 0, 70))
    fr.alpha_composite(sh, (int(cx - sh.width / 2), int(by - 26)))
    fr.alpha_composite(m, (int(cx - m.width / 2), int(by - m.height - lift)))
    if text and t - t0 > 0.35:
        b = bubble(text); a = min(1, (t - t0 - 0.35) / 0.25); s = _eob((t - t0 - 0.35) / 0.4)
        b2 = b.resize((max(int(b.width * s), 1), max(int(b.height * s), 1)), Image.BILINEAR)
        if a < 1: b2.putalpha(b2.split()[3].point(lambda v: int(v * a)))
        bx = int(min(max(cx - b2.width + 60, 20), W - b2.width - 20)); bt = int(by - m.height - lift - b2.height - 6)
        fr.alpha_composite(b2, (bx, max(bt, 10)))
    return fr.convert("RGB")
