// Stage59: asymmetric layered rock and branching curve network.
function curveRock59(old,seed=0){
 const p=[],ix=[],N=8,phase=seed*.73;
 // Four cross-sections sampled from two cubic curves. The abrupt shoulder
 // between the middle sections represents a fracture, not a mesh subdivision.
 const upper=new THREE.CubicBezierCurve(new THREE.Vector2(.28,.84),new THREE.Vector2(.95,.83),new THREE.Vector2(1.04,.43),new THREE.Vector2(.91,.19));
 const lower=new THREE.CubicBezierCurve(new THREE.Vector2(.84,.13),new THREE.Vector2(1.16,-.12),new THREE.Vector2(.88,-.69),new THREE.Vector2(.32,-.79));
 const sections=[upper.getPoint(.46),upper.getPoint(1),lower.getPoint(.12),lower.getPoint(.76)];
 p.push(-.19,.85,.09);
 for(let j=0;j<4;j++){
  const q=sections[j],t=j/3;
  for(let k=0;k<N;k++){
   const a=k*Math.PI/4+.065*Math.sin(k*3+phase)+.045*(j%2);
   const ca=Math.cos(a),sa=Math.sin(a),r=q.x*(1+.16*Math.cos(a*3+phase)+.09*Math.sin(a*2+.8)+.06*Math.cos(a*5+phase));
   const x=Math.sign(ca)*Math.pow(Math.abs(ca),.66)*r-.22+.36*t;
   const z=Math.sign(sa)*Math.pow(Math.abs(sa),.73)*r*.84+.12-.18*t;
   const y=q.y+.20*x-.115*z+.09*Math.sin(a*2+phase)*(j===1||j===2?.9:.45);
   p.push(x,y,z);
  }
 }
 const bottom=p.length/3;p.push(.18,-.82,-.08);
 for(let k=0;k<N;k++){
  const n=(k+1)%N;ix.push(0,1+n,1+k);
  for(let j=0;j<3;j++){const a=1+j*N+k,b=1+j*N+n;ix.push(a,b,a+N,b,b+N,a+N);}
  ix.push(bottom,1+3*N+k,1+3*N+n);
 }
 const g=curveMesh58(p,ix);old.computeBoundingBox();
 const a=g.boundingBox,b=old.boundingBox,as=a.getSize(new THREE.Vector3()),bs=b.getSize(new THREE.Vector3()),ac=a.getCenter(new THREE.Vector3()),bc=b.getCenter(new THREE.Vector3());
 g.translate(-ac.x,-ac.y,-ac.z);g.scale(bs.x/as.x,bs.y/as.y,bs.z/as.z);g.translate(bc.x,bc.y,bc.z);
 g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return g;
}
function curveTreeBark59(records,type){
 const p=[],ix=[],V=(x,y,z)=>new THREE.Vector3(x,y,z),C=(a,b,c,d)=>new THREE.CubicBezierCurve3(a,b,c,d);
 const bend=(type%3-1)*.055,spine=C(V(0,-.004,0),V(-bend,.25,.018),V(bend,.60,-.025),V(bend*.55,.85,.025));
 curveTube58(spine,.057,.006,6,7,p,ix);
 const crowns=records.map(r=>r.part).filter(o=>o.material!=='bark'&&o.w>=.40).slice(0,7);
 crowns.forEach((o,i)=>{
  const end=V(o.x,o.y-.018,o.z),t=Math.max(.31,Math.min(.74,(o.y-.24)/.85)),a=spine.getPoint(t),d=end.clone().sub(a);
  const b=a.clone().addScaledVector(d,.20).add(V(0,.084,0)),c=a.clone().addScaledVector(d,.69).add(V(0,-.020,0));
  const branch=C(a,b,c,end);curveTube58(branch,.025-.0015*(i%4),.004,3,4,p,ix);
  const f=branch.getPoint(.55),ang=i*2.39996323+.6,tip=end.clone().add(V(Math.cos(ang)*o.w*.29,o.h*.13,Math.sin(ang)*o.d*.29));
  const dd=tip.clone().sub(f);curveTube58(C(f,f.clone().addScaledVector(dd,.22).add(V(0,.035,0)),f.clone().addScaledVector(dd,.76),tip),.008,.0018,2,3,p,ix);
 });
 const g=curveMesh58(p,ix),first=records[0];g.applyMatrix4(first.matrix.clone().multiply(matrix47(first.part).invert()));g.computeBoundingBox();g.computeBoundingSphere();return g;
}
