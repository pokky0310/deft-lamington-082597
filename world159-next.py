from pathlib import Path
import gzip
BASE_RUN=49027244429
LABEL="WORLD159 Stage168 — garage-first startup and exact topology/mask reuse"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)
assert 'world163Shore' in src
# Separate initial playable garage from the complete world, while leaving
# the original placement and finalization pipelines intact.
start='requestAnimationFrame(async()=>{if(!P.state.failed){try{performance.mark("world118:finalization-start")'
end='setTimeout(()=>window.world120Residence?.startCoastalStreaming159(),2500))}})'
assert src.count(start)==src.count(end)==1
a=src.index(start); b=src.index(end,a)+len(end)
callback=src[a+len('requestAnimationFrame(async()=>{'):b-2]
assert callback.startswith('if(!P.state.failed)') and callback.endswith('}')
callback=once(callback,'performance.mark("world118:interactive"),Ej(),Dz=!0','world166Full=!0,performance.mark("world166:full-world"),window.world166Early||performance.mark("world118:interactive"),Ej(),Dz=!0')
callback=once(callback,'window.world120Residence.spawn145()&&(qt.started=!0)','(window.world166Early||window.world120Residence.spawn145())&&(qt.started=!0)')
src=src[:a]+'requestAnimationFrame(()=>world166Finalize(P,D))'+src[b:]
src=once(src,'function Oo(P){','let world166Full=false;window.world166Early=false;async function world166Finalize(P,D){'+callback+'}function Oo(P){')
# B1 is already modeled independently of the south-coast terrain relocation.
src=once(src,'spawn145:function(){return!(!s.loaded||!window.world143Done||','spawn145:function(){return!(!s.loaded||(!window.world143Done&&!window.world166Early)||')
src=once(src,'liftTick145:function(D){if(!s.loaded||!window.world143Done||','liftTick145:function(D){if(!s.loaded||(!window.world143Done&&!window.world166Early)||')
# Carry the real walking actor and camera with the residence's existing relocation.
src=once(src,'moveSouth143(){P.position.set(-925,36,310),P.rotation.set(-Math.PI/2,0,0),P.updateMatrixWorld(!0),b.forEach(A=>A.world=Q(...A.pos))}', '''moveSouth143(){const early=window.world166Early&&!world166Full&&PB.state==="walk",before=OA();P.position.set(-925,36,310),P.rotation.set(-Math.PI/2,0,0),P.updateMatrixWorld(!0),b.forEach(A=>A.world=Q(...A.pos));if(early){const shift=OA().sub(before),actor=PB.actor();if(actor)PB.carryLift82(actor.position.clone().add(shift).add(new A.Vector3(0,-1.01,0)));Az.position.add(shift);a.position.add(shift);a.updateMatrixWorld(true)}}''')
# Do not permit outside actions during background placement.
src=once(src,'walkBlocked83:xA,','walkBlocked83:function(from,to){if(window.world166Early&&!world166Full){const o=OA(),dx=to.x-o.x,dz=to.z-o.z;if(Math.abs(dx)>13.8||dz< -6||dz>39||Math.abs(to.y-o.y)>2.2)return !0}return xA(from,to)},')
src=once(src,'if(Dz&&!v&&window.world120Residence.liftTick145(w))return;','''if(Dz&&!v&&window.world120Residence.liftTick145(w)){if(window.world166Early&&!world166Full&&!window.boot47.state.garageReady&&n.info.render.calls>0&&!n.getContext().isContextLost()){performance.mark("world118:interactive");window.boot47.openGarage()}return;}''')
# Early spawn waits for the real residence, player and car, but not the city.
anchor='if(2===v&&P.state.car&&"ready"===qe.status&&"ready"===rs.status&&"ready"===hs.status&&window.world143Done&&Bc&&!PQ)'
early='''if(!window.world166Early&&!PQ&&P.state.car&&Bc&&window.world120Residence.audit().loaded){window.world120Residence.moveSouth143();window.world166Early=true;Dz=true;if(!window.world120Residence.spawn145()||PB.state!=="walk"){window.world166Early=false;Dz=false}else{performance.mark("world166:garage-spawn");qt.started=true}}'''
src=once(src,anchor,early+anchor)
# The garage render branch returns early, so complete the original finalizer
# explicitly once the full map's shader preparation is complete.
src=once(src,'P.state.compiled=!0,P.state.lastProgress=performance.now())','P.state.compiled=!0,P.state.lastProgress=performance.now(),window.world166Early&&!DQ&&(DQ=!0,requestAnimationFrame(()=>world166Finalize(P,n.getContext()))))')

