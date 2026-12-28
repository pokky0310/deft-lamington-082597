/* Executed only against the local, SHA-verified original game.
   Exact raw BufferAttribute arrays, instancing, transforms and materials.
   Not a rendered substitute and not a Unity gameplay implementation. */
window.__world159Capture = async (prefix) => {
  if(!/^[a-z0-9-]+$/.test(prefix)||!window.__w159ModeUnion)throw Error("Missing mode union");
  const scenes=[{label:"original_mode_union",scene:window.__w159ModeUnion}];
  if (!scenes.length) throw Error("Original runtime has no registered scene");
  window.__w159Frozen = true;
  for (const row of scenes) row.scene.updateMatrixWorld(true);
  const data = {schema: "W159_RUNTIME_CAPTURE_1", baseline: "WORLD159 Stage207 mobile",
    coordinateSystem: "Three.js right-handed, +Y up; original units", scenes:[], nodes:{}, geometries:{}, materials:{}, textures:{}, chunks:[],
    carRoot:window.__w159ModeUnion.uuid, rig:null, warnings:[]};
  const arrays = new WeakMap(), texObjects = new Map(), materialObjects = new Map(), geometryObjects = new Map();
  let chunkNo=0, offset=0, parts=[], bytes=0;
  const MAX_BYTES = 1400 * 1024 * 1024;
  const idForChunk = () => "data-"+String(chunkNo).padStart(4,"0")+".bin";
  const upload = async (name, blob) => {
    const r=await fetch("/__capture/"+prefix+"/"+name,{method:"POST",body:blob});
    if(!r.ok)throw Error("Capture write failed: "+name+" "+r.status);
  };
  const flush = async () => {
    if(!parts.length)return;
    const file=idForChunk(), len=offset;
    await upload(file,new Blob(parts,{type:"application/octet-stream"}));
    data.chunks.push({file,bytes:len});chunkNo++;parts=[];offset=0;
  };
  const raw = array => {
    if(!array || !ArrayBuffer.isView(array) || array instanceof DataView)return null;
    if(arrays.has(array))return arrays.get(array);
    const source=new Uint8Array(array.buffer,array.byteOffset,array.byteLength);
    if(bytes+source.byteLength>MAX_BYTES)throw Error("Capture size ceiling exceeded; partial output must not be treated as complete");
    const out={file:idForChunk(),offset,bytes:source.byteLength,type:array.constructor.name,length:array.length};
    parts.push(source.slice());offset+=source.byteLength;bytes+=source.byteLength;
    arrays.set(array,out);return out;
  };
  const attr = a => {
    if(!a)return null;
    const inter=a.isInterleavedBufferAttribute;
    return {count:a.count,itemSize:a.itemSize,normalized:!!a.normalized,
      stride:inter?a.data.stride:a.itemSize,offsetElements:inter?a.offset:0,
      meshPerAttribute:a.meshPerAttribute ?? a.data?.meshPerAttribute ?? 1,
      data:raw(inter?a.data.array:a.array)};
  };
  const val = (v, depth=0, seen=new Set()) => {
    if(v==null||typeof v==="string"||typeof v==="boolean")return v;
    if(typeof v==="number")return Number.isFinite(v)?v:null;
    if(typeof v==="function"||depth>4||seen.has(v))return undefined;
    if(v.isTexture){texObjects.set(v.uuid,v);return{texture:v.uuid}}
    if(v.isObject3D)return{node:v.uuid};
    if(v.isMaterial){materialObjects.set(v.uuid,v);return{material:v.uuid}}
    if(v.isColor)return{colorLinear:[v.r,v.g,v.b]};
    if(v.isVector2||v.isVector3||v.isVector4||v.isQuaternion)return v.toArray();
    if(v.isMatrix3||v.isMatrix4)return v.toArray();
    if(ArrayBuffer.isView(v))return v.length<=128?Array.from(v):{arrayType:v.constructor.name,length:v.length,notTransferredAsUserData:true};
    seen.add(v);
    if(Array.isArray(v))return v.slice(0,512).map(x=>val(x,depth+1,seen));
    const out={};for(const k of Object.keys(v).slice(0,256)){try{const x=val(v[k],depth+1,seen);if(x!==undefined)out[k]=x}catch{}}
    return out;
  };
  const node = o => {
    if(data.nodes[o.uuid])return;
    const row={uuid:o.uuid,name:o.name,type:o.type,parent:o.parent?.uuid||null,
      children:o.children.map(x=>x.uuid),position:o.position.toArray(),rotation:o.quaternion.toArray(),scale:o.scale.toArray(),
      matrix:o.matrix.toArray(),matrixWorld:o.matrixWorld.toArray(),visible:o.visible,layers:o.layers.mask,
      matrixAutoUpdate:o.matrixAutoUpdate,castShadow:!!o.castShadow,receiveShadow:!!o.receiveShadow,
      renderOrder:o.renderOrder,frustumCulled:o.frustumCulled,userData:val(o.userData)};
    if(o.geometry){row.geometry=o.geometry.uuid;geometryObjects.set(o.geometry.uuid,o.geometry)}
    if(o.material){row.materials=(Array.isArray(o.material)?o.material:[o.material]).map(m=>{materialObjects.set(m.uuid,m);return m.uuid})}
    // Instance arrays preserve the actual original trees/traffic/architecture positions.
    if(o.isInstancedMesh){row.instanceCount=o.count;row.instanceMatrix=attr(o.instanceMatrix);row.instanceColor=attr(o.instanceColor)}
    if(o.isSkinnedMesh){row.skeleton={bones:o.skeleton?.bones.map(b=>b.uuid),boneInverses:o.skeleton?.boneInverses.map(x=>x.toArray()),bindMatrix:o.bindMatrix.toArray(),bindMatrixInverse:o.bindMatrixInverse.toArray()}}
    if(o.morphTargetInfluences)row.morphTargetInfluences=Array.from(o.morphTargetInfluences);
    if(o.isLight){row.light={color:o.color.toArray(),intensity:o.intensity,distance:o.distance,angle:o.angle,penumbra:o.penumbra,decay:o.decay,groundColor:o.groundColor?.toArray(),target:o.target?.uuid}}
    if(o.isCamera)row.camera={near:o.near,far:o.far,fov:o.fov,aspect:o.aspect,zoom:o.zoom,projectionMatrix:o.projectionMatrix.toArray()};
    if(o.animations?.length)row.animationClips=o.animations.map(a=>({name:a.name,duration:a.duration,tracks:a.tracks?.length}));
    data.nodes[o.uuid]=row;
    for(const child of o.children)node(child);
  };
  // Snapshot every scene, including hidden nodes, without changing the original culling or gameplay.
  for (const {label,scene} of scenes) {
    node(scene);
    data.scenes.push({label,root:scene.uuid,background:val(scene.background),environment:val(scene.environment),fog:scene.fog?{type:scene.fog.name||scene.fog.constructor.name,color:scene.fog.color.toArray(),density:scene.fog.density,near:scene.fog.near,far:scene.fog.far}:null});
    if(offset>16*1024*1024)await flush();
  }
  // Union source has its own frame-local rig manifest.
  for(const [uuid,g] of geometryObjects){
    const attributes={};for(const [name,a] of Object.entries(g.attributes||{}))attributes[name]=attr(a);
    const morph={};for(const [name,rows] of Object.entries(g.morphAttributes||{}))morph[name]=rows.map(attr);
    data.geometries[uuid]={uuid,name:g.name,type:g.type,attributes,index:attr(g.index),
      groups:g.groups.map(x=>({start:x.start,count:x.count,materialIndex:x.materialIndex})),
      drawRange:{start:g.drawRange.start,count:Number.isFinite(g.drawRange.count)?g.drawRange.count:null},
      morphAttributes:morph,morphTargetsRelative:g.morphTargetsRelative,
      boundingBox:g.boundingBox?{min:g.boundingBox.min.toArray(),max:g.boundingBox.max.toArray()}:null,
      userData:val(g.userData)};
    if(offset>=16*1024*1024)await flush();
  }
  for(const [uuid,m] of materialObjects){
    const props={};
    for(const k of Object.keys(m)){
      if(["uuid","id","version","_listeners","userData","defines","clippingPlanes"].includes(k))continue;
      try{const x=val(m[k]);if(x!==undefined)props[k]=x}catch{}
    }
    data.materials[uuid]={uuid,name:m.name,type:m.type,properties:props,userData:val(m.userData)};
  }
  for(const [uuid,t] of texObjects){
    let source=null;
    const img=t.source?.data??t.image;
    try{
      if(t.isRenderTargetTexture)source={unavailable:"GPU render target; requires Unity renderer recreation"};
      else if(img && ArrayBuffer.isView(img.data)){
        source={raw:raw(img.data),width:img.width,height:img.height,depth:img.depth};
      }else if(Array.isArray(img))source={unavailable:"cube/array textures require a dedicated capture"};
      else if(img && (img.width||img.videoWidth) && (img.height||img.videoHeight)){
        const canvas=document.createElement("canvas");canvas.width=img.width||img.videoWidth;canvas.height=img.height||img.videoHeight;
        const ctx=canvas.getContext("2d");ctx.drawImage(img,0,0);
        const blob=await new Promise(resolve=>canvas.toBlob(resolve,"image/png"));
        if(!blob)throw Error("Canvas encoding produced no image");
        const file="texture-"+uuid+".png"; await upload(file,blob);source={file,width:canvas.width,height:canvas.height,bytes:blob.size};
        canvas.width=canvas.height=1;
      }else source={unavailable:"No CPU image"};
    }catch(e){source={unavailable:String(e)};data.warnings.push("Texture "+uuid+": "+String(e))}
    data.textures[uuid]={uuid,name:t.name,type:t.constructor.name,colorSpace:t.colorSpace,flipY:t.flipY,format:t.format,dataType:t.type,
      wrapS:t.wrapS,wrapT:t.wrapT,magFilter:t.magFilter,minFilter:t.minFilter,
      repeat:t.repeat.toArray(),offset:t.offset.toArray(),center:t.center.toArray(),rotation:t.rotation,channel:t.channel,
      generateMipmaps:t.generateMipmaps,source};
    if(offset>=16*1024*1024)await flush();
  }
  await flush();
  const boot=window.boot47?.state;
  data.runtime={bootReady:!!boot?.done,bootFailed:!!boot?.failed,
    residence:val(window.world120Residence?.audit?.()),vehicleModelLoaded:!!boot?.car,
    controls:Array.from(document.querySelectorAll("button[id],input[id],select[id]"),o=>({id:o.id,tag:o.tagName,text:o.textContent.trim().slice(0,120),hidden:o.hidden})),
    originalGameCaptureOnly:true};
  const totalTriangles=Object.values(data.geometries).reduce((n,g)=>n+((g.index?.count||g.attributes.position?.count||0)/3),0);
  const report={baseline:data.baseline,bootReady:data.runtime.bootReady,bootFailed:data.runtime.bootFailed,
    scenes:data.scenes.map(s=>({label:s.label,root:s.root,children:data.nodes[s.root]?.children.length||0})),
    nodes:Object.keys(data.nodes).length,geometries:Object.keys(data.geometries).length,
    materials:Object.keys(data.materials).length,textures:Object.keys(data.textures).length,
    unavailableTextures:Object.values(data.textures).filter(t=>t.source?.unavailable).length,
    uniqueGeometryTriangleEstimate:totalTriangles,rawGeometryBytes:bytes,
    instancedNodes:Object.values(data.nodes).filter(n=>n.instanceCount!=null).length,
    carRoot:data.carRoot,rigCaptured:!!data.rig,controls:data.runtime.controls.length,
    residence:data.runtime.residence,scope:"CPU scene data capture, no Unity build or equivalence verdict. Hidden/culling proxy nodes must be classified. Textures with unavailable sources need separate treatment."};
  await upload("scene-manifest.json",new Blob([JSON.stringify(data)],{type:"application/json"}));
  await upload("capture-report.json",new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));
  return report;
};
