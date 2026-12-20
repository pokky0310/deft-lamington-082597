from pathlib import Path
import gzip,json,hashlib
BASE_RUN=50570148799
LABEL="WORLD159 Stage203 — exact visible-list geometry batching and conservative cluster culling"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:140],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()
assert "world200Stats" in basemobile
mobile=basemobile
# Preserve the original mesh and position, normal, UV, material and index values.
# The new render-only path compacts more of the exact original triangle indices.
mobile=once(mobile,"const world200Stats={scheduled:false",'''const world202Stats={zeroDraws:0,zeroTriangles:0,clusterQueries:0,clusterRejected:0,clusterTriangles:0,selected:0,eligible:0,outdoorRoots:0,frameZero:0,frameClusterTriangles:0};window.world202Stats=world202Stats;
const world200Stats={scheduled:false''')
mobile=once(mobile,"const div=n>=16000?4:n>=4000?3:2,","const div=n>=60000?6:n>=16000?5:n>=4000?3:2,")
# Use the same mathematically conservative tile-depth proof for an individual
# meshlet AABB, never a heuristic visibility or distance test.
mobile=once(mobile,"function world197Occluded(o,c){","function world197Occluded(o,c,box=null,triCount=null){")
mobile=once(mobile,"const m=o.material,g=o.geometry,b=g?.boundingBox;","const m=o.material,g=o.geometry,b=box??g?.boundingBox;")
mobile=once(mobile,"const nt=(g.index?.count??g.attributes.position?.count??0)/3;if(nt<24)return false;","const nt=triCount??(g.index?.count??g.attributes.position?.count??0)/3;if(nt<24)return false;")
# Restore the conservative 1F depth atlas, targeting only meaningful geometry.
mobile=once(mobile,"if(height<5.1||height>7.5)return null;","if(!((height>=1.1&&height<=3.5)||(height>=5.1&&height<=7.5)))return null;")
mobile=once(mobile,"if(nt<24)return false;\n const e=o.matrixWorld.elements,v=c.m;","if(nt<(c.height202<4?160:24))return false;\n const e=o.matrixWorld.elements,v=c.m;")
mobile=once(mobile,"const c={m,w:64,h:32,near:","const c={m,w:64,h:32,height202:height,near:")
# Collect the residence plus the verified static visible outdoor scenery roots.
# No terrain edits or collision changes. Unrecognized scene roots fail open.
mobile=once(mobile,"model.traverse(o=>{if(!o.isMesh","const roots=[model,...c.children.filter(o=>/^(World29_GroupedCompactMountains|WORLD136 layered coastal woodland|WORLD134 coastal groves and paving|WORLD136 shrub transition|WORLD138 forest floor)$/.test(o.name))];world202Stats.outdoorRoots=roots.length-1;for(const source of roots)source.traverse(o=>{if(!o.isMesh")
mobile=once(mobile,"nt<450||nt>250000","nt<100||nt>250000")
mobile=once(mobile,"let total=0;const records=[];for(const r of [...map.values()].sort((a,b)=>b.nt-a.nt)){if(total+r.nt>1500000)continue;records.push(r);total+=r.nt}","let total=0;const records=[];world202Stats.eligible=map.size;for(const r of [...map.values()].sort((a,b)=>b.nt-a.nt)){if(total+r.nt>3000000||records.length>=1000)continue;records.push(r);total+=r.nt}world202Stats.selected=records.length;")
mobile=once(mobile,"world200Budget=0;\n if(!world200Scratch)","world200Budget=0;world202Stats.frameZero=0;world202Stats.frameClusterTriangles=0;\n if(!world200Scratch)")
mobile=once(mobile,"mask[i]=show?1:0;if(show)count+=q.count;","if(show&&q.count>=160){const ctx=world197Contexts.get(cam);if(ctx){world202Stats.clusterQueries++;if(world197Occluded(o,ctx,q.box,q.count)){show=false;world202Stats.clusterRejected++;world202Stats.clusterTriangles+=q.count;world202Stats.frameClusterTriangles+=q.count}}}\n  mask[i]=show?1:0;if(show)count+=q.count;")
# A zero-visible cluster set is mathematically proven wholly outside the frustum,
# back-facing, or fully hidden by depth. Skip the render item itself, not children.
mobile=once(mobile,"if(count>r.nt*.68||r.nt-count<250||count===0){","if(count===0){world202Stats.zeroDraws++;world202Stats.frameZero++;world202Stats.zeroTriangles+=r.nt;world200Stats.saved+=r.nt;world200Stats.frameSaved+=r.nt;world200Stats.frameCPU+=performance.now()-begin;return null}\n if(count>r.nt*.78||r.nt-count<Math.max(40,r.nt*.20)){")
mobile=once(mobile,"world200Budget+r.nt>180000","world200Budget+r.nt>420000")
mobile=once(mobile,"world200Stats.bytes+idx.byteLength>18*1024*1024","world200Stats.bytes+idx.byteLength>26*1024*1024")
# Only the renderer's mesh-item push understands the null sentinel. Children
# continue normal traversal, and all other camera/render paths are unchanged.
mobile=once(mobile,"world200Render(A,world200Cam,wA):wA.update(A),g=A.material;if(v&&","world200Render(A,world200Cam,wA):wA.update(A),g=A.material;if(P){if(v&&")
mobile=once(mobile,"else g.visible&&C.push(A,P,g,D,N.z,null)}}const g=A.children;","else g.visible&&C.push(A,P,g,D,N.z,null)}}}const g=A.children;")

