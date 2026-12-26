"""12/25(金) 18:00 カルーセル「1月の予定 保存版（全部で11回）」8枚（保存狙い）
テーマ案：A 1月の予定を種目別に保存版（採用）／B 年末年始に体を動かす理由／C 初参加の不安Q&A
31 逆張り：日付順ではなく「種目ごと」に並べる（自分の種目だけ見返せる＝保存の理由になる・採用）。
1月の決まり（12/14 社長）：参加費1,500円だけ（内訳・当日 現金/PayPay は書かない）・受付証/合言葉は書かない・受付は名前を伝えて払うだけ。
新宿中央公園は駅からの道が「要確認」なので駅・分数を書かない。顔は処理済みの bg を使う。
使い方: cd studio && python3 make_c1225.py"""
import os, shutil, json
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT6 = os.path.join(D, "out", "c1225"); os.makedirs(OUT6, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
BLUE = (21, 101, 192); GRN = (17, 151, 65)
DAY = "2026-12-25"
ORG = (230, 115, 0)


def save6(c, n):
    page_no(c, n)
    p = os.path.join(OUT6, f"{DAY}_carousel_{n:02d}.jpg"); c.convert("RGB").save(p, quality=93)
    shutil.copy(p, MEDIA); return p


def small(r, k=.8):
    return r.resize((int(r.width * k), int(r.height * k)), Image.LANCZOS)



def rows(c, items, y=300, k=.72, gap=-18):
    for dt, tm, vn, col in items:
        r = small(step_row("●", f"{dt}  {tm}", vn, color=col), k); put(c, r, W / 2, y); y += r.height + gap
    return y

# 1 表紙
c = bg("b26_wide", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("保存して見返してね", F(BLACK, 60), NAVY)], h=104))), W / 2, 230)
put(c, fit(shadowed(headline("1月の予定", "保存版", seed=3, size=120))), W / 2, 400)
put(c, fit(shadowed(yellow_band("全部で11回", size=130, seed=7))), W / 2, 690)
put(c, fit(shadowed(pill([text_img("種目ごとにまとめました →", F(BLACK, 48), WHITE)], h=100, bg=TEAL))), W / 2, 930)
save6(c, 1)

# 2 バドミントン
c = bg("b26_court", blur=0, dark=0.6); head(c, "バドミントン", "1月は5回", seed=4)
rows(c, [("1/6(水)", "18:00-21:00", "代々木の杜（JR代々木駅 徒歩5分）", GRN),
         ("1/9(土)", "18:00-21:00", "雑司が谷体育館（副都心線 雑司が谷駅 徒歩約1分）", GRN),
         ("1/15(金)", "13:00-15:00", "代々木の杜（JR代々木駅 徒歩5分）", GRN),
         ("1/20(水)", "18:00-21:00", "代々木の杜（JR代々木駅 徒歩5分）", GRN),
         ("1/28(木)", "18:00-21:00", "まもりやまテラス（新代田駅 徒歩約5分）", GRN)], y=320)
put(c, fit(shadowed(pill([text_img("ラケット貸出あり", F(BLACK, 46), WHITE)], h=96, bg=GRN))), W / 2, 1080)
save6(c, 2)

