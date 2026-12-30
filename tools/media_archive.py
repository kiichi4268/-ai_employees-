"""画像・動画を Releases に全部残し、Obsidian に「作り方のメモ」を書く（12/29 社長）。
- Releases：投稿用はタグ media-YYYY-MM、使い回す物（マカスポくん・スタンプ・曲）はタグ assets-reuse。
- Obsidian（Drive の 00_Inbox）：月ごとに「メディアの作り方_YYYY-MM.md」。投稿ごとに、ファイル・Releases の場所・作り方（投稿の note）・1行目。すぐ作り直せるように。
- 外す（リポジトリから消す）のは、Releases で大きさが同じと確かめた物で、投稿日が過ぎ、これからの投稿で使わない物だけ。消してもメモは残す。
使い方:
  python3 tools/media_archive.py upload | verify          （Actions で動く。gh を使う）
  python3 tools/media_archive.py memo 2026-12 > out.md     （Obsidian のメモ）
  python3 tools/media_archive.py reuse > out.md            （使い回す物の一覧メモ）
  python3 tools/media_archive.py plan                      （外す候補）
  python3 tools/media_archive.py --self-test
"""
import datetime, glob, json, os, re, subprocess, sys

REPO = "kiichi4268/-ai_employees-"
MEDIA = "content/instagram/media"
POSTS = "content/instagram/posts"
REUSE_DIRS = ["studio/mascot", "studio/assets/music"]
REUSE_TAG = "assets-reuse"
JST = datetime.timezone(datetime.timedelta(hours=9))


def tag_for(name):
    m = re.match(r"(\d{4})-(\d{2})", name)
    return f"media-{m.group(1)}-{m.group(2)}" if m else "media-misc"


def url(tag, name):
    return f"https://github.com/{REPO}/releases/download/{tag}/{name}"


def media_files():
    return sorted(p for p in glob.glob(f"{MEDIA}/*") if os.path.isfile(p))


def reuse_files():
    out = []
    for d in REUSE_DIRS:
        out += [p for p in glob.glob(f"{d}/**/*", recursive=True) if os.path.isfile(p)]
    return sorted(out)


def reuse_name(p):  # 使い回す物はフォルダ名も残す（stamps/09.png → mascot_stamps_09.png）
    return p.replace("studio/", "").replace("/", "_")


def gh(*a, check=True):
    r = subprocess.run(["gh", *a], capture_output=True, text=True)
    if check and r.returncode: raise SystemExit(f"gh {' '.join(a[:3])}：{r.stderr[:300]}")
    return r


def assets(tag):
    r = gh("release", "view", tag, "--json", "assets", check=False)
    if r.returncode: return None
    return {a["name"]: a["size"] for a in json.loads(r.stdout)["assets"]}


def ensure(tag):
    if assets(tag) is None:
        gh("release", "create", tag, "--title", tag, "--notes", "画像・動画の置き場（自動・media_release.yml）。顔を隠した完成品だけ。")


def upload():
    groups = {}
    for p in media_files(): groups.setdefault(tag_for(os.path.basename(p)), []).append((p, os.path.basename(p), False))
    for p in reuse_files(): groups.setdefault(REUSE_TAG, []).append((p, reuse_name(p), True))
    n = 0
    for tag, items in groups.items():
        ensure(tag); have = assets(tag) or {}
        for p, name, clobber in items:
            if name in have and (not clobber or have[name] == os.path.getsize(p)): continue
            os.makedirs("/tmp/ma", exist_ok=True); tmp = f"/tmp/ma/{name}"  # 名前は元のまま（12/30：前は ma_ が付いて verify が全部「違う」になった）
            subprocess.run(["cp", p, tmp], check=True)
            gh("release", "upload", tag, tmp, "--clobber"); n += 1
    print(f"置いた：{n} 個")


def verify():
    bad = 0
    for p in media_files():
        name = os.path.basename(p); got = (assets(tag_for(name)) or {}).get(name)
        if got != os.path.getsize(p): bad += 1; print("違う：", name, got, os.path.getsize(p))
    for p in reuse_files():
        got = (assets(REUSE_TAG) or {}).get(reuse_name(p))
        if got != os.path.getsize(p): bad += 1; print("違う：", p, got)
    print("全部同じ" if not bad else f"違う物 {bad} 個"); sys.exit(1 if bad else 0)


def posts():
    out = []
    for f in sorted(glob.glob(f"{POSTS}/*.json")):
        try: out.append(json.load(open(f, encoding="utf-8")) | {"_file": f})
        except ValueError: pass
    return out


def memo(month):
    lines = [f"# メディアの作り方 {month}", "",
             "正本は GitHub（Releases と content/instagram/posts）。これはすぐ作り直すためのメモ（Obsidian は正本にしない）。", ""]
    for p in posts():
        if not str(p.get("scheduled_at", "")).startswith(month): continue
        cap = (p.get("caption") or p.get("text") or "").strip().split("\n")[0][:60]
        lines += [f"## {p.get('id')}（{p.get('type', '')}・{str(p.get('scheduled_at', ''))[:16]}）",
                  f"- 1行目：{cap}" if cap else "- 1行目：（なし）"]
        for m in p.get("media") or []:
            lines.append(f"- ファイル：[{m}]({url(tag_for(m), m)})")
        if p.get("note"): lines.append(f"- 作り方：{p['note']}")
        lines.append(f"- 投稿の元：`{p['_file']}`"); lines.append("")
    return "\n".join(lines)


def reuse_memo():
    lines = ["# 使い回す画像・動画・曲", "", "毎回使える物の置き場。Releases のタグ assets-reuse。", ""]
    for p in reuse_files():
        lines.append(f"- [{reuse_name(p)}]({url(REUSE_TAG, reuse_name(p))})（元：`{p}`）")
    return "\n".join(lines) + "\n"


def plan(today=None):
    today = today or datetime.datetime.now(JST).isoformat()
    future = set()
    for p in posts():
        if str(p.get("scheduled_at", "")) >= today[:19]: future |= set(p.get("media") or [])
    other = ""  # ほかの予約（Threads・Facebook など）が使う名前は外さない
    for f in glob.glob("content/**/*.json", recursive=True):
        if not f.startswith(POSTS): other += open(f, encoding="utf-8", errors="ignore").read()
    for f in glob.glob("社長用/*.md") + glob.glob("docs/**/*.md", recursive=True):  # 社長が手で出す X の原稿のリンクも守る
        other += open(f, encoding="utf-8", errors="ignore").read()
    out = [os.path.basename(m) for m in media_files() if os.path.basename(m) not in future
           and os.path.basename(m) not in other
           and os.path.basename(m)[:10] < today[:10]]
    print(f"外してよい候補 {len(out)} 個（Releases で大きさが同じと確かめてから消す）")
    for n in out[:5]: print("-", n)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        assert tag_for("2026-12-19_reel_01.mp4") == "media-2026-12" and tag_for("x.jpg") == "media-misc"
        assert reuse_name("studio/mascot/stamps/09.png") == "mascot_stamps_09.png"
        assert "## " in memo("2026-12") and "assets-reuse" in reuse_memo()
        assert isinstance(plan("2026-12-29T00:00:00+09:00"), list)
        print("self-test OK"); sys.exit(0)
    cmd = a[0] if a else ""
    if cmd == "upload": upload()
    elif cmd == "verify": verify()
    elif cmd == "memo": print(memo(a[1]))
    elif cmd == "reuse": print(reuse_memo(), end="")
    elif cmd == "plan": plan()
    else: sys.exit(__doc__)
