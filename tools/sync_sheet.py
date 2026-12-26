"""シートの数字を data/ に写す（12/25 社長：LV は 23:55 にシートの EXP で書き直す・残り人数はイベント状況で書く）。

Claude Code が 8:00・23:55 に Google Sheets から読んだ値（get_values の JSON）をファイルに置き、
  python3 tools/sync_sheet.py levels 値.json   →  data/ai_levels.json（33人の EXP）
  python3 tools/sync_sheet.py events 値.json   →  data/event_status.json（定員・参加予定・残り）
  python3 tools/sync_sheet.py --self-test
作る仕組み（studio/）と tools/quality_check.py は data/ だけを読む（シートに直接つながない）。
"""
import json, os, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today().isoformat()


STOP_WORDS = ("中止", "募集終了", "満員", "締切", "停止")


def rows(src):
    d = json.load(open(src, encoding="utf-8")) if isinstance(src, str) else src
    d = d.get("values", d) if isinstance(d, dict) else d
    return d[0], d[1:]


def num(x):
    try: return int(str(x).replace("人", "").strip())
    except ValueError: return None


def levels(src):
    head, body = rows(src)
    out = {r[0]: {"name": r[1], "exp": num(r[4]) or 0} for r in body if len(r) > 4 and r[0].isdigit()}
    if len(out) < 33: sys.exit(f"33人そろっていない（{len(out)}人）。書き直さない")
    out["updated"] = TODAY; out["from"] = "シート「AI社員のレベル」E列（tools/sync_sheet.py）"
    return out


def events(src):
    head, body = rows(src)
    ix = {h: i for i, h in enumerate(head)}
    g = lambda r, k: r[ix[k]] if k in ix and ix[k] < len(r) else ""
    ev = []
    for r in body:
        if not r or not r[0]: continue
        cap, joined = num(g(r, "定員")), num(g(r, "参加予定（人）"))
        left = cap - joined if cap is not None and joined is not None else None
        sw = g(r, "手動の切り替え").strip()  # 12/26 社長：中止・募集終了・満員は告知しない
        ev.append({"date": r[0].replace("/", "-"), "start": g(r, "開始"), "sport": g(r, "種目"), "venue": g(r, "会場"),
                   "capacity": cap, "joined": joined, "left": left,
                   "stop": sw if any(k in sw for k in STOP_WORDS) else ""})
    return {"updated": TODAY, "from": "シート「イベント状況」（tools/sync_sheet.py）", "events": ev}


def self_test():
    lv = {"values": [["No.", "名前", "部署", "LV", "EXP"]] + [[str(i), f"AI{i}", "x", "1", str(200 + i)] for i in range(1, 34)]}
    assert levels(lv)["17"]["exp"] == 217
    e = events({"values": [["日付", "曜日（自動）", "開始", "終了", "種目", "会場", "定員", "参加予定（人）"],
                           ["2027/01/09", "土", "12:20", "15:20", "卓球", "大久保プラザ", "16", "12"],
                           ["2027/01/10", "日", "13:00", "15:00", "野球", "西戸山", "", ""]]})["events"]
    assert e[0]["left"] == 4 and e[1]["left"] is None
    h = ["日付", "曜日（自動）", "開始", "終了", "種目", "会場", "定員", "参加予定（人）", "うち新規（人）", "残り枠（自動）", "状態（自動）", "手動の切り替え"]
    e2 = events({"values": [h, ["2027/01/28", "木", "18:00", "21:00", "バドミントン", "まもり山テラス", "", "", "", "", "不明", "中止"],
                            ["2027/01/20", "水", "18:00", "21:00", "バドミントン", "代々木の杜", "", "", "", "", "不明", ""]]})["events"]
    assert e2[0]["stop"] == "中止" and e2[1]["stop"] == ""
    print("self-test: 33人そろわないと書かない・定員と参加予定が両方ある時だけ残りを出す ・中止は stop に入る 想定どおり")


if __name__ == "__main__":
    if sys.argv[1:] == ["--self-test"]: self_test(); sys.exit()
    kind, src = sys.argv[1], sys.argv[2]
    data, path = (levels(src), "ai_levels.json") if kind == "levels" else (events(src), "event_status.json")
    json.dump(data, open(os.path.join(ROOT, "data", path), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"data/{path} を書き直した")
