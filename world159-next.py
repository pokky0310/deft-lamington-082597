BASE_RUN = 0
LABEL = "WORLD159 Stage136: skip hidden coastal GLB on low quality and tighten vegetation LOD"
QA = "visual"

from world159_batch import patch_many, qa_page, write_qa

patch_many([
    (
        "$('quality').onchange=()=>{try{localStorage.setItem(qualityKey38,$('quality').value);}catch{}setQuality();nextP2?.snapshot();};",
        """let coastalDetail141aRoot159=null,coastalDetail141aPromise159=null,coastalDetail141aState159='not-requested',coastalDetail141aCounted159=false;
function countCoastalDetail141a159(){if(!coastalDetail141aCounted159){coastalDetail141aCounted159=true;residenceAssetReady145();}}
function ensureCoastalDetail141a159(){
 if(coastalDetail141aRoot159){coastalDetail141aRoot159.visible=!['low','mobile'].includes($('quality').value);return Promise.resolve(coastalDetail141aRoot159);}
 if(coastalDetail141aPromise159)return coastalDetail141aPromise159;
 coastalDetail141aState159='loading';
 coastalDetail141aPromise159=loadAsset159('assets/coastal_detail141a.glb').then(async g=>{
  const root=g.scene;root.userData.coast143=true;root.name='WORLD131 coastal woodland and roadside';root.visible=!['low','mobile'].includes($('quality').value);scene.add(root);coastalDetail141aRoot159=root;
  countCoastalDetail141a159();
  if(window.world143Done){await moveCoast143(root);await partitionForest145(root,touchDevice40?100:125);updateResidenceForest145(camera.position);}
  coastalDetail141aState159='loaded';return root;
 }).catch(e=>{coastalDetail141aState159='failed';coastalDetail141aPromise159=null;if(!window.boot47?.state?.done)residenceAssetFailed145(e);else console.error('WORLD159 coastal detail lazy load failed',e);throw e;});
 return coastalDetail141aPromise159;
}
$('quality').onchange=()=>{try{localStorage.setItem(qualityKey38,$('quality').value);}catch{}setQuality();if(!['low','mobile'].includes($('quality').value))ensureCoastalDetail141a159().catch(()=>{});nextP2?.snapshot();};"""
    ),
    (
        "loadAsset159('assets/coastal_detail141a.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD131 coastal woodland and roadside';g.scene.visible=!['low','mobile'].includes($('quality').value);scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);",
        "if(['low','mobile'].includes($('quality').value)){coastalDetail141aState159='skipped';countCoastalDetail141a159();}else{ensureCoastalDetail141a159().catch(()=>{});}"
    ),
    (
        "for(let i=0;i<detailed.length;i++){const a=detailed[i];await partitionForest145(a,/fern|forest floor|shrub/i.test(a.name)?85:145);estateProgress146=.55+.35*(i+1)/detailed.length;}",
        "for(let i=0;i<detailed.length;i++){const a=detailed[i],small=/fern|forest floor|shrub/i.test(a.name);await partitionForest145(a,small?(touchDevice40?60:80):(touchDevice40?100:125));estateProgress146=.55+.35*(i+1)/detailed.length;}"
    ),
    (
        "for(const name of ['WORLD138 garden shrubs','WORLD138 garden canopy']){const g=scene.getObjectByName(name);if(g)await partitionForest145(g,105);}",
        "for(const name of ['WORLD138 garden shrubs','WORLD138 garden canopy']){const g=scene.getObjectByName(name);if(g)await partitionForest145(g,touchDevice40?75:95);}"
    ),
    (
        "const coast143Timer=setInterval(()=>{if(report47.status!=='ready'||!window.world120Residence.audit().loaded||residenceAssetCount145!==residenceAssetTotal145)return;let n=0;scene.traverse(o=>{if(o.userData.coast143)n++;});if(n<9)return;clearInterval(coast143Timer);applySouth143().catch(e=>{console.error('WORLD143 PATCH FAILED',e);window.world143Error=String(e);window.boot47.fail(e);});},250);",
        "const coast143Timer=setInterval(()=>{if(report47.status!=='ready'||!window.world120Residence.audit().loaded||residenceAssetCount145!==residenceAssetTotal145)return;let n=0;scene.traverse(o=>{if(o.userData.coast143)n++;});if(n<(['low','mobile'].includes($('quality').value)?8:9))return;clearInterval(coast143Timer);applySouth143().catch(e=>{console.error('WORLD143 PATCH FAILED',e);window.world143Error=String(e);window.boot47.fail(e);});},250);"
    )
])

