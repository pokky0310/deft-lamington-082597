def stage40(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, ("Stage40 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Outdoor support is identified from the real residence collision meshes.
    # Do not switch the secret archive, underground rooms, or passenger cabin to the city scene.
    once(" function apExit159(){", """ let exterior40=false,lastExteriorLOD40=-Infinity;
 function outdoorSupport40(world,footOffset=1.01){
  if(!world||!collision159)return false;
  const p=root.worldToLocal(world.clone());p.z-=footOffset;
  if(p.z<-.35)return false;
  const ray=new THREE.Raycaster(new THREE.Vector3(p.x,p.y,p.z+.45),new THREE.Vector3(0,0,-1),0,.95);
  return collision159.surfaces.some(e=>{
   if(!/^(V75_exterior_terrace|V71_garden_walk|V71_entry_walk|V71_road|V72_pavilion_base|V72_pavilion_path)$/.test(e.name))return false;
   if(p.x<e.b.min.x||p.x>e.b.max.x||p.y<e.b.min.y||p.y>e.b.max.y||p.z+.45<e.b.min.z||p.z-.5>e.b.max.z)return false;
   return ray.intersectObject(e.m,false).length>0;
  });
 }
 function restoreOutdoorViewport40(){
  renderer.setScissorTest(false);
  const size=renderer.getSize(new THREE.Vector2());
  renderer.setViewport(0,0,size.x,size.y);
  camera.aspect=size.x/Math.max(1,size.y);camera.updateProjectionMatrix();
 }
 function renderOutdoor40(actor,now){
  restoreOutdoorViewport40();
  root.visible=true;scene.updateMatrixWorld(false);
  if(!exterior40||now-lastExteriorLOD40>500){
   updateTreeLOD47();cityLod118?.update(camera);lastExteriorLOD40=now;
  }
  exterior40=true;
  renderer.render(scene,camera);
 }
 function apExit159(){""")
    # Walking onto a terrace or garden must render the actual exterior world, not the isolated indoor scene.
    once("   const parent=root.parent,cab=parkingScene159.cabin,cabParent=cab.parent,cabPos=cab.position.clone();",
         """   if(ap159.atHouse&&!ap159.inPassenger&&!secret36?.inside&&actor&&outdoorSupport40(actor.position)){
    try{renderOutdoor40(actor,now);}finally{actor.visible=actorVisible;}
    return true;
   }
   exterior40=false;
   const parent=root.parent,cab=parkingScene159.cabin,cabParent=cab.parent,cabPos=cab.position.clone();""")
    # Explicitly restore the normal viewport and exterior camera on the final ascent frame.
    once("if(phase==='descending'){startVehicleLink159(true);return tickVehicleLink159(0);}liftUi145();}",
         "if(phase==='descending'){startVehicleLink159(true);return tickVehicleLink159(0);}apVisible159(false);secretFade36.hidden=true;secretFade36.style.opacity='0';rig.visible=true;liftCamera145();restoreOutdoorViewport40();liftUi145();renderOutdoor40(null,performance.now());return true;}")
    return html
