from pathlib import Path

BATCH = r'''// WORLD159 performance 3: instance opaque, identical, static campus parts.
function batchCampus159(root){
 const groups=new Map();
 for(const o of root.children){
  if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||!o.visible||o.children.length||o.name||Array.isArray(o.material)||o.material.transparent||o.material.transmission>0||o.geometry.morphAttributes.position||o.userData.driveSurface11||Object.keys(o.userData).some(k=>k!=='noCollision62'))continue;
  const key=[o.geometry.id,o.material.id,o.castShadow,o.receiveShadow,o.renderOrder,o.layers.mask,!!o.userData.noCollision62].join('/');
  if(!groups.has(key))groups.set(key,[]);groups.get(key).push(o);
 }
 let before=root.children.length,parts=0,batches=0;
 for(const list of groups.values()){
  if(list.length<2)continue;
  const first=list[0],batch=new THREE.InstancedMesh(first.geometry,first.material,list.length);
  batch.castShadow=first.castShadow;batch.receiveShadow=first.receiveShadow;batch.renderOrder=first.renderOrder;batch.layers.mask=first.layers.mask;
  batch.userData.noCollision62=first.userData.noCollision62;
  list.forEach((o,i)=>{o.updateMatrix();batch.setMatrixAt(i,o.matrix);});
  batch.instanceMatrix.needsUpdate=true;batch.computeBoundingBox();batch.computeBoundingSphere();
  batch.updateMatrix();batch.matrixAutoUpdate=false;root.remove(...list);root.add(batch);parts+=list.length;batches++;
 }
 root.updateWorldMatrix(true,true);
 return {before,after:root.children.length,parts,batches};
}
'''

# Use direct scalar bounds, avoid allocating arrays per candidate. Keep identical slab math and strict overlap rule.
SWEEP = r'''function segmentBoxVectors159(a,b,min,max,expand){
 if(a[0]>min.x-expand[0]&&a[0]<max.x+expand[0]&&a[1]>min.y-expand[1]&&a[1]<max.y+expand[1]&&a[2]>min.z-expand[2]&&a[2]<max.z+expand[2])return null;
 let near=0,far=1;
 for(let i=0;i<3;i++){
  const low=(i===0?min.x:i===1?min.y:min.z)-expand[i],high=(i===0?max.x:i===1?max.y:max.z)+expand[i],d=b[i]-a[i];
  if(Math.abs(d)<1e-10){if(a[i]<low||a[i]>high)return null;continue;}
  const x=(low-a[i])/d,y=(high-a[i])/d;
  near=Math.max(near,Math.min(x,y));far=Math.min(far,Math.max(x,y));if(near>far)return null;
 }
 return near;
}
'''

def performance3(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,(old[:120],html.count(old))
        html=html.replace(old,new,1)
    once('function buildLandmarks58(blocked){', BATCH+'\nfunction buildLandmarks58(blocked){')
    # Batch after collision indexing: keep the exact original double-precision collision bounds.
    once(' scene.updateMatrixWorld(true);buildCollision62();',' scene.updateMatrixWorld(true);buildCollision62();\n const campus159=scene.getObjectByName("WORLD159 Seaside community campus");if(campus159)console.log("WORLD159 campus instancing",batchCampus159(campus159));')
    once('function sweepBuildings62(a,b,envelope){',SWEEP+'\nfunction sweepBuildings62(a,b,envelope){')
    old=b'segmentBox62(a,b,item.box.min.toArray(),item.box.max.toArray(),envelope)'
    assert html.count(old)==2
    html=html.replace(old,b'segmentBoxVectors159(a,b,item.box.min,item.box.max,envelope)')
    once('function updateWheelRotation(airFraction){\n const u=smooth(airFraction);','let lastWheelPose159=NaN,lastWheelCount159=-1;\nfunction updateWheelRotation(airFraction){\n const u=smooth(airFraction);\n if(u===lastWheelPose159&&wheelRotators.length===lastWheelCount159)return;lastWheelPose159=u;lastWheelCount159=wheelRotators.length;')
    once('  for(const d of doorPivots){d.hinge.rotation.x=doors;d.hinge.rotation.z=doors*.10*(d.hinge.position.x>0?1:-1);}', '  for(const d of doorPivots){const z=doors*.10*(d.hinge.position.x>0?1:-1);if(d.hinge.rotation.x!==doors||d.hinge.rotation.z!==z){d.hinge.rotation.x=doors;d.hinge.rotation.z=z;}}')
    once('function makeBeamBetween(beam,a,b){\n const dir=new THREE.Vector3().subVectors(b,a),length=Math.max(.01,dir.length());','const beamDir159=new THREE.Vector3(),beamUp159=new THREE.Vector3(0,1,0);\nfunction makeBeamBetween(beam,a,b){\n const dir=beamDir159.subVectors(b,a),length=Math.max(.01,dir.length());')
    once('beam.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir.normalize());','beam.quaternion.setFromUnitVectors(beamUp159,dir.normalize());')
    # No change to UI semantics; only avoid repeated writes.
    once(" $('bike108').setAttribute('aria-pressed',String(fractalBike));", " const pressed159=String(fractalBike);if($('bike108').getAttribute('aria-pressed')!==pressed159)$('bike108').setAttribute('aria-pressed',pressed159);")
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(performance3(src.read_bytes()))
