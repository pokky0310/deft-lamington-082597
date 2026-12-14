from pathlib import Path
import gzip,json,hashlib
BASE_RUN=49267350317
LABEL="WORLD159 Stage195 — exact flat-shaded geometry batching"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()
assert "world188InstallLightIndex" in basemobile
# Keep all models, textures, scene visibility, camera distance, pixel ratio,
# animation and collision behavior. Scope rendering changes to residence.
def optimize(s):
    s=once(s,"P.userData.closedGarage130&&A.frustumCulled&&world186OutsideBox(A,W)","(P.userData.closedGarage130||P.userData.world159Residence65)&&A.frustumCulled&&world186OutsideBox(A,W)")
    if "world188Traverse=P.userData.closedGarage130?" in s:
        s=once(s,"world188Traverse=P.userData.closedGarage130?","world188Traverse=(P.userData.closedGarage130||P.userData.world159Residence65)?")
    # Static collision geometry bounds are the exact transformed mesh bounds.
    # Reject missed rays before expensive triangle intersection. Use original
    # raycaster and the same hit-selection distances for intersecting rays.
    s=once(s,"e.intersectObject(P.mesh,!1).length)return!0","e.ray.intersectsBox(P.b)&&e.intersectObject(P.mesh,!1).length)return!0")
    s=once(s,"if(v.mesh){const D=new A.Raycaster(P,T,.025,o+.23)","if(v.mesh){if(!j.intersectsBox(v.b))continue;const D=new A.Raycaster(P,T,.025,o+.23)")
    s=once(s,"const D=B(v).clone().expandByScalar(.23);if(D.containsPoint(P)){B(v).containsPoint(P)","const original=B(v),D=original.clone().expandByScalar(.23);if(D.containsPoint(P)){original.containsPoint(P)")
    # Avoid full-wall allocation and name regexp work on the camera hot path.
    s=once(s,"let gD=null;function wD(D,v)","let gD=null;const world191WallIDs=new WeakMap;function wD(D,v)")
    s=once(s,"const P=Number(/^CLIFF_HOUSE_V24[._]?glb_(\\d+)$/.exec(A.name)?.[1]),D=A.renderObject;return _P.has(P)","let P=world191WallIDs.get(A);if(P===undefined){P=_P.has(Number(/^CLIFF_HOUSE_V24[._]?glb_(\\d+)$/.exec(A.name)?.[1]));world191WallIDs.set(A,P)}const D=A.renderObject;return P")
    s=once(s,"k.walls.some(A=>A.b.clone().expandByScalar(.14).containsPoint(v))","k.walls.some(A=>{const b=A.b;return v.x>=b.min.x-.14&&v.x<=b.max.x+.14&&v.y>=b.min.y-.14&&v.y<=b.max.y+.14&&v.z>=b.min.z-.14&&v.z<=b.max.z+.14})")
    # No delay in moving lamps: retain exact nearest-six selection, stable
    # ties, per-frame evaluation. Eliminate intermediate maps, sort and slice.
    s=once(s,"w=b.filter(P=>Array.isArray(P.pos)&&Math.abs(P.pos[2]-g)<4&&P.world.distanceToSquared(A)<196).map(P=>({v:P,d:P.world.distanceToSquared(A)})).sort((A,P)=>A.d-P.d).slice(0,6);","w=[];for(const p of b){if(!Array.isArray(p.pos)||Math.abs(p.pos[2]-g)>=4)continue;const d=p.world.distanceToSquared(A);if(d>=196||w.length===6&&d>=w[5].d)continue;let i=w.length;while(i>0&&w[i-1].d>d)i--;w.splice(i,0,{v:p,d});if(w.length>6)w.pop()}")
    s=once(s,"const world186RenderStats=",'\nconst world193Stats={scheduled:false,ready:false,eligible:0,batched:0,groups:0,vertices:0,triangles:0,buildCpuMs:0,prepareWallMs:0,frames:0,lastGroups:0,lastOriginals:0,lastSaved:0,peakSaved:0,totalSaved:0,failures:0,inventory:{meshes:0,rejected:{},samples:{}},indexUpdates:0,visibleTriangles:0,bufferBytes:0,memorySkipped:0};window.world193Stats=world193Stats;\nconst world193RootBatches=new WeakMap,world193FrameContexts=new WeakMap;\nfunction world193KnownShader(m){if(m.onBeforeCompile===A.Material.prototype.onBeforeCompile)return true;const k=m.customProgramCacheKey?.()||"";return /-interior81-(wood|fabric|stone|paper|wall)$|-wall71$/.test(k)}\nfunction world193MaterialOK(m){\n return m&&!Array.isArray(m)&&m.visible!==false&&!m.transparent&&m.opacity===1&&!m.alphaTest&&!m.alphaHash&&!m.transmission&&!m.displacementMap&&!m.clippingPlanes?.length&&!m.polygonOffset&&m.depthTest&&m.depthWrite&&m.colorWrite&&m.depthFunc===A.LessEqualDepth&&world193KnownShader(m)&&(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshPhongMaterial||m.isMeshLambertMaterial)\n}\nfunction world193Order(o,root){for(let a=o.parent;a;a=a.parent){if(a.isGroup)return a.renderOrder;if(a===root)break}return 0}\nfunction world193Visible(o,root){for(let a=o;a;a=a.parent){if(a.visible===false)return false;if(a===root)return true}return false}\nfunction world193FrameObjectOK(o,g,m){\n return o.geometry===g&&o.material===m&&o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&!o.isBatchedMesh&&!o.morphTargetInfluences&&!o.children.length&&!o.userData.batchOriginal129&&!o.userData.batchProxy129&&o.frustumCulled&&o.onBeforeRender===A.Object3D.prototype.onBeforeRender&&o.onAfterRender===A.Object3D.prototype.onAfterRender\n}\nfunction world193Schedule(root,model){\n if(world193Stats.scheduled)return;world193Stats.scheduled=true;\n // Do not add work to the measured full-world critical path. Prepare in\n // bounded chunks once the actual game is ready; originals remain playable\n // while batches are being created. No new network transfer.\n const start=()=>{\n  if(window.boot47?.state?.failed)return;if(!window.boot47?.state?.done){setTimeout(start,150);return}\n  const wallStart=performance.now(),begin=performance.now(),map=new Map,inv=new A.Matrix4().copy(root.matrixWorld).invert(),rel=new A.Matrix4,center=new A.Vector3,sz=new A.Vector3;\n  root.updateWorldMatrix(true,true);\n  inv.copy(root.matrixWorld).invert();\n  root.traverse(o=>{\n   if(!o.isMesh)return;world193Stats.inventory.meshes++;const fail=k=>{const inv=world193Stats.inventory;inv.rejected[k]=(inv.rejected[k]||0)+1;if(!inv.samples[k])inv.samples[k]=[];if(inv.samples[k].length<3)inv.samples[k].push({name:o.name,material:o.material?.name,attrs:Object.keys(o.geometry?.attributes||{}),verts:o.geometry?.attributes?.position?.count,visible:o.visible})};\n   const g=o.geometry,m=o.material,verts=g?.attributes?.position?.count;\n   if(!g||!verts)return fail("geometry");\n   if(!world193MaterialOK(m))return fail("material");\n   if(!world193FrameObjectOK(o,g,m))return fail("object");\n   if(verts>26000)return fail("large");\n   if(g.drawRange.start!==0||g.drawRange.count<(g.index?.count??verts)||Object.keys(g.morphAttributes).length)return fail("range/morph");\n   const keys=Object.keys(g.attributes).sort();\n   if(keys.some(k=>!["position","normal","tangent","color","uv","uv1","uv2","uv3","uv4"].includes(k)||g.attributes[k].isInstancedBufferAttribute||!(g.attributes[k].array||g.attributes[k].data?.array)||g.attributes[k].count!==verts))return fail("attribute");\n   if(g.attributes.position.itemSize!==3||g.attributes.normal&&g.attributes.normal.itemSize!==3||g.attributes.tangent&&g.attributes.tangent.itemSize!==4)return fail("attribute dimensions");\n   if(!g.attributes.normal&&!m.flatShading&&!m.isMeshBasicMaterial)return fail("normal");\n   rel.multiplyMatrices(inv,o.matrixWorld);if(rel.determinant()<=0)return fail("matrix");\n   if(!g.boundingBox)g.computeBoundingBox();if(!g.boundingSphere)g.computeBoundingSphere();\n   const box=g.boundingBox.clone().applyMatrix4(rel);box.getSize(sz);box.getCenter(center);\n   // Small spatial cells retain the benefit of the original per-mesh\n   // visibility tests. Large or unusually complex surfaces stay individual.\n   if(Math.max(sz.x,sz.y,sz.z)>12||!Number.isFinite(center.x+center.y+center.z))return fail("bounds");\n   const order=world193Order(o,root),key=[m.uuid,o.layers.mask,o.renderOrder,order,+o.castShadow,+o.receiveShadow,keys.map(k=>k+":"+g.attributes[k].itemSize),Math.floor(center.x/8),Math.floor(center.y/8),Math.floor(center.z/4)].join("|");\n   if(!map.has(key))map.set(key,[]);\n   map.get(key).push({o,g,m,rel:rel.clone(),matrix:Array.from(o.matrixWorld.elements),keys,versions:keys.map(k=>g.attributes[k].version??g.attributes[k].data?.version),attributes:keys.map(k=>g.attributes[k]),indexVersion:g.index?.version,order,layers:o.layers.mask,renderOrder:o.renderOrder,cast:o.castShadow,receive:o.receiveShadow});\n   world193Stats.eligible++;\n  });\n  const jobs=[];\n  // Larger batches have the greatest setup savings. Cap each copy at 32k\n  // vertices, one group at a time, to avoid hitching during preparation.\n  for(const list of map.values()){\n   let job=[],v=0;\n   for(const e of list){\n    const count=e.g.attributes.position.count;\n    if(job.length>=96||v+count>60000){if(job.length>=2)jobs.push(job);job=[];v=0}\n    job.push(e);v+=count;\n   }if(job.length>=2)jobs.push(job)\n  }\n  jobs.sort((a,b)=>b.length-a.length);\n  const pack={root,groups:[]};world193RootBatches.set(root,pack);\n  world193Stats.buildCpuMs+=performance.now()-begin;\n  const task=()=>{\n   const t=performance.now();\n   while(jobs.length){\n    const rows=jobs.shift();\n    try{const batch=world193Build(rows,root);if(batch){const bytes=batch.source.byteLength+batch.mesh.geometry.index.array.byteLength+Object.values(batch.mesh.geometry.attributes).reduce((s,a)=>s+a.array.byteLength,0);if(world193Stats.bufferBytes+bytes>64*1024*1024){batch.mesh.geometry.dispose();world193Stats.memorySkipped+=rows.length}else{pack.groups.push(batch);world193Stats.bufferBytes+=bytes;world193Stats.batched+=rows.length;world193Stats.groups++;world193Stats.vertices+=batch.mesh.geometry.attributes.position.count;world193Stats.triangles+=batch.mesh.geometry.index.count/3}}}\n    catch(err){world193Stats.failures++;console.warn("WORLD193 batch fallback",err)}\n    if(performance.now()-t>5)break;\n   }\n   world193Stats.buildCpuMs+=performance.now()-t;\n   if(jobs.length)world193Idle(task);else{world193Stats.ready=true;world193Stats.prepareWallMs=performance.now()-wallStart}\n  };world193Idle(task)\n };\n setTimeout(start,0)\n}\nfunction world193Idle(fn){if(typeof requestIdleCallback==="function")requestIdleCallback(fn,{timeout:140});else setTimeout(fn,16)}\nfunction world193Build(rows,root){\n const first=rows[0],keys=first.keys,n=rows.reduce((s,r)=>s+r.g.attributes.position.count,0),ic=rows.reduce((s,r)=>s+(r.g.index?.count??r.g.attributes.position.count),0);\n if(!n||n>60000||!ic||ic%3)return null;\n const arrays=Object.fromEntries(keys.map(k=>[k,new Float32Array(n*first.g.attributes[k].itemSize)])),ix=new Uint16Array(ic),normal=new A.Matrix3,vec=new A.Vector3;\n let off=0,ii=0;const ranges=[];\n for(const r of rows){\n  const g=r.g,count=g.attributes.position.count,start=ii;normal.getNormalMatrix(r.rel);\n  for(const k of keys){\n   const attr=g.attributes[k],out=arrays[k],size=attr.itemSize;\n   if(k==="position"||k==="normal"||k==="tangent"){\n    for(let i=0;i<count;i++){\n     vec.fromBufferAttribute(attr,i);if(k==="position")vec.applyMatrix4(r.rel);else if(k==="normal")vec.applyNormalMatrix(normal);else vec.transformDirection(r.rel);\n     const pos=(off+i)*size;out[pos]=vec.x;out[pos+1]=vec.y;out[pos+2]=vec.z;if(k==="tangent")out[pos+3]=attr.getW(i)\n    }\n   }else if(!attr.isInterleavedBufferAttribute&&attr.array instanceof Float32Array&&!attr.normalized)out.set(attr.array,off*size);\n   else for(let i=0;i<count;i++)for(let j=0;j<size;j++)out[(off+i)*size+j]=j===0?attr.getX(i):j===1?attr.getY(i):j===2?attr.getZ(i):attr.getW(i);\n  }\n  if(g.index){for(let i=0;i<g.index.count;i++)ix[ii++]=off+g.index.getX(i)}\n  else for(let i=0;i<count;i++)ix[ii++]=off+i;\n  ranges.push({start,count:ii-start});off+=count\n }\n if(ii!==ic||off!==n)return null;\n const geo=new A.BufferGeometry;\n for(const k of keys)geo.setAttribute(k,new A.BufferAttribute(arrays[k],first.g.attributes[k].itemSize));\n geo.setIndex(new A.BufferAttribute(ix.slice(),1).setUsage(A.DynamicDrawUsage));geo.computeBoundingSphere();geo.computeBoundingBox();\n const mesh=new A.Mesh(geo,first.m);mesh.name="WORLD193 render-only static cluster";mesh.castShadow=false;mesh.receiveShadow=first.receive;mesh.layers.mask=first.layers;mesh.renderOrder=first.renderOrder;mesh.matrixAutoUpdate=false;mesh.matrixWorld.copy(root.matrixWorld);mesh.frustumCulled=false;\n // The proxy is not attached to the scene graph: physics, doors and queries\n // continue using the original meshes. Only render traversal sees the proxy.\n return {mesh,rows,order:first.order,source:ix,ranges,active:new Uint8Array(rows.length),valid:false}\n}\nfunction world193Prepare(scene,cam){\n const root=scene.children.find(o=>o.name==="CLIFF RESIDENCE V84 / WORLD120"),pack=root&&world193RootBatches.get(root);\n if(!pack||!root.visible){world193FrameContexts.delete(cam);return}\n const frustum=new A.Frustum().setFromProjectionMatrix(new A.Matrix4().multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)),sphere=new A.Sphere,skip=new Set,proxies=[];\n let saved=0;\n for(const group of pack.groups){\n  const first=group.rows[0];if(!world193MaterialOK(first.m)||!group.mesh.layers.test(cam.layers))continue;\n\n  // Test every original independently and assemble only the indices which\n  // the original renderer would have submitted. No all-or-nothing fallback.\n  const chosen=[];let count=0,changed=!group.valid;\n  for(let j=0;j<group.rows.length;j++){\n   const r=group.rows[j],o=r.o,g=r.g;let active=true;\n   if(!world193FrameObjectOK(o,g,r.m)||!world193Visible(o,root)||o.layers.mask!==r.layers||o.renderOrder!==r.renderOrder||world193Order(o,root)!==r.order||o.castShadow!==r.cast||o.receiveShadow!==r.receive||!r.matrix.every((x,i)=>x===o.matrixWorld.elements[i])||r.keys.some((k,i)=>g.attributes[k]!==r.attributes[i]||(g.attributes[k]?.version??g.attributes[k]?.data?.version)!==r.versions[i])||g.index?.version!==r.indexVersion||g.drawRange.start!==0||g.drawRange.count<(g.index?.count??g.attributes.position.count))active=false;\n   if(active){\n    sphere.copy(g.boundingSphere).applyMatrix4(o.matrixWorld);\n    const dist2=sphere.center.distanceToSquared(cam.position);\n    if(!frustum.intersectsSphere(sphere)||cam.userData.fast127&&dist2>2025&&sphere.radius*sphere.radius<dist2*cam.userData.fast127||world186OutsideBox(o,frustum))active=false\n   }\n   if(group.active[j]!==+active){changed=true;group.active[j]=+active}\n   if(active){chosen.push(j);count+=group.ranges[j].count}\n  }\n  if(chosen.length<2){group.valid=false;continue}\n  if(changed){\n   const idx=group.mesh.geometry.index;let pos=0;\n   for(const j of chosen){const r=group.ranges[j];idx.array.set(group.source.subarray(r.start,r.start+r.count),pos);pos+=r.count}\n   idx.clearUpdateRanges();idx.addUpdateRange(0,count);idx.needsUpdate=true;\n   group.mesh.geometry.setDrawRange(0,count);group.valid=true;world193Stats.indexUpdates++;\n  }\n  group.mesh.matrixWorld.copy(root.matrixWorld);\n  for(const j of chosen)skip.add(group.rows[j].o);\n  proxies.push(group);saved+=chosen.length-1;\n  world193Stats.visibleTriangles+=count/3;\n\n }\n world193FrameContexts.set(cam,{root,skip,proxies});\n world193Stats.frames++;world193Stats.lastGroups=proxies.length;world193Stats.lastOriginals=skip.size;world193Stats.lastSaved=saved;world193Stats.peakSaved=Math.max(world193Stats.peakSaved,saved);world193Stats.totalSaved+=saved\n}\nfunction world193OpaqueSort(a,b){\n const pa=Math.floor(a.z*512),pb=Math.floor(b.z*512);\n // Depth bins first permit early GPU depth rejection for opaque walls and\n // furniture. Preserve group/order, and material ordering within each bin.\n return a.groupOrder-b.groupOrder||a.renderOrder-b.renderOrder||pa-pb||a.material.id-b.material.id||a.z-b.z||a.id-b.id\n}\n'+ "const world186RenderStats=")
    s=once(s,"s.loaded=!0,I.textContent=\"車両 \"+s.models.length","s.loaded=!0,world193Schedule(P,D.scene),I.textContent=\"車両 \"+s.models.length")
    s=once(s,"closed:!!z}}(D))};const TQ=","closed:!!z}}(D));if(D?.userData.world159Residence65){world193Prepare(c,D);n.setOpaqueSort(world193OpaqueSort)}};const TQ=")
    s=once(s,"const QQ=c.onAfterRender;c.onAfterRender=function(...A){sQ()","const QQ=c.onAfterRender;c.onAfterRender=function(...A){if(A[2]?.userData.world159Residence65)n.setOpaqueSort(null);sQ()")
    s=once(s,"function dA(A,P,D,v){if(!1===A.visible||P.userData.skipRoots130?.has(A))return;","function dA(A,P,D,v){if(!1===A.visible||P.userData.skipRoots130?.has(A))return;const ctx=P.userData.world159Residence65?world193FrameContexts.get(P):null;if(ctx?.skip.has(A))return;if(ctx?.root===A)for(const group of ctx.proxies)dA(group.mesh,P,group.order,v);")
    return s
