"""Muse の出し忘れ（12/29 会議 テーマ2「Muse が動くたびに読み取って、ずれを無くす」）

シート「Muse投稿リスト」「Muse投稿リスト_AI」で、投稿予定の時刻を1時間すぎても「未投稿」のままの行を探す。
X は社長が出すので数えない（Muse には見えない）。3日より前の物は「見送り」とみなして数えない。
夜中の見回り（tools/night.py patrol・3:00）が使う。トークンは使わない。

使い方:
  python3 tools/muse_late.py            # シートを読んで出す（GOOGLE_SERVICE_ACCOUNT_JSON が要る）
  python3 tools/muse_late.py --self-test
"""
import datetime, json, os, sys, urllib.parse

TABS = ["Muse投稿リスト", "Muse投稿リスト_AI"]
JST = datetime.timezone(datetime.timedelta(hours=9))


def parse(s):
    s = (s or "").strip()
    for f in ("%Y/%m/%d %H:%M", "%Y-%m-%d %H:%M", "%Y/%m/%d"):
        try:
            return datetime.datetime.strptime(s, f)
        except ValueError:
            pass
    return None


def late(rows, now, tab=""):
    """rows: シートの行（A=No B=状態 C=媒体 D=投稿予定日時 … L=気づき。「GO待ち」は数えない）。出し忘れの行を返す。"""
    out = []
    for r in rows:
        r = (list(r) + [""] * 12)[:12]
        no, st, media, when = [str(x).strip() for x in r[:4]]
        if st not in ("未投稿", "") or not no or media.startswith("X") or "GO待ち" in str(r[11]):
            continue
        dt = parse(when)
        if not dt:
            continue
        if now - datetime.timedelta(days=3) <= dt <= now - datetime.timedelta(hours=1):
            out.append(f"{tab} {no}（{media}・{dt:%m/%d %H:%M} の予定）")
    return out


def read_tab(sheet, tab):
    import run_queue
    res = run_queue.http("GET", sheet.base_url.rsplit("/values/", 1)[0] + "/values/"
                         + urllib.parse.quote(f"{tab}!A1:L1000", safe=""),
                         headers={"Authorization": f"Bearer {sheet._token()}"})
    return res.get("values", [])[3:]


def check(now=None):
    raw = os.environ.get("GOOGLE_SERVICE_ACCOUNT_JSON", "")
    if not raw:
        return []  # 鍵が無い所（手元の確認）では何もしない
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import run_queue
    sheet = run_queue.GoogleSheet(json.loads(raw))
    now = now or datetime.datetime.now(JST).replace(tzinfo=None)
    found = []
    for tab in TABS:
        try:
            found += late(read_tab(sheet, tab), now, tab)
        except Exception as e:  # 読めない時は1行で知らせる（値は出さない）
            found.append(f"{tab} を読めなかった（{type(e).__name__}）")
    return found


def self_test():
    now = datetime.datetime(2026, 12, 29, 23, 0)
    rows = [["A2-39", "未投稿", "YouTube Shorts", "2026/12/29 12:00"],   # 出し忘れ
            ["A2-41", "未投稿", "YouTube Shorts", "2026/12/30 20:00"],   # まだ先
            ["A2-36", "未投稿", "X（予約投稿）", "2026/12/27 20:00"],    # X は社長
            ["A2-37", "投稿済み", "YouTube Shorts", "2026/12/29 12:00"],  # 出した
            ["A2-20", "未投稿", "TikTok", "2026/12/20 21:00"],           # 3日より前
            ["A2-50", "未投稿", "TikTok", "2026/12/29 22:30"],          # 1時間たっていない
            ["A2-51", "未投稿", "TikTok", "2026/12/29 10:00", "", "", "", "", "", "", "", "投稿GO待ち"]]  # GO待ちは数えない
    got = late(rows, now, "Muse投稿リスト")
    assert got == ["Muse投稿リスト A2-39（YouTube Shorts・12/29 12:00 の予定）"], got
    assert late([], now) == [] and parse("2026/12/29 12:00").hour == 12 and parse("x") is None
    os.environ.pop("GOOGLE_SERVICE_ACCOUNT_JSON", None)
    assert check() == []
    print("muse_late self-test OK")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
    else:
        print("\n".join(check()) or "出し忘れ無し")
