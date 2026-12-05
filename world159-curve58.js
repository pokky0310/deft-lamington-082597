// Curve-defined geometry, sampled once and shared by instances.
function curveMesh58(p,ix){const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return g;}
function curveTube58(curve,r0,r1,rings,sides,p,ix){
 const base=p.length/3,ref=new THREE.Vector3(1,0,0),u=new THREE.Vector3(),v=new THREE.Vector3();
 for(let j=0;j<rings;j++){const t=j/(rings-1),c=curve.getPoint(t),d=curve.getTangent(t).normalize();if(Math.abs(d.x)>.85)ref.set(0,0,1);else ref.set(1,0,0);u.crossVectors(ref,d).normalize();v.crossVectors(d,u).normalize();const r=r1+(r0-r1)*Math.pow(1-t,1.18);for(let k=0;k<sides;k++){const a=k*2*Math.PI/sides,rr=r*(1+.07*Math.cos(a*3+t*2));p.push(c.x+rr*(u.x*Math.cos(a)+v.x*Math.sin(a)),c.y+rr*(u.y*Math.cos(a)+v.y*Math.sin(a)),c.z+rr*(u.z*Math.cos(a)+v.z*Math.sin(a)));}}
 for(let j=0;j<rings-1;j++)for(let k=0;k<sides;k++){const a=base+j*sides+k,b=base+j*sides+(k+1)%sides,c=a+sides,d=b+sides;ix.push(a,b,c,b,d,c);}
 const bot=p.length/3;p.push(...curve.getPoint(0).toArray());const top=p.length/3;p.push(...curve.getPoint(1).toArray());for(let k=0;k<sides;k++){const n=(k+1)%sides,last=base+(rings-1)*sides;ix.push(bot,base+n,base+k,top,last+k,last+n);}
}
function curveTreeBark58(records,type){
 const p=[],ix=[],V=(x,y,z)=>new THREE.Vector3(x,y,z),curve=(a,b,c,d)=>new THREE.CubicBezierCurve3(a,b,c,d);
 const bend=(type%3-1)*.045,spine=curve(V(0,-.004,0),V(-bend,.28,.015),V(bend,.58,-.022),V(bend*.55,.82,.02));
 curveTube58(spine,.052,.008,6,7,p,ix);
 const leaves=records.map(r=>r.part).filter(o=>o.material!=='bark'&&o.w>=.40).slice(0,7);
 leaves.forEach((o,i)=>{const end=V(o.x,o.y-.035,o.z),t=Math.max(.34,Math.min(.77,(o.y-.22)/.82)),a=spine.getPoint(t),d=end.clone().sub(a),b=a.clone().addScaledVector(d,.25).add(V(0,.075,0)),c=a.clone().addScaledVector(d,.72).add(V(0,-.035,0));curveTube58(curve(a,b,c,end),.021-.001*(i%4),.004,4,5,p,ix);});
 const g=curveMesh58(p,ix);const first=records[0];g.applyMatrix4(first.matrix.clone().multiply(matrix47(first.part).invert()));g.computeBoundingBox();g.computeBoundingSphere();return g;
}
function curveRock58(old,seed=0,rings=4,sides=8){
 const p=[],ix=[],profile=new THREE.CubicBezierCurve(new THREE.Vector2(0,.79),new THREE.Vector2(1.34,.66),new THREE.Vector2(1.48,-.66),new THREE.Vector2(0,-.78));
 const phase=seed*.71;p.push(.14,.79,-.09);
 for(let j=1;j<=rings;j++){const t=j/(rings+1),q=profile.getPoint(t);for(let k=0;k<sides;k++){const a=k*2*Math.PI/sides,rad=q.x*(1+.14*Math.cos(3*a+phase+t*2)+.10*Math.sin(2*a-t*2.1)+.055*Math.cos(5*a+phase));const ca=Math.cos(a),sa=Math.sin(a);p.push(Math.sign(ca)*Math.pow(Math.abs(ca),.82)*rad+.14*(1-t)-.14*t,q.y+.12*Math.sin(a+phase)*Math.sin(Math.PI*t)+.065*Math.cos(a*3)*Math.sin(Math.PI*t),Math.sign(sa)*Math.pow(Math.abs(sa),.88)*rad*.88-.09*(1-t)+.12*t);}}
 const bottom=p.length/3;p.push(-.14,-.78,.12);
 for(let k=0;k<sides;k++){const n=(k+1)%sides;ix.push(0,1+n,1+k);for(let j=0;j<rings-1;j++){const a=1+j*sides+k,b=1+j*sides+n;ix.push(a,b,a+sides,b,b+sides,a+sides);}ix.push(bottom,1+(rings-1)*sides+k,1+(rings-1)*sides+n);}
 const g=curveMesh58(p,ix);old.computeBoundingBox();const a=g.boundingBox,b=old.boundingBox,as=a.getSize(new THREE.Vector3()),bs=b.getSize(new THREE.Vector3()),ac=a.getCenter(new THREE.Vector3()),bc=b.getCenter(new THREE.Vector3());g.translate(-ac.x,-ac.y,-ac.z);g.scale(bs.x/as.x,bs.y/as.y,bs.z/as.z);g.translate(bc.x,bc.y,bc.z);g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();return g;
}
