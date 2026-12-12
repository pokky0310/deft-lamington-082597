from pathlib import Path
import gzip
BASE_RUN=48969894692
LABEL="WORLD159 Stage161 — staged city and decorative landscape"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
src=js.read_text()
html=page.read_text()
def replace(old,new):
    global src
    assert src.count(old)==1,("anchor",old[:90],src.count(old))
    src=src.replace(old,new,1)
# Preserve all terrain, roads, residence and collision preparation. Only
# decoration's distance tiling is moved after the genuine playable frame.
helper="""
window.world161Streaming={cityDone:false,forestDone:false,error:null};
function world161AfterPlayable(job){
 const check=()=>{if(window.boot47.state.failed)return;if(!window.boot47.state.done){setTimeout(check,100);return;}
 setTimeout(()=>Promise.resolve().then(job).catch(e=>{window.world161Streaming.error=String(e);console.error("Stage161 background job",e)}),300);};
 check();
}
"""
old='const s=o.filter(A=>/woodland|shrub|fern|forest floor|coastal groves/i.test(A.name));for(let A=0;A<s.length;A++){const P=s[A],D=/fern|forest floor|shrub/i.test(P.name);await Oi(P,D?M?60:80:M?100:125),rc=.55+.35*(A+1)/s.length}for(const A of["WORLD138 garden shrubs","WORLD138 garden canopy"]){const P=c.getObjectByName(A);P&&await Oi(P,M?75:95)}Wi(a.position),window.world143Done=!0'
new='const s=o.filter(A=>/woodland|shrub|fern|forest floor|coastal groves/i.test(A.name));world161AfterPlayable(async()=>{for(let A=0;A<s.length;A++){const P=s[A],D=/fern|forest floor|shrub/i.test(P.name);await Oi(P,D?M?60:80:M?100:125),Wi(a.position)}for(const A of["WORLD138 garden shrubs","WORLD138 garden canopy"]){const P=c.getObjectByName(A);P&&await Oi(P,M?75:95),Wi(a.position)}window.world161Streaming.forestDone=true;performance.mark("world161:forest-done")});Wi(a.position),window.world143Done=!0'
replace(old,new)
old='const I=[...D.values()];Fs(function A(){const D=performance.now();for(;I.length&&performance.now()-D<8;){const A=I.pop();A.proxy=B(A),A.proxy.material=s[I.length%s.length],A.proxy.visible=!1}I.length?Fs(A):(()=>{performance.mark("world118:city-lod-ready");const A=world159CompileStartup159(n,c,a);Promise.resolve(A).then(()=>{P.state.failed||(performance.mark("world118:shaders-ready"),P.state.compiled=!0,P.state.lastProgress=performance.now())}).catch(ds)})()});'
new='const I=[...D.values()];world161AfterPlayable(()=>new Promise((resolve,reject)=>{function batch(){try{const D=performance.now();for(;I.length&&performance.now()-D<8;){const A=I.pop();A.proxy=B(A),A.proxy.material=s[I.length%s.length],A.proxy.visible=!1;i++}if(I.length)setTimeout(batch,16);else{window.world161Streaming.cityDone=true;performance.mark("world118:city-lod-ready");resolve()}}catch(e){reject(e)}}batch()}));const startup=world159CompileStartup159(n,c,a);Promise.resolve(startup).then(()=>{P.state.failed||(performance.mark("world118:shaders-ready"),P.state.compiled=!0,P.state.lastProgress=performance.now())}).catch(ds);'
replace(old,new)
# Do not hide original city meshes until their exact replacement has been built.
replace('for(const v of D.values()){const D=v.bounds.distanceToPoint(A.position)','for(const v of D.values()){if(!v.proxy)continue;const D=v.bounds.distanceToPoint(A.position)')
src=helper+src
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
assert html.count("</head>")==1
html=html.replace("<head>","<head><link rel=\"preload\" href=\"world159-game.js.gz\" as=\"fetch\" crossorigin=\"anonymous\">",1)
html=html.replace("</head>","<!-- Stage161 progressive decoration -->\n</head>",1)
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
 compile:window.world159StartupCompile159??null,stream:window.world161Streaming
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
   assert.ok(ready.stream);assert.ok(ready.compile?.prepared>0&&ready.compile.rejected>0,'shader work was not reduced');
   assert.ok(ready.marks['world118:woodland-ready']&&ready.marks['world145:residence-warmup-ready'],'Missing original startup gates');
   console.log('WORLD159 Stage161 startup',JSON.stringify({device,...ready}));
   const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
   if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
   const before=await q.call();
   await q.frames(before.frame,2,90000);
   const initial=await q.shot('01_playable');
   const moved=await q.withKey('KeyS',()=>q.wait(s=>s.camera&&Math.hypot(...s.camera.map((x,i)=>x-initial.camera[i]))>.15,'actual walking camera displacement',60000));
   await q.shot('02_walked');
   assert.equal(moved.contextLost,false);
   assert.ok(moved.calls>0&&moved.triangles>0);
   const streamed=await q.wait(s=>s.stream?.cityDone&&s.stream?.forestDone,'deferred city and forest completion',90000);assert.equal(streamed.stream.error,null);assert.equal(streamed.contextLost,false);await q.shot('03_stream_complete');console.log('WORLD159 Stage161 streaming',JSON.stringify(streamed.stream));
   const old=mobile?24262.9:28603.4;
   assert.ok(ready.bootMs<old,'No improvement relative to published Stage159: '+ready.bootMs);
 });
}
""")
print("Stage161 progressive city and decorative landscape installed")
