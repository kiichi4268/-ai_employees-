"""出す直前の止め（12/26 社長）：シート「イベント状況」で中止・募集終了・満員の回を書いた投稿は出さない。

data/event_status.json（tools/sync_sheet.py events が 8:00・23:55 に書く）の stop を見る。
ig_queue.py・acc1_post.py・threads_post.py が投稿の前に reason() を呼ぶ。
  python3 tools/stop_guard.py --self-test
"""
import datetime, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, "data", "event_status.json")


def stops(path=PATH):
    try:
        evs = json.load(open(path, encoding="utf-8")).get("events", [])
    except Exception:
        return []
    return [e for e in evs if e.get("stop")]


def reason(text, today=None, evs=None):
    """止める理由（文字）か None。今日以降の止めた回の「月/日」が書いてあれば止める。"""
    today = today or datetime.date.today().isoformat()
    for e in stops() if evs is None else evs:
        if e["date"] < today:
            continue
        _, m, d = e["date"].split("-")
        if re.search(rf"(?<!\d){int(m)}/{int(d)}(?!\d)", text or ""):
            return f"{int(m)}/{int(d)} {e.get('sport', '')} は「{e['stop']}」（イベント状況）"
    return None


def self_test():
    ev = [{"date": "2027-01-28", "sport": "バドミントン", "stop": "中止"}]
    assert reason("1/20(水)・1/28(木) 18:00", "2026-12-26", ev)
    assert reason("1/2(土) と 1/20", "2026-12-26", ev) is None
    assert reason("11/28 の話", "2026-12-26", ev) is None
    assert reason("1/28 の振り返り", "2027-01-29", ev) is None
    print("self-test OK：止めた回の日付だけ止める（11/28・終わった回は止めない）")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test()
