"""AI社員会議の図解（毎晩23:55・日曜21:00。11/28 加藤さん「会議の内容を図解で。毎回お願いね」）
12/25 社長：テーマは3個まで・会議は 23:55〜長くて2時間（4個目からは翌日へ持ち越す）。11/28 加藤さんの直し：「今夜のテーマ」と言う・リンクタップは数で数える・閲覧→LINE まで全部の段と「なぜ行かない」・
テーマごとに全部の話し合い・Instagram 以外の SNS も入れる。
使い方: python3 studio/make_meeting_zu.py content/meeting/図解_2026-11-28.json → studio/out/meeting/会議_図解_日付.png"""
import json, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_1101 import BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, D

W = 1080
CREAM, GRAY, RED, GREEN = (255, 250, 238), (110, 118, 135), (226, 60, 60), (6, 160, 85)
NOHEAD = "、。」）・ーっゃゅょ"

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for ch in text:
        if d.textlength(cur + ch, font=font) > maxw and ch not in NOHEAD: lines.append(cur); cur = ch
        else: cur += ch
    return lines + [cur] if cur else lines

class Page:
    def __init__(s): s.im = Image.new("RGB", (W, 60000), CREAM); s.d = ImageDraw.Draw(s.im); s.y = 0
    def box(s, xy, fill, outline=NAVY, r=24, w=4): s.d.rounded_rectangle(xy, r, fill=fill, outline=outline, width=w)
    def para(s, x, y, text, size, fill, maxw, bold=True, gap=10):
        f = F(BOLD if bold else BLACK, size)
        for ln in wrap(s.d, text, f, maxw): s.d.text((x, y), ln, font=f, fill=fill); y += size + gap
        return y
    def h(s, text, n=None):
        s.y += 30; d = s.d; f = F(BLACK, 34)
        lines = wrap(d, text, f, W - 200 - (60 if n else 0)); hh = 30 + len(lines) * 46
        d.rounded_rectangle((40, s.y, W - 40, s.y + hh), 20, fill=NAVY)
        if n: d.text((80, s.y + hh / 2), n, font=F(BLACK, 40), fill=YEL, anchor="mm")
        yy = s.y + 15
        for ln in lines: d.text((70 + (60 if n else 0), yy), ln, font=f, fill=WHITE); yy += 46
        s.y += hh + 20

def render(m, out):
    p = Page(); d = p.d
    mascot = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA").resize((150, 150))
    d.rectangle((0, 0, W, 160), fill=NAVY)
    d.text((40, 26), f"AI社員会議 {m['date']}", font=F(BLACK, 56), fill=WHITE)
    d.text((40, 100), m.get("sub", "毎晩23:55・テーマごとに話して、明日やることを決める"), font=F(BOLD, 30), fill=YEL)
    p.im.paste(mascot, (W - 170, 5), mascot); p.y = 180

    if m.get("members"):
        p.h("出席と進め方")
        p.y = p.para(60, p.y, "司会：" + m.get("chair", "25 進行管理"), 30, NAVY, W - 120) + 4
        p.y = p.para(60, p.y, "出席：" + "・".join(m["members"]), 28, NAVY, W - 120) + 4
        p.y = p.para(60, p.y, "進め方：テーマごとに 数字 → 意見 → 反論 → 返し → 決定（担当・いつまで）", 28, GRAY, W - 120) + 4
        if m.get("round"): p.y = p.para(60, p.y, m["round"], 28, RED, W - 120) + 4
    p.h(f"今夜のテーマ（{len(m['themes'])}個）")
    for i, t in enumerate(m["themes"], 1):
        f = F(BOLD, 32); lines = wrap(d, t["title"], f, W - 230); hh = 24 + len(lines) * 44
        p.box((40, p.y, W - 40, p.y + hh), WHITE, NAVY, 18, 3)
        d.ellipse((58, p.y + hh / 2 - 26, 110, p.y + hh / 2 + 26), fill=RED if t.get("hot") else TEAL)
        d.text((84, p.y + hh / 2), str(i), font=F(BLACK, 30), fill=WHITE, anchor="mm")
        yy = p.y + 12
        for ln in lines: d.text((130, yy), ln, font=f, fill=NAVY); yy += 44
        p.y += hh + 10

    fn = m.get("funnel") or []
    if fn: p.h("見られてから LINE まで（全部の段）")
    for i, st in enumerate(fn):
        bad = st.get("bad"); hh = 104
        p.box((40, p.y, W - 40, p.y + hh), RED if bad else WHITE, RED if bad else NAVY, 20, 4)
        c = WHITE if bad else NAVY
        d.text((70, p.y + hh / 2), st["name"], font=F(BLACK, 36), fill=c, anchor="lm")
        d.text((W - 70, p.y + hh / 2), st["value"], font=F(BLACK, 46), fill=c, anchor="rm")
        p.y += hh
        if i < len(fn) - 1:
            nxt = fn[i + 1]; why = nxt.get("why", "")
            lines = wrap(d, why, F(BOLD, 28), W - 340) if why else []
            gh = max(70, 20 + len(lines) * 38)
            d.polygon([(90, p.y + 8), (130, p.y + 8), (110, p.y + gh - 8)], fill=GRAY)
            if nxt.get("rate"): d.text((150, p.y + gh / 2), nxt["rate"], font=F(BLACK, 32), fill=RED if nxt.get("bad") else GREEN, anchor="lm")
            yy = p.y + (gh - len(lines) * 38) / 2
            for ln in lines: d.text((300, yy), ln, font=F(BOLD, 28), fill=GRAY); yy += 38
            p.y += gh

    if m.get("linktap"): p.y = linktap(p, d, m)
    cuts = [p.y]
    for i, t in enumerate(m["themes"], 1):
        cuts.append(p.y); theme(p, d, t, i)
    p.y = rest(p, d, m)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return save_split(p.im, p.y, cuts, out)

