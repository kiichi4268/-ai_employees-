"""将来図：やりかけの手続きが全部終わったら（12/29 社長「全部行っていない手続きを終了した場合の将来図」）。
使い方: python3 studio/make_future_zu.py → studio/out/将来図_1229.png"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_1101 import BLACK, BOLD, TEAL, YEL, NAVY, WHITE, F, D
from make_meeting_zu import wrap, CREAM, GRAY, GREEN

W = 1080
STEPS = [
 ("12/30〜1/5", "鍵が入る・スタンプ申請", TEAL, [
   "鍵6つが入り、絵の道具が切れても次へ回る",
   "LINE スタンプ16個（全部ちがうポーズ）を申請",
   "A8・楽天の提携を申請し、HP の記事（PR）を公開",
   "CW・ココナラは Muse 1 が決まりどおりに返す"]),
 ("1/6〜1/19", "声・曲・動く図", NAVY, [
   "読み上げが新しい声、曲は投稿に合わせて作る",
   "数字や手順が動くリールを作る",
   "1/1 から：100点でないと出さない・CW 提案1日3件",
   "プロラインのチェック項目6を入れる"]),
 ("1/20〜1/31", "AI の動画・SEO", TEAL, [
   "道具・景色の数秒の AI 動画をリールの冒頭に",
   "HP・note を検索に出やすく直す",
   "スタンプが通ったら、ほかの SNS・note・HP で宣伝",
   "1/31：月末の振り返り（効かない道具を外す）"]),
 ("2月", "YouTube・TikTok も自動へ", NAVY, [
   "YouTube・TikTok を自動で出す（一度にやらない）",
   "Facebook は試しが2回成功していれば自動のまま",
   "note 有料記事を 500円 → 980円へ"]),
 ("3月", "申込とお金の流れ", TEAL, [
   "こくちーずプロの事前決済をもう一度申し込む",
   "Amazon のアフィリエイトが通っていれば追加",
   "note 有料記事を 1,980円へ"]),
]
GOAL = [
 ("毎日", "絵・声・曲・動画は AI 社員が型で作る。道具が切れても止まらない"),
 ("投稿", "自動の媒体が増え、手で出すのは X と note だけに近づく"),
 ("社長", "鍵を入れたあとは、確認と決める事だけ（出す前の確認は今のまま）"),
 ("お金", "道具は無料のまま。vidIQ は社長に聞いてから"),
 ("収益", "アフィリエイト・スタンプ・note 有料・CW／ココナラで、手取り月25万円をめざす"),
]


def main(out):
    im = Image.new("RGB", (W, 6000), CREAM); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 250), fill=NAVY)
    d.text((60, 50), "将来図", font=F(BLACK, 92), fill=YEL)
    d.text((60, 165), "やりかけの手続きが、全部終わったら（12/29 時点の予定）", font=F(BOLD, 34), fill=WHITE)
    y = 300; x0 = 120
    for i, (when, title, col, items) in enumerate(STEPS):
        top = y
        d.ellipse((x0 - 34, y, x0 + 34, y + 68), fill=col)
        d.text((x0, y + 34), str(i + 1), font=F(BLACK, 40), fill=WHITE, anchor="mm")
        d.text((x0 + 60, y - 2), when, font=F(BLACK, 44), fill=col)
        d.text((x0 + 60, y + 54), title, font=F(BOLD, 38), fill=NAVY)
        y += 120
        for it in items:
            lines = wrap(d, it, F(BOLD, 32), W - x0 - 140)
            d.text((x0 + 60, y), "・", font=F(BOLD, 32), fill=col)
            for ln in lines:
                d.text((x0 + 95, y), ln, font=F(BOLD, 32), fill=(40, 40, 50)); y += 46
            y += 8
        if i < len(STEPS) - 1:
            d.line((x0, top + 72, x0, y + 30), fill=GRAY, width=6)
        y += 50
    d.rounded_rectangle((40, y, W - 40, y + 90), 24, fill=YEL)
    d.text((W // 2, y + 45), "全部終わった時の姿", font=F(BLACK, 46), fill=NAVY, anchor="mm")
    y += 120
    for k, v in GOAL:
        lines = wrap(d, v, F(BOLD, 32), W - 300)
        h = 46 * len(lines) + 40
        d.rounded_rectangle((40, y, W - 40, y + h), 20, fill=WHITE, outline=TEAL, width=4)
        d.text((80, y + 20), k, font=F(BLACK, 36), fill=TEAL)
        yy = y + 22
        for ln in lines:
            d.text((240, yy), ln, font=F(BOLD, 32), fill=(40, 40, 50)); yy += 46
        y += h + 20
    y += 20
    for ln in wrap(d, "※ 時期は目安。数字（フォロワー・LINE・収益）がどれだけ増えるかは、まだ分からない（1月末の振り返りで分かる）。", F(BOLD, 28), W - 120):
        d.text((60, y), ln, font=F(BOLD, 28), fill=GRAY); y += 40
    im.crop((0, 0, W, y + 50)).save(out)
    print(out, y + 50)


if __name__ == "__main__":
    os.makedirs(os.path.join(D, "out"), exist_ok=True)
    main(os.path.join(D, "out", "将来図_1229.png"))
