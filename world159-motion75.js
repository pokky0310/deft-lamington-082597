// Stage75: fixed segment lengths and continuous joint transforms.
const rigCache75=new WeakMap();
function rig75(m){
 let r=rigCache75.get(m);if(r)return r;
 const rest=m.frames.idle,n=m.nv,legs=[],arms=[];
 function centre(side,height,wide=false){
  let x=0,y=0,z=0,k=0;
  for(let i=0;i<n;i++){const a=rest[i*3]*2,b=rest[i*3+1]*2,c=rest[i*3+2]*2;if(a*side>(wide?.20:.035)&&Math.abs(b-height)<.065){x+=a;y+=b;z+=c;k++;}}
  return k?[x/k,y/k,z/k]:[side*(wide?.28:.14),height,0];
 }
 for(const side of [-1,1]){
  legs.push({hip:centre(side,-.18),knee:centre(side,-.53),ankle:centre(side,-.88)});
  arms.push({shoulder:centre(side,.43,true),elbow:centre(side,.12,true),wrist:centre(side,-.13,true)});
 }
 r={rest,legs,arms};rigCache75.set(m,r);return r;
}
function rotate75(y,z,cy,cz,a){const c=Math.cos(a),s=Math.sin(a),dy=y-cy,dz=z-cz;return [cy+c*dy-s*dz,cz+s*dy+c*dz];}
function articulated75(p,m,opts){
 const {crouch=0,seat=0,air=0,lean=0,reach=0,phase=0,moving=false}=opts,r=rig75(m),s=T.MathUtils.smoothstep;
 const bend=Math.max(crouch,seat,air),limbs=limbs73(m);
 if(bend<.0001&&reach<.0001)return p;
 const legPose=r.legs.map((L,j)=>{
  const h=L.hip,k=L.knee,a=L.ankle,w=moving?Math.sin(phase+j*Math.PI)*.12*crouch:0;
  const th=-1.00*crouch-1.51*seat-.80*air+w,sh=.87*crouch+.08*seat+.72*air-w;
  const K=rotate75(k[1],k[2],h[1],h[2],th),A=rotate75(a[1]+K[0]-k[1],a[2]+K[1]-k[2],K[0],K[1],sh);
  return {h,k,a,K,A,th,sh};
 });
 const drop=seat||air?0:-Math.max(0,...legPose.map(L=>L.A[0]-L.a[1])),back=-.11*crouch;
 const armPose=r.arms.map((L,j)=>{
  const h=L.shoulder,k=L.elbow,upper=-.28*crouch-.28*seat-.68*air-.86*reach,lower=-.75*crouch-.43*seat-.62*air-.48*reach;
  const K=rotate75(k[1],k[2],h[1],h[2],upper);
  return {h,k,K,upper,lower};
 });
 for(let i=0;i<p.length;i+=3){
  const j=i/3,x=r.rest[i]*2,y=r.rest[i+1]*2,z=r.rest[i+2]*2,L=legPose[x<0?0:1],A=armPose[x<0?0:1];
  const oy=p[i+1]*2,oz=p[i+2]*2;
  const body=rotate75(y,z,-.18,0,lean+.24*crouch);
  let yy=body[0]+drop,zz=body[1]+back;
  if(y<-.09){
   const u=rotate75(y,z,L.h[1],L.h[2],L.th),v=rotate75(y+L.K[0]-L.k[1],z+L.K[1]-L.k[2],L.K[0],L.K[1],L.sh),f=[y+L.A[0]-L.a[1],z+L.A[1]-L.a[2]];
   const k=1-s(y,L.k[1]-.055,L.k[1]+.055),a=1-s(y,L.a[1]-.035,L.a[1]+.045),w=1-s(y,-.22,-.09);
   yy+=( ((u[0]*(1-k)+v[0]*k)*(1-a)+f[0]*a)+drop-yy)*w;
   zz+=( ((u[1]*(1-k)+v[1]*k)*(1-a)+f[1]*a)+back-zz)*w;
  }
  const aw=limbs.arms[j];
  if(aw>.001){
   const u=rotate75(y,z,A.h[1],A.h[2],A.upper),v=rotate75(y+A.K[0]-A.k[1],z+A.K[1]-A.k[2],A.K[0],A.K[1],A.lower),w=1-s(y,A.k[1]-.07,A.k[1]+.07);
   const arm=rotate75(u[0]*(1-w)+v[0]*w,u[1]*(1-w)+v[1]*w,-.18,0,lean+.24*crouch);
   yy+=(arm[0]+drop-yy)*aw;zz+=(arm[1]+back-zz)*aw;
  }
  const mix=Math.min(1,Math.max(bend,reach)*1.6);
  p[i+1]=(oy+(yy-oy)*mix)*.5;p[i+2]=(oz+(zz-oz)*mix)*.5;
 }
 return p;
}
let reachUntil75=0;
function jump75(m,phase,moving){
 const u=T.MathUtils.clamp(phase,0,1),take=.19,land=.79,flight=T.MathUtils.clamp((u-take)/(land-take),0,1),inAir=u>take&&u<land;
 const prep=u<take?Math.sin(Math.PI*u/take):0,absorb=u>land?Math.sin(Math.PI*(u-land)/(1-land)):0;
 const tuck=inAir?Math.sin(Math.PI*flight):0;
 const p=pose(m,'idle',0);
 articulated75(p,m,{crouch:.68*prep+.62*absorb,air:.82*tuck,lean:.09*tuck,reach:.22*tuck});
 // Reference root to standing floor only on the ground; preserve knee tuck in flight.
 let low=Infinity;for(let i=1;i<p.length;i+=3)low=Math.min(low,p[i]*2);
 const h=inAir?4*airPeak42*flight*(1-flight):0;
 const offset=inAir?h*.5:(-1.01-low)*.5;
 for(let i=1;i<p.length;i+=3)p[i]+=offset;
 return {p,h,inAir};
}
function seatPose75(){
 if(!mesh||!data)return false;const m=data[person];poseCursor159=0;
 const p=pose(m,'idle',0);articulated75(p,m,{seat:1});updateMesh(p);return true;
}
// Actual avatar mesh triangle subset, not a separately invented hand model.
let armsView75=null,armsOwner75=null;
function viewArms75(camera,scene){
 if(!mesh||!data||!mesh.geometry||!mesh.material)return null;
 if(armsOwner75!==mesh){
  if(armsView75){armsView75.geometry.dispose();if(armsView75.material!==mesh.material)armsView75.material.dispose();}
  const m=data[person],r=rig75(m),a=limbs73(m).arms,uv=mesh.geometry.attributes.uv,positions=[],uvs=[],side=[];
  for(let f=0;f<m.faces.length;f++){const face=m.faces[f];if(face.length!==3||face.some(j=>a[j]<.72))continue;for(let k=0;k<3;k++){const j=face[k];positions.push(r.rest[j*3],r.rest[j*3+1],r.rest[j*3+2]);side.push(r.rest[j*3]<0?0:1);if(uv)uvs.push(uv.getX(f*3+k),uv.getY(f*3+k));}}
  if(!positions.length)return null;
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(positions,3));if(uvs.length)g.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));g.computeVertexNormals();
  const material=Array.isArray(mesh.material)?mesh.material[0]:mesh.material;
  const mat=new T.MeshBasicMaterial({map:material.map||null,color:material.color||0xffffff,side:T.DoubleSide,depthTest:true});
  armsView75=new T.Mesh(g,mat);armsView75.frustumCulled=false;armsView75.name='Actual avatar first-person forearms';armsView75.userData={rest:new Float32Array(positions),side};armsOwner75=mesh;
 }
 const g=armsView75.geometry,attr=g.attributes.position,rest=armsView75.userData.rest,side=armsView75.userData.side,r=rig75(data[person]);
 const reach=Math.max(0,Math.sin(Math.PI*T.MathUtils.clamp((reachUntil75-performance.now())/650,0,1))),swing=motion72.lastSpeed>.15?Math.sin(gaitClock30*8)*.09:0;
 for(let i=0;i<attr.count;i++){const j=i*3,k=side[i],h=r.arms[k].shoulder,dy=rest[j+1]*2-h[1],dz=rest[j+2]*2-h[2],angle=1.06+reach*.48+(k?swing:-swing),v=rotate75(dy,dz,0,0,angle);
  attr.setXYZ(i,rest[j]*2-h[0]+(k?.25:-.25),v[0]-.24,v[1]-.18-reach*.18);}
 attr.needsUpdate=true;armsView75.position.copy(camera.position);armsView75.quaternion.copy(camera.quaternion);scene.add(armsView75);return armsView75;
}
