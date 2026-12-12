from pathlib import Path
import gzip
BASE_RUN=48969894692
LABEL="WORLD159 Stage160d — cooperative scheduling and remove redundant warmup"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
src=js.read_text()
html=page.read_text()
# Keep every preexisting work batch and error handler. Avoid nested timer
# clamping during startup only. Periodically use a normal timer to let the
# browser handle progress painting and other task sources.
helper="""
const world160Queue=[],world160Channel=new MessageChannel();
window.world160SchedulerStats={fast:0,timer:0};
world160Channel.port1.onmessage=()=>{const callback=world160Queue.shift();if(callback)callback();};
function world160Schedule(callback){
 const stats=window.world160SchedulerStats;
 if(window.boot47?.state?.done||window.boot47?.state?.failed||stats.fast%24===23&&stats.timer<Math.floor((stats.fast+1)/24)){
  stats.timer++;setTimeout(callback,0);return;
 }
 stats.fast++;world160Queue.push(callback);world160Channel.port2.postMessage(0);
}
"""
# The boot object is initialized by the existing HTML before module execution.
old='const i=()=>new Promise(A=>setTimeout(A,0)),c=new A.Scene'
new='const i=()=>new Promise(A=>world160Schedule(A)),c=new A.Scene'
assert src.count(old)==1
src=src.replace(old,new,1)
old='function Fs(A){setTimeout(()=>{try{A()}catch(A){ds(A)}},0)}'
new='function Fs(A){world160Schedule(()=>{try{A()}catch(A){ds(A)}})}'
assert src.count(old)==1
src=src.replace(old,new,1)
old='M||window.world120Residence.warm145(),performance.mark("world145:residence-warmup-ready")'
assert src.count(old)==1
src=src.replace(old,'performance.mark("world145:residence-warmup-ready")',1)
src=helper+src
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
assert html.count('</head>')==1
html=html.replace('</head>','<!-- Stage160d: cooperative task scheduling -->\n</head>',1)
page.write_text(html)
# Separate QA modules use the same actual production code plus read-only counters.
hook="""
window.world159StartupQA=()=>({
 ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
 frame:RENDERER.info.render.frame,calls:RENDERER.info.render.calls,triangles:RENDERER.info.render.triangles,contextLost:RENDERER.getContext().isContextLost(),
 camera:CAMERA.position.toArray(),
 house:window.world120Residence?.audit()?.loaded??false,
 player:window.world120Residence?.parkingStatus159?.()?.player??null,
 bootMs:performance.getEntriesByName('world118:interactive')[0]?.startTime??null,
 marks:Object.fromEntries(performance.getEntriesByType('mark').filter(x=>/^world(118|145):/.test(x.name)).map(x=>[x.name,Math.round(x.startTime)])),
 compile:window.world159StartupCompile159??null,scheduler:window.world160SchedulerStats
});
""".replace("RENDERER","n").replace("CAMERA","a")
qa=src+"\n"+hook
(site/"world159-game-qa.js").write_text(qa)
(site/"world159-game-qa.js.gz").write_bytes(gzip.compress(qa.encode(),compresslevel=6,mtime=0))
# Substitute only module file references. No public diagnostic hook.
qa_html=html.replace("world159-game.js.gz","world159-game-qa.js.gz").replace("world159-game.js","world159-game-qa.js")
assert qa_html!=html
(site/"world159-qa.html").write_text(qa_html)
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';
for(const mobile of [false,true]){
 const device=mobile?'mobile':'desktop';
 await withGame({hook:'world159StartupQA',width:mobile?390:1000,height:mobile?844:650,mobile,output:'qa-results/'+device,bootMs:120000},async q=>{
   const ready=await q.wait(s=>s.ready||s.failed,'real interactive startup',120000);
   assert.equal(ready.failed,false);assert.equal(ready.contextLost,false);assert.ok(ready.house);
   assert.ok(ready.scheduler?.fast>0);assert.ok(ready.compile?.prepared>0&&ready.compile.rejected>0,'shader work was not reduced');
   assert.ok(ready.marks['world118:woodland-ready']&&ready.marks['world145:residence-warmup-ready'],'Missing original startup gates');
   console.log('WORLD159 Stage160d startup',JSON.stringify({device,...ready}));
   const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
   if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
   const before=await q.call();
   await q.frames(before.frame,2,90000);
   const initial=await q.shot('01_playable');
   const moved=await q.withKey('KeyS',()=>q.wait(s=>s.camera&&Math.hypot(...s.camera.map((x,i)=>x-initial.camera[i]))>.15,'actual walking camera displacement',60000));
   await q.shot('02_walked');
   assert.equal(moved.contextLost,false);
   assert.ok(moved.calls>0&&moved.triangles>0);
   const old=mobile?24262.9:28603.4;
   assert.ok(ready.bootMs<old,'No improvement relative to published Stage159: '+ready.bootMs);
 });
}
""")
print("Stage160d startup task scheduler installed")
