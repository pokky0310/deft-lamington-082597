// Use the exact bundled THREE and production batching function, not a mock.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
const source=fs.readFileSync(process.argv[2]||'world159-check.mjs','utf8');
const start=source.indexOf('const THREE = (() => {');
const end=source.indexOf('// Bundled from three/examples/jsm/environments/RoomEnvironment.js');
const a=source.indexOf(' function compactDisplay95(clone){');
const b=source.indexOf(' function displayAudit95()',a);
assert(start>=0&&end>start&&a>=0&&b>a);
const context=vm.createContext({console});
vm.runInContext(source.slice(start,end)+'\nconst T=THREE,{mergeGeometries}=GeometryUtils116;\n'+source.slice(a,b)+'\nglobalThis.api={T,compactDisplay95};',context);
const {T,compactDisplay95}=context.api;
const sourceModel=new T.Group(),nested=new T.Group();
sourceModel.add(nested);sourceModel.position.set(7,2,-9);nested.position.set(2,-1,3);nested.rotation.y=.3;
const g=new T.BoxGeometry(1,2,3),m=new T.MeshStandardMaterial({color:0x456789});
for(let i=0;i<8;i++){const o=new T.Mesh(g,m);o.position.set(i*.3,0,-i*.5);o.rotation.y=i*.1;nested.add(o);}
const glass=new T.Mesh(g,new T.MeshStandardMaterial({transparent:true,opacity:.4}));nested.add(glass);
const hidden=new T.Mesh(g,m);hidden.visible=false;nested.add(hidden);
const clone=sourceModel.clone(true);
const vertices=o=>{
 o.updateWorldMatrix(true,true);
 const inv=o.matrixWorld.clone().invert(),p=new T.Vector3(),sets=[];
 o.traverseVisible(n=>{if(!n.isMesh||n.material!==m)return;const x=n.geometry,idx=x.index,attr=x.attributes.position,mat=new T.Matrix4().multiplyMatrices(inv,n.matrixWorld);for(let i=0;i<(idx?.count??attr.count);i++){p.fromBufferAttribute(attr,idx?idx.getX(i):i).applyMatrix4(mat);sets.push(p.toArray().map(v=>Math.round(v*1e5)).join(','));}});
 return sets.sort();
};
const before=vertices(clone);
compactDisplay95(clone);
const after=vertices(clone);
assert.equal(after.length,before.length);
// Float32 baking rounds vertices; compare all coordinates within 2e-5.
for(let i=0;i<after.length;i++){const aa=after[i].split(',').map(Number),bb=before[i].split(',').map(Number);for(let j=0;j<3;j++)assert(Math.abs(aa[j]-bb[j])<=2,'vertex changed');}
assert.equal(clone.userData.batch95.before,8);
assert.equal(clone.userData.batch95.after,1);
assert.equal(clone.userData.batch95.triangles,8*12);
assert.equal(nested.children.length,10,'shared original was changed');
let remainingGlass=0,remainingHidden=0;
clone.traverse(n=>{if(n.isMesh&&n.material.transparent)remainingGlass++;if(n.isMesh&&!n.visible)remainingHidden++;});
assert.equal(remainingGlass,1);assert.equal(remainingHidden,1);
console.log('Stage95 real bundled THREE static geometry, transform, material, transparency and source isolation PASS',clone.userData.batch95);
