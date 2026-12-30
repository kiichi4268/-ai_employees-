"""下書きの品質を点数にする（監督AI No.30・品質管理部 No.14〜17 が使う）。

CLAUDE.md の絶対ルールと投稿の型に、全部の下書きを機械的に当てて 100点満点で採点する。
減点ごとに「どの社員の担当か」を出すので、いちばん点を落としている社員から直せる。

使い方:
  python3 tools/quality_check.py            # 全部の下書き
  python3 tools/quality_check.py --since 2026-11-11   # その日以降に出るものだけ
  python3 tools/quality_check.py --self-test
  python3 tools/quality_check.py --lv 30   # 品質確認AI（No.17）の LV を指定して採点（ふだんは data/ai_levels.json）
レベルが上がるほど 100点は取りにくくなる（12/25 社長）：LV で基準が厳しくなり、LV5・10・20 で新しい確かめが足される。
終了コード: 重大な減点（絶対ルール違反）があれば 1。
"""
import argparse, datetime, glob, json, os, re, sys
TODAY = datetime.date.today().isoformat()
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POSTS = os.path.join(ROOT, "content", "instagram", "posts")
MEDIA = os.path.join(ROOT, "content", "instagram", "media")

# 会場 → CLAUDE.md の表にあるアクセス（キャプションに会場名が出たら、駅か「DM」があるかを見る）
VENUES = {
    "まもりやまテラス": "新代田", "代々木の杜": "代々木駅", "中部スポーツ・コミュニティプラザ": "新中野",
    "大久保プラザ": "大久保駅", "本町コミュニティセンター": "初台", "巣鴨体育館": "巣鴨駅", "目黒区民センター": "目黒駅",
}
NG = {  # 言葉 → 理由（CLAUDE.md の NG・表記ルール）
    "一律": "参加費に「一律」とは書かない", "ガチ": "ガチ感の表現", "上級者向け": "初心者お断りに見える",
    "経験者限定": "初心者お断りに見える", "出会い": "出会いを連想させる", "ナンパ": "ナンパを連想させる",
    "合コン": "出会いを連想させる", "PayPay": "「当日、現金またはPayPay」は書かない（参加費1,500円だけ）",
    "初心者8割": "表記は「初心者7割・経験者3割くらい」", "初心者6割": "表記は「初心者7割・経験者3割くらい」",
    "いかがでしたか": "AIっぽい言い回し", "ぜひぜひ": "AIっぽい言い回し", "〜しませんか？✨": "AIっぽい言い回し",
}
# AIっぽい言い回し（HUMAN_CRAFT.md の戒律2。1つ −3。「詳しくはDMでお気軽にどうぞ」は決まりの文なので対象外）
AI_PHRASES = ["いかがでしたか", "ぜひ", "素敵な", "充実した", "最高の", "楽しいひととき", "ではないでしょうか",
              "魅力", "ワクワク", "特別な", "盛りだくさん", "心を込めて", "大切な時間", "新しい自分", "一歩を踏み出"]
SIZES = {"carousel": (1080, 1350), "feed": (1080, 1350), "story": (1080, 1920), "reel": (1080, 1920)}

# 減点の担当（ai_employees の No.）
OWNER = {"human": "13 キャプション・16 表現チェック", "caption": "13 キャプション", "ng": "16 表現チェック", "fact": "15 事実確認", "cta": "09 CTA・導線",
         "size": "17 品質確認", "media": "24 投稿管理", "hashtag": "13 キャプション", "note": "25 進行管理",
         "time": "25 進行管理"}


LEVELS = os.path.join(ROOT, "data", "ai_levels.json")


def quality_lv():
    """品質確認AI（No.17）の LV（⭐の中）。data/ai_levels.json の EXP から。無ければ 1。"""
    try:
        exp = json.load(open(LEVELS, encoding="utf-8"))["17"]["exp"]
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from levels import star_lv
        s, lv, _, _ = star_lv(exp)
        return (s - 1) * 100 + lv  # ⭐2 LV1 は 101 として、厳しさは下げない
    except Exception:
        return 1


