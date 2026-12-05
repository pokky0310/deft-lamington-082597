// Stage80: swept camera obstruction test using actual static garage meshes.
// Broad-phase data are prepared once per garage scene; no full traversal per frame.
const cameraAudit80={garageQueries:0,houseQueries:0,shortened:0,lastDistance:0,boxes:0};
const garageCameraCache80=new WeakMap(),camRecovery80=new WeakMap();
function garageIndex80(s){
 let index=garageCameraCache80.get(s);if(index)return index;
 const grid=new Map(),large=[],items=[],cell=5,skip=[rig,human119.actor(),parkingScene159.carrier,parkingScene159.cabin,parkingScene159.turntable,parkingScene159.cradle,parkingScene159.emptyDeck].filter(Boolean);
 s.updateMatrixWorld(true);
 s.traverse(o=>{
  if(!o.isMesh||!o.geometry||!o.material)return;
  for(let a=o;a&&a!==s;a=a.parent)if(skip.includes(a)||/^B1 static /i.test(a.name))return;
  const mats=Array.isArray(o.material)?o.material:[o.material];if(mats.every(m=>m.transparent&&m.opacity<.8))return;
  const b=new THREE.Box3();
  if(o.isInstancedMesh){o.computeBoundingBox();if(!o.boundingBox)return;b.copy(o.boundingBox).applyMatrix4(o.matrixWorld);}
  else{if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();b.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld);}
  if(b.isEmpty()||!Number.isFinite(b.min.x))return;
  const size=b.getSize(new THREE.Vector3());if(Math.max(size.x,size.y,size.z)<.25)return;
  const item={o,b};items.push(item);
  const x0=Math.floor(b.min.x/cell),x1=Math.floor(b.max.x/cell),z0=Math.floor(b.min.z/cell),z1=Math.floor(b.max.z/cell);
  if((x1-x0+1)*(z1-z0+1)>64){large.push(item);return;}
  for(let x=x0;x<=x1;x++)for(let z=z0;z<=z1;z++){const key=x+','+z;if(!grid.has(key))grid.set(key,[]);grid.get(key).push(item);}
 });
 index={grid,large,items,cell};garageCameraCache80.set(s,index);cameraAudit80.boxes=items.length;return index;
}
function visible80(o){for(let a=o;a;a=a.parent)if(!a.visible)return false;return true;}
const ray80=new THREE.Ray(),hit80=new THREE.Vector3(),box80=new THREE.Box3(),dir80=new THREE.Vector3(),axis80=new THREE.Vector3(),up80=new THREE.Vector3(),rc80=new THREE.Raycaster(),origin80=new THREE.Vector3(),hits80=[];
function garageClear80(s,a,b){
 const index=garageIndex80(s),len=a.distanceTo(b);if(len<.001)return b.clone();
 dir80.copy(b).sub(a).divideScalar(len);ray80.set(a,dir80);
 const c=index.cell,found=new Set(index.large);
 for(let x=Math.floor((Math.min(a.x,b.x)-.24)/c);x<=Math.floor((Math.max(a.x,b.x)+.24)/c);x++)
 for(let z=Math.floor((Math.min(a.z,b.z)-.24)/c);z<=Math.floor((Math.max(a.z,b.z)+.24)/c);z++)for(const item of index.grid.get(x+','+z)||[])found.add(item);
 let best=len;const clearance=.23;
 axis80.crossVectors(dir80,new THREE.Vector3(0,1,0));if(axis80.lengthSq()<.001)axis80.set(1,0,0);else axis80.normalize();
 up80.crossVectors(axis80,dir80).normalize();
 for(const {o,b:bounds} of found){
  if(!visible80(o))continue;
  box80.copy(bounds).expandByScalar(clearance);
  if(!ray80.intersectsBox(box80))continue;
  // Boxes of instanced trim and grouped geometry may cover empty space:
  // use actual triangles and four near-plane offsets for those objects.
  const exact=o.isInstancedMesh||bounds.containsPoint(a)||o.geometry.attributes.position.count>36;
  if(!exact){const h=ray80.intersectBox(box80,hit80);if(h)best=Math.min(best,h.distanceTo(a));continue;}
  for(const [x,y] of [[0,0],[1,0],[-1,0],[0,1],[0,-1]]){
   origin80.copy(a).addScaledVector(axis80,x*clearance).addScaledVector(up80,y*clearance);
   rc80.set(origin80,dir80);rc80.near=.015;rc80.far=best;hits80.length=0;rc80.intersectObject(o,false,hits80);
   if(hits80.length)best=Math.min(best,hits80[0].distance);
  }
 }
 cameraAudit80.garageQueries++;
 return a.clone().addScaledVector(dir80,Math.max(.06,Math.min(len,best-.12)));
}
function recoverCamera80(cam,anchor,desired,safe,dt){
 const allowed=anchor.distanceTo(safe),wanted=anchor.distanceTo(desired),prev=camRecovery80.get(cam);
 // Immediately shorten when blocked; only ease the return to full distance.
 const distance=prev&&prev.anchor.distanceToSquared(anchor)<9?Math.min(allowed,prev.distance+Math.max(.001,Math.min(.1,dt))*5.5):allowed;
 const result=desired.clone().sub(anchor).normalize().multiplyScalar(distance).add(anchor);
 camRecovery80.set(cam,{distance,anchor:anchor.clone()});if(allowed<wanted-.15)cameraAudit80.shortened++;
 cameraAudit80.lastDistance=distance;return result;
}
function garageCamera80(cam,s,a,dt){
 const desired=cam.position.clone(),safe=garageClear80(s,a,desired);
 cam.position.copy(recoverCamera80(cam,a,desired,safe,dt));cam.lookAt(a);cam.near=.035;cam.updateProjectionMatrix();
}
function houseCamera80(cam,anchor,desired,dt){
 const a=root.worldToLocal(anchor.clone()),b=root.worldToLocal(desired.clone());
 // The archive collision function returns the original point when outside;
 // use it only inside the archive, otherwise use the actual residence index.
 const safe=secret36?.inside?(secret36.cameraClear(a,b)||collision159?.cameraClear(a,b)||b):(collision159?.cameraClear(a,b)||b);
 const world=coords(safe.x,safe.y,safe.z);cameraAudit80.houseQueries++;
 return recoverCamera80(cam,anchor,desired,world,dt);
}
