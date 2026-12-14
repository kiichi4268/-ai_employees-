"""12/17(木) 18:00 カルーセル「初めてのバドミントン、何に困る？」8枚（保存狙い）
テーマ案：A 初めてのバドで困る事3つ（12/10 卓球版が今週の一番＝閲覧247 の型を種目を変えて・採用）／B 年末の残り6回を曜日で選ぶ／C 何年ぶりの運動、最初の1回チェック
31 逆張り：同じ型の焼き直しに見えないよう、答えを「先に結論の一言」にして困り事は短く（採用）。表紙の色はバド＝緑
12/1 会議：表紙＝問いかけ1行＋数字＋マカスポくん（テーマ1）、1行目に初心者向け（テーマ2）、1枚に1か所だけ手書き風（テーマ23）、共同投稿 @kkbirthday0129（テーマ21）。
参加人数・盛り上がりなど見ていないことは書かない。参加費は画像に書く。流れは必ず（例）、時間は書かない。
使い方: cd studio && python3 make_c1210.py"""
import os, shutil, json, math, random
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT7 = os.path.join(D, "out", "c1217"); os.makedirs(OUT7, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
GRN = (17, 151, 65); BLUE = (21, 101, 192)
DAY = "2026-12-17"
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
c = bg("b26_court", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("初心者7割・1人参加がほとんど", F(BLACK, 50), NAVY)], h=96))), W / 2, 170)
put(c, fit(shadowed(headline("初めてのバド、", "何に困る？", seed=3, size=120))), W / 2, 380)
put(c, fit(shadowed(yellow_band("よくある困り事 3つ", size=104, seed=7))), W / 2, 650)
mascot(c, 300, W - 210, H - 260)
note = hand_note("保存して当日見てね", size=46, seed=3); c.alpha_composite(note, (60, H - 300))
save7(c, 1)

# 2 困り事①
c = bg("b26_rackets", blur=0, dark=0.6); head(c, "困り事①", "ラケットがない", seed=4)
put(c, card(["結論：貸出があります", "買わずに来て大丈夫です", "卓球もラケット貸出あり"], title="答え", color=GRN, fs=52), W / 2, 360)
put(c, fit(shadowed(pill([text_img("持ち物は 着替え・体育館シューズ・飲み物", F(BLACK, 46), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 2)

# 3 困り事②
c = bg("b26_shuttle", blur=0, dark=0.6); head(c, "困り事②", "シャトルに当たらない", seed=5)
put(c, card(["結論：最初は基礎練習から", "ストレッチのあとに打つ練習", "初心者7割・経験者3割くらい"], title="答え", color=GRN, fs=50), W / 2, 360)
put(c, fit(shadowed(pill([text_img("疲れたら休んで大丈夫です", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 3)

# 4 困り事③
c = bg("floor"); head(c, "困り事③", "ダブルスの相手がいない", seed=6)
put(c, card(["結論：1人で申し込んでOK", "ほとんどが1人参加です", "シャッフルゲームで相手が変わります"], title="答え", color=GRN, fs=50), W / 2, 360)
put(c, fit(shadowed(pill([text_img("ペアは当日その場で決まります", F(BLACK, 50), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 4)

# 5 当日の流れ（例）
c = bg("ceiling"); head(c, "当日は", "こんな流れ（例）", seed=7)
y = 330
for i, (t, s) in enumerate([("受付", "参加受付証を見せて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=GRN); put(c, r, W / 2, y); y += r.height - 20
save7(c, 5)

# 6 受付と参加費
c = bg("b26_net", blur=0, dark=0.6); head(c, "会場に着いたら", "見せて払うだけ", seed=8)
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

# 8 CTA：次のバド
c = bg("b26_wide", dark=0.45); head(c, "次のバドミントンは", "年内あと3回", seed=11, y=100)
y = 300
for dt, tm, vn in [("12/24(木)", "18:00-21:00", "まもりやまテラス（新代田駅から徒歩約5分）"),
                   ("12/25(金)", "13:00-15:00", "代々木の杜（JR代々木駅から徒歩5分）"),
                   ("12/29(火)", "13:00-15:00", "港区スポーツセンター（JR田町駅から徒歩約5分）")]:
    r = small(step_row("●", f"{dt}  {tm}", vn, color=GRN), .8); put(c, r, W / 2, y); y += r.height - 4
put(c, fit(shadowed(pill([text_img("参加費 1,500円（当日 現金・PayPay）", F(BLACK, 46), NAVY)], h=100))), W / 2, y + 30)
put(c, fit(shadowed(yellow_band("予約は公式LINEから", size=84, seed=12))), W / 2, y + 160)
mascot(c, 220, W - 170, H - 150)
save7(c, 8)

cap = ("初めてのバドミントン、何に困る？🏸\n保存しておくと、当日の朝に見返せます📌\n\n"
       "① ラケットがない → 貸出があります。買わずに来て大丈夫\n"
       "② シャトルに当たらない → 最初はストレッチと基礎練習から。初心者7割・経験者3割くらい\n"
       "③ ダブルスの相手がいない → ほとんどが1人参加。シャッフルゲームで相手が変わります\n\n"
       "持ち物は、着替え・体育館シューズ・飲み物だけ。疲れたら休んで大丈夫です。\n"
       "受付で参加受付証を見せて、参加費1,500円を払うだけ（当日、現金またはPayPay）。\n\n"
       "次のバドミントン\n・12/24(木) 18:00-21:00｜まもりやまテラス（京王井の頭線 新代田駅から徒歩約5分）\n"
       "・12/25(金) 13:00-15:00｜代々木の杜（JR代々木駅から徒歩5分）\n"
       "・12/29(火) 13:00-15:00｜港区スポーツセンター（JR田町駅東口から徒歩約5分）\n"
       "今週末 12/19(土) 12:20-15:20 は大久保プラザ（大久保駅・新大久保駅すぐ）で卓球です\n\n"
       "予約はプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
       "#バドミントン #バドミントン初心者 #社会人バドミントン #社会人スポーツ #社会人サークル #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)], "collaborators": ["kkbirthday0129"],
           "note": "保存狙い「初めてのバドで困る事3つ」studio/make_c1217.py。12/10 卓球版（今週一番・閲覧247）の型を種目を変えて。31 逆張り：答えを『結論：』の一言から（採用）。背景は処理済み実写（b26_*）"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT7)