# During the limited B1 phase, draw only the roots that can be visible inside
# the real garage. The renderer uses the same objects, materials, lights and
# camera. Restore the original scene roots synchronously after every frame.
helper167="""
const world167Held=new Set();
let world167LastFrame=-Infinity,world167Activity=0;
const world167Stats={skippedIdleFrames:0,garageFrames:0,isolatedFrames:0,isolatedRoots:0};
function world167Active(){return world167Held.size>0||performance.now()<world167Activity;}
for(const name of ["keydown","keyup","pointerdown","pointerup","pointercancel","pointermove","touchstart","touchend","touchcancel","touchmove","wheel"]){
 addEventListener(name,event=>{
  if(!window.world166Early||world166Full)return;
  world167Activity=performance.now()+450;
  if(name==="keydown")world167Held.add("key:"+event.code);
  if(name==="keyup")world167Held.delete("key:"+event.code);
  if(name==="pointerdown")world167Held.add("pointer:"+event.pointerId);
  if(name==="pointerup"||name==="pointercancel")world167Held.delete("pointer:"+event.pointerId);
 },{capture:true,passive:true});
}
addEventListener("blur",()=>world167Held.clear());
function world167GarageRender(scene,camera,garageRoot,houseRoot,actor,car){
 if(!window.world166Early||world166Full||!camera.userData.closedGarage130){n.render(scene,camera);return;}
 const prior=scene.children,keep=new Set([garageRoot,houseRoot,actor,car].map(eQ).filter(Boolean));
 const selected=prior.filter(child=>keep.has(child)||child.isLight);
 scene.children=selected;
 world167Stats.isolatedFrames++;world167Stats.isolatedRoots=selected.length;
 try{n.render(scene,camera)}finally{
  for(const child of scene.children)if(!prior.includes(child))prior.push(child);
  scene.children=prior;
 }
}
"""
src=once(src,'let world166Full=false;window.world166Early=false;','let world166Full=false;window.world166Early=false;'+helper167)
# Skip redundant update/render while the player is idle; input immediately
# restores the normal frame loop. The first frame is never delayed.
src=once(src,'if(v||requestAnimationFrame(Oo),tj||!v&&bo)return;if(!v&&Pc.active)',"""if(v||requestAnimationFrame(Oo),tj||!v&&bo)return;
if(!v&&window.world166Early&&!world166Full&&window.boot47.state.garageReady){
 const now=performance.now();
 if(!world167Active()&&now-world167LastFrame<2200){world167Stats.skippedIdleFrames++;return}
 world167LastFrame=now;
}
if(!v&&Pc.active)""")
src=once(src,'if(Dz&&!v&&window.world120Residence.liftTick145(w)){','if(Dz&&!v&&window.world120Residence.liftTick145(w)){world167LastFrame=performance.now();if(window.world166Early&&!world166Full)world167Stats.garageFrames++;')
src=once(src,'a.updateProjectionMatrix(),XD(),so(g),hI(g),function(A,D,v,g){','a.updateProjectionMatrix(),XD(),(!window.world166Early||world166Full)&&so(g),hI(g),function(A,D,v,g){')
src=once(src,'try{n.render(c,a)}finally{a.userData.indoorRange129=w,a.userData.closedGarage130=z}','try{world167GarageRender(c,a,A,P,D,Az)}finally{a.userData.indoorRange129=w,a.userData.closedGarage130=z}')
# Start the same compressed residence asset on desktop as well as mobile.
html=once(html,'(()=>{if(matchMedia("(hover:none) and (pointer:coarse)").matches||navigator.maxTouchPoints>0){const l=document.createElement("link");l.rel="preload";l.as="fetch";l.crossOrigin="anonymous";l.href=new URL("assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz",document.baseURI).href;document.head.append(l);}})();',"""(()=>{const mobile=matchMedia("(hover:none) and (pointer:coarse)").matches||navigator.maxTouchPoints>0;const l=document.createElement("link");l.rel="preload";l.as="fetch";l.crossOrigin="anonymous";l.href=new URL(mobile?"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz":"assets/CLIFF_HOUSE_V84_WORLD.glb.gz",document.baseURI).href;document.head.append(l);})();""")
# UI continues to report full-world progress internally, only hiding the startup
# overlay after a real frame. Keyboard movement is permitted during the early phase.
html=once(html,'window.boot47={state,progress,fail,finish(){','''window.boot47={state,progress,fail,openGarage(){if(state.failed||state.garageReady)return;state.garageReady=true;overlay.classList.add('hidden');document.dispatchEvent(new Event('world118:ready'));},finish(){''')
html=once(html,"if(!state.done&&['KeyF','KeyT','KeyM','KeyR','KeyC','KeyH','Space','KeyW','KeyA','KeyS','KeyD','KeyE','KeyQ','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code))","if(!state.done&&['KeyF','KeyT','KeyM','KeyR','KeyC','KeyH','Space','KeyW','KeyA','KeyS','KeyD','KeyE','KeyQ','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)&&!(state.garageReady&&['Space','KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)))")
# Prevent UI commands to leave the fully isolated garage before city readiness.
html=once(html,"retry.onclick=()=>location.reload();","""retry.onclick=()=>location.reload();
 const gate=e=>{if(state.garageReady&&!state.done){const b=e.target.closest?.('button,select,input');if(b&&!/walk|jump|stance|crouch|run|sprint|joystick|human|historyPlay118/i.test(b.id||'')&&!b.closest('#mobile,#mKeys')){e.preventDefault();e.stopImmediatePropagation();}}};
 document.addEventListener('click',gate,true);""")
