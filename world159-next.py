from pathlib import Path
import gzip, struct, json, re, base64, hashlib
BASE_RUN=49174967850
LABEL="WORLD159 Stage185C — mobile-only lossless startup optimization"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
# Verify the unchanged desktop engine and existing partition data byte-for-byte.
protected=['world159-game.js','world159-game.js.gz','assets/world184-partitions-mobile.bin.gz','assets/world184-partitions-desktop.bin.gz']
Path('world185-protected.json').write_text(json.dumps({name:hashlib.sha256((site/name).read_bytes()).hexdigest() for name in protected}))
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)

# Byte-plane shuffle preserves every triangle index, but exposes the repeated
# high-order bytes to gzip. The verified original files remain intact until
# baseline browser runs finish, and become v2 only for the candidate runs.
pending=Path("world185-pending")
pending.mkdir(exist_ok=True)
sizes={}
for device in ["mobile"]:
    name=f"world184-partitions-{device}.bin.gz"
    original=(site/"assets"/name).read_bytes()
    raw=gzip.decompress(original)
    length=struct.unpack_from("<I",raw)[0]
    offset=4+((length+3)&~3)
    meta=json.loads(raw[4:4+length])
    assert meta["version"]==1
    payload=raw[offset:]
    assert len(payload)%4==0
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
    (pending/"world185-mobile-partitions.bin.gz").write_bytes(result)
    sizes[device]={"before":len(original),"after":len(result),"words":words}
