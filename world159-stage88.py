"""Stage88 draft: transport state advances independently of the active view."""
from pathlib import Path


def stage88(src):
    binary = isinstance(src, bytes)
    if binary:
        src = src.decode()
    def rep(old, new):
        nonlocal src
        if src.count(old) != 1:
            raise ValueError(f"Stage88 anchor {src.count(old)}: {old[:120]}")
        src = src.replace(old, new, 1)

    # Preserve the exact parking/retrieval state machine and run it from both
    # the rendered garage and the out-of-estate pedestrian branch.
    progress = """  if(ap159.state==='parking'){ap159.t=Math.min(20,ap159.t+dt);if(ap159.t>=20){ap159.state='parked';if(!ap159.inPassenger)ap159.view='walk';}}
  else if(ap159.state==='retrieving'){ap159.t=Math.max(0,ap159.t-dt);if(ap159.t<=0){const next=ap159.after;const previousView=ap159.view;apReset159();if(ap159.inPassenger)ap159.view='passenger';else if(previousView==='walk')ap159.view='walk';if(next==='custom'&&apCustom159())return true;ap159.plan=parkingPlan159(parkingIds159,userGarage58.id);}}"""
    rep(progress, "  if(advanceParking88(dt))return true;")
    rep(" function apTick159(dt){", """ function advanceParking88(dt){
""" + progress + """
  return false;
 }
 function syncPassenger88(){
  parkingScene159?.passengerPose(ap159.passengerY,ap159.passengerDoor);
  const portal=root.getObjectByName('1F shared passenger elevator / rear landing');
  portal?.userData.setOpen?.(Math.abs(ap159.passengerY-homeLift159.height)<.04?ap159.passengerDoor:0);
 }
 function advancePassenger88(dt){
  passengerStep159(ap159,dt);
  syncPassenger88();
 }
 function backgroundTransport88(dt){
  // This branch has no passenger inside and does not call human119.step or
  // render. The normal world loop remains the sole player/vehicle renderer.
  if(lift145.phase==='basement')advanceParking88(dt);
  if(ap159.passengerPhase!=='idle')advancePassenger88(dt);
  luxury33?.tick(dt,null);
 }
 function apTick159(dt){""")
    rep("  passengerStep159(ap159,dt);\n  if(ap159.inPassenger", 
        "  advancePassenger88(dt);\n  if(ap159.inPassenger")
    # The helper also synchronizes the cabin and its portal on idle frames.
    rep("\n  parkingScene159.passengerPose(ap159.passengerY,ap159.passengerDoor);\n  // Draw the actual selected rig",
        "\n  // Draw the actual selected rig")
    rep("  const housePortal=root.getObjectByName('1F shared passenger elevator / rear landing');const topOpen=Math.abs(ap159.passengerY-homeLift159.height)<.04?ap159.passengerDoor:0;housePortal?.userData.setOpen?.(topOpen);",
        "  // Passenger portal is synchronized with the shared transport state above.")
    rep("ap159.atHouse=false;ap159.view='walk';apVisible159(false);return false;",
        "ap159.atHouse=false;ap159.view='walk';apVisible159(false);backgroundTransport88(dt);return false;")
    rep("  apVisible159(false);\n  if(lift145.phase==='outside'&&human119.active())return false;",
        "  apVisible159(false);\n  if(lift145.phase==='outside')backgroundTransport88(dt);\n  if(lift145.phase==='outside'&&human119.active())return false;")

    # House devices must finish their real animation even while the actor is
    # on another floor. Keep collision-zone safety for actors on the estate.
    rep("if(ap159.atHouse){luxury33?.tick(dt,luxuryActor33());secret36?.tick(",
        "luxury33?.tick(dt,ap159.atHouse?luxuryActor33():null);if(ap159.atHouse){secret36?.tick(")

    # Strict, query-only real browser probe. It uses the actual external-world
    # branch, not an independent mock state machine or rendering bypass.
    rep(" if(new URLSearchParams(location.search).has('verify86'))window.world159Input86=(mode)=>{",
        """ if(new URLSearchParams(location.search).has('verify86'))window.world159Background88=()=>{
  if(!ready||!collision159||human119.state!=='walk')return null;
  const actor=human119.actor(),original=actor.position.clone(),local=root.worldToLocal(original.clone());
  if(estateDomain83(local)||houseDomain83(local)||parkingDomain86(original.x,original.y-1.01,original.z)||ap159.inPassenger)throw Error('Stage88 requires the actual outdoor world');
  const saved={...ap159},phase=lift145.phase,rigBefore=rig.position.clone(),device=luxury33?.devices.get('gardenHolo'),deviceState=device?{v:device.v,target:device.target}:null;
  try{
   lift145.phase='basement';rig.position.copy(parkingOrigin159()).y+=.69;ap159.atHouse=false;ap159.inPassenger=false;ap159.view='walk';
   ap159.plan=parkingPlan159(parkingIds159,userGarage58.id);
   ap159.state='parking';ap159.t=19.95;
   Object.assign(ap159,{passengerPhase:'moving',passengerFrom:0,passengerTo:homeLift159.height,passengerY:0,passengerT:0,passengerDoor:0});
   if(device){device.target=device.v>.5?0:1;}const beforeDevice=device?.v;
   const branch=liftTick145(.1),parked=ap159.state==='parked'&&ap159.t===20,liftMoved=ap159.passengerY>0;
   ap159.state='retrieving';ap159.t=.05;const branch2=liftTick145(.1),retrieved=ap159.state==='ready'&&ap159.t===0;
   return {outside:branch===false&&branch2===false,parked,retrieved,liftMoved,houseDeviceMoved:!!device&&Math.abs(device.v-beforeDevice)>.001,actorUnchanged:actor.position.distanceToSquared(original)<1e-8,liftY:ap159.passengerY};
  }finally{Object.assign(ap159,saved);lift145.phase=phase;rig.position.copy(rigBefore);syncPassenger88();if(device&&deviceState){Object.assign(device,deviceState);device.apply(device.v);}}
 };
 if(new URLSearchParams(location.search).has('verify86'))window.world159Input86=(mode)=>{""")
    return src.encode() if binary else src


if __name__ == '__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage88(Path(sys.argv[1]).read_bytes()))
