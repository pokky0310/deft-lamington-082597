import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
const s=fs.readFileSync(process.argv[2]||'world159-check.mjs','utf8');
function sec(a,b){const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i);return s.slice(i,j);}
const context=vm.createContext({console,document:{getElementById:()=>({checked:false})}});
vm.runInContext(sec('const THREE = (() => {','// Bundled from three/examples/jsm/environments/RoomEnvironment.js')+'\n'+sec('function cutGarageInterior99','function cutHomeShaft159')+'\n'+sec('function dragLook83','function cameraDragGain83')+'\nglobalThis.api={T:THREE,cutGarageInterior99,dragLook83};',context);
const {T,cutGarageInterior99,dragLook83}=context.api;
const r=new T.Group(),house=new T.Group();r.add(house);r.position.set(-925,36,310);r.rotation.x=-Math.PI/2;
const material=new T.MeshStandardMaterial({side:T.DoubleSide});
const wall=new T.Mesh(new T.BoxGeometry(40,.2,6),material);wall.position.set(33.7,30,-3);house.add(wall);
const outside=new T.Mesh(new T.BoxGeometry(2,2,2),material);outside.position.set(10,30,-3);house.add(outside);const original=outside.geometry;
const audit=cutGarageInterior99(T,r,house);assert.equal(audit.length,1);assert(audit[0].cut>0);assert.equal(outside.geometry,original);assert.equal(wall.material,material);assert(wall.geometry.attributes.uv.count>0);
r.updateMatrixWorld(true);const ray=new T.Raycaster();const view=(x,y,z)=>r.localToWorld(new T.Vector3(x,y,z));
const hit=(x,z)=>{const a=view(x,28,z),b=view(x,32,z);ray.set(a,b.clone().sub(a).normalize());ray.far=4;return ray.intersectObject(wall).length;};
assert.equal(hit(33.7,-3),0,'actual aisle obstructed');assert(hit(15,-3)>0,'retained outside wall missing');assert(hit(33.7,-.5)>0,'retained upper wall missing');
const d=dragLook83(100,50,.007);assert(d.yaw<-.6&&d.pitch>.2);context.document.getElementById=()=>({checked:true});const inv=dragLook83(100,50,.007);assert(inv.yaw>.6&&inv.pitch<-.2);
console.log('Stage99 actual Three clipping and signed camera direction PASS',audit,d,inv);
