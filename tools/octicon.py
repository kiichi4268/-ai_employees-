"""GitHub の Octicons（MIT）を、マカシェットの色の PNG にする（12/26 社長「全部入れて」）。

  python3 tools/octicon.py clock studio/out/icon_clock.png [--color "#18A0B2"] [--size 96]
SVG は studio/assets/octicons/ に取っておく（MIT・LICENSE 同梱）。図解・運用マップ・カルーセルの小さな印に使う。
名前の一覧：https://primer.style/octicons （例 clock・check-circle・alert・calendar・people・location・sync・graph）
"""
import argparse, os, subprocess, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "studio", "assets", "octicons")
COLORS = {"teal": "#18A0B2", "yel": "#FFEC1E", "navy": "#142A5C", "red": "#E63946", "white": "#FFFFFF"}


def svg(name):
    p = os.path.join(DIR, f"{name}-24.svg")
    if not os.path.exists(p):
        os.makedirs(DIR, exist_ok=True)
        urllib.request.urlretrieve(f"https://raw.githubusercontent.com/primer/octicons/main/icons/{name}-24.svg", p)
    return open(p, encoding="utf-8").read()


def png(name, out, color="#18A0B2", size=96):
    color = COLORS.get(color, color)
    s = svg(name).replace("<svg ", f'<svg fill="{color}" width="{size}" height="{size}" ', 1)
    html = f"<html><body style='margin:0;background:transparent'>{s}</body></html>"
    js = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:%d,height:%d}});
await p.setContent(process.argv[1]);await p.locator('svg').screenshot({path:process.argv[2],omitBackground:true});await b.close();})();""" % (size, size)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    subprocess.run(["node", "-e", js, html, out], check=True)
    print("作った：" + out)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("name"); a.add_argument("out")
    a.add_argument("--color", default="#18A0B2"); a.add_argument("--size", type=int, default=96)
    x = a.parse_args(); png(x.name, x.out, x.color, x.size)
