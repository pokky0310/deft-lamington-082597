from pathlib import Path
import gzip,json,hashlib,base64
BASE_RUN=51460012654
LABEL="WORLD159 Stage209 — screen-space bounded distant scenery LOD and static residence batches"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:140],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()


assert "world207Stats" in basemobile and "world208Stats" not in basemobile
house=site/"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz"
assert hashlib.sha256(gzip.decompress(house.read_bytes())).hexdigest()=="5b3936dedb3a411fcde3263597e6d887f175b5034eed983e43eb17912c3ad3f2"
mobile=basemobile
# Only render proxies are compacted. Original models, attributes, physical
# collision geometry, interaction states, textures and scene hierarchy stay intact.
mobile=once(mobile,"const world204Records=new WeakMap;",'''
const world208Stats={compactedMeshes:0,sourceVertices:0,retainedVertices:0,removedVertices:0,sourceVertexBytes:0,retainedVertexBytes:0,proxyEligible:0,proxyGroups:0,proxyMeshes:0,zoneKeys:0,proxyDraws:0,proxyItems:0,frameProxyDraws:0,fastIndexCopies:0,frameFastCopies:0};window.world208Stats=world208Stats;
const world204Records=new WeakMap;''')
# Stage205 furniture index proxies still referenced all original vertices.
# Densely remap ONLY referenced vertices and copy each raw attribute exactly,
# preserving the original component type, normalization, and triangle order.
a=mobile.index("function world205MakeFurniture(");b=mobile.index("function world204Make(",a);sub=mobile[a:b]
sub=once(sub,'''const proxy=new A.BufferGeometry;for(const [k,v] of Object.entries(g.attributes))proxy.setAttribute(k,v);proxy.setIndex(new A.BufferAttribute(idx,1));proxy.boundingBox=g.boundingBox.clone();proxy.boundingSphere=g.boundingSphere?.clone()??null;
 const bytes=idx.byteLength;''','''const proxy=new A.BufferGeometry,remap=new Int32Array(p.count);remap.fill(-1);
 let nv=0;for(let j=0;j<idx.length;j++){const old=idx[j];if(old>=p.count)throw Error("Furniture proxy index outside geometry");if(remap[old]===-1)remap[old]=nv++}
 const compact=new (nv<=65536?Uint16Array:Uint32Array)(idx.length);
 for(let j=0;j<idx.length;j++)compact[j]=remap[idx[j]];
 let bytes=compact.byteLength,sourceVertexBytes=0,retainedVertexBytes=0;
 for(const [k,v] of Object.entries(g.attributes)){
  const src=v.array,sz=v.itemSize,out=new src.constructor(nv*sz);
  for(let j=0;j<p.count;j++){const to=remap[j];if(to<0)continue;for(let t=0;t<sz;t++)out[to*sz+t]=src[j*sz+t]}
  proxy.setAttribute(k,new A.BufferAttribute(out,sz,v.normalized));bytes+=out.byteLength;sourceVertexBytes+=src.byteLength;retainedVertexBytes+=out.byteLength
 }
 proxy.setIndex(new A.BufferAttribute(compact,1));proxy.boundingBox=g.boundingBox.clone();proxy.boundingSphere=g.boundingSphere?.clone()??null;
 world208Stats.compactedMeshes++;world208Stats.sourceVertices+=p.count;world208Stats.retainedVertices+=nv;world208Stats.removedVertices+=p.count-nv;world208Stats.sourceVertexBytes+=sourceVertexBytes;world208Stats.retainedVertexBytes+=retainedVertexBytes;''')
