# メンション許可アカウント一覧（12/2 社長の指示書「ポストメンション投稿設計」）
**ここに無い相手は、本文に @ で入れない（推測で入れない）。** 足す・消すのは社長（またはチャット／知識ドキュメント ⑮ で社長が言った時に Claude Code）。
対象：Instagram 以外の媒体（X・Threads・Facebook・YouTube Shorts・TikTok・Pinterest・note）の本文・キャプション・説明文。Instagram は今の自動投稿のまま（共同投稿者はテーマ21 で別に扱う）。

| 名前 | 媒体 | ID（@ の後ろ） | 使う場面 | 状態 |
|---|---|---|---|---|
| マカシェットスポーツ（アカウント2） | Instagram | macachette_sports | 他の媒体から「Instagram はこちら」 | 使える |
| アカウント1 | Instagram | kkbirthday0129 | 食事・AI の投稿から | 使える |
| アカウント2 | X・Threads・TikTok・YouTube・note・Facebook・Pinterest | 不明 | 各媒体の自分のアカウント | 社長か Muse が ID を入れたら使える |
| 会場・協力先・取引先 | ― | ― | 相手の了承があってから | まだ無し |

## 決まり
- 1投稿のメンションは **2つまで**。同じ相手を毎日続けて入れない（同じ相手は週2回まで）。
- その媒体の ID が「不明」なら入れない。入れられない・エラーの時は、メンションを外した文でそのまま投稿する（投稿を止めない）。
- 止まっている所（食事の告知・Peatix・HP・WordPress・Google ビジネス・ログイン待ちの媒体）には入れない。
- 公式LINE・プロLINE は Muse の担当。Claude Code は文の原稿と、Muse の運用に合わせた案内の整理だけ（設定や配信は触らない）。
- 作り方：Claude Code が Muse投稿リストの本文を書く時に `python3 tools/mentions.py 媒体 "本文"` を通す（許可リストから入れる・無ければそのまま）。
