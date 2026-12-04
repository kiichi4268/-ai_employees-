"""6週目（12/7〜12/13）ストーリー 8:00・12:00 の各3本（画像→動画→画像）。12/4 金曜21:30 の回。make_week5.py と同じ形。
- 今週の開催：12/12(土) 15:00 バド まもり山テラス（新代田駅 徒歩約5分）・12/13(日) 18:00 バド 巣鴨体育館（巣鴨駅・大塚駅 徒歩約10分）
- QR は 12:00 の③だけ（K7 のまま）。8:00 の③は次の開催か質問の答え
- 31 逆張り：「バドが続く週」を逆手に「同じ種目2回＝1回目で慣れて2回目で楽しむ」の角度を入れる（12/9・12/11）
使い方: cd studio && python3 make_week6.py [1207 ...]
"""
import os, sys, shutil, json
from make_week4 import FB3, MV, FEE, montage, make_video, as_video, add_music, music_for, qr_line, MEDIA, POSTS, D

OUT = os.path.join(D, "out", "week6"); os.makedirs(OUT, exist_ok=True)
Q = "予約はLINEから・参加費1,500円（当日）"
W = {
 "1207": {"0800": (FB3("b26_court", ["今週末は、", "バド2回。"], "土15:00 まもり山・日18:00 巣鴨", mark="2回", seed=401),
                   MV(["b26_wide", "b26_court", "b26_net"], "今週末、バド2回。", ["土 15:00 新代田駅 徒歩約5分", "日 18:00 巣鴨駅 徒歩約10分"]),
                   FB3("ceiling", ["土曜は昼、", "日曜は夜。"], "12/12(土) 15:00・12/13(日) 18:00", mark="昼と夜", seed=402)),
          "1200": (FB3("floor", ["1人で行くの、", "ちょっと不安？"], "ほとんどが1人参加です", mark="1人", seed=403),
                   MV(["b26_wide", "b26_court", "b26_net"], "ほとんど1人参加。", ["初心者7割・経験者3割くらい", "疲れたら休んでOK"]), "今週末の" + Q)},
 "1208": {"0800": (FB3("b26_net", ["土曜の午後、", "空いてますか？"], "12/12(土) 15:00-17:00 まもり山テラス", mark="土曜", seed=411),
                   MV(["b26_court", "b26_wide", "b26_net"], "土曜15時、バド。", ["まもり山テラス", "新代田駅から徒歩約5分"]),
                   FB3("b26_wide", ["日曜の夜は、", "巣鴨でバド。"], "12/13(日) 18:00-21:00 巣鴨体育館", mark="巣鴨", seed=412)),
          "1200": (FB3("b26_rackets", ["ラケット、", "持ってなくてOK。"], "バドミントンは貸出あり", mark="OK", seed=413),
                   MV(["b26_rackets", "b26_shuttle", "b26_wide"], "道具は、貸出あり。", ["着替え・シューズ・飲み物だけ", "まだ参加枠あります"]), Q)},
 "1209": {"0800": (FB3("b26_court", ["2回あるなら、", "2回とも来ても。"], "1回目で慣れて、2回目で楽しむ", mark="2回", seed=421),
                   MV(["b26_wide", "b26_court", "b26_net"], "土も日も、バド。", ["土 15:00 まもり山テラス", "日 18:00 巣鴨体育館"]),
                   FB3("floor", ["初めてでも", "大丈夫？"], "初心者7割・経験者3割くらいです", mark="大丈夫", seed=422)),
          "1200": (FB3("b26_shuttle", ["持ち物は、", "3つだけ。"], "着替え・体育館シューズ・飲み物", mark="3つ", seed=423),
                   MV(["b26_shuttle", "b26_rackets", "b26_wide"], "持ち物は、3つだけ。", ["着替え・シューズ・飲み物", "ラケット貸出あり"]), Q)},
 "1210": {"0800": (FB3("b26_wide", ["週末の予定、", "もう決まった？"], "土15:00 まもり山・日18:00 巣鴨", mark="週末", seed=431),
                   MV(["b26_net", "b26_wide", "b26_court"], "週末はバドで。", ["12/12(土) 15:00-17:00", "12/13(日) 18:00-21:00"]),
                   FB3("ceiling", ["来週は、", "卓球もあります。"], "12/19(土) 12:20 大久保プラザ", mark="卓球", seed=432)),
          "1200": (FB3("floor", ["当日の流れ", "（例）"], "受付→基礎練習→試合→片付け", mark="流れ", seed=433),
                   MV(["b26_wide", "b26_court", "b26_net"], "当日の流れ（例）", ["受付 → ストレッチ・基礎練習", "→ シャッフルゲーム → 解散"]), Q)},
 "1211": {"0800": (FB3("b26_court", ["明日の午後は、", "バドミントン。"], "12/12(土) 15:00 まもり山テラス", mark="明日", seed=441),
                   MV(["b26_wide", "b26_court", "b26_net"], "明日15時、バド。", ["新代田駅から徒歩約5分", "まだ参加枠あります"]),
                   FB3("b26_rackets", ["土曜で慣れたら、", "日曜も。"], "12/13(日) 18:00 巣鴨体育館", mark="日曜も", seed=442)),
          "1200": (FB3("b26_wide", ["仕事のあと、", "週末の予定を。"], "初心者7割・経験者3割くらい", mark="週末", seed=443),
                   MV(["b26_net", "b26_wide", "b26_court"], "金曜の次は、土曜の午後。", ["12/12 15:00 まもり山", "12/13 18:00 巣鴨"]), "明日の" + Q)},
 "1212": {"0800": (FB3("b26_court", ["今日の午後は、", "バドミントン。"], "15:00-17:00 新代田駅から徒歩約5分", mark="今日", seed=451),
                   MV(["b26_wide", "b26_court", "b26_net"], "今日15時、バド。", ["まもり山テラス", "まだ参加枠あります"]),
                   FB3("floor", ["明日の夜も、", "バドです。"], "12/13(日) 18:00 巣鴨駅 徒歩約10分", mark="明日", seed=452)),
          "1200": (FB3("b26_wide", ["疲れたら、", "休んで大丈夫。"], "ほとんどが1人参加です", mark="休んで", seed=453),
                   MV(["b26_court", "b26_net", "b26_wide"], "今日の午後、まもり山で。", ["15:00-17:00", "ラケット貸出あり"]), "今日の" + Q)},
 "1213": {"0800": (FB3("b26_net", ["今日の夜は、", "巣鴨でバド。"], "18:00-21:00 巣鴨駅・大塚駅 徒歩約10分", mark="今日", seed=461),
                   MV(["b26_wide", "b26_court", "b26_net"], "今日18時、バド。", ["巣鴨体育館", "まだ参加枠あります"]),
                   FB3("tt", ["次の週末は、", "卓球。"], "12/19(土) 12:20 大久保プラザ", mark="卓球", seed=462)),
          "1200": (FB3("b26_rackets", ["日曜の夜、", "汗をかいて帰る。"], "初心者7割・経験者3割くらい", mark="日曜", seed=463),
                   MV(["b26_court", "b26_net", "b26_wide"], "今日の夜、巣鴨で。", ["18:00-21:00", "ラケット貸出あり"]), "今日の" + Q)},
}

