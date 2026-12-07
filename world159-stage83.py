"""WORLD159 Stage83: continuous pedestrian support, seat interactions, camera and drive response."""
from pathlib import Path

def stage83(src):
    binary=isinstance(src,bytes)
    if binary: src=src.decode("utf-8")
    def rep(a,b):
        nonlocal src
        n=src.count(a)
        if n!=1: raise ValueError(f'Stage83 anchor {n}: {a[:150]}')
        src=src.replace(a,b,1)
    # One drag convention, in screen pixels, shared by the outdoor canvas and residence overlay.
    rep('<input id="sensitivity" type="range" min="1" max="20" value="12" />','<input id="sensitivity" type="range" min="1" max="20" value="12" /><label><input id="cameraX83" type="checkbox"> 左右の視点方向を反転</label><label><input id="cameraY83" type="checkbox"> 上下の視点方向を反転</label>')
    rep("function landYaw69(speed,steer,dt,garage=false){", """function dragLook83(dx,dy,gain){return {yaw:-dx*gain*(document.getElementById('cameraX83')?.checked?-1:1),pitch:dy*gain*.8*(document.getElementById('cameraY83')?.checked?-1:1)};}
function cameraDragGain83(e){return sensitivity*(e.pointerType==='touch'?Math.PI/(Math.max(360,innerWidth)*6):.00115);}
let landViewInitialized83=false,walkSinceDrive83=false;
function initialDriveView83(walking,land){
 if(walking){walkSinceDrive83=true;return null;}
 if(!land)return null;
 if(!landViewInitialized83||walkSinceDrive83){landViewInitialized83=true;walkSinceDrive83=false;return (-20*Math.PI/180);}
 return null;
}
function driveLook83(dx,dy,gain){
 const v=dragLook83(dx,dy,gain);carYaw=wrap117(carYaw+v.yaw);
 orbitPitch=clamp52(orbitPitch+v.pitch,-1.55334,1.55334);rig.rotation.y=carYaw;
 aim117.yaw=carYaw;aim117.turnRate=0;lastDriveLook69=performance.now();
 if(flight>.95&&!transition)rig.rotation.x=clamp52(orbitPitch,-.65,.65);
}
function walkLook83(dx,dy,gain){const v=dragLook83(dx,dy,gain);orbitYaw=wrap117(orbitYaw+v.yaw);orbitPitch=clamp52(orbitPitch+v.pitch,-1.55334,1.55334);}
function landYaw69(speed,steer,dt,garage=false){""")
    rep(""" if(v<.02)return 0;
 // Bicycle-like curvature at parking speeds, tapered to a stable
 // maximum lateral acceleration at road speeds.
 const curvature=garage?.42:.32;
 const grip=garage?3.0:6.2;
 const rate=Math.min(v*curvature,garage?1.65:1.45,grip/Math.max(v,.1));
 return -steer*rate*dt*Math.sign(speed);""",""" // Immediate low-speed steering; taper at speed instead of introducing input delay.
 if(v<.02)return 0;
 const rate=Math.min(v*(garage?.50:.40),garage?2.0:1.85,(garage?3.0:6.2)/Math.max(v,.1));
 return -steer*rate*dt*Math.sign(speed);""")
    rep("if(human119?.active()){orbitYaw=wrap117(orbitYaw-dx*gain);orbitPitch=clamp52(orbitPitch+dy*gain*.8,-1.55334,1.55334);return;}","if(human119?.active()){walkLook83(dx,dy,gain);return;}\n if(!guide118&&!marineMode18&&!diving52&&!transition){driveLook83(dx,dy,gain);return;}")
    rep("if(!landManual69||performance.now()-lastDriveLook69>1100){const k=landManual69&&Math.abs(moveSpeed)>1?1.65:.22;orbitYaw=wrap117(orbitYaw+wrap117(-orbitYaw)*(1-Math.exp(-k*dt)));}","if(!landManual69){orbitYaw=wrap117(orbitYaw+wrap117(-orbitYaw)*(1-Math.exp(-.22*dt)));}")
    rep("const aimed=!human119?.active()&&!guide118&&!touchDevice40&&viewSteering117&&aim117.yaw!==null;const landManual69=!human119?.active()&&!guide118&&!marineMode18&&!diving52&&!transition&&flight<.015;","const landManual69=!human119?.active()&&!guide118&&!marineMode18&&!diving52&&!transition&&flight<.015;const aimed=!landManual69&&!human119?.active()&&!guide118&&!touchDevice40&&viewSteering117&&aim117.yaw!==null;const initialView83=initialDriveView83(human119?.state==='walk',landManual69);if(initialView83!==null)orbitYaw=initialView83;if(!human119?.active()&&!guide118&&!marineMode18&&!diving52&&!transition&&flight>.95){const pitch83=clamp52(orbitPitch,-.65,.65);rig.rotation.x=pitch83;rig.position.y=Math.max(0,rig.position.y-Math.sin(pitch83)*Math.abs(moveSpeed)*dt);}")
    rep("if(ap159.view==='walk'||ap159.inPassenger){orbitYaw-=(e.clientX-ap159.drag.x)*.007;orbitPitch=THREE.MathUtils.clamp(orbitPitch+(e.clientY-ap159.drag.y)*.005,-1.55334,1.55334);}else ap159.angle-=(e.clientX-ap159.drag.x)*.007;","if(ap159.view==='walk'||ap159.inPassenger){walkLook83(e.clientX-ap159.drag.x,e.clientY-ap159.drag.y,cameraDragGain83(e));}else ap159.angle-=(e.clientX-ap159.drag.x)*.007;")
    # Rest is not input suspension; a movement input stands at the original safe floor point.
    rep("if(window.world120Residence?.seated75?.()){pressed.clear();walkVelocity29.set(0,0,0);return;}","""if(window.world120Residence?.seated75?.()){
 const stick83=game.walkInput?.();const wantsMove83=[...pressed].some(k=>/^(Key[WASD]|Arrow(Up|Down|Left|Right))$/.test(k))||Math.hypot(stick83?.x||0,stick83?.z||0)>.12;
 if(game.allowed()&&wantsMove83)window.world120Residence.standFromSeat83();else{walkVelocity29.set(0,0,0);seatPose75();return;}}
""")
    rep("if(swimming55){if(action==='crouch')", "if(window.world120Residence?.seated75?.())window.world120Residence.standFromSeat83();\n  if(swimming55){if(action==='crouch')")
    rep("articulated75(p,m,{seat:1});updateMesh(p);return true;","articulated75(p,m,{seat:1,reach:Math.max(0,Math.sin(Math.PI*T.MathUtils.clamp((reachUntil75-performance.now())/650,0,1)))});updateMesh(p);return true;")
    rep("distance=window.world120Residence?.exploring71?.()?Math.min(2.25,game.walkDistance?.()??3.15):(game.walkDistance?.()??3.15);","distance=game.walkDistance?.()??3.15;")
    # Material opacity belongs only to the actual person, not scenery.
    rep("function walkLook83(dx,dy,gain){", """const avatarMaterials83=new WeakMap();
function avatarFade83(actor,distance,first=false){
 if(!actor?.isMesh)return;
 let list=avatarMaterials83.get(actor);
 if(!list||list.source!==actor.material){
  const source=actor.material;const mats=(Array.isArray(source)?source:[source]).filter(Boolean);
  list={source,states:mats.map(m=>({m,opacity:m.opacity,transparent:m.transparent,depthWrite:m.depthWrite}))};avatarMaterials83.set(actor,list);
 }
 const a=first?0:THREE.MathUtils.smoothstep(distance,.28,1.35);
 for(const {m,opacity,transparent,depthWrite} of list.states){
  const fade=a<.999;if(m.transparent!==(transparent||fade)){m.transparent=transparent||fade;m.needsUpdate=true;}
  m.opacity=opacity*a;m.depthWrite=fade?false:depthWrite;
 }
}
function walkLook83(dx,dy,gain){""")
    rep("if(state!=='walk'||!mesh)return;\n const a=game.cameraYaw()", "if(state!=='walk'||!mesh)return;\n const a=game.cameraYaw()")
    # Common world queries; residence may return undefined (outside domain) vs null (no floor).
    rep("walkBlocked:(a,b)=>{const residence=window.world120Residence;if(residence?.liftPhase145()==='basement')return residence.residenceWalkBlocked159(a,b);return sweepQuery62([a.x,a.y+.9,a.z],[b.x,b.y+.9,b.z],[.20,.60,.20]).t<1;},",
        "walkBlocked:(a,b)=>{const residence=window.world120Residence;const local=residence?.walkBlocked83(a,b);return local===undefined?worldWalkBlocked83(a,b):local;},")
    rep("ground:(x,y,z)=>{if(window.world120Residence?.liftPhase145()==='basement')return window.world120Residence.basementFloor145(x,y,z);const r=probeDrivePoint11(x,y+.69,z);if(r!==null)return r-.69;const local=estateGroundFix(x,z);if(local!==null&&!world108?.underground(x,z))return local;if(waterAt52(x,z))return null;const h=joinedHeight36E(x,z);return Number.isFinite(h)?Math.max(0,h):null;}",
        "ground:(x,y,z)=>{const local=window.world120Residence?.ground83(x,y,z);return local===undefined?worldGround83(x,y,z):local;}")
    rep("// WORLD120: the residence uses the existing scene, renderer and original fleet.", """function worldGround83(x,y,z){
 const local=estateGroundFix(x,z);if(local!==null&&!world108?.underground(x,z)&&Math.abs(local-y)<.65)return local;
 const r=probeDrivePoint11(x,y+.69,z);if(r!==null)return r-.69;
 if(local!==null&&!world108?.underground(x,z))return local;
 if(waterAt52(x,z))return null;const h=joinedHeight36E(x,z);return Number.isFinite(h)?Math.max(0,h):null;
}
function worldWalkBlocked83(a,b){return sweepQuery62([a.x,a.y+.9,a.z],[b.x,b.y+.9,b.z],[.20,.60,.20]).t<1;}
// WORLD120: the residence uses the existing scene, renderer and original fleet.""")
    rep("if(window.world120Residence?.liftPhase145()==='basement')return null;const w=waterAt52(x,z);",
        "if(window.world120Residence?.waterBlocked83(x,y,z))return null;const w=waterAt52(x,z);")
    rep("if(!items.length||homeAction29.rest){homeMenuClose46();return;}","if(!items.length||homeAction29.rest?.kind==='bed'){homeMenuClose46();return;}")
    rep("if(homeAction29.rest){homeMenuClose46();homeActionButton29.textContent=(homeAction29.rest.kind==='bed'?'起きる':'立ち上がる')+' · F';homeActionButton29.hidden=false;homeMore31.hidden=true;return;}const a=root.worldToLocal(actor.position.clone());a.z-=1.01;",
        """if(homeAction29.rest?.kind==='bed'){homeMenuClose46();homeActionButton29.textContent='起きる · F';homeActionButton29.hidden=false;homeMore31.hidden=true;return;}
 const seated83=homeAction29.rest?.kind==='seat',a=homeActor83(actor);""")
    rep("for(const item of homeAction29.items){if(secret36?.inside", "for(const item of homeAction29.items){if(seated83&&['seat','bed'].includes(item.kind))continue;if(secret36?.inside")
    rep("if(d>1.1)continue;const probe=", "if(d>(seated83?1.65:1.1))continue;const probe=")
    rep("if(item.kind!=='door'&&item.kind!=='luxury'&&item.kind!=='secret36'&&collision159?.blocked(a,a.clone().lerp(probe,.25)))continue;","if(!seated83&&item.kind!=='door'&&item.kind!=='luxury'&&item.kind!=='secret36'&&collision159?.blocked(a,a.clone().lerp(probe,.25)))continue;")
    rep("homeActionButton29.hidden=true;if(item)homeActionButton29.textContent=homeLabel46(item)+' · F';homeMenuRefresh46();","homeActionButton29.hidden=!seated83;if(seated83)homeActionButton29.textContent='立ち上がる · F';else if(item)homeActionButton29.textContent=homeLabel46(item)+' · F';homeMenuRefresh46();")
    rep("if(homeAction29.rest){endSleep32();clearInput41();return true;}const item=homeAction29.near;","if(homeAction29.rest?.kind==='bed'){endSleep32();clearInput41();return true;}const item=homeAction29.near;")
    rep("homeActionUpdate29();if(homeActionUse29())homeActionUpdate29();};\n\n const lift145", "homeActionUpdate29();if(homeAction29.rest){endSleep32();clearInput41();homeActionUpdate29();}else if(homeActionUse29())homeActionUpdate29();};\n\n const lift145")
    rep("else if(homeAction29.rest)homeActionUse29();else if(apNearLift159())","else if(homeAction29.rest){endSleep32();clearInput41();homeActionUpdate29();}else if(apNearLift159())")
    rep("&&!homeAction29.rest&&$('settings')","&&homeAction29.rest?.kind!=='bed'&&$('settings')")
    rep("const p=root.worldToLocal(a.position.clone());p.z-=1.01;return p;};","return homeActor83(a);};")
    rep("function endSleep32(){","""function homeActor83(actor){
 if(homeAction29.rest?.kind==='seat'){const i=homeAction29.rest;return new THREE.Vector3(i.center.x,i.center.y,i.b.min.z);}
 const p=root.worldToLocal(actor.position.clone());p.z-=1.01;return p;
}
function standFromSeat83(){if(homeAction29.rest?.kind!=='seat')return false;endSleep32();return true;}
function endSleep32(){""")
    # Ground and collision domain is location based, not scene-mode based.
    rep("function basementFloor145(x,y,z){", """let externalLift83=false;
function houseDomain83(p){return p.z<-.6?p.x>=-6&&p.x<=47&&p.y>=-4&&p.y<=42&&p.z>=-8:p.x>=0&&p.x<=34.80&&p.y>=0&&p.y<=28&&p.z<12;}
function estateDomain83(p){return p.x>=-15&&p.x<=90&&p.y>=-30&&p.y<=105&&p.z>=-1.5&&p.z<20;}
function ground83(x,y,z){
 const p=root.worldToLocal(new THREE.Vector3(x,y,z));
 if(houseDomain83(p)||ap159.inPassenger){
  const f=liftGround71(x,y,z);if(f!==undefined)return f;
  if(p.z<-.6){const parking=parkingGround159(x,y,z);if(parking!==null&&parking!==undefined)return parking;}
 }
 if(!collision159)return undefined;
 if(secret36?.inside)return basementFloor145(x,y,z);
 if(!estateDomain83(p)&&!houseDomain83(p))return undefined;
 const h=luxury33?.deckHeight(p.x,p.y,p.z)??collision159.height(p.x,p.y,p.z);
 if(h!==null&&h!==undefined)return coords(p.x,p.y,h).y;
 // Never bridge interior holes, stairs or lower floors with landscape.
 if(houseDomain83(p)&&!outdoorSupport40(new THREE.Vector3(x,y+1.01,z)))return null;
 return undefined;
}
function walkBlocked83(a,b){
 if(houseDomain83(root.worldToLocal(b.clone()))||ap159.inPassenger){const f=liftGround71(b.x,b.y,b.z);if(f!==undefined)return f===null;}
 if(!collision159)return undefined;
 const la=root.worldToLocal(a.clone()),lb=root.worldToLocal(b.clone());
 if(secret36?.inside)return secret36.blocked(la,lb);
 if(!estateDomain83(la)&&!estateDomain83(lb)&&!houseDomain83(la)&&!houseDomain83(lb))return undefined;
 if(secret36?.blocked(la,lb)||luxury33?.blocked(la,lb)||collision159.blocked(la,lb))return true;
 // A valid parking floor must not bypass wall collision checks.
 if(lb.z<-.6&&houseDomain83(lb)&&parkingGround159(b.x,b.y,b.z)!=null)return false;
 // Actual house mesh governs entry; world obstacles govern the open terrain.
 if(houseDomain83(la)||houseDomain83(lb)||collision159.height(lb.x,lb.y,lb.z)!==null)return false;
 return undefined;
}
function waterBlocked83(x,y,z){const p=root.worldToLocal(new THREE.Vector3(x,y,z));return ap159.inPassenger||houseDomain83(p)||(p.z<-.6&&parkingGround159(x,y,z)!=null);}
function basementFloor145(x,y,z){""")
    # Render house using common game camera even when arrival is from the outside road.
    rep("if(lift145.phase==='basement'){labNav.hidden=true;", """if(human119.state==='walk'&&externalLift83&&lift145.phase==='outside')return apTick159(dt);
 if(human119.state==='walk'&&!ap159.inPassenger&&lift145.phase==='outside'&&collision159){
  const actor=human119.actor(),p=actor?root.worldToLocal(actor.position.clone()):null;if(p)p.z-=1.01;
  const visiting=!!p&&(houseDomain83(p)||estateDomain83(p)&&collision159.height(p.x,p.y,p.z)!==null);
  if(visiting){ap159.atHouse=true;ap159.view='walk';return apTick159(dt);}
  if(ap159.atHouse){ap159.atHouse=false;}
 }
 if(lift145.phase==='basement'){labNav.hidden=true;""")
    rep("return lift145.phase!=='basement'||(!state.active&&", "return lift145.phase!=='basement'&&!ap159.atHouse&&!externalLift83||(!state.active&&")
    rep("apCloseTerminal159();ap159.inPassenger=true;ap159.atHouse=false;ap159.view='passenger';liftWalkAudit71.entries++;","apCloseTerminal159();if(lift145.phase==='outside')externalLift83=true;ap159.inPassenger=true;ap159.atHouse=false;ap159.view='passenger';liftWalkAudit71.entries++;")
    rep("ap159.walkFloor=f;ap159.inPassenger=false;ap159.atHouse=top;ap159.view='walk';liftWalkAudit71.exits++;","ap159.walkFloor=f;ap159.inPassenger=false;ap159.atHouse=top;if(top)externalLift83=false;ap159.view='walk';liftWalkAudit71.exits++;")
    rep("function parkingCanMount159(){return lift145.phase!=='basement'||","function parkingCanMount159(){return lift145.phase!=='basement'||")
    # Fix the reduction to actual avatar eye target rather than distance from hip.
    rep("if(camera.position.distanceTo(actor.position)<.38)actor.visible=false;","avatarFade83(actor,camera.position.distanceTo(anchor80));")
    rep("if(pc.position.distanceTo(target80)<.72)actor.visible=false;","avatarFade83(actor,pc.position.distanceTo(target80));")
    old="""const eye=coords(c.x,c.y,item.b.max.z+.76),a=carYaw+orbitYaw,pitch=THREE.MathUtils.clamp(-orbitPitch,-1.55334,1.55334);
 if(ap159.eye){camera.position.copy(eye);camera.lookAt(eye.clone().add(new THREE.Vector3(Math.sin(a)*Math.cos(pitch),Math.sin(pitch),Math.cos(a)*Math.cos(pitch))));}
 else{const t=new THREE.Vector3(c.x,c.y,item.b.max.z+.45),d=new THREE.Vector3(c.x+1.65,c.y-1.55,item.b.max.z+1.20),safe=collision159?.cameraClear(t,d)||d;camera.position.copy(coords(safe.x,safe.y,safe.z));camera.lookAt(coords(t.x,t.y,t.z));}"""
    rep(old,"""seatCamera83(actor,item,camera,dt);""")
    rep("function houseCamera80(cam,anchor,desired,dt){","""function seatCamera83(actor,item,cam,dt){
 const c=item.center,target=coords(c.x,c.y,item.b.max.z+.64),yaw=carYaw+orbitYaw+(window.world159WalkView75===2?Math.PI:0),pitch=orbitPitch;
 const first=ap159.eye||window.world159WalkView75===1;
 if(first){const p=-pitch;cam.position.copy(target);cam.lookAt(target.clone().add(new THREE.Vector3(Math.sin(yaw)*Math.cos(p),Math.sin(p),Math.cos(yaw)*Math.cos(p))));actor.visible=false;return;}
 const d=walkDistance159,desired=target.clone().add(new THREE.Vector3(-Math.sin(yaw)*Math.cos(pitch)*d,Math.sin(pitch)*d,-Math.cos(yaw)*Math.cos(pitch)*d));
 cam.position.copy(houseCamera80(cam,target,desired,dt));cam.lookAt(target);actor.visible=true;avatarFade83(actor,cam.position.distanceTo(target));
}
function worldCamera83(actor,dt){
 if(!actor)return;if(human119.state!=='walk'){avatarFade83(actor,3);return;}
 const first=window.world159WalkView75===1;
 if(first){avatarFade83(actor,0,true);return;}
 const anchor=actor.position.clone().add(new THREE.Vector3(0,.30,0)),desired=camera.position.clone();
 const hit=sweepQuery62(anchor.toArray(),desired.toArray(),[.13,.13,.13]);
 const safe=anchor.clone().lerp(desired,hit.t);
 camera.position.copy(recoverCamera80(camera,anchor,desired,safe,dt));camera.lookAt(human119.cameraTarget41());avatarFade83(actor,camera.position.distanceTo(anchor));
}
function houseCamera80(cam,anchor,desired,dt){""")
    rep("const world=coords(safe.x,safe.y,safe.z);cameraAudit80.houseQueries++;","""let world=coords(safe.x,safe.y,safe.z);cameraAudit80.houseQueries++;
 if(!houseDomain83(a)&&!houseDomain83(b)){
  const hit=sweepQuery62(anchor.toArray(),desired.toArray(),[.13,.13,.13]);if(hit.t<1){const candidate=anchor.clone().lerp(desired,hit.t);if(candidate.distanceTo(anchor)<world.distanceTo(anchor))world=candidate;}
 }""")
    rep("human119.step(dt);human119.camera(dt);if(human119.active())updateDiveView52(dt);","human119.step(dt);human119.camera(dt);if(human119.active()){window.world120Residence?.worldCamera83(human119.actor(),dt);updateDiveView52(dt);}else avatarFade83(human119.actor(),3);")
    # Restore opacity each frame before rendering (including carrier/bed switches).
    rep("else if(actor){human119.camera(dt);if(ap159.eye){","else if(actor){human119.camera(dt);if(homeAction29.rest?.kind==='bed'){avatarFade83(actor,3);}else if(homeAction29.rest?.kind==='seat'){/* seatCamera83 owns the orbit */}else if(ap159.eye){")
    rep("cam.updateProjectionMatrix();actor.visible=true;return true;","cam.updateProjectionMatrix();actor.visible=true;avatarFade83(actor,view.distanceTo(anchor));return true;")
    rep("camera.position.lerp(cPos,dragging?1:1-Math.exp", "if(!human119.active()&&!marineMode18&&!diving52&&!transition){const aimDirection83=new THREE.Vector3(Math.sin(carYaw)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(carYaw)*Math.cos(orbitPitch));camera.position.copy(cPos);camera.lookAt(cPos.clone().add(aimDirection83.multiplyScalar(100)));}else camera.position.lerp(cPos,dragging?1:1-Math.exp")
    rep("try{renderResidence48(actor,now);}finally{actor.visible=actorVisible;}", "try{updateTraffic55(dt);updateMap59(dt);updateDiveView52(dt);renderResidence48(actor,now,true,false);}finally{actor.visible=actorVisible;}")
    rep("sleeping32:()=>homeAction29.rest?.kind==='bed',seated75:", "ground83,walkBlocked83,waterBlocked83,worldCamera83,standFromSeat83,sleeping32:()=>homeAction29.rest?.kind==='bed',seated75:")
    rep(" if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=()=>{", """ if(new URLSearchParams(location.search).has('verify83'))window.world159Play83=()=>{
  if(!ready||!collision159||human119.state!=='walk')return null;
  const actor=human119.actor(),saved={atHouse:ap159.atHouse,view:ap159.view,eye:ap159.eye,inPassenger:ap159.inPassenger,orbitYaw,orbitPitch,carYaw,position:actor.position.clone(),yaw:actor.rotation.y,walkView:window.world159WalkView75,near:homeAction29.near,hidden:homeMore31.hidden};
  const shots=[],rows=[],seams=[];let seat=null,stood=false,nearby=[],drive=null,walked83=null;
  const capture=(name)=>{renderResidence48(actor,performance.now(),true,true);shots.push({name,calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});};
  try{
   Object.assign(ap159,{atHouse:true,inPassenger:false,view:'walk',eye:false});
   window.world159WalkView75=0;
   const item=homeAction29.items.find(i=>i.kind==='seat'&&i.center.z<2&&i.center.x>0&&i.center.x<34);
   if(item){
    const p=coords(item.center.x,item.center.y,item.b.min.z);let start=null;
    for(const [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1]]){
     const x=item.center.x+dx,y=item.center.y+dy,h=collision159.height(x,y,0)??collision159.height(x,y,.15)??collision159.height(x,y,item.b.min.z);
     if(h!==null){start=coords(x,y,h);break;}
    }
    if(start){human119.spawnWalk(start,0);homeAction29.near=item;homeMore31.hidden=false;seat=homeActionUse29();
     homeActionUpdate29();nearby=homeAction29.nearby.map(i=>i.name);
     const c=item.center;actor.position.copy(coords(c.x,c.y,item.b.max.z+.19));actor.visible=true;
     for(let i=0;i<3;i++){orbitYaw=i*.85;orbitPitch=.12+i*.18;camRecovery80.delete(camera);seatCamera83(actor,item,camera,.0167);rows.push({position:camera.position.toArray(),alpha:actor.material.opacity,rest:homeAction29.rest?.kind});capture('seat83_'+i);}
     stood=standFromSeat83();avatarFade83(actor,3);
    }
   }
   // Query the same floor API as live movement at both sides of the real driveway.
   for(const x of [40,42,44,46]){let h=.145,from=null,crossed=false,valid=true,points=[];
    for(let y=72;y<=79;y+=.10){const wp=coords(x,y,h),local=ground83(wp.x,wp.y,wp.z),height=local===undefined?worldGround83(wp.x,wp.y,wp.z):local;
     if(height===null||!Number.isFinite(height)||Math.abs(height-wp.y)>.36){valid=false;break;}
     h+=height-wp.y;wp.y=height;const block=from?(walkBlocked83(from,wp)??worldWalkBlocked83(from,wp)):false;
     if(block){valid=false;break;}from=wp;crossed||=local===undefined;points.push({y,h,source:local===undefined?'terrain':'actual_mesh'});}
    seams.push({x,valid,crossed,points});
   }
   const route=seams.find(r=>r.valid&&r.crossed&&r.points.some(p=>p.source==='actual_mesh'));
   if(route){const a=route.points.find(p=>p.source==='actual_mesh'),b=route.points.at(-1);human119.spawnWalk(coords(route.x,a.y,a.h),Math.PI);orbitYaw=Math.PI-carYaw;orbitPitch=.15;human119.motionProbe72('walk',210);const point=root.worldToLocal(actor.position.clone());point.z-=1.01;walked83={from:a.y,to:point.y,target:b.y};human119.camera(1);worldCamera83(actor,.0167);capture('world_walk83');}

   // Steering is evaluated without moving player or vehicle on the map.
   const savedView83=[landViewInitialized83,walkSinceDrive83];landViewInitialized83=false;walkSinceDrive83=false;const initial83=initialDriveView83(false,true),held83=initialDriveView83(false,true),transfer83=initialDriveView83(false,false),afterTransfer83=initialDriveView83(false,true);initialDriveView83(true,false);const remount83=initialDriveView83(false,true);[landViewInitialized83,walkSinceDrive83]=savedView83;const v=dragLook83(100,50,.007);drive={initial83,held83,transfer83,afterTransfer83,remount83,yaw:v.yaw,pitch:v.pitch,stopped:landYaw69(0,1,1/60),low:landYaw69(2,1,1),high:landYaw69(30,1,1)};
   const fade=[];for(const d of [3,1,.7,.3,.05]){avatarFade83(actor,d);fade.push(actor.material.opacity);}avatarFade83(actor,3);drive.fade=fade;
  }finally{
   if(homeAction29.rest)endSleep32();Object.assign(ap159,{atHouse:saved.atHouse,view:saved.view,eye:saved.eye,inPassenger:saved.inPassenger});orbitYaw=saved.orbitYaw;orbitPitch=saved.orbitPitch;carYaw=saved.carYaw;window.world159WalkView75=saved.walkView;homeAction29.near=saved.near;homeMore31.hidden=saved.hidden;human119.spawnWalk(saved.position.clone().add(new THREE.Vector3(0,-1.01,0)),saved.yaw);avatarFade83(actor,3);leaveResidence48();
  }
  return {seat,stood,nearby,rows,seams,walked83,drive,shots};
 };
 if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=()=>{""")
    return src.encode("utf-8") if binary else src

if __name__=='__main__':
 import sys
 p=Path(sys.argv[1]);Path(sys.argv[2]).write_text(stage83(p.read_text()))
