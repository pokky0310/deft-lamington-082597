from pathlib import Path
import gzip
BASE_RUN=48969894692
LABEL="WORLD159 Stage163 — exact shoreline generation with column cache"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
baseline=src=js.read_text()
baseline_html=html=page.read_text()
def once(s,old,new):
    assert s.count(old)==1,("anchor",old[:80],s.count(old))
    return s.replace(old,new,1)
# Original shoreline: same half-metre cells and identical floating point
# interpolation. Only hoist the invariant x-column work out of the z loop.
old='for(let A=-40;A<390;A+=.5)for(let D=.5*Math.floor((g(A)-55)/.5);D<g(A)+.5;D+=.5){if(![[.05,.05],[.45,.05],[.05,.45],[.45,.45]].every(P=>{const v=Math.floor(A+P[0]+687),g=Math.floor(D+P[1]+520.5);return v>=0&&v<1374&&g>=0&&g<1041&&xe[4*(1374*g+v)+3]>=90}))continue;const w=Math.min(D+.5,g(A)),z=Math.min(D+.5,g(A+.5));'
new='const shoreStarted=performance.now();let shoreColumns=0,shoreCandidates=0;for(let A=-40;A<390;A+=.5){const left=g(A),right=g(A+.5),x0=Math.floor(A+.05+687),x1=Math.floor(A+.45+687);shoreColumns++;for(let D=.5*Math.floor((left-55)/.5);D<left+.5;D+=.5){shoreCandidates++;const z0=Math.floor(D+.05+520.5),z1=Math.floor(D+.45+520.5);if(x0<0||x0>=1374||x1<0||x1>=1374||z0<0||z0>=1041||z1<0||z1>=1041||xe[4*(1374*z0+x0)+3]<90||xe[4*(1374*z0+x1)+3]<90||xe[4*(1374*z1+x0)+3]<90||xe[4*(1374*z1+x1)+3]<90)continue;const w=Math.min(D+.5,left),z=Math.min(D+.5,right);'
src=once(src,old,new)
src=once(src,'P.push(...T,...o,...j,...j,...o,...e),v++}const w=new A.BufferGeometry;','P.push(...T,...o,...j,...j,...o,...e),v++}}window.world163Shore={columns:shoreColumns,candidates:shoreCandidates,cells:v,ms:performance.now()-shoreStarted};const w=new A.BufferGeometry;')
# Keep page checksum distinct but do not modify the UI or boot sequence.
html=once(html,'</head>','<!-- Stage163 shoreline column cache -->\n</head>')
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
page.write_text(html)
# Same instrumentation for both variants, on the same GitHub runner.
hook="""
window.world163QA=()=>({
 ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
 frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),
 camera:a.position.toArray(),house:window.world120Residence?.audit()?.loaded??false,
 bootMs:performance.getEntriesByName('world118:interactive')[0]?.startTime??null,
 marks:Object.fromEntries(performance.getEntriesByType('mark').filter(x=>/^world(118|145):/.test(x.name)).map(x=>[x.name,Math.round(x.startTime)])),
 shore:window.world163Shore??null,layout:{cells:r.connection?.cells,placements:hs.placements.length,overlaps:hs.overlaps.length}
});
"""
def qa_build(code,doc,stem):
    out=code+"\n"+hook
    (site/(stem+".js")).write_text(out)
    (site/(stem+".js.gz")).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(stem+".html")).write_text(doc.replace("world159-game.js.gz",stem+".js.gz").replace("world159-game.js",stem+".js"))
qa_build(baseline,baseline_html,"world159-baseline")
qa_build(src,html,"world159-qa")
# Workflow expects world159-game-qa but removes world159-qa.html; clean up
# the extra files here before the unchanged-assets gate.
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const result={desktop:{baseline:[],candidate:[]},mobile:{baseline:[],candidate:[]}};const layouts={};
async function measure(mobile,variant,round){
 const device=mobile?'mobile':'desktop',candidate=variant==='candidate';
 await withGame({hook:'world163QA',page:candidate?'world159-qa.html':'world159-baseline.html',width:mobile?390:1000,height:mobile?844:650,mobile,output:'qa-results/'+device+'-'+variant+'-'+round,bootMs:120000},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,'actual playable boot',120000);
  assert.equal(ready.failed,false);assert.equal(ready.contextLost,false);assert.ok(ready.house);
  assert.ok(ready.bootMs>0);result[device][variant].push(ready.bootMs);assert.ok(ready.layout.cells>0);assert.equal(ready.layout.overlaps,0);if(layouts[device])assert.deepEqual(ready.layout,layouts[device]);else layouts[device]=ready.layout;if(candidate)assert.ok(ready.shore?.columns===860);
  console.log('WORLD159 Stage163 timing',JSON.stringify({device,variant,round,...ready}));
  const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
  if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
  const before=await q.call();await q.frames(before.frame,2,90000);
  const initial=await q.shot('01_playable');
  if(candidate){
   const moved=await q.withKey('KeyS',()=>q.wait(s=>s.camera&&Math.hypot(...s.camera.map((x,i)=>x-initial.camera[i]))>.15,'walking displacement',60000));
   assert.equal(moved.contextLost,false);assert.ok(moved.calls>0&&moved.triangles>0);await q.shot('02_walked');
  }
 });
}
try{
 for(const mobile of [false,true]){
  await measure(mobile,'baseline',1);
  await measure(mobile,'candidate',1);
  await measure(mobile,'candidate',2);
  await measure(mobile,'baseline',2);
 }
 const median=a=>[...a].sort((x,y)=>x-y).reduce((s,x)=>s+x,0)/a.length;
 const summary={};
 for(const [device,o] of Object.entries(result)){
   const baseline=median(o.baseline),candidate=median(o.candidate);
   summary[device]={baseline,candidate,improvement:100*(1-candidate/baseline),samples:o};
 }
 console.log('WORLD159 Stage163 paired result',JSON.stringify(summary));
 fs.writeFileSync('qa-results/paired-timings.json',JSON.stringify(summary,null,2));
 for(const [device,o] of Object.entries(summary))assert.ok(o.candidate<o.baseline*.99,device+' no measured improvement');
}finally{
 for(const f of ['world159-baseline.html','world159-baseline.js','world159-baseline.js.gz','world159-qa.js','world159-qa.js.gz'])fs.rmSync('_site/'+f,{force:true});
}
""")
print("Stage163 paired shoreline optimization prepared")