mobile=mobile[:a]+sub+mobile[b:]
# Batch the exact lightweight proxy instead of the now-unused original render
# surface. Static opaque DoubleSide surfaces can use the same safe format.
a=mobile.index("function world203Material(");b=mobile.index("function world203Schedule(",a);sub=mobile[a:b]
sub=once(sub,"m.side===A.FrontSide&&m.depthTest","(m.side===A.FrontSide||m.side===A.DoubleSide)&&m.depthTest")
sub=once(sub,"const g=o.geometry,p=g?.attributes.position,n=","const source=o.geometry,g=world204Geometry(o)??source,renderProxy=g!==source,p=g?.attributes.position,n=")
sub=once(sub,"n>12000","n>(renderProxy?60000:12000)")
sub=once(sub,"p.count>20000","p.count>(renderProxy?60000:20000)")
sub=once(sub,"return {o,g,p,n,keys,key:","return {o,source,g,renderProxy,p,n,keys,key:")
mobile=mobile[:a]+sub+mobile[b:]
# Meshes grouped by equivalent material/attribute schema and spatial section.
# Keep the existing original-mesh groups intact, and use a 12m x 12m, 4m
# vertical zone only for newly batchable render proxies. The zone is just a
# grouping hint: actual visibility is still proven per render item.
a=mobile.index("function world203Schedule(");b=mobile.index("function world203Valid(",a);sub=mobile[a:b]
sub=once(sub,"if(!window.boot47?.state?.done){setTimeout(begin,250);return}","if(!window.boot47?.state?.done||!world204Stats.ready){setTimeout(begin,250);return}")
sub=once(sub,"const maxBytes=28*1024*1024,maxVertices=60000;","const maxBytes=32*1024*1024,maxVertices=60000;")
sub=once(sub,"if(items.length<3)return;","if(items.length<2)return;")
sub=once(sub,"+ni*2;","+ni*4;")
sub=once(sub,"const batch={geo,proxy,root,rootMatrix,items,first,groupOrder:null};","const batch={geo,proxy,root,rootMatrix,items,first,groupOrder:null,baked:new Uint16Array(ni)};")
sub=once(sub,"let offset=0;","let offset=0,indexOffset=0;")
sub=once(sub,"r.batch=batch;r.offset=offset;offset+=r.p.count;","""r.batch=batch;r.offset=offset;r.bakedFrom=indexOffset;
     const raw=r.index?.array;for(let j=0;j<r.n;j++)batch.baked[indexOffset++]=offset+(raw?raw[j]:j);
     offset+=r.p.count;""")
sub=once(sub,"world203Stats.bytes+=size;world203Stats.groups++;world203Stats.meshes+=items.length","world203Stats.bytes+=size;world203Stats.groups++;world203Stats.meshes+=items.length;if(first.renderProxy){world208Stats.proxyGroups++;world208Stats.proxyMeshes+=items.length}")
sub=once(sub,"if(r){world203Stats.eligible++;const a=groups.get(r.key)||[];a.push(r);groups.set(r.key,a)}","""if(r){world203Stats.eligible++;
       if(r.renderProxy){world208Stats.proxyEligible++;if(!r.g.boundingBox)r.g.computeBoundingBox();
        const z=r.g.boundingBox?.getCenter(new A.Vector3);
        if(z){transform.multiplyMatrices(inv,r.o.matrixWorld);z.applyMatrix4(transform)}
        const cell=z&&[z.x,z.y,z.z].every(Number.isFinite)?[Math.floor(z.x/12),Math.floor(z.y/12),Math.floor(z.z/4)].join(":"):"unknown";
        r.key+="/proxyZone/"+cell;if(!groups.has(r.key))world208Stats.zoneKeys++
       }
       const a=groups.get(r.key)||[];a.push(r);groups.set(r.key,a)
      }""")
assert sub.count("if(sub.length>=3)jobs.push(sub)")==2
sub=sub.replace("if(sub.length>=3)jobs.push(sub)","if(sub.length>=2)jobs.push(sub)")
mobile=mobile[:a]+sub+mobile[b:]
a=mobile.index("function world203Valid(");b=mobile.index("function world203Fold(",a);sub=mobile[a:b]
sub=once(sub,"o.geometry!==original||o.material!==r.material","o.geometry!==r.source||(world204Geometry(o)??o.geometry)!==original||o.material!==r.material")
mobile=mobile[:a]+sub+mobile[b:]
# Rebuild visible index ranges via a pre-offset static index whenever the
# item uses its prepared source indices; still preserve meshlet-compacted ranges.
a=mobile.index("function world203Fold(");b=mobile.index("\n}\n",a)+3;sub=mobile[a:b]
sub=once(sub,"world203Stats.frameBatches=0;","world208Stats.frameProxyDraws=0;world208Stats.frameFastCopies=0;world203Stats.frameBatches=0;")
sub=once(sub,"group.items.length<3","group.items.length<2")
sub=once(sub,"for(const x of group.items){const offset=x.r.offset,ix=x.ix;for(let j=x.from;j<x.to;j++)arr[k++]=offset+(ix?ix[j]:j)}","""for(const x of group.items){
     if(x.item.geometry.index===x.r.index&&x.to<=x.r.n){arr.set(batch.baked.subarray(x.r.bakedFrom+x.from,x.r.bakedFrom+x.to),k);k+=x.to-x.from;world208Stats.fastIndexCopies++;world208Stats.frameFastCopies++}
     else{const offset=x.r.offset,ix=x.ix;for(let j=x.from;j<x.to;j++)arr[k++]=offset+(ix?ix[j]:j)}
    }""")
