"""Stage93: physical garage-floor ownership and terminal controls."""
from pathlib import Path

def stage93(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f'Stage93 anchor {src.count(a)}: {a[:90]}')
        src=src.replace(a,b,1)

    # Use the actual volume from floor to ceiling, not a narrow +/-1.1m
    # foot band that sends a jumping passenger into the house/outdoor HUD.
    rep("""function parkingDomain86(x,y,z){
 const o=parkingOrigin159(),a=x-o.x,b=z-o.z,h=y-o.y;
 return h<2&&h>=-21&&Math.abs(a)<18&&b>=-9&&b<=55.7&&[0,-12,-20].some(f=>Math.abs(h-f)<1.1);
}""","""function garageFloor93(x,y,z){
 const o=parkingOrigin159(),a=x-o.x,b=z-o.z,h=y-o.y;
 if(Math.abs(a)>=18||b< -9||b>55.7)return null;
 for(const f of [0,-12,-20])if(h>=f-.85&&h<f+4.3)return f;
 return null;
}
function parkingDomain86(x,y,z){return garageFloor93(x,y,z)!==null;}""")
    rep("if(ap159.inPassenger||garage){ap159.atHouse=false;return apTick159(dt);}",
        "if(ap159.inPassenger||garage){ap159.atHouse=false;if(!ap159.inPassenger)ap159.walkFloor=garageFloor93(foot.x,foot.y,foot.z);return apTick159(dt);}")
    # Terminal body is solid; only a supported B1 aisle position can operate
    # it. This also prevents an upstairs or archive interaction winning F.
    rep("return Math.abs(a.y-o.y-1.01)<1.6&&Math.hypot(a.x-o.x-2.8,a.z-o.z-7.15)<=2.7;",
        """return garageFloor93(a.x,a.y-1.01,a.z)===0&&Math.abs(a.y-o.y-1.01)<.85&&parkingGround159(a.x,o.y,a.z)!==null&&Math.hypot(a.x-o.x-2.8,a.z-o.z-7.15)<=2.7;""")
    rep("else if(apNearLift159())apLiftUse159();else if(!homeActionUse29())apOpenTerminal159();",
        "else if(apNearTerminal159())apOpenTerminal159();else if(apNearLift159())apLiftUse159();else homeActionUse29();")
    rep("const active=smart33.hidden&&!secret36?.busy&&!!collision159&&!ap159.inPassenger",
        "const active=smart33.hidden&&!secret36?.busy&&!!collision159&&!!actor&&!parkingDomain86(actor.position.x,actor.position.y-1.01,actor.position.z)&&!ap159.inPassenger")
    # The initial terminal HUD must use the same geographic condition as the
    # keyboard and actual click, even before the expensive next WebGL frame.
    rep("apView159.style.pointerEvents=liveWalk||liveVehicle?'none':'';",
        """apView159.style.pointerEvents=liveWalk||liveVehicle?'none':'';
 if(on&&apNearTerminal159()&&ap159.view==='walk'&&!ap159.terminalOpen&&['ready','parked'].includes(ap159.state)&&$('settings').classList.contains('hidden')){
  apQuick159.hidden=false;apEl159('apTerminalOpen159').hidden=false;
 }""")
    # World camera is constrained by physical geometry, and always looks back
    # at the actor after a near-wall correction rather than a stale direction.
    rep("camera.position.copy(recoverCamera80(camera,anchor,desired,safe,dt));avatarFade83(actor,camera.position.distanceTo(anchor));\n  }\n  if(new URLSearchParams",
        "camera.position.copy(recoverCamera80(camera,anchor,desired,safe,dt));camera.lookAt(anchor);avatarFade83(actor,camera.position.distanceTo(anchor));\n  }\n  if(new URLSearchParams")
    # QA used to relocate the actor to (2.8,0,7.15), the exact centre of
    # the solid console. Seed on the actual walkable aisle in front instead.
    # No UI state, animation, or transfer result is forced by this probe.
    rep("if(prepare){if(ap159.state!=='ready')return null;ap159.view='walk';human119.relocateWalk(parkingOrigin159().add(new THREE.Vector3(2.8,0,7.15)));clearInput41();human119.camera(1);}",
        """if(prepare){
   if(ap159.state!=='ready')return null;
   const o=parkingOrigin159(),start=o.clone().add(new THREE.Vector3(2.8,0,5.55));
   ap159.walkFloor=0;ap159.inPassenger=false;ap159.atHouse=false;ap159.view='walk';apCloseTerminal159();
   if(parkingGround159(start.x,start.y,start.z)===null||!human119.spawnWalk(start,0))throw Error('Stage93 terminal approach has no valid floor');
   window.world159WalkView75=0;orbitYaw=-carYaw;orbitPitch=.15;walkDistance159=3.15;camRecovery80.delete(camera);clearInput41();human119.camera(1);
  }""")
    rep("return {state:ap159.state,t:ap159.t,view:ap159.view,follow:ap159.follow,terminal:ap159.terminalOpen,near:apNearTerminal159(),camera:cam.position.toArray()",
        """const foot=human119.actor()?.position.clone().add(new THREE.Vector3(0,-1.01,0)),o=parkingOrigin159(),local=foot?.clone().sub(o);
  const dom=id=>{const e=apEl159(id),r=e.getBoundingClientRect(),hit=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return {hidden:e.hidden,display:getComputedStyle(e).display,rect:[r.left,r.top,r.width,r.height],hit:hit?.id||hit?.tagName};};
  return {floor93:foot?garageFloor93(foot.x,foot.y,foot.z):null,supported93:!!foot&&parkingGround159(foot.x,o.y,foot.z)!==null,local93:local?.toArray(),house93:ap159.atHouse,phase93:lift145.phase,settings93:!$('settings').classList.contains('hidden'),class93:document.documentElement.classList.contains('autoParking159'),ui93:dom('apTerminalOpen159'),park93:dom('apPark159'),retrieve93:dom('apRetrieve159'),main93:lastWorldRender90?.main,render93:lastWorldRender90?.kind,state:ap159.state,t:ap159.t,view:ap159.view,follow:ap159.follow,terminal:ap159.terminalOpen,near:apNearTerminal159(),camera:cam.position.toArray()""")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage93(Path(sys.argv[1]).read_bytes()))
