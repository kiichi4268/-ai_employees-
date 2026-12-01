"""マカシェット運用の全体図（11/30 社長「日曜の会議の後に全体図も」・12/2「予測を図解で・全部教えて」）。
使い方: python3 studio/make_zentai_zu.py content/meeting/全体図_日付.json → studio/out/meeting/全体図_日付_NofM.png
JSON：date, sections[{title, kind: rows|table|bars|flow, ...}]"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_meeting_zu import Page, wrap, save_split, W, CREAM, GRAY, RED, GREEN
from make_1101 import BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, D

def table(p, d, head, rows, widths, size=24):
    xs = [40]
    for w in widths: xs.append(xs[-1] + w)
    def row(cells, fill, col, bold):
        f = F(BLACK if bold else BOLD, size)
        ls = [wrap(d, str(c), f, widths[i] - 16) for i, c in enumerate(cells)]
        hh = 14 + max(len(l) for l in ls) * (size + 8)
        for i, l in enumerate(ls):
            d.rectangle((xs[i], p.y, xs[i + 1], p.y + hh), fill=fill, outline=(200, 205, 215), width=2)
            yy = p.y + 7
            for ln in l: d.text((xs[i] + 8, yy), ln, font=f, fill=col); yy += size + 8
        p.y += hh
    row(head, NAVY, WHITE, True)
    for k, r in enumerate(rows): row(r, WHITE if k % 2 == 0 else (244, 247, 252), NAVY, False)
    p.y += 16

def bars(p, d, items, unit="", mx=None):
    mx = mx or max(v for _, v, *_ in items) or 1
    for it in items:
        lab, v = it[0], it[1]; note = it[2] if len(it) > 2 else ""
        d.text((50, p.y + 6), lab, font=F(BOLD, 24), fill=NAVY)
        x0, x1 = 330, W - 220; bw = int((x1 - x0) * min(v, mx) / mx)
        d.rounded_rectangle((x0, p.y + 4, x1, p.y + 38), 10, fill=(225, 230, 238))
        d.rounded_rectangle((x0, p.y + 4, x0 + max(bw, 6), p.y + 38), 10, fill=TEAL)
        d.text((x1 + 12, p.y + 6), f"{v:,}{unit} {note}", font=F(BLACK, 24), fill=NAVY)
        p.y += 50
    p.y += 10

def flow(p, d, steps):
    f = F(BLACK, 26)
    for k, (a, b) in enumerate(steps):
        lines = wrap(d, b, F(BOLD, 23), W - 360)
        hh = max(70, 20 + len(lines) * 32)
        p.box((40, p.y, 300, p.y + hh), TEAL, TEAL, 16, 0)
        d.text((170, p.y + hh / 2), a, font=f, fill=WHITE, anchor="mm")
        p.box((316, p.y, W - 40, p.y + hh), WHITE, NAVY, 16, 3)
        yy = p.y + (hh - len(lines) * 32) / 2
        for ln in lines: d.text((334, yy), ln, font=F(BOLD, 23), fill=NAVY); yy += 32
        p.y += hh
        if k < len(steps) - 1:
            d.polygon([(160, p.y + 4), (180, p.y + 4), (170, p.y + 22)], fill=GRAY); p.y += 26
    p.y += 16

def render(m, out):
    p = Page(); d = p.d
    mascot = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA").resize((150, 150))
    d.rectangle((0, 0, W, 160), fill=NAVY)
    d.text((40, 26), m.get("title", "マカシェット運用の全体図"), font=F(BLACK, 52), fill=WHITE)
    d.text((40, 100), m.get("sub", ""), font=F(BOLD, 28), fill=YEL)
    p.im.paste(mascot, (W - 170, 5), mascot); p.y = 180
    cuts = []
    for i, s in enumerate(m["sections"], 1):
        cuts.append(p.y); p.h(s["title"], str(i))
        if s.get("note"): p.y = p.para(60, p.y, s["note"], 25, GRAY, W - 120) + 6
        k = s["kind"]
        if k == "table": table(p, d, s["head"], s["rows"], s["widths"], s.get("size", 24))
        elif k == "bars": bars(p, d, s["items"], s.get("unit", ""), s.get("max"))
        elif k == "flow": flow(p, d, s["steps"])
        elif k == "rows":
            for r in s["rows"]: p.y = p.para(60, p.y, "・" + r, 26, NAVY, W - 120, bold=False) + 4
            p.y += 10
    p.y += 20
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return save_split(p.im, p.y, cuts + [p.y], out)

if __name__ == "__main__":
    m = json.load(open(sys.argv[1], encoding="utf-8"))
    print(render(m, os.path.join(D, "out", "meeting", f"全体図_{m['date']}.png")))
