"""Stage89: camera-only fade for the original terrace and lounge plant leaves."""
from pathlib import Path

def stage89(src):
    binary = isinstance(src, bytes)
    if binary:
        src = src.decode()
    def rep(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f"Stage89 anchor {src.count(old)}: {old[:120]}")
        src = src.replace(old, new, 1)

    # Exactly ten original leaf meshes (material 30 in the source GLB).
    # Pots, trunks, collision surfaces, doors and other shared materials stay intact.
    rep(" function renderResidence48(actor,now,forcedOutside=null,forcedNear=null){", r""" const leafEntries89=[],leafRay89=new THREE.Raycaster();
 let leafQaBypass89=false,lastLeafAudit89=null;
 function registerLeaves89(house){
  leafEntries89.length=0;house.updateWorldMatrix(true,true);
  house.traverse(o=>{
   const name=o.userData.name||o.name;
   if(!o.isMesh||Array.isArray(o.material)||!o.material||!/^CLIFF_HOUSE_V24[._]?glb_(1139|114[0-3]|114[6-9]|1150)$/.test(name))return;
   if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
   const bounds=o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld);
   const fade=o.material.clone();fade.transparent=true;fade.depthWrite=false;fade.side=THREE.DoubleSide;
   leafEntries89.push({o,original:o.material,fade,bounds,alpha:1,name});
  });
 }
 function prepareLeaves89(actor,cam,dt){
  const changed=[],hits=[];
  const eligible=!leafQaBypass89&&actor?.visible&&human119.state==='walk'&&window.world159WalkView75!==1&&actor.position.distanceToSquared(cam.position)<80;
  let origin,targets;
  if(eligible){
   cam.updateMatrixWorld(true);origin=cam.getWorldPosition(new THREE.Vector3());
   const right=new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld,0).normalize();
   targets=[actor.position.clone(),actor.position.clone().add(new THREE.Vector3(0,.56,0)),
     actor.position.clone().addScaledVector(right,.34).add(new THREE.Vector3(0,.18,0)),
     actor.position.clone().addScaledVector(right,-.34).add(new THREE.Vector3(0,.18,0))];
  }
  for(const e of leafEntries89){
   let blocked=false;
   if(eligible&&visible80(e.o)&&e.bounds.distanceToPoint(origin)<8){
    blocked=e.bounds.containsPoint(origin);
    for(const p of targets){
     if(blocked)break;
     const d=p.clone().sub(origin),len=d.length();if(len<.05)continue;
     leafRay89.set(origin,d.divideScalar(len));leafRay89.near=.01;leafRay89.far=Math.max(.01,len-.07);
     if(!leafRay89.ray.intersectsBox(e.bounds))continue;
     // Double-sided ray tests also work when the camera is inside foliage.
     const saved=e.o.material;e.o.material=e.fade;
     try{blocked=leafRay89.intersectObject(e.o,false).length>0;}finally{e.o.material=saved;}
    }
   }
   if(blocked)hits.push(e.name);
   // Fade immediately on occlusion (no opaque flash); ease only recovery.
   // In other views all original materials are used immediately.
   e.alpha=!eligible?1:blocked?.18:Math.min(1,e.alpha+Math.max(.001,Math.min(.1,dt))*3);
   if(e.alpha<.999){
    e.fade.opacity=e.original.opacity*e.alpha;e.o.material=e.fade;changed.push(e);
   }
  }
  lastLeafAudit89={registered:leafEntries89.length,hits,changed:changed.map(e=>({name:e.name,opacity:e.fade.opacity}))};
  return ()=>{for(const e of changed)e.o.material=e.original;};
 }
 function renderResidence48(actor,now,forcedOutside=null,forcedNear=null){""")
    rep("batchHouse66(gltf.scene);loadAsset159(", "batchHouse66(gltf.scene);registerLeaves89(gltf.scene);loadAsset159(")
    rep("pool.visible=true;refreshHouseLights82(camera.position,now,forcedOutside!==null);try{renderer.render(scene,camera);}finally{pool.visible=oldPool82;",
        "pool.visible=true;refreshHouseLights82(camera.position,now,forcedOutside!==null);let restoreLeaves89=()=>{};try{restoreLeaves89=prepareLeaves89(actor,camera,delta/1000);renderer.render(scene,camera);}finally{restoreLeaves89();pool.visible=oldPool82;")
    # Same actual actor/camera and scene, before/after, no synthetic mesh or
    # movement bypass. The original materials must be restored after render.
    rep("   const continuous87=[];", "   let foliage89=null;const continuous87=[];")
    rep("turn87(b,a);human119.motionProbe72('walk',frames);const returned=position87();snap(name+'_out87');",
        """turn87(b,a);human119.motionProbe72('walk',frames);const returned=position87();snap(name+'_out87');
    if(name==='terrace'){
     const pose=camera.position.clone(),orientation=camera.quaternion.clone(),person=actor.position.clone();
     const capture89=(label)=>{renderResidence48(actor,performance.now(),true,false);shots.push({name:label,image:renderer.domElement.toDataURL('image/png'),calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost()});};
     leafQaBypass89=true;try{capture89('terrace_before89');}finally{leafQaBypass89=false;}
     const before=lastLeafAudit89;capture89('terrace_after89');const after=lastLeafAudit89;
     foliage89={before,after,restored:leafEntries89.every(e=>e.o.material===e.original),samePose:pose.distanceToSquared(camera.position)<1e-8&&Math.abs(orientation.dot(camera.quaternion))>.999999&&person.distanceToSquared(actor.position)<1e-8};
    }""")
    rep("continuous87,garageCar87,remoteCar87};","continuous87,garageCar87,remoteCar87,foliage89};")
    return src.encode() if binary else src

if __name__ == '__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage89(Path(sys.argv[1]).read_bytes()))
