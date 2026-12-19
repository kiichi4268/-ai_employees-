// Artifact を出す前に、表示が止まっていないか確かめる（12/16。12/19 から地図1枚＋タブ4つ＋会議室）
// 使い方：node tools/check_artifacts.js
const {chromium}=require('playwright');const path=require('path');
(async()=>{const b=await chromium.launch();let ng=0;
for(const f of ['unyou_map_1203','ichinichi_1208','gohashira_1204','kaigishitsu','mikanryou','jidouka']){
 const p=await b.newPage();const e=[];p.on('pageerror',x=>e.push(x.message));
 await p.goto('file://'+path.resolve(__dirname,'../docs/artifacts/'+f+'.html'));await p.waitForTimeout(1200);
 console.log(f,e.length?'NG '+e.join(' | '):'OK');if(e.length)ng++;await p.close();}
await b.close();process.exit(ng?1:0);})();
