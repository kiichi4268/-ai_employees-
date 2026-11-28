# Obsidian（Drive）の中身と読み書きの仕方（11/28・Claude Code 用）
- 保管庫：Drive「Obsidian_他のSNS（週1まとめ）」1Qca9kju8Sox26oWYQ5jVv4qnQ3ksdv5f（アカウント1が持ち主・2が編集者・リンクで誰でも閲覧）
- 元の文は repo の kousei/obsidian/（ここを直す → Drive に作り直す）。確認の記録は obsidian/確認ログ.md（Drive の 99_System にも同じ物）
## 読み書きの方法（クラウドの Claude Code にはローカルの同期フォルダは無い）
| したい事 | 道具 |
|---|---|
| 一覧 | Drive の search_files（parentId＝フォルダ ID。nextPageToken で最後まで） |
| 読む | Drive の read_file_content（.md・ドキュメント）／ログインなしなら drive.usercontent.google.com/download?export=download&id=ID |
| 新しく置く | Drive の create_file（text/markdown・変換しない） |
| 直す（.md） | 上書きできない → 作り直してゴミ箱へ。目次・入り方・確認ログの ID を直す |
| 直す（毎日） | Google ドキュメント（今日の1枚・受け取り箱）を Google Docs の update_doc で書き換える |
| 移す | Drive の update_file（parentId）。人のノートは動かさない（Dola 1 の案がある時だけ） |
## 主な ID
- 目次 1857yuRAxACI_yyCxr7RNWZ2FjQ1Gwb9z／入り方 1atsVqLUSs1zZHDQZ_K4UffPO8V4r279p／紐づけチェック 1tCL3t6eApazvqQvAIJqHoJBnYVH2yxk4／確認ログ 1-x8Vq-uhmDxGs5eWaKlpA3tufj7-9fZU
- 今日の1枚（ドキュメント）18w45quT1Vl9IwDZQG2yk77Z6iqwqaTYQc0XHdEK-EEo → Web の AI は https://docs.google.com/document/d/18w45quT1Vl9IwDZQG2yk77Z6iqwqaTYQc0XHdEK-EEo/export?format=txt
- 受け取り箱（ドキュメント）1981fAfbqiv4GzFhJV4bWMqM2LQYN6N0pa9eAdtUDxfM
- フォルダ：00_Inbox 1wQFYNMDabMe2YFIEcBqCxCiWwmOdZJ-o／01 1N9FKmyTp2uK-vRVhJ-CmGCNwwUK9Leix／02 1HhQ4zqdTYvqvminUrRzbxcjonWaWMSbl／03 1TxU6OjL3G_S2FGGs8Z-Ffitz5KVWQSSQ／80 1kLxaYkIz37t2Licyb09PkElv9y0p8Lfq／99 1oujH-qFF0y7soxpbsEXV5YzwoZpVZrZe
## グラフビューの地図（11/28）
- 真ん中：00_地図_全部つなぐ.md（直下）→ フォルダの地図7つ（各フォルダに 地図_00〜99）＋中身の地図4つ（社員と部署・仕組みとルール・SNSごと・AIごと）。全240ノートが地図から2歩以内
- 元の文：kousei/obsidian/maps/。作り方：Drive の一覧（search_files・nextPageToken で最後まで）→ python で [[名前]] の地図を作る → 古い地図をゴミ箱 → 作り直し
- 日曜21:00 に作り直す（新しいノートを足す）。人のノートの中身は書き換えない（地図からつなぐだけ）
