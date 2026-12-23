"""アカウント1（食事・AI）Instagram ストーリー 1日3本（12/23 社長決定・表は make_a1_story.py の DAYS）。
時刻：7:30・11:00・18:00。水・日は 7:30 と 11:00 が食事（昼カレー）、ほかの日は AI。18:00 は毎日食事。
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
DAYS = {
 "2026-12-24": [("07:30", "ai", ("おはようございます", "毎朝AIに\n任せている3つ", ["① 予約した投稿の確認", "② 昨日の数字の記録", "③ 今日の投稿の点検"])),
                ("11:00", "ai", ("AIに頼むコツ", "最初に3つ\n書くだけ", ["目的：何のために", "材料：何を使って", "完成形：どんな形で"])),
                ("18:00", "food", ("今夜です", "12/24(木)", NIGHT))],
}


def F(p, s): return ImageFont.truetype(p, s)


def ct(d, y, t, f, fill):
    for k, line in enumerate(t.split("\n")):
        w = d.textbbox((0, 0), line, font=f)[2]; d.text(((W - w) // 2, y + k * int(f.size * 1.25)), line, font=f, fill=fill)


def foot(d):
    ct(d, 1560, "BAR Macachette（新宿区百人町2-10-9）", F(BLD, 40), WHITE)
    ct(d, 1640, "プロフィールのリンクから公式LINEへ", F(BLD, 42), YEL)


def ai(top, big, lines):
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im)
    d.rounded_rectangle([300, 300, 780, 390], 45, fill=TEAL); ct(d, 312, top, F(BLD, 48), WHITE)
    ct(d, 480, big, F(BLK, 110), YEL)
    y = 860
    for t in lines:
        d.rounded_rectangle([110, y, 970, y + 150], 28, fill=WHITE); ct(d, y + 40, t, F(BLD, 56), NAVY); y += 190
    foot(d); return im


def food(top, day, ev):
    name, tm, fee = ev
    im = Image.new("RGB", (W, H), CURRY); d = ImageDraw.Draw(im)
    d.rounded_rectangle([340, 300, 740, 390], 45, fill=NAVY); ct(d, 312, top, F(BLD, 48), WHITE)
    ct(d, 470, name, F(BLK, 130), WHITE)
    d.rounded_rectangle([90, 760, 990, 1360], 36, fill=WHITE)
    ct(d, 840, day, F(BLK, 120), NAVY); ct(d, 1030, tm, F(BLK, 100), CURRY); ct(d, 1200, fee, F(BLD, 72), NAVY)
    foot(d); return im


def main(day):
    out = os.path.join(R, "content", "account1", day); os.makedirs(out, exist_ok=True)
    qp = os.path.join(R, "content", "account1", "queue.json"); q = json.load(open(qp, encoding="utf-8"))
    ids = {p["id"] for p in q}
    for n, (tm, kd, c) in enumerate(DAYS[day], 1):
        im = ai(*c) if kd == "ai" else food(*c)
        rel = f"content/account1/{day}/a1_{day[5:7]}{day[8:]}_story_{n}.jpg"; im.save(os.path.join(R, rel), quality=92)
        pid = f"{day[5:7]}{day[8:]}-st{n}"
        if pid not in ids:
            q.append({"id": pid, "date": day, "time": tm, "platform": "instagram", "kind": "story", "image": rel,
                      "note": f"ストーリー {tm}（{'AI' if kd == 'ai' else '食事'}）make_a1_story.py"})
        print(rel)
    json.dump(q, open(qp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main(sys.argv[1])
