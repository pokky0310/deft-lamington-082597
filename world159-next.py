from pathlib import Path
import gzip,json
BASE_RUN=49027244429
LABEL="WORLD159 Stage164 — diagnostic startup profiling (no release)"
QA="movement"
site=Path("_site")
page=site/"world159-preview.html"
src=(site/"world159-game.js").read_text()
html=page.read_text()
assert 'world163Shore' in src
# Production files are kept unchanged except release-marker comment; this
# diagnostics-only run is explicitly stopped before publication.
page.write_text(html.replace("</head>","<!-- Stage164 diagnostics only -->\n</head>",1))
old='function progress(id,done,total,text){'
new='function progress(id,done,total,text){const now=performance.now();const m=window.world164Phases||(window.world164Phases={});const p=m[id]||(m[id]={first:now,last:now,changes:0,done:0,total:0,text:""});if(p.done!==done||p.total!==total||p.text!==text){p.last=now;p.changes++;p.done=done;p.total=total;p.text=text;}'
assert html.count(old)==1
qahtml=html.replace(old,new,1)
hook="""
window.world164QA=()=>({
 ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
 frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),
 camera:a.position.toArray(),house:window.world120Residence?.audit()?.loaded??false,
 bootMs:performance.getEntriesByName('world118:interactive')[0]?.startTime??null,
 marks:Object.fromEntries(performance.getEntriesByType('mark').map(x=>[x.name,Math.round(x.startTime)])),
 phases:window.world164Phases??{},assets:window.WORLD159_ASSETS?.stats?.()??null,
 module:{importMs:window.__WORLD159_MODULE_IMPORT_MS__,decompressMs:window.__WORLD159_GZIP_DECOMPRESS_MS__,bytes:window.__WORLD159_GZIP_TRANSFER_BYTES__},
 shore:window.world163Shore??null
});
"""
out=src+"\n"+hook
(site/"world159-game-qa.js").write_text(out)
(site/"world159-game-qa.js.gz").write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
(site/"world159-qa.html").write_text(qahtml.replace("world159-game.js.gz","world159-game-qa.js.gz").replace("world159-game.js","world159-game-qa.js"))
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const all={};
for(const mobile of [false,true]){
 const device=mobile?'mobile':'desktop';
 await withGame({hook:'world164QA',mobile,width:mobile?390:1000,height:mobile?844:650,output:'qa-results/'+device,profileStartup:true,bootMs:180000},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,'actual interactive boot',180000);
  assert.equal(ready.failed,false);assert.equal(ready.contextLost,false);assert.ok(ready.house&&ready.bootMs>0);
  all[device]={...ready,profile:q.startupProfile};
  console.log('WORLD159 Stage164 diagnostic',JSON.stringify({device,...all[device]}));
  const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
  if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
  const before=await q.call();await q.frames(before.frame,2);await q.shot('01_playable');
 });
}
fs.writeFileSync('qa-results/startup-breakdown.json',JSON.stringify(all,null,2));
console.log('Stage164 diagnostics complete; deliberately prevent publication');
throw Error('DIAGNOSTICS_ONLY_NO_PUBLICATION');
""")
print("Stage164 detailed startup diagnostics ready")
