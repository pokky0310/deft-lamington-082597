"""Stage91: keep the live camera inside physical openings and unify locked transport drag."""
from pathlib import Path

def stage91(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f'Stage91 anchor {src.count(a)}: {a[:100]}')
        src=src.replace(a,b,1)

    # Real original GLB lift platform bounds are x=37.51..45.49,
    # y=3.01..10.99 (radius 3.99m). Old camera radius 6.69m
    # exited the shaft, then viewed the car through solid terrain.
    rep("function liftCamera145(){const p=rig.position;camera.position.set(p.x-3.8,p.y+2.65,p.z-5.5);camera.lookAt(p.x,p.y+.65,p.z);camera.updateMatrixWorld(true);}", """function lockedLook91(dx,dy,gain){
  if(state.active||garage56.previous||human119.active()||!['capture','descending','ascending','linkIn','linkOut','basement'].includes(lift145.phase))return false;
  const v=dragLook83(dx,dy,gain);orbitYaw=wrap117(orbitYaw+v.yaw);orbitPitch=clamp52(orbitPitch+v.pitch,-.45,1.1);return true;
 }
 function liftCamera145(){
  const p=rig.position,link=lift145.phase==='linkIn'||lift145.phase==='linkOut';
  if(firstPerson){rig.updateWorldMatrix(true,false);camera.position.copy(rig.localToWorld(new THREE.Vector3(.35,1.06,.48)));const a=carYaw+orbitYaw,look=new THREE.Vector3(Math.sin(a)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(a)*Math.cos(orbitPitch));camera.lookAt(camera.position.clone().add(look));}
  else{
   const a=carYaw+orbitYaw+(frontView108?Math.PI:0),r=link?3.10:3.30;
   const h=link?THREE.MathUtils.clamp(1.85+orbitPitch*1.35,1.35,2.8):THREE.MathUtils.clamp(3.0+orbitPitch*2.6,2.0,5.2);
   camera.position.set(p.x-Math.sin(a)*r,p.y+h,p.z-Math.cos(a)*r);
   camera.lookAt(p.x,p.y+.65,p.z);
  }
  camera.updateMatrixWorld(true);
 }""")
    rep("function driveLook83(dx,dy,gain){\n const v=dragLook83", "function driveLook83(dx,dy,gain){\n if(window.world120Residence?.lockedLook91(dx,dy,gain))return;\n const v=dragLook83")
    # Make the normal vehicle canvas (not an invisible HTML overlay)
    # own drag. The physical mechanism owns heading, not the look gesture.
    rep("apView159.style.pointerEvents=liveWalk?'none':'';","const liveVehicle=on&&!human119.active()&&ap159.view==='follow'&&!ap159.terminalOpen&&ap159.state==='ready';\n apView159.style.pointerEvents=liveWalk||liveVehicle?'none':'';")
    rep("else ap159.angle-=(e.clientX-ap159.drag.x)*.007;","else{const v=dragLook83(e.clientX-ap159.drag.x,e.clientY-ap159.drag.y,cameraDragGain83(e));ap159.angle=wrap117(ap159.angle+v.yaw);}")
    # Use matching orbit direction and pitch for a ready vehicle underneath
    # the real ceiling; collision query is in garage-local coordinates.
    rep("camera.position.copy(localView.position).add(origin);camera.quaternion.copy(localView.quaternion);\n  renderMain90('garage-vehicle',dt);", """if(!busy&&ap159.view==='follow'&&!human119.active()){
   const target=new THREE.Vector3(p.x,p.y+.95,p.z);
   const a=p.yaw+orbitYaw+(frontView108?Math.PI:0),r=THREE.MathUtils.clamp(4.8*camDistance/10,3,6.5),h=THREE.MathUtils.clamp(1.75+orbitPitch*1.8,.8,2.65);
   if(firstPerson){rig.updateWorldMatrix(true,false);camera.position.copy(rig.localToWorld(new THREE.Vector3(.35,1.06,.48)));const d=new THREE.Vector3(Math.sin(a)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(a)*Math.cos(orbitPitch));camera.lookAt(camera.position.clone().add(d));}
   else{const desired=new THREE.Vector3(p.x-Math.sin(a)*r,p.y+h,p.z-Math.cos(a)*r),safe=garageClear80(parkingScene159.scene,target,desired);camera.position.copy(safe).add(origin);camera.lookAt(target.add(origin));}
  }else{camera.position.copy(localView.position).add(origin);camera.quaternion.copy(localView.quaternion);}
  renderMain90('garage-vehicle',dt);""")
    # Main shader no longer evaluates nine garage lights at every exterior
    # fragment. Three nearest physical fixtures are represented by a fixed
    # pool; no material/geometry is deleted, and no scene-switch happens.
    rep("for(const y of [2.7,-9.3,-17.3])for(const z of [8,31,48]){const l=new T.PointLight(0xf4efe2,95,13,2);l.position.set(0,y,z);scene.add(l);}", """const lamps91=[],fixtures91=[];
 for(const y of [2.7,-9.3,-17.3])for(const z of [8,31,48])fixtures91.push(new T.Vector3(0,y,z));
 for(let i=0;i<3;i++){const l=new T.PointLight(0xf4efe2,95,13,2);l.position.copy(fixtures91[i]);scene.add(l);lamps91.push(l);}
 let lastLampEye91=new T.Vector3(Infinity,Infinity,Infinity);
 function lightNear91(eye){if(eye.distanceToSquared(lastLampEye91)<1)return;lastLampEye91.copy(eye);
  const nearest=fixtures91.slice().sort((a,b)=>a.distanceToSquared(eye)-b.distanceToSquared(eye)).slice(0,3);
  lamps91.forEach((l,i)=>{l.position.copy(nearest[i]);});}
 """)
    rep("view,physicalView90,decks,passengerPose","view,physicalView90,lightNear91,decks,passengerPose")
    rep("updateTreeLOD47();cityLod118?.update(camera);\n  renderer.render(scene,camera);\n  lastWorldRender90=", """const now=performance.now();if(now-lastExteriorLOD40>450){updateTreeLOD47();cityLod118?.update(camera);lastExteriorLOD40=now;}
  renderer.render(scene,camera);
  lastWorldRender90=""")
    rep("window.world120Residence={refreshWorld90:(eye)=>{if(!state.loaded)return;","window.world120Residence={lockedLook91,refreshWorld90:(eye)=>{if(!state.loaded)return;if(parkingScene159)parkingScene159.lightNear91(eye.clone().sub(parkingOrigin159()));")
    rep("human119.resetToCar();lift145.phase='ascending';lift145.age=0;", "human119.resetToCar();firstPerson=false;frontView108=false;orbitYaw=0;orbitPitch=.15;lift145.phase='ascending';lift145.age=0;")
    # expose camera radius, heading and actual projected vehicle in the
    # existing real-WebGL capture; test on all ascending frames.
    rep("phase:lift145.phase,calls:renderer.info.render.calls,contextLost:", "phase:lift145.phase,carScreen:rig.position.clone().add(new THREE.Vector3(0,.65,0)).project(camera).toArray(),radius:Math.hypot(camera.position.x-rig.position.x,camera.position.z-rig.position.z),calls:renderer.info.render.calls,contextLost:")
    rep("const cam=parkingScene159.cam;\n  return {state:ap159.state", "const cam=camera;\n  return {state:ap159.state")
    # Real browser pointer verification selects a regular locked garage car
    # and a normally animated shaft. It does not invoke an input handler.
    rep("if(mode==='entryLive'){", """if(mode==='garageVehicle91'||mode==='liftControl91'){
   human119.resetToCar();dockDrivePose118();firstPerson=false;frontView108=false;orbitYaw=0;orbitPitch=.15;carYaw=0;ap159.atHouse=false;ap159.inPassenger=false;apReset159(true);
   if(mode==='garageVehicle91'){lift145.phase='basement';ap159.view='follow';syncGaragePose90(performance.now());apVisible159(true);}
   else{lift145.phase='ascending';lift145.age=.8;setLiftLevel145(liftFloor145);liftPlace145(liftFloor145);apVisible159(false);}
  }
  if(mode==='entryLive'){""")
    rep("return {carScreenX,localFoot:","return {phase91:lift145.phase,camera91:camera.position.toArray(),cameraDir91:camera.getWorldDirection(new THREE.Vector3()).toArray(),rig91:rig.position.toArray(),carScreenX,localFoot:")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage91(Path(sys.argv[1]).read_bytes()))
