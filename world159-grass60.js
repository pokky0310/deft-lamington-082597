// Stage60: grass ribbons sampled from quadratic curves, generated once.
function curvedGrass60(){
 const p=[],idx=[];
 for(let i=0;i<4;i++){
  const a=i*2.39996323,dx=Math.cos(a),dz=Math.sin(a),h=.20+i*.067,w=.013+(i%3)*.005;
  const path=new THREE.QuadraticBezierCurve3(new THREE.Vector3(0,0,0),new THREE.Vector3(dx*.018,h*.64,dz*.018),new THREE.Vector3(dx*.15,h,dz*.15));
  const base=p.length/3;
  for(const t of [0,.57]){const c=path.getPoint(t),r=w*(1-.68*t);p.push(c.x-dz*r,c.y,c.z+dx*r,c.x+dz*r,c.y,c.z-dx*r);}
  p.push(...path.getPoint(1).toArray());idx.push(base,base+1,base+2,base+1,base+3,base+2,base+2,base+3,base+4);
 }
 return curveMesh58(p,idx);
}
