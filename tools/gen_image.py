"""AI で画像を作る（Gemini・12/26 社長「全部入れて」。元は github/awesome-copilot の generate-image（MIT））。

鍵は GitHub Secrets の GEMINI_API_KEY だけ（チャット・リポジトリ・シェルの設定には書かない）。
この作業場に鍵が無い時は、GitHub Actions の gemini_image.yml（手で動かす）で作り、成果物（artifact）を受け取る。
  python3 tools/gen_image.py "プロンプト" studio/out/ai_xxx.png [--size 1080x1350]
  python3 tools/gen_image.py --batch data/stamp_poses.json out/   （見本の絵をまねして何枚も作る・12/29 社長「最初は Canva、そのあとは真似して」）
  python3 tools/gen_image.py --self-test
決まり：人を描く時は顔をはっきり描かない（後ろ姿・手元・道具・遠景）。「※画像はイメージです」は画像に入れず、キャプションだけに書く（12/27 社長）。
"""
import base64, json, os, sys, urllib.request

MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
RULE = ("No readable faces: show people only from behind, hands, equipment, or far away. "
        "No text, no logos, no watermarks. Bright natural light, Japanese indoor sports facility or cafe feel. ")


MASCOT_RULE = ("Keep the exact same character design, colors, proportions and drawing style as the reference image. "
               "Plain pure white background, full body, no text, no letters, no logos except the one on the hoodie. ")


def _img_part(path):
    mime = "image/png" if path.lower().endswith(".png") else "image/jpeg"
    return {"inlineData": {"mimeType": mime, "data": base64.b64encode(open(path, "rb").read()).decode()}}


def generate(prompt, out, key=None, refs=None, rule=None):
    key = key or os.environ.get("GEMINI_API_KEY", "")
    if not key:
        sys.exit("GEMINI_API_KEY が無い（この作業場には鍵が無い。GitHub の Actions → gemini_image → Run workflow で作る）")
    parts = [_img_part(r) for r in (refs or [])]
    parts.append({"text": "Generate an image: " + (RULE if rule is None else rule) + prompt})
    body = {"contents": [{"parts": parts}],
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


def batch(spec_path, out_dir, key=None, dry=False):
    """spec：{"ref": [見本の絵], "rule": "mascot" か省略, "items": [{"name": "15.png", "prompt": "..."}]}"""
    spec = json.load(open(spec_path, encoding="utf-8"))
    refs = spec.get("ref", [])
    rule = MASCOT_RULE if spec.get("rule") == "mascot" else None
    for r in refs:
        assert os.path.exists(r), "見本が無い：" + r
    done = []
    for it in spec["items"]:
        out = os.path.join(out_dir, it["name"])
        if dry:
            done.append(out); continue
        try:
            generate(it["prompt"], out, key, refs, rule); done.append(out)
        except SystemExit as e:
            print("できなかった：", it["name"], e)
    print(f"{len(done)}/{len(spec['items'])} 枚")
    return done


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--self-test"]:
        import glob
        for f in glob.glob("data/*_poses.json"):
            n = batch(f, "/tmp/gen_test", dry=True)
            assert n, f
        print("self-test OK"); sys.exit(0)
    if a[:1] == ["--batch"] and len(a) >= 3:
        batch(a[1], a[2]); sys.exit(0)
    if len(a) < 2: sys.exit(__doc__)
    generate(a[0], a[1])
