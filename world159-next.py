from pathlib import Path
import gzip, struct, json, re, hashlib, base64
BASE_RUN=49243618742
LABEL="WORLD159 Stage187 — parallel lossless primary vehicle stream"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)

# Extract exactly the same GLB already embedded in the approved Stage186 game.
# The original data is also served as a raw compatibility fallback. Packed
# numeric bufferViews are shuffled losslessly, without changing mesh data.
m=re.search(r'Xz=new T;try\{const P=atob\("([A-Za-z0-9+/=]+)"\),D=new Uint8Array\(P.length\);for\(let A=0;A<P.length;A\+\+\)D\[A\]=P.charCodeAt\(A\);Xz.parse\(D.buffer,"",',src)
assert m
encoded=m.group(1)
binary=base64.b64decode(encoded,validate=True)
expected="c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b"
assert hashlib.sha256(binary).hexdigest()==expected
jsonlen,typ=struct.unpack_from("<II",binary,12);assert typ==0x4e4f534a
gltf=json.loads(binary[20:20+jsonlen]);binoffset=28+jsonlen
packed=bytearray(binary);records=[]
for view in gltf["bufferViews"]:
    target=view.get("target")
    if target not in (34962,34963):continue
    stride=2 if target==34963 else 4;length=view["byteLength"];offset=binoffset+view.get("byteOffset",0)
    if length<256 or length%stride:continue
    assert 0<=offset<=len(binary)-length
    data=binary[offset:offset+length];packed[offset:offset+length]=b"".join(data[k::stride] for k in range(stride))
    records.append([offset,length,stride])
for a,b in zip(sorted(records),sorted(records)[1:]):assert a[0]+a[1]<=b[0]
check=bytearray(packed)
for offset,length,stride in records:
    plane=bytes(packed[offset:offset+length]);n=length//stride
    block=bytearray(length)
    for k in range(stride):block[k::stride]=plane[k*n:(k+1)*n]
    check[offset:offset+length]=block
assert bytes(check)==binary
packed_gzip=gzip.compress(packed,compresslevel=6,mtime=0)
assert len(packed_gzip)<len(gzip.compress(encoded.encode(),compresslevel=6,mtime=0))*.90
rawpath=site/"assets/world187-primary.glb"
packedpath=site/"assets/world187-primary-packed.glb.gz"
assert not rawpath.exists() and not packedpath.exists()
rawpath.write_bytes(binary);packedpath.write_bytes(packed_gzip)
assert hashlib.sha256(rawpath.read_bytes()).hexdigest()==expected

# Initiate two independent streams at the top of the HTML, while the rest
# of the document is still being parsed. A missing/unsupported compressed
# asset transparently falls back to the original raw GLB/game source.
html=once(html,'<head><script>\n','''<head><script>
(()=>{
 const start=performance.now(),raw=new URL("assets/world187-primary.glb",document.baseURI);
 const loadRaw=()=>fetch(raw,{cache:"force-cache"}).then(r=>{if(!r.ok)throw Error("Primary car unavailable");return r.arrayBuffer()}).then(buffer=>({buffer,packed:false}));
 window.world187CarStarted=start;
 window.world187CarPromise=(typeof DecompressionStream==="function"?fetch(new URL("assets/world187-primary-packed.glb.gz",document.baseURI),{cache:"force-cache",priority:"auto"}).then(r=>{if(!r.ok)throw Error("Primary car compressed unavailable");return new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()}).then(buffer=>({buffer,packed:true})).catch(loadRaw):loadRaw()).catch(()=>null);
 if(typeof DecompressionStream==="function"){
   window.world187ModuleStarted=performance.now();
   window.world187ModulePromise=fetch(new URL("world159-game.js.gz?v=187",document.baseURI),{cache:"force-cache",priority:"high"}).then(async r=>{
     if(!r.ok)throw Error("Game source unavailable");
     let transferred=0,sourceBytes=0;
     const counted=r.body.pipeThrough(new TransformStream({transform(chunk,controller){transferred+=chunk.byteLength;controller.enqueue(chunk)}}));
     const startedAt=performance.now(),stream=counted.pipeThrough(new DecompressionStream("gzip")).pipeThrough(new TransformStream({transform(chunk,controller){sourceBytes+=chunk.byteLength;controller.enqueue(chunk)}}));
     const source=await new Response(stream).text();
     window.__WORLD159_GZIP_TRANSFER_BYTES__=transferred;
     window.__WORLD159_GZIP_DECOMPRESS_MS__=performance.now()-startedAt;
     window.__WORLD159_GZIP_SOURCE_BYTES__=sourceBytes;
     return source
   }).catch(()=>null)
 }
})();
''')
old='''const compressedAsset = 'world159-game.js.gz';
const fallbackAsset = 'world159-game.js';
let gameSource;
if (typeof DecompressionStream === "function") {'''
new='''const compressedAsset = 'world159-game.js.gz?v=187';
const fallbackAsset = 'world159-game.js?v=187';
let gameSource;
if(window.world187ModulePromise){const promise=window.world187ModulePromise;window.world187ModulePromise=null;gameSource=await promise??undefined;}
if (gameSource===undefined && typeof DecompressionStream === "function") {'''
html=once(html,old,new)
# Existing Xz.parse callback is unchanged and still does all car construction.
# It now runs as soon as the independent GLB stream has finished, while the
# scene and asset initialization can start earlier on the main thread.
car='''Xz=new T;
async function world187CarBytes(){
 const started=performance.now(),promise=window.world187CarPromise;
 window.world187CarPromise=null;
 let data=await promise;
 if(!data){const r=await fetch(new URL("assets/world187-primary.glb",document.baseURI),{cache:"force-cache"});if(!r.ok)throw Error("Primary vehicle fallback unavailable");data={buffer:await r.arrayBuffer(),packed:false}}
 const buffer=data.buffer,bytes=new Uint8Array(buffer);
 if(bytes.byteLength!==__SIZE__)throw Error("Primary vehicle byte length mismatch");
 if(data.packed){
 const records=__RECORDS__;
 for(const [offset,length,stride] of records){const p=bytes.slice(offset,offset+length),n=length/stride;
 if(stride===4){for(let i=0,k=offset;i<n;i++,k+=4){bytes[k]=p[i];bytes[k+1]=p[i+n];bytes[k+2]=p[i+2*n];bytes[k+3]=p[i+3*n]}}
 else {for(let i=0,k=offset;i<n;i++,k+=2){bytes[k]=p[i];bytes[k+1]=p[i+n]}}
 }}
 if(new DataView(buffer).getUint32(0,true)!==0x46546c67)throw Error("Primary vehicle GLB header mismatch");
 window.world187CarStats={bytes:bytes.byteLength,packed:data.packed,waitDecodeMs:performance.now()-started,prefetchMs:performance.now()-(window.world187CarStarted||started)};
 if(/*WORLD187_CAR_QA*/false/*END_WORLD187_CAR_QA*/)window.world187CarProof=crypto.subtle.digest("SHA-256",buffer).then(hash=>Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,"0")).join(""));
 performance.mark("world187:car-bytes-ready");
 return buffer
}
world187CarBytes().then(D=>Xz.parse(D,"",'''
car=car.replace("__SIZE__",str(len(binary))).replace("__RECORDS__",json.dumps(records,separators=(",",":")))
src=once(src,m.group(),car)
src=once(src,'},Zz)}catch(A){Zz(A)}function qz','},Zz)).catch(Zz);function qz')
src=once(src,'window.boot47.state.car=!0,window.boot47.progress("car",1,1,"車両モデルを準備しました"),Kz()','performance.mark("world187:car-model-ready"),window.boot47.state.car=!0,window.boot47.progress("car",1,1,"車両モデルを準備しました"),Kz()')

