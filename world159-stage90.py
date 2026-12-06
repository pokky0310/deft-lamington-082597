"""Stage90: remove live residence/parking/vehicle-link scene switching."""
from pathlib import Path

def stage90(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f"Stage90 anchor {src.count(a)}: {a[:90]}")
        src=src.replace(a,b,1)
    def section(a,b,replacement):
        nonlocal src
        i=src.index(a);j=src.index(b,i+len(a));src=src[:i]+replacement+src[j:]

    # The exterior lift formerly rendered a dark auxiliary Scene until the
    # platform crossed a height threshold. Keep the original world and camera.
    rep("const liftIndoor145=new THREE.Scene();liftIndoor145.background=new THREE.Color(0x111923);\n const liftAmbient145=new THREE.HemisphereLight(0xddeeff,0x554b3e,2.15);liftIndoor145.add(liftAmbient145);\n const liftLamp145=new THREE.PointLight(0xffe6bb,140,30,2);liftIndoor145.add(liftLamp145);",
        "const liftLamp145=new THREE.PointLight(0xffe6bb,140,30,2);scene.add(liftLamp145);")
    section(" function liftRender145(indoor,dt=0){"," function liftUi145(){", """ let lastWorldRender90=null;
 function renderMain90(kind,dt=0){
  // No scene reparenting, black background, or viewport change at a floor boundary.
  root.visible=true;if(!renderer.getScissorTest())restoreOutdoorViewport40();
  updateTreeLOD47();cityLod118?.update(camera);
  renderer.render(scene,camera);
  lastWorldRender90={kind,main:root.parent===scene&&rig.parent===scene,background:!!scene.background,camera:camera.position.toArray(),rig:rig.position.toArray(),floor:lift145.level,phase:lift145.phase,calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost()};
 }
 function liftRender145(indoor,dt=0){
  if(human119.active())human119.camera(dt||.035);else liftCamera145();
  updateCustom58(dt,false);liftLamp145.position.copy(coords(41.5,7,-2));
  renderMain90('exterior-lift',dt);
 }
""")
    # The same original garage geometry belongs to the live world at the
    # actual passenger-lift origin. Preserve transforms and use local
    # collision coordinates by subtracting only the fixed world translation.
    rep(" function advanceParking88(dt){", """ function ensureGarage90(){
  if(!parkingScene159)parkingScene159=makeAutoParking159(THREE,parkingIds159);
  const g=parkingScene159.scene,origin=parkingOrigin159();
  if(g.parent!==scene){scene.add(g);g.name='WORLD159 physical underground garage';}
  if(g.position.distanceToSquared(origin)>1e-8){g.position.copy(origin);g.updateMatrixWorld(true);}
  return g;
 }
 function syncGaragePose90(now,pose=null){
  const g=ensureGarage90();
  if(lift145.phase!=='basement')return;
  if(!ap159.plan||ap159.plan.id!==userGarage58.id)ap159.plan=parkingPlan159(parkingIds159,userGarage58.id);
  const p=pose||parkingScene159.pose(ap159.plan,ap159.t);
  rig.position.copy(g.position).add(new THREE.Vector3(p.x,p.y+parkingScene159.contactHeight39()+parkingRigOffset39(THREE,rig,ap159.plan.id,now),p.z));
  rig.rotation.set(0,p.yaw,0);rig.visible=true;
  return p;
 }
 function advanceParking88(dt){""")
    # Bounded lights replace garage-only global directional/hemisphere
    # lighting; otherwise joining the scenes changes daylight in the city.
    rep("const scene=new T.Scene();scene.background=new T.Color(0x101820);\n const cam=new T.PerspectiveCamera(43,1,.1,180);\n scene.add(new T.HemisphereLight(0xd9d8cf,0x4f575d,1.75));\n for(const [x,y,z,k,c] of [[-9,12,15,1.85,0xf4efe2],[12,5,-5,1.25,0xe9e5dc],[0,10,46,.9,0xf5efe0]]){const l=new T.DirectionalLight(c,k);l.position.set(x,y,z);scene.add(l);}",
        """const scene=new T.Scene();
 const cam=new T.PerspectiveCamera(43,1,.1,180);
 for(const y of [2.7,-9.3,-17.3])for(const z of [8,31,48]){const l=new T.PointLight(0xf4efe2,95,13,2);l.position.set(0,y,z);scene.add(l);}""")
    # Queries use native local coordinate boxes regardless of world parent.
    rep("s.updateMatrixWorld(true);\n s.traverse(o=>{", "s.updateWorldMatrix(true,true);\n const inverse90=s.matrixWorld.clone().invert();\n s.traverse(o=>{")
    rep("if(b.isEmpty()||!Number.isFinite(b.min.x))return;", "b.applyMatrix4(inverse90);if(b.isEmpty()||!Number.isFinite(b.min.x))return;")
    rep("rc80.set(origin80,dir80);rc80.near=.015;", "rc80.set(s.localToWorld(origin80),dir80);rc80.near=.015;")
    rep("ray.ray.origin.sub(parkingOrigin159());parkingScene159.scene.updateWorldMatrix(true,true);","parkingScene159.scene.updateWorldMatrix(true,true);")
    # All normal passenger and walking garage drawing now goes through the
    # actual world. The selected car never changes scene parent.
    section(" function renderJoinedGarage86(actor,origin,dt,now,cabinOnly,p=null,plan=null,busy=false){"," function ensureGarage90(){", """ function renderJoinedGarage86(actor,origin,dt,now,cabinOnly,p=null,plan=null,busy=false){
  const g=ensureGarage90(),oldRig=rig.position.clone(),actual=lift145.phase==='basement';
  if(actual)syncGaragePose90(now,p);
  parkingScene159.physicalView90();
  if(!ap159.inPassenger)human119.camera(dt);
  if(ap159.inPassenger)cabinEye71(camera,actor,null,dt);
  else if(window.world159WalkView75===1)avatarFade83(actor,0,true);
  else{
   const anchor=actor.position.clone().add(new THREE.Vector3(0,.30,0)),desired=camera.position.clone();
   const safe=garageClear80(g,anchor.clone().sub(origin),desired.clone().sub(origin)).add(origin);
   camera.position.copy(recoverCamera80(camera,anchor,desired,safe,dt));avatarFade83(actor,camera.position.distanceTo(anchor));
  }
  if(new URLSearchParams(location.search).has('verify86'))garageRigAudit87={
   phase:lift145.phase,garageParent:false,garageAttached:g.parent===scene,rigInWorld:rig.parent===scene,
   sameWorldPosition:rig.position.distanceToSquared(oldRig)<1e-8,sameParent:rig.parent===scene,avatarParent:actor.parent===scene};
  updateTraffic55(dt);updateMap59(dt);renderMain90('garage-walk',dt);
 }
""")
    rep("if(lift145.phase==='basement')advanceParking88(dt);","if(lift145.phase==='basement'){advanceParking88(dt);syncGaragePose90(performance.now());}else {ensureGarage90();parkingScene159.physicalView90();}")
    rep("if(!parkingScene159)parkingScene159=makeAutoParking159(THREE,parkingIds159);\n  apVisible159(true);","ensureGarage90();\n  apVisible159(true);")
    rep("const plan=ap159.plan,p=parkingScene159.pose(plan,ap159.t),busy=", "const plan=ap159.plan,p=parkingScene159.pose(plan,ap159.t);if(lift145.phase==='basement')syncGaragePose90(now,p);const busy=")
    # The earlier separate house/cabin fallback is replaced with a world draw.
    section("   leaveResidence48();exterior40=false;\n   const parent=root.parent,cab=parkingScene159.cabin", "  if(walking&&actor&&(ap159.view==='walk'||ap159.inPassenger)){", """   renderMain90('house-cabin',dt);if(actor)actor.visible=actorVisible;return true;
  }
""")
    # Retain the existing cinematic view positions, but express them in the
    # common world camera. No temporary rig or avatar reparenting.
    section("  try{parkingScene159.scene.environment=scene.environment;parkingScene159.scene.add(rig);","  return true;\n }\n\n let labArmed159=true;", """  const cinematic79=busy&&ap159.view==='follow'&&!ap159.inPassenger&&!ap159.atHouse;
  const localView=parkingScene159.view(p,ap159.view,ap159.angle,ap159.zoom,ap159.walkFloor,cinematic79);
  document.documentElement.classList.toggle('delivery79',cinematic79);
  if(cinematic79){followCamera79(localView,p,dt);garageCamera80(localView,parkingScene159.scene,new THREE.Vector3(p.x,p.y+1.05,p.z),dt);}else deliveryCam79.active=false;
  if(!['overview','mechanism'].includes(ap159.view))parkingScene159.physicalView90();
  if(ap159.view==='overview'){ensureVehicleLink159();localView.position.set(100,32,-38);localView.lookAt(4,-10,26);}
  camera.position.copy(localView.position).add(origin);camera.quaternion.copy(localView.quaternion);
  renderMain90('garage-vehicle',dt);
""")
    rep(" return {scene,cam,carrier,turntable,cradle,emptyDeck,cables,drums,weights,bogies,pose,view,decks,passengerPose,setDisplays,cabin,landings,terminal,contactHeight39:", """ function physicalView90(){b1Gallery.visible=true;entry.visible=true;residentialCeiling.visible=true;b1Surface.visible=true;b1Machine.visible=true;for(const wall of cutawayWalls)wall.visible=true;decks.forEach(d=>d.visible=true);}
 return {scene,cam,carrier,turntable,cradle,emptyDeck,cables,drums,weights,bogies,pose,view,physicalView90,decks,passengerPose,setDisplays,cabin,landings,terminal,contactHeight39:""")
    rep("liftCamera145();restoreOutdoorViewport40();liftUi145();renderOutdoor40(null,performance.now());return true;","liftCamera145();restoreOutdoorViewport40();liftUi145();renderMain90('exterior-exit',dt);return true;")
    # The existing rail path and pallet are real world objects as well.
    rep("const scene=new T.Scene();scene.background=new T.Color(0x151e24);scene.add(new T.HemisphereLight(0xe5edf1,0x56616a,2));const light=new T.DirectionalLight(0xffe9cd,2);light.position.set(8,12,6);scene.add(light);","const scene=new T.Scene();const light=new T.PointLight(0xffe9cd,120,16,2);scene.add(light);")
    rep("const cam=new T.PerspectiveCamera(55,1,.1,210);return {scene,structure,shuttle,cam,points};","const cam=new T.PerspectiveCamera(55,1,.1,210);return {scene,structure,shuttle,cam,points,light};")
    rep("vehicleLink159=makeVehicleLink159(THREE,vehicleLinkPath159(THREE,start));}return vehicleLink159;","vehicleLink159=makeVehicleLink159(THREE,vehicleLinkPath159(THREE,start));}const g=vehicleLink159.scene;g.position.copy(parkingOrigin159());if(g.parent!==scene){g.name='WORLD159 physical vehicle connection';scene.add(g);}return vehicleLink159;")
    section(" function tickVehicleLink159(dt){"," function liftTick145(dt){", """ function tickVehicleLink159(dt){
  const inbound=lift145.phase==='linkIn';lift145.age+=dt;
  const t=Math.min(1,lift145.age/18),u=t*t*(3-2*t),f=inbound?u:1-u,link=ensureVehicleLink159(),origin=parkingOrigin159(),p=vehicleLinkPose159(THREE,link.points,f);
  link.shuttle.position.copy(p);link.light.position.copy(p).add(new THREE.Vector3(0,3,0));
  const yaw=THREE.MathUtils.lerp(lift145.heading,0,THREE.MathUtils.smoothstep(f,0,.15));
  rig.position.copy(origin).add(p);rig.position.y+=.012+parkingRigOffset39(THREE,rig,userGarage58.id,performance.now());
  carYaw=yaw;rig.rotation.set(0,yaw,0);rig.visible=true;
  liftCamera145();renderMain90('vehicle-link',dt);updateMap59(dt);
  liftLabel145.style.display='block';liftLabel145.textContent='車両連絡搬送 '+Math.round(t*100)+'%';
  if(t>=1){lift145.age=0;if(inbound){lift145.phase='basement';apReset159(true);apAlignRig159();liftUi145();}else{lift145.phase='ascending';liftPlace145(liftFloor145,lift145.heading);liftUi145();}}
  return true;
 }
""")
    # The home button is now a map/navigation action, never a different
    # playable world. Keep the old inspection API for diagnostic callers.
    rep("launch.onclick=enter;", """let homeNav90=false;
 window.world159HomeWaypoint90=()=>homeNav90?coords(35.5,17.4,.14):null;
 function guideHome90(){homeNav90=!homeNav90;launch.textContent=homeNav90?'🏠 自宅への案内 ON':'🏠 自宅への案内';const p=coords(35.5,17.4,.14),a=human119.active()?human119.actor()?.position:rig.position;toast(homeNav90?'自宅は現在のワールド内 · 約'+Math.round(a?.distanceTo(p)||0)+'m':'自宅案内を終了');}
 launch.textContent='🏠 自宅への案内';launch.onclick=guideHome90;""")
    rep("apVisible159(false);enter();","guideHome90();")
    rep("function drawActivityMap62(g,xy,w,h){", """function drawActivityMap62(g,xy,w,h){
 const home=window.world159HomeWaypoint90?.();if(home){const [x,y]=xy(home.x,home.z);if(x>=0&&y>=0&&x<w&&y<h){g.fillStyle='#ffe46c';g.fillRect(x-4,y-4,8,8);g.fillText('HOME',x+6,y);}}""")
    # No house-only far plane or fog: the same atmosphere is rendered
    # through windows, on the ring, and on city roads.
    rep("const far=Math.min(oldFar,viewRange51);\n   camera.far=far;camera.updateProjectionMatrix();\n   if(oldFog?.color)fog48.color.copy(oldFog.color);else if(scene.background?.isColor)fog48.color.copy(scene.background);\n   fog48.near=Math.max(85,far*.76);fog48.far=far*.98;scene.fog=fog48;",
        "/* Keep the live world camera far plane and atmosphere unchanged. */")
    # Bounded residence lights follow the shared camera by distance, not a
    # residence-mode flag. Far from home the lights are culled by distance.
    rep("if(s===scene&&ready&&c===camera)updateGrass56(c);","if(s===scene&&ready&&c===camera){updateGrass56(c);window.world120Residence?.refreshWorld90(c.position);}")
    # Legacy diagnostic snapshots still need their local coordinate space.
    # Detachment is restricted to these synchronous QA-only functions.
    rep(" window.world120Residence={enter,leave,load,", """ if(new URLSearchParams(location.search).has('verify72')||new URLSearchParams(location.search).has('verify80')||new URLSearchParams(location.search).has('verify82')){
  for(const name of ['world159Motion72','world159Passages82','world159Camera80']){
   const probe=window[name];if(!probe)continue;
   window[name]=(...args)=>{const g=parkingScene159?.scene;if(!g)return probe(...args);const parent=g.parent,pos=g.position.clone();g.removeFromParent();g.position.set(0,0,0);g.updateMatrixWorld(true);garageCameraCache80.delete(g);
    try{return probe(...args);}finally{g.position.copy(pos);if(parent)parent.add(g);g.updateMatrixWorld(true);garageCameraCache80.delete(g);}};
  }
 }
 if(new URLSearchParams(location.search).has('verify86'))window.world159Lift90=()=>{
  if(!ready||!collision159||!human119.active())return null;
  const actor=human119.actor(),foot=actor.position.clone().add(new THREE.Vector3(0,-1.01,0)),yaw=actor.rotation.y,old={...lift145},oldRig=rig.position.clone(),oldQ=rig.quaternion.clone(),oldCarYaw=carYaw,oldCam=camera.position.clone(),oldCamQ=camera.quaternion.clone(),rows=[];
  try{
   human119.resetToCar();lift145.phase='ascending';lift145.age=0;setLiftLevel145(liftFloor145);liftPlace145(liftFloor145);
   const snap=(name)=>rows.push({name,...lastWorldRender90,image:renderer.domElement.toDataURL('image/png')});
   for(const [name,dt] of [['lift_low90',.6],['lift_mid90',1.5],['lift_surface90',1.9]]){if(!liftTick145(dt))throw Error('Stage90 lift stopped early');snap(name);}
   liftTick145(.6);snap('lift_exit90');
   startVehicleLink159(true);tickVehicleLink159(4);snap('link90');
   return {rows,worldGarage:ensureGarage90().parent===scene,worldLink:ensureVehicleLink159().scene.parent===scene,houseParent:root.parent===scene,rigParent:rig.parent===scene};
  }finally{Object.assign(lift145,old);setLiftLevel145(old.level);rig.position.copy(oldRig);rig.quaternion.copy(oldQ);carYaw=oldCarYaw;camera.position.copy(oldCam);camera.quaternion.copy(oldCamQ);human119.spawnWalk(foot,yaw);liftUi145();}
 };
 window.world120Residence={refreshWorld90:(eye)=>{if(!state.loaded)return;pool.visible=eye.distanceToSquared(root.position)<6400;refreshHouseLights82(eye,performance.now());liftLamp145.position.copy(coords(41.5,7,-2));},enter,leave,load,""")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage90(Path(sys.argv[1]).read_bytes()))
