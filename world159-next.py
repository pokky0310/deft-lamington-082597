from pathlib import Path
import gzip
BASE_RUN=48969894692
LABEL="WORLD159 Stage161b — retain exact terrain clip output with cached vertex indexing"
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
# Keep the original clipping and rounded-value deduplication. Reuse the
# exact deduplication result only for an unchanged original vertex index.
replace('function Qc(P,D){const v=P.geometry','function Qc(P,D){const started=performance.now();const v=P.geometry')
replace('if(!I)return 0;for(let A=0;A<T;A+=3){const P=[j(A),j(A+1),j(A+2)].map(C);if(Math.max(...P.map(A=>A[0]))<=D[0]||Math.min(...P.map(A=>A[0]))>=D[1]||Math.max(...P.map(A=>A[2]))<=D[2]||Math.min(...P.map(A=>A[2]))>=D[3]){s.push(...P.map(B));continue}let v=P;',
'if(!I)return 0;const cache=new Int32Array(w.count).fill(-1);let cached=0;function original(index){if(cache[index]>=0){cached++;return cache[index]}return cache[index]=B(C(index))}for(let A=0;A<T;A+=3){const ia=j(A),ib=j(A+1),ic=j(A+2);if(Math.max(w.getX(ia),w.getX(ib),w.getX(ic))<=D[0]||Math.min(w.getX(ia),w.getX(ib),w.getX(ic))>=D[1]||Math.max(w.getZ(ia),w.getZ(ib),w.getZ(ic))<=D[2]||Math.min(w.getZ(ia),w.getZ(ib),w.getZ(ic))>=D[3]){s.push(original(ia),original(ib),original(ic));continue}const P=[ia,ib,ic].map(C);let v=P;')
replace('if(!s.length)return P.visible=!1,v.setIndex([]),r;const t=new A.BufferGeometry','window.world161Terrain.cached+=cached;window.world161Terrain.clipMs+=performance.now()-started;if(!s.length)return P.visible=!1,v.setIndex([]),r;const t=new A.BufferGeometry')
# Caldera: reject non-intersecting triangles using original coordinate values.
# Equivalent to the original per-plane every() test, without allocating three
# six-element arrays for each triangle outside the excavation.
replace('const P=[v[A],v[A+1],v[A+2]],D=P.map(o);if(g.some(A=>D.every(P=>e(P,A)<0))){w.push(...P);continue}let z=D,s=[];',
'const P=[v[A],v[A+1],v[A+2]];let outside=false;for(const plane of g){const axis=plane[0],limit=plane[1],sign=plane[2];if((A_RUNTIME_COORDS[P[0]*3+axis]-limit)*sign<0&&(A_RUNTIME_COORDS[P[1]*3+axis]-limit)*sign<0&&(A_RUNTIME_COORDS[P[2]*3+axis]-limit)*sign<0){outside=true;break}}if(outside){w.push(...P);window.world161Terrain.rejected++;continue}const D=P.map(o);let z=D,s=[];'.replace('A_RUNTIME_COORDS','A_COORDS'))
# The minified caldera function's outer positions array P is shadowed by
# the local triangle index array P; capture it once under a unique name.
replace('const o=A=>[P[3*A],P[3*A+1],P[3*A+2]','const A_COORDS=P;const o=A=>[P[3*A],P[3*A+1],P[3*A+2]')
src='window.world161Terrain={cached:0,clipMs:0,rejected:0};\n'+src
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
assert html.count("</head>")==1
html=html.replace("</head>","<!-- Stage161b exact terrain clip optimization -->\n</head>",1)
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
 compile:window.world159StartupCompile159??null,terrain:window.world161Terrain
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
   assert.ok(ready.terrain?.cached>0);assert.ok(ready.compile?.prepared>0&&ready.compile.rejected>0,'shader work was not reduced');
   assert.ok(ready.marks['world118:woodland-ready']&&ready.marks['world145:residence-warmup-ready'],'Missing original startup gates');
   console.log('WORLD159 Stage161b startup',JSON.stringify({device,...ready}));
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
print("Stage161b terrain geometry fast path installed")
