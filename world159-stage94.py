"""Stage94: route interaction through the active player and retain the original start flow."""
from pathlib import Path

def stage94(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f'Stage94 anchor {src.count(a)}: {a[:100]}')
        src=src.replace(a,b,1)
    # The inline HUMAN119 module installs a window-capture listener before
    # the residence document listener. It used to consume F unconditionally.
    # Dispatch via the active player before the movement/terminal lock guard.
    # Still consume unused F on foot so it cannot transform the parked car.
    rep("if(e.target?.matches?.('input,select,textarea'))return;if(!game.allowed())return;if(e.code==='KeyP'",
        "if(e.target?.matches?.('input,select,textarea'))return;if(state==='walk'&&e.code==='KeyF'){game.interact94?.(e);e.preventDefault();e.stopImmediatePropagation();return;}if(!game.allowed())return;if(e.code==='KeyP'")
    rep("human119=createHumanWorld119(THREE,{scene,rig,camera,notify:toast,",
        "human119=createHumanWorld119(THREE,{scene,rig,camera,notify:toast,interact94:e=>window.world120Residence?.interact94(e)===true,")
    # One real interaction route: close modal, then terminal, lift, furniture.
    # A focused input/select keeps native keyboard behaviour. Never take a
    # keyboard action away from settings, photo, map or an open local menu.
    rep(" function apOpenTerminal159(){",
        """ function interact94(e){
  if(!ready||human119.state!=='walk'||garage56.previous||state.active||photos59.active||nextP2?.paused()||historyDialog118.open||!$('mapDialog59').hidden||!$('settings').classList.contains('hidden')||!smart33.hidden||!homeMoreMenu46.hidden)return false;
  if(e.repeat)return true;
  if(ap159.terminalOpen)apCloseTerminal159();
  else if(ap159.inPassenger){/* walk through the open doorway */}
  else if(homeAction29.rest){endSleep32();clearInput41();homeActionUpdate29();}
  else if(apNearTerminal159())apOpenTerminal159();
  else if(apNearLift159())apLiftUse159();
  else {homeActionUpdate29();homeActionUse29();}
  return true;
 }
 function apOpenTerminal159(){""")
    rep("if(e.code==='KeyF'&&!e.repeat){if(ap159.terminalOpen)apCloseTerminal159();else if(ap159.inPassenger){/* walk through the open doorway */}else if(homeAction29.rest){endSleep32();clearInput41();homeActionUpdate29();}else if(apNearTerminal159())apOpenTerminal159();else if(apNearLift159())apLiftUse159();else homeActionUse29();e.preventDefault();e.stopImmediatePropagation();return;}",
        "if(e.code==='KeyF'&&human119.state==='walk'){if(interact94(e)){e.preventDefault();e.stopImmediatePropagation();}return;}")
    # Read-only evidence endpoint, never relocates the actor or sets the lift.
    rep(" window.world120Residence={lockedLook91,",
        """ if(new URLSearchParams(location.search).has('verify94'))window.world159Flow94=()=>{
  if(!ready||!state.loaded||!parkingScene159||!window.boot47.state.done)return null;
  const actor=human119.actor(),foot=human119.active()&&actor?actor.position.clone().add(new THREE.Vector3(0,-1.01,0)):null,o=parkingOrigin159();
  const dom=id=>{const e=apEl159(id),r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);return {hidden:e.hidden,x,y,w:r.width,h:r.height,hit:t===e||e.contains(t)};};
  return {frame:renderer.info.render.frame,phase:lift145.phase,age:lift145.age,level:lift145.level,player:human119.state,local:foot?.clone().sub(o).toArray(),distance:foot?.distanceTo(rig.position),terminal:ap159.terminalOpen,near:apNearTerminal159(),state:ap159.state,terminalButton:dom('apTerminalOpen159'),ride:dom('apQuickRide159'),exit:dom('apQuickExit159'),rig:rig.position.toArray(),camera:camera.position.toArray(),main:root.parent===scene&&rig.parent===scene&&parkingScene159.scene.parent===scene,background:!!scene.background,lost:renderer.getContext().isContextLost(),calls:renderer.info.render.calls,render:lastWorldRender90?.kind};
 };
 window.world120Residence={interact94,lockedLook91,""")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage94(Path(sys.argv[1]).read_bytes()))
