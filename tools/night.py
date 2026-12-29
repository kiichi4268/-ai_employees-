"""夜中の仕事（12/26 社長「C でお願いしたい」・Claude のトークンを使わない。GitHub Actions の night.yml が動かす）。

  python3 tools/night.py patrol   # 3:00：その日に出す投稿の見回り（問題がある時だけ ChatWork）
  python3 tools/night.py prep     # 5:00：朝の下準備（計算を先に済ませて data/morning/<日付>.md に置く）
  python3 tools/night.py --self-test

見回りの中身（どれも読むだけ・投稿はしない）：
  ① 品質チェック（quality_check と同じ採点・重大があれば知らせる）
  ② 中止・募集終了・満員の回を書いていないか（stop_guard）
  ③ 投稿の画像・動画のファイルがそろっているか
  ④ ストーリーが3本セット（①②③）でそろっているか
  ⑤ 明日の分の下書きがあるか（無ければ知らせる）
  ⑥ 公式LINE のリンクが開けるか
下準備では、予想の答え合わせ・EXP の記録・見た目の機械チェック（C）も先に済ませる。
日曜はさらに、ストーリーの時刻選び（A）・効いた型を指示文へ（B）・時間がかかった手順（E）。
朝の Claude（8:00）は data/morning/<日付>.md を読むだけにして、同じ計算をし直さない。
"""
import datetime, glob, io, json, os, re, subprocess, sys, urllib.request
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
POSTS = os.path.join(ROOT, "content", "instagram", "posts")
MEDIA = os.path.join(ROOT, "content", "instagram", "media")
LINKS = ["https://lin.ee/T93OXDF", "https://lin.ee/YBb7Xtb", "https://lin.ee/QuIhlkl"]
JST = datetime.timezone(datetime.timedelta(hours=9))


def today():
    return datetime.datetime.now(JST).date()


def posts_of(day):
    out = []
    for f in sorted(glob.glob(os.path.join(POSTS, "*.json"))):
        p = json.load(open(f, encoding="utf-8"))
        if p.get("scheduled_at", "")[:10] == day:
            out.append(p)
    return out


def missing_slots(ps, times_file=os.path.join(ROOT, "data", "story_times.json")):
    """12/27 会議①：12/26 は Merge 漏れで 15:00・19:00・23:00 のストーリーが main に無かった。
    今日のストーリーの時刻が story_times.json の予定より少なければ知らせる"""
    try:
        t = json.load(open(times_file, encoding="utf-8"))
        want = set(t.get("base", [])) | {x["time"] for x in t.get("extra", [])}
    except (OSError, ValueError, KeyError, TypeError):
        return []
    have = {p.get("scheduled_at", "")[11:16] for p in ps if "story" in (p.get("type") or p.get("kind") or json.dumps(p.get("media", "")))}
    lack = sorted(want - have)
    return [f"今日のストーリー {'・'.join(lack)} の下書きが main に無い（Merge 漏れ？8:00 の回で Merge する）"] if lack else []


def text_of(p):
    return " ".join([p.get("caption") or "", p.get("note") or "", json.dumps(p.get("say", ""), ensure_ascii=False)])


def check_posts(ps, evs=None, media_dir=MEDIA):
    """③④②：ファイル・3本セット・止めた回。問題の文のリストを返す。"""
    import stop_guard
    probs = []
    for p in ps:
        for m in p.get("media") or []:
            if not os.path.exists(os.path.join(media_dir, m)):
                probs.append(f"{p['id']}：ファイル {m} が無い")
        r = stop_guard.reason(text_of(p), today().isoformat(), evs)
        if r:
            probs.append(f"{p['id']}：{r}")
    sets = {}
    for p in ps:
        m = re.match(r"(.+-story-\d{4})-(\d)$", p["id"])
        if m:
            sets.setdefault(m.group(1), set()).add(m.group(2))
    for k, v in sets.items():
        if v != {"1", "2", "3"}:
            probs.append(f"{k}：ストーリーが3本そろっていない（あるのは {'・'.join(sorted(v))}）")
    return probs


