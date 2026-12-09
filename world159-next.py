BASE_RUN = 0
LABEL = "WORLD159 Stage132: reuse spoiler linkage vectors without per-frame allocation"
QA = "visual"
from world159_batch import patch_many, qa_page, write_qa

patch_many([
    (
        'posts.push({post,slider,side});',
        'posts.push({post,slider,side,anchor:new THREE.Vector3(),tip:new THREE.Vector3(),toward:new THREE.Vector3(),sliderBase:new THREE.Vector3()});'
    ),
    (
        '    const anchor=new THREE.Vector3(x,.012,0);\n    const tip=new THREE.Vector3(x,tipY-.03,tipZ+.014);\n    makeBeamBetween(support.post,anchor,tip);\n    const toward=tip.clone().sub(anchor);\n    const sliderBase=anchor.clone().addScaledVector(toward,.43);\n    makeBeamBetween(support.slider,sliderBase,tip);',
        '    support.anchor.set(x,.012,0);\n    support.tip.set(x,tipY-.03,tipZ+.014);\n    makeBeamBetween(support.post,support.anchor,support.tip);\n    support.toward.subVectors(support.tip,support.anchor);\n    support.sliderBase.copy(support.anchor).addScaledVector(support.toward,.43);\n    makeBeamBetween(support.slider,support.sliderBase,support.tip);'
    )
])

qa_page('function animate(manual63){', """
window.spoiler132QA=(cmd='state')=>{
 if(cmd==='inspect')return [...document.querySelectorAll('button')].map((b,i)=>{const r=b.getBoundingClientRect(),s=getComputedStyle(b);return {i,text:b.innerText,aria:b.getAttribute('aria-label'),title:b.title,id:b.id,disabled:b.disabled,visible:!!(r.width&&r.height&&s.visibility!=='hidden'&&s.display!=='none'),x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2)}}).filter(b=>b.visible); if(cmd==='terminal'){document.querySelector('#apTerminalOpen159')?.click();return 'terminal-clicked';}
 if((cmd==='air'&&flight<.02||cmd==='land'&&flight>.98)&&!transition)document.querySelector('#transform')?.click();
 const supports=spoilerSets.reduce((n,s)=>n+s.posts.length,0);
 let cachedVectors=0,finite=true;
 for(const set of spoilerSets)for(const p of set.posts){
  for(const key of ['anchor','tip','toward','sliderBase']){
   const v=p[key];
   if(v?.isVector3)cachedVectors++;else finite=false;
   if(v&&!Number.isFinite(v.x+v.y+v.z))finite=false;
  }
  for(const mesh of [p.post,p.slider]){
   if(!Number.isFinite(mesh.position.x+mesh.position.y+mesh.position.z))finite=false;
  }
 }
 return {
  frame:renderer.info.render.frame,
  calls:renderer.info.render.calls,
  triangles:renderer.info.render.triangles,
  contextLost:renderer.getContext().isContextLost(),
  ready,flight,transition,spoilers:spoilerSets.length,supports,cachedVectors,finite
 };
};
""")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

await withGame({hook:'spoiler132QA',bootMs:420000,commandMs:240000,width:1000,height:650},async q=>{
 const initial=await q.wait(
  s=>s.ready&&s.spoilers>=1&&s.supports>=2&&s.cachedVectors===s.supports*4,
  'spoiler linkage buffer initialization',420000
 );
 assert.ok(initial.finite&&!initial.contextLost&&initial.calls>0&&initial.triangles>0);
 await q.frames(initial.frame,4,180000);
 await q.shot('stage132_land_spoiler');
 console.log('WORLD159_VISIBLE_BUTTONS',JSON.stringify(await q.call('inspect')));
 await q.call('terminal');
 await q.frames(initial.frame,2,180000);
 console.log('WORLD159_TERMINAL_BUTTONS',JSON.stringify(await q.call('inspect')));

 const triggerAir=await q.call('air');
 assert.ok(triggerAir&&triggerAir.transition,'Flight transformation did not start from QA hook');
 const airborne=await q.wait(s=>s.ready&&s.flight>.985&&!s.transition,'complete flight transformation',180000);
 await q.frames(airborne.frame,5,180000);
 const airState=await q.call();
 assert.equal(airState.cachedVectors,airState.supports*4);
 assert.ok(airState.finite&&!airState.contextLost&&airState.calls>0&&airState.triangles>0);
 await q.shot('stage132_air_spoiler');

 const triggerLand=await q.call('land');
 assert.ok(triggerLand&&triggerLand.transition,'Return-to-land transformation did not start from QA hook');
 const landed=await q.wait(s=>s.ready&&s.flight<.015&&!s.transition,'complete return to land mode',180000);
 await q.frames(landed.frame,4,180000);
 const landState=await q.call();
 assert.equal(landState.cachedVectors,landState.supports*4);
 assert.ok(landState.finite&&!landState.contextLost&&landState.calls>0&&landState.triangles>0);
 await q.shot('stage132_return_land_spoiler');
 console.log('WORLD159 Stage132 spoiler QA',JSON.stringify({initial,airState,landState}));
});
""")