# Exact startup computation reductions: cache immutable road topology, replace
# repeated axis projections with the same extrema, and index static masks.
src=once(src,'const Ke=(()=>{','''let world168RoadCache=null,world168MaskCache=null;
const world168Stats={roadBuilds:0,roadHits:0,maskQueries:0,maskBuilds:0,lakeSurveyReused:0};
function world168Blocks(geometry,roads){
 const key=JSON.stringify(roads);
 if(world168RoadCache?.key===key){world168Stats.roadHits++;return structuredClone(world168RoadCache.value)}
 const result=geometry.blocks(roads);world168RoadCache={key,value:structuredClone(result)};world168Stats.roadBuilds++;return result;
}
function world168MaskIndex(){
 if(world168MaskCache?.source===xe)return world168MaskCache;
 const build=(width,height,test)=>{
  const stride=width+1,grid=new Uint32Array(stride*(height+1));
  for(let y=0;y<height;y++){let row=0;for(let x=0;x<width;x++){row+=test(x,y)?1:0;grid[(y+1)*stride+x+1]=grid[y*stride+x+1]+row;}}
  return {width,height,stride,grid};
 };
 const fine=build(1374,1041,(x,y)=>xe[4*(y*1374+x)+3]>=90);
 const coarse=build(344,261,(x,y)=>{const i=y*344+x;return !!(PT[i>>3]&(128>>(i&7)))});
 world168Stats.maskBuilds++;
 return world168MaskCache={source:xe,fine,coarse};
}
function world168MaskRect(mask,x0,x1,y0,y1){
 x0=Math.max(0,x0);y0=Math.max(0,y0);
 x1=Math.min(mask.width-1,x1);y1=Math.min(mask.height-1,y1);
 if(x0>x1||y0>y1)return false;
 const {grid,stride}=mask;
 return grid[(y1+1)*stride+x1+1]-grid[y0*stride+x1+1]-grid[(y1+1)*stride+x0]+grid[y0*stride+x0]>0;
}
function world168WaterInBounds(b){
 // Iterate the identical original sample axes; rounded indices are consecutive
 // for the fine mask and nondecreasing with no gaps for the coarse mask.
 let x=b.minX,z=b.minZ,xLast=x,zLast=z;
 for(let t=x;t<=b.maxX+1;t+=1)xLast=t;
 for(let t=z;t<=b.maxZ+1;t+=1)zLast=t;
 const m=world168MaskIndex();world168Stats.maskQueries++;
 return world168MaskRect(m.fine,Math.round(x+687),Math.round(xLast+687),Math.round(z+520.5),Math.round(zLast+520.5))
 ||world168MaskRect(m.coarse,Math.round((x+687)/4),Math.round((xLast+687)/4),Math.round((z+520.5)/4),Math.round((zLast+520.5)/4));
}
const Ke=(()=>{''')
src=once(src,'r=P.blocks(lP)','r=world168Blocks(P,lP)')
src=once(src,'const A=D.blocks(lP).faces','const A=world168Blocks(D,lP).faces')
src=once(src,'const x=P.blocks(lP);','const x=world168Blocks(P,lP);')
src=once(src,'for(let P=A.minZ;P<=A.maxZ+1;P+=1)for(let D=A.minX;D<=A.maxX+1;D+=1){const A=Math.round(D+687),v=Math.round(P+520.5);if(DT(D,P))return!0;if(A>=0&&A<1374&&v>=0&&v<1041&&xe[4*(1374*v+A)+3]>=90)return!0}','if(world168WaterInBounds(A))return!0;')
src=once(src,'const M=1374,Y=1041,b=new Uint32Array(1432750);for(let A=0;A<Y;A++){let P=0;for(let D=0;D<M;D++)P+=xe[4*(A*M+D)+3]>=90?1:0,b[1375*(A+1)+D+1]=b[1375*A+D+1]+P}','const M=1374,Y=1041,b=world168MaskIndex().fine.grid;')
src=once(src,'v=A=>({minX:Math.min(...A.map(A=>A[0])),maxX:Math.max(...A.map(A=>A[0])),minZ:Math.min(...A.map(A=>A[1])),maxZ:Math.max(...A.map(A=>A[1]))})','v=A=>{let minX=Infinity,maxX=-Infinity,minZ=Infinity,maxZ=-Infinity;for(const p of A){minX=Math.min(minX,p[0]);maxX=Math.max(maxX,p[0]);minZ=Math.min(minZ,p[1]);maxZ=Math.max(maxZ,p[1])}return{minX,maxX,minZ,maxZ}}')
src=once(src,'o=P.map(A=>A[0]*T+A[1]*j),e=D.map(A=>A[0]*T+A[1]*j);if(Math.max(...o)<=Math.min(...e)+A||Math.max(...e)<=Math.min(...o)+A)return!1','unused=0;let loP=Infinity,hiP=-Infinity,loD=Infinity,hiD=-Infinity;for(const p of P){const q=p[0]*T+p[1]*j;loP=Math.min(loP,q);hiP=Math.max(hiP,q)}for(const p of D){const q=p[0]*T+p[1]*j;loD=Math.min(loD,q);hiD=Math.max(hiD,q)}if(hiP<=loD+A||hiD<=loP+A)return!1')
# No scene mutation occurs between these two precise lake surveys.
src=once(src,'gQ.status="checking airport-side lake";const D=Ke,v=function(){const A=BQ(),P=Ke,D=[];','gQ.status="checking airport-side lake";const lakeSurvey168=BQ(),D=Ke,v=function(){const A=lakeSurvey168,P=Ke,D=[];')
src=once(src,'maxZ:w.maxZ+z},e=BQ(),s=e.grid.query(o)','maxZ:w.maxZ+z},e=lakeSurvey168,s=e.grid.query(o)')
src=once(src,'s=e.grid.query(o),Q=s.filter(A=>g.some(P=>nQ(P,A.poly)));','s=e.grid.query(o),Q=s.filter(A=>g.some(P=>nQ(P,A.poly)));world168Stats.lakeSurveyReused++;')
# Early actual garage frames have already warmed that view: keep the outdoor
# exit shader warmup, but omit the duplicate one-pixel garage draw.
src=once(src,'n.setScissorTest(!0),YA(-5.976),LA(-5.976),GA(!0),BA.phase="ascending"','n.setScissorTest(!0),YA(-5.976),LA(-5.976),!window.world166Early&&GA(!0),BA.phase="ascending"')
# Native browser base64 decode is byte-for-byte identical to the old loop.
html=once(html,'function decode(s){let b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a}','function decode(s){if(typeof Uint8Array.fromBase64==="function")return Uint8Array.fromBase64(s);let b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a}')
# Preload the actual selected quality, not an unused full-resolution house.
html=once(html,'l.href=new URL(mobile?"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz":"assets/CLIFF_HOUSE_V84_WORLD.glb.gz",document.baseURI).href;document.head.append(l);','''let quality="low";try{quality=localStorage.getItem("world159_graphics_choice_v127")||"low"}catch{}l.href=new URL(mobile||["low","mobile"].includes(quality)?"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz":"assets/CLIFF_HOUSE_V84_WORLD.glb.gz",document.baseURI).href;document.head.append(l);
const human=document.createElement("link");human.rel="preload";human.as="fetch";human.crossOrigin="anonymous";human.href="human_male.json.gz";document.head.append(human);''')

