"""12/28(月) 18:00 レポートカルーセル「週末の2回（12/26 バレー・12/27 卓球）」8枚
テーマ案：A 週末の2回のふりかえり＋年内最後と1月の予定（採用・月曜はレポート）／B 1人参加の不安3つ／C 1月の始め方
31 逆張り：「盛り上がりました」と書かず、当日の流れと「次に来る人が知りたい事」だけで作る（見ていない事は書かない）＝採用
12/26 バレーは写真なし（社長「AIでお願いします」）→ 実写は過去の処理済み背景だけ・人の顔は分からない物。12/27 卓球の写真は未着。
決まり：参加費1,500円だけ（PayPay・一律は書かない）／受付は名前を伝えて払うだけ／流れに時間なし／駅は公式で確かめた会場だけ。
使い方: cd studio && python3 make_c1228.py"""
import os, shutil, json
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

DAY = "2026-12-28"
OUT = os.path.join(D, "out", "c1228"); os.makedirs(OUT, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
GRN = (17, 151, 65); BLUE = (21, 101, 192)
MASCOT = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")


def save8(c, n):
    page_no(c, n)
    p = os.path.join(OUT, f"{DAY}_carousel_{n:02d}.jpg"); c.convert("RGB").save(p, quality=93)
    shutil.copy(p, MEDIA); return p


def small(r, k=.8):
    return r.resize((int(r.width * k), int(r.height * k)), Image.LANCZOS)


def mascot(c, size, x, y):
    m = MASCOT.resize((size, size), Image.LANCZOS); c.paste(m, (int(x - size / 2), int(y - size / 2)), m)


def dates(c, rows, y, k=.86):
    for dt, tm, vn, col in rows:
        r = small(step_row("●", f"{dt}  {tm}", vn, color=col), k); put(c, r, W / 2, y); y += r.height - 6
    return y


# 1 表紙
c = bg("play_vb", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("初心者7割・1人参加がほとんど", F(BLACK, 50), NAVY)], h=96))), W / 2, 170)
put(c, fit(shadowed(headline("週末の2回、", "どんな日だった？", seed=3, size=112))), W / 2, 390)
put(c, fit(shadowed(yellow_band("12/26 バレー・12/27 卓球", size=86, seed=7))), W / 2, 660)
mascot(c, 280, W - 200, H - 250)
save8(c, 1)

