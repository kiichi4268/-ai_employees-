"""社長が直した下書きの「前と後」を学ぶ（12/26 社長「それでお願いしたい」）。

  python3 tools/fixes.py add <媒体> <場所> "<前>" "<後>" "<社長の言葉>"   # 直しが来たら1行足す
  python3 tools/fixes.py check <下書き.json か .txt>                      # 前の言い方が残っていたら知らせ、後の言い方を出す
  python3 tools/fixes.py list [媒体]                                       # 作る前に読む（新しい順）
data/fixes.csv に貯める。制作の回は作る前に list を読み、出す前に check を通す（quality_check の前）。
同じ直しが3回来たら、quality_check の止める決まりに入れる（社長の修正→自動のチェック）。
"""
import csv, os, sys, datetime as dt
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(ROOT, "data", "fixes.csv")
COLS = ["date", "media", "place", "before", "after", "words"]


def rows():
    return list(csv.DictReader(open(CSV, encoding="utf-8"))) if os.path.exists(CSV) else []


def add(media, place, before, after, words):
    new = not os.path.exists(CSV)
    with open(CSV, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS)
        if new: w.writeheader()
        w.writerow({"date": dt.date.today().isoformat(), "media": media, "place": place, "before": before, "after": after, "words": words})
    n = sum(1 for r in rows() if r["before"] == before)
    print(f"足した（同じ直し {n} 回目）" + ("。3回目なので quality_check に入れる" if n >= 3 else ""))


def check(path):
    text = open(path, encoding="utf-8").read()
    hits = [r for r in rows() if r["before"] and r["before"] in text]
    for r in hits: print(f"× 「{r['before']}」→「{r['after']}」（{r['date']} {r['place']}：{r['words']}）")
    print("OK：前の言い方は残っていない" if not hits else f"{len(hits)} か所、直す")
    return 1 if hits else 0


def lst(media=None):
    rs = [r for r in rows() if not media or r["media"] == media][::-1]
    c = Counter(r["before"] for r in rows())
    for r in rs[:30]: print(f"{r['date']}｜{r['media']}｜{r['place']}｜前「{r['before']}」→後「{r['after']}」" + (f"（{c[r['before']]}回）" if c[r["before"]] > 1 else ""))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["add"] and len(a) == 6: add(*a[1:])
    elif a[:1] == ["check"] and len(a) == 2: sys.exit(check(a[1]))
    elif a[:1] == ["list"]: lst(a[1] if len(a) > 1 else None)
    else: sys.exit(__doc__)
