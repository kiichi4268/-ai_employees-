"""1/1(金) 18:00 カルーセル「今年こそ運動を始めたい人の不安3つ」8枚（保存狙い）
テーマ案：A 今年こそ運動を始めたい人の不安3つ（採用）／B 1月の種目えらび／C 新年の予定まとめ（12/28 レポートと重なるので不採用）
31 逆張り：「新年の抱負」「明けましておめでとう」で始めず、続かない不安から入る（採用）
決まり：参加費1,500円だけ／受付は名前を伝えて払うだけ／流れに時間なし／駅は公式で確かめた会場だけ。見ていない事は書かない。
使い方: cd studio && python3 make_c0101.py"""
import os, shutil, json, math, random
from make_c1105 import *
import make_week1 as _w1
from tools import people_bg
people_bg.register(_w1)

OUT7 = os.path.join(D, "out", "c0101"); os.makedirs(OUT7, exist_ok=True)
MEDIA = os.path.join(D, "..", "content", "instagram", "media")
GRN = (17, 151, 65); BLUE = (21, 101, 192)
DAY = "2027-01-01"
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


# 1 表紙
c = bg("b26_court", blur=0, dark=0.5)
put(c, fit(shadowed(pill([text_img("初心者7割・1人参加がほとんど", F(BLACK, 50), NAVY)], h=96))), W / 2, 170)
put(c, fit(shadowed(headline("今年こそ運動、", "でも不安？", seed=3, size=120))), W / 2, 380)
put(c, fit(shadowed(yellow_band("よくある不安 3つ", size=104, seed=7))), W / 2, 650)
mascot(c, 300, W - 210, H - 260)
note = hand_note("保存して1月に見てね", size=46, seed=3); c.alpha_composite(note, (60, H - 300))
save7(c, 1)

# 2 不安①
c = bg("play_gym", blur=0, dark=0.6); head(c, "不安①", "何年も運動してない", seed=4)
put(c, card(["最初はストレッチと基礎練習から", "初心者7割・経験者3割くらい", "疲れたら休んで大丈夫"], title="答え", color=BLUE, fs=50), W / 2, 360)
put(c, fit(shadowed(pill([text_img("持ち物は 着替え・体育館シューズ・飲み物", F(BLACK, 46), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 2)

# 3 不安②
c = bg("floor"); head(c, "不安②", "1人で行って浮かない？", seed=5)
put(c, card(["ほとんどが1人参加です", "20〜40代の社会人が中心", "試合はシャッフルゲームで相手が変わる"], title="答え", color=BLUE, fs=48), W / 2, 360)
put(c, fit(shadowed(pill([text_img("1人で申し込んでOK", F(BLACK, 54), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 3)

# 4 不安③
c = bg("tt", blur=0, dark=0.6); head(c, "不安③", "道具を持っていない", seed=6)
put(c, card(["バドミントン・卓球はラケット貸出あり", "買わずに来て大丈夫", "まずは1回、ためしに"], title="答え", color=BLUE, fs=48), W / 2, 360)
put(c, fit(shadowed(pill([text_img("お金は参加費1,500円だけ", F(BLACK, 52), NAVY)], h=104, bg=YEL))), W / 2, 880)
save7(c, 4)

# 5 当日の流れ
c = bg("ceiling"); head(c, "当日は", "こんな流れ", seed=7)
y = 330
for i, (t, s) in enumerate([("受付", "名前を伝えて参加費を払う"), ("ストレッチ・基礎練習", "体をほぐしてから"),
                            ("シャッフルゲーム", "メンバーを入れ替えて試合"), ("片付け → 解散", "終わったらそのまま解散")]):
    r = step_row(i + 1, t, s, color=BLUE, sub_size=46, sub_color=NAVY); put(c, r, W / 2, y); y += r.height - 20
save7(c, 5)

# 6 種目えらび
c = bg("court"); head(c, "1月は", "5種目から選べる", seed=8)
y = 330
for i, (t, s) in enumerate([("バドミントン", "1/6・1/9・1/15・1/20"), ("卓球", "1/9・1/16"), ("バレーボール", "1/10"),
                            ("野球", "1/10・1/24"), ("フットサル", "1/24")]):
    r = small(step_row(i + 1, t, s, color=GRN, sub_size=46, sub_color=NAVY), .84); put(c, r, W / 2, y); y += r.height - 16
save7(c, 6)

# 7 申し込みから当日まで
c = bg("play_vb", blur=0, dark=0.6); head(c, "申し込みは", "2ステップ", seed=9)
y = 360
for i, (t, s) in enumerate([("公式LINEから申し込む", "プロフィールのリンクから1タップ"), ("当日、受付で名前を伝える", "参加費1,500円を払うだけ")]):
    r = step_row(i + 1, t, s, color=LINE_GREEN, sub_size=46, sub_color=NAVY); put(c, r, W / 2, y); y += r.height - 10
save7(c, 7)

# 8 CTA
c = bg("fut", dark=0.45); head(c, "最初の1回は", "1/6(水) バド", seed=11, y=100)
put(c, card(["1/6(水) 18:00-21:00", "代々木の杜", "南新宿駅から徒歩5分", "まだ参加枠あります"], title="今年最初", color=GRN, fs=54), W / 2, 420)
put(c, fit(shadowed(yellow_band("申し込みは公式LINEから", size=84, seed=12))), W / 2, 940)
mascot(c, 220, W - 170, H - 150)
save7(c, 8)

cap = ("今年こそ運動を始めたい。でも、ちょっと不安🏸🏓\n保存しておくと、申し込む前に見返せます📌\n\n"
       "何年も運動していなくても、最初はストレッチと基礎練習から。初心者7割・経験者3割くらいで、疲れたら休んで大丈夫です。"
       "ほとんどが1人参加で、試合はシャッフルゲームなので相手が毎回変わります。"
       "バドミントンと卓球はラケットの貸出があるので、買わずに来て大丈夫。持ち物は着替え・体育館シューズ・飲み物だけです。\n\n"
       "当日は 受付 → ストレッチ・基礎練習 → シャッフルゲーム（試合）→ 片付け → 解散。\n受付で名前を伝えて、支払うだけ。参加費1,500円です。\n\n"
       "今年最初の回は 1/6(水) 18:00-21:00 バドミントン｜代々木の杜（小田急線 南新宿駅から徒歩5分）\n1月はバドミントン・卓球・バレー・野球・フットサルの5種目で開きます。\n\n"
       "申し込みは公式LINEから👇\nhttps://lin.ee/T93OXDF\n（押せない時はプロフィールのリンクから。LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
       "#運動不足解消 #社会人スポーツ #社会人サークル #1人参加 #初心者歓迎 #バドミントン #卓球 #東京スポーツ #マカシェットスポーツ")
json.dump({"id": f"{DAY}-carousel-01", "type": "carousel", "scheduled_at": f"{DAY}T18:00:00+09:00", "caption": cap,
           "media": [f"{DAY}_carousel_{n:02d}.jpg" for n in range(1, 9)], "collaborators": ["kkbirthday0129"],
           "note": "保存狙い「今年こそ運動を始めたい人の不安3つ」studio/make_c0101.py。今週2本目のカルーセル。12/10 の『困る事3つ』の型（表紙＝問いかけ＋数字＋マカスポくん）。31 逆張り：新年のあいさつで始めず不安から（採用）。キャプションは箇条書きを減らして文章で（品質確認 LV4）"},
          open(os.path.join(D, "..", "content", "instagram", "posts", f"{DAY}-carousel-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok", OUT7)
