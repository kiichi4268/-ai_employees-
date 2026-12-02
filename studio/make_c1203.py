"""12/3(木) 18:00 カルーセル「初めての人の当日の流れ（例）」8枚（保存狙い）
テーマ案：A 初めての人の当日の流れ（採用・12/1 会議テーマ8）／B 1人で行っても大丈夫？Q&A／C 12月の種目の選び方
12/1 会議：表紙＝問いかけ1行＋数字＋マカスポくん（テーマ1）、1行目に初心者向け（テーマ2）、1枚に1か所だけ手書き風（テーマ23）、共同投稿 @kkbirthday0129（テーマ21）。
参加人数・盛り上がりなど見ていないことは書かない。参加費は画像に書く。流れは必ず（例）、時間は書かない。
使い方: cd studio && python3 make_c1203.py"""
import os, shutil, json, math, random
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT7 = os.path.join(D, "out", "c1203"); os.makedirs(OUT7, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
GRN = (17, 151, 65); BLUE = (21, 101, 192)
DAY = "2026-12-03"
MASCOT = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")


def save7(c, n):
    page_no(c, n)
    p = os.path.join(OUT7, f"{DAY}_carousel_{n:02d}.jpg"); c.convert("RGB").save(p, quality=93)
    shutil.copy(p, MEDIA); return p


def small(r, k=.8):
    return r.resize((int(r.width * k), int(r.height * k)), Image.LANCZOS)


def mascot(c, size, x, y):
    m = MASCOT.resize((size, size), Image.LANCZOS); c.paste(m, (int(x - size / 2), int(y - size / 2)), m)


def hand_note(text, size=54, color=(30, 30, 30), paper=(255, 244, 150), tilt=-4, seed=1):
    """手書き風のメモ（12/1 会議テーマ23：1枚に1か所だけ）。1文字ずつ少し傾け・上下にずらす。"""
    rnd = random.Random(seed); f = F(BLACK, size)
    chars = []
    for ch in text:
        g = Image.new("RGBA", (size + 20, size + 30), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((10, 6), ch, font=f, fill=color)
        chars.append(g.rotate(rnd.uniform(-7, 7), resample=Image.BICUBIC))
    step = int(size * 0.92); w = step * len(text) + 70; h = size + 90
    note = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(note)
    d.rounded_rectangle((6, 10, w - 6, h - 6), 10, fill=paper)
    d.line((30, h - 26, w - 30, h - 20), fill=(240, 120, 40), width=5)
    x = 30
    for g in chars:
        note.alpha_composite(g, (x - 10, 20 + rnd.randint(-5, 5))); x += step
    return note.rotate(tilt, resample=Image.BICUBIC, expand=True)


# 1 表紙：問いかけ1行＋数字＋マカスポくん
c = bg("b26_wide", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("初心者7割・1人参加がほとんど", F(BLACK, 50), NAVY)], h=96))), W / 2, 170)
put(c, fit(shadowed(headline("初めての日、", "どうなる？", seed=3, size=120))), W / 2, 380)
put(c, fit(shadowed(yellow_band("当日の流れ 4ステップ", size=104, seed=7))), W / 2, 650)
mascot(c, 300, W - 210, H - 260)
note = hand_note("保存して当日見てね", size=46, seed=3); c.alpha_composite(note, (60, H - 300))
save7(c, 1)

