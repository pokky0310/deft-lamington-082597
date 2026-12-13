from pathlib import Path
import gzip
BASE_RUN=49083008067
LABEL="WORLD159 Stage170 — desktop-only distant display LOD"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# LOD is purely a render-time substitution for static garage displays.
# Original models, materials and collision geometry are never changed.
# Build an index-only approximation in a worker, after full-world readiness.
helper170=r"""
const world170Stats={queued:0,completed:0,accepted:0,failed:0,frames:0,swapped:0,trianglesSaved:0,lastSaved:0,lastSwapped:0,pending:0};
const world170Records=new Map(),world170Seen=new WeakSet();
let world170Worker=null,world170Job=null,world170ScanRoot=null,world170ScanRevision=-1,world170Queue=[],world170Activity=0;
const world170Held=new Set();
for(const kind of ["keydown","keyup","pointerdown","pointerup","pointercancel","pointermove","touchstart","touchmove","touchend","touchcancel"]){addEventListener(kind,event=>{if(!world166Full)return;world170Activity=performance.now()+350;if(kind==="keydown")world170Held.add("k"+event.code);if(kind==="keyup")world170Held.delete("k"+event.code);if(kind==="pointerdown")world170Held.add("p"+event.pointerId);if(kind==="pointerup"||kind==="pointercancel")world170Held.delete("p"+event.pointerId)},{capture:true,passive:true})}
addEventListener("blur",()=>world170Held.clear());
function world170Idle(){return !world170Held.size&&performance.now()>world170Activity}
function world170Work(){
 self.onmessage=e=>{
  const {id,pos,norm,index,step}=e.data;
  try{
   const count=pos.length/3,rep=new Uint32Array(count),cells=new Map();
   for(let i=0;i<count;i++){
    const k=3*i,x=Math.floor(pos[k]/step),y=Math.floor(pos[k+1]/step),z=Math.floor(pos[k+2]/step);
    // Split on normal octants/bands to retain hard edges.
    const n=norm?','+Math.round(norm[k]*5)+','+Math.round(norm[k+1]*5)+','+Math.round(norm[k+2]*5):'';
    const key=x+','+y+','+z+n;let r=cells.get(key);if(r===undefined){r=i;cells.set(key,r)}rep[i]=r;
   }
   const total=index?index.length:count,out=new Uint32Array(total);let size=0;
   for(let i=0;i+2<total;i+=3){const a=rep[index?index[i]:i],b=rep[index?index[i+1]:i+1],c=rep[index?index[i+2]:i+2];if(a===b||a===c||b===c)continue;out[size++]=a;out[size++]=b;out[size++]=c;}
   const result=out.slice(0,size);self.postMessage({id,index:result,total},[result.buffer]);
  }catch(err){self.postMessage({id,error:String(err)})}
 }
}
function world170Pump(){
 if(world170Job||!world170Queue.length||!world166Full)return;
 const mesh=world170Queue.shift(),geometry=mesh.geometry;
 if(!mesh.parent||!geometry?.attributes?.position){world170Stats.pending=world170Queue.length;return}
 // Keep all original attributes, using an index that refers to their existing
 // vertices. Never simplify textured, transparent or animated objects.
 const p=geometry.attributes.position,norm=geometry.attributes.normal;
 try{
  if(!world170Worker){
   const url=URL.createObjectURL(new Blob(['('+world170Work.toString()+')()'],{type:'text/javascript'}));
   world170Worker=new Worker(url);URL.revokeObjectURL(url);
   world170Worker.onmessage=e=>{
    const job=world170Job;world170Job=null;
    if(!job||job.id!==e.data.id)return;
    world170Stats.completed++;
    if(!e.data.error&&e.data.index?.length>=3&&e.data.index.length<e.data.total*.82&&job.mesh.geometry===job.geometry){
     const lod=new A.BufferGeometry();
     for(const [name,attr] of Object.entries(job.geometry.attributes))lod.setAttribute(name,attr);
     lod.setIndex(new A.BufferAttribute(e.data.index,1));lod.boundingBox=job.geometry.boundingBox?.clone()??null;lod.boundingSphere=job.geometry.boundingSphere?.clone()??null;
     world170Records.set(job.mesh,{original:job.geometry,lod,step:job.step,saved:(e.data.total-e.data.index.length)/3});
     world170Stats.accepted++;
    }else if(e.data.error)world170Stats.failed++;
    world170Stats.pending=world170Queue.length;
   };
   world170Worker.onerror=()=>{world170Job=null;world170Stats.failed++;world170Worker?.terminate();world170Worker=null;world170Queue=[];world170Stats.pending=0};
  }
  // Local grid chosen so displacement is bounded in world space; use
  // largest scale and conservative distance to the entire mesh.
  const scale=mesh.matrixWorld.getMaxScaleOnAxis();if(!(scale>0))return;
  const step=.035/scale;
  const pos=new Float32Array(p.array),normal=norm?new Float32Array(norm.array):null,index=geometry.index?new Uint32Array(geometry.index.array):null;
  const id=++world170Stats.queued;world170Job={id,mesh,geometry,step};
  const transfers=[pos.buffer];if(normal)transfers.push(normal.buffer);if(index)transfers.push(index.buffer);
  world170Worker.postMessage({id,pos,norm:normal,index,step},transfers);world170Stats.pending=world170Queue.length+1;
 }catch(err){world170Job=null;world170Stats.failed++;world170Stats.pending=world170Queue.length}
}
function world170Scan(root){
 const revision=root.userData.displayRevision129||0;if(root===world170ScanRoot&&revision===world170ScanRevision)return;world170ScanRoot=root;world170ScanRevision=revision;
 // Exclude proxies' originals that are already omitted by batch129.
 const candidates=[];
 function visit(o,display=false){
  display=display||o.name.startsWith("B1 static ");
  if(display&&o.isMesh&&!o.userData.batchOriginal129&&!world170Seen.has(o)){
   const g=o.geometry,m=o.material,p=g?.attributes.position,norm=g?.attributes.normal;
   if(!o.isInstancedMesh&&!o.isSkinnedMesh&&!o.morphTargetInfluences&&p&&p.itemSize===3&&p.array instanceof Float32Array&&!p.isInterleavedBufferAttribute&&(!norm||norm.array instanceof Float32Array&&norm.itemSize===3&&!norm.isInterleavedBufferAttribute)&&!Array.isArray(m)&&m?.isMeshStandardMaterial&&!m.transparent&&m.opacity===1&&!m.alphaTest&&!m.map&&!m.normalMap&&!m.roughnessMap&&!m.metalnessMap&&!m.alphaMap&&!m.displacementMap&&!m.aoMap&&!m.lightMap&&!m.emissiveMap&&!m.clearcoatMap&&!g.groups.length&&!Object.keys(g.morphAttributes).length&&g.drawRange.start===0&&g.drawRange.count===Infinity&&(g.index?.count??p.count)>=18000&&(g.index?.count??p.count)<=1500000){
    g.boundingSphere||g.computeBoundingSphere();g.boundingBox||g.computeBoundingBox();
    world170Seen.add(o);candidates.push(o)
   }
  }
  for(const ch of o.children)visit(ch,display)
 }
 visit(root);
 candidates.sort((x,y)=>(y.geometry.index?.count??y.geometry.attributes.position.count)-(x.geometry.index?.count??x.geometry.attributes.position.count));
 world170Queue.push(...candidates);
 // Remove obsolete display records; restoring the original happens after
 // each render, so physics and the garage's deletion remain unchanged.
 for(const [mesh,r] of world170Records){let o=mesh;while(o&&o!==root)o=o.parent;if(!o){r.lod.dispose();world170Records.delete(mesh)}}
 world170Stats.pending=world170Queue.length+(world170Job?1:0);
}
const world170Center=new A.Vector3();
function world170Render(scene,camera,root){
 if(!world166Full||E("quality").value!=="low"||kI.active||window.world159InteriorCapture81){n.render(scene,camera);return}
 world170Scan(root);if(!world170Job&&world170Queue.length&&world170Idle())world170Pump();
 const swap=[];let saved=0;
 const focal=n.domElement.height/(2*Math.tan(camera.fov*Math.PI/360));
 for(const [mesh,r] of world170Records){
  if(mesh.geometry!==r.original||!mesh.visible||!mesh.parent)continue;
  const sphere=r.original.boundingSphere,scale=mesh.matrixWorld.getMaxScaleOnAxis();
  const distance=world170Center.copy(sphere.center).applyMatrix4(mesh.matrixWorld).distanceTo(camera.position)-sphere.radius*scale;
  // Near objects always use full resolution. Bound the maximum position
  // difference to ~1.5 rendered pixels on the distant, low-quality view.
  if(distance<8||!Number.isFinite(distance)||Math.sqrt(3)*r.step*scale*focal/distance>1.5)continue;
  let vis=true;for(let o=mesh;o&&o!==root;o=o.parent)if(!o.visible){vis=false;break}if(!vis)continue;
  mesh.geometry=r.lod;swap.push([mesh,r]);saved+=r.saved;
 }
 world170Stats.frames++;world170Stats.swapped+=swap.length;world170Stats.trianglesSaved+=saved;world170Stats.lastSaved=saved;world170Stats.lastSwapped=swap.length;
 try{n.render(scene,camera)}finally{for(const [mesh,r] of swap)mesh.geometry=r.original}
}
"""
src=once(src,'let world166Full=false;window.world166Early=false;','let world166Full=false;window.world166Early=false;'+helper170)
src=once(src,'if(!window.world166Early||world166Full||!camera.userData.closedGarage130){n.render(scene,camera);return;}','if(world166Full&&!M&&camera.userData.closedGarage130){world170Render(scene,camera,garageRoot);return;}if(!window.world166Early||world166Full||!camera.userData.closedGarage130){n.render(scene,camera);return;}')
# Desktop-only release candidate. Mobile bypasses LOD entirely.
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
function world168Signature(){const data=[qe.counts,qe.lots,rs.industrialCounts,rs.urbanCounts,rs.homes,rs.placements,hs.towerCounts,hs.placements,gQ.bodyCounts,gQ.replaced,iQ.industry.placed,gQ.lake?.terrainChunks,gQ.lake?.changedVertexOccurrences,gQ.lake?.cutTriangleCandidates,hs.trees?.counts,window.world163Shore?.cells];const text=JSON.stringify(data);let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return{hash:(hash>>>0).toString(16),bytes:text.length,overlaps:[qe.overlaps.length,rs.overlaps.length,hs.overlaps.length,gQ.overlaps.length]}}
const perf170={active:false,frames:[],cpu:[],prior:0};const render170=n.render.bind(n);
n.render=function(scene,camera){if(!perf170.active||scene!==c||camera!==a)return render170(scene,camera);const now=performance.now();if(perf170.prior)perf170.frames.push(now-perf170.prior);perf170.prior=now;try{return render170(scene,camera)}finally{perf170.cpu.push(performance.now()-now)}};
window.world166QA=(cmd)=>{if(cmd==="perf-start"){perf170.active=true;perf170.frames=[];perf170.cpu=[];perf170.prior=0;}if(cmd==="perf-stop")perf170.active=false;return ({perf:{gaps:perf170.frames.slice(),cpu:perf170.cpu.slice()},lod:typeof world170Stats==="undefined"?null:{...world170Stats},ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf170.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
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
 const device=mobile?'mobile':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?390:1000,height:mobile?844:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);
 assert.equal(start.failed,false);assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 await q.frames(full.frame,20,90000);
 if(candidate&&!mobile){
  // Wait only for real background LOD results; no synthetic camera or movement.
  await q.wait(s=>s.lod?.accepted>0&&s.lod?.lastSaved>0,'distant display LOD used in real frame',30000).catch(e=>console.log('LOD not active',String(e).slice(0,200)));
  await q.frames((await q.call()).frame,4,90000);
 }
 await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=12,'twelve actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const stats={device,variant,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,lod:after.lod,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance170.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage170 PERF',JSON.stringify(stats));
 assert.equal(after.contextLost,false);
 });
}
await run(false,false);await run(false,true);await run(true,true);
const a=rows.find(r=>r.device==='desktop'&&r.variant==='baseline'),b=rows.find(r=>r.device==='desktop'&&r.variant==='candidate'),m=rows.find(r=>r.device==='mobile'&&r.variant==='candidate');
assert.deepEqual(a.signature,b.signature);assert.deepEqual(a.signature,m.signature);
assert.ok(b.lod?.accepted>0&&b.triangles<a.triangles*.90,'repeat desktop geometry reduction below 10%');
assert.ok(b.fps>=a.fps*.98&&b.p95<=a.p95*1.02,'repeat desktop frame pacing regression');
assert.ok(b.startMs<=a.startMs*1.15,'repeat desktop startup regression');
assert.equal(m.lod.queued,0,'mobile must bypass LOD');assert.equal(m.lod.frames,0,'mobile must bypass LOD');
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE170_DESKTOP_ONLY_RELEASE_QA_PASSED');
""")
print('Stage170 desktop-only release candidate; mobile unchanged')