# 3 卓球
c = bg("tt", blur=0, dark=0.55); head(c, "卓球", "1月は2回", seed=5)
rows(c, [("1/9(土)", "12:20-15:20", "大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE),
         ("1/16(土)", "12:20-15:20", "大久保プラザ（大久保駅・新大久保駅すぐ）", BLUE)], y=380, k=.8)
put(c, fit(shadowed(pill([text_img("ラケット貸出あり", F(BLACK, 46), WHITE)], h=96, bg=BLUE))), W / 2, 900)
save6(c, 3)

# 4 バレー・フットサル
c = bg("play_vb", blur=0, dark=0.6); head(c, "バレー・フットサル", "1回ずつ", seed=6)
rows(c, [("1/10(日)", "16:15-18:15", "バレー＠中野区中部コミュニティプラザ（新中野駅 徒歩9分）", ORG),
         ("1/24(日)", "14:00-16:00", "フットサル＠新宿中央公園", BLUE)], y=380, k=.78)
save6(c, 4)

# 5 野球
c = bg("play_bb", blur=0, dark=0.6); head(c, "野球", "1月は2回", seed=7)
rows(c, [("1/10(日)", "13:00-15:00", "西戸山公園野球場（JR高田馬場駅 徒歩約8分）", BLUE),
         ("1/24(日)", "17:00-19:00", "西戸山公園野球場（JR高田馬場駅 徒歩約8分）", BLUE)], y=380, k=.8)
save6(c, 5)

# 6 受付
c = bg("b26_rackets", blur=0, dark=0.6); head(c, "当日の受付は", "これだけ", seed=8)
y = 360
for i, (t, s) in enumerate([("会場に着いたら受付へ", "主催者のところに行きます"), ("名前を伝える", "申し込んだ名前で大丈夫"),
                            ("参加費1,500円を払う", "ほかの手続きはありません")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN); put(c, r, W / 2, y); y += r.height - 20
save6(c, 6)

# 7 どんな人が
c = bg("floor"); head(c, "どんな人が", "来ている？", seed=9)
y = 340
for i, (t, s) in enumerate([("20〜40代の社会人", "仕事帰り・休日に体を動かしたい人"), ("ほとんどが1人参加", "1人で申し込んでOK"),
                            ("初心者7割・経験者3割くらい", "久しぶりの人も")]):
    r = step_row(i + 1, t, s); put(c, r, W / 2, y); y += r.height + 14
save6(c, 7)

# 8 CTA
c = bg("fut", dark=0.45); head(c, "申し込みは", "公式LINEから", seed=11, y=100)
y = 330
for i, (t, s) in enumerate([("プロフィールのリンクをタップ", "公式LINEに1タップで行けます"), ("行きたい日を選ぶ", "公式LINEから申し込み")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN); put(c, r, W / 2, y); y += r.height - 30
put(c, fit(shadowed(pill([text_img("参加費 1,500円", F(BLACK, 56), NAVY)], h=110))), W / 2, y + 30)
put(c, fit(shadowed(yellow_band("まだまだ募集中！", size=86, seed=12))), W / 2, y + 170)
save6(c, 8)

cap = "保存しておくと、申し込む前に見返せます📌\n\n1月の予定は全部で11回。自分の種目だけ見返せるように、種目ごとにまとめました。\n\n【バドミントン 5回】1/6(水)・1/20(水) 18:00-21:00、1/15(金) 13:00-15:00 は代々木の杜（JR代々木駅から徒歩5分）。1/9(土) 18:00-21:00 は雑司が谷体育館（東京メトロ副都心線 雑司が谷駅から徒歩約1分）。1/28(木) 18:00-21:00 はまもりやまテラス（京王井の頭線 新代田駅から徒歩約5分）。\n\n【卓球 2回】1/9(土)・1/16(土) 12:20-15:20 大久保プラザ（大久保駅・新大久保駅すぐ）。\n\n【バレーボール】1/10(日) 16:15-18:15 中野区中部スポーツ・コミュニティプラザ（丸ノ内線 新中野駅4番出口から徒歩9分）。\n\n【フットサル】1/24(日) 14:00-16:00 新宿中央公園。\n\n【野球 2回】1/10(日) 13:00-15:00・1/24(日) 17:00-19:00 西戸山公園野球場（JR高田馬場駅から徒歩約8分）。\n\n当日の受付は、名前を伝えて参加費1,500円を払うだけ。ほとんどが1人参加で、初心者7割・経験者3割くらい。バドミントン・卓球はラケット貸出あり。\n\n申し込みはプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n#社会人スポーツ #社会人サークル #バドミントン #卓球 #バレーボール #フットサル #野球 #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ"
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)],
           "note": "保存狙いカルーセル（1月の予定 11回・種目別）。studio/make_c1225.py。今週2本目のカルーセル。31 逆張り：日付順でなく種目ごと（採用）。1月の決まり：参加費1,500円だけ・受付証なし・受付は名前を伝えて払うだけ。新宿中央公園は駅・分数なし（要確認のため）。参加費は6・8枚目"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT6)
