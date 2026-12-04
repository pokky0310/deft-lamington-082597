def stage39(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, ("Stage39 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Reverse vertical input only; leave horizontal movement, zoom, sensitivity and clamp limits unchanged.
    once("dx=e.clientX-mx,dy=e.clientY-my;", "dx=e.clientX-mx,dy=my-e.clientY;")
    once("orbitPitch-(e.clientY-ap159.drag.y)*.005", "orbitPitch+(e.clientY-ap159.drag.y)*.005")

    # Measure actual visible geometry, not the rotated bounding-box corners.
    # Keep original vehicle meshes and avoid changing driving/flight physics.
    once("function makeAutoParking159(T,ids){", """// Stage39: exact visible mesh support height for garage-only placement.
function parkingMinY39(T,object){
 object.updateWorldMatrix(true,true);let min=Infinity;
 const local=new T.Matrix4(),matrix=new T.Matrix4();
 function vertices(attr,m){
  const e=m.elements;
  for(let i=0;i<attr.count;i++){
   const y=e[1]*attr.getX(i)+e[5]*attr.getY(i)+e[9]*attr.getZ(i)+e[13];
   if(Number.isFinite(y)&&y<min)min=y;
  }
 }
 object.traverseVisible(o=>{
  if(!o.isMesh||!o.geometry||/shadow|contactshadow/i.test(o.name||''))return;
  const materials=Array.isArray(o.material)?o.material:[o.material];
  if(materials.length&&materials.every(m=>m&&(m.isShadowMaterial||m.visible===false||(m.transparent&&m.opacity<=.001))))return;
  const attr=o.geometry.attributes.position;if(!attr)return;
  if(o.isInstancedMesh){for(let i=0;i<o.count;i++){o.getMatrixAt(i,local);matrix.multiplyMatrices(o.matrixWorld,local);vertices(attr,matrix);}}
  else vertices(attr,o.matrixWorld);
 });
 return min;
}
function parkingRigOffset39(T,object,id,now){
 const old=object.userData.parkingGround39;
 if(old&&old.id===id&&now-old.time<1000)return old.offset;
 const min=parkingMinY39(T,object),offset=Number.isFinite(min)?object.position.y-min:.795;
 object.userData.parkingGround39={id,time:now,offset};
 return offset;
}
function makeAutoParking159(T,ids){""")
    once("function positionDisplay159(clone,p){clone.position.set(0,0,0);clone.rotation.set(0,p.yaw,0);clone.updateMatrixWorld(true);const bounds=new T.Box3(),part=new T.Box3();clone.traverseVisible(o=>{if(!o.isMesh||!o.geometry)return;if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();if(o.geometry.boundingBox)bounds.union(part.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld));});const y=bounds.isEmpty()?.96:.16-bounds.min.y;clone.position.set(p.x,y,p.z);}", "function positionDisplay159(clone,p){clone.position.set(0,0,0);clone.rotation.set(0,p.yaw,0);const min=parkingMinY39(T,clone);const y=Number.isFinite(min)?.155-min:.96;clone.position.set(p.x,y,p.z);}")
    once("return {scene,cam,carrier,turntable,cradle,emptyDeck,cables,drums,weights,bogies,pose,view,decks,passengerPose,setDisplays,cabin,landings,terminal};", "return {scene,cam,carrier,turntable,cradle,emptyDeck,cables,drums,weights,bogies,pose,view,decks,passengerPose,setDisplays,cabin,landings,terminal,contactHeight39:()=>displayCover.visible ? .30 : .165};")
    once("rig.position.set(p.x,p.y+.96,p.z);rig.rotation.set(0,p.yaw,0);const pc=parkingScene159.view", "rig.position.set(p.x,p.y+.96,p.z);rig.rotation.set(0,p.yaw,0);if(rig.visible)rig.position.y=p.y+parkingScene159.contactHeight39()+parkingRigOffset39(THREE,rig,plan.id,now);const pc=parkingScene159.view")
    return html
