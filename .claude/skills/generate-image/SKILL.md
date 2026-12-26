---
name: generate-image
description: AI で画像を作る（Gemini）。開催後レポートのカルーセル・写真が無い時のストーリー背景・note や X の画像など、「AI 画像を作って」「画像を生成して」と言われた時に使う。マカシェット用（顔をはっきり描かない・※画像はイメージです・鍵は GitHub Secrets だけ）。
license: MIT
---

# 画像を作る（マカシェット用）

元は github/awesome-copilot の `skills/generate-image`（MIT・同じフォルダの LICENSE）。12/26 社長「このプロジェクト用が必須」で、次のように直した。

## 決まり（元の手順より先に守る）

1. **鍵は GitHub Secrets の `GEMINI_API_KEY` だけ。** チャットで鍵を聞かない・リポジトリやシェルの設定に書かない（元のスキルの「鍵をシェルの設定に保存」はやらない）。OpenAI はこの作業場から届かないので使わない。
2. **顔をはっきり描かない**：人は後ろ姿・手元・道具・遠景だけ（`tools/gen_image.py` が毎回プロンプトの頭に入れる）。でき上がりに顔が見えたら `tools/anonymize.py` を通すか、作り直す。
3. **投稿に使う時は「※画像はイメージです」を画像に入れる。** 実際の開催の写真に見せかけない。見ていないこと（人数・盛り上がり）は描かない・書かない。
4. **字は入れない**（日本語の字は崩れる）。字は Claude Code があとから日本語フォント（`studio/fonts/NotoSansCJK-*.ttc`）で入れる。
5. 色はマカシェットの色（TEAL `#18A0B2`・YEL `#FFEC1E`・NAVY `#142A5C`）に合うように、プロンプトに「teal and yellow accents」などを足してよい。
6. 作った物はまず `studio/out/`（コミットしない）。使う物だけ字を入れて `content/instagram/media/` へ。

## 手順

1. 作る物を1行で決める（何の投稿の・どの場面か・縦横の大きさ）。
2. 鍵がこの作業場にある時：
   ```bash
   python3 tools/gen_image.py "badminton shuttlecock and rackets on a gym floor, from above" studio/out/ai_xxx.png
   ```
3. 鍵が無い時（ふつうはこちら）：GitHub Actions の `gemini_image` を手で動かす。
   ```bash
   gh api -X POST repos/kiichi4268/-ai_employees-/actions/workflows/gemini_image.yml/dispatches \
     -f ref=main -f 'inputs[prompt]=...' -f 'inputs[name]=ai_xxx.png'
   ```
   終わったら、その回の artifact（`ai-image`）を `gh api` で受け取り、`studio/out/` に置く。
4. 顔が見えないかを確かめ、字と「※画像はイメージです」を入れる。
5. 品質チェック（`tools/quality_check.py`）のあとで下書きに入れる。

## API（参考・`tools/gen_image.py` の中身）

- `POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent`
- ヘッダー `x-goog-api-key`、本文 `{"contents":[{"parts":[{"text":"Generate an image: ..."}]}],"generationConfig":{"responseModalities":["TEXT","IMAGE"]}}`
- 答えの `candidates[0].content.parts[].inlineData.data`（base64）を保存する。`promptFeedback.blockReason` があれば止められた。
