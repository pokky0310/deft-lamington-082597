// Shared, mipmapped interior surface detail. Preserve original model colors,
// material assignments, furniture geometry and all gameplay/collision nodes.
const interior81={wood:0,fabric:0,stone:0,paper:0,wall:0,materials:0,contact:0,smooth:0,compiled:0};
const interiorStrength81={value:1},finishCache81=new Map(),finishTextures81=new Map();
let contact81=null;
function texture81(kind){
 if(finishTextures81.has(kind))return finishTextures81.get(kind);
 const n=512,c=document.createElement('canvas');c.width=c.height=n;
 const ctx=c.getContext('2d'),im=ctx.createImageData(n,n);
 let seed=83913;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;}
 const TAU=Math.PI*2;
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){
  const u=x/n*TAU,v=y/n*TAU,g=rand()-.5;let a=0;
  if(kind==='wood'){
   const warp=.62*Math.sin(v*2)+.25*Math.sin(v*5+u*2);
   a=.080*Math.sin(u*19+warp)+.037*Math.sin(u*53+warp*2)+.022*Math.sin(u*109+warp*3)+.025*Math.sin(u*4+v)+g*.035;
  }else if(kind==='fabric'){
   const a1=Math.cos(u*72),a2=Math.cos(v*72);a=.045*(a1+a2)+.040*a1*a2+g*.035;
  }else if(kind==='stone'){
   const v1=Math.sin(u*3+v*2+.8*Math.sin(v*3)),v2=Math.sin(u*12-v*5+.7*Math.sin(u*2));
   a=.054*v1+.024*v2-.065*Math.pow(Math.max(0,Math.cos(u*5-v*2+v1)),12)+g*.05;
  }else if(kind==='paper'){
   a=.04*Math.sin(v*79)+g*.032;
  }else{a=.021*Math.sin(u*42+v*31)+g*.065;}
  const val=Math.round(224*(1+a)),i=(y*n+x)*4;im.data[i]=im.data[i+1]=im.data[i+2]=Math.max(0,Math.min(255,val));im.data[i+3]=255;
 }
 ctx.putImageData(im,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.anisotropy=Math.min(12,renderer.capabilities.getMaxAnisotropy());t.name='Interior81 '+kind;finishTextures81.set(kind,t);return t;
}
function finishKind81(name){
 if(/glass|mirror|screen|lamp|light|emblem|water|door|secret|lock|shaft|piston|rail|curtain|mechanism|trim|metal/i.test(name))return null;
 if(/oak|walnut|wood|plank|shelf42_|bookcase|wooden/i.test(name))return 'wood';
 if(/sofa|cushion|pillow|duvet|quilt|rug|blanket|mattress|bed.*(?:sheet|cover)|chair_seat/i.test(name))return 'fabric';
 if(/marble|travertine|stone|bath_tile|porcelain/i.test(name))return 'stone';
 if(/^(?:V\d+_study_book\d+_\d+|book\d+[_ (])/i.test(name))return 'paper';
 if(/wall|partition/i.test(name)&&!/acoustic|outside|exterior/i.test(name))return 'wall';
 return null;
}
function interiorMaterial81(m,kind){
 const key=m.uuid+'|'+kind;if(finishCache81.has(key))return finishCache81.get(key);
 const t=texture81(kind),n=m.clone(),old=m.onBeforeCompile,oldKey=m.customProgramCacheKey();
 if(kind==='wood')n.roughness=Math.min(.72,Math.max(.42,m.roughness));
 if(kind==='stone')n.roughness=Math.min(.82,Math.max(.42,m.roughness));
 if(kind==='fabric')n.roughness=.96;
 const scale={wood:1.5,fabric:2.0,stone:1.1,paper:2.5,wall:1.4}[kind];
 n.onBeforeCompile=function(s,r){
  old.call(n,s,r);s.uniforms.interiorTex81={value:t};s.uniforms.interiorStrength81=interiorStrength81;
  s.vertexShader='varying vec3 interiorP81;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\ninteriorP81=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='uniform sampler2D interiorTex81;uniform float interiorStrength81;varying vec3 interiorP81;\n'+s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n{vec3 nn=abs(normalize(cross(dFdx(interiorP81),dFdy(interiorP81))+vec3(1.e-7)));vec2 uv81=nn.y>max(nn.x,nn.z)?interiorP81.xz:nn.x>nn.z?interiorP81.zy:interiorP81.xy;float tex81=texture2D(interiorTex81,uv81*'+scale.toFixed(2)+').r/.87843137;float distanceFade81=1.-smoothstep(10.,27.,length(vViewPosition));diffuseColor.rgb*=mix(1.,tex81,interiorStrength81*distanceFade81);}\n');
  interior81.compiled++;
 };
 n.customProgramCacheKey=()=>oldKey+'-interior81-'+kind;
 finishCache81.set(key,n);interior81.materials++;return n;
}
function setupInterior81(house){
 house.updateWorldMatrix(true,true);root.updateWorldMatrix(true,true);
 const inv=root.matrixWorld.clone().invert(),p=[],uv=[],idx=[];
 house.traverse(o=>{
  if(!o.isMesh||!o.geometry||Array.isArray(o.material)||!o.material||!o.visible)return;
  const name=o.userData.name||o.name,m=o.material,kind=finishKind81(name);
  if(kind&&m.isMeshStandardMaterial&&!m.transparent&&m.metalness<.45&&!m.map){
   o.material=interiorMaterial81(m,kind);interior81[kind]++;
  }
  // Contact shadow decals only for measured static furniture bases on flat,
  // physically supported floor. One combined mesh, no shadow-map render pass.
  if(!/^(?:V\d+_sofa_base\d+|bed\d+base|V\d+_study_chair_base|V\d+_side_table_base|tablebase\d+)$/i.test(name))return;
  const g=o.geometry;if(!g.boundingBox)g.computeBoundingBox();
  const b=g.boundingBox.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld)),c=b.getCenter(new THREE.Vector3()),size=b.getSize(new THREE.Vector3());
  if(size.x>.0&&size.y>.0&&size.x<5&&size.y<5&&b.min.z>-.2&&b.min.z<8){
   let h=null;for(const dz of [0,-.12,-.25]){h=collision159?.height(c.x,c.y,b.min.z+dz);if(h!==null&&h!==undefined)break;}
   if(h===null||h===undefined||b.min.z-h>.48||h>b.min.z+.08)return;
   const wx=size.x*.5+.16,wy=size.y*.5+.16;
   const corners=[[c.x-wx,c.y-wy],[c.x+wx,c.y-wy],[c.x+wx,c.y+wy],[c.x-wx,c.y+wy]];
   if(corners.some(([x,y])=>{const q=collision159?.height(x,y,h);return q===null||q===undefined||Math.abs(q-h)>.035;}))return;
   const i=p.length/3;for(const [x,y] of corners)p.push(x,y,h+.007);uv.push(0,0,1,0,1,1,0,1);idx.push(i,i+1,i+2,i,i+2,i+3);interior81.contact++;
  }
 });
 if(p.length){
  const n=128,c=document.createElement('canvas');c.width=c.height=n;const ctx=c.getContext('2d'),im=ctx.createImageData(n,n);
  for(let y=0;y<n;y++)for(let x=0;x<n;x++){const d=Math.max(Math.abs(x/(n-1)*2-1),Math.abs(y/(n-1)*2-1)),a=(1-THREE.MathUtils.smoothstep(d,.48,1))*.28;im.data[(y*n+x)*4+3]=Math.round(a*255);}
  ctx.putImageData(im,0,0);const t=new THREE.CanvasTexture(c),g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeBoundingSphere();
  const m=new THREE.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
  contact81=new THREE.Mesh(g,m);contact81.name='Interior81 baked furniture contact';contact81.renderOrder=1;root.add(contact81);
 }
}
