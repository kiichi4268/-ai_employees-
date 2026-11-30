"""AI社員33人のレベルの図解（11/28 加藤さん「レベルも図解で」）。日曜の週次・LV が上がった晩に作って送る。
使い方: python3 studio/make_levels_zu.py content/meeting/レベル_日付.json（[[No, 名前, 部署, EXP, 今夜の+], ...]）"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_1101 import BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, D

W = 1080; CREAM, GRAY, RED, GREEN = (255, 250, 238), (110, 118, 135), (226, 60, 60), (6, 160, 85)
LVC = {1: (150, 200, 210), 2: TEAL, 3: (230, 140, 30), 4: RED, 5: (140, 70, 180)}

def render(date, rows, out):
    depts = []
    for r in rows:
        if r[2] not in depts: depts.append(r[2])
    H = 420 + len(depts) * 90 + len(rows) * 62 + 200
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    m = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA").resize((150, 150))
    d.rectangle((0, 0, W, 160), fill=NAVY)
    d.text((40, 26), f"AI社員33人のレベル {date}", font=F(BLACK, 52), fill=WHITE)
    d.text((40, 100), "LV は EXP 100 ごとに1つ上がる・LV が上がると星も増える", font=F(BOLD, 28), fill=YEL)
    im.paste(m, (W - 170, 5), m)
    lv = lambda e: e // 100 + 1
    tot = sum(r[3] for r in rows); cnt = {}
    for r in rows: cnt[lv(r[3])] = cnt.get(lv(r[3]), 0) + 1
    y = 190; x = 40
    for k, v in [("合計EXP", f"{tot:,}"), ("平均", f"{tot / len(rows):.0f}")] + [(f"LV{l}", f"{cnt[l]}人") for l in sorted(cnt, reverse=True)]:
        w = 180; d.rounded_rectangle((x, y, x + w - 12, y + 120), 20, fill=WHITE, outline=NAVY, width=3)
        d.text((x + (w - 12) / 2, y + 34), k, font=F(BOLD, 26), fill=GRAY, anchor="mm")
        d.text((x + (w - 12) / 2, y + 82), v, font=F(BLACK, 40), fill=NAVY, anchor="mm"); x += w
    y += 150
    lx = 40
    for lab, col in [("LV1", LVC[1]), ("LV2", LVC[2]), ("LV3以上", LVC[3])]:
        d.rounded_rectangle((lx, y + 4, lx + 30, y + 30), 6, fill=col); d.text((lx + 40, y + 17), lab, font=F(BOLD, 26), fill=NAVY, anchor="lm"); lx += 170
    d.text((lx + 10, y + 17), "＋の数字＝今夜増えた EXP", font=F(BOLD, 26), fill=GRAY, anchor="lm")
    y += 50; mx = max(r[3] for r in rows); bx0, bx1 = 330, W - 120
    for dep in depts:
        d.rounded_rectangle((40, y, W - 40, y + 64), 16, fill=NAVY)
        d.text((64, y + 32), dep, font=F(BLACK, 30), fill=WHITE, anchor="lm"); y += 80
        for no, name, _, exp, plus in [r for r in rows if r[2] == dep]:
            L = lv(exp); col = LVC.get(L, LVC[5])
            d.text((40, y + 22), f"{no}", font=F(BLACK, 26), fill=GRAY, anchor="lm")
            nm = name if len(name) <= 9 else name[:9] + "…"
            d.text((84, y + 22), nm, font=F(BOLD, 27), fill=NAVY, anchor="lm")
            w = int((bx1 - bx0) * exp / (mx * 1.2))
            d.rounded_rectangle((bx0, y + 4, bx1, y + 40), 12, fill=(232, 232, 226))
            d.rounded_rectangle((bx0, y + 4, bx0 + w, y + 40), 12, fill=col)
            for t in range(1, mx // 100 + 1):  # LV の区切り線
                xx = bx0 + int((bx1 - bx0) * t * 100 / (mx * 1.2)); d.line((xx, y, xx, y + 44), fill=WHITE, width=3)
            d.text((bx0 + w + 10, y + 22), f"{exp}", font=F(BLACK, 26), fill=NAVY, anchor="lm")
            d.text((W - 40, y + 22), f"LV{L}", font=F(BLACK, 28), fill=col if L > 1 else GRAY, anchor="rm")
            if plus: d.text((bx0 + 8, y + 22), f"+{plus}", font=F(BLACK, 22), fill=YEL if L > 1 else NAVY, anchor="lm")
            y += 62
        y += 10
    d.text((40, y + 20), "上がった：27 数値分析 LV2（EXP 100）／上がりそう：31 逆張り（あと10）・6 企画立案（あと15）", font=F(BOLD, 28), fill=RED)
    d.text((40, y + 64), "低い所：リサーチ部門 → 次の会議に呼んで発言してもらう", font=F(BOLD, 28), fill=RED)
    im = im.crop((0, 0, W, y + 120)); os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out); return out

if __name__ == "__main__":
    m = json.load(open(sys.argv[1], encoding="utf-8"))
    print(render(m["date"], m["rows"], os.path.join(D, "out", "meeting", f"レベル_図解_{m['date']}.png")))