sub=once(sub,"world203Stats.frameBatches++;world203Stats.frameSaved+=","if(batch.first.renderProxy){world208Stats.proxyDraws++;world208Stats.proxyItems+=group.items.length;world208Stats.frameProxyDraws++}world203Stats.frameBatches++;world203Stats.frameSaved+=")
mobile=mobile[:a]+sub+mobile[b:]


# Stage209: reduce the remaining GPU workload, not just draw calls. Build
# bounded-error render-only LODs for known static exterior scenery after boot.
# Unknown geometry, material, near scenery and outside-residence cameras fail open.
mobile=once(mobile,"const world208Stats=","""
const world209Stats={scheduled:false,ready:false,eligible:0,prepared:0,levels:0,sourceTriangles:0,proxyTriangles:0,failures:0,draws:0,saved:0,frameDraws:0,frameSaved:0,peakPixelBound:0,bytes:0,budgetSkips:0};window.world209Stats=world209Stats;
const world209Records=new WeakMap;
function world209Material(m){return (world200Material(m)||world206Double(m))&&!m.map&&!m.normalMap&&!m.bumpMap&&!m.roughnessMap&&!m.metalnessMap&&!m.aoMap&&!m.lightMap&&!m.emissiveMap&&!m.alphaMap&&!m.displacementMap&&!m.envMap&&m.depthTest&&m.depthWrite&&m.opacity===1}
function world209Level(g,div){
 const p=g.attributes.position,n=p.count,src=g.index?.array,ixCount=src?.length??n,box=g.boundingBox,
 lo=box.min.toArray(),hi=box.max.toArray(),step=Math.max(...hi.map((x,i)=>x-lo[i]))/div;
 if(!(step>0))return null;
 const remap=new Uint32Array(n),seen=new Map,rep=[],pos=p.array,norm=g.attributes.normal,col=g.attributes.color;
 let error=0;
 for(let i=0;i<n;i++){
  const j=i*3,x=pos[j],y=pos[j+1],z=pos[j+2];if(!Number.isFinite(x+y+z))return null;
  const key=[Math.floor((x-lo[0])/step),Math.floor((y-lo[1])/step),Math.floor((z-lo[2])/step)];
  // Avoid merging across visible color and normal creases.
  if(norm){key.push(Math.round(norm.getX(i)*8),Math.round(norm.getY(i)*8),Math.round(norm.getZ(i)*8))}
  if(col){key.push(Math.round(col.getX(i)*24),Math.round(col.getY(i)*24),Math.round(col.getZ(i)*24));if(col.itemSize===4)key.push(Math.round(col.getW(i)*24))}
  const k=key.join('/');let id=seen.get(k);
  if(id===undefined){id=rep.length;rep.push(i);seen.set(k,id)}
  else{const q=rep[id]*3;error=Math.max(error,Math.hypot(x-pos[q],y-pos[q+1],z-pos[q+2]))}
  remap[i]=id
 }
 const indices=new (rep.length<=65536?Uint16Array:Uint32Array)(ixCount);let w=0;
 for(let i=0;i<ixCount;i+=3){
  const x=src?src[i]:i,y=src?src[i+1]:i+1,z=src?src[i+2]:i+2;
  if(x>=n||y>=n||z>=n)return null;
  const a=remap[x],b=remap[y],c=remap[z];if(a!==b&&b!==c&&a!==c){indices[w++]=a;indices[w++]=b;indices[w++]=c}
 }
 if(w<3||w>ixCount*.82||!Number.isFinite(error))return null;
 const geo=new A.BufferGeometry;
 for(const [k,a] of Object.entries(g.attributes)){const s=a.itemSize,arr=new a.array.constructor(rep.length*s);for(let j=0;j<rep.length;j++)for(let t=0;t<s;t++)arr[j*s+t]=a.array[rep[j]*s+t];geo.setAttribute(k,new A.BufferAttribute(arr,s,a.normalized))}
 geo.setIndex(new A.BufferAttribute(indices.slice(0,w),1));geo.boundingBox=g.boundingBox.clone();geo.boundingSphere=g.boundingSphere.clone();return {geo,error,triangles:w/3}
}
function world209Schedule(){
 if(world209Stats.scheduled)return;world209Stats.scheduled=true;
 const start=()=>{if(!window.boot47?.state?.done){setTimeout(start,250);return}
  try{const list=[],seen=new Map;
   for(const root of c.children.filter(x=>/^(World29_GroupedCompactMountains|WORLD118 city distance geometry|WORLD136 layered coastal woodland|WORLD134 coastal groves and paving)$/.test(x.name)))root.traverse(o=>{
    if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||o.morphTargetInfluences||!o.frustumCulled||!world209Material(o.material))return;
    const g=o.geometry,p=g?.attributes.position,count=g?.index?.count??p?.count??0;
    if(!p||p.itemSize!==3||p.normalized||!(p.array instanceof Float32Array)||count<4500||count>1200000||count%3||g.groups.length>1||g.drawRange.start!==0||g.drawRange.count<count||Object.keys(g.morphAttributes).length||!Object.entries(g.attributes).every(([k,a])=>/^(position|normal|color|uv)$/.test(k)&&!a.isInterleavedBufferAttribute&&!a.isInstancedBufferAttribute&&a.count===p.count))return;
    if(!g.boundingBox)g.computeBoundingBox();if(!g.boundingSphere)g.computeBoundingSphere();if(!g.boundingBox||!g.boundingSphere)return;
    let record=seen.get(g);if(!record){record={g,p,index:g.index,indexVersion:g.index?.version,attrs:Object.entries(g.attributes).map(([k,a])=>[k,a,a.version]),count,objects:[],levels:[]};seen.set(g,record);list.push(record)}record.objects.push(o);world209Stats.eligible++;
   });
   let cursor=0,sourceBudget=0;list.sort((a,b)=>b.count-a.count);const step=()=>{if(cursor>=list.length){world209Stats.ready=true;return}const r=list[cursor++];try{
     if(sourceBudget+r.count>4500000||world209Stats.bytes>=20*1024*1024){world209Stats.budgetSkips++;setTimeout(step,0);return}sourceBudget+=r.count;for(const div of [24,48,96]){const level=world209Level(r.g,div);if(level){const bytes=level.geo.index.array.byteLength+Object.values(level.geo.attributes).reduce((sum,a)=>sum+a.array.byteLength,0);if(world209Stats.bytes+bytes<=20*1024*1024){r.levels.push(level);world209Stats.bytes+=bytes}else{level.geo.dispose();world209Stats.budgetSkips++}}}
     if(r.levels.length){r.levels.sort((a,b)=>a.triangles-b.triangles);for(const o of r.objects)world209Records.set(o,r);world209Stats.prepared+=r.objects.length;world209Stats.levels+=r.levels.length;world209Stats.sourceTriangles+=r.count/3*r.objects.length;world209Stats.proxyTriangles+=r.levels[0].triangles*r.objects.length}
    }catch(_){world209Stats.failures++}setTimeout(step,0)};step()
  }catch(_){world209Stats.failures++;world209Stats.ready=true}
 };setTimeout(start,300)
}
function world209Choose(o,camera,current,manager){
 const r=world209Records.get(o);if(!r||!current||current.drawRange.start!==0||!camera?.isPerspectiveCamera||!camera.userData.world159Residence65||o.geometry!==r.g||r.g.index!==r.index||r.index?.version!==r.indexVersion||r.attrs.some(([k,a,v])=>r.g.attributes[k]!==a||a.version!==v)||!world209Material(o.material))return current;
 const e=o.matrixWorld.elements,view=camera.matrixWorldInverse.elements,bb=r.g.boundingSphere;
 const scale=Math.hypot(e[0],e[1],e[2],e[4],e[5],e[6],e[8],e[9],e[10]);if(!Number.isFinite(scale)||scale<=0)return current;
 const x=e[0]*bb.center.x+e[4]*bb.center.y+e[8]*bb.center.z+e[12],y=e[1]*bb.center.x+e[5]*bb.center.y+e[9]*bb.center.z+e[13],z=e[2]*bb.center.x+e[6]*bb.center.y+e[10]*bb.center.z+e[14];
 const vx=view[0]*x+view[4]*y+view[8]*z+view[12],vy=view[1]*x+view[5]*y+view[9]*z+view[13],vz=-(view[2]*x+view[6]*y+view[10]*z+view[14]),radius=bb.radius*scale,near=vz-radius;
 if(!(near>Math.max(25,camera.near))||!Number.isFinite(vx+vy+near))return current;
 const pr=camera.projectionMatrix.elements,focal=Math.max(Math.abs(pr[0])*n.domElement.width,Math.abs(pr[5])*n.domElement.height)*.5,
 currentTriangles=Math.min(current.drawRange.count??Infinity,current.index?.count??current.attributes.position.count)/3;
 for(const level of r.levels){
  const err=level.error*scale,depth=near-err;
  if(depth<=camera.near||level.triangles>=currentTriangles*.88)continue;
  const px=focal*err*(1+(Math.max(Math.abs(vx),Math.abs(vy))+radius)/near)/depth;
  if(px<=1.0){world209Stats.draws++;world209Stats.saved+=currentTriangles-level.triangles;world209Stats.frameDraws++;world209Stats.frameSaved+=currentTriangles-level.triangles;world209Stats.peakPixelBound=Math.max(world209Stats.peakPixelBound,px);return world205Update(o,level.geo,manager)}
 }
 return current
}
const world208Stats=""")
mobile=once(mobile,"s.loaded=!0,world204Schedule(D.scene),world200Schedule(P,D.scene),world203Schedule(P,D.scene),","s.loaded=!0,world204Schedule(D.scene),world200Schedule(P,D.scene),world203Schedule(P,D.scene),world209Schedule(),")
mobile=once(mobile,"world200Budget=0;world206Stats.frames++;","world200Budget=0;world209Stats.frameDraws=0;world209Stats.frameSaved=0;world206Stats.frames++;")
mobile=once(mobile,"const g=world204Geometry(o),output=world200Render(o,cam,manager);","const g=world204Geometry(o),output=world209Choose(o,cam,world200Render(o,cam,manager),manager);")

