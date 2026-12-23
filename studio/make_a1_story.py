"""アカウント1（食事・AI）Instagram ストーリー 1日3本（12/23 社長決定・表は make_a1_story.py の DAYS）。
時刻：7:30・11:00・18:00 に各3枚（12/23 社長「全部各3枚」・③だけ公式LINE）。水・日は 7:30 と 11:00 が食事（昼カレー）、ほかの日は AI。18:00 は毎日食事。
顔なし・文字だけ。9:16（1080×1920）。上 0〜220px には文字を置かない。
使い方: cd studio && python3 make_a1_story.py 2026-12-24（予定表 content/account1/queue.json にも足す）"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(D, "..")
BLK = os.path.join(D, "fonts", "NotoSansCJK-Black.ttc"); BLD = os.path.join(D, "fonts", "NotoSansCJK-Bold.ttc")
NAVY, TEAL, YEL, WHITE, CURRY = (20, 42, 92), (24, 160, 178), (255, 236, 30), (255, 255, 255), (214, 120, 30)
W, H = 1080, 1920
NIGHT = ("夜カレー会", "20:00-22:00", "合計4,000円")
LUNCH = ("昼カレー会", "12:30-14:00", "合計2,500円")
# 1日3本：(時刻, 種類, 中身)。種類 ai＝(上の小見出し, 大見出し, 本文の行)／food＝(上の小見出し, 日付, 会)
# 1日3本。1本＝(時刻, 種類, 中身)。種類 ai/food は1枚、set は3枚（スポーツの3本セットと同じ。③に公式LINE）
DAYS = {
 "2026-12-24": [("07:30", "set", [("ai", ("毎朝AIに", "任せている3つ", ["① 予約した投稿の確認", "決めた時刻に出たかを見る"])),
                                  ("ai", ("毎朝AIに", "任せている3つ", ["② 昨日の数字の記録", "見た人・保存をシートへ"])),
                                  ("ai", ("毎朝AIに", "任せている3つ", ["③ 今日の投稿の点検", "日時・値段のまちがいを探す"]))]),
                ("11:00", "set", [("ai", ("AIに頼むコツ", "最初に3つ書く", ["① 目的", "何のために作るのか"])),
                                  ("ai", ("AIに頼むコツ", "最初に3つ書く", ["② 材料", "何を使って作るのか"])),
                                  ("ai", ("AIに頼むコツ", "最初に3つ書く", ["③ 完成形", "どんな形で受け取りたいか"]))]),
                ("18:00", "set", [("food", ("今夜です", "夜カレー会", ["12/24(木)", "20:00-22:00"])),
                                  ("food", ("今夜です", "夜カレー会", ["BAR Macachette", "新宿区百人町2-10-9"])),
                                  ("food", ("今夜です", "夜カレー会", ["参加費", "合計4,000円"]))])],
 "2026-12-25": [("07:30", "set", [("ai", ("AIで作った投稿", "最後に人が見る所", ["① 日付と曜日", "AIは曜日をまちがえやすい"])),
                                  ("ai", ("AIで作った投稿", "最後に人が見る所", ["② 場所と時間", "元の予定表と1つずつ合わせる"])),
                                  ("ai", ("AIで作った投稿", "最後に人が見る所", ["③ 顔が写っていないか", "写真は出す前に必ず確認"]))]),
                ("11:00", "set", [("ai", ("AIに任せて", "速くなった3つ", ["① 文の下書き", "白紙から書かなくていい"])),
                                  ("ai", ("AIに任せて", "速くなった3つ", ["② 画像の候補", "まず何枚か出してから選ぶ"])),
                                  ("ai", ("AIに任せて", "速くなった3つ", ["③ 数字の記録", "毎晩シートにたまっていく"]))]),
                ("18:00", "set", [("food", ("週末は2つ", "12/27(日)", ["昼カレー会", "12:30-14:00"])),
                                  ("food", ("週末は2つ", "12/27(日)", ["ゆるっとボドゲ会", "19:30-21:30・カレー食べ放題"])),
                                  ("food", ("週末は2つ", "一人でも大丈夫", ["BAR Macachette", "新大久保駅から徒歩1分"]))])],
}
from make_1101 import BLACK, BOLD, text_img, pill, shadowed, place, headline, yellow_band  # スポーツと同じ部品


def fitw(im, maxw=W - 90):
    if im.width <= maxw: return im
    r = maxw / im.width; return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


def grad(top, bot):
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
    for k in range(9):  # うすい丸の模様（スポーツの写真の代わり）
        x, y, r = (k * 337) % W, 300 + (k * 521) % 1300, 120 + (k * 53) % 160
        d.ellipse([x - r, y - r, x + r, y + r], outline=tuple(min(255, c + 22) for c in top), width=6)
    return im.convert("RGBA")


def white_card(lines, sub=None, color=TEAL):
    rows = [fitw(text_img(l, ImageFont.truetype(BLACK, 84), NAVY), 840) for l in lines]
    h = sum(r.height + 26 for r in rows) + 70
    im = Image.new("RGBA", (920, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 919, h - 1), 34, fill=(255, 255, 255, 245)); d.rectangle((0, 24, 16, h - 24), fill=color)
    y = 36
    for r in rows: im.alpha_composite(r, ((920 - r.width) // 2, y)); y += r.height + 26
    return shadowed(im)


def foot(c, line=True):
    place(c, shadowed(pill([text_img("BAR Macachette（新大久保駅 徒歩1分）", ImageFont.truetype(BOLD, 40), WHITE)], h=84, bg=NAVY)), W / 2, 1520)
    if line:
        place(c, fitw(shadowed(yellow_band("プロフィールのリンクから公式LINEへ", size=58, seed=12))), W / 2, 1620)


def ai(a, b, lines, line=True, seed=3):
    c = grad((18, 40, 92), (8, 18, 48))
    place(c, fitw(shadowed(headline(a, b, seed=seed, size=120))), W / 2, 300)
    place(c, white_card(lines[:1] if len(lines) == 2 else lines), W / 2, 760)
    if len(lines) == 2:
        place(c, shadowed(pill([text_img(lines[1], ImageFont.truetype(BOLD, 56), WHITE)], h=110, bg=TEAL)), W / 2, 1060)
    foot(c, line); return c.convert("RGB")


def food(top, name, ev, line=True, seed=5):
    c = grad((196, 104, 24), (110, 48, 10))
    place(c, shadowed(pill([text_img(top, ImageFont.truetype(BLACK, 56), NAVY)], h=104)), W / 2, 280)
    place(c, fitw(shadowed(headline(name, "", seed=5, size=140))), W / 2, 420)
    place(c, white_card(list(ev), color=(214, 120, 30)), W / 2, 760)
    foot(c, line); return c.convert("RGB")


def main(day):
    out = os.path.join(R, "content", "account1", day); os.makedirs(out, exist_ok=True)
    qp = os.path.join(R, "content", "account1", "queue.json"); q = json.load(open(qp, encoding="utf-8"))
    md = f"{day[5:7]}{day[8:]}"
    q = [p for p in q if not p["id"].startswith(f"{md}-st")]  # その日の分は作り直す
    for f in os.listdir(out):
        if "_story_" in f: os.remove(os.path.join(out, f))
    n = 0
    for tm, kd, c in DAYS[day]:
        parts = c if kd == "set" else [(kd, c)]
        for k, (pk, pc) in enumerate(parts):
            n += 1
            last = k == len(parts) - 1
            im = (ai if pk == "ai" else food)(*pc, line=last, seed=3 + k)
            rel = f"content/account1/{day}/a1_{md}_story_{n}.jpg"; im.save(os.path.join(R, rel), quality=92)
            q.append({"id": f"{md}-st{n}", "date": day, "time": tm, "platform": "instagram", "kind": "story", "image": rel,
                      "note": f"ストーリー {tm} {k + 1}/{len(parts)}（{'AI' if pk == 'ai' else '食事'}）make_a1_story.py"})
            print(rel)
    json.dump(q, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main(sys.argv[1])
