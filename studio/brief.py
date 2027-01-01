"""制作メモ（12/25 社長「作る係が名前だけになっている。ここを解決すれば解決する」）

1本ごとに、作る係7人が順番にメモを書く → このファイルがメモを読んで作る。メモが空なら作らない。
  18 素材収集 → 19 画像生成（デザイン） → 20 図解 → 21 字幕 → 22 動画編集 → 23 音声調整・33 音楽制作

使い方:
  python3 studio/brief.py メモ.json 出力.mp4        # メモを確かめて作る
  python3 studio/brief.py --check メモ.json         # メモの空き欄だけ見る（作らない）
  python3 studio/brief.py --post メモ.json ...      # 完成品（content/instagram/media）と下書き（posts）を作る
  python3 studio/brief.py --self-test

メモの形（JSON。例は content/briefs/ の見本）:
{
 "id": "2026-12-25-story-1000-1", "sec": 6,
 "say": "この1本で言いたい事1つ（06 企画）",
 "18": {"src": "b26_net（写真の名前）か 画像のパス", "why": "なぜこの1枚か", "face": "顔なし／モザイク済み"},
 "19": {"focus": "目立たせる物", "place": "top|middle|bottom（文字を置く空き場所）", "accent": "YEL|TEAL|WHITE",
        "style": "mg_styles の型（studio/mg_styles/prompts/ のファイル名）", "uiux": "文字・色を見直した所1つ"},
 "20": {"type": "なし|steps|compare|check", "items": []},
 "21": [{"t": 0.3, "text": "お昼13:00から、", "size": 96, "emph": "13:00", "anim": "pop|slide|type"}, ...],
 "22": {"move": "zoom_in|zoom_out|pan_left|pan_right", "cuts": [], "end": "最後の見せ方"},
 "23": {"se": [{"t": 0.3, "kind": "pop|whoosh"}], "rest": [[2.8, 3.3]]},
 "33": {"track": "曲の名前（assets/music）か bgm:mood", "start": 0, "why": "なぜこの曲か"}
}
"""
import functools
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
try:
    from make_1101 import BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, W, H, FPS
except FileNotFoundError:
    # 実写の素材（studio/photos）はリポジトリに無い。GitHub の自己テストでは作らないので止めない（12/27）
    if __name__ == "__main__" and "--self-test" not in sys.argv: raise  # 採点（quality_check）から読む時は止めない（1/1）
    from PIL import ImageFont
    BLACK = WHITE = TEAL = YEL = NAVY = (0, 0, 0); BOLD = None; W, H, FPS = 1080, 1920, 30
    def F(_font, size): return ImageFont.load_default()

ROLES = {"18": "18 素材収集", "19": "19 画像生成", "20": "20 図解", "21": "21 字幕", "22": "22 動画編集",
         "23": "23 音声調整", "33": "33 音楽制作"}
NEED = {"18": ["src", "why", "face"], "19": ["focus", "place", "accent", "style", "uiux"], "20": ["type"],
        "22": ["move", "end"], "23": ["se"], "33": ["track", "why"]}
STYLES = sorted(f[:-3] for f in os.listdir(os.path.join(D, "mg_styles", "prompts")) if f.endswith(".md"))
COLOR = {"YEL": YEL, "TEAL": TEAL, "WHITE": WHITE, "NAVY": NAVY}


def check(b):
    """空き欄・おかしな値を返す。[(担当, 理由)]。空なら作ってよい。"""
    bad = []
    if not b.get("say"): bad.append(("06 企画立案", "say（言いたい事1つ）が空"))
    for no, keys in NEED.items():
        sec = b.get(no)
        if not isinstance(sec, dict): bad.append((ROLES[no], "メモが無い")); continue
        for k in keys:
            if sec.get(k) in (None, "", []) and not (no == "23" and k == "se" and sec.get(k) == []):
                bad.append((ROLES[no], f"{k} が空"))
    t = b.get("21")
    if not isinstance(t, list) or not t: bad.append((ROLES["21"], "字幕（秒ごとの文字）が無い"))
    else:
        for i, x in enumerate(t):
            if not x.get("text") or "t" not in x: bad.append((ROLES["21"], f"{i + 1}行目に t か text が無い"))
            if x.get("emph") and x["emph"] not in x.get("text", ""): bad.append((ROLES["21"], f"{i + 1}行目の強調「{x['emph']}」が文に無い"))
    s19 = b.get("19") or {}
    if s19.get("style") and s19["style"] not in STYLES: bad.append((ROLES["19"], f"style「{s19['style']}」は mg_styles に無い"))
    if s19.get("place") and s19["place"] not in ("top", "middle", "bottom"): bad.append((ROLES["19"], "place は top・middle・bottom"))
    if (b.get("22") or {}).get("move") not in (None, "zoom_in", "zoom_out", "pan_left", "pan_right"): bad.append((ROLES["22"], "move の値が違う"))
    return bad


