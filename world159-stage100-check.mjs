import fs from 'node:fs';import assert from 'node:assert/strict';import vm from 'node:vm';
const s=fs.readFileSync(process.argv[2]||'world159-check.mjs','utf8');
const sec=(a,b)=>{const i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i);return s.slice(i,j);};
const ctx=vm.createContext({console});
vm.runInContext(sec('const THREE = (() => {','// Bundled from three/examples/jsm/environments/RoomEnvironment.js')+'\n'+sec('function vehicleLinkPath159','const homeLift159=')+'\n'+sec('function wallSweep100','function createResidenceCollision159')+'\n'+sec('function vehicleLinkOffset100','function tickVehicleLink159')+'\nglobalThis.api={T:THREE,vehicleLinkPath159,vehicleLinkPose159,makeVehicleLink159,wallSweep100,vehicleLinkOffset100}',ctx);
const {T,vehicleLinkPath159,vehicleLinkPose159,makeVehicleLink159,wallSweep100,vehicleLinkOffset100}=ctx.api;
const pts=vehicleLinkPath159(T,new T.Vector3(7.8,0,67.96)),link=makeVehicleLink159(T,pts),world=new T.Scene();world.add(link.scene);
assert(link.scene.isGroup&&!link.scene.isScene&&link.scene.parent===world);assert(link.shell.children.length>20);
world.updateMatrixWorld(true);
for(let i=0;i<=100;i++){const p=vehicleLinkPose159(T,pts,i/100);const roof=new T.Raycaster(p.clone().add(new T.Vector3(0,.3,0)),new T.Vector3(0,1,0),0,5);const hits=roof.intersectObject(link.shell,true);if(p.y< -4.5&&!link.shafts.some(q=>p.x>=q[0]&&p.x<=q[1]&&p.z>=q[2]&&p.z<=q[3]))assert(hits.length,'roof missing '+p.toArray());}
assert.equal(vehicleLinkOffset100(T,0,.35),.69);assert.equal(vehicleLinkOffset100(T,1,.35),.35);
const material=new T.MeshBasicMaterial({side:T.DoubleSide}),g=new T.BufferGeometry();
g.setAttribute('position',new T.Float32BufferAttribute([-3,0,0,-.8,0,0,-.8,0,2,-3,0,0,-.8,0,2,-3,0,2,.8,0,0,3,0,0,3,0,2,.8,0,0,3,0,2,.8,0,2],3));
const mesh=new T.Mesh(g,material);mesh.updateMatrixWorld(true);
const crossing=x=>wallSweep100(T,mesh,new T.Vector3(x,-.5,0),new T.Vector3(x,.5,0));
assert(crossing(-1.5)&&crossing(1.5));assert(!crossing(0),'phantom doorway blocked');assert(crossing(.72),'body radius penetrates wall edge');
console.log('Stage100 permanent route, open shaft, exact endpoints, physical wall/opening sweep PASS',link.shell.children.length);
