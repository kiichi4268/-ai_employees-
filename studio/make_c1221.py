"""12/21(月) 18:00 カルーセル「12/19 大久保プラザ 卓球 開催しました」8枚（レポート）
テーマ案：A 卓球の報告＋年内の残り6回（採用）／B 1月の予定の先出し／C 年末年始の過ごし方
31 逆張り：7枚目を「年内」ではなく「1月の予定（11回）」の先出しにする（年末で年内の枠が減るため、次の月を早めに見せる）。写真は処理済みの実写（顔は処理済み）を使用。
参加人数・盛り上がりなど見ていないことは書かない。参加費は画像に書く（11/13）。過去写真の注記は入れない（11/19）。顔は処理済みの bg を使う。
使い方: cd studio && python3 make_c1221.py"""
import os, shutil, json
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT6 = os.path.join(D, "out", "c1221"); os.makedirs(OUT6, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
BLUE = (21, 101, 192); GRN = (17, 151, 65)
DAY = "2026-12-21"
ORG = (230, 115, 0)


def save6(c, n):
    page_no(c, n)
    p = os.path.join(OUT6, f"{DAY}_carousel_{n:02d}.jpg"); c.convert("RGB").save(p, quality=93)
    shutil.copy(p, MEDIA); return p


def small(r, k=.8):
    return r.resize((int(r.width * k), int(r.height * k)), Image.LANCZOS)


# 1 表紙
c = bg("tt", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("12/19(土) 大久保プラザ", F(BLACK, 60), NAVY)], h=104))), W / 2, 230)
put(c, fit(shadowed(headline("卓球", "開催しました", seed=3, size=120))), W / 2, 400)
put(c, fit(shadowed(yellow_band("ご参加ありがとう！", size=130, seed=7))), W / 2, 690)
put(c, fit(shadowed(pill([text_img("年内の予定はこちら →", F(BLACK, 48), WHITE)], h=100, bg=TEAL))), W / 2, 930)
save6(c, 1)

# 2 会場
c = bg("play_gym", blur=0, dark=0.55); head(c, "土曜の昼は", "卓球でした", seed=4)
put(c, card(["12/19(土) 12:20-15:20", "大久保プラザ", "大久保駅・新大久保駅すぐ"], title="土曜の昼 卓球", color=BLUE, fs=48), W / 2, 420)
put(c, card(["ラケット貸出あり", "手ぶらに近い形で来られます"], title="道具がなくても", color=BLUE, fs=44), W / 2, 860)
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

# 6 年内あと6回
c = bg("b26_net", blur=0, dark=0.55); head(c, "年内は", "あと6回", seed=8)
y = 300
for dt, tm, vn, col in [("12/24(木)", "18:00-21:00", "バド＠まもりやまテラス（新代田駅 徒歩約5分）", GRN),
                        ("12/25(金)", "13:00-15:00", "バド＠代々木の杜（代々木駅 徒歩5分）", GRN),
                        ("12/26(土)", "11:45-13:45", "バレー＠中野区中部コミュニティプラザ（新中野駅 徒歩9分）", ORG),
                        ("12/27(日)", "12:20-15:20", "卓球＠大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE),
                        ("12/29(火)", "13:00-15:00", "バド＠港区スポーツセンター（田町駅 徒歩約5分）", GRN),
                        ("12/30(水)", "12:00-14:00", "野球＠麻布運動場（広尾駅 徒歩約7〜10分）", BLUE)]:
    r = small(step_row("●", f"{dt}  {tm}", vn, color=col), .72); put(c, r, W / 2, y); y += r.height - 18
save6(c, 6)

# 7 1月の予定（31 逆張り）
c = bg("court"); head(c, "1月は", "全部で11回", seed=9)
y = 310
for dt, ev, col in [("1/6(水)", "バドミントン", GRN), ("1/9(土)", "卓球・バドミントン", BLUE), ("1/10(日)", "バレー・野球", ORG),
                    ("1/15(金)", "バドミントン", GRN), ("1/16(土)", "卓球", BLUE), ("1/20(水)", "バドミントン", GRN),
                    ("1/24(日)", "フットサル・野球", BLUE), ("1/28(木)", "バドミントン", GRN)]:
    r = small(step_row("●", dt, ev, color=col), .7); put(c, r, W / 2, y); y += r.height - 50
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
       "12/19(土) 大久保プラザで、卓球を開催しました🏓\nご参加いただいたみなさん、ありがとうございました！\n\n"
       "当日の受付は「見せて、払う」だけ\n① 会場に着いたら受付へ\n② 公式LINEに届いた参加受付証を見せる\n③ 参加費1,500円を払う（当日、現金またはPayPay）\n\n"
       "年内はあと6回\n・12/24(木) 18:00-21:00 バドミントン｜まもりやまテラス（京王井の頭線 新代田駅から徒歩約5分）\n"
       "・12/25(金) 13:00-15:00 バドミントン｜代々木の杜（JR代々木駅から徒歩5分）\n"
       "・12/26(土) 11:45-13:45 バレーボール｜中野区中部コミュニティプラザ（丸ノ内線 新中野駅4番出口から徒歩9分）\n"
       "・12/27(日) 12:20-15:20 卓球｜大久保プラザ（大久保駅・新大久保駅すぐ）\n"
       "・12/29(火) 13:00-15:00 バドミントン｜港区スポーツセンター（JR田町駅東口から徒歩約5分）\n"
       "・12/30(水) 12:00-14:00 野球｜麻布運動場（東京メトロ日比谷線 広尾駅1番出口から徒歩約7〜10分）\n\n"
       "1月は全部で11回（バドミントン・卓球・バレーボール・野球・フットサル）。詳しくは公式LINEで\n\n"
       "バドミントン・卓球はラケット貸出あり\n予約はプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
       "#社会人スポーツ #社会人サークル #卓球 #社会人卓球 #バドミントン #バレーボール #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)],
           "note": "レポートカルーセル（12/19 大久保プラザ 卓球）。studio/make_c1221.py。処理済み実写（顔は処理済み）。6枚目＝年内あと6回、7枚目＝1月11回の先出し（31 逆張り）。参加費は3・8枚目"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT6)
