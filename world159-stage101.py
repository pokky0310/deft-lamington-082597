"""Restore the recognizable physical B1 passenger elevator entrance."""
def stage101(data):
 s=data.decode()
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:100],s.count(a))
  s=s.replace(a,b,1)
 rep('function makeAutoParking159(T,ids){',r'''
function makePassengerEntrance101(T,floor,label){
 const g=new T.Group();g.name='WORLD159 permanent '+label+' elevator entrance';g.position.set(0,floor,49.48);
 const oak=new T.MeshStandardMaterial({color:0x77583f,roughness:.72}),satin=new T.MeshStandardMaterial({color:0x9b9e99,roughness:.35,metalness:.52}),stone=new T.MeshStandardMaterial({color:0x77736a,roughness:.78}),black=new T.MeshStandardMaterial({color:0x202a2d,roughness:.52}),light=new T.MeshBasicMaterial({color:0xece1c9}),cyan=new T.MeshBasicMaterial({color:0x9be2d5});
 const box=(name,mat,x,y,z,w,h,d)=>{const q=new T.Mesh(new T.BoxGeometry(w,h,d),mat);q.name=name;q.position.set(x,y,z);g.add(q);return q;};
 // The original 1.24m two-leaf opening and its real sliding door are retained.
 // Frame pieces remain outside the actual .98m walk corridor.
 for(const side of [-1,1]){
  box('oak outer jamb',oak,side*1.33,1.48,0,.98,2.96,.22);
  box('brushed inner jamb',satin,side*.79,1.35,-.10,.15,2.70,.18);
  box('warm jamb light',light,side*.70,1.35,-.205,.034,2.53,.027);
  box('stone plinth',stone,side*1.33,.08,-.08,.98,.16,.22);
 }
 box('oak lintel',oak,0,2.96,0,3.64,.30,.24);
 box('lift header',black,0,3.25,-.11,2.54,.43,.17);
 box('flush threshold',satin,0,.012,.25,1.29,.024,.42);
 box('physical call panel backplate',black,1.43,1.22,-.22,.26,.45,.09);
 box('call button indicator',cyan,1.43,1.20,-.275,.11,.10,.03);
 // Actual solid emissive letter meshes, not an overlay or a billboard.
 const font={L:['100','100','100','100','111'],I:['111','010','010','010','111'],F:['111','100','110','100','100'],T:['111','010','010','010','010'],B:['110','101','110','101','110'],'1':['010','110','010','010','111'],'2':['110','001','010','100','111'],'3':['110','001','010','001','110']};
 const text='LIFT '+label,px=.043,positions=[];
 for(let n=0;n<text.length;n++)for(let row=0;row<5;row++)for(let col=0;col<3;col++)if(font[text[n]]?.[row]?.[col]==='1')positions.push([-(n*4+col-(text.length*4-2)/2)*px,3.25+(2-row)*px,-.212]);
 const letters=new T.InstancedMesh(new T.BoxGeometry(px*.88,px*.88,.022),light,positions.length),matrix=new T.Matrix4();
 positions.forEach(([x,y,z],i)=>letters.setMatrixAt(i,matrix.makeTranslation(x,y,z)));letters.name='physical LIFT '+label+' lettering';letters.instanceMatrix.needsUpdate=true;letters.computeBoundingSphere();g.add(letters);
 return g;
}
function makeAutoParking159(T,ids){''')
 rep('const passengerPose=(height,open=1)=>','''const entrances101=landings.filter(y=>y!==6.106).map(y=>makePassengerEntrance101(T,y,y===0?'B1':y===-12?'B2':'B3'));
 entrances101.forEach(g=>passenger.add(g));
 const passengerPose=(height,open=1)=>''')
 # Add probe to actual scene, from realistic eye position through the actual opening.
 rep(" if(new URLSearchParams(location.search).has('verify100'))window.world159Route100=(age)=>{",r'''
 if(new URLSearchParams(location.search).has('verify101'))window.world159Entrance101=(floor=0)=>{
  if(!ready||!parkingScene159)return null;
  const g=ensureGarage90(),o=parkingOrigin159(),label=floor===0?'B1':floor===-12?'B2':'B3',entry=g.getObjectByName('WORLD159 permanent '+label+' elevator entrance');
  if(!entry)return null;
  const r=new THREE.Raycaster(),terrain=northernTerrain28.getObjectByName('WORLD143_SouthCliffTerrain'),targets=[root,g,terrain].filter(Boolean);
  scene.updateMatrixWorld(true);
  const test=(x,y,z)=>{const eye=o.clone().add(new THREE.Vector3(x,floor+y,floor===0?42:46)),target=o.clone().add(new THREE.Vector3(x,floor+y,z)),delta=target.clone().sub(eye);r.set(eye,delta.normalize());r.near=.02;r.far=eye.distanceTo(target)+.08;
   const hit=r.intersectObjects(targets,true).find(h=>visible80(h.object)&&(!h.object.material?.transparent||h.object.material.opacity>.5));
   let belongs=false;for(let v=hit?.object;v;v=v.parent)if(v===entry)belongs=true;
   return {name:hit?.object.name||null,distance:hit?.distance??null,belongs};};
  return {floor,main:entry.parent?.parent===g&&g.parent===scene,header:test(0,3.25,49.27),left:test(-.79,1.5,49.27),right:test(.79,1.5,49.27),opening:test(0,1.2,50.2),position:entry.getWorldPosition(new THREE.Vector3()).toArray()};
 };
 if(new URLSearchParams(location.search).has('verify100'))window.world159Route100=(age)=>{''')
 return s.encode()
if __name__=='__main__':
 import sys,pathlib
 pathlib.Path(sys.argv[2]).write_bytes(stage101(pathlib.Path(sys.argv[1]).read_bytes()))
