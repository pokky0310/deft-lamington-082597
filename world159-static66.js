// Stage66: combine only explicitly static, opaque architectural trim.
// Original nodes and geometry remain available to collision and interaction systems.
const houseBatch66={eligible:0,originals:0,batches:0,triangles:0,skipped:0};
function batchHouse66(house){
 if(!touchDevice40)return;
 const pattern=/^(?:V\d+_(?:study_book\d+_\d+|gallery_relief\d+_\d+|rug_weave\d+|walk_joint\d+|study_oak_plank\d+|deck_joint[\d.]+|joint[\d.]+|cinema_front_rib\d+_\d+|spa_travertine_\d+_\d+|wc_wall_panel\d+_\d+|cinema_acoustic_\d+_\d+|drain_slot\d+)|mediaSlat\d+_\d+|headboard\d+_\d+)$/;
 house.updateWorldMatrix(true,true);
 const inv=house.matrixWorld.clone().invert(),groups=new Map(),m=new THREE.Matrix4(),v=new THREE.Vector3();
 house.traverse(o=>{
  if(!o.isMesh||o.isSkinnedMesh||o.isInstancedMesh||!o.visible||!pattern.test(o.name)||Array.isArray(o.material)||!o.material||o.material.transparent||o.material.alphaTest>0||o.children.length)return;
  for(let parent=o.parent;parent&&parent!==house;parent=parent.parent){if(!parent.visible)return;}
  const g=o.geometry,a=g.attributes.position;if(!a||a.count>16000||Object.keys(g.morphAttributes).length||g.groups.length>1||g.drawRange.start!==0||g.drawRange.count<(g.index?.count??a.count))return;
  const attrs=Object.keys(g.attributes).sort();if(attrs.some(k=>!['position','normal','color','uv','uv1'].includes(k)))return;
  m.multiplyMatrices(inv,o.matrixWorld);if(m.determinant()<=0)return;
  if(!g.boundingBox)g.computeBoundingBox();const b=g.boundingBox.clone().applyMatrix4(m),sz=b.getSize(v);if(Math.max(sz.x,sz.y,sz.z)>12)return;
  b.getCenter(v);
  const key=[o.material.uuid,o.renderOrder,o.castShadow,o.receiveShadow,o.layers.mask,attrs.map(k=>k+':'+g.attributes[k].itemSize).join(','),Math.floor(v.x/8),Math.floor(v.y/8),Math.floor(v.z/5)].join('|');
  if(!groups.has(key))groups.set(key,[]);
  groups.get(key).push({o,m:m.clone(),attrs});houseBatch66.eligible++;
 });
 for(const group of groups.values()){
  if(group.length<3){houseBatch66.skipped+=group.length;continue;}
  const chunks=[];let list=[],n=0;
  for(const item of group){const count=item.o.geometry.attributes.position.count;if(n+count>60000&&list.length){chunks.push(list);list=[];n=0;}list.push(item);n+=count;}
  if(list.length)chunks.push(list);
  for(const items of chunks){
   if(items.length<3){houseBatch66.skipped+=items.length;continue;}
   const first=items[0],attrs=first.attrs,total=items.reduce((a,b)=>a+b.o.geometry.attributes.position.count,0),totalIndices=items.reduce((a,b)=>a+(b.o.geometry.index?.count??b.o.geometry.attributes.position.count),0);
   const arrays=Object.fromEntries(attrs.map(k=>[k,new Float32Array(total*first.o.geometry.attributes[k].itemSize)])),idx=new Uint16Array(totalIndices),normalMatrix=new THREE.Matrix3(),p=new THREE.Vector3();
   let offset=0,io=0;
   for(const item of items){
    const g=item.o.geometry,num=g.attributes.position.count;normalMatrix.getNormalMatrix(item.m);
    for(const k of attrs){const a=g.attributes[k],target=arrays[k],stride=a.itemSize;
     for(let i=0;i<num;i++){const base=(offset+i)*stride;
      if(k==='position'||k==='normal'){p.fromBufferAttribute(a,i);if(k==='position')p.applyMatrix4(item.m);else p.applyNormalMatrix(normalMatrix);target[base]=p.x;target[base+1]=p.y;target[base+2]=p.z;}
      else{target[base]=a.getX(i);if(stride>1)target[base+1]=a.getY(i);if(stride>2)target[base+2]=a.getZ(i);if(stride>3)target[base+3]=a.getW(i);}
     }
    }
    if(g.index){for(let i=0;i<g.index.count;i++)idx[io++]=offset+g.index.getX(i);}else for(let i=0;i<num;i++)idx[io++]=offset+i;
    offset+=num;
   }
   const g=new THREE.BufferGeometry();for(const k of attrs)g.setAttribute(k,new THREE.BufferAttribute(arrays[k],first.o.geometry.attributes[k].itemSize));g.setIndex(new THREE.BufferAttribute(idx,1));g.computeBoundingBox();g.computeBoundingSphere();
   const mesh=new THREE.Mesh(g,first.o.material);mesh.name='staticDecor66 '+houseBatch66.batches;mesh.castShadow=first.o.castShadow;mesh.receiveShadow=first.o.receiveShadow;mesh.renderOrder=first.o.renderOrder;mesh.layers.mask=first.o.layers.mask;
   house.add(mesh);for(const {o} of items)o.visible=false;
   houseBatch66.originals+=items.length;houseBatch66.batches++;houseBatch66.triangles+=totalIndices/3;
  }
 }
}
// One deterministic mipmapped sky texture. No per-frame cloud geometry or simulation.
let sky66=null;
function daytimeSky66(){
 if(sky66)return sky66;
 const w=1024,h=512,c=document.createElement('canvas');c.width=w;c.height=h;const ctx=c.getContext('2d',{alpha:false}),im=ctx.createImageData(w,h);
 function hash(x,y){let n=Math.imul(x+813,374761393)^Math.imul(y+142,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967296;}
 function noise(u,v,n){const x=u*n,y=v*n,i=Math.floor(x),j=Math.floor(y),fx=x-i,fy=y-j,a=fx*fx*(3-2*fx),b=fy*fy*(3-2*fy),wrap=k=>((k%n)+n)%n;
 return THREE.MathUtils.lerp(THREE.MathUtils.lerp(hash(wrap(i),j),hash(wrap(i+1),j),a),THREE.MathUtils.lerp(hash(wrap(i),j+1),hash(wrap(i+1),j+1),a),b);}
 for(let y=0;y<h;y++){const v=y/(h-1),alt=Math.max(0,Math.sin((.5-v)*Math.PI)),t=Math.pow(alt,.68),belt=THREE.MathUtils.smoothstep(alt,.045,.18)*(1-THREE.MathUtils.smoothstep(alt,.66,.98));
  for(let x=0;x<w;x++){const u=x/w,n=.56*noise(u,v*1.8,7)+.27*noise(u,v*1.8,19)+.12*noise(u,v*1.8,43)+.05*noise(u,v*1.8,89),cloud=THREE.MathUtils.smoothstep(n,.57,.75)*belt*.78,i=(y*w+x)*4;
   const r=THREE.MathUtils.lerp(157,58,t),g=THREE.MathUtils.lerp(191,128,t),b=THREE.MathUtils.lerp(211,207,t);
   im.data[i]=THREE.MathUtils.lerp(r,235,cloud);im.data[i+1]=THREE.MathUtils.lerp(g,241,cloud);im.data[i+2]=THREE.MathUtils.lerp(b,245,cloud);im.data[i+3]=255;
  }
 }
 ctx.putImageData(im,0,0);sky66=new THREE.CanvasTexture(c);sky66.colorSpace=THREE.SRGBColorSpace;sky66.mapping=THREE.EquirectangularReflectionMapping;return sky66;
}