# 2 予約まで
c = bg("b26_court", blur=0, dark=0.6); head(c, "前の日までに", "予約は3ステップ", seed=4)
y = 330
for i, (t, s) in enumerate([("公式LINEに登録", "プロフィールのリンクから1タップ"), ("イベントカレンダーから予約", "参加フォームで申し込み"),
                            ("合言葉をLINEに送る", "「参加受付証」が届きます")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN); put(c, r, W / 2, y); y += r.height - 20
save7(c, 2)

# 3 会場に着いたら
c = bg("b26_rackets", blur=0, dark=0.6); head(c, "会場に着いたら", "見せて払うだけ", seed=5)
put(c, card(["主催者に参加受付証を見せる", "参加費1,500円を払う", "（当日、現金またはPayPay）"], title="受付", color=GRN, fs=50), W / 2, 330)
put(c, fit(shadowed(pill([text_img("ほかの手続きはありません", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 870)
save7(c, 3)

# 4 当日の流れ（例）
c = bg("ceiling"); head(c, "当日は", "こんな流れ（例）", seed=6)
y = 330
for i, (t, s) in enumerate([("受付", "参加受付証を見せて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=GRN); put(c, r, W / 2, y); y += r.height - 20
save7(c, 4)

# 5 持ち物
c = bg("court"); head(c, "持ち物は", "3つだけ", seed=7)
put(c, card(["着替え", "体育館シューズ", "飲み物"], title="持ち物", color=TEAL), W / 2, 340)
put(c, fit(shadowed(pill([text_img("バドミントン・卓球はラケット貸出あり", F(BLACK, 50), NAVY)], h=110, bg=YEL))), W / 2, 860)
save7(c, 5)

# 6 どんな人が
c = bg("floor"); head(c, "どんな人が", "来ている？", seed=8)
y = 340
for i, (t, s) in enumerate([("20〜40代の社会人", "仕事帰り・休日に体を動かしたい人"), ("ほとんどが1人参加", "1人で申し込んでOK"),
                            ("初心者7割・経験者3割くらい", "久しぶりの人も")]):
    r = step_row(i + 1, t, s); put(c, r, W / 2, y); y += r.height + 14
save7(c, 6)

# 7 よくある不安
c = bg("b26_net", blur=0, dark=0.6); head(c, "よくある", "不安に答えます", seed=9)
y = 320
for q, a in [("1人で行っても浮かない？", "ほとんどが1人参加です"), ("運動不足でも大丈夫？", "疲れたら休んで大丈夫です"),
             ("ルールに自信がない", "分からないことはDMでお気軽にどうぞ")]:
    r = small(step_row("Q", q, a, color=BLUE), .9); put(c, r, W / 2, y); y += r.height - 6
save7(c, 7)

# 8 CTA：次の開催
c = bg("fut", dark=0.45); head(c, "次の開催は", "今週末の2種目", seed=11, y=100)
y = 300
for dt, tm, vn, col in [("12/5(土)", "19:00-22:00", "バド＠目黒区民センター（目黒駅 徒歩10分）", GRN),
                        ("12/6(日)", "12:20-15:20", "卓球＠大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE)]:
    r = small(step_row("●", f"{dt}  {tm}", vn, color=col), .8); put(c, r, W / 2, y); y += r.height - 4
put(c, fit(shadowed(pill([text_img("参加費 1,500円（当日 現金・PayPay）", F(BLACK, 46), NAVY)], h=100))), W / 2, y + 30)
put(c, fit(shadowed(yellow_band("予約は公式LINEから", size=84, seed=12))), W / 2, y + 160)
mascot(c, 220, W - 170, H - 150)
save7(c, 8)

cap = ("初心者7割・ほとんどが1人参加です🔰\n保存しておくと、当日の朝に見返せます📌\n\n"
       "初めての日は、こんな流れです（例）\n① 受付で参加受付証を見せて、参加費1,500円を払う（当日、現金またはPayPay）\n"
       "② ストレッチ・基礎練習\n③ シャッフルゲーム（メンバーを入れ替えて試合）\n④ 片付けをして解散\n\n"
       "持ち物は、着替え・体育館シューズ・飲み物の3つだけ。バドミントン・卓球はラケット貸出あり。\n疲れたら休んで大丈夫です。\n\n"
       "次の開催\n・12/5(土) 19:00-22:00 バドミントン｜目黒区民センター（JR・東急 目黒駅から徒歩10分）\n"
       "・12/6(日) 12:20-15:20 卓球｜大久保プラザ（大久保駅・新大久保駅すぐ）\n\n"
       "予約はプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
       "#社会人スポーツ #社会人サークル #バドミントン #卓球 #1人参加 #初心者歓迎 #運動不足解消 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)], "collaborators": ["kkbirthday0129"],
           "note": "保存狙い「初めての人の当日の流れ（例）」studio/make_c1203.py。12/1 会議：表紙＝問いかけ＋数字＋マカスポくん、1行目に初心者、手書き風は1枚目だけ、共同投稿 @kkbirthday0129（承認は相手側）"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT7)
