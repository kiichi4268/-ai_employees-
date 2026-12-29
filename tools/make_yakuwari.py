"""33人の役割の一覧と「33人の会社（教室）」を data/yakuwari_33.json から作る（12/28 社長）。
python3 tools/make_yakuwari.py            → docs/artifacts/yakuwari_33.html と kousei/30 の表
python3 tools/make_yakuwari.py --self-test
担当は毎日 JSON を直して作り直す。行は消さない（12/28 社長）。"""
import json, html, sys, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
SRC = R / "data/yakuwari_33.json"
LV = R / "data/yakuwari_levels.json"
OUT = R / "docs/artifacts/yakuwari_33.html"
GROUP = [("01", "05", "リサーチ", "#1c6fd1"), ("06", "09", "企画", "#7a4fd6"), ("10", "13", "文", "#e08a00"),
         ("14", "17", "チェック", "#d14343"), ("18", "23", "画像・動画", "#18a0b2"), ("24", "29", "運用・数字", "#2f9e5b"),
         ("30", "32", "監督", "#142a5c"), ("33", "33", "画像・動画", "#18a0b2")]

def group(no):
    for a, b, n, c in GROUP:
        if a <= no <= b:
            return n, c
    return "", "#888"

HAIR = ["#2b1d14", "#4a3020", "#151515", "#6b4a2b", "#3a2a22", "#1f1a17"]

def build(d, lv=None):
    e = html.escape
    lv = lv or {}
    cards, desks = "", ""
    for r in d["rows"]:
        g, c = group(r["no"])
        L = lv.get(r["no"])
        lvt = f'<span class="lv">LV{L["lv"]}・EXP {L["exp"]}（次まで {L["next"]}）</span>' if L else ""
        lvs = f'LV{L["lv"]}' if L else ""
        hair = HAIR[int(r["no"]) % len(HAIR)]
        cards += (f'<div class="c"><div class="n" style="background:{c}">{r["no"]}</div><div class="b"><div class="t">{e(r["name"])}<span class="g">{g}</span>{lvt}</div>'
                  f'<div class="r"><b>担当</b>{e(r["job"])}</div><div class="r x"><b>やらない</b>{e(r["not"])}</div>'
                  f'<div class="m"><span>⏰ {e(r["time"])}</span><span>✍ {e(r["where"])}</span><span>→ {e(r["to"])}</span><span>代わり：{e(r["sub"])}</span></div></div></div>')
        hrs = []
        for w in r["when"]:
            if isinstance(w, list):
                hrs.append({"r": w})
            else:
                for rg in d["common_hours"][w]:
                    hrs.append({"r": rg, "k": w})
        desks += (f'<div class="desk" data-h=\'{json.dumps(hrs)}\' style="--c:{c}"><div class="pc"><div class="scr"></div></div><div class="per" style="--h:{hair}"><div class="hd"></div><div class="bd"></div></div>'
                  f'<div class="dept" style="background:{c}"></div><div class="lvb">{lvs}</div><div class="lab">{r["no"]} {e(r["name"])}</div><div class="st">休み</div><div class="z">z z</div></div>')
    pc, pd = "", ""
    PCOL = {"Muse": "#c2410c", "置き場": "#6b7280"}
    for r in d.get("partners", []):
        c = PCOL.get(r["group"], "#888")
        pc += (f'<div class="c"><div class="n" style="background:{c};font-size:20px">{r["no"]}</div><div class="b"><div class="t">{e(r["name"])}<span class="g">{r["group"]}</span></div>'
               f'<div class="r"><b>担当</b>{e(r["job"])}</div><div class="r x"><b>やらない</b>{e(r["not"])}</div>'
               f'<div class="m"><span>⏰ {e(r["time"])}</span><span>✍ {e(r["where"])}</span><span>→ {e(r["to"])}</span><span>代わり：{e(r["sub"])}</span></div></div></div>')
        hrs = [{"r": w} for w in r["when"]]
        hair = HAIR[hash(r["no"]) % len(HAIR)]
        body = '<div class="per" style="--h:%s"><div class="hd"></div><div class="bd"></div></div>' % hair if r["group"] == "Muse" else ('<div class="rack"><i></i><i></i><i></i></div>' if r["no"] == "GH" else '<div class="shelf"><i></i><i></i><i></i><i></i></div>')
        pd += (f'<div class="desk part" data-h=\'{json.dumps(hrs)}\' style="--c:{c}"><div class="pc"><div class="scr"></div></div>{body}'
               f'<div class="lvb" style="background:{c};color:#fff">{r["group"]}</div><div class="lab">{e(r["name"])}</div><div class="st">休み</div><div class="z">z z</div></div>')
    return TPL.replace("{{CARDS}}", cards).replace("{{DESKS}}", desks).replace("{{PCARDS}}", pc).replace("{{PDESKS}}", pd)

