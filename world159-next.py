from pathlib import Path
import gzip
BASE_RUN=49095634928
LABEL="WORLD159 Stage176B — mobile-only overlap of detached coastal model preparation"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Preserve Stage175's exact audited baked world.
# Start coastal GLB I/O while the existing city generators are running.
# Keep each transformed root detached until the original commit point so
# city survey/collision grids never see additional objects prematurely.
start=src.index('startCoastalStreaming159:function(){if(j)return j;')
end=src.index('},customize:pv',start)+1
old=src[start:end]
assert old.count('v=[')==1 and old.count('].map(o)')==1
spec=old.split('v=[',1)[1].split('].map(o)',1)[0]
assert spec.count('url:')==8
old_o='let j=null;function o(P){return Yi(P.url,P.priority||0).then(async D=>{const v=D.scene;return v.userData.coast143=!0,v.name=P.name,P.transparent?v.traverse(P=>{P.isMesh&&(P.material.transparent=!0,P.material.depthWrite=!1,P.material.side=A.DoubleSide)}):P.doubleSide&&v.traverse(P=>{P.isMesh&&(P.material.side=A.DoubleSide)}),c.add(v),window.world143Done&&await Tc(v),P.range&&await Oi(v,P.range),Wi(a.position),yi(),v}).catch(A=>(di(A),null))}'
new_o='''let j=null;
const world176Prepared=new Map;
const world176Stats={requested:0,prepared:0,attached:0,failed:0};
function world176Specs(){const A=M||["low","mobile"].includes(E("quality").value),P=M?60:80,D=M?100:125;return ['''+spec+''']}
function world176Material(v,P){v.userData.coast143=!0;v.name=P.name;
if(P.transparent)v.traverse(P=>{P.isMesh&&(P.material.transparent=!0,P.material.depthWrite=!1,P.material.side=A.DoubleSide)});
else if(P.doubleSide)v.traverse(P=>{P.isMesh&&(P.material.side=A.DoubleSide)});
}
function world176Preload(){
 if(world176Prepared.size||j)return;
 performance.mark("world176:preload-start");
 for(const P of world176Specs()){
  world176Stats.requested++;
  const promise=Yi(P.url,P.priority||0).then(async D=>{
   const v=D.scene;world176Material(v,P);
   // Same affine transform and tile routine as the original attached path.
   await Tc(v);if(P.range)await Oi(v,P.range);
   world176Stats.prepared++;
   if(world176Stats.prepared===world176Stats.requested)performance.mark("world176:preload-ready");
   return {v};
  }).catch(error=>({error}));
  world176Prepared.set(P.url,promise);
 }
}
function o(P){
 const prepared=world176Prepared.get(P.url);world176Prepared.delete(P.url);
 if(prepared)return prepared.then(result=>{
   if(result.error)throw result.error;
   const v=result.v;c.add(v);v.updateMatrixWorld(!0);
   // Visibility is evaluated with all committed geometry at the original
   // time, rather than retaining detached-tile hysteresis.
   v.traverse(x=>{if(x.isMesh&&x.name.includes(" / LOD "))x.visible=false});
   Fi.count=-1;Wi(a.position);yi();world176Stats.attached++;return v
 }).catch(error=>{world176Stats.failed++;di(error);return null});
 return Yi(P.url,P.priority||0).then(async D=>{const v=D.scene;world176Material(v,P);c.add(v);
 if(window.world143Done)await Tc(v);if(P.range)await Oi(v,P.range);
 Wi(a.position);yi();return v}).catch(A=>(di(A),null))
}'''
src=once(src,old_o,new_o)
new=old.replace('const A=M||["low","mobile"].includes(E("quality").value),P=M?60:80,D=M?100:125,v=['+spec+'].map(o)','const A=M||["low","mobile"].includes(E("quality").value),v=world176Specs().map(o)')
assert new!=old
new=new.replace('j=Promise.allSettled(v),j','j=Promise.allSettled(v).then(rows=>{if(rows.some(x=>x.status==="rejected"||x.value===null)&&!window.boot47.state.failed)throw Error("Coastal asset preparation failed");return rows}),j')
# expose a diagnostic for the test hook; start after the module has evaluated
# all static transform tables (Tc references immutable Dc/wc arrays).
src=once(src,old,'preloadCoastal159:world176Preload,coastalStats176:()=>({...world176Stats}),'+new)
anchor='let Bc=!1;PB.preload().then(()=>{Bc=!0}).catch(di),function(){'
src=once(src,anchor,'let Bc=!1;if(M)window.world120Residence.preloadCoastal159();PB.preload().then(()=>{Bc=!0}).catch(di),function(){')
# Preserve exact same full-load finalization and first-frame barrier.

