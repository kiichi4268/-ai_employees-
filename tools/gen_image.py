"""AI で画像を作る（Gemini・12/26 社長「全部入れて」。元は github/awesome-copilot の generate-image（MIT））。

鍵は GitHub Secrets の GEMINI_API_KEY だけ（チャット・リポジトリ・シェルの設定には書かない）。
この作業場に鍵が無い時は、GitHub Actions の gemini_image.yml（手で動かす）で作り、成果物（artifact）を受け取る。
  python3 tools/gen_image.py "プロンプト" studio/out/ai_xxx.png [--size 1080x1350]
決まり：人を描く時は顔をはっきり描かない（後ろ姿・手元・道具・遠景）。「※画像はイメージです」は画像に入れず、キャプションだけに書く（12/27 社長）。
"""
import base64, json, os, sys, urllib.request

MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
RULE = ("No readable faces: show people only from behind, hands, equipment, or far away. "
        "No text, no logos, no watermarks. Bright natural light, Japanese indoor sports facility or cafe feel. ")


def generate(prompt, out, key=None):
    key = key or os.environ.get("GEMINI_API_KEY", "")
    if not key:
        sys.exit("GEMINI_API_KEY が無い（この作業場には鍵が無い。GitHub の Actions → gemini_image → Run workflow で作る）")
    body = {"contents": [{"parts": [{"text": "Generate an image: " + RULE + prompt}]}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}
    req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                                 data=json.dumps(body).encode(), method="POST",
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    if d.get("promptFeedback", {}).get("blockReason"):
        sys.exit("止められた：" + d["promptFeedback"]["blockReason"])
    for c in d.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if p.get("inlineData", {}).get("data"):
                os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
                open(out, "wb").write(base64.b64decode(p["inlineData"]["data"]))
                print("作った：" + out); return out
    sys.exit("画像が返ってこなかった：" + json.dumps(d)[:300])


if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    generate(sys.argv[1], sys.argv[2])