qa_page('function animate(manual63){', """
window.world136QA=(cmd='state')=>{
 if(cmd==='standard'){$('quality').value='standard';setQuality();ensureCoastalDetail141a159().catch(()=>{});}
 if(cmd==='low'){$('quality').value='low';setQuality();}
 const resources=performance.getEntriesByType('resource').filter(r=>r.name.includes('coastal_detail141a.glb'));
 const glbs=performance.getEntriesByType('resource').filter(r=>/\\.glb(?:$|\\?)/i.test(r.name));
 const detail=coastalDetail141aRoot159||scene.getObjectByName('WORLD131 coastal woodland and roadside');
 const perf=window.world159Performance?.();
 const interactive=performance.getEntriesByName('world118:interactive')[0];
 return {
  frame:renderer.info.render.frame,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,
  contextLost:renderer.getContext().isContextLost(),ready:!!window.boot47?.state?.done,world143Done:!!window.world143Done,
  quality:$('quality').value,touch:touchDevice40,assetsDone:residenceAssetCount145,assetsTotal:residenceAssetTotal145,
  detailState:coastalDetail141aState159,detailPresent:!!detail,detailVisible:!!detail?.visible,
  detailRequests:resources.length,detailBytes:resources.reduce((n,r)=>n+(r.transferSize||0),0),
  forestTiles:residenceForestChunks145.length,visibleForestTiles:residenceForestChunks145.filter(r=>r.mesh.visible).length,
  fps:perf?.last?.fps??null,perf:perf?.last??null,bootMs:interactive?.startTime??null,
  glbRequests:glbs.length,glbTransferBytes:glbs.reduce((n,r)=>n+(r.transferSize||0),0),
  geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures,pixelRatio:renderer.getPixelRatio()
 };
};
""")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

await withGame({hook:'world136QA',bootMs:420000,commandMs:180000,width:1000,height:650},async q=>{
 const low=await q.wait(s=>s.ready&&s.world143Done&&s.calls>0,'desktop low-quality startup',420000);
 assert.equal(low.quality,'low');
 assert.equal(low.detailState,'skipped');
 assert.equal(low.detailPresent,false);
 assert.equal(low.detailRequests,0);
 assert.ok(low.triangles<1979170,'Desktop low-quality triangles did not improve: '+low.triangles);
 await q.frames(low.frame,30,120000);
 const sampled=await q.call();
 await q.shot('stage136_desktop_low');
 await q.call('standard');
 const standard=await q.wait(s=>s.detailState==='loaded'&&s.detailPresent&&s.detailVisible&&s.world143Done,'lazy high-detail restore',240000);
 await q.shot('stage136_standard_detail_loaded');
 await q.call('low');
 const restored=await q.wait(s=>s.quality==='low'&&s.detailPresent&&!s.detailVisible,'low-quality detail hide',30000);
 await q.frames(restored.frame,12,120000);
 await q.shot('stage136_desktop_low_restored');
 console.log('WORLD159 Stage136 desktop QA',JSON.stringify({
  low:{triangles:low.triangles,calls:low.calls,bootMs:low.bootMs,detailRequests:low.detailRequests,glbRequests:low.glbRequests,glbTransferBytes:low.glbTransferBytes,visibleForestTiles:low.visibleForestTiles,fps:sampled.fps},
  standard:{triangles:standard.triangles,calls:standard.calls,detailRequests:standard.detailRequests},
  restored:{triangles:restored.triangles,calls:restored.calls,detailVisible:restored.detailVisible}
 }));
});

await withGame({hook:'world136QA',bootMs:420000,commandMs:180000,width:390,height:844,mobile:true},async q=>{
 const mobile=await q.wait(s=>s.ready&&s.world143Done&&s.calls>0,'mobile low-quality startup',420000);
 assert.equal(mobile.quality,'low');
 assert.equal(mobile.touch,true,'Mobile emulation did not activate touch-device path');
 assert.equal(mobile.detailState,'skipped');
 assert.equal(mobile.detailRequests,0);
 assert.ok(mobile.visibleForestTiles>0,'No nearby forest tiles are visible');
 await q.frames(mobile.frame,30,120000);
 const sampled=await q.call();
 await q.shot('stage136_mobile_low');
 console.log('WORLD159 Stage136 mobile QA',JSON.stringify({
  triangles:mobile.triangles,calls:mobile.calls,bootMs:mobile.bootMs,
  glbRequests:mobile.glbRequests,glbTransferBytes:mobile.glbTransferBytes,
  visibleForestTiles:mobile.visibleForestTiles,fps:sampled.fps,pixelRatio:mobile.pixelRatio
 }));
});
""")
