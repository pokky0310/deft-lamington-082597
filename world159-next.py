from pathlib import Path
import gzip, struct, json, re, hashlib
BASE_RUN=49174967850
LABEL="WORLD159 Stage186 — exact geometry partition transfer and conservative garage rendering"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)

# Store smaller losslessly rearranged cache packages; baseline receives the
# original bytes until its real browser tests finish. Runtime accepts v1/v2.
pending=Path("world186-pending");pending.mkdir(exist_ok=True)
sizes={}
for device in ["mobile","desktop"]:
    name=f"world184-partitions-{device}.bin.gz"
    original=(site/"assets"/name).read_bytes()
    raw=gzip.decompress(original)
    length=struct.unpack_from("<I",raw)[0]
    offset=4+((length+3)&~3)
    meta=json.loads(raw[4:4+length]);assert meta["version"]==1
    payload=raw[offset:];assert len(payload)%4==0
    words=len(payload)//4
    packed=b"".join(payload[i::4] for i in range(4))
    restored=bytearray(len(payload))
    for i in range(4):restored[i::4]=packed[i*words:(i+1)*words]
    assert bytes(restored)==payload
    meta["version"]=2;meta["words"]=words
    header=json.dumps(meta,separators=(",",":"),ensure_ascii=False).encode()
    v2=struct.pack("<I",len(header))+header+b"\0"*((-len(header))%4)+packed
    result=gzip.compress(v2,compresslevel=6,mtime=0)
    assert len(result)<len(original)*.30
    (pending/name).write_bytes(result)
    sizes[device]={"before":len(original),"after":len(result),"words":words}
print("WORLD186 partition bytes",sizes)
Path("world186-sizes.json").write_text(json.dumps(sizes))

html=once(html,'const l=document.createElement("link");l.rel="preload";','''if(typeof DecompressionStream==="function"){
 const device=mobile?"mobile":"desktop",url=new URL("assets/world184-partitions-"+device+".bin.gz?codec=2",document.baseURI);
 window.world186PartitionDevice=device;window.world186PartitionStarted=performance.now();
 window.world186PartitionPromise=fetch(url,{cache:"force-cache",priority:"low"}).then(r=>{if(!r.ok)throw Error("Partition prefetch failed");return new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()}).catch(()=>null);
}
const l=document.createElement("link");l.rel="preload";''')
old='''const response=await fetch(new URL("assets/world184-partitions-"+(M?"mobile":"desktop")+".bin.gz",document.baseURI),{cache:"force-cache"});
 if(!response.ok)throw Error("Partition cache unavailable");
 const buffer=await new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(),length=new DataView(buffer).getUint32(0,true),offset=4+((length+3)&~3);
 if(length>buffer.byteLength-4||offset>buffer.byteLength)throw Error("Invalid partition manifest");
 const manifest=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,length)));
 if(manifest.version!==1)throw Error("Partition schema mismatch");
 world184Stats.bytes=buffer.byteLength;world184Stats.loadMs=performance.now()-started;
 const entries=new Map(manifest.entries.map(row=>[row.key,row.tiles]));return {entries,buffer,offset}'''
new='''const device=M?"mobile":"desktop";
 let buffer=window.world186PartitionDevice===device?await window.world186PartitionPromise:null;
 window.world186PartitionPromise=null;
 if(!buffer){const response=await fetch(new URL("assets/world184-partitions-"+device+".bin.gz?codec=2",document.baseURI),{cache:"force-cache"});if(!response.ok)throw Error("Partition cache unavailable");buffer=await new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()}
 const length=new DataView(buffer).getUint32(0,true);let offset=4+((length+3)&~3);
 if(length>buffer.byteLength-4||offset>buffer.byteLength)throw Error("Invalid partition manifest");
 const manifest=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,length)));
 if(manifest.version===2){const n=manifest.words,planes=new Uint8Array(buffer,offset);
 if(!Number.isSafeInteger(n)||n<1||planes.length!==n*4)throw Error("Invalid byte plane snapshot");
 const words=new Uint32Array(n);for(let k=0;k<n;k++)words[k]=planes[k]|(planes[k+n]<<8)|(planes[k+2*n]<<16)|(planes[k+3*n]<<24);buffer=words.buffer;offset=0;
 }else if(manifest.version!==1)throw Error("Partition schema mismatch");
 world184Stats.codec=manifest.version;world184Stats.bytes=buffer.byteLength;world184Stats.loadMs=performance.now()-started;
 const entries=new Map(manifest.entries.map(row=>[row.key,row.tiles]));return {entries,buffer,offset}'''
src=once(src,old,new)