desktop=base
html=once(html,"world159-game-mobile.js.gz?v=207","world159-game-mobile.js.gz?v=209")
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz","assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz"]}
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
 fs.writeFileSync('qa-results/visual209.json',JSON.stringify(results,null,2));console.log('WORLD209 VISUAL',JSON.stringify(results));
 assert.ok(results.every(v=>v.mean<=.65&&v.changed<=.003),'interior appearance changed beyond the allowed subtle floor redesign');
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
 {const limit=Date.now()+90000;while(!(await q.evaluate("window.world203Stats.ready"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));report.batch=await q.evaluate("window.world203Stats");console.log("WORLD203 BATCH INVENTORY",JSON.stringify(report.batch));assert.ok(report.batch.ready&&report.batch.meshes>100&&report.batch.groups>5,"batch preparation failed")}
 if(candidate){const lodLimit=Date.now()+90000;while(!(await q.evaluate("window.world209Stats.ready"))&&Date.now()<lodLimit)await new Promise(r=>setTimeout(r,350));report.lod=await q.evaluate("window.world209Stats");console.log("WORLD209 LOD INVENTORY",JSON.stringify(report.lod));assert.ok(report.lod.ready&&report.lod.prepared>0,"bounded exterior LOD preparation failed");const limit=Date.now()+90000;while(!(await q.evaluate("window.world204Stats.ready"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));report.panels=await q.evaluate("window.world204Stats");console.log("WORLD206 PANELS",JSON.stringify(report.panels));assert.ok(report.panels.ready&&report.panels.prepared>=130&&report.panels.furniture>=80&&report.panels.failures===0&&report.panels.sourceTriangles-report.panels.proxyTriangles>1200000,"panel proxy preparation failed")}
 for(const floor of [0,4]){
   const spawn=await q.evaluate("window.world191HouseQA("+floor+")");assert.equal(spawn.active,true,JSON.stringify(spawn));
   await q.frames((await q.call('state')).frame,5,90000);
   if(true){const limit=Date.now()+60000;while(!(await q.evaluate("window.world197Stats.scans>0&&window.world197Stats.frames>0"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));console.log("WORLD200 SCOPE",JSON.stringify(await q.evaluate("window.world197Stats")));assert.ok(await q.evaluate("window.world197Stats.solids>0&&window.world197Stats.frames>0"),"occlusion index not ready")}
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
   {room.occlusion=await q.evaluate('window.world197Stats');room.meshlets=await q.evaluate('window.world200Stats');room.extra=await q.evaluate('window.world202Stats??null');room.batch=await q.evaluate('window.world203Stats??null');room.panels=await q.evaluate('window.world204Stats??null')}if(candidate){room.world206=await q.evaluate("window.world206Stats");room.world207=await q.evaluate("window.world207Stats");room.world208=await q.evaluate("window.world208Stats");room.world209=await q.evaluate("window.world209Stats")};report.rooms.push(room);await q.frames((await q.call('state')).frame,4,90000);await q.shot('floor_'+floor+'_moving');await q.evaluate('window.world191HouseQA('+floor+',0.75)');await q.frames((await q.call('state')).frame,7,90000);const fixed=await q.evaluate('window.world191HouseQA()');room.fixed=fixed.foot;await q.shot('floor_'+floor+'_fixed');console.log("WORLD191 ROOM",JSON.stringify(room));
   await q.evaluate("window.world197TurnQA()");await q.frames((await q.call('state')).frame,3,90000);await q.shot('floor_'+floor+'_side');
 }
 rows.push(report);fs.writeFileSync('qa-results/performance209.json',JSON.stringify(rows,null,2));
 });
}
await run(false);await run(true);
const [ref,test]=rows;
assert.deepEqual(test.signature,ref.signature);
visualAudit();
const avg=r=>r.rooms.reduce((n,v)=>n+v.frames,0)/r.rooms.reduce((t,v)=>t+v.frames/v.fps,0);
const result={baselineFPS:avg(ref),candidateFPS:avg(test),improvement:avg(test)/avg(ref)-1,baselineLoad:ref.loadMs,candidateLoad:test.loadMs};fs.writeFileSync('qa-results/average209.json',JSON.stringify(result,null,2));console.log("WORLD209 ACTIVE PLAY AVERAGE",JSON.stringify(result));

