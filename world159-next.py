BASE_RUN = 0
LABEL = "WORLD159 Stage135: reuse camera scratch vectors in the main loop"
QA = "visual"

from world159_batch import patch_many, qa_page, write_qa

patch_many([
    (
        "function animate(manual63){",
        "const cameraLookTarget134=new THREE.Vector3();const cameraLocalOffset134=new THREE.Vector3();const cameraSight134=new THREE.Vector3();const cameraAimDirection134=new THREE.Vector3();const cameraAimTarget134=new THREE.Vector3();\nfunction animate(manual63){"
    ),
    (
        "const look=new THREE.Vector3(rig.position.x,rig.position.y+.85+nexusEye*.25,rig.position.z);",
        "cameraLookTarget134.set(rig.position.x,rig.position.y+.85+nexusEye*.25,rig.position.z);const look=cameraLookTarget134;"
    ),
    (
        "camera.position.copy(rig.localToWorld(new THREE.Vector3(nexusSelected()?.17:.35,nexusSelected()?.60+nexusEye:1.06,.48)));",
        "cameraLocalOffset134.set(nexusSelected()?.17:.35,nexusSelected()?.60+nexusEye:1.06,.48);camera.position.copy(rig.localToWorld(cameraLocalOffset134));"
    ),
    (
        "const sight=rig.localToWorld(new THREE.Vector3((nexusSelected()?.17:.35)+Math.tan(THREE.MathUtils.clamp(orbitYaw,-1.15,1.15))*37.5,(nexusSelected()?.61+nexusEye:1.07)-Math.tan(THREE.MathUtils.clamp(orbitPitch,-1.55334,1.55334))*37.5,38));",
        "cameraSight134.set((nexusSelected()?.17:.35)+Math.tan(THREE.MathUtils.clamp(orbitYaw,-1.15,1.15))*37.5,(nexusSelected()?.61+nexusEye:1.07)-Math.tan(THREE.MathUtils.clamp(orbitPitch,-1.55334,1.55334))*37.5,38);const sight=rig.localToWorld(cameraSight134);"
    ),
    (
        "const aimDirection83=new THREE.Vector3(Math.sin(carYaw)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(carYaw)*Math.cos(orbitPitch));",
        "cameraAimDirection134.set(Math.sin(carYaw)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(carYaw)*Math.cos(orbitPitch));"
    ),
    (
        "camera.lookAt(cPos.clone().add(aimDirection83.multiplyScalar(100)));",
        "cameraAimTarget134.copy(cPos).addScaledVector(cameraAimDirection134,100);camera.lookAt(cameraAimTarget134);"
    ),
])

qa_page('function animate(manual63){', """
window.world135QA=(cmd='state')=>{
 if(cmd==='firstPerson'){firstPerson=true;frontView108=false;orbitYaw=0;orbitPitch=.22;}
 if(cmd==='thirdPerson'){firstPerson=false;frontView108=false;orbitYaw=0;orbitPitch=.22;}
 const scratch=[cameraLookTarget134,cameraLocalOffset134,cameraSight134,cameraAimDirection134,cameraAimTarget134];
 return {
  frame:renderer.info.render.frame,
  calls:renderer.info.render.calls,
  triangles:renderer.info.render.triangles,
  contextLost:renderer.getContext().isContextLost(),
  ready:!!window.boot47?.state?.done,
  firstPerson,frontView108,
  scratchVectors:scratch.filter(v=>v?.isVector3).length,
  scratchFinite:scratch.every(v=>Number.isFinite(v.x+v.y+v.z)),
  cameraFinite:Number.isFinite(camera.position.x+camera.position.y+camera.position.z+camera.quaternion.x+camera.quaternion.y+camera.quaternion.z+camera.quaternion.w)
 };
};
""")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

await withGame({hook:'world135QA',bootMs:420000,commandMs:180000,width:1000,height:650},async q=>{
 const start=await q.wait(s=>s.ready&&s.calls>0&&s.scratchVectors===5,'camera scratch initialization',420000);
 assert.ok(start.scratchFinite&&start.cameraFinite&&!start.contextLost);
 await q.frames(start.frame,12,180000);
 const rear=await q.call();
 assert.equal(rear.firstPerson,false);
 assert.ok(rear.scratchFinite&&rear.cameraFinite);
 await q.shot('stage135_third_person');
 const fpSeed=await q.call('firstPerson');
 await q.frames(fpSeed.frame,12,180000);
 const fp=await q.call();
 assert.equal(fp.firstPerson,true);
 assert.ok(fp.scratchFinite&&fp.cameraFinite&&!fp.contextLost);
 await q.shot('stage135_first_person');
 const rearSeed=await q.call('thirdPerson');
 await q.frames(rearSeed.frame,12,180000);
 const restored=await q.call();
 assert.equal(restored.firstPerson,false);
 assert.ok(restored.scratchFinite&&restored.cameraFinite&&!restored.contextLost);
 await q.shot('stage135_third_person_restored');
 console.log('WORLD159 Stage135 camera scratch QA',JSON.stringify({
  scratchVectors:restored.scratchVectors,
  thirdPersonCameraFinite:rear.cameraFinite,
  firstPersonCameraFinite:fp.cameraFinite,
  triangles:restored.triangles,
  calls:restored.calls
 }));
});
""")
