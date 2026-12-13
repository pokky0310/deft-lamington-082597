from pathlib import Path
import gzip
BASE_RUN=49100482325
LABEL="WORLD159 Stage178 — exact spatial collision and protected-area acceleration"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Exact early return: all three mountain multipliers are zero in this
# rectangle. All finite coordinates therefore return positive zero.
src=once(src,'function JD(P,D){const v=1-A.MathUtils.smoothstep(Math.abs(P),650,790)',
'function JD(P,D){if(P>=-610&&P<=620&&D>=-540&&Number.isFinite(D))return 0;const v=1-A.MathUtils.smoothstep(Math.abs(P),650,790)')
# Existing SAT predicate is unchanged; pass already computed envelope bounds
# instead of recomputing them for each candidate.
src=once(src,'function w(P,D){if(!g(v(P),v(D)))return!1;',
'function w(P,D,boxP=v(P),boxD=v(D)){if(!g(boxP,boxD))return!1;')
# Numeric spatial keys are collision-free for the supported coordinate range;
# the string fallback also preserves the original semantics outside that range.
old='Grid:class{constructor(A=24){this.cell=A,this.map=new Map}keys(A){const P=[];for(let D=Math.floor(A.minX/this.cell);D<=Math.floor(A.maxX/this.cell);D++)for(let v=Math.floor(A.minZ/this.cell);v<=Math.floor(A.maxZ/this.cell);v++)P.push(D+","+v);return P}add(A){A.bounds=A.bounds||v(A.poly);for(const P of this.keys(A.bounds))this.map.has(P)||this.map.set(P,[]),this.map.get(P).push(A)}query(A){const P=new Set;for(const D of this.keys(A))for(const A of this.map.get(D)||[])P.add(A);return[...P]}collides(A,P=()=>!0){const D=v(A);return this.query(D).some(v=>P(v)&&g(D,v.bounds)&&w(A,v.poly))}at(A,P=()=>!0){const D=Math.floor(A[0]/this.cell)+","+Math.floor(A[1]/this.cell);return(this.map.get(D)||[]).some(D=>P(D)&&z(A,D.poly))}}'
new='''Grid:class{
 constructor(A=24){this.cell=A;this.map=new Map}
 key(x,z){return Number.isInteger(x)&&Number.isInteger(z)&&Math.abs(x)<4194304&&z>=-524288&&z<524288?x*1048576+z:x+","+z}
 keys(A){const P=[],x0=Math.floor(A.minX/this.cell),x1=Math.floor(A.maxX/this.cell),z0=Math.floor(A.minZ/this.cell),z1=Math.floor(A.maxZ/this.cell);
 for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++)P.push(this.key(x,z));return P}
 add(A){A.bounds=A.bounds||v(A.poly);const b=A.bounds,x0=Math.floor(b.minX/this.cell),x1=Math.floor(b.maxX/this.cell),z0=Math.floor(b.minZ/this.cell),z1=Math.floor(b.maxZ/this.cell);
 for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){const key=this.key(x,z);let cell=this.map.get(key);if(!cell){cell=[];this.map.set(key,cell)}cell.push(A)}}
 query(A){const seen=new Set,out=[],x0=Math.floor(A.minX/this.cell),x1=Math.floor(A.maxX/this.cell),z0=Math.floor(A.minZ/this.cell),z1=Math.floor(A.maxZ/this.cell);
 for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){const cell=this.map.get(this.key(x,z));if(!cell)continue;for(const item of cell){if(seen.has(item))continue;seen.add(item);out.push(item)}}return out}
 collides(A,P=()=>!0){const D=v(A),x0=Math.floor(D.minX/this.cell),x1=Math.floor(D.maxX/this.cell),z0=Math.floor(D.minZ/this.cell),z1=Math.floor(D.maxZ/this.cell),seen=new Set;
 for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){const cell=this.map.get(this.key(x,z));if(!cell)continue;
 for(const item of cell){if(seen.has(item))continue;seen.add(item);if(P(item)&&g(D,item.bounds)&&w(A,item.poly,D,item.bounds))return!0}}return!1}
 at(A,P=()=>!0){const cell=this.map.get(this.key(Math.floor(A[0]/this.cell),Math.floor(A[1]/this.cell)));if(!cell)return!1;for(const item of cell){if(P(item)&&z(A,item.poly))return!0}return!1}
}'''
src=once(src,old,new)
# Immutable protected-area triangles: query only cells intersecting the
# original bounds. Both callers retain their exact original final predicates.
src=once(src,'let xe=null;function Ge(A){if(XD.some(P=>',
'''let xe=null;
let world178Protected=null;
function world178ProtectedAny(bounds,margin,predicate){
 const size=32;if(!world178Protected){const grid=new Map;for(const t of XD){
 for(let x=Math.floor(t.minX/size);x<=Math.floor(t.maxX/size);x++)for(let z=Math.floor(t.minZ/size);z<=Math.floor(t.maxZ/size);z++){const key=x+","+z;let cell=grid.get(key);if(!cell){cell=[];grid.set(key,cell)}cell.push(t)}
 }world178Protected=grid}
 const seen=new Set;
 for(let x=Math.floor((bounds.minX-margin)/size);x<=Math.floor((bounds.maxX+margin)/size);x++)for(let z=Math.floor((bounds.minZ-margin)/size);z<=Math.floor((bounds.maxZ+margin)/size);z++){const cell=world178Protected.get(x+","+z);if(!cell)continue;for(const t of cell){if(seen.has(t))continue;seen.add(t);if(predicate(t))return!0}}
 return!1
}
function Ge(A){if(world178ProtectedAny(A,1e-4,P=>''')
src=once(src,'if(XD.some(v=>v.maxX>D.minX&&v.minX<D.maxX&&v.maxZ>D.minZ&&v.minZ<D.maxZ&&P.hit(v.tri.map(A=>[A[0],A[2]]),A)))',
'if(world178ProtectedAny(D,0,v=>v.maxX>D.minX&&v.minX<D.maxX&&v.maxZ>D.minZ&&v.minZ<D.maxZ&&P.hit(v.tri.map(A=>[A[0],A[2]]),A)))')
# Add actual phase timestamps (not readiness shortcuts).
for old,new in [
 ('qe.status="ready",console.info','qe.status="ready",performance.mark("world178:city45-ready"),console.info'),
 ('qe.status="ready";return}','qe.status="ready";performance.mark("world178:city45-ready");return}'),
 ('rs.status="ready",console.info','rs.status="ready",performance.mark("world178:city46-ready"),console.info'),
 ('hs.status="ready",hs.progress.done=9','hs.status="ready",performance.mark("world178:city50-ready"),hs.progress.done=9'),
 ('window.world143Done=!0,console.log','window.world143Done=!0,performance.mark("world178:estate-ready"),console.log')]:
    src=once(src,old,new)

# Publish exact verified Stage178 only after a repeat movement verification.
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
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
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const stats={device,variant,coastal,terrain,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance178.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage178 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[1]],[rows[2],rows[3]]]){
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.ok(trial.fullMs<ref.fullMs*.97,"full load must improve by at least 3%");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE178_RELEASE_QA_PASSED');
""")
print('Stage178 release candidate applied; deploy only after actual movement verification')
