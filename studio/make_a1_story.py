"""アカウント1（食事・AI）Instagram ストーリー 1日3本（12/23 社長決定・表は make_a1_story.py の DAYS）。
時刻：8:00・11:00・18:00 に各3枚（12/24 社長「スポーツの朝と合わせて」で 7:30→8:00・12/26 から。毎晩 23:55 に2日後の分を作り、翌朝 8:00 の push で main に入れる）。理由：8:00＝通勤中に AI のひと言／11:00＝昼の前（水・日は 12:30 昼カレーの案内に間に合う）／18:00＝仕事帰り（木 20:00 夜カレーに間に合う）。食事・AI の時間ごとの数字はまだ無いので、日曜の週の見直しで3枠の閲覧を比べ、弱い枠は 20:00 に動かして試す（スポーツは変えない）（12/23 社長「全部各3枚」・③だけ公式LINE）。水・日は 8:00 と 11:00 が食事（昼カレー）、ほかの日は AI。18:00 は毎日食事。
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
# 12/24 社長「スポーツ以外はやってみて」→ 6:00 臨時会議の案 D：AI は ①問い ②画面の写し（イメージ） ③答え＋LINE／食事は写真の背景＋店の色
# ai3＝(問い, 画面の題, [(項目, 説明)×3], 答え)／food3＝(上の札, 会の名前, [(1行目, 2行目)×3], 写真のファイル名×3)
DAYS = {
 "2026-12-24": [("07:30", "ai3", ("毎朝、AIに\n何を任せてる？", "毎朝AIに任せている3つ",
                 [("予約した投稿の確認", "決めた時刻に出たかを見る"), ("昨日の数字の記録", "見た人・保存をシートへ"), ("今日の投稿の点検", "日時・値段のまちがいを探す")],
                 "3つとも「確かめる」仕事。\n人は直すだけ")),
                ("11:00", "ai3", ("AIへの頼み方、\n最初に何を書く？", "最初に書く3つ",
                 [("目的", "何のために作るのか"), ("材料", "何を使って作るのか"), ("完成形", "どんな形で受け取りたいか")],
                 "この3つを書くだけで、\nやり直しが減る")),
                ("18:00", "food3", ("今夜です", "夜カレー会", [("12/24(木)", "20:00-22:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計4,000円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2026-12-25": [("07:30", "ai3", ("AIが作った投稿、\n最後にどこを見る？", "最後に人が見る所",
                 [("日付と曜日", "AIは曜日をまちがえやすい"), ("場所と時間", "元の予定表と1つずつ合わせる"), ("顔が写っていないか", "写真は出す前に必ず確認")],
                 "この3つだけ見れば、\nまちがいはほぼ防げる")),
                ("11:00", "ai3", ("AIに任せて、\n何が速くなった？", "AIで速くなった3つ",
                 [("文の下書き", "白紙から書かなくていい"), ("画像の候補", "まず何枚か出してから選ぶ"), ("数字の記録", "毎晩シートにたまっていく")],
                 "いちばん大きいのは、\n白紙から始めなくていいこと")),
                ("18:00", "food3", ("週末は2つ", "12/27(日)", [("昼カレー会", "12:30-14:00"), ("ゆるっとボドゲ会", "19:30-21:30・カレー食べ放題"), ("BAR Macachette", "新大久保駅から徒歩1分")],
                 ["food.jpg", "inside.jpg", "inside.jpg"]))],
 "2026-12-26": [("08:00", "ai3", ("AIに、\nやらせないことは？", "AIに任せない3つ",
                 [("日程と会場を決める", "決めるのは人。AIは写すだけ"), ("分からない事を埋める", "推測せず「不明」と書かせる"), ("出す・出さないの判断", "最後のOKは人が出す")],
                 "任せない所を先に決めると、\n安心して任せられる")),
                ("11:00", "ai3", ("AIの答え、\nどこで止めてる？", "そのまま使わない3つ",
                 [("数字", "元の表と1つずつ合わせる"), ("言い切り", "見ていない事は書かせない"), ("AIっぽい言い回し", "声に出して読んで直す")],
                 "止める所が決まっていれば、\n速さはそのまま")),
                ("18:00", "food3", ("明日です", "12/27(日)", [("昼カレー会", "12:30-14:00・合計2,500円"), ("ゆるっとボドゲ会", "19:30-21:30・カレー食べ放題"), ("BAR Macachette", "新大久保駅から徒歩1分")],
                 ["food.jpg", "inside.jpg", "inside.jpg"]))],
}

# 12/28 社長「食事系は今まで通り。AI系を漫画系にすることで次の楽しみを感じさせる」：AI は manga（a1_episodes.py の第N話）
DAYS.update({
 "2026-12-29": [("11:00", "manga", 1),
                ("18:00", "food3", ("明日です", "昼カレー会", [("12/30(水)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2026-12-30": [("08:00", "food3", ("今日のお昼", "昼カレー会", [("12/30(水)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"])),
                ("18:00", "food3", ("明日の夜", "夜カレー会", [("12/31(木)", "20:00-22:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計4,000円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2026-12-31": [("08:00", "manga", 2),
                ("18:00", "food3", ("今夜です", "夜カレー会", [("12/31(木)", "20:00-22:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計4,000円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-01": [("08:00", "manga", 3),
                ("18:00", "food3", ("1/3(日)の昼はお休み", "1月のカレー会", [("1/6(水) 昼", "12:30-14:00・合計2,500円"), ("1/7(木) 夜", "20:00-22:00・合計4,000円"), ("BAR Macachette", "新宿区百人町2-10-9")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
})
DAYS.update({
 "2027-01-02": [("08:00", "manga", 4),
                ("18:00", "food3", ("1月のカレー会", "1月の予定", [("毎週 水・日 昼", "12:30-14:00・合計2,500円"), ("毎週 木 夜", "20:00-22:00・合計4,000円"), ("1/3(日)の昼", "お休みです")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-03": [("08:00", "manga", 5),
                ("18:00", "food3", ("1月最初の回", "昼カレー会", [("1/6(水)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-04": [("08:00", "manga", 6),
                ("18:00", "food3", ("今週の2回", "カレー会", [("1/6(水) 昼", "12:30-14:00・合計2,500円"), ("1/7(木) 夜", "20:00-22:00・合計4,000円"), ("BAR Macachette", "新宿区百人町2-10-9")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
})
DAYS.update({  # 12/30 社長「前倒しで作って、投稿自体は日時通り」：1/5〜1/10
 "2027-01-05": [("08:00", "manga", 7),
                ("18:00", "food3", ("明日のお昼", "昼カレー会", [("1/6(水)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-06": [("08:00", "food3", ("今日のお昼", "昼カレー会", [("1/6(水)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"])),
                ("18:00", "food3", ("明日の夜", "夜カレー会", [("1/7(木)", "20:00-22:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計4,000円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-07": [("08:00", "manga", 8),
                ("18:00", "food3", ("今夜です", "夜カレー会", [("1/7(木)", "20:00-22:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計4,000円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-08": [("08:00", "manga", 9),
                ("18:00", "food3", ("日曜のお昼", "昼カレー会", [("1/10(日)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-09": [("08:00", "manga", 10),
                ("18:00", "food3", ("明日のお昼", "昼カレー会", [("1/10(日)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
 "2027-01-10": [("08:00", "food3", ("今日のお昼", "昼カレー会", [("1/10(日)", "12:30-14:00"), ("BAR Macachette", "新宿区百人町2-10-9"), ("参加費", "合計2,500円")],
                 ["food.jpg", "inside.jpg", "food.jpg"])),
                ("18:00", "manga", 11)],
 "2027-01-11": [("08:00", "manga", 12),  # シリーズ1の最終回（12/30 社長「1シリーズ目を優先」）
                ("18:00", "food3", ("今週の2回", "カレー会", [("1/13(水) 昼", "12:30-14:00・合計2,500円"), ("1/14(木) 夜", "20:00-22:00・合計4,000円"), ("BAR Macachette", "新宿区百人町2-10-9")],
                 ["food.jpg", "inside.jpg", "food.jpg"]))],
})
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
    place(c, shadowed(pill([text_img("BAR Macachette（新大久保駅 徒歩1分）", ImageFont.truetype(BOLD, 40), WHITE)], h=84, bg=NAVY)), W / 2, 1380)
    if line:
        place(c, fitw(shadowed(yellow_band("プロフィールのリンクから公式LINEへ", size=58, seed=12))), W / 2, 1480)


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


CREAM, GREEN, BROWN = (250, 244, 230), (28, 74, 52), (120, 72, 38)
PHOTO = os.path.join(D, "inputs", "a1food")


def lines_img(txt, size, fill, font=None, gap=18):
    rows = [text_img(t, ImageFont.truetype(font or BLACK, size), fill) for t in txt.split("\n")]
    im = Image.new("RGBA", (max(r.width for r in rows), sum(r.height + gap for r in rows)), (0, 0, 0, 0)); y = 0
    for r in rows: im.alpha_composite(r, ((im.width - r.width) // 2, y)); y += r.height + gap
    return fitw(im, W - 120)


def navy():
    im = Image.new("RGB", (W, H)); d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H; d.line([(0, y), (W, y)], fill=(int(20 - 12 * t), int(42 - 24 * t), int(92 - 44 * t)))
    return im.convert("RGBA")


def ai_q(q, title, items, ans, line, n):  # ① 問い
    c = navy()
    place(c, shadowed(pill([text_img("AI のひと言", ImageFont.truetype(BLACK, 48), NAVY)], h=96, bg=YEL)), W / 2, 420)
    place(c, shadowed(lines_img(q, 112, WHITE)), W / 2, 760)
    place(c, shadowed(pill([text_img("答えは次へ →", ImageFont.truetype(BOLD, 50), WHITE)], h=100, bg=TEAL)), W / 2, 1120)
    foot(c, line); return c.convert("RGB")


def ai_screen(q, title, items, ans, line, n):  # ② 画面の写し（イメージ）
    c = navy(); win = Image.new("RGBA", (940, 1000), (0, 0, 0, 0)); d = ImageDraw.Draw(win)
    d.rounded_rectangle((0, 0, 939, 999), 36, fill=(255, 255, 255, 250))
    d.rounded_rectangle((0, 0, 939, 110), 36, fill=(232, 236, 244)); d.rectangle((0, 70, 939, 110), fill=(232, 236, 244))
    for k, col in enumerate([(236, 95, 90), (245, 190, 60), (90, 200, 110)]): d.ellipse((34 + k * 52, 38, 68 + k * 52, 72), fill=col)
    win.alpha_composite(fitw(text_img(title, ImageFont.truetype(BOLD, 44), NAVY), 600), (230, 30))
    y = 160
    for k, (a, b) in enumerate(items):
        d.rounded_rectangle((40, y, 899, y + 240), 26, fill=(244, 247, 252), outline=(214, 222, 236), width=3)
        d.rounded_rectangle((70, y + 70, 160, y + 160), 20, fill=TEAL)
        win.alpha_composite(text_img(str(k + 1), ImageFont.truetype(BLACK, 64), WHITE), (98, y + 74))
        win.alpha_composite(fitw(text_img(a, ImageFont.truetype(BLACK, 64), NAVY), 680), (195, y + 48))
        win.alpha_composite(fitw(text_img(b, ImageFont.truetype(BOLD, 40), (90, 100, 120)), 680), (198, y + 142))
        y += 270
    place(c, shadowed(win), W / 2, 280)
    # 「※画像はイメージです」は画像に入れない（キャプションだけ・12/27 社長）
    foot(c, line); return c.convert("RGB")


def ai_ans(q, title, items, ans, line, n):  # ③ 答え＋LINE
    c = navy()
    place(c, shadowed(pill([text_img("答え", ImageFont.truetype(BLACK, 56), NAVY)], h=104, bg=YEL)), W / 2, 440)
    place(c, shadowed(lines_img(ans, 96, WHITE)), W / 2, 760)
    place(c, shadowed(pill([text_img("AI の使い方は公式LINEで", ImageFont.truetype(BOLD, 46), WHITE)], h=96, bg=TEAL)), W / 2, 1100)
    foot(c, line); return c.convert("RGB")


def photo_bg(name):
    im = Image.open(os.path.join(PHOTO, name)).convert("RGB"); r = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    oy = (im.height - H) if name == "food.jpg" else (im.height - H) // 2  # 料理は下に写っているので下で切る
    ox = (im.width - W) if name == "food.jpg" else (im.width - W) // 2
    im = im.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
    sh = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(sh)
    for y in range(H): d.line([(0, y), (W, y)], fill=(20, 12, 6, int(60 + 120 * abs(y / H - 0.45))))
    im.alpha_composite(sh); return im


def food_card(a, b):
    ra = fitw(text_img(a, ImageFont.truetype(BLACK, 92), GREEN), 820); rb = fitw(text_img(b, ImageFont.truetype(BOLD, 56), BROWN), 820)
    h = ra.height + rb.height + 120; im = Image.new("RGBA", (920, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 919, h - 1), 30, fill=CREAM + (248,)); d.rounded_rectangle((14, 14, 905, h - 15), 22, outline=BROWN, width=3)
    im.alpha_composite(ra, ((920 - ra.width) // 2, 46)); im.alpha_composite(rb, ((920 - rb.width) // 2, 64 + ra.height)); return shadowed(im)


def food3(top, name, rows, photos, k, line):
    c = photo_bg(photos[k])
    place(c, shadowed(pill([text_img(top, ImageFont.truetype(BLACK, 52), WHITE)], h=100, bg=BROWN)), W / 2, 330)
    place(c, shadowed(text_img(name, ImageFont.truetype(BLACK, 150), CREAM)), W / 2, 500)
    place(c, food_card(*rows[k]), W / 2, 900)
    band = Image.new("RGBA", (W, 150), GREEN + (240,)); bd = ImageDraw.Draw(band)
    t = text_img("BAR Macachette", ImageFont.truetype(BLACK, 60), CREAM); band.alpha_composite(t, ((W - t.width) // 2, 16))
    t = text_img("新大久保駅から徒歩1分", ImageFont.truetype(BOLD, 38), (230, 214, 180)); band.alpha_composite(t, ((W - t.width) // 2, 92))
    c.alpha_composite(band, (0, 1250))
    if line: place(c, fitw(shadowed(yellow_band("プロフィールのリンクから公式LINEへ", size=58, seed=12))), W / 2, 1430)
    return c.convert("RGB")


def to_video(jpg, mp4, tm, day):
    """②を 6秒の動画に（ゆっくり寄る・曲つき）。12/24「投稿時間だけでは数字は上がらない」→ 動きを足す"""
    import subprocess
    sys.path.insert(0, os.path.join(D, "tools")); from audio import music_for
    name, st = music_for(tm.replace(":", ""), day[8:])
    src = os.path.join(D, "assets", "music", name + ".m4a")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-i", jpg, "-ss", str(st), "-i", src,
                    "-filter_complex", "[0:v]scale=2160:3840,zoompan=z='1+0.05*on/180':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=180:s=1080x1920:fps=30,format=yuv420p[v];[1:a]afade=t=in:d=0.5,afade=t=out:st=5.3:d=0.7,volume=0.7[a]",
                    "-map", "[v]", "-map", "[a]", "-t", "6", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", mp4], check=True)


def main(day):
    out = os.path.join(R, "content", "account1", day); os.makedirs(out, exist_ok=True)
    qp = os.path.join(R, "content", "account1", "queue.json"); q = json.load(open(qp, encoding="utf-8"))
    md = f"{day[5:7]}{day[8:]}"
    q = [p for p in q if not p["id"].startswith(f"{md}-st")]  # その日の分は作り直す
    for f in os.listdir(out):
        if "_story_" in f: os.remove(os.path.join(out, f))
    n = 0
    for tm, kd, c in DAYS[day]:
        for k in range(3):
            n += 1; last = k == 2
            if kd == "ai3": im = (ai_q, ai_screen, ai_ans)[k](*c, line=last, n=k)
            elif kd == "manga":
                from a1_manga import episode; from a1_episodes import EPISODES
                e = next(x for x in EPISODES if x[0] == c); im = episode(*e)[k]
            else: im = food3(*c, k=k, line=last)
            rel = f"content/account1/{day}/a1_{md}_story_{n}.jpg"; im.save(os.path.join(R, rel), quality=92)
            media = {"image": rel}
            if True:  # 12/25 社長「ストーリーは①②③全部に曲」：3本とも動画にして曲を付ける（元は②だけ）
                vrel = rel.replace(".jpg", ".mp4"); to_video(os.path.join(R, rel), os.path.join(R, vrel), tm, day); media = {"video": vrel}
            q.append({"id": f"{md}-st{n}", "date": day, "time": tm, "platform": "instagram", "kind": "story", **media,
                      "note": f"ストーリー {tm} {k + 1}/3（{'AI 漫画 第' + str(c) + '話' if kd == 'manga' else 'AI' if kd == 'ai3' else '食事'}）make_a1_story.py・{'12/28 漫画の型' if kd == 'manga' else '12/24 新しい型'}"})
            print(rel)
    json.dump(q, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main(sys.argv[1])
