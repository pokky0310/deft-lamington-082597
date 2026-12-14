from pathlib import Path
import gzip, json
BASE_RUN=49243618742
LABEL="WORLD159 Stage188 — resource-preserving hidden GPU prewarm and exact garage light index"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)

helper='''
const world188Stats={warmFrames:0,warmCalls:0,warmRequested:0,warmSubmitted:0,warmMs:0,lightScans:0,lightCacheHits:0,lightCacheMisses:0,lightCandidates:0,lightAuditFrames:0,instanceRejects:0};
window.world188Stats=world188Stats;
// Only render-only root light lists are cached: live visibility, ancestry,
// ordering, world matrices, and nearest-light selection remain unchanged.
const world188LightCache=new WeakMap;
let world188LightIndexInstalled=false;
function world188InstallLightIndex(){
 if(world188LightIndexInstalled)return;
 const proto=A.Object3D.prototype,add=proto.add,remove=proto.remove;
 const invalidate=o=>{for(;o;o=o.parent)world188LightCache.delete(o)};
 proto.add=function(...args){invalidate(this);return add.apply(this,args)};
 proto.remove=function(...args){invalidate(this);return remove.apply(this,args)};
 world188LightIndexInstalled=true
}
function world188VisitVisibleLights(scene,visit){
 if(!world188LightIndexInstalled){scene.traverseVisible(visit);return}
 if(!scene.visible)return;
 world188Stats.lightScans++;
 // Scene root is intentionally not cached: the existing boot isolation and
 // temporary garage reparenting can replace scene.children every frame.
 const result=[];
 for(const root of scene.children){
   let lights=world188LightCache.get(root);
   if(!lights){lights=[];root.traverse(o=>{if(o.isLight)lights.push(o)});world188LightCache.set(root,lights);world188Stats.lightCacheMisses++}
   else world188Stats.lightCacheHits++;
   if(!root.visible)continue;
   for(const light of lights){
     world188Stats.lightCandidates++;
     let o=light;for(;o&&o!==scene&&o.visible!==false;o=o.parent){}
     if(o===scene)result.push(light)
   }
 }
 // Test mode verifies the exact traversal order and identities before
 // invoking the original light-selection callback. No audit during FPS timing.
 if(window.world188AuditRemaining>0){
   const reference=[];scene.traverseVisible(o=>{if(o.isLight)reference.push(o)});
   if(reference.length!==result.length||reference.some((o,i)=>o!==result[i]))throw Error("WORLD188 light index mismatch");
   window.world188AuditRemaining--;world188Stats.lightAuditFrames++
 }
 for(const light of result)visit(light)
}
'''
src=helper+src
# The existing renderer's buffer upload, binding-state setup, material
# uniforms, texture upload, light setup and shader compilation all execute
# before this branch. For the hidden 1x1 preparation pass only, submit a
# single primitive per normal/instanced draw, retaining one real GPU call.
# Never restrict a displayed frame, never change geometry or drawRange data.
old='''if(g.isBatchedMesh)t.renderMultiDraw(g._multiDrawStarts,g._multiDrawCounts,g._multiDrawCount);else if(g.isInstancedMesh)t.renderInstances(Q,C,g.count);else if(D.isInstancedBufferGeometry){const A=void 0!==D._maxInstanceCount?D._maxInstanceCount:1/0,P=Math.min(D.instanceCount,A);t.renderInstances(Q,C,P)}else t.render(Q,C)'''
new='''if(g.isBatchedMesh)t.renderMultiDraw(g._multiDrawStarts,g._multiDrawCounts,g._multiDrawCount);else if(E.world188WarmOnly===true&&P===E.world188WarmScene&&A===E.world188WarmCamera){
 const limit=Math.min(C,3),instances=g.isInstancedMesh?g.count:D.isInstancedBufferGeometry?Math.min(D.instanceCount,D._maxInstanceCount??Infinity):1;
 const count=Math.min(instances,1);world188Stats.warmCalls++;world188Stats.warmRequested+=C*instances;world188Stats.warmSubmitted+=limit*count;
 if(g.isInstancedMesh||D.isInstancedBufferGeometry)t.renderInstances(Q,limit,count);else t.render(Q,limit)
}else if(g.isInstancedMesh)t.renderInstances(Q,C,g.count);else if(D.isInstancedBufferGeometry){const A=void 0!==D._maxInstanceCount?D._maxInstanceCount:1/0,P=Math.min(D.instanceCount,A);t.renderInstances(Q,C,P)}else t.render(Q,C)'''
src=once(src,old,new)
old='''hA(),Ks(),wQ?.update(a),n.render(c,a)}finally{YA(z),Az.position.copy(P),Az.quaternion.copy(D),jz=w,a.position.copy(v),a.quaternion.copy(g),BA.phase=T,n.setScissor(j),n.setScissorTest(o)}},warmResidence52:UD'''
new='''hA(),Ks(),wQ?.update(a);const world188Started=performance.now(),world188Prior=n.world188WarmOnly;try{n.world188WarmOnly=true;n.world188WarmScene=c;n.world188WarmCamera=a;n.render(c,a);world188Stats.warmFrames++}finally{n.world188WarmOnly=world188Prior;n.world188WarmScene=null;n.world188WarmCamera=null;world188Stats.warmMs+=performance.now()-world188Started}}finally{YA(z),Az.position.copy(P),Az.quaternion.copy(D),jz=w,a.position.copy(v),a.quaternion.copy(g),BA.phase=T,n.setScissor(j),n.setScissorTest(o)}},warmResidence52:UD'''
src=once(src,old,new)
# Use an existing exact per-object box for instances, too. No new bounds,
# no geometry mutation, no distance/quality/LOD changes. InstancedMesh's
# local boundingBox contains the aggregate of all instance transforms.
src=once(src,'const g=o.geometry,m=o.material,b=g?.boundingBox;\n if(!b||!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh',
'''const g=o.geometry,m=o.material,b=o.isInstancedMesh?o.boundingBox:g?.boundingBox;
 if(!b||!o.isMesh||o.isInstancedMesh&&!o.userData.batchProxy129||o.isSkinnedMesh''')
