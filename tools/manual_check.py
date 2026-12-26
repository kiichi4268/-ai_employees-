"""手の媒体の「やり忘れ」を公開ページで確かめる（12/26 社長「2つとも作って欲しい」・トークン0・鍵いらない）。

  python3 tools/manual_check.py            # 23:00：今日出した物を見て、抜けがあれば ChatWork
  python3 tools/manual_check.py --self-test
見る物（data/manual_sources.json）：
  note      今日の記事にトップ画像があるか（2つのアカウント）
  HP        今日の記事にアイキャッチ画像と公式LINE（lin.ee）のリンクがあるか（WordPress.com の公開 API）
  YouTube   今日の動画の説明欄に公式LINE（lin.ee）のリンクがあるか（公開の RSS。チャンネルが空なら見ない）
今日の記事が無いのは「出していない」とは決めつけない（予定が無い日もある）。Muse のチェック表（タブ「やった確認」）と合わせて見る。
"""
import datetime, json, os, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
SRC = os.path.join(ROOT, "data", "manual_sources.json")
JST = datetime.timezone(datetime.timedelta(hours=9))
UA = {"User-Agent": "macachette-manual-check"}


def get(url, opener=None):
    opener = opener or (lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
    return opener(url)


def jst_day(s):
    """色々な日時の書き方 → JST の日付（YYYY-MM-DD）"""
    try:
        t = datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))
        return (t if t.tzinfo else t.replace(tzinfo=JST)).astimezone(JST).date().isoformat()
    except Exception:
        return (s or "")[:10]


def check_note(a, day, opener=None):
    url = f"https://note.com/api/v2/creators/{urllib.parse.quote(a['urlname'])}/contents?kind=note&page=1"
    items = json.loads(get(url, opener)).get("data", {}).get("contents", [])
    out, seen = [], 0
    for it in items:
        if jst_day(it.get("publishAt") or "") != day: continue
        seen += 1
        if not it.get("eyecatch"):
            out.append(f"note（{a['account']}）「{(it.get('name') or '')[:20]}」：トップ画像が無い")
    return seen, out


def check_wp(a, day, opener=None):
    url = f"https://public-api.wordpress.com/rest/v1.1/sites/{a['site']}/posts/?number=10&fields=title,date,featured_image,content,URL"
    items = json.loads(get(url, opener)).get("posts", [])
    out, seen = [], 0
    for it in items:
        if jst_day(it.get("date") or "") != day: continue
        seen += 1
        t = re.sub(r"<[^>]+>", "", it.get("title") or "")[:20]
        if not it.get("featured_image"):
            out.append(f"HP「{t}」：アイキャッチ画像が無い")
        if "lin.ee/" not in (it.get("content") or ""):
            out.append(f"HP「{t}」：公式LINE のリンクが無い")
    return seen, out


def check_yt(a, day, opener=None):
    if not a.get("channel_id"): return 0, []
    xml = get(f"https://www.youtube.com/feeds/videos.xml?channel_id={a['channel_id']}", opener)
    ns = {"a": "http://www.w3.org/2005/Atom", "m": "http://search.yahoo.com/mrss/"}
    out, seen = [], 0
    for e in ET.fromstring(xml).findall("a:entry", ns):
        if jst_day(e.findtext("a:published", "", ns)) != day: continue
        seen += 1
        desc = e.findtext("m:group/m:description", "", ns) or ""
        if "lin.ee/" not in desc:
            out.append(f"YouTube（{a['account']}）「{e.findtext('a:title', '', ns)[:20]}」：説明欄に公式LINE のリンクが無い")
    return seen, out


def run(day=None, src=None, opener=None, send=None):
    day = day or datetime.datetime.now(JST).date().isoformat()
    cfg = src or json.load(open(SRC, encoding="utf-8"))
    probs, notes = [], []
    for kind, fn in (("note", check_note), ("wordpress", check_wp), ("youtube", check_yt)):
        for a in cfg.get(kind, []):
            try:
                n, p = fn(a, day, opener); probs += p
                notes.append(f"{kind}（{a['account']}）今日 {n} 本")
            except Exception as e:
                notes.append(f"{kind}（{a['account']}）読めなかった（{type(e).__name__}）")
    print(f"手の媒体の見回り {day}：" + "・".join(notes) + f"／抜け {len(probs)} 件")
    if probs:
        if send is None:
            import early_check; send = early_check.tell
        send("[info][title]手の媒体のやり忘れ（23:00・自動）[/title]" + "\n".join("・" + x for x in probs)
             + "\nMuse 1・2 は直して、タブ「やった確認」に ✓ を付けてください。[/info]")
    return probs


def self_test():
    note = json.dumps({"data": {"contents": [
        {"name": "画像あり", "publishAt": "2026-12-27T12:30:00+09:00", "eyecatch": "https://x/a.png"},
        {"name": "画像なし", "publishAt": "2026-12-27T13:00:00+09:00", "eyecatch": None},
        {"name": "昨日", "publishAt": "2026-12-26T12:00:00+09:00", "eyecatch": None}]}})
    wp = json.dumps({"posts": [{"title": "記事", "date": "2026-12-27T03:00:00+00:00", "featured_image": "", "content": "<p>本文</p>"}]})
    yt = ('<feed xmlns="http://www.w3.org/2005/Atom" xmlns:media="http://search.yahoo.com/mrss/"><entry><title>動画</title>'
          '<published>2026-12-27T04:00:00+00:00</published><media:group><media:description>https://lin.ee/abc</media:description>'
          '</media:group></entry></feed>')
    fake = lambda u: note if "note.com" in u else wp if "wordpress" in u else yt
    got = []
    cfg = {"note": [{"account": "スポーツ", "urlname": "x"}], "wordpress": [{"account": "HP", "site": "s"}],
           "youtube": [{"account": "スポーツ", "channel_id": "UC1"}, {"account": "食事・AI", "channel_id": ""}]}
    p = run("2026-12-27", cfg, fake, got.append)
    assert len(p) == 3 and any("画像なし" in x for x in p) and not any("昨日" in x for x in p), p
    assert any("アイキャッチ" in x for x in p) and any("公式LINE" in x for x in p)
    assert got and "やり忘れ" in got[0]
    assert run("2026-12-28", cfg, fake, got.append) == []
    print("self-test OK：note のトップ画像・HP のアイキャッチと LINE・YouTube の説明欄")


if __name__ == "__main__":
    self_test() if "--self-test" in sys.argv else run()