def quality(day):
    import quality_check as q
    buf = io.StringIO()
    with redirect_stdout(buf):
        avg, severe = q.report(posts_of(day), q.quality_lv())
    return avg, severe, buf.getvalue()


def link_ok(url, opener=urllib.request.urlopen):
    try:
        req = urllib.request.Request(url, method="GET", headers={"User-Agent": "macachette-night-check"})
        with opener(req, timeout=20) as r:
            return r.status < 400
    except Exception:
        return False


def acc1_gap(d, qp=os.path.join(ROOT, "content", "account1", "queue.json")):
    """食事・AI（アカウント1）の予定表が、今日から2日先まで空なら知らせる（12/28：12/27〜28 が空だった）"""
    try:
        q = json.load(open(qp, encoding="utf-8"))
    except Exception:
        return "食事・AI の予定表（content/account1/queue.json）が読めない"
    days = {p.get("date") for p in q}
    empty = [(d + datetime.timedelta(days=i)).isoformat() for i in range(3)
             if (d + datetime.timedelta(days=i)).isoformat() not in days]
    return f"食事・AI（アカウント1）の予定が無い日：{'・'.join(empty)}（夜の制作で作る）" if empty else ""


def patrol(send=None, opener=urllib.request.urlopen):
    import early_check
    send = send or early_check.tell
    d = today()
    ps = posts_of(d.isoformat())
    probs = check_posts(ps)
    avg, severe, detail = quality(d.isoformat())
    if severe:
        probs.append(f"品質チェックで重大 {severe} 件（平均 {avg:.0f}点）\n" + "\n".join(
            l for l in detail.splitlines() if "【重大】" in l)[:800])
    tomorrow = (d + datetime.timedelta(days=1)).isoformat()
    if not posts_of(tomorrow):
        probs.append(f"明日 {tomorrow} の下書きが1本も無い（夜の制作で作る）")
    gap = acc1_gap(d)
    if gap:
        probs.append(gap)
    try:
        import muse_late
        ml = muse_late.check()
    except Exception as e:
        ml = [f"Muse の出し忘れを見られなかった（{type(e).__name__}）"]
    if ml:
        probs.append("Muse の出し忘れ（予定を1時間すぎて未投稿）：" + "／".join(ml[:8]))
    bad = [u for u in LINKS if not link_ok(u, opener)]
    if bad:
        probs.append("公式LINE のリンクが開けない：" + "・".join(bad))
    print(f"夜中の見回り {d}：今日の投稿 {len(ps)} 本・問題 {len(probs)} 件")
    if probs:
        send("[info][title]夜中の見回り（3:00・自動）[/title]" + "\n".join("・" + x for x in probs)
             + "\n8:00 の回で Claude Code が直します。急ぎなら社長がその投稿を止めてください。[/info]")
    return probs


def run_tool(args):
    try:
        r = subprocess.run([sys.executable, "-B"] + args, cwd=ROOT, capture_output=True, text=True, timeout=300)
        return (r.stdout + r.stderr).strip() or "（出力なし）"
    except Exception as e:
        return f"（動かなかった：{type(e).__name__}）"


