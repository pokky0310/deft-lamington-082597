from pathlib import Path
import gzip,json,hashlib,base64
BASE_RUN=50570148799
LABEL="WORLD159 Stage201 — parallel native vehicle stream and off-thread exact avatar preparation"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()
assert "world200Stats" in basemobile
# Move the exact vehicle bytes out of the mobile JS parser. No format conversion.
needle='world189CarBytes("'
start=basemobile.index(needle)+len(needle)
end=basemobile.index('");Xz.parse',start)
car=base64.b64decode(basemobile[start:end],validate=True)
assert car[:4]==b'glTF' and len(car)==int.from_bytes(car[8:12],'little')
assert len(car)==11778688
car_name="assets/world187-primary.glb"
packed_name="assets/world187-primary-packed.glb.gz"
(site/car_name).write_bytes(car)
(site/packed_name).write_bytes(gzip.compress(car,compresslevel=6,mtime=0))
# Do not await the vehicle at module scope: city generation and GLTF parsing overlap.
mobile=basemobile[:start-len(needle)]+'''await world201Vehicle()'''+basemobile[end+2:]
mobile=once(mobile,'Xz=new T;try{const D=await world201Vehicle();Xz.parse(D.buffer,','Xz=new T;void(async()=>{try{const D=await world201Vehicle();Xz.parse(D.buffer,')
mobile=once(mobile,'},Zz)}catch(A){Zz(A)}function qz','},Zz)}catch(A){Zz(A)}})();function qz')
mobile=once(mobile,'function world189CarBytes(encoded){','''async function world201Vehicle(){
 const started=performance.now();
 let buf=await window.world201CarPromise;
 window.world201CarPromise=null;
 if(!buf){const r=await fetch("assets/world187-primary.glb?v=201",{cache:"force-cache"});if(!r.ok)throw Error("Vehicle binary unavailable");buf=await r.arrayBuffer()}
 if(buf.byteLength!==11778688||new DataView(buf).getUint32(0,true)!==0x46546c67||new DataView(buf).getUint32(8,true)!==buf.byteLength)throw Error("Invalid exact vehicle GLB");
 world189Stats.carBytes=buf.byteLength;world189Stats.carDecodeMs=performance.now()-started;
 performance.mark("world201:vehicle-binary-ready");
 return new Uint8Array(buf);
}
function world189CarBytes(encoded){''')
# Bounded batching of queued initialization continuations; keep late-play yield semantics.
mobile=once(mobile,'''world175Channel.port1.onmessage=()=>{const task=world175Jobs.shift();if(task)task()};
const world177Post=fn=>{world175Jobs.push(fn);world175Channel.port2.postMessage(0)};''','''let world201Scheduled=false;
function world201Schedule(){if(!world201Scheduled&&world175Jobs.length){world201Scheduled=true;world175Channel.port2.postMessage(0)}}
world175Channel.port1.onmessage=()=>{world201Scheduled=false;const start=performance.now(),limit=window.boot47.state.done?1:8;try{for(let i=0;i<limit&&world175Jobs.length&&performance.now()-start<7;i++){world175Jobs.shift()()}}finally{world201Schedule()}};
const world177Post=fn=>{world175Jobs.push(fn);world201Schedule()};''')
# Run the avatar's original decoding algorithm inside a dedicated worker, transferring
# exact Float32Array backing stores to the existing player, not simplified animations.
html=once(html,"world159-game-mobile.js.gz?v=200","world159-game-mobile.js.gz?v=201")
early=r'''
 if(mobile){
  const stats201=window.world201Stats={carStarted:performance.now(),carMs:null,carBytes:0,workerMs:null,frames:0,avatarUsed:false,workerFallback:false};
  window.world201CarPromise=(async()=>{try{
   const response=await fetch(new URL("assets/world187-primary-packed.glb.gz?v=201",document.baseURI),{cache:"force-cache",priority:"high"});
   if(!response.ok)throw Error("Vehicle HTTP "+response.status);
   const buf=await new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
   if(buf.byteLength!==11778688||new DataView(buf).getUint32(0,true)!==0x46546c67)throw Error("Vehicle GLB header");
   stats201.carMs=performance.now()-stats201.carStarted;stats201.carBytes=buf.byteLength;return buf
  }catch(e){console.warn("Exact vehicle stream fallback",e);return null}})();
  if(typeof Worker==="function"){
   const workerSource=`self.onmessage=async({data:url})=>{try{
    const r=await fetch(url,{cache:"force-cache"});if(!r.ok)throw Error("Avatar HTTP "+r.status);
    const packed=await r.arrayBuffer();
    const raw=packed.byteLength&&new Uint8Array(packed)[0]===123?new TextDecoder().decode(packed):await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
    const m=JSON.parse(raw),transfers=[];
    function decode(s){if(typeof Uint8Array.fromBase64==="function")return Uint8Array.fromBase64(s);const b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a}
    for(const k in m.frames){m.frames[k]=new Float32Array(decode(m.frames[k]).buffer);transfers.push(m.frames[k].buffer)}
    m.uv=new Float32Array(decode(m.uv).buffer);transfers.push(m.uv.buffer);
    self.postMessage({ok:true,m},transfers)
   }catch(e){self.postMessage({ok:false,error:String(e)})}};`;
   try{
    const blob=URL.createObjectURL(new Blob([workerSource],{type:"text/javascript"})),worker=new Worker(blob);
    const started=performance.now();
    window.world201AvatarPromise=new Promise(resolve=>{
     let settled=false;let timer;
     const finish=(m)=>{if(settled)return;settled=true;clearTimeout(timer);worker.terminate();URL.revokeObjectURL(blob);stats201.workerMs=performance.now()-started;stats201.workerFallback=!m;stats201.frames=m?Object.keys(m.frames).length:0;resolve(m)};
     worker.onmessage=e=>finish(e.data.ok?e.data.m:null);worker.onerror=()=>finish(null);
     timer=setTimeout(()=>finish(null),30000);
     try{worker.postMessage(new URL("human_male.json.gz",document.baseURI).href)}catch(e){finish(null)}
    })
   }catch(e){stats201.workerFallback=true}
  }
 }
'''
html=once(html,' window.world189ModulePromise=(async()=>{',early+' window.world189ModulePromise=(async()=>{')
html=once(html,'document.head.append(human);})();','if(!window.world201AvatarPromise)document.head.append(human);})();')
old='''    let m;
    try{
      const response=await fetch('human_'+String(n).toLowerCase()+'.json.gz',{cache:'force-cache'});'''