def linktap(p, d, m):
    p.h("リンクタップを数える（Instagram・7日）")
    days = m["linktap"]["days"]; line = dict(m["linktap"].get("line", []))
    mx = max([v for _, v in days] + list(line.values()) + [1]); n = len(days)
    cw = (W - 120) // n; base = p.y + 200
    d.rectangle((60, p.y - 6, 90, p.y + 18), fill=RED); d.text((100, p.y + 6), "リンクタップ", font=F(BOLD, 26), fill=NAVY, anchor="lm")
    d.rectangle((330, p.y - 6, 360, p.y + 18), fill=GREEN); d.text((370, p.y + 6), "LINE 友だち追加", font=F(BOLD, 26), fill=NAVY, anchor="lm")
    for i, (lab, v) in enumerate(days):
        x = 60 + i * cw
        for j, (val, col) in enumerate([(v, RED), (line.get(lab, 0), GREEN)]):
            hgt = int(120 * val / mx); x0 = x + 14 + j * (cw - 28) // 2; x1 = x0 + (cw - 28) // 2 - 4
            d.rectangle((x0, base - max(hgt, 4), x1, base), fill=col)
            d.text(((x0 + x1) / 2, base - max(hgt, 4) - 24), str(val), font=F(BLACK, 28), fill=col, anchor="mm")
        d.text((x + cw / 2, base + 28), lab, font=F(BOLD, 26), fill=NAVY, anchor="mm")
    p.y = base + 70
    for s in m["linktap"]["notes"]:
        p.y = p.para(60, p.y, "・" + s, 30, NAVY, W - 120) + 4
    return p.y

def theme(p, d, t, i):
        p.h(t["title"], f"{i}")
        if t.get("data"): p.y = p.para(60, p.y, "数字：" + t["data"], 28, GRAY, W - 120) + 8
        KIND = {"意見": TEAL, "反論": RED, "質問": (230, 140, 30), "答え": (60, 120, 200), "返し": (60, 120, 200), "まとめ": NAVY}
        for item in t["talk"]:
            who, say = item[0], item[1]; kind = item[2] if len(item) > 2 else ""
            if kind: say = f"【{kind}】" + say
            f = F(BOLD, 29); lines = wrap(d, say, f, W - 420); hh = max(76, 24 + len(lines) * 40)
            p.box((40, p.y, 300, p.y + hh), KIND.get(kind, TEAL), KIND.get(kind, TEAL), 18, 0)
            wl = wrap(d, who, F(BLACK, 26), 230); yy = p.y + (hh - len(wl) * 34) / 2
            for ln in wl: d.text((170, yy + 15), ln, font=F(BLACK, 26), fill=WHITE, anchor="mm"); yy += 34
            p.box((316, p.y, W - 40, p.y + hh), WHITE, NAVY, 18, 3)
            yy = p.y + (hh - len(lines) * 40) / 2
            for ln in lines: d.text((340, yy), ln, font=f, fill=NAVY); yy += 40
            p.y += hh + 10
        if t.get("all"):
            # 33人全員の一言（11/30 社長：1テーマごとに全員が必ず1回発言）
            f = F(BOLD, 23); cw = (W - 100) // 2
            for k in range(0, len(t["all"]), 2):
                pair = t["all"][k:k + 2]; ls = [wrap(d, x, f, cw - 20) for x in pair]; hh = 12 + max(len(l) for l in ls) * 31
                for j, l in enumerate(ls):
                    x0 = 40 + j * (cw + 20); p.box((x0, p.y, x0 + cw, p.y + hh), WHITE, (200, 205, 215), 12, 2)
                    yy = p.y + 6
                    for ln in l: d.text((x0 + 12, yy), ln, font=f, fill=NAVY); yy += 31
                p.y += hh + 6
        dec = t.get("landing") or t["decision"] + (f"（担当：{t['owner']}・{t['due']}）" if t.get("owner") else "")
        f = F(BLACK, 32); lines = wrap(d, dec, f, W - 170); hh = 66 + len(lines) * 44
        p.box((40, p.y, W - 40, p.y + hh), YEL, NAVY, 20, 5)
        d.text((66, p.y + 14), "【着地】" if t.get("landing") else "決定", font=F(BLACK, 28), fill=RED)
        yy = p.y + 54
        for ln in lines: d.text((66, yy), ln, font=f, fill=NAVY); yy += 44
        p.y += hh + 6

