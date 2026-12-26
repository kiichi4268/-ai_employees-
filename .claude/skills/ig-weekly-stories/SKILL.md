---
name: ig-weekly-stories
description: Instagram の翌週（月〜日）のストーリー下書きを作って PR 用に push する。「来週のストーリー作って」「ストーリーの下書き」と言われたとき、毎週金曜21:30の予約で使う。
---
# 翌週のストーリー（締め：金曜23:50）
1. CLAUDE.md・ai_employees/PDCA.md、シート「大元の配信先」の「Instagram改善ログ」（動いている改善）・「加藤からの修正・決定」・「イベント状況」を読む（シートが優先）。
2. ai_employees/PIPELINE.md「A. 制作」の順に回す（各段は ai_employees/CARDS.md の担当カードだけ）。デザインは PIPELINE.md「デザインの決まり」。
3. `bash studio/setup_studio.sh`（素材が無ければ加藤さんに素材パックを頼み、AI画像で進める）。studio/make_week2.py をコピーして SLOTS を書き換える。自動は朝8:00・昼12:00の各3本（③は kind="line"）。**10:00・19:00 はここでは作らない**（11/13 加藤さん：毎晩の日次PDCAのあと1日分ずつ作る）。週のまとめは 8:00・12:00 だけ（`python3 make_week3.py --base`、翌週は make_week4.py にコピー）。夜の自動投稿は作らない。代わりに **夜の手動用セット**（11/12 加藤さん）：studio/make_night.py の NIGHTS を翌週の7晩分に書き換えて実行し、out/night を zip にして加藤さんに渡す（ダークなエディトリアル画像＋リンクスタンプの文言＋公式LINEのURL。A 夜の本音Q&A／B 本質／C 予約の案内を日替わり。事実だけ・特典やUTAGEの話は入れない）。ストーリー③には公式LINEの QR（studio/assets/line_qr.png）と ID @827lnqaq を入れ、「スクショ → LINEのQRコードリーダー → 画像から読み込む」と添える。改善を入れた下書きは note に `改善:K-00X`。
4. 顔は強くぼかし、全画像をサムネイルで目視。投稿済みの古い下書き・media を消す。`python3 tools/ig_queue.py --self-test` と `--check`。
5. 30 監督の関所（PIPELINE.md 6.5。夜の分は作らない）→ コミット（担当ログ）→ push → PR を作る（GitHub の create_pull_request：base `main`・head `claude/awesome-tesla-dbf5p1`。もう開いている PR があれば作らずにそのリンクを使う）→ **30 監督がOKなら Claude が merge_pull_request で Merge する**（先に承認・11/10。差し戻しが多くなったら案2に戻す）→ 加藤さんに「Merge しました」と PR のリンク・中身・投稿日時を送る（月曜8:00より前）。「加藤からの修正・決定」に1行。報告は短く。鍵の値は出さない。

## 作業の終わり（11/9 仕組み化）
- **GitHub は1日2回まで**（11/11 加藤さん）：①朝8:00の回（数字の読み込み＋残りの push）②夜の制作の回（この手順：push → PR → Merge をひと続きで1回と数える）。この2回以外では GitHub に触らない。
- 報告の最後に「GitHub：本日◯回目（2回まで）」と書いて数える。

- 収益タスク（11/25 加藤さん）：最後に ai_employees/income/03_毎日の収益タスク.md の今日のこの回の行を1つ実行し、状態を済にする。

- **見た目の底上げ（12/14 社長「普段の画像や動画が良くなれば良い」）**：作る前に `python3 .claude/skills/ui-ux-pro-max/scripts/search.py "<テーマ>" --domain typography`（と color）で文字・色・余白を1つ見直し、リールの動き・文字の出し方は studio/mg_styles/prompts/ から1つ選ぶ。出した後は studio/mg_styles/rubric.md で自己採点（30 監督・31 逆張りの採点に足す）。色の基本（TEAL・YEL・NAVY）と顔隠し・事実のルールは変えない。

- **Threads（12/18 社長「試しは辞めて本格的に」）**：同じ回で、翌週（月〜日）の Threads を content/threads/queue.json に足す。スポーツ＝1日2本（開催日は 8:00 に「今日」、前日 20:00 に「明日」、ほかは 12:00 安心材料・20:00 次の開催）、食事・AI＝1日1本 20:00＋カレー会の日は 9:00（夜カレー会の日は 12:00）。LINE は https://lin.ee/QuIhlkl。見ていないこと・数字は書かない。`python3 tools/threads_post.py --check` が OK になってから PR に入れる。投稿は threads.yml が自動（結果は data/insights/threads_posts.csv と ChatWork）。

- **1月の宣伝と、ほかの種目も入れる（12/18 社長「次からでいい・もう1月の宣伝もストーリーも入れ込んで・他のスポーツも」）**：12/25(金)21:30 の回から、ストーリー（8:00・12:00）・毎晩の追加3枠・Threads に、その週の開催だけでなく **1月の日程**（バド・卓球・バレー・野球・フットサル。CLAUDE.md 8章の1月表とシート「イベント状況」）を毎日1本以上入れる。1つの種目に偏らせず、週の中でバド以外（卓球・バレー・野球・フットサル）も必ず出す。1月の回の書き方は CLAUDE.md 5章（参加費1,500円だけ・「当日、現金またはPayPay」と内訳は書かない・合言葉／参加受付証は書かない・「公式LINE から申し込む」・受付は「名前を伝えて、支払うだけ」）。会場に「※公式で要確認」がある所は駅と徒歩を書かない。

- **制作メモ（12/25 社長「作る係が名前だけ」）**：ストーリーは `content/briefs/日付/` に1本1枚の制作メモを書き、`python3 studio/brief.py --post メモ.json` で作る。メモは 18 素材→19 デザイン（mg_styles の型・uiux の見直し1つ）→20 図解→21 字幕（秒・強調・出し方）→22 動き→23 効果音・間→33 曲 の順に、それぞれのカード（CARDS.md）を見て書く。空き欄があると作れず、quality_check の 17 も減点する。見本は content/briefs/2026-12-25/。

- **台帳（12/25）**：作る前に data/event_status.json（残り人数が分かる開催は数を書く）・data/venues.json（official の会場だけ駅と徒歩を書く）を見る。どちらも quality_check が照らし合わせる。

## 12/26 社長 M：ストーリー①の最初の1秒
- ①の見出しは毎回2種類作り、週の中で A と B を分けて出す（同じ時刻帯の日どうし）。`python3 tools/ab.py add M-<週>-<番号> A|B "Instagram スポーツ" "<①の日時>" "<①の見出し>"`。
- くらべるのは「②まで進んだ割合」（`tools/story_flow.py`・今は平均 0.91）。差が 0.08 未満なら差なし。勝った見出しの形を次の週に使う。