def post(day, tm, k, name):
    mm, dd = ("11", day[2:]) if day.startswith("11") else ("12", day[2:])
    pid = f"2026-{mm}-{dd}-story-{tm}-{k}"
    note = f"6週目ストーリー {mm}/{dd} {tm[:2]}:{tm[2:]} の{k}本目。studio/make_week6.py（新しい並べ方・K7：QR は 12:00 だけ／8:00 の③は QR なし・参加費は画像内）。改善:K-003・逆張り:2回とも"
    json.dump({"id": pid, "type": "story", "scheduled_at": f"2026-{mm}-{dd}T{tm[:2]}:{tm[2:]}:00+09:00", "caption": "", "media": [name], "note": note},
              open(os.path.join(POSTS, pid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return mm, dd


if __name__ == "__main__":
    for day in (sys.argv[1:] or list(W)):
        dd_ = os.path.join(OUT, day); os.makedirs(dd_, exist_ok=True)
        for tm, (a, b, c) in W[day].items():
            p1, p2, p3 = (os.path.join(dd_, f"{day}_{tm}_{k}.{e}") for k, e in ((1, "jpg"), (2, "mp4"), (3, "jpg")))
            a[0](**a[1]).save(p1, quality=93)
            montage(path=p2, **b[1]); n, s = music_for(tm, day); add_music(p2, n, start=s)
            if isinstance(c, tuple): c[0](**c[1]).save(p3, quality=93)
            else: qr_line("予約は", "公式LINEから", c, p3, bg="floor")
            for k, p in ((1, p1), (2, p2), (3, p3)):
                mm = "11" if day.startswith("11") else "12"
                name = f"2026-{mm}-{day[2:]}_story_{tm}_{k}" + os.path.splitext(p)[1]
                shutil.copy(p, os.path.join(MEDIA, name)); post(day, tm, k, name)
        print("done", day, flush=True)