new='''    let m;
    if(String(n).toLowerCase()==="male"&&window.world201AvatarPromise){
      m=await window.world201AvatarPromise;window.world201AvatarPromise=null;
      if(m){window.world201Stats.avatarUsed=true;performance.mark("world201:avatar-worker-ready");data[n]=m;return m}
    }
    try{
      const response=await fetch('human_'+String(n).toLowerCase()+'.json.gz',{cache:'force-cache'});'''
html=once(html,old,new)
desktop=base
mobile_gz=gzip.compress(mobile.encode(),compresslevel=6,mtime=0)
(site/"world159-game-mobile.js.gz").write_bytes(mobile_gz)
(site/"world159-preview.html").write_text(html)
assert gzip.decompress((site/packed_name).read_bytes())==car
print("Stage201 exact car SHA",hashlib.sha256(car).hexdigest(),"mobile code before/after",len(basemobile.encode()),len(mobile.encode()),"combined gzip",len(mobile_gz)+(site/packed_name).stat().st_size)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz",car_name,packed_name]}
Path("world191-protected.json").write_text(json.dumps(protected))
# QA-only hooks. Real player and real camera, deterministic safe start and
# a collision-checked walk. No test teleportation in the published modules.
house=r"""
window.world197TurnQA=()=>{sT+=Math.PI/2;PB.camera(1);return true};
window.world191HouseQA=(floor)=>{
  if(!Dz||!k||!s.loaded)return null;
  if(floor!==undefined){
    let route=null;
    const starts=floor===0?[[6.4,2.4],[10.42,1.7],[14,8],[6,10],[18,12],[26,11]]:[[9.1,2.2],[15.25,7.3],[26.6,3.5],[9,10],[18,12],[25,16]];
    outer:for(const [x,y] of starts){
      const z=k.height(x,y,floor);if(z===null||Math.abs(z-floor)>.35)continue;
      for(const [dx,dy] of [[0,1],[1,0],[0,-1],[-1,0]]){
        const a0=new A.Vector3(x,y,z);let last=a0,ok=true;
        for(let step=1;step<=16;step++){
          const xx=x+dx*step*.15,yy=y+dy*step*.15,h=k.height(xx,yy,z);
          if(h===null||Math.abs(h-z)>.25){ok=false;break}
          const next=new A.Vector3(xx,yy,h);if(k.blocked(last,next)){ok=false;break}last=next
        }
        if(ok){route={from:a0.toArray(),to:last.toArray()};break outer}
      }
    }
    if(!route)throw Error("No valid continuous walk found for floor "+floor);
    BA.phase="outside";WA.atHouse=true;WA.inPassenger=false;WA.view="walk";WA.walkFloor=Ac.height;
    QP(false);window.world159WalkView75=0;PB.spawnWalk(Q(...route.from),0);
    const d=Q(...route.to).sub(Q(...route.from));sT=Math.atan2(d.x,d.z)-jz;QT=.15;IT=3.15;QP(true);Ej();PB.camera(1);
    window.world191Route=route
  }
  const foot=PB.actor()?P.worldToLocal(PB.actor().position.clone()):null;if(foot)foot.z-=1.01;
  return {foot:foot?.toArray(),active:WA.atHouse&&"walk"===PB.state,phase:BA.phase,route:window.world191Route,render:QD.active,cap:QD.cap,surfaces:k.stats,lights:mv.active};
};
"""
def attachhouse(src):
    return once(src,"window.world120Residence={","(function(){"+house+"})(),window.world120Residence={")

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
    desk=attachhouse(desk);mob=attachhouse(mob)
    (site/(name+'.js')).write_text(desk+'\n'+hook)
    (site/(name+'.js.gz')).write_bytes(gzip.compress((desk+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'-mobile.js.gz')).write_bytes(gzip.compress((mob+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game-mobile.js.gz',name+'-mobile.js.gz').replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))

Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import {createHash} from 'node:crypto';import assert from 'node:assert/strict';import {inflateSync} from 'node:zlib';
// Standard-library PNG decoder for screenshots (8-bit non-interlaced RGB/RGBA).
function pixels(path){
 const b=fs.readFileSync(path);assert.equal(b.subarray(1,4).toString(),'PNG');
 let w,h,channels,parts=[];
 for(let p=8;p+12<=b.length;){const size=b.readUInt32BE(p),type=b.subarray(p+4,p+8).toString(),d=b.subarray(p+8,p+8+size);
 if(type==='IHDR'){w=d.readUInt32BE(0);h=d.readUInt32BE(4);assert.equal(d[8],8);assert.equal(d[12],0);channels=d[9]===2?3:d[9]===6?4:0;assert.ok(channels)}
 if(type==='IDAT')parts.push(d);p+=size+12}
 const raw=inflateSync(Buffer.concat(parts)),stride=w*channels,out=Buffer.alloc(h*stride);let p=0;
 function paeth(a,b,c){const x=a+b-c,pa=Math.abs(x-a),pb=Math.abs(x-b),pc=Math.abs(x-c);return pa<=pb&&pa<=pc?a:pb<=pc?b:c}
 for(let y=0;y<h;y++){const f=raw[p++];assert.ok(f<=4);for(let x=0;x<stride;x++){const i=y*stride+x,a=x>=channels?out[i-channels]:0,b=y?out[i-stride]:0,c=y&&x>=channels?out[i-stride-channels]:0;out[i]=(raw[p++]+(f===0?0:f===1?a:f===2?b:f===3?(a+b)>>1:paeth(a,b,c)))&255}}
 return {w,h,channels,out}
}
function visualAudit(){
 const results=[];
 for(const floor of [0,4])for(const shot of ['start','moving','side']){
  const name='floor_'+floor+'_'+shot+'.png',a=pixels('qa-results/mobile-baseline/'+name),b=pixels('qa-results/mobile-candidate/'+name);
  assert.equal(a.w,b.w);assert.equal(a.h,b.h);
  let sum=0,big=0;for(let i=0;i<a.w*a.h;i++){let max=0;for(let k=0;k<3;k++){const d=Math.abs(a.out[i*a.channels+k]-b.out[i*b.channels+k]);sum+=d;max=Math.max(max,d)}if(max>35)big++}
  results.push({name,mean:sum/(a.w*a.h*3),changed:big/(a.w*a.h)});
 }
 fs.writeFileSync('qa-results/visual201.json',JSON.stringify(results,null,2));console.log('WORLD201 VISUAL',JSON.stringify(results));
 assert.ok(results.every(v=>v.mean<=.65&&v.changed<=.003),'visual comparison changed too much');
}

const rows=[];
const pct=(arr,p)=>[...arr].sort((a,b)=>a-b)[Math.max(0,Math.ceil(arr.length*p)-1)];
async function run(candidate){
 const variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile:true,width:844,height:390,output:'qa-results/mobile-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'boot',180000);assert.equal(start.failed,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play)await q.tap(...play);
 const full=await q.wait(s=>s.ready||s.failed,'whole world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.signature.hash,'dc1aeeb6');
 const report={variant,loadMs:full.fullMs,signature:full.signature,marks:full.marks,boot:await q.evaluate("window.world189Boot"),startup:await q.evaluate("window.world201Stats??null"),rooms:[]};
 {const limit=Date.now()+90000;while(!(await q.evaluate("window.world200Stats.ready"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,500));report.meshlets=await q.evaluate("window.world200Stats");console.log("WORLD200 MESHLET INVENTORY",JSON.stringify(report.meshlets));assert.ok(report.meshlets.ready&&report.meshlets.prepared>0,"meshlet preparation failed")}
 for(const floor of [0,4]){
   const spawn=await q.evaluate("window.world191HouseQA("+floor+")");assert.equal(spawn.active,true,JSON.stringify(spawn));
   await q.frames((await q.call('state')).frame,5,90000);
   if(floor===4){const limit=Date.now()+60000;while(!(await q.evaluate("window.world197Stats.scans>0&&window.world197Stats.frames>0"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));console.log("WORLD200 SCOPE",JSON.stringify(await q.evaluate("window.world197Stats")));assert.ok(await q.evaluate("window.world197Stats.solids>0&&window.world197Stats.frames>0"),"occlusion index not ready")}
   const state=await q.evaluate("window.world191HouseQA()");assert.equal(state.active,true,JSON.stringify(state));assert.equal(state.render,true);assert.ok(Math.abs(state.foot[2]-floor)<.65,JSON.stringify(state));
   await q.frames((await q.call('state')).frame,6,90000);
   await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'actual residence render',90000);
   await q.shot('floor_'+floor+'_start');
   const before=await q.call('perf-start');
   const begin=await q.evaluate("window.world191HouseQA()");
   await q.withKey('KeyW',()=>q.wait(s=>s.perf?.gaps?.length>=20,'twenty moving frame gaps in residence',120000));
   const after=await q.call('perf-stop');
   const end=await q.evaluate("window.world191HouseQA()");
   assert.equal(end.active,true);assert.equal(after.contextLost,false);
   const movement=Math.hypot(...end.foot.map((v,i)=>v-begin.foot[i]));assert.ok(movement>.1,'no actual movement '+JSON.stringify({begin,end}));
   const gaps=after.perf.gaps,cpu=after.perf.cpu;
   const room={floor,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:pct(gaps,.5),p95:pct(gaps,.95),cpuP50:pct(cpu,.5),cpuP95:pct(cpu,.95),frames:gaps.length,movement,begin,end,ratio:after.ratio,calls:after.calls,triangles:after.triangles,profile:prof.profile};
   {room.occlusion=await q.evaluate('window.world197Stats');room.meshlets=await q.evaluate('window.world200Stats')}report.rooms.push(room);await q.frames((await q.call('state')).frame,4,90000);await q.shot('floor_'+floor+'_moving');console.log("WORLD191 ROOM",JSON.stringify(room));
   await q.evaluate("window.world197TurnQA()");await q.frames((await q.call('state')).frame,3,90000);await q.shot('floor_'+floor+'_side');
 }
 rows.push(report);fs.writeFileSync('qa-results/performance201.json',JSON.stringify(rows,null,2));
 });
}
await run(false);await run(true);
const [ref,test]=rows;
assert.deepEqual(test.signature,ref.signature);
visualAudit();
assert.ok(test.startup?.avatarUsed&&test.startup.carBytes===11778688,'parallel startup did not run');
assert.ok(test.loadMs<=ref.loadMs*.95,'no meaningful full-load improvement');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.ok(b.fps>=a.fps*.97,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.03,'frame spike regression floor '+a.floor)}
assert.equal(test.rooms[0].occlusion.frames,0,"1F occlusion should remain inactive");assert.ok(test.rooms[0].meshlets.draws>0&&test.rooms[0].meshlets.saved>0,"meshlets not used");assert.ok(test.rooms[1].occlusion.solids>0&&test.rooms[1].occlusion.rejected>0,"occlusion not used");
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world191-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE201_RELEASE_QA_PASSED');
""")
print("Stage201 candidate applied — native vehicle stream and parallel avatar decoding")
