from pathlib import Path
import gzip,json,hashlib,base64
BASE_RUN=51460012654
LABEL="WORLD159 Stage210 — diagnostic-only rendering and simulation bottleneck isolation"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:140],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()


# QA-only hooks. Real player and real camera, deterministic safe start and
# a collision-checked walk. No test teleportation in the published modules.
house=r"""
window.world197TurnQA=()=>{sT+=Math.PI/2;PB.camera(1);return true};
window.world191HouseQA=(floor,progress=0)=>{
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
    QP(false);window.world159WalkView75=0;PB.spawnWalk(Q(...route.from.map((v,i)=>v+(route.to[i]-v)*progress)),0);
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



# Do NOT patch or write the original public game files. Diagnostics exist only
# in the temporary local browser QA copies, and the release is intentionally blocked.
assert "world207Stats" in basemobile
diagnostics=r"""
const world210={active:false,mode:'full',want:12,warmup:3,frames:[],prior:0,savedRatio:null,seen:0};
const world210Materials=new Map;
const world210Outside=new Set(['World29_GroupedCompactMountains','WORLD136 layered coastal woodland','WORLD134 coastal groves and paving','WORLD118 city distance geometry','World08_RoadInfrastructure','World32_DetailedColoredHousing','WORLD58 Expansion','WORLD136 shrub transition','Volcanic guidance']);
const world210Render=n.render.bind(n),world210Draw=n.renderBufferDirect.bind(n);
const world210Shadow=n.shadowMap?.enabled??null;
let world210Info=null;
function world210Restore(){
 if(world210.savedRatio!==null){n.setPixelRatio(world210.savedRatio);world210.savedRatio=null}
 world210.active=false;
}
window.world210Diag=(mode,frames=12)=>{
 if(mode===undefined)return {active:world210.active,mode:world210.mode,frames:world210.frames.slice(),seen:world210.seen,shadowDefault:world210Shadow,gl:world210Info};
 world210Restore();
 if(!['full','noShadow','flat','lowRes','noOutdoor','noHouse','noDraw','noScene'].includes(mode))throw Error('Unknown diagnostic mode: '+mode);
 const gl=n.getContext(),dbg=gl.getExtension('WEBGL_debug_renderer_info');
 world210Info={renderer:dbg?gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL):gl.getParameter(gl.RENDERER),vendor:dbg?gl.getParameter(dbg.UNMASKED_VENDOR_WEBGL):gl.getParameter(gl.VENDOR),timerQuery:!!gl.getExtension('EXT_disjoint_timer_query_webgl2')};
 Object.assign(world210,{active:true,mode,want:frames,warmup:3,frames:[],prior:0,seen:0});
 if(mode==='lowRes'){world210.savedRatio=n.getPixelRatio();n.setPixelRatio(Math.max(.25,world210.savedRatio*.65))}
 return {active:true,mode}
};
n.renderBufferDirect=function(camera,scene,geometry,material,object,group){
 if(world210.active&&scene===c&&camera===a){
  if(world210.mode==='noDraw')return;
  if(world210.mode==='flat'&&object.isMesh&&material&&!material.transparent&&!material.alphaTest&&!material.wireframe&&!material.alphaHash){
   const vertexColors=!!geometry.attributes.color&&!!material.vertexColors,key=[material.side,vertexColors,material.depthTest,material.depthWrite,material.colorWrite,material.depthFunc].join('/');
   let m=world210Materials.get(key);
   if(!m){m=new A.MeshBasicMaterial({color:0xffffff,side:material.side,vertexColors,depthTest:material.depthTest,depthWrite:material.depthWrite,colorWrite:material.colorWrite,depthFunc:material.depthFunc});world210Materials.set(key,m)}
   material=m
  }
 }
 return world210Draw(camera,scene,geometry,material,object,group)
};
n.render=function(scene,camera){
 if(!world210.active||scene!==c||camera!==a)return world210Render(scene,camera);
 const mode=world210.mode,now=performance.now(),gap=world210.prior?now-world210.prior:null,hidden=[],shadow=n.shadowMap?.enabled;
 world210.prior=now;world210.seen++;
 if(mode==='noShadow'&&n.shadowMap)n.shadowMap.enabled=false;
 if(mode==='noOutdoor'||mode==='noHouse')for(const o of scene.children){
  const match=mode==='noOutdoor'?world210Outside.has(o.name):o.name==='CLIFF RESIDENCE V84 / WORLD120';
  if(o.visible&&match){hidden.push(o);o.visible=false}
 }
 try{
  if(mode!=='noScene')return world210Render(scene,camera)
 }finally{
  if(n.shadowMap&&shadow!==undefined)n.shadowMap.enabled=shadow;
  for(const o of hidden)o.visible=true;
  if(world210.seen>world210.warmup&&gap!==null)world210.frames.push({gap,cpu:performance.now()-now,calls:mode==='noScene'?0:n.info.render.calls,triangles:mode==='noScene'?0:n.info.render.triangles,ratio:n.getPixelRatio(),w:n.domElement.width,h:n.domElement.height});
  if(world210.frames.length>=world210.want)world210Restore()
 }
}
"""
desk=attachhouse(base);mob=attachhouse(basemobile)
name='world159-qa'
(site/(name+'.js')).write_text(desk+'\n'+hook+'\n'+diagnostics)
(site/(name+'.js.gz')).write_bytes(gzip.compress((desk+'\n'+hook+'\n'+diagnostics).encode(),compresslevel=6,mtime=0))
(site/(name+'-mobile.js.gz')).write_bytes(gzip.compress((mob+'\n'+hook+'\n'+diagnostics).encode(),compresslevel=6,mtime=0))
(site/(name+'.html')).write_text(html.replace('world159-game-mobile.js.gz',name+'-mobile.js.gz').replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import assert from 'node:assert/strict';
const pct=(a,p)=>[...a].sort((x,y)=>x-y)[Math.max(0,Math.ceil(a.length*p)-1)];
const avg=a=>a.reduce((x,y)=>x+y,0)/a.length;
const rows=[];
await withGame({hook:'world166QA',page:'world159-qa.html',mobile:true,width:844,height:390,output:'qa-results/diagnostic',bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'boot',180000);assert.equal(start.failed,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play)await q.tap(...play);
 const full=await q.wait(s=>s.ready||s.failed,'whole world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.signature.hash,'dc1aeeb6');
 for(const key of ['world200Stats','world203Stats','world204Stats']){
  const stop=Date.now()+90000;while(!(await q.evaluate('window.'+key+'.ready'))&&Date.now()<stop)await new Promise(r=>setTimeout(r,250));assert.ok(await q.evaluate('window.'+key+'.ready'),key+' not ready');
 }
 for(const floor of [0,4]){
  const spawn=await q.evaluate('window.world191HouseQA('+floor+',0.75)');assert.equal(spawn.active,true);assert.ok(Math.abs(spawn.foot[2]-floor)<.65);
  await q.frames((await q.call('state')).frame,8,90000);
  await q.shot('floor_'+floor+'_full_before');
  for(const mode of ['full','noShadow','flat','lowRes','noOutdoor','noHouse','noDraw','noScene','full']){
   await q.evaluate('window.world210Diag('+JSON.stringify(mode)+',12)');
   const until=Date.now()+120000;let result;
   do{await new Promise(r=>setTimeout(r,400));result=await q.evaluate('window.world210Diag()')}while(result.active&&Date.now()<until);
   assert.equal(result.active,false,mode+' timed out');assert.equal(result.frames.length,12,mode+' missing frames');
   const f=result.frames,row={floor,mode,fps:1000/avg(f.map(x=>x.gap)),p50:pct(f.map(x=>x.gap),.5),p95:pct(f.map(x=>x.gap),.95),renderCPU:pct(f.map(x=>x.cpu),.5),calls:avg(f.map(x=>x.calls)),triangles:avg(f.map(x=>x.triangles)),ratios:[...new Set(f.map(x=>x.ratio))],buffers:[...new Set(f.map(x=>x.w+'x'+x.h))],shadowDefault:result.shadowDefault,gl:result.gl};
   rows.push(row);fs.writeFileSync('qa-results/diagnostic210.json',JSON.stringify(rows,null,2));console.log("WORLD210 DIAG",JSON.stringify(row));
  }
  await q.frames((await q.call('state')).frame,6,90000);await q.shot('floor_'+floor+'_full_after');
  const before=await q.evaluate('window.world191HouseQA('+floor+',0)');await q.call('perf-start');
  await q.withKey('KeyW',()=>q.wait(s=>s.perf?.gaps?.length>=12,'moving frame check',120000));const measured=await q.call('perf-stop'),after=await q.evaluate('window.world191HouseQA()');
  assert.ok(Math.hypot(...after.foot.map((x,i)=>x-before.foot[i]))>.1);assert.equal(measured.contextLost,false);
  console.log("WORLD210 WALK",JSON.stringify({floor,fps:1000/avg(measured.perf.gaps),gaps:measured.perf.gaps.length,movement:Math.hypot(...after.foot.map((x,i)=>x-before.foot[i]))}));
 }
});
console.log('WORLD210_DIAGNOSTIC_COMPLETE_NO_DEPLOY');
// Intentionally fail the publication gate: all changes in this Stage are
// instrumented diagnostic copies, not a release candidate.
throw Error('Diagnostic only: retain the verified Stage207 public page');
""")
print("Stage210 — isolated diagnostics; no public-game changes")
