"""AI で画像を作る（Gemini・12/26 社長「全部入れて」。元は github/awesome-copilot の generate-image（MIT））。

鍵は GitHub Secrets の GEMINI_API_KEY だけ（チャット・リポジトリ・シェルの設定には書かない）。
この作業場に鍵が無い時は、GitHub Actions の gemini_image.yml（手で動かす）で作り、成果物（artifact）を受け取る。
  python3 tools/gen_image.py "プロンプト" studio/out/ai_xxx.png [--size 1080x1350]
  python3 tools/gen_image.py --batch data/stamp_poses.json out/   （見本の絵をまねして何枚も作る・12/29 社長「最初は Canva、そのあとは真似して」）
  python3 tools/gen_image.py "プロンプト" out/x.png --rule manga   （漫画の人物・顔を描く・12/30）
  python3 tools/gen_image.py --self-test
決まり：人を描く時は顔をはっきり描かない（後ろ姿・手元・道具・遠景）。「※画像はイメージです」は画像に入れず、キャプションだけに書く（12/27 社長）。
"""
import base64, json, os, sys, urllib.request, urllib.error

MODEL = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-2.5-flash-image")
RULE = ("No readable faces: show people only from behind, hands, equipment, or far away. "
        "No text, no logos, no watermarks. Bright natural light, Japanese indoor sports facility or cafe feel. ")


MASCOT_RULE = ("Keep the exact same character design, colors, proportions and drawing style as the reference image. "
               "Plain pure white background, full body, no text, no letters, no logos except the one on the hoodie. ")


# 漫画の人物（12/30 社長：マスターとハルトは AI 制作の架空の人物なので顔を描く・作者の人物や絵はまねしない）
MANGA_RULE = ("Original fictional characters only (do not copy any existing artist, anime or manga character). "
              "Japanese anime manga style, clean detailed linework, soft cel shading, expressive faces drawn clearly. "
              "No text, no letters, no speech bubbles, no logos, no watermarks. ")
RULES = {"mascot": MASCOT_RULE, "manga": MANGA_RULE}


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
    try:
        d = json.load(urllib.request.urlopen(req, timeout=120))
    except urllib.error.HTTPError as e:   # 429 の中身（回数の上限か・無料の枠が 0 か）を見えるように（12/30）
        msg = e.read().decode("utf-8", "replace")[:400]
        raise RuntimeError(f"HTTP {e.code}：{msg}")
    if d.get("promptFeedback", {}).get("blockReason"):
        sys.exit("止められた：" + d["promptFeedback"]["blockReason"])
    for c in d.get("candidates", []):
        for p in c.get("content", {}).get("parts", []):
            if p.get("inlineData", {}).get("data"):
                os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
                open(out, "wb").write(base64.b64decode(p["inlineData"]["data"]))
                print("作った：" + out); return out
    sys.exit("画像が返ってこなかった：" + json.dumps(d)[:300])


# ---- 代わりの AI（12/29 社長「それぞれが切れたら変わりを行う」）----
# 順番：Gemini → Cloudflare Workers AI → Pollinations（鍵なし）→ Hugging Face（12/29 37人で決定）。どれも無料の枠。
# 見本の絵をまねできるのは Gemini だけ。見本が要る絵（スタンプ・キャラクター）は Gemini で止まったら Canva（手）に回し、ほかの AI には回さない。
def _cloudflare(prompt, out):
    acc, tok = os.environ.get("CF_ACCOUNT_ID", ""), os.environ.get("CF_API_TOKEN", "")
    if not (acc and tok): raise RuntimeError("Cloudflare の鍵なし")
    req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{acc}/ai/run/@cf/black-forest-labs/flux-1-schnell",
                                 data=json.dumps({"prompt": prompt}).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req, timeout=120))
    img = (d.get("result") or {}).get("image")
    if not img: raise RuntimeError("Cloudflare：画像なし " + json.dumps(d)[:200])
    open(out, "wb").write(base64.b64decode(img))


def _huggingface(prompt, out):
    tok = os.environ.get("HF_TOKEN", "")
    if not tok: raise RuntimeError("Hugging Face の鍵なし")
    req = urllib.request.Request("https://router.huggingface.co/hf-inference/models/black-forest-labs/FLUX.1-schnell",
                                 data=json.dumps({"inputs": prompt}).encode(), method="POST",
                                 headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"})
    b = urllib.request.urlopen(req, timeout=180).read()
    if b[:4] not in (b"\x89PNG", b"\xff\xd8\xff\xe0", b"\xff\xd8\xff\xe1") and not b.startswith(b"\xff\xd8"):
        raise RuntimeError("Hugging Face：画像でない " + b[:150].decode("utf-8", "ignore"))
    open(out, "wb").write(b)


def _pollinations(prompt, out, w=1024, h=1024):
    import urllib.parse
    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}?width={w}&height={h}&nologo=true&private=true&model=flux"
    b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "image-client"}), timeout=180).read()
    if not (b.startswith(b"\x89PNG") or b.startswith(b"\xff\xd8")): raise RuntimeError("Pollinations：画像でない")
    open(out, "wb").write(b)


def generate_any(prompt, out, refs=None, rule=None):
    """切れたら次へ。見本つき（refs）の時は Gemini だけ。どれで作ったかを返す。"""
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    full = (RULE if rule is None else rule) + prompt
    tries = [("Gemini", lambda: generate(prompt, out, None, refs, rule))]
    if not refs:
        tries += [("Cloudflare", lambda: _cloudflare(full, out)), ("Pollinations", lambda: _pollinations(full, out)),
                  ("HuggingFace", lambda: _huggingface(full, out))]
    errs = []
    for name, f in tries:
        try:
            f(); print(f"作った（{name}）：{out}"); return name
        except (SystemExit, Exception) as e:
            errs.append(f"{name}：{e}"); print("次へ →", errs[-1][:600])
    raise RuntimeError("全部だめ：" + " / ".join(x[:80] for x in errs))


def batch(spec_path, out_dir, key=None, dry=False):
    """spec：{"ref": [見本の絵], "rule": "mascot" か省略, "items": [{"name": "15.png", "prompt": "..."}]}"""
    spec = json.load(open(spec_path, encoding="utf-8"))
    refs = spec.get("ref", [])
    rule = RULES.get(spec.get("rule"))
    for r in refs:
        assert os.path.exists(r), "見本が無い：" + r
    done = []
    for it in spec["items"]:
        out = os.path.join(out_dir, it["name"])
        if dry:
            done.append(out); continue
        try:
            generate_any(it["prompt"], out, refs, rule); done.append(out)
        except Exception as e:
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
    rule = None
    if "--rule" in a:
        i = a.index("--rule"); rule = RULES[a[i + 1]]; a = a[:i] + a[i + 2:]
    if len(a) < 2: sys.exit(__doc__)
    generate_any(a[0], a[1], rule=rule)
