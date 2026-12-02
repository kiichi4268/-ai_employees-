"""AI社員会議の報告ページ（Artifact 用 HTML）。12/2 社長「会議の終わりの報告は Artifact で」。
使い方: python3 studio/make_meeting_html.py content/meeting/会議_日付.json content/meeting/レベル_日付.json → docs/artifacts/meeting.html
その後 Artifact の publish（url は docs/artifacts/README の会議の URL）。"""
import html, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(sys.argv[1], encoding="utf-8"))
lv = json.load(open(sys.argv[2], encoding="utf-8")) if len(sys.argv) > 2 else None
E = html.escape
KIND = {"答え": "a", "意見": "o", "反論": "r", "質問": "q", "返し": "a", "まとめ": "s"}


def theme(i, t):
    talk = "".join(f'<div class="say k-{KIND.get(k, "o")}"><b>{E(w)}</b><span class="tag">{E(k)}</span><p>{E(s)}</p></div>' for w, s, k in t["talk"])
    allv = "".join(f"<li>{E(x)}</li>" for x in t["all"])
    mat = f'<p class="mat">材料：{E(t["material"])}</p>' if t.get("material") else ""
    return f'''<article class="theme{' hot' if t.get('hot') else ''}" id="t{i}">
<h3><span class="no">{i}</span>{E(t["title"])}</h3>
<p class="data">数字：{E(t["data"])}</p>{mat}
<div class="talk">{talk}</div>
<details><summary>33人全員の一言を見る</summary><ul class="all">{allv}</ul></details>
<div class="land"><b>【着地】</b>{E(t["landing"])}<div class="money">収益：{E(t["money"])}</div></div>
</article>'''


rows = ""
if lv:
    mx = max(r[3] for r in lv["rows"])
    for r in sorted(lv["rows"], key=lambda r: -r[3]):
        rows += f'<div class="emp"><span>{r[0]} {E(r[1])}</span><span class="bar"><i style="width:{r[3] / mx * 100:.0f}%"></i></span><span>LV{r[3] // 100 + 1}・{r[3]}（+{r[4]}）</span></div>'
toc = "".join(f'<a href="#t{i}">{i}</a>' for i in range(1, len(m["themes"]) + 1))
lands = "".join(f'<li><a href="#t{i}">{i}</a> {E(t["landing"])}</li>' for i, t in enumerate(m["themes"], 1))
asks = "".join(f"<li>{E(a)}</li>" for a in m.get("asks", []))
page = f'''<title>AI社員会議の報告</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Dela+Gothic+One&family=Zen+Kaku+Gothic+New:wght@400;700&display=swap">
<style>
/* 会議の議事録：濃紺の帯＝テーマ番号、黄色＝着地、色の札＝発言の種類 */
:root{{--bg:#f3f6f8;--panel:#fff;--ink:#142a5c;--muted:#5b6b86;--line:#d6dee8;--teal:#18a0b2;--yel:#fff3a6;--band:#142a5c;--red:#d93c3c;--ok:#06a055;--q:#d98a12;
--d:"Dela Gothic One","Zen Kaku Gothic New",sans-serif;--b:"Zen Kaku Gothic New","Hiragino Sans",sans-serif}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0c1428;--panel:#132042;--ink:#e8eefb;--muted:#9fb0d0;--line:#26365f;--teal:#3cc4d6;--yel:#4a4410;--band:#0a1022;--red:#ff6b6b;--ok:#3ccf86;--q:#f0a83a;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#0c1428;--panel:#132042;--ink:#e8eefb;--muted:#9fb0d0;--line:#26365f;--teal:#3cc4d6;--yel:#4a4410;--band:#0a1022;--red:#ff6b6b;--ok:#3ccf86;--q:#f0a83a;color-scheme:dark}}
body{{background:var(--bg);color:var(--ink);font-family:var(--b);font-size:15px;line-height:1.7}}
.wrap{{max-width:980px;margin:0 auto;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));padding-block:0 40px}}
header{{background:var(--band);color:#fff;margin-top:calc(-1*env(safe-area-inset-top,0px));padding-top:calc(env(safe-area-inset-top,0px) + 1.8rem);padding-bottom:1.4rem}}
header .wrap{{padding-block:0}} h1{{font-family:var(--d);font-weight:400;font-size:clamp(26px,5vw,38px);margin:0}}
header p{{margin:.3rem 0 0;color:#cfe0ff}}
nav{{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}} nav a{{text-decoration:none;color:var(--ink);background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:.1rem .6rem;font-weight:700;font-size:13px}}
h2{{font-family:var(--d);font-weight:400;font-size:21px;margin:28px 0 10px}}
.sum{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 16px}} .sum li{{margin:4px 0}}
.theme{{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:14px 0}}
.theme.hot{{border-color:var(--red)}} .theme h3{{margin:0 0 6px;font-size:17px;display:flex;gap:10px;align-items:center}}
.no{{background:var(--band);color:#fff;border-radius:6px;padding:0 .5rem;font-size:13px}}
.data,.mat{{color:var(--muted);margin:2px 0;font-size:14px}}
.talk{{display:grid;gap:6px;margin:10px 0}} .say{{border-left:5px solid var(--teal);background:var(--bg);border-radius:6px;padding:6px 10px}}
.say b{{margin-right:8px}} .say p{{margin:2px 0 0}} .tag{{font-size:11px;font-weight:700;border:1px solid currentColor;border-radius:999px;padding:0 .4rem}}
.k-r{{border-color:var(--red)}} .k-r .tag{{color:var(--red)}} .k-q{{border-color:var(--q)}} .k-q .tag{{color:var(--q)}} .k-s{{border-color:var(--band)}} .k-a .tag{{color:var(--teal)}}
details{{margin:6px 0}} summary{{cursor:pointer;font-weight:700;color:var(--teal)}}
.all{{columns:2 260px;font-size:13px;margin:6px 0;padding-left:1.1em}} .all li{{break-inside:avoid;margin:2px 0}}
.land{{background:var(--yel);border-radius:8px;padding:8px 12px;margin-top:8px}} .money{{font-size:13px;color:var(--muted);margin-top:4px}}
.emp{{display:grid;grid-template-columns:140px minmax(0,1fr) 140px;gap:8px;align-items:center;font-size:13px;margin:3px 0}}
.bar{{height:10px;background:var(--line);border-radius:5px;overflow:hidden}} .bar i{{display:block;height:100%;background:var(--teal)}}
.emp span:last-child{{text-align:right;font-variant-numeric:tabular-nums;font-weight:700}}
@media (max-width:560px){{.emp{{grid-template-columns:100px minmax(0,1fr) 110px}}}}
</style>
<header><div class="wrap"><h1>AI社員会議の報告</h1><p>{E(m["date"])} 23:55・テーマ{len(m["themes"])}個・33人全員が各テーマで発言・全員合意で【着地】</p></div></header>
<main class="wrap">
<nav aria-label="テーマ">{toc}<a href="#lv">レベル</a></nav>
<h2>決まったこと（着地の一覧）</h2><ol class="sum">{lands}</ol>
{f'<h2>社長へのお願い</h2><ul class="sum">{asks}</ul>' if asks else ''}
<h2>テーマごとの話し合い</h2>
{"".join(theme(i, t) for i, t in enumerate(m["themes"], 1))}
<h2 id="lv">33人のレベル（今夜の加点つき）</h2>
<div class="sum"><p>{E(lv["note"]) if lv else ""}</p>{rows}</div>
</main>'''
out = os.path.join(ROOT, "docs", "artifacts", "meeting.html")
open(out, "w", encoding="utf-8").write(page)
print(out)
