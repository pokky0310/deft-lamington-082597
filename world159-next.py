from pathlib import Path
import gzip, json, re, hashlib
BASE_RUN=49263540226
LABEL="WORLD159 Stage189 — streaming module boot and native lossless car decode"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()
assert "world188InstallLightIndex" in basemobile and "world188InstallLightIndex" not in base

# Convert the primary embedded GLB directly into a byte buffer. Never modify
# the original base64 text, decoded geometry or GLTF parsing callback.
native="""const world189Stats={nativeDecode:typeof Uint8Array.fromBase64==="function",carBytes:0,carDecodeMs:0};
window.world189Stats=world189Stats;
function world189CarBytes(encoded){
 const started=performance.now();
 let data;
 if(world189Stats.nativeDecode)data=Uint8Array.fromBase64(encoded);
 else {const old=atob(encoded);data=new Uint8Array(old.length);for(let i=0;i<old.length;i++)data[i]=old.charCodeAt(i)}
 world189Stats.carBytes=data.byteLength;
 world189Stats.carDecodeMs=performance.now()-started;
 return data
}
"""
def optimize(src):
    pattern=r'Xz=new T;try\{const P=atob\("([A-Za-z0-9+/=]+)"\),D=new Uint8Array\(P.length\);for\(let A=0;A<P.length;A\+\+\)D\[A\]=P.charCodeAt\(A\);Xz.parse\(D.buffer,"",'
    m=re.search(pattern,src)
    assert m and len(m.group(1))>10000000
    import base64
    assert hashlib.sha256(base64.b64decode(m.group(1),validate=True)).hexdigest()=="c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b"
    candidate=native+src[:m.start()]+'Xz=new T;try{const D=world189CarBytes("'+m.group(1)+'");Xz.parse(D.buffer,"",'+src[m.end():]
    return candidate
desktop=optimize(base)
mobile=optimize(basemobile)
# Launch the module stream as soon as the top of the document is parsed.
# Blob MIME is needed for dynamic module import; no string round-trip or
# whole compressed ArrayBuffer allocation. Import still happens at the
# original module script, after DOM and all existing bootstrap dependencies.
original="""const world188Mobile = matchMedia('(hover:none) and (pointer:coarse)').matches||navigator.maxTouchPoints>0;
const compressedAsset = world188Mobile ? 'world159-game-mobile.js.gz?v=188b' : 'world159-game.js.gz';
const fallbackAsset = 'world159-game.js';
let gameSource;
if (typeof DecompressionStream === "function") {
  try {
    const response = await fetch(new URL(compressedAsset, document.baseURI), { cache: "force-cache" });
    if (!response.ok) throw new Error("Compressed game request failed: " + response.status);
    const compressedBytes = await response.arrayBuffer();
    const startedAt = performance.now();
    const stream = new Blob([compressedBytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    gameSource = await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__ = compressedBytes.byteLength;
    window.__WORLD159_GZIP_DECOMPRESS_MS__ = performance.now() - startedAt;
    window.__WORLD159_GZIP_SOURCE_BYTES__ = new Blob([gameSource]).size;
  } catch (error) {
    console.warn("WORLD159 gzip startup failed; using uncompressed fallback.", error);
  }
}
if (gameSource !== undefined) {
  const moduleBlob = new Blob([gameSource], { type: "text/javascript" });"""
bootstrap="""const fallbackAsset = 'world159-game.js';
const early=window.world189ModulePromise;
window.world189ModulePromise=null;
const moduleBlob=early?await early:null;
if (moduleBlob) {"""
html=once(html,original,bootstrap)
head="""<head><script>
(()=>{
 const mobile=matchMedia('(hover:none) and (pointer:coarse)').matches||navigator.maxTouchPoints>0;
 const asset=mobile?'world159-game-mobile.js.gz?v=189':'world159-game.js.gz?v=189';
 const stats={start:performance.now(),headersMs:null,blobMs:null,transferBytes:0,sourceBytes:0,bodyStream:false,fallback:false};
 window.world189Boot=stats;
 if(typeof DecompressionStream!=="function"){stats.fallback=true;return}
 window.world189ModulePromise=(async()=>{
   try{
    const response=await fetch(new URL(asset,document.baseURI),{cache:"force-cache",priority:"high"});
    if(!response.ok)throw Error("Compressed module request: "+response.status);
    stats.headersMs=performance.now()-stats.start;
    const startedAt=performance.now();
    const counted=response.body.pipeThrough(new TransformStream({transform(chunk,controller){stats.transferBytes+=chunk.byteLength;controller.enqueue(chunk)}}));
    const stream=counted.pipeThrough(new DecompressionStream("gzip"));
    const blob=await new Response(stream,{headers:{"Content-Type":"text/javascript"}}).blob();
    if(!blob.size)throw Error("Empty game module");
    stats.blobMs=performance.now()-stats.start;stats.sourceBytes=blob.size;stats.bodyStream=true;
    window.__WORLD159_GZIP_TRANSFER_BYTES__=stats.transferBytes;
    window.__WORLD159_GZIP_DECOMPRESS_MS__=performance.now()-startedAt;
    window.__WORLD159_GZIP_SOURCE_BYTES__=blob.size;
    return blob
   }catch(error){stats.fallback=true;console.warn("WORLD159 stream failed; using raw fallback",error);return null}
 })()
})();
"""
html=once(html,"<head><script>\n",head)
for name,data in [("world159-game.js",desktop),("world159-preview.html",html)]:
    (site/name).write_text(data)
