"""12/24(木)・12/25(金) 開催日の朝のフィード「今日開催・まだ参加者募集中！」各1枚 1080x1350（人が写らない背景）。型は make_f1114.py
使い方: cd studio && python3 make_f1224.py"""
import os, shutil, json
from make_c1105 import *

MEDIA = os.path.join(D, "..", "content", "instagram", "media"); POSTS = os.path.join(D, "..", "content", "instagram", "posts"); GREEN = (17, 151, 65)
EV = [("2026-12-24", "12/24(木)", "18:00-21:00", "まもりやまテラス", "新代田駅から徒歩約5分", "京王井の頭線 新代田駅から徒歩約5分", "今夜は仕事帰りにそのまま。", "2026-12-24T10:30:00+09:00"),
      ("2026-12-25", "12/25(金)", "13:00-15:00", "代々木の杜", "JR代々木駅から徒歩5分", "JR代々木駅から徒歩5分", "お昼の2時間、体を動かしませんか。", "2026-12-25T08:30:00+09:00")]
for day, md, tm, place_, acc, acc_long, lead, at in EV:
    c = bg("court", blur=2, dark=0.42)
    put(c, fit(shadowed(pill([text_img(f"今日 {md}", F(BLACK, 64), WHITE)], h=112, bg=RED))), W / 2, 120)
    put(c, fit(shadowed(headline("バドミントン", "開催します", seed=3, size=120))), W / 2, 270)
    put(c, fit(shadowed(yellow_band("まだ参加者募集中！", size=120, seed=7))), W / 2, 540)
    put(c, card([tm, place_, acc, "参加費1,500円"], title=f"{md} バドミントン", color=GREEN, fs=44, gap=10), W / 2, 730)
    put(c, fit(shadowed(pill([text_img("1人参加・初心者歓迎／ラケット貸出あり", F(BLACK, 44), NAVY)], h=88, bg=YEL))), W / 2, 1215)
    h = text_img("@macachette_sports", F(BOLD, 34), WHITE); c.alpha_composite(h, (W - h.width - 40, 40))
    name = f"{day}_feed_01.jpg"; p = os.path.join(D, "out", name); c.convert("RGB").save(p, quality=93); shutil.copy(p, MEDIA)
    cap = (f"今日 {md} {tm}、バドミントンです🏸\n\n{lead}\nまだ参加者募集中です。\n\n📍{place_}（{acc_long}）\n💰参加費1,500円（当日、現金またはPayPay）\n🏸ラケット貸出あり\n\n"
           "ほとんどが1人参加で、初心者7割・経験者3割くらい。\n当日の流れ（例）：受付 → ストレッチ・基礎練習 → シャッフルゲーム（試合）→ 片付け → 解散\n\n"
           "申し込みはプロフィールのリンクから公式LINEへ（LINEで @827lnqaq を検索でもOK）\nわからないことはDMでお気軽にどうぞ\n\n"
           "#社会人スポーツ #社会人サークル #バドミントン #1人参加 #初心者歓迎 #東京スポーツ #マカシェットスポーツ")
    json.dump({"id": f"{day}-feed-01", "type": "feed", "scheduled_at": at, "caption": cap, "media": [name],
               "note": "開催日の朝のフィード（CLAUDE.md 4章・11/14 から抜けていたので 12/24 に戻す）。studio/make_f1224.py"},
              open(os.path.join(POSTS, f"{day}-feed-01.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("ok", name)
