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
const context=vm.createContext({console,URLSearchParams});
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

// Execute the generated camera branches with genuine Three objects. A syntax
// check alone cannot catch a reference to a local variable in another scope.
function section(from,to){
 const i=source.indexOf(from),j=source.indexOf(to,i+from.length);
 assert(i>=0&&j>i,from);return source.slice(i,j);
}
const cameraSource=[
 section('function cameraDistance82(','const passage82='),
 section('function recoverCamera80(','function garageCamera80('),
 section('function worldCamera83(','function houseCamera80('),
 section(' function renderJoinedGarage86(',' function ensureGarage90(')
].join('\n');
vm.runInContext(`
const root=new THREE.Group(),camera=new THREE.PerspectiveCamera(),actor=new THREE.Group(),rig=new THREE.Group();
const camRecovery80=new WeakMap(),cameraAudit80={shortened:0,lastDistance:0};
const window={world159WalkView75:0},location={search:''};
let fraction96=.5,near96=false,rendered96=0,fade96=0,trafficDt96=0,cameraStep96=0;
const human119={state:'walk',camera:dt=>{cameraStep96=dt;}};
const collision159={cameraClear:(a,b)=>a.clone().lerp(b,fraction96)},secret36=null;
const estateDomain83=()=>near96,houseDomain83=()=>near96;
const sweepQuery62=()=>({t:fraction96}),coords=(x,y,z)=>new THREE.Vector3(x,y,z);
const avatarFade83=(a,d)=>{fade96=d;};
const parkingScene159={physicalView90(){}},ap159={inPassenger:false},lift145={phase:'basement'};
const ensureGarage90=()=>root,syncGaragePose90=()=>{},garageClear80=(g,a,b)=>a.clone().lerp(b,fraction96);
const updateTraffic55=dt=>{trafficDt96=dt;},updateMap59=()=>{},renderMain90=()=>{rendered96++;};
`+cameraSource+`
globalThis.cameraTest96=()=>{
 const anchor=actor.position.clone().add(new THREE.Vector3(0,.3,0));
 const desired=anchor.clone().add(new THREE.Vector3(0,0,4));
 const distance=()=>camera.position.distanceTo(anchor);
 camera.position.copy(desired);worldCamera83(actor,.05);const outdoor=distance();
 near96=true;fraction96=.4;camera.position.copy(desired);worldCamera83(actor,.05);const house=distance();
 fraction96=1;camera.position.copy(desired);worldCamera83(actor,.05);const held=distance();
 for(let i=0;i<30;i++){camera.position.copy(desired);worldCamera83(actor,.05);}
 const released=distance();
 fraction96=.5;camera.position.copy(desired);renderJoinedGarage86(actor,new THREE.Vector3(),.5,0,false);const garage=distance();
 return {outdoor,house,held,released,garage,cameraStep96,trafficDt96,rendered96,fade96};
};`,context);
const result=context.cameraTest96();
assert(result.outdoor>0&&result.outdoor<=2,'outside wall must obstruct');
assert(result.house>0&&result.house<=1.6+1e-8,'residence wall must obstruct');
assert(Math.abs(result.held-result.house)<1e-8,'wall release must hold');
assert(result.released>result.held&&result.released<4,'release must recover gradually');
assert(result.garage>0&&result.garage<=2,'garage wall must obstruct');
assert.equal(result.cameraStep96,.05);assert.equal(result.trafficDt96,.05);assert.equal(result.rendered96,1);
assert(Math.abs(result.fade96-result.garage)<1e-8);
console.log('Stage96 generated exterior/residence/garage camera execution, occlusion and smooth recovery PASS',result);

// Execute exhibit creation/reposition/removal in its own scope, then query the
// actual garage camera index from a different scope (same architecture as game).
const displaySource=section(' const displayClones=new Map();',' const columnParts=[]');
const indexSource=section('function garageIndex80(s){','function visible80(');
vm.runInContext(`
let favorite97=['a','b'];
const displayScene97=new T.Scene(),gallery97=new T.Group();
displayScene97.add(gallery97);
const ids97=['a','b','c'],src97=new T.Group(),geo97=new T.BoxGeometry(1,1,1),mat97=new T.MeshStandardMaterial();
for(let i=0;i<4;i++){const m=new T.Mesh(geo97,mat97);m.position.x=i;src97.add(m);}
function createGallery97(){
 const scene=displayScene97,b1Gallery=gallery97,ids=ids97;
 const loadParkingFavorites159=()=>favorite97,parkingPlan159=(ids,id)=>({x:favorite97.indexOf(id)*10,yaw:0,z:0});
 const parkingMinY39=()=>-.5;
 `+displaySource+`
 return {setDisplays,displayAudit95};
}
const displays97=createGallery97();
function createIndex97(){
 const garageCameraCache80=new WeakMap(),cameraAudit80={};
 const rig=new T.Group(),human119={actor:()=>null},parkingScene159={};
 `+indexSource+`
 return garageIndex80;
}
const index97=createIndex97();
globalThis.displayTest97=()=>{
 const initial=index97(displayScene97);
 displays97.setDisplays(()=>src97,'none',true,true,1000);
 const added=index97(displayScene97);
 displays97.setDisplays(()=>src97,'none',true,true,2000);
 const second=index97(displayScene97);
 favorite97=['b','a'];
 displays97.setDisplays(()=>src97,'none',true,true,3000);
 const swapped=index97(displayScene97);
 const a=gallery97.children.find(x=>x.name==='B1 static a');
 const b=gallery97.children.find(x=>x.name==='B1 static b');
 const aX=a.position.x,bX=b.position.x;
 favorite97=['b'];
 displays97.setDisplays(()=>src97,'none',true,true,4000);
 const removed=index97(displayScene97);
 const reused=index97(displayScene97);
 return {initial:initial.items.length,added:added.items.length,second:second.items.length,swapped:swapped.items.length,removed:removed.items.length,reused:removed===reused,revisions:[initial.revision97,added.revision97,second.revision97,swapped.revision97,removed.revision97],aX,bX,sourceCount:src97.children.length};
};`,context);
const displayResult=context.displayTest97();
assert.equal(displayResult.initial,0);assert.equal(displayResult.added,1);assert.equal(displayResult.second,2);assert.equal(displayResult.swapped,2);assert.equal(displayResult.removed,1);assert.equal(displayResult.reused,true);
assert.deepEqual(Array.from(displayResult.revisions),[0,1,2,4,5]);
assert.equal(displayResult.aX,10);assert.equal(displayResult.bX,0);assert.equal(displayResult.sourceCount,4);
console.log('Stage97 real exhibit lifecycle and physical camera index refresh PASS',displayResult);