src=once(src,'world186RenderStats.boxRejected++;return true','world186RenderStats.boxRejected++;if(o.isInstancedMesh)world188Stats.instanceRejects++;return true')
src=once(src,'proxy.name="Static box render batch186";proxy.userData.batchProxy129=true;','proxy.computeBoundingBox();proxy.name="Static box render batch186";proxy.userData.batchProxy129=true;')
# Restrict cache to the existing low-quality closed-garage branch and install
# only at the end of boot, so construction cannot be slowed by cache invalidation.
src=once(src,'const g=[],w=new Set;c.traverseVisible(A=>{if(A.isLight)',
'''const g=[],w=new Set,world188Traverse=P.userData.closedGarage130?fn=>world188VisitVisibleLights(c,fn):fn=>c.traverseVisible(fn);world188Traverse(A=>{if(A.isLight)''')
src=once(src,'if(!window.world120Residence.liftTick145(0)||n.info.render.calls===0)throw Error("Garage first frame failed");',
'''world188InstallLightIndex();
if(n.world188WarmOnly===true||!window.world120Residence.liftTick145(0)||n.info.render.calls===0)throw Error("Garage first frame failed");''')
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
# Version only the changed runtime request; continue to use original URL
# and exact Stage186 assets. Older browsers retain raw module fallback.
html=once(html,"const compressedAsset = 'world159-game.js.gz';","const compressedAsset = 'world159-game.js.gz?v=188';")
html=once(html,"const fallbackAsset = 'world159-game.js';","const fallbackAsset = 'world159-game.js?v=188';")
(site/"world159-preview.html").write_text(html)
hook='''
window.world187VehicleQA=()=>[Qt,Pz].map(root=>{
 const rows=[];root.traverse(m=>{if(!m.isMesh||!m.geometry)return;
 let hash=2166136261;for(const key of Object.keys(m.geometry.attributes).sort()){
 const a=m.geometry.attributes[key].array;if(!a)continue;const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(const v of bytes)hash=Math.imul(hash^v,16777619)}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(const v of bytes)hash=Math.imul(hash^v,16777619)}
 rows.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(hash>>>0).toString(16)])
 });const text=JSON.stringify(rows.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return {meshes:rows.length,hash:(hash>>>0).toString(16)}
});
window.world181Visual=()=>[Us,rQ].map(root=>{let hash=2166136261,count=0,instances=0;root.traverse(m=>{if(!m.isInstancedMesh)return;count++;instances+=m.count;const a=m.instanceMatrix.array;const bytes=new Uint8Array(a.buffer,a.byteOffset,m.count*16*4);for(let i=0;i<bytes.length;i++)hash=Math.imul(hash^bytes[i],16777619)});return {count,instances,hash:(hash>>>0).toString(16)}});
window.world177TerrainQA=()=>{
 const roots=[];kD.traverse(m=>{if(!m.isMesh||!m.geometry)return;let h=2166136261;
 for(const key of ["position","normal","color","uv"]){const a=m.geometry.attributes[key]?.array;if(a){const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}
 roots.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(h>>>0).toString(16)])});
 const json=JSON.stringify(roots.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));let h=2166136261;for(let i=0;i<json.length;i++)h=Math.imul(h^json.charCodeAt(i),16777619);return {count:roots.length,hash:(h>>>0).toString(16)};
};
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
import fs from 'node:fs';import zlib from 'node:zlib';import assert from 'node:assert/strict';

const rows=[],fixtures=[];
const percentile=(xs,p)=>{const a=[...xs].sort((x,y)=>x-y);return a[Math.max(0,Math.ceil(a.length*p)-1)]??null};
async function run(mobile,candidate){
 const device=mobile?'mobile-landscape':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?844:1000,height:mobile?390:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false,JSON.stringify(await q.evaluate("({error:window.boot47?.state?.error,stats:window.world181Stats})")));assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 if(candidate){assert.deepEqual(await q.evaluate("window.world181Stats"),{ws:true,towers:true});assert.equal(start.ready,true);assert.ok(Math.abs(full.gameMs-full.fullMs)<30);assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.preload.requested,mobile?8:0);assert.equal(full.preload.prepared,mobile?8:0);assert.equal(full.preload.attached,mobile?8:0);assert.equal(full.preload.failed,0)}
 // Equal settling period; initial load measurements above are not influenced.
 if(candidate)await q.evaluate("window.world188AuditRemaining=5");
 await q.frames(full.frame,18,90000);
 if(candidate){const a=await q.evaluate("window.world188Stats");assert.equal(a.lightAuditFrames,5);assert.ok(a.lightCacheHits>0);}

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=24,'twenty-four actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const visual=await q.evaluate("window.world181Visual()");const vehicle=await q.evaluate("window.world187VehicleQA()");
 const stats={device,variant,coastal,terrain,visual,vehicle,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 const partition=await q.evaluate("window.world184Stats");stats.partition=partition;
 assert.equal(partition.replayed,5);assert.equal(partition.misses,0);
 
 assert.equal(partition.codec,2);stats.render186=await q.evaluate("window.world186RenderStats");assert.ok(stats.render186.boxesBefore>stats.render186.boxesAfter);
 if(candidate){stats.gpu=await q.evaluate("window.world188Stats");assert.equal(stats.gpu.lightAuditFrames,5);if(mobile){assert.equal(stats.gpu.warmFrames,0)}else{assert.equal(stats.gpu.warmFrames,1);assert.ok(stats.gpu.warmCalls>0);assert.ok(stats.gpu.warmSubmitted<stats.gpu.warmRequested*.10)}}
 rows.push(stats);fs.writeFileSync('qa-results/performance188.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage188 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[1]],[rows[2],rows[3]]]){
 assert.equal(trial.partition.replayed,ref.partition.replayed,"all original partition jobs replayed");
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.deepEqual(trial.visual,ref.visual,"district and tower instance matrices must exactly match");
 assert.deepEqual(trial.vehicle,ref.vehicle,"primary car mesh geometry and triangle indices must exactly match");
 assert.ok(trial.fullMs<=ref.fullMs*1.02,"full load regression");
 assert.ok(trial.fps>=ref.fps*.98,"movement FPS regression");assert.ok(trial.calls<=ref.calls*1.025,"draw calls materially increased");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
assert.ok(rows[3].fullMs<rows[2].fullMs*.97,"desktop hidden GPU warmup must improve full load");

console.log('STAGE188_RELEASE_QA_PASSED');
""")
print('Stage188 release candidate applied; publish only after browser checks')
