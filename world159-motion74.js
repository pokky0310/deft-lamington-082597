// Stage74: lightweight two-segment leg articulation over the original vertex mesh.
// Rest joint positions are measured per avatar. Only rotations and weighted
// skin transitions are applied, not the old height-dependent leg compression.
const joints74=new WeakMap();
function rig74(m){
 let rig=joints74.get(m);if(rig)return rig;
 const rest=m.frames.idle,n=m.nv,legs=[];
 for(const side of [-1,1]){
  const center=(y)=>{let sx=0,sy=0,sz=0,count=0;
   for(let i=0;i<n;i++){const x=rest[i*3]*2,h=rest[i*3+1]*2,z=rest[i*3+2]*2;if(x*side>.025&&Math.abs(h-y)<.055){sx+=x;sy+=h;sz+=z;count++;}}
   return count?[sx/count,sy/count,sz/count]:[side*.15,y,0];};
  legs.push({h:center(-.18),k:center(-.53),a:center(-.87)});
 }
 rig={rest,legs};joints74.set(m,rig);return rig;
}
function jointRotate74(y,z,cy,cz,a){const c=Math.cos(a),s=Math.sin(a),dy=y-cy,dz=z-cz;return [cy+c*dy-s*dz,cz+s*dy+c*dz];}
function flex74(p,m,amount,t=0,moving=false,air=false){
 const r=rig74(m),rest=r.rest,q=Math.max(0,Math.min(1,amount));if(q<.001)return p;
 const S=(a,b,x)=>T.MathUtils.smoothstep(x,a,b);
 // Crouch: hips back and down, thigh forward, shin rearward, soles flat.
 // Air: tuck knees by lifting the thigh and bending the shin, not scaling the body.
 const poses=r.legs.map((L,i)=>{
  const w=moving?Math.sin(t+(i?Math.PI:0)):0;
  const thigh=q*(air?-1.04:-1.01)+w*.14*q;
  const shin=q*(air?.42:.52)-w*.12*q;
  const h=L.h,k=L.k,a=L.a;
  const K=jointRotate74(k[1],k[2],h[1],h[2],thigh);
  const A=jointRotate74(a[1]-k[1]+K[0],a[2]-k[2]+K[1],K[0],K[1],shin);
  return {h,k,a,K,A,thigh,shin};
 });
 const hipDrop=air?0:-Math.max(0,(poses[0].A[0]-poses[0].a[1]+poses[1].A[0]-poses[1].a[1])*.5);
 const back=air?0:-q*.075;
 const lean=q*(air?.19:.29);
 const weight=air?Math.min(1,q*2):Math.min(1,q*3);const limbs=air?null:limbs73(m);
 for(let i=0;i<p.length;i+=3){
  const rx=rest[i]*2,ry=rest[i+1]*2,rz=rest[i+2]*2,L=poses[rx<0?0:1];
  const oy=p[i+1]*2,oz=p[i+2]*2;const body=air?[oy,oz]:jointRotate74(oy,oz,-.18,0,lean);const by=body[0]+hipDrop,bz=body[1]+back;
  if(ry<.02){
   const upper=jointRotate74(ry,rz,L.h[1],L.h[2],L.thigh);
   const lower=jointRotate74(ry-L.k[1]+L.K[0],rz-L.k[2]+L.K[1],L.K[0],L.K[1],L.shin);
   const foot=[ry-L.a[1]+L.A[0],rz-L.a[2]+L.A[1]];
   const wk=1-S(L.k[1]-.085,L.k[1]+.085,ry),wa=1-S(L.a[1]-.045,L.a[1]+.065,ry);
   const yy=(upper[0]*(1-wk)+lower[0]*wk)*(1-wa)+foot[0]*wa+hipDrop;
   const zz=(upper[1]*(1-wk)+lower[1]*wk)*(1-wa)+foot[1]*wa+back;
   const leg=1-S(-.15,.02,ry),blend=leg*weight;
   p[i+1]=(by*(1-blend)+yy*blend)*.5;p[i+2]=(bz*(1-blend)+zz*blend)*.5;
  }else if(!air){
   // Keep head and torso as coherent rotations, including a small forward lean.
   const w=limbs.forearms[i/3],bend=q*w*.68,arm=jointRotate74(by,bz,.22+hipDrop,back,bend*-1);p[i+1]=arm[0]*.5;p[i+2]=arm[1]*.5;
  }
 }
 return p;
}
function jumpPose74(m,phase,peak,moving){
 // Use the actual original takeoff/flight/landing frames; they already contain
 // vertical translation. Map only the airborne interval (frames 6..17) to
 // a ballistic arc, keeping anticipation and landing on the floor.
 const take=.22,land=.79,u=Math.max(0,Math.min(1,(phase-take)/(land-take)));
 const airborne=phase>take&&phase<land;
 const frame=phase<=take?6*phase/take:phase>=land?17+7*(phase-land)/(1-land):6+11*u;
 const p=pose(m,'jump',Math.min(24,frame)/30);
 let low=Infinity;for(let i=1;i<p.length;i+=3)low=Math.min(low,p[i]*2);
 // Remove source translation once, then add a single explicit flight trajectory.
 for(let i=1;i<p.length;i+=3)p[i]+=(-1.01-low)*.5;
 const h=airborne?4*peak*u*(1-u):0;
 if(airborne){
  const tuck=Math.sin(Math.PI*u)*.62;
  flex74(p,m,tuck,moving?.7:0,false,true);
 }
 // Do not re-anchor the lowest vertex while airborne: lifting knees should
 // change relative foot height, not jerk the entire torso up or down.
 for(let i=1;i<p.length;i+=3)p[i]+=h*.5;
 return {p,h,airborne};
}
