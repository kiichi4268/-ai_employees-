"""無料の道具を、GitHub で毎週探す（12/29 社長「毎週確認して、どんどん増やして」）。
画像・動画・声・曲・字幕・切り抜き・SEO・数字・予約投稿・調べ物の10種と、data/tools_wishlist.json の欲しい物を探す（12/29 会議）。
数の上限は無し。条件を全部通った物は全部試す。
日曜 21:00 の回で動かす。studio/無料の道具.md に名前が無い物だけを出す。gh（REST）を使う。
  python3 tools/free_tools_watch.py          候補を出す
  python3 tools/free_tools_watch.py --self-test
"""
import json, subprocess, sys, datetime

QUERIES = ["text-to-image in:description stars:>1500",
           "image generation in:description stars:>2000",
           "text-to-video in:description stars:>1000",
           "video generation in:description stars:>1500",
           "stable diffusion cpu stars:>300",
           "free image generation api stars:>300",
           "text-to-speech japanese stars:>500", "music generation stars:>1500",
           "subtitles whisper stars:>2000", "video clipping stars:>1500",
           "seo stars:>1500", "social media analytics stars:>1000",
           "social media scheduler stars:>2000", "trend research scraper stars:>1500"]
WISH = "data/tools_wishlist.json"


def wish_queries():
    try:
        return [w["探す言葉"] + " stars:>300" for w in json.load(open(WISH, encoding="utf-8"))["items"]]
    except (FileNotFoundError, KeyError, ValueError):
        return []
OK_LICENSES = {"MIT", "Apache-2.0", "BSD-3-Clause", "BSD-2-Clause", "MPL-2.0"}
TABLE = "studio/無料の道具.md"


def known():
    try:
        return open(TABLE, encoding="utf-8").read().lower()
    except FileNotFoundError:
        return ""


def search(q):
    since = (datetime.date.today() - datetime.timedelta(days=90)).isoformat()
    r = subprocess.run(["gh", "api", "-X", "GET", "search/repositories", "-f", f"q={q} pushed:>{since}",
                        "-f", "sort=stars", "-f", "per_page=10"], capture_output=True, text=True)
    if r.returncode:
        print("探せなかった：", q, r.stderr[:120]); return []
    return json.loads(r.stdout).get("items", [])


def pick(items, table):
    out = []
    for it in items:
        name = it["full_name"]; short = name.split("/")[1].lower()
        lic = (it.get("license") or {}).get("spdx_id") or "-"
        if short in table or name.lower() in table: continue
        out.append({"name": name, "stars": it["stargazers_count"], "license": lic,
                    "商用OK": lic in OK_LICENSES, "about": (it.get("description") or "")[:80]})
    return out


def main():
    table, seen, cands = known(), set(), []
    for q in QUERIES + wish_queries():
        for c in pick(search(q), table):
            if c["name"] not in seen:
                seen.add(c["name"]); cands.append(c)
    cands.sort(key=lambda c: (not c["商用OK"], -c["stars"]))
    print(f"新しい候補 {len(cands)} 件（上ほど先に試す。商用OK＝許可が MIT・Apache など）")
    for c in cands[:15]:
        print(f"- {c['name']}  ★{c['stars']}  {c['license']}{'' if c['商用OK'] else '（許可を要確認）'}  {c['about']}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--self-test"]:
        assert len(wish_queries()) >= 1
        fake = [{"full_name": "a/pollinations", "stargazers_count": 1, "license": {"spdx_id": "MIT"}},
                {"full_name": "b/newtool", "stargazers_count": 9, "license": {"spdx_id": "MIT"}, "description": "x"}]
        got = pick(fake, "pollinations")
        assert [g["name"] for g in got] == ["b/newtool"] and got[0]["商用OK"]
        print("self-test OK"); sys.exit(0)
    main()