def rules(lv):
    """LV ごとの基準（上がるほど厳しい・下がらない）。"""
    return {"first": max(20, 41 - lv), "emoji": max(1, 5 - lv // 10), "bullets": max(3, 6 - lv // 10),
            "tags": max(8, 15 - lv // 5), "ai_pt": 3 + lv // 10}


def check_post(p, media_dir=MEDIA, lv=1):
    """1つの下書きを採点する。返り値: (点数, [(減点, 重大か, 担当, 理由)])"""
    R = rules(lv)
    issues = []
    def minus(pt, owner, why, severe=False): issues.append((pt, severe, OWNER[owner], why))
    cap = p.get("caption", "") or ""
    t = p.get("type")
    # 絶対ルール（重大）
    # 本文の URL は Instagram の公式LINE（lin.ee/T93OXDF）だけ書いてよい（12/27 社長「出来るならして欲しい」）
    if re.search(r"https?://|lin\.ee|fanme\.link", re.sub(r"https://lin\.ee/T93OXDF", "", cap)): minus(30, "ng", "本文の URL は公式LINE（https://lin.ee/T93OXDF）だけ", True)
    for w, why in NG.items():
        if w in cap and not (w == "残り" and "残りわずか" not in cap and re.search(r"残り\s*\d", cap) is None):
            minus(20, "ng", f"「{w}」：{why}", True)
    if "1500円" in cap or "1,500 円" in cap: minus(5, "fact", "参加費の表記は「1,500円」")
    if "当日の流れ" in cap and ("（例）" in cap or "(例)" in cap): minus(5, "fact", "当日の流れに「（例）」は付けない（12/25 社長）")
    if "当日の流れ" in cap and re.search(r"\d{1,2}:\d{2}\s*(受付|ストレッチ|試合|片付け)", cap): minus(15, "fact", "当日の流れに時間を書かない", True)
    for v, st in VENUES.items():
        if v in cap and st not in cap and "DM" not in cap: minus(8, "fact", f"会場「{v}」にアクセス（{st}…）がない")
    # 11/12 芝公園野球場（芝公園駅から徒歩約2分）は加藤さん確定。旧ルール「芝公園は未確定」は削除（11/14）
    if "写真" in cap and "過去" not in cap and "イメージ" not in cap and t in ("carousel", "feed"):
        pass
    # 型（キャプションがある種類）
    if t in ("carousel", "feed", "reel"):
        if not cap.strip(): minus(40, "caption", "キャプションが空", True)
        else:
            if "公式LINE" not in cap: minus(15, "cta", "CTA（プロフィールのリンクから公式LINEへ）がない")
            jan_only = re.search(r"(?<![0-9/])1/\d{1,2}\(", cap) and not re.search(r"12/\d{1,2}\(", cap)  # 12/14 社長：1月開催の告知から金額・受付証は書かない
            if jan_only and ("受付証" in cap or "合言葉" in cap or "500円" in cap.replace("1,500円", "") or "1,000円" in cap):
                minus(15, "fact", "1月開催の告知に参加受付証・合言葉・参加費の内訳（500円＋1,000円）を書いている（12/14 社長）", True)
            if "1,500円" not in cap and t != "reel": minus(5, "fact", "参加費（1,500円）がない")
            tags = re.findall(r"#\S+", cap)
            if len(tags) > R["tags"]: minus(5, "hashtag", f"ハッシュタグが多すぎる（{len(tags)}個。LV{lv} は{R['tags']}個まで）")
            if len(tags) < 3: minus(3, "hashtag", "ハッシュタグが少ない（3個以上）")
            if len(cap) > 2200: minus(30, "caption", "キャプションが2,200字を超える（Instagram の上限）", True)
            first = cap.strip().splitlines()[0]
            if len(first) > R["first"]: minus(3, "caption", f"1行目が長い（LV{lv} は{R['first']}字まで。最初の1行で中身が分かるように）")
            if lv >= 10 and not re.search(r"[0-9０-９]", cap): minus(3, "human", "数字が1つもない（LV10〜：日時・人数・分など具体を1つ）")
            if lv >= 20 and not re.search(r"[0-9０-９？?]", first): minus(2, "caption", "1行目に数字か問いがない（LV20〜）")
    # 人間らしさ（HUMAN_CRAFT.md）
    for w in AI_PHRASES:
        if w in cap: minus(R["ai_pt"], "human", f"AIっぽい言い回し「{w}」→ 自分の言葉・具体的な場面に言い換える")
    if lv >= 5:
        ends = re.findall(r"(です|ます)[。！!]", cap)
        if any(ends[k] == ends[k + 1] == ends[k + 2] for k in range(len(ends) - 2)):
            minus(2, "human", "同じ文末が3回続く（LV5〜：言い切り・問いを混ぜる）")
    emo = len(re.findall(r"[\U0001F300-\U0001FAFF\u2600-\u27BF]", cap))
    if emo > R["emoji"]: minus(3, "human", f"絵文字が多い（{emo}個。LV{lv} は{R['emoji']}個まで）")
    bullets = sum(1 for l in cap.splitlines() if l.strip().startswith(("・", "-", "✅", "✔")))
    if bullets > R["bullets"]: minus(3, "human", f"箇条書きが多い（{bullets}行。LV{lv} は{R['bullets']}行まで。文章で語る）")
    if not p.get("note"): minus(2, "note", "note（どのスクリプトで作ったか・改善ID）がない")
    # 素材
    try:
        from PIL import Image
    except ImportError:
        Image = None
    for m in p.get("media", []):
        path = os.path.join(media_dir, m)
        if not os.path.exists(path): minus(40, "media", f"素材がない：{m}", True); continue
        if Image and m.lower().endswith((".jpg", ".jpeg", ".png")) and t in SIZES:
            w, h = Image.open(path).size
            if (w, h) != SIZES[t]: minus(10, "size", f"{m} の大きさ {w}×{h}（{t} は {SIZES[t][0]}×{SIZES[t][1]}）")
    return max(0, 100 - sum(i[0] for i in issues)), issues

# ── 3人の採点（12/25 社長）：15 事実確認・16 表現チェック・17 品質確認。3人とも 100点で出す ──
# 「決まりを破ったら引く」に加えて「良い所が無いと点が入らない（want）」を足す。want は LV が上がるほど重い。
# 12/25 社長：点数を「60点・30点」に合わせる必要はない。大事なのは「今のままでは一生100点は取れない」こと。
# 100点は、作る側（下の MAKER）が作る時に want を先に全部埋めて取る。
GATE_FROM = "2027-01-01"   # 案B（12/25 社長）：12/31 までは出しながら直す。1/1 から3人とも100点でないと出さない
WANT_A, WANT_B = 5.05, 0.152  # 重さ = WANT_A + WANT_B × LV
CHECKERS = {"15": "15 事実確認", "16": "16 表現チェック", "17": "17 品質確認"}
SCENE = ["手元", "汗", "ラケット", "シャトル", "ボール", "受付", "1人", "ひとり", "帰り", "仕事", "昼", "夜", "駅", "初めて",
         "カレー", "スパイス", "席", "画面", "手順", "失敗", "メモ", "コート", "靴", "着替え", "体育館"]
OWN_OF = {"fact": "15", "ng": "16", "human": "16", "caption": "16", "cta": "17", "size": "17", "media": "17",
          "hashtag": "17", "note": "17", "time": "17"}


def weight(lv): return WANT_A + WANT_B * lv


# 12/25 社長「チェックは4つしかないけど、作るのはもっといっぱいいる。協力すれば100点は取れる」
# → want の1つずつに「作る側の担当」を付ける。作る側が作る時に先に埋め、チェックの3人は確かめるだけ。
MAKER = [("日付と曜日", "06 企画立案"), ("時間（", "06 企画立案"), ("駅と徒歩", "15 事実確認・18 素材収集"),
         ("残り人数", "24 投稿管理（イベント状況の人数）"), ("時刻：", "25 進行管理・27 数値分析（data/story_times.json）"), ("1行目", "10 フック"), ("画像の1行目", "10 フック"),
         ("具体", "11 台本・13 キャプション"), ("1文が長い", "13 キャプション"), ("文末", "13 キャプション"),
         ("逆張り", "31 逆張り発想"), ("8枚", "08 構成設計"), ("曲がない", "33 音楽制作・22 動画編集"),
         ("画像の文（text）", "19 画像生成（作った文を下書きに残す）"), ("改善ID", "25 進行管理"),
         ("見た目", "19 画像生成・21 字幕作成"), ("どこで確かめた", "15 事実確認"), ("何日の分", "24 投稿管理"), ("制作メモ", "18〜23・33 の作る係（studio/brief.py）")]


def maker_of(why):
    return next((m for k, m in MAKER if k in why), "30 監督が割り振る")


def wants(p):
    """良い所が無い時の減点（重さ1あたり）。返り値 {担当: [(点, 理由)]}"""
    cap, note, t = p.get("caption", "") or "", p.get("note", "") or "", p.get("type")
    w = {"15": [], "16": [], "17": []}
    if t in ("carousel", "feed", "reel"):
        if not re.search(r"\d{1,2}/\d{1,2}\(", cap): w["15"].append((6, "日付と曜日（例 1/9(土)）がない"))
        if not re.search(r"\d{1,2}:\d{2}\s*[-〜~]\s*\d{1,2}:\d{2}", cap): w["15"].append((5, "時間（13:00-15:00 の形）がない"))
        if not ("駅" in cap and "徒歩" in cap): w["15"].append((5, "会場の駅と徒歩分数がない"))
        if not re.search(r"参加枠|募集中|残り\s*\d|あと\s*\d", cap): w["15"].append((3, "残り人数か「まだ参加枠あります」がない"))
        first = cap.strip().splitlines()[0] if cap.strip() else ""
        if not re.search(r"[0-9０-９？?]", first): w["16"].append((5, "1行目に数字か問いがない"))
        if sum(1 for s in SCENE if s in cap) < 2: w["16"].append((5, "その場の具体（手元・汗・帰り道など）が2つない"))
        sents = [s for s in re.split(r"[。！!？?\n]", cap) if s.strip() and not s.strip().startswith("#")]
        if sents and sum(map(len, sents)) / len(sents) > 30: w["16"].append((3, "1文が長い（平均30字まで）"))
        ends = re.findall(r"(です|ます)[。！!]", cap)
        if any(ends[k] == ends[k + 1] == ends[k + 2] for k in range(len(ends) - 2)): w["16"].append((3, "同じ文末が3回続く"))
        if t == "carousel" and len(p.get("media", [])) != 8: w["17"].append((5, "カルーセルが8枚でない"))
    if t == "story":
        if not p.get("text"):
            w["15"].append((6, "画像の文（text）が下書きに無く、日時・会場・参加費を確かめられない"))
            w["16"].append((6, "画像の文（text）が下書きに無く、言い回しを確かめられない"))
        else:
            tx = p["text"]
            if not re.search(r"[0-9０-９？?]", tx.splitlines()[0]): w["16"].append((5, "画像の1行目に数字か問いがない"))
            if sum(1 for s_ in SCENE if s_ in tx) < 1: w["16"].append((4, "画像の文にその場の具体がない"))
        if not re.search(r"\d{1,2}/\d{1,2}", note): w["15"].append((4, "note に何日の分か（日付）がない"))
        if all(not m.lower().endswith(".mp4") for m in p.get("media", [])): w["17"].append((8, "曲がない（ストーリーは①②③全部に曲・12/25 社長）"))
    if t == "story":
        bp = p.get("brief")
        if not bp: w["17"].append((6, "制作メモ（brief）が無い＝作る係が書いていない（12/25 社長）"))
        else:
            try:
                sys.path.insert(0, os.path.join(ROOT, "studio")); from brief import check as bcheck
                miss = bcheck(json.load(open(os.path.join(ROOT, bp), encoding="utf-8")))
                for r_, why_ in miss: w["17"].append((4, f"制作メモの空き：{r_} {why_}"))
            except Exception as e:
                w["17"].append((6, f"制作メモが読めない（{type(e).__name__}）"))
    ledger(p, w)
    if not re.search(r"シート|イベント状況|確認|社長", note): w["15"].append((3, "note に事実をどこで確かめたかがない"))
    if not re.search(r"逆張り|31", note): w["16"].append((5, "note に 31 逆張りの別の角度がない"))
    if not re.search(r"改善[:：]?K-|改善", note): w["17"].append((3, "note に改善ID（改善:K-00X）がない"))
    if not re.search(r"見た目|型|フォント|色", note): w["17"].append((3, "note に見た目で直した所がない"))
    return w


def _data(name):
    try: return json.load(open(os.path.join(ROOT, "data", name), encoding="utf-8"))
    except Exception: return {}


def ledger(p, w):
    """台帳（data/）とくらべる（12/25 社長：会場は公式で・残り人数は分かる時は書く・時刻は固定しない）。"""
    body = (p.get("caption") or "") + "\n" + (p.get("text") or ""); note = p.get("note") or ""
    # 14 会場のアクセス：書いた駅が台帳で公式に確かめた物か
    for v, d in _data("venues.json").items():
        if v.startswith("_") or not isinstance(d, dict): continue
        names = [v, v.replace("まもりやま", "まもり山"), v.replace("スポーツ・", "")]
        if not any(n in body for n in names): continue
        for k in d.get("keys", []):
            if k not in body or "徒歩" not in body and "すぐ" not in body: continue
            if d["status"] != "official":
                w["15"].append((4, f"駅と徒歩：{v} のアクセスが公式で確かめられていない（{d['status']}・data/venues.json）"))
            else:
                m = re.search(re.escape(k) + r"[^\n]{0,14}?徒歩約?(\d+)", body)
                if m and d.get("minutes", {}).get(k) and m.group(1) != d["minutes"][k]:
                    w["15"].append((6, f"駅と徒歩：{v} の {k} からの分数が公式（{d['minutes'][k]}分）と違う"))
                if re.search(re.escape(k) + r"[^\n]{0,6}?すぐ", body) and d.get("minutes", {}).get(k, "1") not in ("1", "2"):
                    w["15"].append((6, f"駅と徒歩：{v} を「{k}…すぐ」と書いている（公式は徒歩{d['minutes'][k]}分・12/30）"))
            break
    # 6.5 中止・募集終了（12/26 社長：イベント状況の「手動の切り替え」）：その回を告知していたら出さない
    for e in _data("event_status.json").get("events", []):
        if not e.get("stop"): continue
        y, m, d = e["date"].split("-")
        if re.search(rf"(?<!\d){int(m)}/{int(d)}(?!\d)", body):
            w["15"].append((100, f"中止：{int(m)}/{int(d)} {e['sport']} は「{e['stop']}」なのに告知している（イベント状況）"))
    # 6.6 日程はシート「イベント状況」と同じか（12/26 社長「スプレッドシートから読むようになっていないの？」）
    evd = {}
    for e in _data("event_status.json").get("events", []):
        evd.setdefault(e["date"], []).append(e)
    today, seen = __import__("datetime").date.today(), set()
    for mm in re.finditer(r"(?<![\d/])(\d{1,2})/(\d{1,2})(?:\(([月火水木金土日])\))?(?:[^\n]{0,12}?(\d{1,2}:\d{2}))?", body):
        m, d, wd, tm = int(mm.group(1)), int(mm.group(2)), mm.group(3), mm.group(4)
        if (m, d, wd, tm) in seen: continue
        seen.add((m, d, wd, tm))
        if not (1 <= m <= 12 and 1 <= d <= 31): continue
        y = today.year + (1 if m < today.month - 2 else 0)
        try: day = __import__("datetime").date(y, m, d)
        except ValueError: continue
        if wd and "月火水木金土日"[day.weekday()] != wd:
            w["15"].append((30, f"曜日：{m}/{d} は{'月火水木金土日'[day.weekday()]}曜なのに（{wd}）と書いている"))
        evs = evd.get(day.isoformat(), [])
        if tm and evs and not any(e.get("start") and tm.zfill(5) == e["start"].zfill(5) for e in evs):
            if any(e["sport"][:2] in body or e["venue"][:3] in body for e in evs):
                w["15"].append((30, f"時間：{m}/{d} {tm} はシート「イベント状況」の開始（{'・'.join(e['start'] for e in evs)}）と違う"))
    # 6 残り人数：イベント状況で分かる時は数を書く
    dm = re.match(r"(\d{4}-\d{2}-\d{2})", p.get("id", ""))
    evs = [e for e in _data("event_status.json").get("events", []) if dm and e["date"] == dm.group(1) and e.get("left") is not None]
    for e in evs:
        if e["sport"][:2] not in body and e["venue"][:3] not in body: continue
        n = re.search(r"(?:残り|あと)\s*(\d+)", body)
        if e["left"] <= 0 and re.search(r"参加枠|募集中", body):
            w["15"].append((10, f"残り人数：{e['date']} {e['sport']} は満員なのに「参加枠あります」"))
        elif n and int(n.group(1)) != e["left"]:
            w["15"].append((8, f"残り人数：書いた数 {n.group(1)} がイベント状況（残り {e['left']}）と違う"))
        elif not n and e["left"] > 0:
            w["16"].append((3, f"残り人数：{e['sport']} は残り {e['left']} 人と分かるのに書いていない"))
    # 13 時刻：数字で選んだ時刻（data/story_times.json）以外は理由を1行
    if p.get("type") == "story":
        tm = re.search(r"story-(\d{2})(\d{2})", p.get("id", ""))
        st = _data("story_times.json")
        ok = set(st.get("base", [])) | {x["time"] for x in st.get("extra", [])}
        if tm and ok and f"{tm.group(1)}:{tm.group(2)}" not in ok and not re.search(r"時刻[:：]", note):
            w["17"].append((3, f"時刻：{tm.group(1)}:{tm.group(2)} は数字で選んだ時刻（data/story_times.json）に無いのに note に「時刻：理由」がない"))


def lv_of(no):
    try:
        exp = json.load(open(LEVELS, encoding="utf-8"))[no]["exp"]
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from levels import star_lv
        s, lv, _, _ = star_lv(exp)
        return (s - 1) * 100 + lv
    except Exception:
        return 1


def three(p, lvs, media_dir=MEDIA):
    """3人それぞれの点数。返り値 {担当: (点数, [理由])}"""
    out = {}
    W = wants(p)
    for no in CHECKERS:
        lv = lvs[no]
        _, iss = check_post(p, media_dir, lv=lv)
        pts, why = 0.0, []
        for pt, sv, ow, rs in iss:
            key = next((k for k, v in OWNER.items() if v == ow), "note")
            if OWN_OF.get(key) == no: pts += pt; why.append(f"-{pt} {rs}")
        for pt, rs in W[no]:
            d = round(pt * weight(lv), 1); pts += d; why.append(f"-{d} {rs}（作る側：{maker_of(rs)}）")
        out[no] = (max(0, round(100 - pts)), why)
    return out


def report3(posts, lvs, show=8):
    tot = {no: [] for no in CHECKERS}; worst = []
    for p in posts:
        r = three(p, lvs)
        for no, (s, why) in r.items(): tot[no].append(s)
        worst.append((min(s for s, _ in r.values()), p["id"], r))
    print("3人の採点（12/25 社長・3人とも100点で出す／" + ("今は案B：出しながら直す" if TODAY < GATE_FROM else "100点でないと出さない") + "）")
    for no, name in CHECKERS.items():
        v = tot[no]; avg = sum(v) / len(v) if v else 0
        print(f"  {name}（LV{lvs[no]}）：平均 {avg:.1f}点・100点 {sum(1 for x in v if x == 100)}/{len(v)}件")
    worst.sort()
    for m, pid, r in worst[:show]:
        print(f"  ▼ {pid}：" + "／".join(f"{CHECKERS[no][:2]} {s}点" for no, (s, _) in r.items()))
        for no, (s, why) in r.items():
            for w_ in why[:3]: print(f"      {CHECKERS[no]}：{w_}")
    return all(all(x == 100 for x in v) for v in tot.values())


def load(since=None):
    out = []
    for f in sorted(glob.glob(os.path.join(POSTS, "*.json"))):
        p = json.load(open(f, encoding="utf-8"))
        if since and p.get("scheduled_at", "")[:10] < since: continue
        out.append(p)
    return out


def report(posts, lv=1):
    scores, owners, severe = [], Counter(), 0
    lines = []
    for p in posts:
        s, iss = check_post(p, lv=lv); scores.append(s)
        for pt, sv, ow, why in iss:
            owners[ow] += pt; severe += sv
            lines.append(f"  -{pt:>2} {'【重大】' if sv else ''}{p['id']}：{why}（担当 {ow}）")
    avg = sum(scores) / len(scores) if scores else 0
    print(f"品質チェック（品質確認AI LV{lv}・1行目{rules(lv)['first']}字まで）：下書き {len(posts)}件・平均 {avg:.1f}点・重大 {severe}件")
    print("\n".join(lines) if lines else "  減点なし")
    if owners:
        print("減点の多い担当：" + "／".join(f"{o} -{n}" for o, n in owners.most_common(3)))
    return avg, severe


def self_test():
    import tempfile
    from PIL import Image
    d = tempfile.mkdtemp(); Image.new("RGB", (1080, 1350)).save(os.path.join(d, "a.jpg"))
    good = {"id": "g", "type": "feed", "media": ["a.jpg"], "note": "x",
            "caption": "今日 11/14(土) バド開催\n📍まもりやまテラス（新代田駅から徒歩約5分）\n参加費1,500円\nプロフィールのリンクから公式LINEへ\n#a #b #c"}
    s, iss = check_post(good, d); assert s == 100, iss
    bad = dict(good, caption="ナンパOK！参加費は一律1500円 https://lin.ee/x 当日の流れ 13:00 受付", media=["none.jpg"])
    s, iss = check_post(bad, d); assert s == 0 and sum(i[1] for i in iss) >= 4, iss
    small = dict(good); Image.new("RGB", (800, 800)).save(os.path.join(d, "b.jpg")); small["media"] = ["b.jpg"]
    s, iss = check_post(small, d); assert s == 90, iss
    ai = dict(good, caption=good["caption"] + "\nぜひ素敵な時間を！")
    s, iss = check_post(ai, d); assert s == 94, iss
    hard = dict(good, caption="今日はバド。ゆっくり汗をかく回にします\n📍まもりやまテラス（新代田駅から徒歩約5分）\n参加費1,500円\nプロフィールのリンクから公式LINEへ\n#a #b #c")
    s1, _ = check_post(hard, d, lv=1); s30, _ = check_post(hard, d, lv=30)
    assert s1 == 100 and s30 < 100, (s1, s30)
    assert all(rules(lv + 1)[k] <= rules(lv)[k] for lv in range(1, 300) for k in ("first", "emoji", "bullets", "tags"))
    lo = three(good, {"15": 3, "16": 3, "17": 3}, d); hi = three(good, {"15": 30, "16": 30, "17": 30}, d)
    assert all(hi[k][0] <= lo[k][0] for k in CHECKERS), (lo, hi)
    print("self-test: 3人の採点は LV30 のほうが LV3 より低いか同じ（想定どおり）")
    print("self-test: 良い下書き100点・違反だらけ0点・大きさ違い90点・AIっぽい言い回し94点・LV30 は同じ下書きでも100点にならない すべて想定どおり")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--since"); ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--lv", type=int)
    a = ap.parse_args()
    if a.self_test: self_test(); sys.exit(0)
    posts = load(a.since)
    avg, severe = report(posts, a.lv or quality_lv())
    lvs = {no: (a.lv or lv_of(no)) for no in CHECKERS}
    all100 = report3(posts, lvs)
    # 案B（12/25 社長）：12/31 までは重大だけで止める。2027-01-01 から3人とも100点でないと止める
    sys.exit(1 if severe or (TODAY >= GATE_FROM and not all100) else 0)