def prep(write=True):
    d = today()
    y = (d - datetime.timedelta(days=1)).isoformat()
    parts = [f"# 朝の下準備 {d}（5:00 自動・Claude のトークンを使わずに計算）",
             "", "8:00 の回はこれを読むだけ。計算し直さない。", ""]
    jobs = [("昨日くらべ・EXP（23:50 の数字で計算し直して data/morning/exp_auto.csv に記録・D）", ["tools/exp_daily.py", y, "--auto"]),
            ("LINE につながった投稿の目安", ["tools/line_attrib.py", "7"]),
            ("ストーリー①から②へ進んだ割合", ["tools/story_flow.py", "7"]),
            ("2案くらべ", ["tools/ab.py", "report"]),
            ("予想の答え合わせ（実際の数字を入れる）", ["tools/predict.py", "check"]),
            ("予想の当たり外れ", ["tools/predict.py", "report"]),
            ("今日の投稿の品質", ["tools/quality_check.py", "--since", d.isoformat()]),
            ("今日の画像・動画の見た目（C・注意だけ）", ["tools/visual_check.py", "--since", d.isoformat()])]
    if d.weekday() == 6 or (d + datetime.timedelta(days=1)).day == 1:  # 日曜と月末の日
        jobs += [("7日平均くらべ", ["tools/week_avg.py", y]),
                 ("媒体ごとの1位", ["tools/weekly_best.py", "best"]),
                 ("勝ちパターン表", ["tools/weekly_best.py", "table"])]
    if d.weekday() == 6:  # 日曜だけ（A・B・E）
        jobs += [("来週のストーリーの時刻（A・data/story_times.json を書き直す）", ["tools/story_times.py"]),
                 ("効いた型を指示文へ（B）", ["tools/learn_types.py", y]),
                 ("時間がかかった手順（E）", ["tools/timer.py", "report"])]
    for title, args in jobs:
        out = run_tool(args)
        if args[0].endswith(("quality_check.py", "visual_check.py")):
            out = "\n".join(out.splitlines()[:25])
        parts += [f"## {title}", "```", out[:3000], "```", ""]
    body = "\n".join(parts)
    if write:
        os.makedirs(os.path.join(ROOT, "data", "morning"), exist_ok=True)
        path = os.path.join(ROOT, "data", "morning", f"{d}.md")
        open(path, "w", encoding="utf-8").write(body)
        print("書いた：" + os.path.relpath(path, ROOT))
    return body


def self_test():
    import tempfile
    tmp = tempfile.mkdtemp()
    open(os.path.join(tmp, "a.mp4"), "w").close()
    ps = [{"id": "2027-01-03-story-1200-1", "media": ["a.mp4"], "caption": ""},
          {"id": "2027-01-03-story-1200-2", "media": ["b.mp4"], "caption": "1/28(木) バド"}]
    ev = [{"date": "2099-01-28", "sport": "バド", "stop": "中止"}]
    pr = check_posts(ps, [dict(ev[0], date=f"{today().year + 1}-01-28")], tmp)
    assert any("b.mp4" in x for x in pr), pr
    assert any("3本そろっていない" in x for x in pr), pr
    assert any("中止" in x for x in pr), pr
    ok = [{"id": f"x-story-0800-{i}", "media": ["a.mp4"], "caption": ""} for i in (1, 2, 3)]
    assert check_posts(ok, [], tmp) == []
    tf = os.path.join(tmp, "times.json")
    json.dump({"base": ["08:00", "12:00"], "extra": [{"time": "15:00"}]}, open(tf, "w"))
    st = lambda t: {"scheduled_at": f"2026-12-26T{t}:00+09:00", "media": ["2026-12-26-story-x.mp4"]}
    assert missing_slots([st("08:00"), st("12:00")], tf) and "15:00" in missing_slots([st("08:00"), st("12:00")], tf)[0]
    assert missing_slots([st("08:00"), st("12:00"), st("15:00")], tf) == []

    class R:
        def __init__(s, st): s.status = st
        def __enter__(s): return s
        def __exit__(s, *a): return False
    assert link_ok("https://x", lambda req, timeout: R(200))
    assert not link_ok("https://x", lambda req, timeout: R(404))

    def boom(req, timeout): raise OSError("no")
    assert not link_ok("https://x", boom)
    qp = os.path.join(tmp, "q.json"); d0 = today()
    json.dump([{"date": (d0 + datetime.timedelta(days=i)).isoformat()} for i in range(3)], open(qp, "w"))
    assert acc1_gap(d0, qp) == ""
    json.dump([{"date": d0.isoformat()}], open(qp, "w"))
    assert "予定が無い日" in acc1_gap(d0, qp)
    print("self-test OK：ファイル・3本セット・止めた回・リンク・食事AI の予定の見回り")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a == ["patrol"]:
        patrol()
    elif a == ["prep"]:
        prep()
    else:
        print(__doc__)