TPL = r'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>33人の役割と会社</title><style>
body{margin:0;background:#f3f6fa;font-family:"Noto Sans CJK JP","Hiragino Sans",sans-serif;color:#142a5c}
.wrap{max-width:1100px;margin:0 auto}
h1{background:#142a5c;color:#fff;margin:0;padding:24px 28px;font-size:32px}h1 small{display:block;font-size:17px;color:#ffec1e;margin-top:6px}
h2{margin:26px 22px 4px;font-size:26px}.lead{margin:0 22px;color:#5a6680;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px;padding:16px 22px}
.c{display:flex;background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 1px 3px #0002}
.n{color:#fff;font-size:26px;font-weight:800;width:56px;display:flex;align-items:center;justify-content:center;flex:none}
.b{padding:10px 12px;flex:1}.t{font-size:21px;font-weight:800;margin-bottom:4px}.g{font-size:12px;font-weight:700;color:#5a6680;border:1px solid #dfe4ec;border-radius:20px;padding:1px 8px;margin-left:8px;vertical-align:3px}
.r{font-size:15px;margin:3px 0;line-height:1.45}.r b{display:inline-block;background:#e6f6f8;color:#0d6f7c;border-radius:6px;padding:0 6px;margin-right:6px;font-size:12px}
.r.x b{background:#fde8e8;color:#b42318}.m{display:flex;flex-wrap:wrap;gap:3px 10px;font-size:12.5px;color:#5a6680;margin-top:5px}
.room{margin:12px 22px 30px;background:linear-gradient(#fdf6e3 0 70%,#e9d8b4 70%);border-radius:18px;padding:18px;box-shadow:inset 0 0 0 6px #c9a66b}
.board{background:#1f4d3a;color:#fff;border:8px solid #8a6a3b;border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px}
.board .clk{font-size:34px;font-weight:800;letter-spacing:2px}.board .now{font-size:18px}.board .now b{color:#ffec1e;font-size:26px}
.desks{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:14px;margin-top:18px}
.desk{position:relative;background:#b98a52;border-radius:8px;height:120px;padding-top:6px;text-align:center;box-shadow:0 4px 0 #8a6a3b;filter:grayscale(.75);opacity:.7;transition:.4s}
.per{position:absolute;left:50%;top:40px;transform:translateX(-50%);width:56px;height:48px}
.hd{position:absolute;left:50%;top:0;transform:translateX(-50%);width:26px;height:28px;border-radius:50% 50% 46% 46%;background:radial-gradient(circle at 50% 80%,#e9b48f 0 34%,var(--h) 35%)}
.bd{position:absolute;left:50%;top:24px;transform:translateX(-50%);width:52px;height:26px;border-radius:22px 22px 6px 6px;background:var(--c)}
.lvb{position:absolute;left:6px;top:5px;font-size:11px;font-weight:800;background:#142a5c;color:#ffec1e;border-radius:8px;padding:0 6px}
.lv{white-space:nowrap;display:inline-block;font-size:12px;font-weight:800;color:#142a5c;background:#ffec1e;border-radius:20px;padding:1px 8px;margin-left:6px;vertical-align:3px}
.pc{position:absolute;left:50%;top:10px;transform:translateX(-50%);width:64px;height:38px;background:#333;border-radius:4px;padding:3px}
.scr{width:100%;height:100%;background:#556;border-radius:2px}
.lab{position:absolute;bottom:22px;left:0;right:0;font-size:12px;font-weight:800;color:#fff;text-shadow:0 1px 2px #0008}
.st{position:absolute;bottom:4px;left:50%;transform:translateX(-50%);font-size:11px;background:#fff;border-radius:10px;padding:0 8px;color:#5a6680}
.z{position:absolute;right:8px;top:4px;font-size:13px;color:#5a6680;font-weight:800;animation:zz 2.4s infinite}
.desk.on{filter:none;opacity:1;box-shadow:0 4px 0 #8a6a3b,0 0 0 3px #ffec1e}
.desk.on .per{animation:bob .6s infinite alternate}.desk.on .bd:after{content:"";position:absolute;left:4px;right:4px;top:-2px;height:6px;border-radius:4px;background:#e9b48f;animation:type .3s infinite alternate}.desk.on .scr{background:linear-gradient(90deg,#7fe 0 30%,#5cd 30%);animation:type .5s steps(3) infinite}
.desk.on .st{background:#ffec1e;color:#142a5c;font-weight:800}.desk.on .z{display:none}
@keyframes bob{to{transform:translate(-50%,-4px)}}@keyframes type{50%{background-position:20px 0;opacity:.75}}@keyframes zz{50%{transform:translateY(-6px);opacity:.4}}
.aisle{text-align:center;margin:18px 0 0;font-weight:800;color:#8a6a3b}
.desk.part{background:#d8b98a}
.shelf{position:absolute;left:50%;top:46px;transform:translateX(-50%);display:flex;gap:3px}.shelf i{width:9px;height:30px;background:var(--c);border-radius:2px;opacity:.85}.shelf i:nth-child(2){height:24px;margin-top:6px;background:#ffec1e}.shelf i:nth-child(3){background:#18a0b2}
.desk.on .shelf{animation:bob .8s infinite alternate}
.rack{position:absolute;left:50%;top:44px;transform:translateX(-50%);display:flex;flex-direction:column;gap:3px}.rack i{display:block;width:40px;height:9px;background:#14285c;border-radius:2px;position:relative}.rack i:after{content:"";position:absolute;right:4px;top:2px;width:5px;height:5px;border-radius:50%;background:#18a0b2}.desk.on .rack i:after{background:#3ddc6a;animation:blink 1s infinite}@keyframes blink{50%{opacity:.2}}
.dept{position:absolute;top:0;left:0;right:0;height:8px;border-radius:8px 8px 0 0;z-index:2}
.tools{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;justify-content:space-between;margin:10px 0}
.dleg{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:13px;font-weight:700}.dleg i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:4px;vertical-align:-1px}
#onlybtn{font:inherit;font-weight:900;font-size:14px;border:2px solid #142a5c;background:#fff;color:#142a5c;border-radius:99px;padding:6px 14px;cursor:pointer}
#onlybtn[aria-pressed="true"]{background:#142a5c;color:#ffec1e}
.room.only .desk:not(.on){display:none}
.key{margin:10px 0 0;font-size:13px;color:#5a6680}
</style></head><body><div class="wrap">
<h1>33人の役割と会社<small>担当は毎日直す・行は消さない（12/28 社長）。LV と EXP は毎晩 23:55 に書き直す</small></h1>
<h2>33人の会社（いまの時刻で動く・Muse と Obsidian と GitHub も）</h2>
<p class="lead">後ろ姿で机に向かっています。黄色い枠でパソコンが光り、手が動いている人が「いま動いている」人。灰色で z z の人は休み。時刻は日本時間。</p>
<div class="room"><div class="board"><div class="clk" id="clk">--:--</div><div class="now">いま動いている：<b id="cnt">0</b> 人<span id="what"></span></div></div>
<div class="tools"><div class="dleg"><span><i style="background:#1c6fd1"></i>リサーチ</span><span><i style="background:#7a4fd6"></i>企画</span><span><i style="background:#e08a00"></i>文</span><span><i style="background:#d14343"></i>チェック</span><span><i style="background:#18a0b2"></i>画像・動画</span><span><i style="background:#2f9e5b"></i>運用・数字</span><span><i style="background:#142a5c"></i>監督</span></div><button type="button" id="onlybtn" aria-pressed="false">動いている人だけ</button></div>
<div class="desks">{{DESKS}}</div>
<div class="aisle">― 一緒に動く仲間 ―</div><div class="desks">{{PDESKS}}</div>
<p class="key">Muse 1・2＝7:00〜22:30 の決まった時刻／Muse 3＝6:30・12:30・18:30・21:30／Obsidian＝Muse が書く朝と Claude Code が読む 8:00・23:55／GitHub＝1日中（毎時5分の投稿・3:00 見回り・5:00 下準備）。<br>8:00＝朝の回／20:00＝今日のタスク／21:00〜＝制作（月・水・金・日）／23:55〜1:55＝会議（33人全員）／3:00＝夜中の見回り（32）</p></div>
<h2>33人の役割（1人ずつ）</h2>
<div class="grid">{{CARDS}}</div>
<h2>一緒に動く仲間（Muse 1〜3・Obsidian・GitHub）</h2><div class="grid">{{PCARDS}}</div>
</div><script>
const MAKE=[0,1,3,5];
function tick(){const n=new Date(new Date().toLocaleString("en-US",{timeZone:"Asia/Tokyo"}));let h=n.getHours()+n.getMinutes()/60;const dow=n.getDay();
document.getElementById("clk").textContent=String(n.getHours()).padStart(2,"0")+":"+String(n.getMinutes()).padStart(2,"0");
let c=0,ks=new Set();document.querySelectorAll(".desk").forEach(d=>{const hs=JSON.parse(d.dataset.h);let on=false;
for(const x of hs){const [a,b]=x.r;let d0=dow,hh=h;if(b>24&&h<b-24){hh=h+24;d0=(dow+6)%7;}
if(x.k==="制作"&&!MAKE.includes(d0))continue;if(hh>=a&&hh<b){on=true;if(x.k)ks.add(x.k);}}
d.classList.toggle("on",on);d.querySelector(".st").textContent=on?"作業中":"休み";if(on)c++;});
document.getElementById("cnt").textContent=c;document.getElementById("what").textContent=NOW?"（"+NOW+"）":(ks.size?"（"+[...ks].join("・")+"の回）":"");}
let NOW="";addEventListener("message",e=>{if(e.data&&e.data.mcNow&&e.data.mcNow!==NOW){NOW=e.data.mcNow;tick();}});
document.getElementById("onlybtn").addEventListener("click",function(){const on=this.getAttribute("aria-pressed")!=="true";this.setAttribute("aria-pressed",on);document.querySelector(".room").classList.toggle("only",on);this.textContent=on?"全員を出す":"動いている人だけ";});
tick();setInterval(tick,30000);
{const f=()=>{try{parent.postMessage({mcH:document.documentElement.scrollHeight},"*")}catch(e){}};addEventListener("load",f);setInterval(f,1500);new ResizeObserver(f).observe(document.documentElement);}
</script></body></html>'''

def table(d):
    h = "| No. | ①担当 | ②やらない事 | ③時間 | ④書く所 | ⑤渡す相手 | ⑥代わり |\n|---|---|---|---|---|---|---|\n"
    return h + "".join(f'| {r["no"]} {r["name"]} | {r["job"]} | {r["not"]} | {r["time"]} | {r["where"]} | {r["to"]} | {r["sub"]} |\n' for r in d["rows"])

def self_test():
    d = json.loads(SRC.read_text(encoding="utf-8"))
    assert len(d["rows"]) == 33, "33人そろっていない（行は消さない）"
    assert [r["no"] for r in d["rows"]] == [f"{i:02d}" for i in range(1, 34)]
    for r in d["rows"]:
        for w in r["when"]:
            assert isinstance(w, list) or w in d["common_hours"], w
    s = build(d)
    assert s.count('class="desk"') == 33 and s.count('class="c"') == 33 + len(d.get('partners', []))
    assert s.count('class="desk part"') == len(d.get('partners', []))
    print("self-test OK")

if __name__ == "__main__":
    if "--self-test" in sys.argv:
        self_test(); sys.exit()
    d = json.loads(SRC.read_text(encoding="utf-8"))
    assert len(d["rows"]) == 33
    lv = json.loads(LV.read_text(encoding="utf-8"))["lv"] if LV.exists() else {}
    OUT.write_text(build(d, lv), encoding="utf-8")
    p = R / "ai_employees/kousei/30_役割の一覧.md"
    s = p.read_text(encoding="utf-8")
    mark = "## 33人（12/28 案）"
    i = s.find(mark)
    s = (s[:i] if i >= 0 else s + "\n") + mark + "（担当は data/yakuwari_33.json を直して tools/make_yakuwari.py で作り直す・行は消さない）\n\n" + table(d)
    p.write_text(s, encoding="utf-8")
    print("作った:", OUT.relative_to(R))