def filled(b):
    """メモに書いた担当（EXP を入れる人。12/25 社長「携わった +5 ではなく、仕事をした人に」）"""
    miss = {r for r, _ in check(b)}
    return [ROLES[n] for n in ROLES if n in b and ROLES[n] not in miss]


# ── 絵 ──────────────────────────────────────────
def background(b):
    src = b["18"]["src"]
    if os.path.exists(src): im = Image.open(src).convert("RGB")
    else:
        import make_week4 as m4  # 写真の名前（顔はもう隠してある素材）
        im = m4.w1.SRC[src].convert("RGB")
    s = max(W * 1.25 / im.width, H * 1.25 / im.height)  # 動かす分だけ大きく
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


def frame_bg(big, move, p):
    """22 動画編集の動き。p は 0→1。"""
    z = {"zoom_in": 1.0 + 0.10 * p, "zoom_out": 1.10 - 0.10 * p}.get(move, 1.05)
    cw, ch = int(big.width / 1.25 / z * 1.0), int(big.height / 1.25 / z)
    cw, ch = min(cw, big.width), min(ch, big.height)
    dx = {"pan_left": (1 - p), "pan_right": p}.get(move, 0.5)
    x = int((big.width - cw) * dx); y = (big.height - ch) // 2
    return big.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR)


def shade(im, place):
    """文字を置く所だけ暗くして読みやすく（19 の place）。"""
    ys = np.linspace(0, 1, H)[:, None, None]
    c = {"top": 0.25, "middle": 0.5, "bottom": 0.72}[place]
    g = np.clip(1 - np.abs(ys - c) / 0.33, 0, 1) * 0.62
    a = np.array(im, np.float32) * (1 - g)
    return Image.fromarray(a.astype(np.uint8))