desktop=base;mobile=optimize(basemobile)
html=once(html,"world159-game-mobile.js.gz?v=189","world159-game-mobile.js.gz?v=195")
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world195-protected.json").write_text(json.dumps(protected))
# QA-only hooks. Real player and real camera, deterministic safe start and
# a collision-checked walk. No test teleportation in the published modules.
house=r"""
window.world191HouseQA=(floor)=>{
  if(!Dz||!k||!s.loaded)return null;
  if(floor!==undefined){
    let route=null;
    const starts=floor===0?[[6.4,2.4],[10.42,1.7],[14,8],[6,10],[18,12],[26,11]]:[[9.1,2.2],[15.25,7.3],[26.6,3.5],[9,10],[18,12],[25,16]];
    outer:for(const [x,y] of starts){
      const z=k.height(x,y,floor);if(z===null||Math.abs(z-floor)>.35)continue;
      for(const [dx,dy] of [[0,1],[1,0],[0,-1],[-1,0]]){
        const a0=new A.Vector3(x,y,z);let last=a0,ok=true;
        for(let step=1;step<=16;step++){
          const xx=x+dx*step*.15,yy=y+dy*step*.15,h=k.height(xx,yy,z);
          if(h===null||Math.abs(h-z)>.25){ok=false;break}
          const next=new A.Vector3(xx,yy,h);if(k.blocked(last,next)){ok=false;break}last=next
        }
        if(ok){route={from:a0.toArray(),to:last.toArray()};break outer}
      }
    }
    if(!route)throw Error("No valid continuous walk found for floor "+floor);
    BA.phase="outside";WA.atHouse=true;WA.inPassenger=false;WA.view="walk";WA.walkFloor=Ac.height;
    QP(false);window.world159WalkView75=0;PB.spawnWalk(Q(...route.from),0);
    const d=Q(...route.to).sub(Q(...route.from));sT=Math.atan2(d.x,d.z)-jz;QT=.15;IT=3.15;QP(true);Ej();PB.camera(1);
    window.world191Route=route
  }
  const foot=PB.actor()?P.worldToLocal(PB.actor().position.clone()):null;if(foot)foot.z-=1.01;
  return {foot:foot?.toArray(),active:WA.atHouse&&"walk"===PB.state,phase:BA.phase,route:window.world191Route,render:QD.active,cap:QD.cap,surfaces:k.stats,lights:mv.active};
};
"""
def attachhouse(src):
    return once(src,"window.world120Residence={","(function(){"+house+"})(),window.world120Residence={")

