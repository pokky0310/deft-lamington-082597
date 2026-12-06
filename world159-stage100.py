"""Stage100: permanent world tunnel and mesh-based residential collision."""
def stage100(data):
 s=data.decode()
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:100],s.count(a))
  s=s.replace(a,b,1)
 rep('function makeVehicleLink159(T,points){const scene=new T.Scene();','function makeVehicleLink159(T,points){const scene=new T.Group();')
 rep('const cam=new T.PerspectiveCamera(55,1,.1,210);return {scene,structure,shuttle,cam,points,light};}',r'''
 // Each horizontal span contributes to one union footprint. Shared interior
 // edges are NOT walls; both vehicle shafts remain open.
 const spans=[],shafts=[],r=4.32;
 for(let i=0;i<points.length-1;i++){
  const a=points[i],b=points[i+1];
  if(Math.abs(a.y-b.y)>.1){shafts.push([a.x-r,a.x+r,a.z-r,a.z+r]);continue;}
  spans.push([Math.min(a.x,b.x)-r,Math.max(a.x,b.x)+r,Math.min(a.z,b.z)-r,Math.max(a.z,b.z)+r]);
 }
 const inside=(x,z,rects)=>rects.some(q=>x>q[0]-1e-6&&x<q[1]+1e-6&&z>q[2]-1e-6&&z<q[3]+1e-6);
 const xs=[...new Set([...spans,...shafts].flatMap(q=>q.slice(0,2)))].sort((a,b)=>a-b),zs=[...new Set([...spans,...shafts].flatMap(q=>q.slice(2)))].sort((a,b)=>a-b);
 const shell=new T.Group();shell.name='WORLD159 permanent underground road shell';structure.add(shell);
 const lining=new T.MeshStandardMaterial({color:0x8b9297,roughness:.84}),ceiling=new T.MeshStandardMaterial({color:0x565f66,roughness:.86}),stripe=new T.MeshBasicMaterial({color:0xd6f4ee});
 const occupied=(i,j)=>i>=0&&j>=0&&i<xs.length-1&&j<zs.length-1&&inside((xs[i]+xs[i+1])/2,(zs[j]+zs[j+1])/2,spans);
 const part=(name,m,x,y,z,w,h,d)=>{const o=add(shell,m,x,y,z,w,h,d);o.name='WORLD159 tunnel '+name;return o;};
 for(let i=0;i<xs.length-1;i++)for(let j=0;j<zs.length-1;j++){
  if(!occupied(i,j))continue;
  const x=(xs[i]+xs[i+1])/2,z=(zs[j]+zs[j+1])/2,w=xs[i+1]-xs[i],d=zs[j+1]-zs[j];
  if(!inside(x,z,shafts)){
   part('ceiling',ceiling,x,-.10,z,w,.22,d);
   if(w>.4&&d>.4)part('ceiling light',stripe,x,-.23,z,Math.min(w*.65,.20),.035,d*.86);
  }
  for(const sign of [-1,1]){
   if(!occupied(i+sign,j)){const e=sign<0?xs[i]:xs[i+1];part('side wall',lining,e+sign*.13,-2.46,z,.26,4.72,d+.26);part('edge light',stripe,e-sign*.015,-2.15,z,.035,.065,d);}
   if(!occupied(i,j+sign)){const e=sign<0?zs[j]:zs[j+1];part('end wall',lining,x,-2.46,e+sign*.13,w+.26,4.72,.26);part('edge light',stripe,x,-2.15,e-sign*.015,w,.065,.035);}
  }
 }
 return {scene,structure,shuttle,points,light,shell,spans,shafts};
}''')
 rep('rig.position.y+=.012+parkingRigOffset39(THREE,rig,userGarage58.id,performance.now());','rig.position.y+=vehicleLinkOffset100(THREE,f,parkingScene159.contactHeight39()+parkingRigOffset39(THREE,rig,userGarage58.id,performance.now()));')
 rep("  return g;\n }\n function syncGaragePose90", "  const link=ensureVehicleLink159();link.shuttle.visible=lift145.phase==='linkIn'||lift145.phase==='linkOut';\n  return g;\n }\n function syncGaragePose90")
 rep("link.shuttle.position.copy(p);link.light.position.copy(p)", "link.shuttle.visible=true;link.shuttle.position.copy(p);link.light.position.copy(p)")
 rep("if(t>=1){lift145.age=0;if(inbound){lift145.phase='basement';", "if(t>=1){link.shuttle.visible=false;lift145.age=0;if(inbound){lift145.phase='basement';")
 rep('function tickVehicleLink159(dt){','function vehicleLinkOffset100(T,f,garageOffset){return T.MathUtils.lerp(.69,garageOffset,Math.max(0,Math.min(1,f)));}\n function tickVehicleLink159(dt){')
 rep("lift145.phase='basement';apReset159(true);apAlignRig159();liftUi145();","lift145.phase='basement';apReset159(true);syncGaragePose90(performance.now());liftUi145();")
 # Use exact triangles for static architectural panels; keep furniture,
 # dynamic doors, stair rails and the legacy entry opening checks intact.
 rep('function createResidenceCollision159(T,root,house){',r'''
function wallSweep100(T,mesh,a,b,r=.20){
 const d=b.clone().sub(a);d.z=0;const len=d.length();if(len<1e-7)return false;
 d.divideScalar(len);const side=new T.Vector3(-d.y,d.x,0),ray=new T.Raycaster();
 for(const offset of [-r*.85,0,r*.85])for(const h of [.36,.90,1.48]){
  const from=a.clone().addScaledVector(side,offset);from.z+=h;
  ray.set(from,d);ray.near=.002;ray.far=len+Math.sqrt(Math.max(0,r*r-offset*offset));
  if(ray.intersectObject(mesh,false).length)return true;
 }
 return false;
}
function createResidenceCollision159(T,root,house){''')
 rep('else walls.push({name,b});}\n });','''else {
   if(!residenceFurniture159(name)&&(structural||thinWall)){const m=new T.Mesh(o.geometry,side);m.matrixAutoUpdate=false;m.matrixWorld.copy(transform);walls.push({name,b,m});}
   else walls.push({name,b});
  }}
 });''')
 rep('   const overlap=p=>p.x>q.min.x-r','   if(w.m){if(wallSweep100(T,w.m,a,b,r))return true;continue;}\n   const overlap=p=>p.x>q.min.x-r')
 rep('for(const w of candidates(a,b,.12)){const box=bounds(w).clone().expandByScalar(.23);','''for(const w of candidates(a,b,.12)){if(w.m){const probe=new T.Raycaster(a,dir,.03,len);const hit=probe.intersectObject(w.m,false)[0];if(hit)best=Math.min(best,hit.distance);continue;}const box=bounds(w).clone().expandByScalar(.23);''')
 rep('function parkingGround159(x,y,z){const o=parkingOrigin159(),a=x-o.x,b=z-o.z,f=ap159.walkFloor;','function parkingGround159(x,y,z,f=ap159.walkFloor){const o=parkingOrigin159(),a=x-o.x,b=z-o.z;')
 rep('if(parkingDomain86(x,y,z))return parkingGround159(x,y,z);','const garageFloor=garageFloor93(x,y,z);if(garageFloor!==null)return parkingGround159(x,y,z,garageFloor);')
 rep('if(parkingDomain86(a.x,a.y,a.z)||parkingDomain86(b.x,b.y,b.z))return parkingGround159(b.x,b.y,b.z)===null;','''const fromFloor=garageFloor93(a.x,a.y,a.z),toFloor=garageFloor93(b.x,b.y,b.z);
 if(fromFloor!==null||toFloor!==null)return toFloor===null||parkingGround159(b.x,b.y,b.z,toFloor)===null;''')
 # QA-only sample same renderer and vehicle, all positions on the real path.
 rep(" if(new URLSearchParams(location.search).has('verify94'))window.world159Flow94=()=>{",r'''
 if(new URLSearchParams(location.search).has('verify100'))window.world159Route100=(age)=>{
  if(!ready||!state.loaded||!parkingScene159||!window.boot47.state.done)return null;
  const actor=human119.actor(),foot=human119.active()&&actor?actor.position.clone().add(new THREE.Vector3(0,-1.01,0)):null,yaw=actor?.rotation.y,old={...lift145},oldRig=rig.position.clone(),oldQ=rig.quaternion.clone(),oldYaw=carYaw,oldCam=camera.position.clone(),oldCQ=camera.quaternion.clone(),oldLook=[firstPerson,frontView108,orbitYaw,orbitPitch];
  try{
   if(foot)human119.resetToCar();firstPerson=false;frontView108=false;orbitYaw=0;orbitPitch=.15;
   lift145.phase='linkOut';lift145.age=age;tickVehicleLink159(0);
   const link=ensureVehicleLink159(),eye=camera.position.clone(),target=rig.position.clone().add(new THREE.Vector3(0,.65,0)),delta=target.clone().sub(eye),ray=new THREE.Raycaster(eye,delta.clone().normalize(),.03,delta.length()-.03);
   const hidden=ray.intersectObject(link.shell,true).map(x=>x.object.name),p=link.shuttle.position.clone();
   return {...lastWorldRender90,age,group:link.scene.isGroup&&!link.scene.isScene&&link.scene.parent===scene,permanent:link.shell.parent===link.structure&&link.shell.visible,hidden,local:p.toArray(),shell:link.shell.children.length,image:renderer.domElement.toDataURL('image/png')};
  } finally{Object.assign(lift145,old);rig.position.copy(oldRig);rig.quaternion.copy(oldQ);carYaw=oldYaw;camera.position.copy(oldCam);camera.quaternion.copy(oldCQ);[firstPerson,frontView108,orbitYaw,orbitPitch]=oldLook;if(foot)human119.spawnWalk(foot,yaw);liftUi145();}
 };
 if(new URLSearchParams(location.search).has('verify100'))window.world159HouseCollision100=()=>{
  if(!collision159)return null;
  const rows=[],T=THREE;
  for(const w of collision159.walls.filter(w=>w.m)){
   const b=w.b,c=b.getCenter(new T.Vector3()),size=b.getSize(new T.Vector3()),axis=size.x<size.y?'x':'y',span=size[axis];
   if(span>.7||size.z<1.55)continue;
   const a=c.clone(),p=c.clone();a.z=p.z=b.min.z+.08;a[axis]-=span/2+.5;p[axis]+=span/2+.5;
   const ray=new T.Raycaster(a.clone().add(new T.Vector3(0,0,.9)),p.clone().sub(a).normalize(),0,a.distanceTo(p));
   if(!ray.intersectObject(w.m,false).length)continue;
   rows.push({name:w.name,blocked:wallSweep100(T,w.m,a,p),from:a.toArray(),to:p.toArray()});
  }
  return {count:rows.length,rows,miss:rows.filter(r=>!r.blocked)};
 };
 if(new URLSearchParams(location.search).has('verify94'))window.world159Flow94=()=>{''')
 return s.encode()
if __name__=='__main__':
 import sys,pathlib
 pathlib.Path(sys.argv[2]).write_bytes(stage100(pathlib.Path(sys.argv[1]).read_bytes()))
