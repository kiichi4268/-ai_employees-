"""12/30(水) 18:00 レポートカルーセル「12/29 バドミントン」8枚（12/29 社長「Drive に入れているからカルーセルを作って」）
テーマ案：A 12/29 バドのふりかえり＋1月のバド4回（採用）／B 年末の運動おさめ／C 1月の始め方
31 逆張り：「盛り上がりました」ではなく「定員に達して早めに受付を終えた」事実から「1月は早めの申し込み」につなぐ（採用）。
写真：社長の動画 IMG_4991.MOV（0.6秒）から1コマ。全体を GaussianBlur 10 でぼかした実写（顔は分からない）。素材はリポジトリに入れない。
決まり：参加費1,500円だけ／受付は名前を伝えて払うだけ／流れに時間なし／港区スポーツセンターの駅は書かない（公式で要確認）。
12/30 18:00 には 12/30 野球が終わっているので、年内の回は告知しない。
使い方: cd studio && B1229=<ぼかした1コマ.jpg> python3 make_c1229.py"""
import os, shutil, json
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

DAY = "2026-12-30"
OUT = os.path.join(D, "out", "c1229"); os.makedirs(OUT, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
GRN = (17, 151, 65); BLUE = (21, 101, 192)
MASCOT = Image.open(os.path.join(D, "mascot", "makaspo_cutout.png")).convert("RGBA")
SRC["b1229"] = Image.open(os.environ["B1229"]).convert("RGB")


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


# 1 表紙（実写・全体ぼかし）
c = bg("b1229", blur=4, dark=0.45)
put(c, fit(shadowed(pill([text_img("初心者7割・1人参加がほとんど", F(BLACK, 50), NAVY)], h=96))), W / 2, 170)
put(c, fit(shadowed(headline("12/29", "バドミントン", seed=3, size=150))), W / 2, 330)
put(c, fit(shadowed(yellow_band("どんな日だった？", size=96, seed=7))), W / 2, 700)
put(c, fit(shadowed(pill([text_img("港区スポーツセンター", F(BLACK, 46), NAVY)], h=92))), W / 2, 960)
mascot(c, 280, W - 200, H - 250)
save8(c, 1)

# 2 当日の流れ
c = bg("ceiling"); head(c, "いつもと", "同じ流れでした", seed=4)
y = 330
for i, (t, s) in enumerate([("受付", "名前を伝えて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=GRN); put(c, r, W / 2, y); y += r.height - 20
save8(c, 2)

# 3 こんな回（実写・全体ぼかし）
c = bg("b1229", blur=4, dark=0.6); head(c, "12/29(火)", "こんな回でした", seed=5)
put(c, card(["ほとんどが1人参加", "初心者7割・経験者3割くらい", "ラケットは貸出あり"], title="12/29 バドミントン", color=GRN, fs=52), W / 2, 380)
put(c, fit(shadowed(pill([text_img("定員に達して、早めに受付を終えました", F(BLACK, 46), NAVY)], h=104, bg=YEL))), W / 2, 900)
save8(c, 3)

# 4 1月のバド
c = bg("court"); head(c, "1月のバドミントンは", "4回あります", seed=6, y=90)
dates(c, [("1/6(水)", "18:00-21:00", "代々木の杜", GRN), ("1/9(土)", "18:00-21:00", "雑司が谷体育館", GRN),
          ("1/15(金)", "13:00-15:00", "代々木の杜", GRN), ("1/20(水)", "18:00-21:00", "代々木の杜", GRN)], 280)
put(c, fit(shadowed(pill([text_img("申し込みは早めがおすすめ", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 1110)
save8(c, 4)

# 5 1月のほかの種目
c = bg("floor"); head(c, "1月は", "ほかの種目も", seed=8, y=90)
dates(c, [("1/9(土)", "12:20-15:20", "卓球＠大久保プラザ", BLUE), ("1/10(日)", "13:00-15:00", "野球＠西戸山公園野球場", BLUE),
          ("1/10(日)", "16:15-18:15", "バレーボール＠中野区中部スポーツ・コミュニティプラザ", ORANGE),
          ("1/16(土)", "12:20-15:20", "卓球＠大久保プラザ", BLUE), ("1/24(日)", "14:00-16:00", "フットサル＠新宿中央公園", TEAL),
          ("1/24(日)", "17:00-19:00", "野球＠西戸山公園野球場", BLUE)], 340, k=.72)
save8(c, 5)

# 6 初めての人へ
c = bg("b26_court", dark=0.55); head(c, "初めての人へ", "持ち物は3つ", seed=9)
put(c, card(["着替え", "体育館シューズ", "飲み物"], title="持ち物", color=GRN, fs=60), W / 2, 380)
put(c, fit(shadowed(pill([text_img("バドミントンはラケット貸出あり", F(BLACK, 48), NAVY)], h=104, bg=YEL))), W / 2, 900)
save8(c, 6)

# 7 1人参加
c = bg("ceiling", dark=0.55); head(c, "よくある", "3つの不安", seed=10)
put(c, card(["久しぶり → 初心者7割くらい", "道具が無い → ラケット貸出あり", "分からない → DMでお気軽に"], title="こう答えます", color=TEAL, fs=50), W / 2, 380)
mascot(c, 240, W - 180, H - 200)
save8(c, 7)

# 8 CTA
c = bg("b26_court", dark=0.5); head(c, "参加のしかた", "受付で払うだけ", seed=11, y=100)
put(c, card(["公式LINEから申し込む", "受付で名前を伝えて支払うだけ", "参加費1,500円"], title="3つだけ", color=LINE_GREEN, fs=54), W / 2, 420)
put(c, fit(shadowed(yellow_band("申し込みは公式LINEから", size=84, seed=12))), W / 2, 940)
save8(c, 8)

cap = ("12/29(火) 13:30-15:30 バドミントン、どんな日だった？🏸\n港区スポーツセンターで開きました。\n\n"
       "流れはいつもと同じで、受付 → ストレッチ・基礎練習 → シャッフルゲーム（試合）→ 片付け → 解散です。\n"
       "ほとんどが1人参加で、初心者7割・経験者3割くらい。ラケットは貸出があります。\n\n"
       "12/29 は定員に達したため、早めに受付を終えました。1月は早めの申し込みがおすすめです。\n\n"
       "1月のバドミントンは4回。どの回も、まだ参加枠あります。\n"
       "・1/6(水) 18:00-21:00 代々木の杜（小田急線 南新宿駅から徒歩5分）\n・1/9(土) 18:00-21:00 雑司が谷体育館（雑司が谷駅から徒歩約1分）\n・1/15(金) 13:00-15:00 代々木の杜\n・1/20(水) 18:00-21:00 代々木の杜\n\n"
       "ほかにも、1/9・1/16 の卓球（大久保プラザ）、1/10・1/24 の野球（西戸山公園野球場）、1/10 のバレーボール、1/24 のフットサル（新宿中央公園）があります。\n\n"
       "受付で名前を伝えて、支払うだけ。参加費1,500円です。\n"
       "申し込みは公式LINEから👇\nhttps://lin.ee/T93OXDF\n（押せない時はプロフィールのリンクから。LINEで @827lnqaq を検索でもOK）\n"
       "わからないことはDMでお気軽にどうぞ\n\n"
       "#バドミントン #社会人バドミントン #社会人スポーツ #社会人サークル #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)], "collaborators": ["kkbirthday0129"],
           "note": "12/29 バドのレポート（studio/make_c1229.py）。実写＝社長の動画 IMG_4991.MOV の1コマを全体ぼかし（1・3枚目・顔は分からない）。ほかは過去の処理済み背景。見ていない事（人数・盛り上がり）は書かない。31 逆張り：定員の事実から1月の早め申し込みへ（採用）。港区スポーツセンターの駅は書かない。人が写る画像＝実写（全体ぼかし）。見た目で直した所：1枚目は日付と種目を一番大きく・4/5枚目の日程の重なり・8枚目のキャラの重なり・7枚目を「よくある3つの不安」に変えて3枚目と中身を分けた。改善:K-本文URL"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT)