hook='''
window.world187VehicleQA=()=>[Qt,Pz].map(root=>{
 const rows=[];root.traverse(m=>{if(!m.isMesh||!m.geometry)return;
 let hash=2166136261;for(const key of Object.keys(m.geometry.attributes).sort()){
 const a=m.geometry.attributes[key].array;if(!a)continue;const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(const v of bytes)hash=Math.imul(hash^v,16777619)}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(const v of bytes)hash=Math.imul(hash^v,16777619)}
 rows.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(hash>>>0).toString(16)])
 });const text=JSON.stringify(rows.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return {meshes:rows.length,hash:(hash>>>0).toString(16)}
});
window.world181Visual=()=>[Us,rQ].map(root=>{let hash=2166136261,count=0,instances=0;root.traverse(m=>{if(!m.isInstancedMesh)return;count++;instances+=m.count;const a=m.instanceMatrix.array;const bytes=new Uint8Array(a.buffer,a.byteOffset,m.count*16*4);for(let i=0;i<bytes.length;i++)hash=Math.imul(hash^bytes[i],16777619)});return {count,instances,hash:(hash>>>0).toString(16)}});
window.world177TerrainQA=()=>{
 const roots=[];kD.traverse(m=>{if(!m.isMesh||!m.geometry)return;let h=2166136261;
 for(const key of ["position","normal","color","uv"]){const a=m.geometry.attributes[key]?.array;if(a){const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}
 roots.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(h>>>0).toString(16)])});
 const json=JSON.stringify(roots.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));let h=2166136261;for(let i=0;i<json.length;i++)h=Math.imul(h^json.charCodeAt(i),16777619);return {count:roots.length,hash:(h>>>0).toString(16)};
};
window.world176GeometryQA=()=>{
 const roots=[];c.traverse(o=>{if(!o.userData.coast143)return;const records=[];
 o.traverse(m=>{if(!m.isMesh||!m.geometry)return;let h=2166136261;
 for(const key of ["position","normal","uv"]){const a=m.geometry.attributes[key]?.array;if(a){const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}
 records.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(h>>>0).toString(16)])});
 roots.push([o.name,records.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)))])});
 const json=JSON.stringify(roots.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));
 let h=2166136261;for(let i=0;i<json.length;i++)h=Math.imul(h^json.charCodeAt(i),16777619);
 return {rootCount:roots.length,hash:(h>>>0).toString(16),byRoot:roots.map(x=>[x[0],x[1].length])}
};

function world168Signature(){const data=[qe.counts,qe.lots,rs.industrialCounts,rs.urbanCounts,rs.homes,rs.placements,hs.towerCounts,hs.placements,gQ.bodyCounts,gQ.replaced,iQ.industry.placed,gQ.lake?.terrainChunks,gQ.lake?.changedVertexOccurrences,gQ.lake?.cutTriangleCandidates,hs.trees?.counts,window.world163Shore?.cells];const text=JSON.stringify(data);let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return{hash:(hash>>>0).toString(16),bytes:text.length,overlaps:[qe.overlaps.length,rs.overlaps.length,hs.overlaps.length,gQ.overlaps.length]}}
const profile171={active:false,last:null,groups:new Map()};
const draw171=n.renderBufferDirect.bind(n);
n.renderBufferDirect=function(camera,scene,geometry,material,object,group){
 if(profile171.active&&scene===c&&camera===a&&object.isMesh){
  let key=(eQ(object)?.name||"unnamed scene root");
  for(let o=object;o;o=o.parent){if(o===PB.actor()){key="player avatar";break}if(o===Az){key="active vehicle";break}if(o.name.startsWith("B1 static ")){key=o.name;break}}
  const total=geometry.index?.count??geometry.attributes.position?.count??0,start=Math.max(geometry.drawRange.start,group?.start??0),end=Math.min(total,geometry.drawRange.start+geometry.drawRange.count,group?group.start+group.count:Infinity);
  const triangles=Math.max(0,(end-start)/3)*(object.isInstancedMesh?object.count:1);
  const data=profile171.groups.get(key)||{calls:0,triangles:0};data.calls++;data.triangles+=triangles;profile171.groups.set(key,data)
 }
 return draw171(camera,scene,geometry,material,object,group)
};
const perf171={active:false,frames:[],cpu:[],prior:0};const render171=n.render.bind(n);
n.render=function(scene,camera){if(profile171.active&&scene===c&&camera===a){profile171.groups.clear();try{return render171(scene,camera)}finally{profile171.active=false;profile171.last=[...profile171.groups].map(([name,d])=>({name,...d})).sort((a,b)=>b.triangles-a.triangles).slice(0,15)}}if(!perf171.active||scene!==c||camera!==a)return render171(scene,camera);const now=performance.now();if(perf171.prior)perf171.frames.push(now-perf171.prior);perf171.prior=now;try{return render171(scene,camera)}finally{perf171.cpu.push(performance.now()-now)}};
window.world166QA=(cmd)=>{if(cmd==="profile"){profile171.active=true;profile171.last=null;}if(cmd==="perf-start"){perf171.active=true;perf171.frames=[];perf171.cpu=[];perf171.prior=0;}if(cmd==="perf-stop")perf171.active=false;return ({preload:window.world120Residence?.coastalStats176?.()??null,perf:{gaps:perf171.frames.slice(),cpu:perf171.cpu.slice()},adaptive:typeof world171Stats==="undefined"?null:{...world171Stats,ratio:n.getPixelRatio()},ratio:n.getPixelRatio(),profile:profile171.last,closed:oQ?.closed??false,skippedRoots:oQ?.skippedRoots??0,ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf171.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
'''


