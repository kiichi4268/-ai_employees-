"""ポストメンション（Instagram 以外の媒体の本文に @ID を足す）。12/2 社長の指示書。
許可リスト ai_employees/MENTIONS.md の「使える」行だけを使う。無い・不明・エラーなら本文をそのまま返す（投稿は止めない）。
使い方: python3 tools/mentions.py x "本文" [--to macachette_sports,kkbirthday0129]"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIST = os.path.join(ROOT, "ai_employees", "MENTIONS.md")
MAX = 2
SKIP = {"instagram"}  # Instagram は今の自動投稿のまま


def allowed(platform):
    """その媒体で使える ID の一覧（表の「使える」行。媒体が Instagram の行は他の媒体から指す用）。"""
    out = []
    try:
        for line in open(LIST, encoding="utf-8"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 5 or cells[4] != "使える" or not re.fullmatch(r"[A-Za-z0-9._]+", cells[2]):
                continue
            out.append(cells[2])
    except OSError:
        return []
    return out


def add(platform, text, to=None):
    platform = platform.lower()
    if platform in SKIP:
        return text
    ok = allowed(platform)
    pick = [h for h in (to or ok[:1]) if h in ok][:MAX]  # 指定が無ければ1つ目（アカウント2）だけ
    pick = [h for h in pick if f"@{h}" not in text]
    if not pick:
        return text
    return text.rstrip() + "\n" + " ".join(f"@{h}" for h in pick)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(1)
    to = None
    if "--to" in sys.argv:
        to = sys.argv[sys.argv.index("--to") + 1].split(",")
    print(add(sys.argv[1], sys.argv[2], to))