def draw_line(c, x, text, size, y, emph, accent, alpha, scale=1.0, cut=None):
    """1行。強調の1語だけ色を変え、下に帯を引く（21 字幕）。"""
    d = ImageDraw.Draw(c)
    while size > 30 and d.textlength(text, font=F(BLACK, size)) > W - 120: size -= 4  # 21 字幕：幅に収まるまで小さく
    f = F(BLACK, int(size * scale))
    shown = text if cut is None else text[:cut]
    parts = [(shown, WHITE)] if not emph or emph not in shown else \
        [(shown.split(emph, 1)[0], WHITE), (emph, accent), (shown.split(emph, 1)[1], WHITE)]
    tw = sum(d.textlength(p, font=f) for p, _ in parts); cx = (W - tw) / 2 if x is None else x
    layer = Image.new("RGBA", c.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    for p, col in parts:
        if not p: continue
        wpx = ld.textlength(p, font=f)
        if col != WHITE:  # 強調の帯
            ld.rectangle((cx - 6, y + size * scale * 0.78, cx + wpx + 6, y + size * scale * 1.06), fill=(*accent, int(110 * alpha)))
        for o in ((4, 4), (2, 2)): ld.text((cx + o[0], y + o[1]), p, font=f, fill=(0, 0, 0, int(150 * alpha)))
        ld.text((cx, y), p, font=f, fill=(*col, int(255 * alpha))); cx += wpx
    c.alpha_composite(layer)


def telop_state(x, t):
    """21 字幕の出し方：pop（ポンと大きく）／slide（下から）／type（1字ずつ）。"""
    dt = t - x["t"]
    if dt < 0: return None
    k = min(1, dt / 0.35); ease = 1 - (1 - k) ** 3
    a = x.get("anim", "pop")
    if a == "pop": return dict(alpha=ease, scale=0.7 + 0.3 * ease + 0.06 * math.sin(math.pi * k), dy=0, cut=None)
    if a == "slide": return dict(alpha=ease, scale=1.0, dy=int(60 * (1 - ease)), cut=None)
    return dict(alpha=1.0, scale=1.0, dy=0, cut=max(1, int(len(x["text"]) * min(1, dt / 0.6))))


def diagram(c, s20, t, y0):
    """20 図解：steps は番号つきの丸を順に出す。"""
    if s20.get("type") in (None, "なし") or not s20.get("items"): return
    d = ImageDraw.Draw(c); f = F(BOLD, 44)
    for i, it in enumerate(s20["items"]):
        if t < s20.get("t", 1.5) + i * 0.4: break
        y = y0 + i * 92
        d.ellipse((90, y, 160, y + 70), fill=TEAL); d.text((112, y + 4), str(i + 1), font=F(BLACK, 46), fill=WHITE)
        d.rounded_rectangle((180, y, W - 90, y + 70), 20, fill=(255, 255, 255, 230)); d.text((206, y + 8), it, font=f, fill=NAVY)


@functools.lru_cache(maxsize=8)
def _qr(scale=1.0, note="スクショ→QRリーダーで読み込み"):  # J（12/26）：③の QR の大きさと言葉を試す（"qr_size": 1.0〜1.4・"qr_note"）
    q = Image.open(os.path.join(D, "assets", "line_qr.png")).convert("RGBA").resize((300, 300))
    card = Image.new("RGBA", (420, 470), (255, 255, 255, 240)); card.alpha_composite(q, (60, 30))
    d = ImageDraw.Draw(card); f = F(BLACK, 40); s = "LINE ID @827lnqaq"
    d.text(((420 - d.textlength(s, font=f)) / 2, 350), s, font=f, fill=NAVY)
    f2 = F(BOLD, 26 if len(note) <= 16 else 22); d.text(((420 - d.textlength(note, font=f2)) / 2, 412), note, font=f2, fill=NAVY)
    return card if scale == 1.0 else card.resize((int(420 * scale), int(470 * scale)), Image.LANCZOS)
QR = _qr()


def render(b, out):
    bad = check(b)
    if bad: raise SystemExit("制作メモに空き欄があるので作らない：\n" + "\n".join(f"  {r}：{w}" for r, w in bad))
    sec = float(b.get("sec", 6)); n = int(sec * FPS)
    big = background(b); s19, s22 = b["19"], b["22"]; accent = COLOR.get(s19["accent"], YEL)
    y_top = {"top": 330, "middle": 760, "bottom": 1120}[s19["place"]]
    silent = out + ".v.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        c = shade(frame_bg(big, s22["move"], i / max(1, n - 1)), s19["place"]).convert("RGBA")
        y = y_top
        for x in b["21"]:
            st = telop_state(x, t); size = x.get("size", 92)
            if st: draw_line(c, None, x["text"], size, y + st["dy"], x.get("emph"), accent, st["alpha"], st["scale"], st["cut"])
            y += int(size * 1.32)
        diagram(c, b["20"], t, y + 30)
        if b["19"].get("qr") and t >= b["19"].get("qr_t", 0):  # ③：公式LINE の QR と ID（CLAUDE.md 3章）
            qr = QR if not (b["19"].get("qr_size") or b["19"].get("qr_note")) else _qr(min(1.4, float(b["19"].get("qr_size", 1.0))), b["19"].get("qr_note") or "スクショ→QRリーダーで読み込み")
            c.alpha_composite(qr, ((W - qr.width) // 2, max(240, H - qr.height - 380)))
        ImageDraw.Draw(c).text((W - 330, H - 150), "@macachette_sports", font=F(BOLD, 30), fill=(255, 255, 255, 200))
        p.stdin.write(c.convert("RGB").tobytes())
    p.stdin.close(); p.wait()
    sound(b, silent, out, sec); os.remove(silent)
    return out


# ── 音（23 音声調整・33 音楽制作） ──────────────────────
SR = 44100


def se_wave(kind):
    t = np.linspace(0, 0.35, int(SR * 0.35), False)
    if kind == "whoosh":
        x = np.random.default_rng(3).standard_normal(len(t)); x = np.convolve(x, np.ones(40) / 40, "same")
        return x * np.sin(np.pi * t / 0.35) ** 2 * 0.5
    f = 880 * np.exp(-t * 9) + 440  # pop
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18) * 0.6


def sound(b, video, out, sec):
    s33, s23 = b["33"], b["23"]; tmp = out + ".se.wav"
    x = np.zeros(int(SR * sec), np.float32)
    for e in s23.get("se", []):
        w = se_wave(e.get("kind", "pop")); i = int(e["t"] * SR); x[i:i + len(w)] += w[:len(x) - i]
    with wave.open(tmp, "wb") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    tr = s33["track"]
    if tr.startswith("bgm:"):
        from tools.audio import bgm, _write
        music = out + ".bgm.wav"  # 33 がその場で作曲（無料・権利はこちら）
        _write(music, bgm(sec + 1, mood=tr[4:], seed=int(s33.get("seed", 7)), rests=[tuple(r) for r in s23.get("rest", [])]))
    else:
        music = os.path.join(D, "assets", "music", tr + ".m4a")
    vol = ",".join(f"volume=enable='between(t,{a},{z})':volume=0.15" for a, z in s23.get("rest", [])) or "anull"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ss", str(s33.get("start", 0)), "-i", music, "-i", tmp, "-filter_complex",
                    f"[1:a]atrim=0:{sec},afade=t=in:d=0.4,afade=t=out:st={sec - 0.7}:d=0.7,volume=0.55,{vol}[m];[2:a]volume=0.9[s];[m][s]amix=inputs=2:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-t", str(sec), "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    if music.endswith('.bgm.wav'): os.remove(music)


def publish(path):
    """メモ（"at": "2026-12-26T10:00:00+09:00" つき）から、完成品と下書きを作る。下書きの brief にメモの場所を残す。"""
    b = json.load(open(path, encoding="utf-8")); R = os.path.dirname(D)
    name = b["id"] + ".mp4"; out = os.path.join(R, "content", "instagram", "media", name)
    render(b, out)
    post = {"id": b["id"], "type": "story", "scheduled_at": b["at"], "caption": "", "media": [name],
            "text": "\n".join(x["text"] for x in b["21"]) + ("\n" + "\n".join(b["20"].get("items", [])) if b["20"].get("items") else ""),
            "brief": os.path.relpath(path, R),
            "note": f"制作メモで作った（studio/brief.py）。言いたい事：{b['say']}。見た目：{b['19']['uiux']}・型 {b['19']['style']}・動き {b['22']['move']}。書いた人：{'・'.join(filled(b))}。{b.get('note', '')}"}
    json.dump(post, open(os.path.join(R, "content", "instagram", "posts", b["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return post


def self_test():
    good = {"id": "t", "sec": 2, "say": "お昼に体を動かす", "18": {"src": "b26_net", "why": "ネット越しで場所が分かる", "face": "顔なし"},
            "19": {"focus": "13:00", "place": "bottom", "accent": "YEL", "style": STYLES[0], "uiux": "見出しを2行にした"},
            "20": {"type": "なし"}, "21": [{"t": 0.2, "text": "お昼13:00から", "emph": "13:00", "anim": "pop"}],
            "22": {"move": "zoom_in", "end": "寄って止まる"}, "23": {"se": [{"t": 0.2, "kind": "pop"}]},
            "33": {"track": "acoustic_morning", "why": "昼の明るさ"}}
    assert check(good) == [], check(good)
    assert len(filled(good)) == 7
    empty = dict(good); empty.pop("18"); empty["19"] = {"place": "bottom"}
    bad = check(empty); assert any(r == "18 素材収集" for r, _ in bad) and any(r == "19 画像生成" for r, _ in bad)
    assert "18 素材収集" not in filled(empty)
    print("self-test: 空き欄があると作らない・書いた人だけ EXP の対象 想定どおり")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]: self_test()
    elif a[:1] == ["--post"]:
        for f in a[1:]: print(publish(f)["id"])
    elif a[:1] == ["--check"]:
        b = json.load(open(a[1], encoding="utf-8")); bad = check(b)
        print("空き欄なし（書いた人：" + "・".join(filled(b)) + "）" if not bad else "\n".join(f"{r}：{w}" for r, w in bad))
        sys.exit(1 if bad else 0)
    else:
        print(render(json.load(open(a[0], encoding="utf-8")), a[1]))
