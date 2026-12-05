"""Stage86: shared live pedestrian world and real exterior pointer controls."""
from pathlib import Path

def stage86(src):
    binary=isinstance(src,bytes)
    if binary: src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1: raise ValueError(f'Stage86 anchor {src.count(a)}: {a[:100]}')
        src=src.replace(a,b,1)
    # Canvas inherited inverted DY while overlay supplied screen DY. Normalize
    # at the entry point; the legacy marine-specific branch keeps its convention.
    rep("if(human119?.active()){walkLook83(dx,dy,gain);return;}\n if(!guide118&&!marineMode18&&!diving52&&!transition){driveLook83(dx,dy,gain);return;}",
        "if(human119?.active()){walkLook83(dx,-dy,gain);return;}\n if(!volcanoAssist118&&!marineMode18&&!diving52&&!transition){driveLook83(dx,-dy,gain);return;}")
    # Keep the same screen direction in the legacy water/assist fallback path.
    # dy here is previous screen Y minus new screen Y.
    for old,new in [
        ("aim117.pitch=clamp52(aim117.pitch-dy*gainY,-.64,.64);","aim117.pitch=clamp52(aim117.pitch+dy*gainY,-.64,.64);"),
        ("orbitPitch=clamp52(orbitPitch+dy*gain*.7,-1.55334,1.55334);","orbitPitch=clamp52(orbitPitch-dy*gain*.7,-1.55334,1.55334);"),
        ("orbitPitch=THREE.MathUtils.clamp(orbitPitch+dy*gain*.7,-1.55334,1.55334);","orbitPitch=THREE.MathUtils.clamp(orbitPitch-dy*gain*.7,-1.55334,1.55334);")]:
        rep(old,new)
    old="diveOrbit63.pitch=clamp52(diveOrbit63.pitch+dy*gain*.7,-1.55334,1.55334);"
    assert src.count(old)==2
    src=src.replace(old,old.replace("+dy","-dy"))
    # Single pedestrian movement speed and wheel/pinch zoom indoors and out.
    rep("(window.world120Residence?.exploring71?.()?(run&&stance42==='stand'?3.5:1.55):(run&&stance42==='stand'?5.0:1.85))",
        "(run&&stance42==='stand'?5.0:1.85)")
    rep("canvas.addEventListener('wheel',e=>{e.preventDefault();if(diving52)",
        "canvas.addEventListener('wheel',e=>{e.preventDefault();if(human119?.active()){walkDistance159=clamp52(walkDistance159+e.deltaY*.004,1.85,5.5);return;}if(diving52)")
    rep("function apVisible159(on){if(!on)", """function apVisible159(on){
 const liveWalk=on&&human119.state==='walk'&&(ap159.view==='walk'||ap159.inPassenger)&&!ap159.terminalOpen;
 apView159.style.pointerEvents=liveWalk?'none':'';
 if(!on){guide71.hidden=true;marker71.hidden=true;if(lift145.phase==='outside')liftLabel145.style.display='none';}
 if(!on)""")
    # Keep the actual garage terminal tap working with the same live camera.
    # The original overlay retained a stale miniature parking camera.
    rep("apView159.addEventListener('pointerdown',e=>{", """let walkTap86=null;
 renderer.domElement.addEventListener('pointerdown',e=>{if(apNearTerminal159()&&ap159.view==='walk')walkTap86={id:e.pointerId,x:e.clientX,y:e.clientY};});
 renderer.domElement.addEventListener('pointerup',e=>{
  const tap=walkTap86;walkTap86=null;
  if(!tap||tap.id!==e.pointerId||Math.hypot(e.clientX-tap.x,e.clientY-tap.y)>=7||!apNearTerminal159()||!parkingScene159)return;
  const ray=new THREE.Raycaster();ray.setFromCamera(new THREE.Vector2(e.clientX/innerWidth*2-1,1-e.clientY/innerHeight*2),camera);
  ray.ray.origin.sub(parkingOrigin159());parkingScene159.scene.updateWorldMatrix(true,true);
  if(ray.intersectObject(parkingScene159.terminal,true).length)apOpenTerminal159();
 });
 renderer.domElement.addEventListener('pointercancel',()=>{walkTap86=null;});
 apView159.addEventListener('pointerdown',e=>{""")
    # Do not overwrite direct air aim or apply automatic recenter on release.
    rep("const aimed=!landManual69&&!human119?.active()&&!guide118&&!touchDevice40&&viewSteering117&&aim117.yaw!==null;",
        "const aimed=!human119?.active()&&!guide118&&(marineMode18||diving52)&&!touchDevice40&&viewSteering117&&aim117.yaw!==null;")
    rep("if(!landManual69){orbitYaw=wrap117(orbitYaw+wrap117(-orbitYaw)*(1-Math.exp(-.22*dt)));}",
        "if(marineMode18||diving52){orbitYaw=wrap117(orbitYaw+wrap117(-orbitYaw)*(1-Math.exp(-.22*dt)));}")
    rep("targetPitch=(-verticalVelocity*.006-(aimed?lift117()*.18:0))*flight;",
        "targetPitch=flight>.95&&!guide118&&!transition?clamp52(orbitPitch,-.65,.65):(-verticalVelocity*.006-(aimed?lift117()*.18:0))*flight;")
    rep("camera.lookAt(followAim114.copy(look).addScaledVector(forward,1.5+2.4*airCamera114));",
        "if(marineMode18||diving52||transition)camera.lookAt(followAim114.copy(look).addScaledVector(forward,1.5+2.4*airCamera114));")
    rep("if(!human119?.active()&&!firstPerson&&!indoors)nextExtended?.adjustCamera(camera,rig.position);",
        "if(!human119?.active()&&!firstPerson&&!indoors&&(marineMode18||diving52||transition))nextExtended?.adjustCamera(camera,rig.position);")
    # The original parking scene is offset far beyond the house AABB.
    # Its floor must be queried by its own world transform on every frame.
    rep("function ground83(x,y,z){","""function parkingDomain86(x,y,z){
 const o=parkingOrigin159(),a=x-o.x,b=z-o.z,h=y-o.y;
 return h<2&&h>=-21&&Math.abs(a)<18&&b>=-9&&b<=55.7&&[0,-12,-20].some(f=>Math.abs(h-f)<1.1);
}
function ground83(x,y,z){""")
    rep("if(houseDomain83(p)||ap159.inPassenger){\n  const f=liftGround71(x,y,z);if(f!==undefined)return f;\n  if(p.z<-.6){const parking=parkingGround159(x,y,z);if(parking!==null&&parking!==undefined)return parking;}\n }",
        """const f=liftGround71(x,y,z);if(f!==undefined)return f;
 if(parkingDomain86(x,y,z))return parkingGround159(x,y,z);
 if(p.z<-.6&&houseDomain83(p)){const parking=parkingGround159(x,y,z);if(parking!=null)return parking;}""")
    rep("if(secret36?.inside)return basementFloor145(x,y,z);",
        "if(secret36?.inside){const h=secret36.floor(p.x,p.y,p.z);return h==null?null:coords(p.x,p.y,h).y;}")
    rep("if(houseDomain83(root.worldToLocal(b.clone()))||ap159.inPassenger){const f=liftGround71(b.x,b.y,b.z);if(f!==undefined)return f===null;}",
        """const f=liftGround71(b.x,b.y,b.z);if(f!==undefined)return f===null;
 if(parkingDomain86(a.x,a.y,a.z)||parkingDomain86(b.x,b.y,b.z))return parkingGround159(b.x,b.y,b.z)===null;""")
    rep("if(houseDomain83(la)||houseDomain83(lb)||collision159.height(lb.x,lb.y,lb.z)!==null)return false;",
        "if(houseDomain83(la)||houseDomain83(lb)||collision159.height(la.x,la.y,la.z)!==null||collision159.height(lb.x,lb.y,lb.z)!==null)return false;")
    rep("return ap159.inPassenger||houseDomain83(p)||(p.z<-.6&&parkingGround159(x,y,z)!=null);",
        "return ap159.inPassenger||parkingDomain86(x,y,z)||houseDomain83(p)||(collision159?.height(p.x,p.y,p.z)!=null);")
    # The authored terrace action was placed 1.6m inside the facade.
    # Anchor it to the actual sliding opening/sill so either approach can use it.
    rep("const b=new T.Box3(V(8.9,1.60,.1),V(12.6,2.7,2.1));actions.push({id:'glass'",
        "const b=new T.Box3(V(9.98,-.48,.012),V(10.86,.22,2.1));actions.push({id:'glass'")
    # The irregular pool's bounding rectangle overlaps real terrace flooring.
    # Do not let an AABB classify an actual dry walkable mesh as water.
    rep("function makeLuxury33(T,root,house){","function makeLuxury33(T,root,house,dryFloor86){")
    rep("luxury33=makeLuxury33(THREE,root,house);","luxury33=makeLuxury33(THREE,root,house,(x,y,z)=>collision159?.height(x,y,z));")
    rep("if(poolB&&devices.get('pool')?.v<.999&&b.z<.45&&b.z>-.5&&b.x>poolB.min.x&&b.x<poolB.max.x&&b.y>poolB.min.y&&b.y<poolB.max.y)return true;",
        """if(poolB&&devices.get('pool')?.v<.999&&b.z<.45&&b.z>-.5&&b.x>poolB.min.x&&b.x<poolB.max.x&&b.y>poolB.min.y&&b.y<poolB.max.y){
   const support=dryFloor86?.(b.x,b.y,b.z);
   if(support!=null&&Math.abs(support-b.z)<.36)return false;
   return true;
  }""")
    # An exterior visitor must not depend on the car's lift phase or the indoor
    # view flag to interact with an actual nearby door or furniture.
    rep("smart33.hidden&&!secret36?.busy&&ap159.atHouse&&!ap159.inPassenger&&ap159.view==='walk'",
        "smart33.hidden&&!secret36?.busy&&!!collision159&&!ap159.inPassenger&&ap159.view==='walk'")
    rep("if(!item||!ap159.atHouse||homeMore31.hidden)return false;",
        "if(!item||homeMore31.hidden||human119.state!=='walk')return false;")
    rep("if(!ap159.atHouse||ap159.inPassenger||human119.state!=='walk')endSleep32();",
        "if(ap159.inPassenger||human119.state!=='walk')endSleep32();")
    # Use the same collision-aware person camera from both sides of the wall.
    rep("const hit=sweepQuery62(anchor.toArray(),desired.toArray(),[.13,.13,.13]);\n const safe=anchor.clone().lerp(desired,hit.t);",
        """const a=root.worldToLocal(anchor.clone()),b=root.worldToLocal(desired.clone());
 const near=collision159&&(estateDomain83(a)||houseDomain83(a)||estateDomain83(b)||houseDomain83(b));
 const hit=near?null:sweepQuery62(anchor.toArray(),desired.toArray(),[.13,.13,.13]);
 const localSafe=near?(secret36?.inside?secret36.cameraClear(a,b):null)||collision159.cameraClear(a,b):null;
 let safe=near?coords(localSafe.x,localSafe.y,localSafe.z):anchor.clone().lerp(desired,hit.t);
 if(near&&!houseDomain83(a)&&!houseDomain83(b)){
  const outside=sweepQuery62(anchor.toArray(),desired.toArray(),[.13,.13,.13]);const other=anchor.clone().lerp(desired,outside.t);
  if(other.distanceToSquared(anchor)<safe.distanceToSquared(anchor))safe=other;
 }""")
    # Classify the actor, not the car, and use a single shared world scene
    # even in the underground passenger and garage branches.
    a=src.index("if(human119.state==='walk'&&externalLift83&&lift145.phase==='outside')return apTick159(dt);")
    b=src.index(" if(lift145.phase==='basement'){labNav.hidden=true;",a)
    src=src[:a]+"""if(human119.state==='walk'&&collision159){
  labNav.hidden=true;liftBtn145.style.display='none';liftLabel145.style.display='none';
  const actor=human119.actor(),foot=actor?.position.clone();if(foot)foot.y-=1.01;
  if(foot){
   const p=root.worldToLocal(foot.clone()),garage=parkingDomain86(foot.x,foot.y,foot.z);
   if(ap159.inPassenger||garage){ap159.atHouse=false;return apTick159(dt);}
   const visiting=estateDomain83(p)||houseDomain83(p)||secret36?.inside;
   if(visiting){ap159.atHouse=true;ap159.view='walk';ap159.walkFloor=homeLift159.height;return apTick159(dt);}
   // A pedestrian leaving the estate stays outside even when their car is in B1.
   ap159.atHouse=false;ap159.view='walk';apVisible159(false);return false;
  }
 }
"""+src[b:]
    rep("apVisible159(true);dockDrivePose118();","apVisible159(true);if(human119.state==='walk')ap159.eye=window.world159WalkView75===1;if(!human119.active())dockDrivePose118();")
    # The unified walking renderer returns before the showroom-only cinematic
    # branch. Clear the transfer CSS immediately on completion, so the actual
    # B1 terminal is interactive again and a parked car can be retrieved.
    rep("const plan=ap159.plan,p=parkingScene159.pose(plan,ap159.t),busy=ap159.state==='parking'||ap159.state==='retrieving',parked=ap159.state==='parked';",
        """const plan=ap159.plan,p=parkingScene159.pose(plan,ap159.t),busy=ap159.state==='parking'||ap159.state==='retrieving',parked=ap159.state==='parked';
  if(!busy||ap159.view!=='follow'||ap159.inPassenger||ap159.atHouse){document.documentElement.classList.remove('delivery79');deliveryCam79.active=false;}""")
    # Same renderer, camera and world coordinates for the actual cabin and B1/B2/B3.
    # Keep standalone garage scene for deliberate showroom/vehicle cinematic modes.
    rep("   leaveResidence48();exterior40=false;\n   const parent=root.parent,cab=parkingScene159.cabin",
        """   if(actor&&walking){renderJoinedGarage86(actor,origin,dt,now,true);actor.visible=actorVisible;return true;}
   leaveResidence48();exterior40=false;
   const parent=root.parent,cab=parkingScene159.cabin""")
    rep("  try{parkingScene159.scene.environment=scene.environment;parkingScene159.scene.add(rig);",
        """  if(walking&&actor&&(ap159.view==='walk'||ap159.inPassenger)){
   renderJoinedGarage86(actor,origin,dt,now,false,p,plan,busy);actor.visible=actorVisible;return true;
  }
  try{parkingScene159.scene.environment=scene.environment;parkingScene159.scene.add(rig);""")
    rep(" function apTick159(dt){", """ function renderJoinedGarage86(actor,origin,dt,now,cabinOnly,p=null,plan=null,busy=false){
  const g=parkingScene159.scene,oldParent=g.parent,oldPos=g.position.clone(),oldRigPos=rig.position.clone(),oldRigQ=rig.quaternion.clone(),oldRigVisible=rig.visible,oldRigParent=rig.parent;
  // Attach at its true world coordinates; never move the avatar or switch cameras.
  try{
   human119.camera(dt);
   if(ap159.inPassenger){cabinEye71(camera,actor,null,dt);}
   else if(window.world159WalkView75===1){avatarFade83(actor,0,true);}
   else{
    const anchor=actor.position.clone().add(new THREE.Vector3(0,.30,0));
    // Query the cached static meshes in their native local coordinate frame.
    const desired=camera.position.clone(),safe=garageClear80(g,anchor.clone().sub(origin),desired.clone().sub(origin)).add(origin);
    camera.position.copy(recoverCamera80(camera,anchor,desired,safe,dt));camera.lookAt(human119.cameraTarget41());avatarFade83(actor,camera.position.distanceTo(anchor));
   }
   scene.add(g);g.position.copy(origin);
   if(p&&!cabinOnly){g.add(rig);rig.visible=Math.abs(p.y-ap159.walkFloor)<.5;rig.position.set(p.x,p.y+parkingScene159.contactHeight39()+parkingRigOffset39(THREE,rig,plan.id,now),p.z);rig.rotation.set(0,p.yaw,0);}
   g.updateWorldMatrix(true,true);
   camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
   restoreOutdoorViewport40();updateTraffic55(dt);updateMap59(dt);
   renderer.render(scene,camera);
  }finally{
   if(oldRigParent&&rig.parent!==oldRigParent)oldRigParent.add(rig);rig.position.copy(oldRigPos);rig.quaternion.copy(oldRigQ);rig.visible=oldRigVisible;
   if(oldParent)oldParent.add(g);else g.removeFromParent();g.position.copy(oldPos);g.updateWorldMatrix(true,true);
  }
 }
 function apTick159(dt){""")
    # Do not snap pitch or heading on a boundary. First-person uses the same
    # camera used in the rest of the world, without a lookAt override.
    rep("else if(ap159.eye){const a=carYaw+orbitYaw,pitch=",
        "else if(ap159.eye||window.world159WalkView75===1){const a=carYaw+orbitYaw,pitch=")
    rep("jumpPeak42:()=>window.world120Residence?.liftPhase145()==='outside'?1.05:window.world120Residence?.exploring71?.()?.70:.55,",
        "jumpPeak42:()=>1.05,")
    # All pedestrian third-person views share the same eye-to-camera collision
    # function. No special indoor camera pitch conversion.
    rep("const anchor80=actor.position.clone().add(new THREE.Vector3(0,.30,0));camera.position.copy(houseCamera80(camera,anchor80,camera.position.clone(),dt));camera.lookAt(human119.cameraTarget41());avatarFade83(actor,camera.position.distanceTo(anchor80));",
        "worldCamera83(actor,dt);")
    # Walking through the cabin and using the explicit exit button must not
    # reorient the camera. Keep the normal shoulder target for third person.
    rep("const target=anchor.clone();if(origin)target.sub(origin);cam.lookAt(target);",
        "cam.quaternion.copy(camera.quaternion);")
    rep("orbitYaw=Math.atan2(dir.x,dir.z)-carYaw;orbitPitch=.16;human119.camera(1);clearInput41();return true;",
        "human119.camera(1);clearInput41();return true;")
    # Wall avoidance may shorten the camera position, but must not replace
    # the directional input with a new lookAt angle. This caused apparent
    # inversion and jumps whenever the shoulder camera approached a wall.
    old="camera.position.copy(recoverCamera80(camera,anchor,desired,safe,dt));camera.lookAt(human119.cameraTarget41());avatarFade83(actor,camera.position.distanceTo(anchor));"
    assert src.count(old)==2
    src=src.replace(old,old.replace("camera.lookAt(human119.cameraTarget41());",""))
    # Existing camera regression previously found zero walls because the B1
    # walls are instanced. Test the actual transformed instance boxes, not
    # the bounding rectangle of the entire instanced group.
    rep("const candidates=index.items.filter(({o,b})=>{const z=b.getSize(new THREE.Vector3());return visible80(o)&&!o.isInstancedMesh&&z.y>2&&Math.min(z.x,z.z)<.55&&Math.max(z.x,z.z)>2;});",
        """const candidates=[];
  const bounds80=(o,b)=>{const z=b.getSize(new THREE.Vector3());if(z.y>2&&Math.min(z.x,z.z)<.55&&Math.max(z.x,z.z)>2)candidates.push({o,b});};
  for(const {o,b} of index.items){
   if(!visible80(o))continue;
   if(!o.isInstancedMesh){bounds80(o,b);continue;}
   if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();
   const mat=new THREE.Matrix4();
   for(let i=0;i<o.count;i++){o.getMatrixAt(i,mat);mat.premultiply(o.matrixWorld);bounds80(o,o.geometry.boundingBox.clone().applyMatrix4(mat));}
  }""")
    # Gate for direct, bidirectional door interactions, in both parking phases.
    rep(" if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=()=>{", """ if(new URLSearchParams(location.search).has('verify86'))window.world159Seam86=()=>{
  if(!ready||!collision159||human119.state!=='walk')return null;
  const actor=human119.actor(),old={phase:lift145.phase,atHouse:ap159.atHouse,view:ap159.view,walkFloor:ap159.walkFloor,passenger:ap159.inPassenger,orbitYaw,orbitPitch,walkView:window.world159WalkView75,pos:actor.position.clone().add(new THREE.Vector3(0,-1.01,0)),yaw:actor.rotation.y};
  const rows=[],shots=[],terraceProbe=[],entry86=homeAction29.items.find(i=>i.kind==='door'),glass86=luxury33.devices.get('glass'),entryState86=entry86?.on,glassState86=glass86?.target;
  const snap=(name)=>{human119.camera(1);worldCamera83(actor,.0167);renderResidence48(actor,performance.now(),true,false);shots.push({name,image:renderer.domElement.toDataURL('image/png'),calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost()});};
  const walk=(name,a,b,frames)=>{const start=coords(...a),dir=coords(...b).sub(start),yaw=Math.atan2(dir.x,dir.z);human119.spawnWalk(start,yaw);orbitYaw=yaw-carYaw;orbitPitch=.15;ap159.view='walk';homeActionUpdate29();const result=human119.motionProbe72('walk',frames);const point=root.worldToLocal(actor.position.clone());point.z-=1.01;rows.push({name,point:point.toArray(),speed:result.speed});snap(name);};
  try{
   window.world159WalkView75=0;lift145.phase='outside';ap159.inPassenger=false;ap159.atHouse=false;ap159.view='walk';ap159.walkFloor=homeLift159.height;
   const door=homeAction29.items.find(i=>i.kind==='door'),glass=homeAction29.items.find(i=>i.id==='glass'),closed=door?.on===false;
   const start=coords(35.5,17.4,.28);human119.spawnWalk(start,0);homeActionUpdate29();
   const fromOutside=homeAction29.nearby.includes(door);if(fromOutside&&!door.on){homeAction29.near=door;homeActionUse29();}
   const opened=door?.on===true;
   walk('entry_from_world86',[36.1,17.4,.14],[33.9,17.4,.1344],105);
   walk('entry_to_world86',[33.95,17.4,.1344],[36.2,17.4,.14],105);
   let glassNearby=false,glassOpened=false,glassClosedBlocks=false;
   if(glass){const d=luxury33.devices.get('glass');human119.spawnWalk(coords(10.42,-.85,.115),0);homeActionUpdate29();
    glassNearby=homeAction29.nearby.includes(glass);
    glassClosedBlocks=collision159.blocked(new THREE.Vector3(10.42,-.45,.115),new THREE.Vector3(10.42,.35,0));
    if(glassNearby&&d.target<.99){homeAction29.near=glass;homeActionUse29();}
    for(let i=0;i<100;i++)luxury33.tick(.02,luxuryActor33());root.updateWorldMatrix(true,true);glassOpened=d.v>.999;
    for(let y=-.85;y<=.91;y+=.05){const a=new THREE.Vector3(10.42,y,.10),b=a.clone();b.y+=.04;const h=collision159.height(a.x,a.y,a.z);terraceProbe.push({y,h,blocked:collision159.blocked(a,b),luxury:luxury33.blocked(a,b),world:walkBlocked83(coords(a.x,a.y,a.z),coords(b.x,b.y,b.z))});}
   }
   walk('terrace_from_world86',[10.42,-.85,.115],[10.42,.40,0],85);
   walk('terrace_to_world86',[10.42,.90,0],[10.42,-.85,.115],85);
   const o=parkingOrigin159();lift145.phase='basement';ap159.walkFloor=0;ap159.atHouse=false;human119.spawnWalk(o.clone().add(new THREE.Vector3(0,0,17)),0);orbitYaw=-carYaw;
   const garageBefore=actor.position.clone(),run=human119.motionProbe72('run',60),garageDistance=actor.position.distanceTo(garageBefore);
   ap159.lastFrame=-Infinity;apTick159(.0167);shots.push({name:'garage_world86',image:renderer.domElement.toDataURL('image/png'),calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost()});
   return {closed,fromOutside,opened,glassNearby,glassOpened,glassClosedBlocks,terraceProbe,rows,garageDistance,runSpeed:run.speed,shots};
  }finally{
   if(entry86&&entry86.on!==entryState86){human119.spawnWalk(coords(32.5,17.4,.1344),0);homeAction29.near=entry86;homeMore31.hidden=false;homeActionUse29();}
   if(glass86){luxury33.set('glass',glassState86,null);for(let i=0;i<20;i++)luxury33.tick(.1,null);}
   Object.assign(ap159,{atHouse:old.atHouse,view:old.view,walkFloor:old.walkFloor,inPassenger:old.passenger});lift145.phase=old.phase;human119.spawnWalk(old.pos,old.yaw);orbitYaw=old.orbitYaw;orbitPitch=old.orbitPitch;window.world159WalkView75=old.walkView;leaveResidence48();
  }
 };
 if(new URLSearchParams(location.search).has('verify86'))window.world159Input86=(mode)=>{
  if(!ready||!collision159)return null;
  if(['outside','house','garage','car','outsideEye','houseEye'].includes(mode)){
   // Choose an actual dry drive mesh, not a hard-coded sea position.
   let road=null;
   for(let d=0;d<=160&&!road;d+=10)for(const [x,z] of [[-350+d,215],[-350-d,215],[-350,215+d],[-350,215-d]]){
    const ground=probeDrivePoint11(x,.69,z);
    if(ground!=null&&!waterAt52(x,z)){road=new THREE.Vector3(x,ground-.69,z);break;}
   }
   if(!road)throw Error('No dry outdoor road for camera verification');
   lift145.phase='outside';ap159.atHouse=false;ap159.inPassenger=false;ap159.view='walk';apVisible159(false);window.world159WalkView75=0;
   if(mode==='house'||mode==='houseEye'){human119.spawnWalk(coords(10.42,1.70,0),0);ap159.atHouse=true;ap159.walkFloor=homeLift159.height;apVisible159(true);}
   else if(mode==='garage'){lift145.phase='basement';ap159.walkFloor=0;human119.spawnWalk(parkingOrigin159().clone().add(new THREE.Vector3(0,0,17)),0);apVisible159(true);}
   else if(mode==='car'){human119.resetToCar();dockDrivePose118();rig.position.copy(road).y+=.69;carYaw=0;rig.rotation.set(0,0,0);}
   else{dockDrivePose118();rig.position.copy(road).add(new THREE.Vector3(5,.69,0));human119.spawnWalk(road,0);}
   orbitYaw=-carYaw;orbitPitch=.15;walkDistance159=3.15;if(mode.endsWith('Eye'))window.world159WalkView75=1;
  }
  const el=document.elementFromPoint(innerWidth*.65,innerHeight*.45);
  const foot=human119.active()?human119.actor()?.position:rig.position;
  return {pitch:orbitPitch,renderPitch:camera.getWorldDirection(new THREE.Vector3()).y,frame:renderer.info.render.frame,legacyLift:liftLabel145.style.display!=='none',homeGuide:!guide71.hidden,wet:!!waterAt52(foot.x,foot.z),marine:marineMode18,swimming:!!human119.snapshot().swimming,zoom:walkDistance159,yaw:carYaw+orbitYaw,heading:carYaw,view:ap159.view,atHouse:ap159.atHouse,actor:human119.state,target:el?.id||el?.tagName,width:innerWidth,height:innerHeight};
 };
 if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=()=>{""")
    return src.encode() if binary else src

if __name__=='__main__':
 import sys
 p=Path(sys.argv[1]);Path(sys.argv[2]).write_bytes(stage86(p.read_bytes()))