# Public release of the exact Stage168 candidate requested by the user.
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
# QA-only copies contain the same production code plus a diagnostics hook.
hook='''
function world168Signature(){const data=[qe.counts,qe.lots,rs.industrialCounts,rs.urbanCounts,rs.homes,rs.placements,hs.towerCounts,hs.placements,gQ.bodyCounts,gQ.replaced,iQ.industry.placed,gQ.lake?.terrainChunks,gQ.lake?.changedVertexOccurrences,gQ.lake?.cutTriangleCandidates,hs.trees?.counts,window.world163Shore?.cells];const text=JSON.stringify(data);let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return{hash:(hash>>>0).toString(16),bytes:text.length,overlaps:[qe.overlaps.length,rs.overlaps.length,hs.overlaps.length,gQ.overlaps.length]}}
window.world166QA=()=>({ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});
'''
for variant,code,doc in [('baseline',base,basehtml),('qa',src,html)]:
    name='world159-'+variant
    out=code+'\n'+hook
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const rows=[];
async function run(mobile,candidate){
 const device=mobile?'mobile':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?390:1000,height:mobile?844:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
  const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);
  assert.equal(start.failed,false);assert.equal(start.contextLost,false);assert.equal(start.human,'walk');assert.ok(start.gameMs>0);if(candidate){assert.equal(start.garage,true);assert.deepEqual(start.house,[-925,36,310]);}
  console.log('WORLD159 Stage168 garage',JSON.stringify({device,variant,...start,assets:undefined}));
  const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
  if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
  await q.shot('01_playable');
  const prior=await q.call();
  const moved=await q.withKey('KeyS',()=>q.wait(s=>s.actor&&s.house&&Math.hypot(...s.actor.map((x,i)=>(x-s.house[i])-(prior.actor[i]-prior.house[i])))>.12,'actual garage walking displacement',60000));
  await q.shot('02_walked');
  const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
  assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');assert.equal(full.phase,'basement');
  await q.shot('03_full_world');if(candidate)assert.ok(!moved.ready,'real early movement must precede completion');
  console.log('WORLD159 Stage168 full',JSON.stringify({device,variant,...full,assets:undefined,movedBeforeFull:!moved.ready}));
  rows.push({device,variant,start,full,movedBeforeFull:!moved.ready});
  fs.writeFileSync('qa-results/garage-timings.json',JSON.stringify(rows,null,2));
 });
}
await run(false,true);await run(false,false);await run(true,true);await run(true,false);
for(const device of ['desktop','mobile']){const a=rows.find(r=>r.device===device&&r.variant==='baseline'),b=rows.find(r=>r.device===device&&r.variant==='candidate');console.log('WORLD159 Stage168 geometry comparison',JSON.stringify({device,original:a.full.signature,optimized:b.full.signature}));assert.deepEqual(b.full.signature,a.full.signature,'exact placement signature changed');}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE168_RELEASE_QA_PASSED');
""")
print('Stage168 release candidate applied; will publish only after real browser QA')
