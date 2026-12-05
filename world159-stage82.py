from pathlib import Path
def stage82(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage82 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    once("const cameraAudit80=",Path(__file__).with_name("world159-motion82.js").read_text()+"\nconst cameraAudit80=")
    # Use a full safe distance when the ray is clear, and keep the
    # existing conservative near-plane clearance when actually obstructed.
    once("Math.max(.06,Math.min(len,best-.12))","Math.max(.06,best>=len-.00001?len:Math.min(len,best-.12))")
    once("if(skip.includes(a)||/^B1 static /i.test(a.name))return;","if(skip.includes(a))return;")
    once("return a.clone().addScaledVector(dir,Math.max(.06,best-.13));",
         "return a.clone().addScaledVector(dir,Math.max(.06,best>=len-.00001?len:best-.13));")
    start=html.index(b"function recoverCamera80(cam,anchor,desired,safe,dt){")
    end=html.index(b"function garageCamera80(",start)
    html=html[:start]+r"""function recoverCamera80(cam,anchor,desired,safe,dt){
 const allowed=anchor.distanceTo(safe),wanted=anchor.distanceTo(desired),prev=camRecovery80.get(cam);
 const state=cameraDistance82(prev&&prev.anchor.distanceToSquared(anchor)<16?prev:null,allowed,wanted,dt);
 camRecovery80.set(cam,{...state,anchor:anchor.clone()});if(allowed<wanted-.10)cameraAudit80.shortened++;
 cameraAudit80.lastDistance=state.distance;
 return desired.clone().sub(anchor).normalize().multiplyScalar(state.distance).add(anchor);
}
""".encode()+html[end:]
    # Preserve the shoulder framing when close instead of looking down at the
    # avatar center. Do not move the target in response to small wall hits.
    once("camera.lookAt(camera.position.distanceTo(actor.position)<1.1?actor.position:human119.cameraTarget41());if(camera.position.distanceTo(actor.position)<.85)actor.visible=false;",
         "camera.lookAt(human119.cameraTarget41());if(camera.position.distanceTo(actor.position)<.38)actor.visible=false;")
    once("cam.lookAt(a);cam.near=.035;","cam.lookAt(a);cam.near=.035;")
    # Install the physically visible, raycastable thresholds before constructing
    # collision grid. No exceptions that allow closed doors to be walked through.
    once("root.updateWorldMatrix(true,true);collision159=createResidenceCollision159(THREE,root,gltf.scene);",
         "root.updateWorldMatrix(true,true);makePassages82(gltf.scene);root.updateWorldMatrix(true,true);collision159=createResidenceCollision159(THREE,root,gltf.scene);")
    once("|entry_floor|entry_join_wood59|step58_\\d+)$/.test(name);",
         "|entry_floor|entry_join_wood59|entry_threshold82|terrace_threshold82|step58_\\d+)$/.test(name);")
    once("if(actor.x>34.35&&actor.x<38.5&&actor.y>15.25&&actor.y<19.55){",
         "if(item.on&&actor.x>34.35&&actor.x<38.5&&actor.y>15.25&&actor.y<19.55){")
    once("o.matrixWorldNeedsUpdate=true;}\n  else{item.on=!item.on;",
         "o.matrixWorldNeedsUpdate=true;entryTrim82(rot);}\n  else{item.on=!item.on;")
    # Opening glass from inside the central path should be allowed once away
    # from the actual moving plane; retain the conservative close guard.
    once("if(d.zone&&actor&&d.zone.containsPoint(actor))return false;d.target=value;",
         "if(d.zone&&actor&&d.zone.containsPoint(actor)&&!(id==='glass'&&value>d.v&&Math.abs(actor.y)>.48))return false;d.target=value;")
    once("if(d.zone&&actor&&d.zone.containsPoint(actor)){d.target=d.v;continue;}",
         "if(d.zone&&actor&&d.zone.containsPoint(actor)&&!(d.id==='glass'&&d.target>d.v&&Math.abs(actor.y)>.48)){d.target=d.v;continue;}")
    # Taller jump, preserve movement input, use full horizontal speed during flight.
    once("jumpPeak42:()=>window.world120Residence?.liftPhase145()==='outside'?.48:.20,",
         "jumpPeak42:()=>window.world120Residence?.liftPhase145()==='outside'?1.05:window.world120Residence?.exploring71?.()?.70:.55,")
    once("airDuration42=.90;","airDuration42=1.08;")
    once("b.addEventListener('pointerdown',e=>{e.stopPropagation();});b.addEventListener('click',e=>{e.stopPropagation();action42(action);});",
         """b.addEventListener('pointerdown',e=>{e.stopPropagation();if(e.pointerType==='touch'){e.preventDefault();b._touch82=performance.now();action42(action);}});b.addEventListener('click',e=>{e.stopPropagation();if(performance.now()-(b._touch82??-Infinity)>650)action42(action);});""")
    # Cabin camera stays on the avatar in the same perspective through the
    # ride. Preserve user-selected first person instead of forcing it.
    once("function cabinEye71(cam,actor,origin=null){",
         "function cabinEye71(cam,actor,origin=null,dt=.0167){if(passengerCamera82(cam,actor,origin,dt))return;")
    once("cabinEye71(camera,actor);","cabinEye71(camera,actor,null,dt);")
    once("cabinEye71(pc,actor,origin);","cabinEye71(pc,actor,origin,dt);")
    # Carry the avatar with the moving floor without resetting stance, animation,
    # movement state or camera on every frame of the lift.
    once("relocateWalk(point){if(state!=='walk'||!mesh)return false;",
         "carryLift82(point){if(state!=='walk'||!mesh)return false;pos.copy(point);mesh.position.set(pos.x,pos.y+1.01,pos.z);return true;},relocateWalk(point){if(state!=='walk'||!mesh)return false;")
    once("if(a)human119.relocateWalk(new THREE.Vector3(a.x,parkingOrigin159().y+ap159.passengerY,a.z));",
         "if(a)human119.carryLift82(new THREE.Vector3(a.x,parkingOrigin159().y+ap159.passengerY,a.z));")
    # Preserve the ride pose through scene transition; don't hide the user
    # avatar due to the regular close-wall rule during a ride.
    once("if(ap159.atHouse||ap159.inPassenger&&ap159.passengerY>4.6){",
         "if(ap159.atHouse||ap159.inPassenger&&ap159.passengerY>homeLift159.height-.04&&ap159.passengerPhase!=='moving'){")
    # Increase normal interior resolution, maintain automatic stabilization.
    once("Math.max(.82,1-s.pressure*.18)","Math.max(.91,1-s.pressure*.09)")
    # Use the actual fixture positions already exported with the residence.
    # Reuse the existing seven-light pool; keep window scenery and shader
    # warmup independent of gaze direction.
    once(" function refreshLights(){",
         r""" let lastRoomLight82=-Infinity;
 const roomLight82={updates:0,active:0};
 function refreshHouseLights82(eye,now,force=false){
  if(!force&&now-lastRoomLight82<300)return;lastRoomLight82=now;
  const local=root.worldToLocal(eye.clone()),floor=local.z>3.8?4:0;
  const list=sources.filter(v=>Array.isArray(v.pos)&&Math.abs(v.pos[2]-floor)<4&&v.world.distanceToSquared(eye)<196).map(v=>({v,d:v.world.distanceToSquared(eye)})).sort((a,b)=>a.d-b.d).slice(0,6);
  for(let i=0;i<lights.length;i++){const l=lights[i],v=list[i]?.v;if(!v){l.intensity=0;continue;}l.position.copy(v.world);l.color.setRGB(...v.color);l.intensity=Math.max(0,Math.min(35,v.intensity*.72));l.distance=Math.min(10,v.range||8);}
  garageLight.intensity=0;roomLight82.active=list.length;roomLight82.updates++;
 }
 function refreshLights(){""")
    once("const oldFar=camera.far,oldFog=scene.fog,oldShadow=renderer.shadowMap.enabled,lampParent=liftLamp145.parent;",
         "const oldFar=camera.far,oldFog=scene.fog,oldShadow=renderer.shadowMap.enabled,lampParent=liftLamp145.parent,oldPool82=pool.visible;")
    once("try{renderer.render(scene,camera);}finally{for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;}\n   const cpu=",
         "pool.visible=true;refreshHouseLights82(camera.position,now,forcedOutside!==null);try{renderer.render(scene,camera);}finally{pool.visible=oldPool82;for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;}\n   const cpu=")
    # Keep residence material captures on exactly the same shader path.
    once("const oldFog=scene.fog,shadow=renderer.shadowMap.enabled,lampParent=liftLamp145.parent,lampPosition=liftLamp145.position.clone(),scissorTest=renderer.getScissorTest();",
         "const oldFog=scene.fog,shadow=renderer.shadowMap.enabled,lampParent=liftLamp145.parent,lampPosition=liftLamp145.position.clone(),scissorTest=renderer.getScissorTest(),oldPool82=pool.visible;")
    once("try{renderer.render(scene,camera);}finally{for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;}\n    warm52.views.push",
         "pool.visible=true;refreshHouseLights82(camera.position,performance.now(),true);try{renderer.render(scene,camera);}finally{pool.visible=oldPool82;for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;}\n    warm52.views.push")
    # Report actual fixture activation, not a new synthetic room model.
    once("home71:{interior81:{...interior81,comparison:comparison81},finish:",
         "home71:{interior81:{...interior81,comparison:comparison81},lighting82:{...roomLight82,sources:sources.length},finish:")
    # Real geometry probe: both sides of both thresholds, with actual
    # floor height and collision test. Door state tested separately in QA.
    once("if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=",
         r"""if(new URLSearchParams(location.search).has('verify82'))window.world159Passages82=()=>{
  if(!ready||!collision159)return null;
  const probes=[],sample=(name,from,to,n)=>{let h=from[2],ok=true,prev=null;const rows=[];
   for(let i=0;i<=n;i++){const t=i/n,x=THREE.MathUtils.lerp(from[0],to[0],t),y=THREE.MathUtils.lerp(from[1],to[1],t),z=collision159.height(x,y,h);
    if(z===null||Math.abs(z-h)>.36){ok=false;rows.push({x,y,z});break;}h=z;const v=new THREE.Vector3(x,y,z);rows.push({x,y,z,blocked:prev?collision159.blocked(prev,v):false});prev=v;}
   probes.push({name,support:ok,rows});
  };
  sample('entry',[34.45,17.4,.134],[36.35,17.4,.14],38);
  sample('terrace',[10.42,.35,0],[10.42,-.85,.115],24);
  let p=null,maxChange=0,safe=true,trace=[];
  for(let i=0;i<150;i++){const allowed=i<25?3.15:i<75?(i%4===0?1.9:2.1):3.15,old=p?.distance;p=cameraDistance82(p,allowed,3.15,1/60);if(p.distance>allowed+.00001)safe=false;if(i>=29&&i<75)maxChange=Math.max(maxChange,Math.abs(p.distance-old));trace.push(p.distance);}
  const actor=human119.actor(),shots=[],walks=[],saved={atHouse:ap159.atHouse,inPassenger:ap159.inPassenger,view:ap159.view,walkFloor:ap159.walkFloor,near:homeAction29.near,hidden:homeMore31.hidden,position:actor?.position.clone(),yaw:actor?.rotation.y,orbitYaw,orbitPitch};
  const entry=homeAction29.items.find(i=>i.name==='entry_door'),glass=homeAction29.items.find(i=>i.id==='glass'),glassDevice=luxury33?.devices.get('glass');
  if(actor&&human119.state==='walk'&&entry&&glass&&glassDevice){
   const oldEntry=entry.on,oldGlass=glassDevice.target;
   function clickItem(item){homeAction29.near=item;homeMore31.hidden=false;return homeActionUse29();}
   function start(a,b){const x=coords(...a),v=coords(...b).sub(x);const yaw=Math.atan2(v.x,v.z);human119.spawnWalk(x,yaw);orbitYaw=yaw-carYaw;orbitPitch=.15;human119.camera(1);}
   function walk(name,a,b,count){start(a,b);const state=human119.motionProbe72('walk',count),p=root.worldToLocal(actor.position.clone());p.z-=1.01;human119.camera(1);const anchor=actor.position.clone().add(new THREE.Vector3(0,.30,0));camera.position.copy(houseCamera80(camera,anchor,camera.position.clone(),.0167));camera.lookAt(human119.cameraTarget41());renderResidence48(actor,performance.now(),true,true);walks.push({name,position:p.toArray(),speed:state.speed});shots.push({name:'passage82_'+name,calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});}
   try{
    ap159.atHouse=true;ap159.inPassenger=false;ap159.view='walk';
    start([34.35,17.4,.134],[36.4,17.4,.14]);
    if(!entry.on)clickItem(entry);
    root.updateWorldMatrix(true,true);
    sample('entry_open',[34.45,17.4,.134],[36.35,17.4,.14],38);
    walk('entry_out',[34.35,17.4,.134],[36.4,17.4,.14],95);
    walk('entry_in',[36.35,17.4,.14],[34.35,17.4,.134],95);
    start([10.42,.9,0],[10.42,-.85,.115]);
    if(glassDevice.target<.99)clickItem(glass);
    for(let i=0;i<20;i++)luxury33.tick(.1,luxuryActor33());
    root.updateWorldMatrix(true,true);
    sample('terrace_open',[10.42,.35,0],[10.42,-.85,.115],24);
    walk('terrace_out',[10.42,.9,0],[10.42,-.85,.115],85);
    walk('terrace_in',[10.42,-.85,.115],[10.42,.9,0],85);
   }finally{
    if(entry.on!==oldEntry){start([32.5,17.4,.134],[34.4,17.4,.134]);clickItem(entry);}
    luxury33.set('glass',oldGlass,null);for(let i=0;i<20;i++)luxury33.tick(.1,null);
    Object.assign(ap159,{atHouse:saved.atHouse,inPassenger:saved.inPassenger,view:saved.view,walkFloor:saved.walkFloor});
    homeAction29.near=saved.near;homeMore31.hidden=saved.hidden;
    human119.spawnWalk(saved.position.clone().add(new THREE.Vector3(0,-1.01,0)),saved.yaw);orbitYaw=saved.orbitYaw;orbitPitch=saved.orbitPitch;human119.camera(1);leaveResidence48();
   }
  }
  const ride=[];
  // Execute the original passengerStep159 transport state machine at 60 Hz,
  // with the actual moving cabin, avatar and passenger camera; capture the
  // same perspective at several heights without using a substituted model.
  if(actor&&human119.state==='walk'&&parkingScene159){
   const old={inPassenger:ap159.inPassenger,atHouse:ap159.atHouse,view:ap159.view,passengerY:ap159.passengerY,passengerFrom:ap159.passengerFrom,passengerTo:ap159.passengerTo,passengerT:ap159.passengerT,passengerClock:ap159.passengerClock,passengerPhase:ap159.passengerPhase,passengerDoor:ap159.passengerDoor,eye:ap159.eye};
   const origin=parkingOrigin159(),oldPos=actor.position.clone(),oldYaw=actor.rotation.y,oldView=window.world159WalkView75,oldOrbit=orbitYaw,oldPitch=orbitPitch;
   try{
    Object.assign(ap159,{inPassenger:true,atHouse:false,view:'passenger',passengerY:0,passengerFrom:0,passengerTo:homeLift159.height,passengerT:0,passengerClock:0,passengerPhase:'closing',passengerDoor:1,eye:false});
    window.world159WalkView75=0;human119.spawnWalk(origin.clone().add(new THREE.Vector3(0,0,52.0)),0);orbitYaw=-carYaw;orbitPitch=.12;
    for(let i=0;i<330;i++){
     passengerStep159(ap159,1/60);
     human119.carryLift82(origin.clone().add(new THREE.Vector3(0,ap159.passengerY,52.0)));
     parkingScene159.passengerPose(ap159.passengerY,ap159.passengerDoor);
     if(i%60!==0&&ap159.passengerPhase!=='idle')continue;
     const pc=parkingScene159.view({x:0,y:0,z:0,yaw:0},'passenger',ap159.angle,ap159.zoom,0);
     passengerCamera82(pc,actor,origin,1/60);pc.aspect=innerWidth/innerHeight;pc.updateProjectionMatrix();
     const parent=actor.parent,pos=actor.position.clone(),visible=actor.visible;
     try{parkingScene159.scene.add(actor);actor.position.sub(origin);renderer.render(parkingScene159.scene,pc);
      const row={name:'lift82_'+ride.length,height:ap159.passengerY,phase:ap159.passengerPhase,visible:actor.visible,camera:pc.position.clone().sub(actor.position).toArray(),calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost()};ride.push(row);shots.push({...row,image:renderer.domElement.toDataURL('image/png')});
     }finally{parent.add(actor);actor.position.copy(pos);actor.visible=visible;}
     if(ap159.passengerPhase==='idle')break;
    }
   }finally{
    Object.assign(ap159,old);parkingScene159.passengerPose(old.passengerY,old.passengerDoor);window.world159WalkView75=oldView;human119.spawnWalk(oldPos.add(new THREE.Vector3(0,-1.01,0)),oldYaw);orbitYaw=oldOrbit;orbitPitch=oldPitch;human119.camera(1);
   }
  }
  return {probes,walks,shots,ride,trim:passage82.trim.length,ramps:passage82.ramps.length,safe,maxChange,trace};
 };
 if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=""")
    return html