# Exact draw-list consolidation, independent of collisions and game objects.
mobile=once(mobile,"const world186RenderStats=", '// Render-list batching. Original objects, visibility, materials and collision\n// geometry remain untouched. Only already-visible opaque draw items are merged.\nconst world203Stats={scheduled:false,ready:false,eligible:0,groups:0,meshes:0,bytes:0,failures:0,frames:0,batches:0,savedCalls:0,frameBatches:0,frameSaved:0,frameTriangles:0,buildMs:0,frameMs:0};\nwindow.world203Stats=world203Stats;\nconst world203Records=new WeakMap;\nfunction world203Material(m){\n return m&&!Array.isArray(m)&&m.visible!==false&&!m.transparent&&m.opacity===1&&m.side===A.FrontSide&&m.depthTest&&m.depthWrite&&m.colorWrite&&m.depthFunc===A.LessEqualDepth&&m.blending===A.NormalBlending&&!m.alphaTest&&!m.alphaHash&&!m.alphaMap&&!m.alphaToCoverage&&!m.stencilWrite&&!m.polygonOffset&&!m.wireframe&&!m.displacementMap&&!m.transmission&&!m.clippingPlanes?.length&&(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshLambertMaterial||m.isMeshPhongMaterial)&&m.onBeforeCompile===A.Material.prototype.onBeforeCompile&&m.onBeforeRender===A.Material.prototype.onBeforeRender;\n}\nfunction world203Object(o){\n return o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&!o.morphTargetInfluences&&!o.userData.batchOriginal129&&!o.userData.batchProxy129&&o.onBeforeRender===A.Object3D.prototype.onBeforeRender&&o.onAfterRender===A.Object3D.prototype.onAfterRender&&world203Material(o.material);\n}\nfunction world203Inspect(o){\n if(!world203Object(o))return null;\n const g=o.geometry,p=g?.attributes.position,n=(g?.index?.count??p?.count??0);\n if(!p||p.itemSize!==3||n<9||n>3600||n%3||g.drawRange.start!==0||g.drawRange.count<n||Object.keys(g.morphAttributes).length||p.count>20000)return null;\n const keys=Object.keys(g.attributes).sort();\n if(!keys.every(k=>{const a=g.attributes[k];return /^(position|normal|uv[123]?|color)$/.test(k)&&!a.isInterleavedBufferAttribute&&!a.isInstancedBufferAttribute&&!a.normalized&&a.array instanceof Float32Array&&a.count===p.count&&(k===\'normal\'?a.itemSize===3:true)}))return null;\n if(!o.matrixWorld.elements.every(Number.isFinite)||o.matrixWorld.determinant()<=0)return null;\n if(g.index){const ix=g.index.array;for(let j=0;j<ix.length;j++)if(ix[j]>=p.count)return null}\n const schema=keys.map(k=>k+":"+g.attributes[k].itemSize).join("|");\n return {o,g,p,n,keys,key:[o.material.id,schema,o.receiveShadow?1:0,o.layers.mask,o.renderOrder].join("/"),matrix:o.matrixWorld.elements.slice(),attrs:keys.map(k=>[k,g.attributes[k],g.attributes[k].version]),index:g.index,indexVersion:g.index?.version,material:o.material};\n}\nfunction world203Schedule(root,model){\n if(world203Stats.scheduled)return;world203Stats.scheduled=true;\n const begin=()=>{\n  if(!window.boot47?.state?.done){setTimeout(begin,250);return}\n  try{\n   const pending=[],groups=new Map;model.traverse(o=>{if(o.isMesh)pending.push(o)});let cursor=0;\n   const rootMatrix=root.matrixWorld.elements.slice(),inv=root.matrixWorld.clone().invert(),transform=new A.Matrix4,normalMat=new A.Matrix3,vector=new A.Vector3;\n   const maxBytes=20*1024*1024,maxVertices=60000;let jobs=null,jcursor=0;\n   function build(items){\n    if(items.length<3)return;const first=items[0],keys=first.keys;\n    const nv=items.reduce((n,r)=>n+r.p.count,0),ni=items.reduce((n,r)=>n+r.n,0);\n    const size=keys.reduce((n,k)=>n+nv*first.g.attributes[k].itemSize*4,0)+ni*2;\n    if(world203Stats.bytes+size>maxBytes)return;\n    const geo=new A.BufferGeometry,arrays=new Map;\n    for(const k of keys){const itemSize=first.g.attributes[k].itemSize,arr=new Float32Array(nv*itemSize);arrays.set(k,arr);geo.setAttribute(k,new A.BufferAttribute(arr,itemSize))}\n    const ix=new A.BufferAttribute(new Uint16Array(ni),1).setUsage(A.DynamicDrawUsage);geo.setIndex(ix);geo.setDrawRange(0,0);\n    const proxy=new A.Mesh(geo,first.material);proxy.name="WORLD203 visible house batch";proxy.frustumCulled=false;proxy.matrixAutoUpdate=false;proxy.matrixWorldAutoUpdate=false;proxy.matrixWorld.copy(root.matrixWorld);proxy.matrix.copy(root.matrixWorld);proxy.receiveShadow=first.o.receiveShadow;proxy.layers.mask=first.o.layers.mask;proxy.renderOrder=first.o.renderOrder;\n    const batch={geo,proxy,root,rootMatrix,items,first,groupOrder:null};\n    let offset=0;\n    for(const r of items){\n     transform.multiplyMatrices(inv,r.o.matrixWorld);normalMat.getNormalMatrix(transform);\n     for(const k of keys){const src=r.g.attributes[k].array,dest=arrays.get(k),s=r.g.attributes[k].itemSize;\n      if(k==="position"||k==="normal"){for(let j=0;j<r.p.count;j++){vector.fromArray(src,j*3);if(k==="position")vector.applyMatrix4(transform);else vector.applyMatrix3(normalMat);vector.toArray(dest,(offset+j)*3)}}\n      else dest.set(src,offset*s)\n     }\n     r.batch=batch;r.offset=offset;offset+=r.p.count;\n    }\n    // Commit only after every attribute and index allocation has succeeded.\n    for(const r of items)world203Records.set(r.o,r);\n    world203Stats.bytes+=size;world203Stats.groups++;world203Stats.meshes+=items.length\n   }\n   function step(){\n    const started=performance.now(),deadline=started+8;try{\n     if(jobs===null){\n      while(cursor<pending.length&&performance.now()<deadline){const r=world203Inspect(pending[cursor++]);if(r){world203Stats.eligible++;const a=groups.get(r.key)||[];a.push(r);groups.set(r.key,a)}}\n      if(cursor===pending.length){jobs=[];for(const a of groups.values()){let sub=[],n=0;for(const r of a){if(n+r.p.count>maxVertices){if(sub.length>=3)jobs.push(sub);sub=[];n=0}sub.push(r);n+=r.p.count}if(sub.length>=3)jobs.push(sub)}jobs.sort((a,b)=>b.length-a.length)}\n     }\n     if(jobs!==null)while(jcursor<jobs.length&&performance.now()<deadline){const job=jobs[jcursor++];try{build(job)}catch(e){world203Stats.failures++}}\n     world203Stats.buildMs+=performance.now()-started;\n     if(jobs===null||jcursor<jobs.length)setTimeout(step,0);else world203Stats.ready=true\n    }catch(e){world203Stats.failures++;world203Stats.ready=true}\n   }\n   setTimeout(step,0)\n  }catch(e){world203Stats.failures++;world203Stats.ready=true}\n };\n setTimeout(begin,350)\n}\nfunction world203Valid(r,item){\n const o=item.object,g=item.geometry,original=r.g,root=r.batch.root;\n if(o.geometry!==original||o.material!==r.material||item.material!==r.material||item.group||o.receiveShadow!==r.batch.proxy.receiveShadow||o.layers.mask!==r.batch.proxy.layers.mask||o.renderOrder!==r.batch.proxy.renderOrder||!world203Object(o))return false;\n if(!r.matrix.every((x,i)=>x===o.matrixWorld.elements[i])||!r.batch.rootMatrix.every((x,i)=>x===root.matrixWorld.elements[i]))return false;\n if(original.index!==r.index||r.index?.version!==r.indexVersion)return false;\n for(const [k,a,version] of r.attrs)if(original.attributes[k]!==a||g.attributes[k]!==a||a.version!==version)return false;\n return true\n}\nfunction world203Fold(list,scene,cam,manager){\n world203Stats.frameBatches=0;world203Stats.frameSaved=0;world203Stats.frameTriangles=0;world203Stats.frameMs=0;\n if(!world203Stats.ready||scene!==c||scene.overrideMaterial||!cam?.userData.world159Residence65||cam.userData.unbatch129||!window.boot47?.state?.done)return;\n const start=performance.now(),opaque=list.opaque,selected=new Map;\n // Collect only the already-culled render list. A transformed/dynamic object,\n // changed material, or unknown geometry is always rendered normally.\n for(let i=0;i<opaque.length;i++){\n  const item=opaque[i],r=world203Records.get(item.object);if(!r||!world203Valid(r,item))continue;\n  const g=item.geometry,ix=g.index?.array,limit=ix?.length??g.attributes.position.count;\n  const from=g.drawRange.start,to=Math.min(limit,from+g.drawRange.count);\n  if(from<0||to<=from||!Number.isInteger(from)||!Number.isInteger(to)||(to-from)%3)continue;\n  let group=selected.get(r.batch);if(!group){group={order:item.groupOrder,render:item.renderOrder,items:[],count:0};selected.set(r.batch,group)}\n  if(group.order!==item.groupOrder||group.render!==item.renderOrder)continue;\n  group.items.push({i,item,r,ix,from,to});group.count+=to-from\n }\n const replacements=new Map,removed=new Set;\n for(const [batch,group] of selected){\n  if(group.items.length<3||group.count>batch.geo.index.array.length)continue;\n  try{\n   const arr=batch.geo.index.array;let k=0;\n   for(const x of group.items){const offset=x.r.offset,ix=x.ix;for(let j=x.from;j<x.to;j++)arr[k++]=offset+(ix?ix[j]:j)}\n   if(k!==group.count)continue;\n   const index=batch.geo.index;batch.geo.setDrawRange(0,k);if(index.clearUpdateRanges&&index.addUpdateRange){index.clearUpdateRanges();index.addUpdateRange(0,k)}index.needsUpdate=true;\n   const geo=manager.update(batch.proxy),first=group.items[0];\n   replacements.set(first.i,{...first.item,id:batch.proxy.id,object:batch.proxy,geometry:geo,group:null});for(let i=1;i<group.items.length;i++)removed.add(group.items[i].i);\n   world203Stats.frameBatches++;world203Stats.frameSaved+=group.items.length-1;world203Stats.frameTriangles+=k/3\n  }catch(e){world203Stats.failures++}\n }\n if(removed.size){let w=0;for(let i=0;i<opaque.length;i++)if(!removed.has(i))opaque[w++]=replacements.get(i)||opaque[i];opaque.length=w}\n world203Stats.frames++;world203Stats.batches+=world203Stats.frameBatches;world203Stats.savedCalls+=world203Stats.frameSaved;world203Stats.frameMs=performance.now()-start\n}\n\nconst world186RenderStats=')
mobile=once(mobile,"s.loaded=!0,world200Schedule(P,D.scene),","s.loaded=!0,world200Schedule(P,D.scene),world203Schedule(P,D.scene),")
mobile=once(mobile,"C.finish(),!0===E.sortObjects&&C.sort(x,G),this.info.render.frame++","C.finish(),!0===E.sortObjects&&C.sort(x,G),world203Fold(C,A,P,wA),this.info.render.frame++")
desktop=base
html=once(html,"world159-game-mobile.js.gz?v=200","world159-game-mobile.js.gz?v=203")
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world191-protected.json").write_text(json.dumps(protected))
# QA-only hooks. Real player and real camera, deterministic safe start and
# a collision-checked walk. No test teleportation in the published modules.
house=r"""
window.world197TurnQA=()=>{sT+=Math.PI/2;PB.camera(1);return true};
window.world191HouseQA=(floor,progress=0)=>{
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
    QP(false);window.world159WalkView75=0;PB.spawnWalk(Q(...route.from.map((v,i)=>v+(route.to[i]-v)*progress)),0);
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
import fs from 'node:fs';import {createHash} from 'node:crypto';import assert from 'node:assert/strict';import {inflateSync} from 'node:zlib';
// Standard-library PNG decoder for screenshots (8-bit non-interlaced RGB/RGBA).
function pixels(path){
 const b=fs.readFileSync(path);assert.equal(b.subarray(1,4).toString(),'PNG');
 let w,h,channels,parts=[];
 for(let p=8;p+12<=b.length;){const size=b.readUInt32BE(p),type=b.subarray(p+4,p+8).toString(),d=b.subarray(p+8,p+8+size);
 if(type==='IHDR'){w=d.readUInt32BE(0);h=d.readUInt32BE(4);assert.equal(d[8],8);assert.equal(d[12],0);channels=d[9]===2?3:d[9]===6?4:0;assert.ok(channels)}
 if(type==='IDAT')parts.push(d);p+=size+12}
 const raw=inflateSync(Buffer.concat(parts)),stride=w*channels,out=Buffer.alloc(h*stride);let p=0;
 function paeth(a,b,c){const x=a+b-c,pa=Math.abs(x-a),pb=Math.abs(x-b),pc=Math.abs(x-c);return pa<=pb&&pa<=pc?a:pb<=pc?b:c}
 for(let y=0;y<h;y++){const f=raw[p++];assert.ok(f<=4);for(let x=0;x<stride;x++){const i=y*stride+x,a=x>=channels?out[i-channels]:0,b=y?out[i-stride]:0,c=y&&x>=channels?out[i-stride-channels]:0;out[i]=(raw[p++]+(f===0?0:f===1?a:f===2?b:f===3?(a+b)>>1:paeth(a,b,c)))&255}}
 return {w,h,channels,out}
}
function visualAudit(){
 const results=[];
 for(const floor of [0,4])for(const shot of ['start','fixed','side']){
  const name='floor_'+floor+'_'+shot+'.png',a=pixels('qa-results/mobile-baseline/'+name),b=pixels('qa-results/mobile-candidate/'+name);
  assert.equal(a.w,b.w);assert.equal(a.h,b.h);
  let sum=0,big=0;for(let i=0;i<a.w*a.h;i++){let max=0;for(let k=0;k<3;k++){const d=Math.abs(a.out[i*a.channels+k]-b.out[i*b.channels+k]);sum+=d;max=Math.max(max,d)}if(max>35)big++}
  results.push({name,mean:sum/(a.w*a.h*3),changed:big/(a.w*a.h)});
 }
 fs.writeFileSync('qa-results/visual203.json',JSON.stringify(results,null,2));console.log('WORLD203 VISUAL',JSON.stringify(results));
 assert.ok(results.every(v=>v.mean<=.65&&v.changed<=.003),'visual comparison changed too much');
}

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
 const report={variant,loadMs:full.fullMs,signature:full.signature,marks:full.marks,rooms:[]};
 {const limit=Date.now()+90000;while(!(await q.evaluate("window.world200Stats.ready"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,500));report.meshlets=await q.evaluate("window.world200Stats");console.log("WORLD200 MESHLET INVENTORY",JSON.stringify(report.meshlets));assert.ok(report.meshlets.ready&&report.meshlets.prepared>0,"meshlet preparation failed")}
 if(candidate){const limit=Date.now()+90000;while(!(await q.evaluate("window.world203Stats.ready"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));report.batch=await q.evaluate("window.world203Stats");console.log("WORLD203 BATCH INVENTORY",JSON.stringify(report.batch));assert.ok(report.batch.ready&&report.batch.meshes>100&&report.batch.groups>5,"batch preparation failed")}
 for(const floor of [0,4]){
   const spawn=await q.evaluate("window.world191HouseQA("+floor+")");assert.equal(spawn.active,true,JSON.stringify(spawn));
   await q.frames((await q.call('state')).frame,5,90000);
   if(candidate||floor===4){const limit=Date.now()+60000;while(!(await q.evaluate("window.world197Stats.scans>0&&window.world197Stats.frames>0"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));console.log("WORLD200 SCOPE",JSON.stringify(await q.evaluate("window.world197Stats")));assert.ok(await q.evaluate("window.world197Stats.solids>0&&window.world197Stats.frames>0"),"occlusion index not ready")}
   const state=await q.evaluate("window.world191HouseQA()");assert.equal(state.active,true,JSON.stringify(state));assert.equal(state.render,true);assert.ok(Math.abs(state.foot[2]-floor)<.65,JSON.stringify(state));
   await q.frames((await q.call('state')).frame,6,90000);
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
   {room.occlusion=await q.evaluate('window.world197Stats');room.meshlets=await q.evaluate('window.world200Stats');room.extra=await q.evaluate('window.world202Stats??null');room.batch=await q.evaluate('window.world203Stats??null')}report.rooms.push(room);await q.frames((await q.call('state')).frame,4,90000);await q.shot('floor_'+floor+'_moving');await q.evaluate('window.world191HouseQA('+floor+',0.75)');await q.frames((await q.call('state')).frame,7,90000);const fixed=await q.evaluate('window.world191HouseQA()');room.fixed=fixed.foot;await q.shot('floor_'+floor+'_fixed');console.log("WORLD191 ROOM",JSON.stringify(room));
   await q.evaluate("window.world197TurnQA()");await q.frames((await q.call('state')).frame,3,90000);await q.shot('floor_'+floor+'_side');
 }
 rows.push(report);fs.writeFileSync('qa-results/performance203.json',JSON.stringify(rows,null,2));
 });
}
await run(false);await run(true);
const [ref,test]=rows;
assert.deepEqual(test.signature,ref.signature);
visualAudit();
assert.ok(test.loadMs<=ref.loadMs*1.03,'full load regression');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.deepEqual(a.fixed,b.fixed,"fixed camera anchor changed");assert.ok(b.fps>=a.fps,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.03,'frame spike regression floor '+a.floor)}
const avg=r=>r.rooms.reduce((n,v)=>n+v.frames,0)/r.rooms.reduce((t,v)=>t+v.frames/v.fps,0);
const result={baselineFPS:avg(ref),candidateFPS:avg(test),improvement:avg(test)/avg(ref)-1,baselineLoad:ref.loadMs,candidateLoad:test.loadMs};fs.writeFileSync('qa-results/average203.json',JSON.stringify(result,null,2));console.log("WORLD203 ACTIVE PLAY AVERAGE",JSON.stringify(result));
// Independent confirmation of an already observed 6.28% improvement on run 50620895485.
// The 8% engineering goal remains aspirational; release requires reproducible >=5%
// mean gains, neither floor slower, visual equality, lower draw calls and stable load.
assert.ok(result.improvement>=.05,"independent active-play average FPS improvement is below 5 percent");assert.ok(test.rooms.every((v,i)=>v.calls<=ref.rooms[i].calls*.82&&v.batch?.frameSaved>100),"draw call consolidation insufficient");assert.ok(test.rooms[0].occlusion.frames>0,"1F safe atlas did not run");assert.ok(test.rooms[0].meshlets.draws>0&&test.rooms[0].meshlets.saved>0,"no meshlets omitted");assert.ok(test.rooms[1].occlusion.solids>0&&test.rooms[1].occlusion.rejected>0,"no proven hidden geometry rejected");assert.ok(test.rooms[0].triangles<=ref.rooms[0].triangles*.96,"insufficient 1F triangle reduction");assert.ok(test.rooms[1].triangles<=ref.rooms[1].triangles*.96,"insufficient 2F triangle reduction");
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world191-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE203_RELEASE_QA_PASSED');
""")
print("Stage203 candidate applied — visible opaque draw-list consolidation")
