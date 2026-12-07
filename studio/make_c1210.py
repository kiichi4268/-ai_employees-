"""12/10(木) 18:00 カルーセル「初めての卓球で困る事3つ」8枚（保存狙い・12/6 会議⑤⑯）
テーマ案：A 初めての卓球で困る事3つ（採用）／B 卓球とバド、どっちが初めて向き？／C 12月後半の予定
31 逆張り：表紙を「困る事」で始める（よくある『初心者歓迎』の代わりに不安から入る）＝採用
12/1 会議：表紙＝問いかけ1行＋数字＋マカスポくん（テーマ1）、1行目に初心者向け（テーマ2）、1枚に1か所だけ手書き風（テーマ23）、共同投稿 @kkbirthday0129（テーマ21）。
参加人数・盛り上がりなど見ていないことは書かない。参加費は画像に書く。流れは必ず（例）、時間は書かない。
使い方: cd studio && python3 make_c1210.py"""
import os, shutil, json, math, random
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT7 = os.path.join(D, "out", "c1210"); os.makedirs(OUT7, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
GRN = (17, 151, 65); BLUE = (21, 101, 192)
DAY = "2026-12-10"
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
c = bg("tt", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("初心者7割・1人参加がほとんど", F(BLACK, 50), NAVY)], h=96))), W / 2, 170)
put(c, fit(shadowed(headline("初めての卓球、", "何に困る？", seed=3, size=120))), W / 2, 380)
put(c, fit(shadowed(yellow_band("よくある困り事 3つ", size=104, seed=7))), W / 2, 650)
mascot(c, 300, W - 210, H - 260)
note = hand_note("保存して当日見てね", size=46, seed=3); c.alpha_composite(note, (60, H - 300))
save7(c, 1)

# 2 困り事①
c = bg("play_gym", blur=0, dark=0.6); head(c, "困り事①", "ラケットがない", seed=4)
put(c, card(["ラケットは貸出があります", "買わずに来て大丈夫です", "（バドミントンも貸出あり）"], title="答え", color=BLUE, fs=52), W / 2, 360)
put(c, fit(shadowed(pill([text_img("持ち物は 着替え・体育館シューズ・飲み物", F(BLACK, 46), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 2)

# 3 困り事②
c = bg("tt", blur=0, dark=0.6); head(c, "困り事②", "ラリーが続かない", seed=5)
put(c, card(["最初はストレッチと基礎練習から", "初心者7割・経験者3割くらい", "何年ぶりの人も来ています"], title="答え", color=BLUE, fs=50), W / 2, 360)
put(c, fit(shadowed(pill([text_img("疲れたら休んで大丈夫です", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 3)

# 4 困り事③
c = bg("floor"); head(c, "困り事③", "相手がいない", seed=6)
put(c, card(["ほとんどが1人参加です", "試合はシャッフルゲーム", "その日に組む相手が変わります"], title="答え", color=BLUE, fs=50), W / 2, 360)
put(c, fit(shadowed(pill([text_img("1人で申し込んでOK", F(BLACK, 54), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 4)

# 5 当日の流れ（例）
c = bg("ceiling"); head(c, "当日は", "こんな流れ（例）", seed=7)
y = 330
for i, (t, s) in enumerate([("受付", "参加受付証を見せて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=BLUE); put(c, r, W / 2, y); y += r.height - 20
save7(c, 5)

# 6 受付と参加費
c = bg("play_gym", blur=0, dark=0.6); head(c, "会場に着いたら", "見せて払うだけ", seed=8)
put(c, card(["主催者に参加受付証を見せる", "参加費1,500円を払う", "（当日、現金またはPayPay）"], title="受付", color=GRN, fs=50), W / 2, 330)
put(c, fit(shadowed(pill([text_img("ほかの手続きはありません", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 870)
save7(c, 6)

# 7 予約まで
c = bg("court"); head(c, "前の日までに", "予約は3ステップ", seed=9)
y = 330
for i, (t, s) in enumerate([("公式LINEに登録", "プロフィールのリンクから1タップ"), ("イベントカレンダーから予約", "参加フォームで申し込み"),
                            ("合言葉をLINEに送る", "「参加受付証」が届きます")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN); put(c, r, W / 2, y); y += r.height - 20
save7(c, 7)

# 8 CTA：次の卓球
c = bg("fut", dark=0.45); head(c, "次の卓球は", "12月に2回", seed=11, y=100)
y = 300
for dt, tm, vn, col in [("12/19(土)", "12:20-15:20", "卓球＠大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE),
                        ("12/27(日)", "12:20-15:20", "卓球＠大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE)]:
    r = small(step_row("●", f"{dt}  {tm}", vn, color=col), .8); put(c, r, W / 2, y); y += r.height - 4
put(c, fit(shadowed(pill([text_img("参加費 1,500円（当日 現金・PayPay）", F(BLACK, 46), NAVY)], h=100))), W / 2, y + 30)
put(c, fit(shadowed(yellow_band("予約は公式LINEから", size=84, seed=12))), W / 2, y + 160)
mascot(c, 220, W - 170, H - 150)
save7(c, 8)

cap = ("初めての卓球、何に困る？🏓\n保存しておくと、当日の朝に見返せます📌\n\n"
       "① ラケットがない → 貸出があります。買わずに来て大丈夫\n"
       "② ラリーが続かない → 最初はストレッチと基礎練習から。初心者7割・経験者3割くらい\n"
       "③ 相手がいない → ほとんどが1人参加。試合はシャッフルゲームで相手が変わります\n\n"
       "持ち物は、着替え・体育館シューズ・飲み物だけ。疲れたら休んで大丈夫です。\n"
       "受付で参加受付証を見せて、参加費1,500円を払うだけ（当日、現金またはPayPay）。\n\n"
       "次の卓球\n・12/19(土) 12:20-15:20｜大久保プラザ（大久保駅・新大久保駅すぐ）\n"
       "・12/27(日) 12:20-15:20｜大久保プラザ（大久保駅・新大久保駅すぐ）\n"
       "今週末は 12/12(土) 15:00 まもりやまテラス・12/13(日) 18:00 巣鴨体育館でバドミントンもあります\n\n"
       "予約はプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
       "#卓球 #卓球初心者 #新大久保 #社会人スポーツ #社会人サークル #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)], "collaborators": ["kkbirthday0129"],
           "note": "保存狙い「初めての卓球で困る事3つ」studio/make_c1210.py。12/6 会議⑯：表紙＝問いかけ＋数字＋マカスポくん（保存数で 12/3 と比べる）。31 逆張り：困り事から入る（採用）"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT7)
