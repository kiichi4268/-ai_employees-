"""11/30(月) 18:00 カルーセル「11/28 初台・11/29 巣鴨 バド開催しました」8枚（レポート）
テーマ案：A 週末バド2回の報告＋12月前半の予定（採用）／B 受付は見せて払うだけ（11/28 会議）／C 12月の種目一覧
写真が Drive に無かったため、11/26 の処理済みの実写（顔は処理済み）を使用。
参加人数・盛り上がりなど見ていないことは書かない。参加費は画像に書く（11/13）。過去写真の注記は入れない（11/19）。顔は処理済みの bg を使う。
使い方: cd studio && python3 make_c1130.py"""
import os, shutil, json
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT6 = os.path.join(D, "out", "c1130"); os.makedirs(OUT6, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
BLUE = (21, 101, 192); GRN = (17, 151, 65)
DAY = "2026-11-30"


def save6(c, n):
    page_no(c, n)
    p = os.path.join(OUT6, f"{DAY}_carousel_{n:02d}.jpg"); c.convert("RGB").save(p, quality=93)
    shutil.copy(p, MEDIA); return p


def small(r, k=.8):
    return r.resize((int(r.width * k), int(r.height * k)), Image.LANCZOS)


# 1 表紙
c = bg("b26_wide", blur=0, dark=0.45)
put(c, fit(shadowed(pill([text_img("11/28(土)・11/29(日)", F(BLACK, 60), NAVY)], h=104))), W / 2, 230)
put(c, fit(shadowed(headline("バドミントン", "開催しました", seed=3, size=110))), W / 2, 400)
put(c, fit(shadowed(yellow_band("ご参加ありがとう！", size=130, seed=7))), W / 2, 690)
put(c, fit(shadowed(pill([text_img("12月の予定はこちら →", F(BLACK, 48), WHITE)], h=100, bg=TEAL))), W / 2, 930)
save6(c, 1)

# 2 会場
c = bg("b26_court", blur=0, dark=0.55); head(c, "週末は", "バドミントン2回", seed=4)
put(c, card(["11/28(土) 13:00-15:00", "渋谷区本町コミュニティセンター", "初台駅から徒歩約13分"], title="土曜のお昼", color=GRN, fs=44), W / 2, 280)
put(c, card(["11/29(日) 18:00-21:00", "巣鴨体育館", "巣鴨駅・大塚駅から徒歩約10分"], title="日曜の夜", color=GRN, fs=44), W / 2, 760)
save6(c, 2)

# 3 受付は見せて払うだけ
c = bg("b26_rackets", blur=0, dark=0.6); head(c, "当日の受付は", "見せて払うだけ", seed=5)
y = 330
for i, (t, s) in enumerate([("会場に着いたら受付へ", "主催者のところに行きます"), ("参加受付証を見せる", "公式LINEのトークに届いた画面"),
                            ("参加費1,500円を払う", "当日、現金またはPayPay")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN); put(c, r, W / 2, y); y += r.height - 20
save6(c, 3)

# 4 当日の流れ（例）
c = bg("ceiling"); head(c, "当日は", "こんな流れ（例）", seed=6)
y = 330
for i, (t, s) in enumerate([("受付", "参加受付証を見せて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=GRN); put(c, r, W / 2, y); y += r.height - 20
save6(c, 4)

# 5 どんな人が
c = bg("floor"); head(c, "どんな人が", "来ている？", seed=7)
y = 340
for i, (t, s) in enumerate([("20〜40代の社会人", "仕事帰り・休日に体を動かしたい人"), ("ほとんどが1人参加", "1人で申し込んでOK"),
                            ("初心者7割・経験者3割くらい", "久しぶりの人も")]):
    r = step_row(i + 1, t, s); put(c, r, W / 2, y); y += r.height + 14
save6(c, 5)

# 6 12月前半
c = bg("b26_net", blur=0, dark=0.55); head(c, "12月の前半は", "4回あります", seed=8)
y = 320
for dt, tm, vn, col in [("12/5(土)", "19:00-22:00", "バド＠目黒区民センター（目黒駅 徒歩10分）", GRN),
                        ("12/6(日)", "12:20-15:20", "卓球＠大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE),
                        ("12/12(土)", "15:00-17:00", "バド＠まもりやまテラス（新代田駅 徒歩約5分）", GRN),
                        ("12/13(日)", "18:00-21:00", "バド＠巣鴨体育館（巣鴨駅・大塚駅 徒歩約10分）", GRN)]:
    r = small(step_row("●", f"{dt}  {tm}", vn, color=col), .78); put(c, r, W / 2, y); y += r.height - 6
save6(c, 6)

# 7 持ち物
c = bg("court"); head(c, "体育館の種目の", "持ち物", seed=9)
put(c, card(["着替え", "体育館シューズ", "飲み物"], title="持ち物", color=TEAL), W / 2, 340)
put(c, fit(shadowed(pill([text_img("バドミントン・卓球はラケット貸出あり", F(BLACK, 50), NAVY)], h=110, bg=YEL))), W / 2, 860)
save6(c, 7)

# 8 参加方法（CTA）
c = bg("fut", dark=0.45); head(c, "参加方法は", "かんたん3ステップ", seed=11, y=100)
y = 300
for i, (t, s) in enumerate([("公式LINEに登録", "プロフィールのリンクから1タップ"), ("イベントカレンダーから予約", "参加フォームで申し込み"),
                            ("合言葉をLINEに送る", "「参加受付証」が届きます")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN); put(c, r, W / 2, y); y += r.height - 40
put(c, fit(shadowed(pill([text_img("参加費 1,500円（当日 現金・PayPay）", F(BLACK, 46), NAVY)], h=100))), W / 2, y + 20)
put(c, fit(shadowed(yellow_band("まだまだ募集中！", size=86, seed=12))), W / 2, y + 150)
save6(c, 8)

cap = ("保存しておくと、次に申し込む前に見返せます📌\n\n"
       "11/28(土) 初台、11/29(日) 巣鴨でバドミントンを開催しました🏸\nご参加いただいたみなさん、ありがとうございました！\n\n"
       "当日の受付は「見せて、払う」だけ\n① 会場に着いたら受付へ\n② 公式LINEに届いた参加受付証を見せる\n③ 参加費1,500円を払う（当日、現金またはPayPay）\n\n"
       "12月の前半\n・12/5(土) 19:00-22:00 バドミントン｜目黒区民センター（JR・東急 目黒駅から徒歩10分）\n"
       "・12/6(日) 12:20-15:20 卓球｜大久保プラザ（大久保駅・新大久保駅すぐ）\n"
       "・12/12(土) 15:00-17:00 バドミントン｜まもりやまテラス（京王井の頭線 新代田駅から徒歩約5分）\n"
       "・12/13(日) 18:00-21:00 バドミントン｜巣鴨体育館（JR巣鴨駅・大塚駅から徒歩約10分）\n\n"
       "バドミントン・卓球はラケット貸出あり\n予約はプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
       "#社会人スポーツ #社会人サークル #バドミントン #社会人バドミントン #卓球 #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)],
           "note": "レポートカルーセル（11/28 初台・11/29 巣鴨 バド）。studio/make_c1130.py。Drive に当日の写真なし → 11/26 の処理済み実写（顔は処理済み）。3枚目に受付の3ステップ（11/28 会議）。参加費は3・8枚目"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT6)