for variant,doc,desk,mob in [('baseline',basehtml,base,basemobile),('qa',html,desktop,mobile)]:
    name='world159-'+variant
    desk=attachhouse(desk);mob=attachhouse(mob)
    (site/(name+'.js')).write_text(desk+'\n'+hook)
    (site/(name+'.js.gz')).write_bytes(gzip.compress((desk+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'-mobile.js.gz')).write_bytes(gzip.compress((mob+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game-mobile.js.gz',name+'-mobile.js.gz').replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))

Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import {createHash} from 'node:crypto';import assert from 'node:assert/strict';
const rows=[];
const pct=(arr,p)=>[...arr].sort((a,b)=>a-b)[Math.max(0,Math.ceil(arr.length*p)-1)];
async function run(candidate){
 const variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile:true,width:844,height:390,output:'qa-results/mobile-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'boot',180000);assert.equal(start.failed,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play)await q.tap(...play);
 const full=await q.wait(s=>s.ready||s.failed,'whole world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.signature.hash,'dc1aeeb6');
 const report={variant,loadMs:full.fullMs,signature:full.signature,rooms:[]};
 if(candidate){const end=Date.now()+60000;while(!(await q.evaluate('window.world193Stats.ready'))&&Date.now()<end)await new Promise(r=>setTimeout(r,500));report.batch=await q.evaluate('window.world193Stats');console.log('WORLD195 BATCH INVENTORY',JSON.stringify(report.batch));assert.equal(report.batch.ready,true);assert.ok(report.batch.groups>0,JSON.stringify(report.batch));}
 for(const floor of [0,4]){
   const spawn=await q.evaluate("window.world191HouseQA("+floor+")");assert.equal(spawn.active,true,JSON.stringify(spawn));
   await q.frames((await q.call('state')).frame,8,90000);
   const state=await q.evaluate("window.world191HouseQA()");assert.equal(state.active,true,JSON.stringify(state));assert.equal(state.render,true);assert.ok(Math.abs(state.foot[2]-floor)<.65,JSON.stringify(state));
   if(candidate){await q.evaluate("window.world188AuditRemaining=5");await q.frames((await q.call('state')).frame,6,90000);assert.equal(await q.evaluate("window.world188AuditRemaining"),0)}else await q.frames((await q.call('state')).frame,6,90000);
   await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'actual residence render',90000);
   await q.shot('floor_'+floor+'_start');
   const before=await q.call('perf-start');
   const begin=await q.evaluate("window.world191HouseQA()");
   await q.withKey('KeyW',()=>q.wait(s=>s.perf?.gaps?.length>=20,'twenty moving frame gaps in residence',120000));
   const after=await q.call('perf-stop');
   const end=await q.evaluate("window.world191HouseQA()");
   assert.equal(end.active,true);assert.equal(after.contextLost,false);
   const movement=Math.hypot(...end.foot.map((v,i)=>v-begin.foot[i]));assert.ok(movement>.1,'no actual movement '+JSON.stringify({begin,end}));
   const gaps=after.perf.gaps,cpu=after.perf.cpu;
   const room={floor,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:pct(gaps,.5),p95:pct(gaps,.95),cpuP50:pct(cpu,.5),cpuP95:pct(cpu,.95),frames:gaps.length,movement,begin,end,ratio:after.ratio,calls:after.calls,triangles:after.triangles,profile:prof.profile};
   if(candidate)room.batch=await q.evaluate('window.world193Stats');report.rooms.push(room);await q.shot('floor_'+floor+'_moving');console.log("WORLD191 ROOM",JSON.stringify(room));
 }
 rows.push(report);fs.writeFileSync('qa-results/performance195.json',JSON.stringify(rows,null,2));
 });
}
await run(true);await run(false);
const [test,ref]=rows;
assert.deepEqual(test.signature,ref.signature);
assert.ok(test.loadMs<=ref.loadMs*1.05,'full load regression');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.ok(b.fps>=a.fps*.99,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.05,'frame spike regression floor '+a.floor)}
assert.ok(test.rooms.some((b,i)=>b.fps>=ref.rooms[i].fps*1.05),'no meaningful indoor FPS improvement');assert.ok(test.rooms.every(r=>r.batch.lastSaved>=100),'insufficient real batching');assert.ok(test.rooms.every((r,i)=>r.triangles<=ref.rooms[i].triangles*1.01),'triangle regression');
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world195-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE195_RELEASE_QA_PASSED');
""")
print("Stage195 candidate applied — spatial render-only batching")
