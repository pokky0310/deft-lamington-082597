import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
const s=fs.readFileSync(process.argv[2]||'world159-check.mjs','utf8');
const sec=(a,b)=>{let i=s.indexOf(a),j=s.indexOf(b,i+a.length);assert(i>=0&&j>i);return s.slice(i,j)};
const ctx=vm.createContext({console});
vm.runInContext(sec('const THREE = (() => {','// Bundled from three/examples/jsm/environments/RoomEnvironment.js')+'\n'+sec('function makePassengerEntrance101','function makeAutoParking159')+'\nglobalThis.api={T:THREE,makePassengerEntrance101}',ctx);
const {T,makePassengerEntrance101}=ctx.api;
for(const [floor,label] of [[0,'B1'],[-12,'B2'],[-20,'B3']]){const root=new T.Scene(),g=makePassengerEntrance101(T,floor,label);root.add(g);root.updateMatrixWorld(true);
 const ray=new T.Raycaster();
 function hits(x,y){ray.set(new T.Vector3(x,y+floor,45),new T.Vector3(0,0,1));ray.far=5.3;return ray.intersectObject(g,true)}
 for(const x of [-.47,0,.47])for(const y of [.35,.95,1.5,2.1])assert.equal(hits(x,y).length,0,'walking corridor blocked');
 assert(hits(-.79,1.5).length&&hits(.79,1.5).length&&hits(0,3.25).length,'physical frame absent');
 assert(g.getObjectByName('physical call panel backplate'));const letters=g.getObjectByName('physical LIFT '+label+' lettering'),first=new T.Matrix4();letters.getMatrixAt(0,first);assert(first.elements[12]>0,'text must read from screen left when viewed along +Z');
}
console.log('Stage101 physical B1–B3 entrance frame, clear original aperture and call panel PASS');