(site/"world159-game.js.gz").write_bytes(gzip.compress(desktop.encode(),compresslevel=6,mtime=0))
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
# All unrelated models, map data, partitions, and asset loader remain untouched.
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world189-protected.json").write_text(json.dumps(protected))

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

for variant,doc,desk,mob in [('baseline',basehtml,base,basemobile),('qa',html,desktop,mobile)]:
    name='world159-'+variant
    (site/(name+'.js')).write_text(desk+'\n'+hook)
    (site/(name+'.js.gz')).write_bytes(gzip.compress((desk+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'-mobile.js.gz')).write_bytes(gzip.compress((mob+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game-mobile.js.gz',name+'-mobile.js.gz').replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))

Path("qa.mjs").write_text(r"""

import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import {createHash} from 'node:crypto';import zlib from 'node:zlib';import assert from 'node:assert/strict';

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
 if(mobile)await q.evaluate("window.world188AuditRemaining=5");
 await q.frames(full.frame,18,90000);
 if(mobile){const a=await q.evaluate("window.world188Stats");assert.equal(a.lightAuditFrames,5);assert.ok(a.lightCacheHits>0);}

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
 if(mobile){stats.gpu=await q.evaluate("window.world188Stats");assert.equal(stats.gpu.lightAuditFrames,5);assert.ok(stats.gpu.lightCacheHits>0);assert.equal(stats.gpu.warmFrames,0)}
 if(!mobile){assert.equal(await q.evaluate("typeof window.world188Stats"),"undefined");}
 stats.module=await q.evaluate("({transfer:window.__WORLD159_GZIP_TRANSFER_BYTES__,source:window.__WORLD159_GZIP_SOURCE_BYTES__,decompress:window.__WORLD159_GZIP_DECOMPRESS_MS__,import:window.__WORLD159_MODULE_IMPORT_MS__,importDone:window.__WORLD159_MODULE_IMPORT_DONE_MS__,stream:window.world189Boot??null,car:window.world189Stats??null})");
 if(candidate){assert.equal(stats.module.stream.bodyStream,true);assert.equal(stats.module.stream.fallback,false);assert.equal(stats.module.car.carBytes,11778688);assert.ok(stats.module.stream.sourceBytes>20000000);assert.ok(stats.module.stream.transferBytes>1000000);}
 rows.push(stats);fs.writeFileSync('qa-results/performance189.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage189 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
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
 assert.ok(trial.fullMs<=ref.fullMs*1.02,trial.device+" full load regression");
 assert.ok(trial.fps>=ref.fps*.97,trial.device+" movement FPS regression");
 assert.ok(trial.cpuP50<=ref.cpuP50*1.08,trial.device+" CPU frame regression");
 assert.ok(trial.module.importDone<ref.module.importDone,trial.device+" module startup must improve");
 assert.ok(trial.calls<=ref.calls*1.025,"draw calls materially increased");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const variant of ['baseline','qa'])fs.rmSync('_site/world159-'+variant+'-mobile.js.gz',{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world189-protected.json','utf8')))){
 assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash,"protected asset changed")
}
assert.ok(rows[1].fullMs<rows[0].fullMs*.95||rows[3].fullMs<rows[2].fullMs*.95,"no meaningful whole-world load gain");

console.log('STAGE189_RELEASE_QA_PASSED');

""")
print("Stage189 candidate applied; publish only after browser checks")