# Publish exact verified Stage176 only after a repeat movement verification.
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
window.world176GeometryQA=()=>{
 const roots=[];c.traverse(o=>{if(!o.userData.coast143)return;const records=[];
 o.traverse(m=>{if(!m.isMesh||!m.geometry)return;let h=2166136261;
 for(const key of ["position","normal","uv"]){const a=m.geometry.attributes[key]?.array;if(a){const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}
 records.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(h>>>0).toString(16)])});
 roots.push([o.name,records.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)))])});
 const json=JSON.stringify(roots.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));
 let h=2166136261;for(let i=0;i<json.length;i++)h=Math.imul(h^json.charCodeAt(i),16777619);
 return {rootCount:roots.length,hash:(h>>>0).toString(16),byRoot:roots.map(x=>[x[0],x[1].length])}
};

function world168Signature(){const data=[qe.counts,qe.lots,rs.industrialCounts,rs.urbanCounts,rs.homes,rs.placements,hs.towerCounts,hs.placements,gQ.bodyCounts,gQ.replaced,iQ.industry.placed,gQ.lake?.terrainChunks,gQ.lake?.changedVertexOccurrences,gQ.lake?.cutTriangleCandidates,hs.trees?.counts,window.world163Shore?.cells];const text=JSON.stringify(data);let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return{hash:(hash>>>0).toString(16),bytes:text.length,overlaps:[qe.overlaps.length,rs.overlaps.length,hs.overlaps.length,gQ.overlaps.length]}}
const profile171={active:false,last:null,groups:new Map()};
const draw171=n.renderBufferDirect.bind(n);
n.renderBufferDirect=function(camera,scene,geometry,material,object,group){
 if(profile171.active&&scene===c&&camera===a&&object.isMesh){
  let key=(eQ(object)?.name||"unnamed scene root");
  for(let o=object;o;o=o.parent){if(o===PB.actor()){key="player avatar";break}if(o===Az){key="active vehicle";break}if(o.name.startsWith("B1 static ")){key=o.name;break}}
  const total=geometry.index?.count??geometry.attributes.position?.count??0,start=Math.max(geometry.drawRange.start,group?.start??0),end=Math.min(total,geometry.drawRange.start+geometry.drawRange.count,group?group.start+group.count:Infinity);
  const triangles=Math.max(0,(end-start)/3)*(object.isInstancedMesh?object.count:1);
  const data=profile171.groups.get(key)||{calls:0,triangles:0};data.calls++;data.triangles+=triangles;profile171.groups.set(key,data)
 }
 return draw171(camera,scene,geometry,material,object,group)
};
const perf171={active:false,frames:[],cpu:[],prior:0};const render171=n.render.bind(n);
n.render=function(scene,camera){if(profile171.active&&scene===c&&camera===a){profile171.groups.clear();try{return render171(scene,camera)}finally{profile171.active=false;profile171.last=[...profile171.groups].map(([name,d])=>({name,...d})).sort((a,b)=>b.triangles-a.triangles).slice(0,15)}}if(!perf171.active||scene!==c||camera!==a)return render171(scene,camera);const now=performance.now();if(perf171.prior)perf171.frames.push(now-perf171.prior);perf171.prior=now;try{return render171(scene,camera)}finally{perf171.cpu.push(performance.now()-now)}};
window.world166QA=(cmd)=>{if(cmd==="profile"){profile171.active=true;profile171.last=null;}if(cmd==="perf-start"){perf171.active=true;perf171.frames=[];perf171.cpu=[];perf171.prior=0;}if(cmd==="perf-stop")perf171.active=false;return ({preload:window.world120Residence?.coastalStats176?.()??null,perf:{gaps:perf171.frames.slice(),cpu:perf171.cpu.slice()},adaptive:typeof world171Stats==="undefined"?null:{...world171Stats,ratio:n.getPixelRatio()},ratio:n.getPixelRatio(),profile:profile171.last,closed:oQ?.closed??false,skippedRoots:oQ?.skippedRoots??0,ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf171.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
'''

for variant,code,doc in [('baseline',base,basehtml),('qa',src,html)]:
    name='world159-'+variant
    out=code+'\n'+hook
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import assert from 'node:assert/strict';
const rows=[];
const percentile=(xs,p)=>{const a=[...xs].sort((x,y)=>x-y);return a[Math.max(0,Math.ceil(a.length*p)-1)]??null};
async function run(mobile,candidate){
 const device=mobile?'mobile-landscape':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?844:1000,height:mobile?390:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false);assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 if(candidate){assert.equal(start.ready,true);assert.ok(Math.abs(full.gameMs-full.fullMs)<30);assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.preload.requested,mobile?8:0);assert.equal(full.preload.prepared,mobile?8:0);assert.equal(full.preload.attached,mobile?8:0);assert.equal(full.preload.failed,0)}
 // Equal settling period; initial load measurements above are not influenced.
 await q.frames(full.frame,6,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=8,'eight actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()");
 const stats={device,variant,coastal,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance176.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage176 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[1]],[rows[2],rows[3]]]){
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 if(trial.device==="mobile-landscape")assert.ok(trial.fullMs<ref.fullMs*.97,"mobile full load must improve by at least 3%");else assert.ok(trial.fullMs<=ref.fullMs*1.10,"unchanged desktop path unusually slow");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE176_RELEASE_QA_PASSED');
""")
print('Stage176 release candidate applied; deploy only after actual movement verification')
