from pathlib import Path
import gzip
BASE_RUN=49027244429
LABEL="WORLD159 Stage166 — garage-first staged startup prototype"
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
early='''if(!window.world166Early&&!PQ&&P.state.car&&Bc&&window.world120Residence.audit().loaded&&"ready"===qe.status){window.world166Early=true;Dz=true;if(!window.world120Residence.spawn145()||PB.state!=="walk"){window.world166Early=false;Dz=false}else{performance.mark("world166:garage-spawn");qt.started=true}}'''
src=once(src,anchor,early+anchor)
# The garage render branch returns early, so complete the original finalizer
# explicitly once the full map's shader preparation is complete.
src=once(src,'P.state.compiled=!0,P.state.lastProgress=performance.now())','P.state.compiled=!0,P.state.lastProgress=performance.now(),window.world166Early&&!DQ&&(DQ=!0,requestAnimationFrame(()=>world166Finalize(P,n.getContext()))))')
# UI continues to report full-world progress internally, only hiding the startup
# overlay after a real frame. Keyboard movement is permitted during the early phase.
html=once(html,'window.boot47={state,progress,fail,finish(){','''window.boot47={state,progress,fail,openGarage(){if(state.failed||state.garageReady)return;state.garageReady=true;overlay.classList.add('hidden');document.dispatchEvent(new Event('world118:ready'));},finish(){''')
html=once(html,"if(!state.done&&['KeyF','KeyT','KeyM','KeyR','KeyC','KeyH','Space','KeyW','KeyA','KeyS','KeyD','KeyE','KeyQ','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code))","if(!state.done&&['KeyF','KeyT','KeyM','KeyR','KeyC','KeyH','Space','KeyW','KeyA','KeyS','KeyD','KeyE','KeyQ','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)&&!(state.garageReady&&['Space','KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.code)))")
# Prevent UI commands to leave the fully isolated garage before city readiness.
html=once(html,"retry.onclick=()=>location.reload();","""retry.onclick=()=>location.reload();
 const gate=e=>{if(state.garageReady&&!state.done){const b=e.target.closest?.('button,select,input');if(b&&!/walk|jump|stance|crouch|run|sprint|joystick|human/i.test(b.id||'')&&!b.closest('#mobile,#mKeys')){e.preventDefault();e.stopImmediatePropagation();}}};
 document.addEventListener('click',gate,true);""")
# QA versions only; stable public files remain unchanged.
hook='''
window.world166QA=()=>({ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??performance.getEntriesByName("world118:interactive")[0]?.startTime??null,marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});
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
  assert.equal(start.failed,false);assert.equal(start.contextLost,false);assert.equal(start.human,'walk');assert.ok(start.gameMs>0);
  console.log('WORLD159 Stage166 garage',JSON.stringify({device,variant,...start}));
  const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
  if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
  await q.shot('01_playable');
  const prior=await q.call();
  const moved=await q.withKey('KeyS',()=>q.wait(s=>s.actor&&s.house&&Math.hypot(...s.actor.map((x,i)=>(x-s.house[i])-(prior.actor[i]-prior.house[i])))>.12,'actual garage walking displacement',60000));
  await q.shot('02_walked');
  const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
  assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');assert.equal(full.phase,'basement');
  await q.shot('03_full_world');
  console.log('WORLD159 Stage166 full',JSON.stringify({device,variant,...full,movedBeforeFull:!moved.ready}));
  rows.push({device,variant,start,full,movedBeforeFull:!moved.ready});
  fs.writeFileSync('qa-results/garage-timings.json',JSON.stringify(rows,null,2));
 });
}
await run(false,true);await run(false,false);await run(true,true);await run(true,false);
throw Error('STAGE166_PROTOTYPE_ONLY_NO_PUBLICATION');
""")
print('Stage166 prototype applied; original public files retained')
