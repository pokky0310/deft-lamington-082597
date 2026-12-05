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
    once("camera.lookAt(actor.position);if(camera.position.distanceTo(actor.position)<.85)actor.visible=false;",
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
         """b.addEventListener('pointerdown',e=>{e.stopPropagation();if(e.pointerType==='touch'){e.preventDefault();action42(action);}});b.addEventListener('click',e=>{e.stopPropagation();if(e.pointerType!=='touch')action42(action);});""")
    # Cabin camera stays on the avatar in the same perspective through the
    # ride. Preserve user-selected first person instead of forcing it.
    once("function cabinEye71(cam,actor,origin=null){",
         "function cabinEye71(cam,actor,origin=null,dt=.0167){if(passengerCamera82(cam,actor,origin,dt))return;")
    once("cabinEye71(camera,actor);","cabinEye71(camera,actor,null,dt);")
    once("cabinEye71(pc,actor,origin);","cabinEye71(pc,actor,origin,dt);")
    # Preserve the ride pose through scene transition; don't hide the user
    # avatar due to the regular close-wall rule during a ride.
    once("if(ap159.atHouse||ap159.inPassenger&&ap159.passengerY>4.6){",
         "if(ap159.atHouse||ap159.inPassenger&&ap159.passengerY>homeLift159.height-.04&&ap159.passengerPhase!=='moving'){")
    # Increase normal interior resolution, maintain automatic stabilization.
    once("Math.max(.82,1-s.pressure*.18)","Math.max(.91,1-s.pressure*.09)")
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
  for(let i=0;i<150;i++){const allowed=i<25?3.15:i<75?(i%4===0?1.9:2.1):3.15,old=p?.distance;p=cameraDistance82(p,allowed,3.15,1/60);if(p.distance>allowed+.00001)safe=false;if(i>=26&&i<75)maxChange=Math.max(maxChange,Math.abs(p.distance-old));trace.push(p.distance);}
  return {probes,trim:passage82.trim.length,ramps:passage82.ramps.length,safe,maxChange,trace};
 };
 if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=""")
    return html