# Avoid computing the same world transforms/inverse per corner when splitting
# the rear body panels, keeping the two original matrix applications and
# triangle order exactly (no multiplication/reassociation of transforms).
old='''P.updateWorldMatrix(!0,!1),Az.updateWorldMatrix(!0,!1);const D=P.geometry,v=D.attributes.position,g=D.index,w=g?g.count:v.count,z=[],T=[],j=new A.Vector3,o=new A.Vector3;'''
new='''P.updateWorldMatrix(!0,!1),Az.updateWorldMatrix(!0,!1);const world187PanelMatrix=P.matrixWorld.clone(),world187CarInverse=Az.matrixWorld.clone().invert();const D=P.geometry,v=D.attributes.position,g=D.index,w=g?g.count:v.count,z=[],T=[],j=new A.Vector3,o=new A.Vector3;'''
src=once(src,old,new)
src=once(src,'j.fromBufferAttribute(v,w),P.localToWorld(j),Az.worldToLocal(j),o.add(j)','j.fromBufferAttribute(v,w),j.applyMatrix4(world187PanelMatrix),j.applyMatrix4(world187CarInverse),o.add(j)')

# Exact byte sizes of the main transfer and vehicle stream. Raw fallback is
# never requested during the normal compressed path.
original_gzip=gzip.compress(base.encode(),compresslevel=6,mtime=0)
new_gzip=gzip.compress(src.encode(),compresslevel=6,mtime=0)
sizes={"mainBefore":len(original_gzip),"mainAfter":len(new_gzip),"carAfter":len(packed_gzip),"rawCar":len(binary),"totalAfter":len(new_gzip)+len(packed_gzip)}
assert sizes["mainAfter"]<sizes["mainBefore"]*.35
assert sizes["totalAfter"]<sizes["mainBefore"]*.95
print("WORLD187 source transfer bytes",sizes)
Path("world187-sizes.json").write_text(json.dumps(sizes))
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(new_gzip)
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
    if variant=='qa':out=once(out,'/*WORLD187_CAR_QA*/false/*END_WORLD187_CAR_QA*/','/*WORLD187_CAR_QA*/true/*END_WORLD187_CAR_QA*/')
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
 if(candidate){stats.car=await q.evaluate("window.world187CarStats");assert.equal(stats.car.packed,true);assert.equal(stats.car.bytes,11778688);assert.equal(await q.evaluate("window.world187CarProof"),"c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b");}
 rows.push(stats);fs.writeFileSync('qa-results/performance187.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage187 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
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
 assert.ok(trial.fullMs<ref.fullMs*.99,"full load must improve");
 assert.ok(trial.fps>=ref.fps*.98,"movement FPS regression");assert.ok(trial.calls<=ref.calls*1.025,"draw calls materially increased");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
assert.ok(rows[1].fullMs<rows[0].fullMs*.97||rows[3].fullMs<rows[2].fullMs*.97,"no measurable load gain");

console.log('STAGE187_RELEASE_QA_PASSED');
""")
print('Stage187 release candidate applied; publish only after browser checks')