# Improve the conservative frustum test after the original sphere test.
# A local AABB transformed into each world-space plane is exactly conservative;
# compute no new boxes or geometry at play time. Only standard rigid,
# non-displaced meshes; retain sphere-only path everywhere else.
helper='''
const world186RenderStats={boxesBefore:0,boxesAfter:0,instances:0,boxRejected:0};
window.world186RenderStats=world186RenderStats;
function world186OutsideBox(o,frustum){
 const g=o.geometry,m=o.material,b=g?.boundingBox;
 if(!b||!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||o.morphTargetInfluences||Array.isArray(m)||!m||m.displacementMap||m.clippingPlanes?.length||!(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshLambertMaterial||m.isMeshPhongMaterial)||m.onBeforeCompile!==A.Material.prototype.onBeforeCompile)return false;
 const cx=(b.min.x+b.max.x)*.5,cy=(b.min.y+b.max.y)*.5,cz=(b.min.z+b.max.z)*.5,
 hx=(b.max.x-b.min.x)*.5,hy=(b.max.y-b.min.y)*.5,hz=(b.max.z-b.min.z)*.5;
 if(!Number.isFinite(cx+cy+cz+hx+hy+hz)||hx<0||hy<0||hz<0)return false;
 const e=o.matrixWorld.elements,x=e[0]*cx+e[4]*cy+e[8]*cz+e[12],y=e[1]*cx+e[5]*cy+e[9]*cz+e[13],z=e[2]*cx+e[6]*cy+e[10]*cz+e[14];
 for(const p of frustum.planes){const n=p.normal,
 radius=hx*Math.abs(n.x*e[0]+n.y*e[1]+n.z*e[2])+hy*Math.abs(n.x*e[4]+n.y*e[5]+n.z*e[6])+hz*Math.abs(n.x*e[8]+n.y*e[9]+n.z*e[10]);
 if(n.x*x+n.y*y+n.z*z+p.constant+radius<-.002){world186RenderStats.boxRejected++;return true}}
 return false
}
'''
# Top-level helpers are callable from the renderer closure, with the game
# namespace initialized before any render call.
src=helper+src
src=once(src,'if(!g&&(!A.frustumCulled||W.intersectsObject(A))){const P=wA.update(A),g=A.material;',
'''if(!g&&(!A.frustumCulled||W.intersectsObject(A))&&!(P.userData.closedGarage130&&A.frustumCulled&&world186OutsideBox(A,W))){const P=wA.update(A),g=A.material;''')

# Build static box proxies using the exact same existing matrix composer c().
# The original objects stay attached for collision, picking and audit; only
# their render submissions are replaced. No objects whose handles are used
# for animation/visibility are selected. A material is never substituted.
queue='''
const world186BoxGroups=new Map;
function world186Box(parent,material,rows){
 const original=c(parent,material,rows);
 if(!original||!rows.length||material.transparent||material.opacity!==1||material.alphaTest||material.transmission||material.displacementMap)return original;
 let byMat=world186BoxGroups.get(parent);if(!byMat)world186BoxGroups.set(parent,byMat=new Map);
 let batch=byMat.get(material);if(!batch)byMat.set(material,batch={originals:[],rows:[]});
 batch.originals.push(original);batch.rows.push(...rows);
 return original
}
function world186FlushBoxes(){
 for(const [parent,byMat] of world186BoxGroups)for(const [material,batch] of byMat){
 if(batch.originals.length<2)continue;
 const proxy=c(parent,material,batch.rows);
 const dst=proxy.instanceMatrix.array;let pos=0;
 for(const mesh of batch.originals){const a=mesh.instanceMatrix.array;
 for(let i=0;i<a.length;i++)if(!Object.is(a[i],dst[pos++]))throw Error("WORLD186 static matrix mismatch")}
 if(pos!==dst.length)throw Error("WORLD186 static matrix count mismatch");
 proxy.name="Static box render batch186";proxy.userData.batchProxy129=true;
 for(const mesh of batch.originals)mesh.userData.batchOriginal129=true;
 world186RenderStats.boxesBefore+=batch.originals.length;world186RenderStats.boxesAfter++;world186RenderStats.instances+=proxy.count;
 }
 world186BoxGroups.clear()
}
'''
a=src.index('const M=new A.Group;M.name="B1 receiving deck"');b=src.index('WA(0);const OA=new Map',a)
segment=src[a:b]
segment,count=re.subn(r'(?<![\w$])c\((M|k|l|b|L|U|h|mA),',r'world186Box(\1,',segment)
assert count==36,count
src=src[:a]+queue+segment+'world186FlushBoxes();'+src[b:]
a=src.index('const TP=[],jP=[];for(let P=0;P<3;P++)');b=src.index('const oP=new A.Group;',a)
segment,count=re.subn(r'(?<![\w$])c\(v,',r'world186Box(v,',src[a:b])
assert count==11,count
src=src[:a]+segment+'world186FlushBoxes();'+src[b:]
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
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
 await q.frames(full.frame,6,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=16,'sixteen actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const visual=await q.evaluate("window.world181Visual()");
 const stats={device,variant,coastal,terrain,visual,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 const partition=await q.evaluate("window.world184Stats");stats.partition=partition;
 assert.equal(partition.replayed,5);assert.equal(partition.misses,0);
 
 if(candidate){assert.equal(partition.codec,2);stats.render186=await q.evaluate("window.world186RenderStats");assert.ok(stats.render186.boxesBefore>stats.render186.boxesAfter);assert.ok(stats.render186.instances>0);assert.ok(stats.render186.boxRejected>0);}
 rows.push(stats);fs.writeFileSync('qa-results/performance186.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage186 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(false,false);
for(const device of ['mobile','desktop'])fs.copyFileSync('world186-pending/world184-partitions-'+device+'.bin.gz','_site/assets/world184-partitions-'+device+'.bin.gz');
await run(true,true);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[2]],[rows[1],rows[3]]]){
 assert.equal(trial.partition.replayed,ref.partition.replayed,"all original partition jobs replayed");
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.deepEqual(trial.visual,ref.visual,"district and tower instance matrices must exactly match");
 assert.ok(trial.fullMs<=ref.fullMs*1.02,"full load regression");
 assert.ok(trial.fps>=ref.fps*.98,"movement FPS regression");assert.ok(trial.calls<ref.calls,"draw call count must improve");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
assert.ok(rows[2].fullMs<rows[0].fullMs||rows[3].fullMs<rows[1].fullMs,"no measurable load gain");
assert.ok(rows[2].fps>rows[0].fps||rows[3].fps>rows[1].fps,"no measurable FPS gain");
console.log('STAGE186_RELEASE_QA_PASSED');
""")
print('Stage186 release candidate applied; publish only after browser checks')
