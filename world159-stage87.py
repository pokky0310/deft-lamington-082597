"""Stage87: preserve the actual vehicle across pedestrian zones.

Keep the previous Stage86 gates intact. All changes are anchored against the
generated game, not against a replacement fleet or simplified scene.
"""
from pathlib import Path


def stage87(src):
    binary = isinstance(src, bytes)
    if binary:
        src = src.decode()
    def rep(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f"Stage87 anchor {src.count(old)}: {old[:120]}")
        src = src.replace(old, new, 1)

    # The pedestrian can enter B1 with their car still on a city road.
    # The parking animation must not temporarily relocate the live road car.
    rep(" function renderJoinedGarage86(actor,origin,dt,now,cabinOnly,p=null,plan=null,busy=false){",
        """ let garageRigAudit87=null;
 function renderJoinedGarage86(actor,origin,dt,now,cabinOnly,p=null,plan=null,busy=false){""")
    rep("   if(p&&!cabinOnly){g.add(rig);rig.visible=Math.abs(p.y-ap159.walkFloor)<.5;",
        """   const actualGarageCar=lift145.phase==='basement';
   if(p&&!cabinOnly&&actualGarageCar){g.add(rig);rig.visible=Math.abs(p.y-ap159.walkFloor)<.5;""")
    rep("   g.updateWorldMatrix(true,true);\n   camera.aspect=innerWidth/innerHeight;",
        """   g.updateWorldMatrix(true,true);
   if(new URLSearchParams(location.search).has('verify86'))garageRigAudit87={
    phase:lift145.phase,garageParent:rig.parent===g,
    sameWorldPosition:rig.position.distanceToSquared(oldRigPos)<1e-8,
    sameParent:rig.parent===oldRigParent,avatarParent:actor.parent===scene};
   camera.aspect=innerWidth/innerHeight;""")
    # B1 terminal is only actionable on its real floor, not another floor
    # sharing the same X/Z. The ride button must not refer to a remote car.
    rep("return Math.hypot(a.x-o.x-2.8,a.z-o.z-7.15)<=2.7;",
        "return Math.abs(a.y-o.y-1.01)<1.6&&Math.hypot(a.x-o.x-2.8,a.z-o.z-7.15)<=2.7;")
    rep("apEl159('apQuickRide159').hidden=busy||parked||ap159.terminalOpen",
        "apEl159('apQuickRide159').hidden=(walking&&lift145.phase!=='basement')||busy||parked||ap159.terminalOpen")
    # Keep the existing sea/dive/transition gestures and apply the same
    # user-configurable inversion as the direct pedestrian/vehicle path.
    rep("dx=e.clientX-mx,dy=my-e.clientY;",
        "screenDx=e.clientX-mx,screenDy=my-e.clientY;")
    rep("if(human119?.active()){walkLook83(dx,-dy,gain);return;}\n if(!volcanoAssist118&&!marineMode18&&!diving52&&!transition){driveLook83(dx,-dy,gain);return;}\n if(viewSteering117",
        """if(human119?.active()){walkLook83(screenDx,-screenDy,gain);return;}
 if(!volcanoAssist118&&!marineMode18&&!diving52&&!transition){driveLook83(screenDx,-screenDy,gain);return;}
 const dx=screenDx*(document.getElementById('cameraX83')?.checked?-1:1),dy=screenDy*(document.getElementById('cameraY83')?.checked?-1:1);
 if(viewSteering117""")
    # The prior 20-degree startup orbit moved the car to the right of the
    # crosshair while the camera still looked straight along the car heading.
    # Direct steering now shares the same axis for aim and camera placement.
    # Deliberate front-view mode uses the opposite axis instead of looking away.
    rep("walkSinceDrive83=false;return (-20*Math.PI/180);",
        "walkSinceDrive83=false;return 0;")
    rep("const v=dragLook83(dx,dy,gain);carYaw=wrap117(carYaw+v.yaw);",
        "const v=dragLook83(dx,dy,gain);carYaw=wrap117(carYaw+v.yaw);orbitYaw=0;")
    rep("const angle=carYaw+orbitYaw+(frontView108?Math.PI:0);",
        """const directView87=!marineMode18&&!diving52&&!transition;
   const angle=carYaw+(directView87?0:orbitYaw)+(frontView108?Math.PI:0);""")
    rep("const aimDirection83=new THREE.Vector3(Math.sin(carYaw)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(carYaw)*Math.cos(orbitPitch));",
        "const aimDirection83=new THREE.Vector3(Math.sin(angle)*Math.cos(orbitPitch),-Math.sin(orbitPitch),Math.cos(angle)*Math.cos(orbitPitch));")
    # Avoid paying for a second pedestrian camera update when the joined
    # renderer delegates to the cabin camera (passengerCamera82 owns it).
    rep("   human119.camera(dt);\n   if(ap159.inPassenger){cabinEye71(camera,actor,null,dt);}",
        """   if(!ap159.inPassenger)human119.camera(dt);
   if(ap159.inPassenger){cabinEye71(camera,actor,null,dt);}""")
    # Add an unbroken out/in/return path to the existing real-WebGL probe.
    # Only the first waypoint spawns the actor; movement and collision use
    # normal walking physics in both directions.
    rep("   const o=parkingOrigin159();lift145.phase='basement';ap159.walkFloor=0;",
        """   const continuous87=[];
   const position87=()=>{const p=root.worldToLocal(actor.position.clone());p.z-=1.01;return p.toArray();};
   const turn87=(from,to)=>{const d=coords(...to).sub(coords(...from));orbitYaw=Math.atan2(d.x,d.z)-carYaw;};
   const trip87=(name,a,b,frames)=>{human119.spawnWalk(coords(...a),0);turn87(a,b);orbitPitch=.15;
    const start=position87();human119.motionProbe72('walk',frames);const inward=position87();snap(name+'_in87');
    turn87(b,a);human119.motionProbe72('walk',frames);const returned=position87();snap(name+'_out87');
    continuous87.push({name,start,inward,returned});};
   trip87('entry',[36.1,17.4,.14],[33.9,17.4,.1344],105);
   trip87('terrace',[10.42,-.85,.115],[10.42,.40,0],85);
   const o=parkingOrigin159();lift145.phase='basement';ap159.walkFloor=0;""")
    rep("   return {closed,fromOutside,opened,glassNearby,glassOpened,glassClosedBlocks,terraceProbe,rows,garageDistance,runSpeed:run.speed,shots};",
        """   const garageCar87=garageRigAudit87;
   // Simulate the visitor arriving from the city with the real car outside.
   // The same live renderer should render the garage without reparenting it.
   let road87=null;
   for(let d=0;d<=160&&!road87;d+=10)for(const [x,z] of [[-350+d,215],[-350-d,215],[-350,215+d],[-350,215-d]]){
    const ground=probeDrivePoint11(x,.69,z);if(ground!=null&&!waterAt52(x,z)){road87=new THREE.Vector3(x,ground,z);break;}
   }
   if(!road87)throw Error('Stage87 no dry road for remote car');
   const savedRig87=rig.position.clone();let remoteCar87;
   try{
    lift145.phase='outside';rig.position.copy(road87);ap159.lastFrame=-Infinity;apTick159(.0167);
    remoteCar87={...garageRigAudit87,roadPosition:road87.toArray(),distanceFromGarage:road87.distanceTo(o)};
    shots.push({name:'garage_remote_car87',image:renderer.domElement.toDataURL('image/png'),calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost()});
   }finally{rig.position.copy(savedRig87);}
   return {closed,fromOutside,opened,glassNearby,glassOpened,glassClosedBlocks,terraceProbe,rows,garageDistance,runSpeed:run.speed,shots,continuous87,garageCar87,remoteCar87};""")
    # Live CDP keyboard round trip: spawn once, then reverse direction
    # without resetting the avatar/position/scene between the two legs.
    rep("  const el=document.elementFromPoint(innerWidth*.65,innerHeight*.45);",
        """  if(mode==='entryLive'){
   lift145.phase='outside';ap159.atHouse=false;ap159.inPassenger=false;ap159.view='walk';ap159.walkFloor=homeLift159.height;window.world159WalkView75=0;
   const a=[35.5,17.4,.28],b=[33.9,17.4,.1344];human119.spawnWalk(coords(...a),0);
   const d=coords(...b).sub(coords(...a));orbitYaw=Math.atan2(d.x,d.z)-carYaw;orbitPitch=.15;
   homeActionUpdate29();const door=homeAction29.items.find(i=>i.kind==='door');
   if(!door?.on&&homeAction29.nearby.includes(door)){homeAction29.near=door;homeActionUse29();}
   if(!door?.on)throw Error('Stage87 live entrance door not open');
  }
  if(mode==='entryReverse'){const a=coords(33.9,17.4,.1344),b=coords(36.1,17.4,.14),d=b.sub(a);orbitYaw=Math.atan2(d.x,d.z)-carYaw;}
  const el=document.elementFromPoint(innerWidth*.65,innerHeight*.45);""")
    rep("return {pitch:orbitPitch,renderPitch:camera.getWorldDirection",
        """const localFoot=human119.active()?root.worldToLocal(foot.clone()):null;if(localFoot)localFoot.z-=1.01;
  camera.updateMatrixWorld(true);const carScreenX=rig.position.clone().project(camera).x;
  return {carScreenX,localFoot:localFoot?.toArray()||null,pitch:orbitPitch,renderPitch:camera.getWorldDirection""")
    return src.encode() if binary else src


if __name__ == '__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage87(Path(sys.argv[1]).read_bytes()))