print("WORLD185 partition bytes",sizes)
# Fetch the small snapshot immediately from the HTML head, alongside the main
# game and existing models. No deferred full-world work is introduced.
html=once(html,'const l=document.createElement("link");l.rel="preload";', '''if(mobile&&typeof DecompressionStream==="function"){
 const started=performance.now(),url=new URL("assets/world185-mobile-partitions.bin.gz",document.baseURI);
 window.world185PartitionStarted=started;
 window.world185PartitionPromise=fetch(url,{cache:"force-cache",priority:"low"}).then(r=>{if(!r.ok)throw Error("Partition prefetch failed");return new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()}).catch(()=>null)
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
new='''let buffer=await window.world185PartitionPromise;
 if(!buffer){const response=await fetch(new URL("assets/world185-mobile-partitions.bin.gz",document.baseURI),{cache:"force-cache"});if(!response.ok)throw Error("Partition cache unavailable");buffer=await new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()}
 window.world185PartitionPromise=null;
 const length=new DataView(buffer).getUint32(0,true);let offset=4+((length+3)&~3);
 if(length>buffer.byteLength-4||offset>buffer.byteLength)throw Error("Invalid partition manifest");
 const manifest=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,length)));
 if(manifest.version===2){const n=manifest.words,planes=new Uint8Array(buffer,offset);if(!Number.isSafeInteger(n)||n<1||planes.length!==n*4)throw Error("Invalid byte plane snapshot");
 const words=new Uint32Array(n);for(let k=0;k<n;k++)words[k]=planes[k]|(planes[k+n]<<8)|(planes[k+2*n]<<16)|(planes[k+3*n]<<24);buffer=words.buffer;offset=0;
 }else if(manifest.version!==1)throw Error("Partition schema mismatch");
 world184Stats.codec=manifest.version;world184Stats.bytes=buffer.byteLength;world184Stats.loadMs=performance.now()-started;world184Stats.prefetchMs=performance.now()-(window.world185PartitionStarted||started);
 const entries=new Map(manifest.entries.map(row=>[row.key,row.tiles]));return {entries,buffer,offset}'''
src=once(src,old,new)
# Losslessly reorder only numeric GLB buffer views. Original GLB header,
# textures, joints, materials, index topology and floating point bytes are
# reconstructed before GLTFLoader sees them. No offscreen geometry is removed.
m=re.search(r'Xz=new T;try\{const P=atob\("([A-Za-z0-9+/=]+)"\),D=new Uint8Array\(P.length\);for\(let A=0;A<P.length;A\+\+\)D\[A\]=P.charCodeAt\(A\);Xz.parse\(D.buffer,"",',src)
assert m
encoded=m.group(1)
binary=base64.b64decode(encoded,validate=True)
expected='c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b'
assert hashlib.sha256(binary).hexdigest()==expected
jsonlen,typ=struct.unpack_from("<II",binary,12);assert typ==0x4e4f534a
gltf=json.loads(binary[20:20+jsonlen])
binoffset=28+jsonlen
packed=bytearray(binary)
records=[]
for view in gltf["bufferViews"]:
    target=view.get("target")
    if target not in (34962,34963):continue
    stride=2 if target==34963 else 4
    length=view["byteLength"]
    offset=binoffset+view.get("byteOffset",0)
    if length<256 or length%stride:continue
    assert 0<=offset<=len(binary)-length
    data=binary[offset:offset+length]
    packed[offset:offset+length]=b"".join(data[k::stride] for k in range(stride))
    records.append([offset,length,stride])
for a,b in zip(sorted(records),sorted(records)[1:]):assert a[0]+a[1]<=b[0]
check=bytearray(packed)
for offset,length,stride in records:
    plane=bytes(packed[offset:offset+length]);n=length//stride
    block=bytearray(length)
    for k in range(stride):block[k::stride]=plane[k*n:(k+1)*n]
    check[offset:offset+length]=block
assert bytes(check)==binary
new_encoded=base64.b64encode(packed).decode()
old_size=len(gzip.compress(encoded.encode(),compresslevel=6,mtime=0))
new_size=len(gzip.compress(new_encoded.encode(),compresslevel=6,mtime=0))
assert new_size<old_size*.93
print("WORLD185 primary car compressed bytes",old_size,new_size,len(records))
car='''Xz=new T;
function world185DecodeCar(source){
 const started=performance.now();let bytes;
 if(typeof Uint8Array.fromBase64==="function")bytes=Uint8Array.fromBase64(source);else{const decoded=atob(source);bytes=new Uint8Array(decoded.length);for(let i=0;i<decoded.length;i++)bytes[i]=decoded.charCodeAt(i)}
 const records=__RECORDS__;
 for(const [offset,length,stride] of records){const p=bytes.slice(offset,offset+length),n=length/stride;
 if(stride===4){for(let i=0,k=offset;i<n;i++,k+=4){bytes[k]=p[i];bytes[k+1]=p[i+n];bytes[k+2]=p[i+2*n];bytes[k+3]=p[i+3*n]}}
 else {for(let i=0,k=offset;i<n;i++,k+=2){bytes[k]=p[i];bytes[k+1]=p[i+n]}}
 }
 window.world185CarStats={bytes:bytes.byteLength,decodeMs:performance.now()-started,views:records.length};
 if(/*WORLD185_CAR_QA*/false/*END_WORLD185_CAR_QA*/)window.world185CarProof=async()=>{const hash=await crypto.subtle.digest("SHA-256",bytes.buffer);return Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,"0")).join("")};
 return bytes.buffer
}
try{Xz.parse(world185DecodeCar("__ENCODED__"),"",'''
src=once(src,m.group(),car.replace("__RECORDS__",json.dumps(records,separators=(",",":"))).replace("__ENCODED__",new_encoded))
# Stream-decompress source instead of waiting for a complete compressed Blob
# and then allocating another Blob solely to count the output bytes.
html=once(html,'''const compressedBytes = await response.arrayBuffer();
    const startedAt = performance.now();
    const stream = new Blob([compressedBytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    gameSource = await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__ = compressedBytes.byteLength;
    window.__WORLD159_GZIP_DECOMPRESS_MS__ = performance.now() - startedAt;
    window.__WORLD159_GZIP_SOURCE_BYTES__ = new Blob([gameSource]).size;''','''if(world185Mobile){const startedAt = performance.now();
    let transfer=0,sourceBytes=0;
    const counted=response.body.pipeThrough(new TransformStream({transform(chunk,controller){transfer+=chunk.byteLength;controller.enqueue(chunk)}}));
    const stream=counted.pipeThrough(new DecompressionStream("gzip")).pipeThrough(new TransformStream({transform(chunk,controller){sourceBytes+=chunk.byteLength;controller.enqueue(chunk)}}));
    gameSource=await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__=transfer;
    window.__WORLD159_GZIP_DECOMPRESS_MS__=performance.now()-startedAt;
    window.__WORLD159_GZIP_SOURCE_BYTES__=sourceBytes;
    }else{
    const compressedBytes = await response.arrayBuffer();
    const startedAt = performance.now();
    const stream = new Blob([compressedBytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    gameSource = await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__ = compressedBytes.byteLength;
    window.__WORLD159_GZIP_DECOMPRESS_MS__ = performance.now() - startedAt;
    window.__WORLD159_GZIP_SOURCE_BYTES__ = new Blob([gameSource]).size;
    }''')
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
html=once(html,"const compressedAsset = 'world159-game.js.gz';","const world185Mobile=matchMedia('(hover:none) and (pointer:coarse)').matches||navigator.maxTouchPoints>0;\nconst compressedAsset = world185Mobile?'world159-game-mobile.js.gz':'world159-game.js.gz';")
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
    if variant=='qa':out=once(out,'/*WORLD185_CAR_QA*/false/*END_WORLD185_CAR_QA*/','/*WORLD185_CAR_QA*/true/*END_WORLD185_CAR_QA*/')
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    if variant=='qa':
        (site/'world159-qa-mobile.js.gz').write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
        (site/'world159-qa.js').write_text(base+'\n'+hook)
        (site/'world159-qa.js.gz').write_bytes(gzip.compress((base+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game-mobile.js.gz','world159-qa-mobile.js.gz').replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import zlib from 'node:zlib';import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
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
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=8,'eight actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const visual=await q.evaluate("window.world181Visual()");
 const stats={device,variant,coastal,terrain,visual,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 const partition=await q.evaluate("window.world184Stats");stats.partition=partition;
 assert.equal(partition.replayed,5);assert.equal(partition.misses,0);
 if(candidate&&!mobile){assert.equal(partition.codec,undefined);assert.equal(await q.evaluate('typeof window.world185CarStats'),'undefined');}
 if(candidate&&mobile){assert.equal(partition.codec,2);assert.equal(await q.evaluate("window.world185CarProof()"),"c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b");stats.car=await q.evaluate("window.world185CarStats");}
 rows.push(stats);fs.writeFileSync('qa-results/performance185c.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage185C PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(false,false);
fs.copyFileSync('world185-pending/world185-mobile-partitions.bin.gz','_site/assets/world185-mobile-partitions.bin.gz')
await run(true,true);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[2]],[rows[1],rows[3]]]){
 assert.equal(trial.partition.replayed,ref.partition.replayed,"all original partition jobs replayed");
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.deepEqual(trial.visual,ref.visual,"district and tower instance matrices must exactly match");
 if(trial.device==="mobile-landscape")assert.ok(trial.fullMs<ref.fullMs*.97,"mobile full load must improve by at least 3%");else assert.ok(trial.fullMs<ref.fullMs*1.10,"unchanged desktop path must not materially regress");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
fs.rmSync('_site/world159-qa-mobile.js.gz',{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world185-protected.json','utf8')))){assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash,'Stage184 desktop asset changed: '+name)}
console.log('Stage184 desktop game and partitions unchanged byte for byte.');
console.log('STAGE185C_RELEASE_QA_PASSED');
""")
print('Stage185C release candidate applied; deploy only after actual movement verification')