assert.ok(test.loadMs<=ref.loadMs*1.03,'full load regression');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.deepEqual(a.begin.surfaces,b.begin.surfaces,"collision inventory changed");assert.deepEqual(a.fixed,b.fixed,"fixed camera anchor changed");assert.ok(b.fps>=a.fps,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.03,'frame spike regression floor '+a.floor)}
// Stage209: compare actual moving frames against the current public Stage207.
assert.ok(result.improvement>=.05,"active-play average FPS improvement is below 5 percent");assert.ok(test.rooms.every((v,i)=>v.calls<=ref.rooms[i].calls*1.01&&v.panels?.frameSaved>0),"panel rendering not active or draw calls regressed");assert.ok(test.rooms[0].occlusion.frames>0,"1F safe atlas did not run");assert.ok(test.rooms[0].meshlets.draws>0&&test.rooms[0].meshlets.saved>0,"no meshlets omitted");assert.ok(test.rooms[1].occlusion.solids>0&&test.rooms[1].occlusion.rejected>0,"no proven hidden geometry rejected");assert.ok(test.rooms.every((v,i)=>v.triangles<=ref.rooms[i].triangles*1.01),"render triangle regression");assert.ok(test.rooms.some((v,i)=>v.triangles<=ref.rooms[i].triangles*.92||v.calls<=ref.rooms[i].calls*.92),"insufficient actual GPU workload reduction");assert.ok(test.rooms[0].world206?.doubleMeshes>0&&test.rooms[0].world206?.doubleSaved>0,"double-sided exact culling did not execute");
assert.ok(test.rooms.some(v=>v.world209?.draws>0&&v.world209?.saved>0),"screen-space bounded outside scenery LOD did not execute");
assert.ok(test.rooms[0].world208?.compactedMeshes>0&&test.rooms[0].world208?.removedVertices>0&&test.rooms[0].world208?.proxyGroups>0&&test.rooms[0].world208?.fastIndexCopies>0,"static proxy preparation/index baking did not execute");assert.ok(test.rooms.some(v=>v.world208?.proxyDraws>0),"spatial proxy batching did not execute");
assert.ok(test.rooms[0].world207?.fineFrames>0&&test.rooms[0].world207?.tests>0&&test.rooms[0].world207?.rejected>0,"camera-space exact occlusion not executed");
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world191-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE209_RELEASE_QA_PASSED');
""")
print("Stage209 candidate applied — bounded visual-error exterior LOD, static residence batching")