# 2 当日の流れ
c = bg("ceiling"); head(c, "どの回も", "同じ流れでした", seed=4)
y = 330
for i, (t, s) in enumerate([("受付", "名前を伝えて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=BLUE); put(c, r, W / 2, y); y += r.height - 20
save8(c, 2)

# 3 バレー
c = bg("play_vb2", blur=0, dark=0.6); head(c, "12/26(土)", "バレーボール", seed=5)
put(c, card(["ほとんどが1人参加", "初心者7割・経験者3割くらい", "試合はシャッフルゲーム"], title="こんな回", color=ORANGE, fs=52), W / 2, 380)
put(c, fit(shadowed(pill([text_img("1月は 1/10(日) にあります", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 900)
save8(c, 3)

# 4 卓球
c = bg("tt", blur=0, dark=0.6); head(c, "12/27(日)", "卓球", seed=6)
put(c, card(["ラケットは貸出あり", "買わずに来て大丈夫", "持ち物は 着替え・体育館シューズ・飲み物"], title="こんな回", color=BLUE, fs=48), W / 2, 380)
put(c, fit(shadowed(pill([text_img("1月は 1/9(土)・1/16(土)", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 900)
save8(c, 4)

# 5 年内最後
c = bg("fut", dark=0.5); head(c, "年内の最後は", "12/30 野球", seed=7)
put(c, card(["12/30(水) 12:00-14:00", "麻布運動場", "東京メトロ日比谷線 広尾駅から徒歩5分"], title="運動おさめ", color=BLUE, fs=50), W / 2, 400)
put(c, fit(shadowed(pill([text_img("1人で申し込んでOK", F(BLACK, 48), NAVY)], h=104, bg=YEL))), W / 2, 900)
save8(c, 5)

# 6 1月前半
c = bg("court"); head(c, "1月の予定", "前半", seed=8, y=90)
dates(c, [("1/6(水)", "18:00-21:00", "バドミントン＠代々木の杜", GRN),
          ("1/9(土)", "12:20-15:20", "卓球＠大久保プラザ", BLUE),
          ("1/9(土)", "18:00-21:00", "バドミントン＠雑司が谷体育館", GRN),
          ("1/10(日)", "13:00-15:00", "野球＠西戸山公園野球場", BLUE),
          ("1/10(日)", "16:15-18:15", "バレーボール＠中野区中部スポーツ・コミュニティプラザ", ORANGE)], 270)
save8(c, 6)

# 7 1月後半
c = bg("floor"); head(c, "1月の予定", "後半", seed=9, y=90)
dates(c, [("1/15(金)", "13:00-15:00", "バドミントン＠代々木の杜", GRN),
          ("1/16(土)", "12:20-15:20", "卓球＠大久保プラザ", BLUE),
          ("1/20(水)", "18:00-21:00", "バドミントン＠代々木の杜", GRN),
          ("1/24(日)", "14:00-16:00", "フットサル＠新宿中央公園", TEAL),
          ("1/24(日)", "17:00-19:00", "野球＠西戸山公園野球場", BLUE)], 270)
save8(c, 7)

# 8 CTA
c = bg("b26_court", dark=0.5); head(c, "参加のしかた", "受付で払うだけ", seed=11, y=100)
put(c, card(["公式LINEから申し込む", "受付で名前を伝えて支払うだけ", "参加費1,500円"], title="3つだけ", color=LINE_GREEN, fs=54), W / 2, 420)
put(c, fit(shadowed(yellow_band("申し込みは公式LINEから", size=84, seed=12))), W / 2, 940)
mascot(c, 220, W - 170, H - 150)
save8(c, 8)

cap = ("週末の2回、どんな日だった？🏐🏓\n12/26(土) バレーボール・12/27(日) 卓球\n\n"
       "どの回も同じ流れです\n受付 → ストレッチ・基礎練習 → シャッフルゲーム（試合）→ 片付け → 解散\n\n"
       "・ほとんどが1人参加\n・初心者7割・経験者3割くらい\n・卓球とバドミントンはラケット貸出あり\n\n"
       "年内の最後は\n・12/30(水) 12:00-14:00 野球｜麻布運動場（東京メトロ日比谷線 広尾駅から徒歩5分）\n\n"
       "1月は10回\n・1/6(水) 18:00 バドミントン｜代々木の杜\n・1/9(土) 12:20 卓球｜大久保プラザ\n・1/9(土) 18:00 バドミントン｜雑司が谷体育館（雑司が谷駅から徒歩約1分）\n・1/10(日) 13:00 野球｜西戸山公園野球場（JR高田馬場駅から徒歩約8分）\n・1/10(日) 16:15 バレーボール｜中野区中部スポーツ・コミュニティプラザ\n・1/15(金) 13:00 バドミントン｜代々木の杜\n・1/16(土) 12:20 卓球｜大久保プラザ\n・1/20(水) 18:00 バドミントン｜代々木の杜\n・1/24(日) 14:00 フットサル｜新宿中央公園（都営大江戸線 都庁前駅から徒歩約1分）\n・1/24(日) 17:00 野球｜西戸山公園野球場\n\n"
       "受付で名前を伝えて、支払うだけ。参加費1,500円です。\n"
       "申し込みは公式LINEから👇\nhttps://lin.ee/T93OXDF\n（押せない時はプロフィールのリンクから。LINEで @827lnqaq を検索でもOK）\n"
       "わからないことはDMでお気軽にどうぞ\n\n"
       "#社会人スポーツ #社会人サークル #1人参加 #初心者歓迎 #バレーボール #卓球 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)], "collaborators": ["kkbirthday0129"],
           "note": "月曜レポート（12/26 バレー・12/27 卓球）studio/make_c1228.py。写真は未着・過去の処理済み背景だけ（人の顔は分からない）。見ていない事（人数・盛り上がり）は書かない。31 逆張り：感想でなく流れと次の回だけ（採用）。駅は venues.json の official だけ。1/28 は中止で外した。改善:K-本文URL（12/27 社長）"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT)
