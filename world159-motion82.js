// Stage82: independent camera distance hysteresis; never let smoothing
// carry the camera through an obstacle. Release only after persistent clearance.
function cameraDistance82(prev,allowed,wanted,dt){
 const t=Math.max(.001,Math.min(.1,dt)),limit=Math.max(.06,Math.min(wanted,allowed));
 const obstructed=limit<wanted-.10, cushion=obstructed?.25:0;
 if(!prev)return {distance:Math.max(.06,limit-cushion),hold:obstructed?.42:0};
 let distance=prev.distance,hold=Math.max(0,prev.hold-t);
 if(limit<distance){distance=Math.max(.06,limit-cushion);hold=obstructed?.42:0;}
 else if(limit<wanted-.10){hold=.42;/* maintain previous safe distance while near a wall */}
 else if(hold===0){distance+=(limit-distance)*(1-Math.exp(-t*2.6));if(limit-distance<.012)distance=limit;}
 return {distance:Math.min(limit,distance),hold};
}
const passage82={ramps:[],trim:[],lastOpen:false};
function makePassages82(house){
 // Actual V84 glb measured: entry_floor ends x=34.80, step58_0 starts
 // x=34.93 at z=.42. A shallow visible threshold bridges that gap.
 const mat=new THREE.MeshStandardMaterial({color:0x807b6f,roughness:.82});
 function ramp(name,points){
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(points.flat(),3));g.setIndex([0,1,2,0,2,3]);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
  const m=new THREE.Mesh(g,mat);m.name=name;root.add(m);root.updateWorldMatrix(true,true);house.attach(m);passage82.ramps.push(m);
 }
 ramp('entry_threshold82',[[34.55,15.74,.135],[35.05,15.74,.423],[35.05,19.06,.423],[34.55,19.06,.135]]);
 // The two sliding glass leaves leave a central passage. Fill only that
 // short sill seam, never the entire glass facade or an open void.
 ramp('terrace_threshold82',[[9.98,-.48,.116],[10.86,-.48,.116],[10.86,.22,.012],[9.98,.22,.012]]);
 house.traverse(o=>{if(/^(frame59_17\.4|handle59_17\.85|handle59_16\.95|entry_handle)$/.test(o.userData.name||o.name)){
  o.updateMatrix();passage82.trim.push({o,base:o.matrix.clone()});
 }});
}
function entryTrim82(rot){
 for(const {o,base} of passage82.trim){
  const parent=o.parent;parent.updateWorldMatrix(true,false);
  const lp=root.matrixWorld.clone().invert().multiply(parent.matrixWorld);
  o.matrixAutoUpdate=false;o.matrix.copy(lp.clone().invert().multiply(rot).multiply(lp).multiply(base));o.matrixWorldNeedsUpdate=true;
 }
}
// Keep the normal avatar camera and perspective in the passenger lift.
// Use the physical interior bounds as a sweep limit, not a new fixed view.
function passengerCamera82(cam,actor,origin,dt){
 if(!ap159.inPassenger)return false;
 human119.camera(dt);
 const o=parkingOrigin159(),anchor=actor.position.clone().add(new THREE.Vector3(0,.25,0)),local=anchor.clone().sub(o);
 const desired=camera.position.clone(),d=desired.clone().sub(anchor),len=d.length();
 if(ap159.eye||window.world159WalkView75===1){cam.position.copy(desired);if(origin)cam.position.sub(origin);cam.quaternion.copy(camera.quaternion);cam.fov=62;actor.visible=false;return true;}
 const cabin=new THREE.Box3(new THREE.Vector3(-.82,ap159.passengerY+.18,50.31),new THREE.Vector3(.82,ap159.passengerY+2.35,53.69));
 let allowed=len;
 if(len>.001){d.divideScalar(len);for(const k of ['x','y','z']){if(Math.abs(d[k])<1e-6)continue;const edge=d[k]>0?cabin.max[k]:cabin.min[k];allowed=Math.min(allowed,Math.max(.10,(edge-local[k])/d[k]-.08));}}
 const safe=anchor.clone().addScaledVector(d,Math.max(.10,allowed));
 const view=recoverCamera80(camera,anchor,desired,safe,dt);
 cam.position.copy(view);if(origin)cam.position.sub(origin);const target=anchor.clone();if(origin)target.sub(origin);cam.lookAt(target);cam.fov=62;cam.near=.035;cam.updateProjectionMatrix();actor.visible=true;return true;
}