def rest(p, d, m):
    p.h("Instagram 以外の SNS・アプリ")
    for name, acc, num, state, nxt in m["sns"]:
        col = {"good": GREEN, "bad": RED}.get(state, GRAY)
        f = F(BOLD, 26); nl = wrap(d, num, f, 360); xl = wrap(d, "次：" + nxt, f, 330)
        hh = max(100, 28 + max(len(nl), len(xl)) * 36)
        p.box((40, p.y, W - 40, p.y + hh), WHITE, col, 16, 4)
        d.text((62, p.y + 16), name, font=F(BLACK, 30), fill=col)
        for k, ln in enumerate(wrap(d, acc, F(BOLD, 22), 200)): d.text((62, p.y + 58 + 28 * k), ln, font=F(BOLD, 22), fill=GRAY)
        yy = p.y + 14
        for ln in nl: d.text((290, yy), ln, font=f, fill=NAVY); yy += 36
        yy = p.y + 14
        for ln in xl: d.text((690, yy), ln, font=f, fill=NAVY); yy += 36
        p.y += hh + 8

    if m.get("voices"):
        p.h("全員の一言（テーマで話さなかった人も必ず1回）")
        for who, say in m["voices"]:
            p.y = p.para(60, p.y, f"{who}：{say}", 27, NAVY, W - 120, bold=False) + 2
    if m.get("carry"):
        p.h("時間内に終わらず、明日に持ち越すテーマ")
        for c in m["carry"]: p.y = p.para(60, p.y, "→ " + c, 29, RED, W - 120) + 4

    p.h("明日やること（決定のまとめ）")
    for s in m["summary"]:
        p.y = p.para(60, p.y, "□ " + s, 31, NAVY, W - 120, bold=False) + 6
    p.h("確かめ方 ／ 前の晩の答え合わせ")
    p.y = p.para(60, p.y, "確かめ方：" + m["check"], 29, GREEN, W - 120) + 8
    p.y = p.para(60, p.y, "答え合わせ：" + m["review"], 29, GRAY, W - 120) + 30
    return p.y

def save_split(im, end, cuts, out, lim=7400):
    """SendUserFile は 8,000px を超えると縮むので、テーマの切れ目で 7,400px 以下に分けて保存する。"""
    marks = sorted(set(cuts[1:])) + [end]; outs = []; top = 0; last = 0
    for c in marks:
        if c - top > lim and last > top: outs.append((top, last)); top = last
        last = c
    outs.append((top, end))
    if len(outs) == 1:
        im.crop((0, 0, W, end)).save(out); return out
    names = []
    for k, (a, b) in enumerate(outs, 1):
        n = out.replace(".png", f"_{k}of{len(outs)}.png"); im.crop((0, a, W, b)).save(n); names.append(n)
    return "\n".join(names)

def spoke(m):
    """11/30 加藤さん「33人全員が毎回参加・最低1回は発言」。発言者の番号（"27 数値分析"→27）を集め、話していない人を返す。"""
    who = [t[0] for th in m["themes"] for t in th["talk"]] + [v[0] for v in m.get("voices", [])] + [a for th in m["themes"] for a in th.get("all", [])]
    nums = {int(w.split()[0]) for w in who if w.split()[0].isdigit()}
    return [n for n in range(1, 34) if n not in nums]

if __name__ == "__main__":
    m = json.load(open(sys.argv[1], encoding="utf-8"))
    cap = m.get("max_themes", 3)  # 社長が特例で4つ目を作った時だけ JSON に "max_themes": 4（12/25 夜）
    if len(m.get("themes", [])) > cap:  # 12/25 社長「テーマは3個まで」：4個目からは翌日へ
        later = m["themes"][cap:]; m["themes"] = m["themes"][:cap]
        m.setdefault("carry", []).extend(t.get("title", str(t)) if isinstance(t, dict) else str(t) for t in later)
        print(f"テーマが {cap + len(later)} 個あったので、4個目から翌日へ持ち越し：" + "・".join(m["carry"][-len(later):]))
    miss = spoke(m)
    if miss: print("まだ発言していない AI 社員：", miss, "（voices に1行ずつ足す）")
    print(render(m, os.path.join(D, "out", "meeting", f"会議_図解_{m['date']}.png")))
