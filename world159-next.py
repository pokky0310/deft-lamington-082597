BASE_RUN = 0
LABEL = "WORLD159 Stage134: low-quality coastal vegetation triangle reduction and runtime audit"
QA = "visual"

from world159_batch import patch_many, qa_page, write_qa

patch_many([
    (
        "$('worldQuality58').value=q;",
        "$('worldQuality58').value=q;const coastalDetail141a=scene.getObjectByName('WORLD131 coastal woodland and roadside');if(coastalDetail141a)coastalDetail141a.visible=!['low','mobile'].includes(q);"
    ),
    (
        "g.scene.name='WORLD131 coastal woodland and roadside';scene.add(g.scene);",
        "g.scene.name='WORLD131 coastal woodland and roadside';g.scene.visible=!['low','mobile'].includes($('quality').value);scene.add(g.scene);"
    ),
    (
        "loadAsset159(touchDevice40?'assets/forest_floor138_mobile52.glb':'assets/forest_floor138.glb')",
        "loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/forest_floor138_mobile52.glb':'assets/forest_floor138.glb')"
    ),
    (
        "loadAsset159(touchDevice40?'assets/garden_shrubs141_mobile51.glb':'assets/garden_shrubs141.glb')",
        "loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/garden_shrubs141_mobile51.glb':'assets/garden_shrubs141.glb')"
    ),
    (
        "loadAsset159(touchDevice40?'assets/garden_canopy142_mobile51.glb':'assets/garden_canopy142.glb')",
        "loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/garden_canopy142_mobile51.glb':'assets/garden_canopy142.glb')"
    ),
])

qa_page('function animate(manual63){', """
window.world134QA=(cmd='state')=>{
 const detail=scene.getObjectByName('WORLD131 coastal woodland and roadside');
 if(cmd==='highQuality'){$('quality').value='high';setQuality();}
 if(cmd==='lowQuality'){$('quality').value='low';setQuality();}
 if(cmd==='showDetail'&&detail)detail.visible=true;
 if(cmd==='hideDetail'&&detail)detail.visible=false;
 const countTriangles=root=>{
  let triangles=0,meshes=0;
  root?.traverse(o=>{
   if(!o.isMesh||!o.geometry)return;
   const g=o.geometry;
   const count=g.index?.count??g.attributes.position?.count??0;
   const draw=Number.isFinite(g.drawRange?.count)?Math.min(count,g.drawRange.count):count;
   triangles+=Math.floor(draw/3)*(o.isInstancedMesh?o.count:1);
   meshes++;
  });
  return {triangles,meshes};
 };
 const detailStats=countTriangles(detail);
 const roots=[];
 for(const root of scene.children){
  if(!root.visible)continue;
  const s=countTriangles(root);
  if(s.triangles>10000)roots.push({name:root.name||'(unnamed)',...s});
 }
 roots.sort((a,b)=>b.triangles-a.triangles);
 return {
  frame:renderer.info.render.frame,
  calls:renderer.info.render.calls,
  triangles:renderer.info.render.triangles,
  contextLost:renderer.getContext().isContextLost(),
  ready:!!window.boot47?.state?.done,
  quality:$('quality').value,
  detailPresent:!!detail,
  detailVisible:!!detail?.visible,
  detailTriangles:detailStats.triangles,
  detailMeshes:detailStats.meshes,
  topRoots:roots.slice(0,12)
 };
};
""")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

await withGame({hook:'world134QA',bootMs:420000,commandMs:180000,width:1000,height:650},async q=>{
 const low=await q.wait(
  s=>s.ready&&s.detailPresent&&s.calls>0&&s.detailTriangles>=900000,
  'low-quality world and coastal detail ready',420000
 );
 assert.equal(low.quality,'low','Fresh QA profile should start in low quality');
 assert.equal(low.detailVisible,false,'High-poly coastal detail must be hidden in low quality');
 assert.ok(!low.contextLost&&low.triangles>0);
 await q.frames(low.frame,4,180000);
 const lowShot=await q.shot('stage134_low_quality_coast');
 assert.ok(lowShot.triangles<2500000,
   'Low-quality render did not meet the triangle budget: '+lowShot.triangles);
 assert.ok(lowShot.triangles<2988634,
   'No reduction against the Stage132 reference: '+lowShot.triangles);
 const highSeed=await q.call('highQuality');
 assert.equal(highSeed.detailVisible,true,'High-quality setting did not restore coastal detail');
 await q.frames(highSeed.frame,4,180000);
 const high=await q.call();
 await q.shot('stage134_high_quality_coast');
 const lowSeed=await q.call('lowQuality');
 assert.equal(lowSeed.detailVisible,false,'Returning to low quality did not hide coastal detail');
 await q.frames(lowSeed.frame,4,180000);
 const restored=await q.call();
 assert.equal(restored.contextLost,false);
 await q.shot('stage134_low_quality_restored');
 console.log('WORLD159 Stage134 measured triangle result',JSON.stringify({
  stage132ReferenceTriangles:2988634,
  lowQualityTriangles:lowShot.triangles,
  measuredReduction:2988634-lowShot.triangles,
  reductionPercent:Number((100*(2988634-lowShot.triangles)/2988634).toFixed(1)),
  highQualityTriangles:high.triangles,
  detailTriangles:low.detailTriangles,
  lowDrawCalls:lowShot.calls,
  quality:restored.quality,
  topRoots:low.topRoots
 }));
});
""")
