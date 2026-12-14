from pathlib import Path
import gzip, json, hashlib
BASE_RUN=49267350317
LABEL="WORLD159 Stage190B — exact two-sided static display frustum ranges and single-sided backface culling"
QA="movement"
site=Path("_site")
def once(s,old,new):
    assert s.count(old)==1,(old[:120],s.count(old))
    return s.replace(old,new,1)
html=(site/"world159-preview.html").read_text()
basehtml=html
base=(site/"world159-game.js").read_text()
basemobile=gzip.decompress((site/"world159-game-mobile.js.gz").read_bytes()).decode()
assert "world189CarBytes" in base and "world189CarBytes" in basemobile
runtime='// WORLD190: lossless contiguous triangle-range culling for opaque static display meshes.\n// Original geometry, index order, draw ranges, material and collision remain untouched.\nconst world190Stats={buildMs:0,built:0,registered:0,tested:0,considered:0,omitted:0,drawRanges:0,extraDraws:0,auditFrames:0,auditTriangles:0,auditErrors:0,eligibleBySide:{},potentialBySide:{},ineligible:0};\nwindow.world190Stats=world190Stats;\nconst world190Registered=new WeakSet,world190Geometry=new WeakMap;\nconst world190Block=768; // 256 complete triangles, preserves source order\nfunction world190Eligible(o,g,m){\n return o.isMesh&&!o.isSkinnedMesh&&!o.isInstancedMesh&&!o.isBatchedMesh&&!o.morphTargetInfluences&&g&&!g.isInstancedBufferGeometry&&g.attributes.position?.itemSize===3&&!g.attributes.position.isInterleavedBufferAttribute&&!g.attributes.position.normalized&&g.attributes.position.array instanceof Float32Array&&!Object.keys(g.morphAttributes).length&&m&&!Array.isArray(m)&&(!Array.isArray(m))&&!m.wireframe&&!m.displacementMap&&!m.clippingPlanes?.length&&m.onBeforeCompile===A.Material.prototype.onBeforeCompile&&(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshPhongMaterial||m.isMeshLambertMaterial)&&g.drawRange.start===0&&(g.drawRange.count===Infinity||g.drawRange.count>=(g.index?.count??g.attributes.position.count));\n}\n// 13 double-precision values per range: AABB, normal component intervals, plane offset upper bound.\nfunction world190Build(positions,index,count){\n if(count<world190Block*2||count%3)return null;\n const rows=new Float64Array(Math.ceil(count/world190Block)*13);\n for(let start=0,k=0;start<count;start+=world190Block,k+=13){\n  let xmin=Infinity,ymin=Infinity,zmin=Infinity,xmax=-Infinity,ymax=-Infinity,zmax=-Infinity,\n   nxmin=Infinity,nymin=Infinity,nzmin=Infinity,nxmax=-Infinity,nymax=-Infinity,nzmax=-Infinity,dmax=-Infinity;\n  const end=Math.min(count,start+world190Block);\n  for(let i=start;i<end;i+=3){\n   const p=3*(index?index[i]:i),q=3*(index?index[i+1]:i+1),r=3*(index?index[i+2]:i+2);\n   const ax=positions[p],ay=positions[p+1],az=positions[p+2],bx=positions[q],by=positions[q+1],bz=positions[q+2],cx=positions[r],cy=positions[r+1],cz=positions[r+2];\n   xmin=Math.min(xmin,ax,bx,cx);ymin=Math.min(ymin,ay,by,cy);zmin=Math.min(zmin,az,bz,cz);\n   xmax=Math.max(xmax,ax,bx,cx);ymax=Math.max(ymax,ay,by,cy);zmax=Math.max(zmax,az,bz,cz);\n   const ux=bx-ax,uy=by-ay,uz=bz-az,vx=cx-ax,vy=cy-ay,vz=cz-az;\n   let nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;\n   const scale=Math.max(Math.abs(nx),Math.abs(ny),Math.abs(nz));\n   // Degenerate or near-degenerate triangles are never rejected by normal bounds.\n   if(scale<1e-16){nx=ny=nz=0}else{nx/=scale;ny/=scale;nz/=scale}\n   const d=-(nx*ax+ny*ay+nz*az);\n   nxmin=Math.min(nxmin,nx);nymin=Math.min(nymin,ny);nzmin=Math.min(nzmin,nz);\n   nxmax=Math.max(nxmax,nx);nymax=Math.max(nymax,ny);nzmax=Math.max(nzmax,nz);dmax=Math.max(dmax,d);\n  }\n  if(!Number.isFinite(xmin+ymin+zmin+xmax+ymax+zmax+nxmin+nymin+nzmin+nxmax+nymax+nzmax+dmax))return null;\n  rows.set([xmin,ymin,zmin,xmax,ymax,zmax,nxmin,nymin,nzmin,nxmax,nymax,nzmax,dmax],k)\n }\n return rows\n}\nfunction world190Register(root){\n const began=performance.now();\n root.traverseVisible(o=>{\n  const g=o.geometry,m=o.material;\n  if(o.userData.batchOriginal129||!o.isMesh||!g?.attributes.position)return;\n  const count=g.index?.count??g.attributes.position.count;\n  if(count<world190Block*2||count%3)return;\n  const type=Array.isArray(m)?"array":String(m?.side);\n  world190Stats.potentialBySide[type]=(world190Stats.potentialBySide[type]||0)+count/3;\n  if(!world190Eligible(o,g,m)){world190Stats.ineligible+=count/3;return}\n  world190Stats.eligibleBySide[type]=(world190Stats.eligibleBySide[type]||0)+count/3;\n  let data=world190Geometry.get(g);\n  if(data===undefined){\n   const rows=world190Build(g.attributes.position.array,g.index?.array??null,count);\n   data=rows?{rows,count,position:g.attributes.position,index:g.index,posVersion:g.attributes.position.version,indexVersion:g.index?.version}:null;\n   world190Geometry.set(g,data);\n   if(data)world190Stats.built++\n  }\n  if(data){world190Registered.add(o);world190Stats.registered++}\n });\n world190Stats.buildMs+=performance.now()-began\n}\nfunction world190LocalPlanes(planes,e){\n const p=new Float64Array(24);\n for(let i=0;i<6;i++){\n  const n=planes[i].normal,j=4*i;\n  p[j]=n.x*e[0]+n.y*e[1]+n.z*e[2];p[j+1]=n.x*e[4]+n.y*e[5]+n.z*e[6];p[j+2]=n.x*e[8]+n.y*e[9]+n.z*e[10];\n  p[j+3]=n.x*e[12]+n.y*e[13]+n.z*e[14]+planes[i].constant\n }\n return p\n}\nfunction world190Select(rows,count,planes,eye,normalCull){\n const ranges=[];let kept=0;\n const x=eye.x,y=eye.y,z=eye.z;\n // Allow a small conservative numerical margin around the clip / facing boundaries.\n const normalMargin=.0001*(1+Math.abs(x)+Math.abs(y)+Math.abs(z));\n for(let k=0,start=0;k<rows.length;k+=13,start+=world190Block){\n  let culled=false;\n  for(let j=0;j<24;j+=4){\n   const a=planes[j],b=planes[j+1],c=planes[j+2],d=planes[j+3];\n   const upper=a*rows[k+(a>=0?3:0)]+b*rows[k+(b>=0?4:1)]+c*rows[k+(c>=0?5:2)]+d;\n   if(upper<-.005){culled=true;break}\n  }\n  if(!culled&&normalCull){\n   const upper=x*rows[k+(x>=0?9:6)]+y*rows[k+(y>=0?10:7)]+z*rows[k+(z>=0?11:8)]+rows[k+12];\n   if(upper< -normalMargin)culled=true\n  }\n  if(!culled){\n   const end=Math.min(count,start+world190Block),last=ranges[ranges.length-1];\n   if(last&&last[0]+last[1]===start)last[1]+=end-start;\n   else ranges.push([start,end-start]);\n   kept+=end-start\n  }\n }\n // Merge the cheapest gaps to bound extra draw submission cost.\n // Reintroducing culled triangles is always correctness-preserving.\n const maxRanges=count>90000?10:5;\n if(ranges.length>maxRanges){\n  const largest=[];\n  for(let i=0;i<ranges.length-1;i++){\n   const gap=ranges[i+1][0]-ranges[i][0]-ranges[i][1];\n   if(largest.length<maxRanges-1||gap>largest[largest.length-1][0]){\n    largest.push([gap,i]);largest.sort((a,b)=>b[0]-a[0]||a[1]-b[1]);if(largest.length>maxRanges-1)largest.pop()\n   }\n  }\n  const preserve=new Set(largest.map(x=>x[1]));\n  let write=0;\n  for(let i=1;i<ranges.length;i++){\n   const last=ranges[write],next=ranges[i];\n   if(preserve.has(i-1)){ranges[++write]=next;continue}\n   kept+=next[0]-last[0]-last[1];last[1]=next[0]+next[1]-last[0]\n  }\n  ranges.length=write+1\n }\n if(count-kept<Math.max(2304,count*.10))return null;\n return {ranges,kept}\n}\nlet world190Inverse=null,world190Eye=null;\nfunction world190DrawRanges(camera,scene,geometry,material,object,group,first,count,frustum){\n if(window.world190Disable===true||!camera.userData.closedGarage130||!camera.isPerspectiveCamera||scene!==c||group!==null||!world190Registered.has(object)||!world190Eligible(object,geometry,material)||first!==0||object.matrixWorld.determinant()<=0)return null;\n const data=world190Geometry.get(geometry);\n if(!data||count!==data.count||geometry.attributes.position!==data.position||geometry.index!==data.index||data.position.version!==data.posVersion||geometry.index?.version!==data.indexVersion)return null;\n if(!world190Inverse){world190Inverse=new A.Matrix4;world190Eye=new A.Vector3}\n world190Inverse.copy(object.matrixWorld).invert();\n const cameraMatrix=camera.matrixWorld.elements;\n const eye=world190Eye.set(cameraMatrix[12],cameraMatrix[13],cameraMatrix[14]).applyMatrix4(world190Inverse);\n if(!Number.isFinite(eye.x+eye.y+eye.z))return null;\n const planes=world190LocalPlanes(frustum.planes,object.matrixWorld.elements);\n const normalCull=material.side===A.FrontSide;\n const chosen=world190Select(data.rows,count,planes,eye,normalCull);\n world190Stats.tested++;world190Stats.considered+=count/3;\n if(!chosen)return null;\n world190Stats.omitted+=(count-chosen.kept)/3;world190Stats.drawRanges+=chosen.ranges.length;world190Stats.extraDraws+=Math.max(0,chosen.ranges.length-1);\n // On-demand QA only; verifies each omitted triangle with its own planes and winding.\n if(window.world190Audit===true)world190AuditRanges(geometry,chosen.ranges,planes,eye,count,normalCull);\n return chosen.ranges\n}\nfunction world190AuditRanges(geom,ranges,planes,eye,count,normalCull=true){\n const pos=geom.attributes.position.array,index=geom.index?.array;\n let cursor=0;\n for(let i=0;i<count;i+=3){\n  while(cursor<ranges.length&&i>=ranges[cursor][0]+ranges[cursor][1])cursor++;\n  if(cursor<ranges.length&&i>=ranges[cursor][0])continue;\n  const p=3*(index?index[i]:i),q=3*(index?index[i+1]:i+1),r=3*(index?index[i+2]:i+2);\n  const ax=pos[p],ay=pos[p+1],az=pos[p+2],bx=pos[q],by=pos[q+1],bz=pos[q+2],cx=pos[r],cy=pos[r+1],cz=pos[r+2];\n  let outside=false;\n  for(let j=0;j<24;j+=4){\n   const a=planes[j],b=planes[j+1],c=planes[j+2],d=planes[j+3];\n   if(Math.max(a*ax+b*ay+c*az+d,a*bx+b*by+c*bz+d,a*cx+b*cy+c*cz+d)<.000001){outside=true;break}\n  }\n  if(!outside&&normalCull){\n   const ux=bx-ax,uy=by-ay,uz=bz-az,vx=cx-ax,vy=cy-ay,vz=cz-az;\n   const nx=uy*vz-uz*vy,ny=uz*vx-ux*vz,nz=ux*vy-uy*vx;\n   outside=nx*(eye.x-ax)+ny*(eye.y-ay)+nz*(eye.z-az)<=0;\n  }\n  world190Stats.auditTriangles++;if(!outside){world190Stats.auditErrors++;throw Error("WORLD190 would omit a visible triangle")}\n }\n}\n'

def optimize(s):
    # Insert the draw-range test after original shader, vertex-array, index and
    # primitive setup. Original draw path stays unchanged for every other mesh.
    s=once(s,'else t.render(Q,C)},','else {const world190Spans=world190DrawRanges(A,P,D,v,g,w,Q,C,W);if(world190Spans){for(const [start,count] of world190Spans)t.render(start,count)}else t.render(Q,C)}},')
    # Register only cloned, static display meshes; collision/active car remain original.
    s=once(s,'T.visible=!0,RA(T),NA(T,Zi(P,v))','T.visible=!0,RA(T),world190Register(T),NA(T,Zi(P,v))')
    return runtime+s
desktop=optimize(base)
mobile=optimize(basemobile)
html=once(html,'world159-game-mobile.js.gz?v=189','world159-game-mobile.js.gz?v=190b')
html=once(html,'world159-game.js.gz?v=189','world159-game.js.gz?v=190b')
(site/"world159-preview.html").write_text(html)
(site/"world159-game.js").write_text(desktop)
(site/"world159-game.js.gz").write_bytes(gzip.compress(desktop.encode(),compresslevel=6,mtime=0))
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world190-protected.json").write_text(json.dumps(protected))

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

window.world190VisualProof=()=>{
 const stats=window.world190Stats;if(!stats)return null;
 const previous=window.world190Disable,priorAudit=window.world190Audit,originalRender=n.render;
 let result=null;
 n.render=function(scene,camera){
  if(result||scene!==c||camera!==a||!camera.userData.closedGarage130)return originalRender.call(n,scene,camera);
  window.world190Disable=true;window.world190Audit=false;
  originalRender.call(n,scene,camera);
  const beforeCalls=n.info.render.calls,beforeTris=n.info.render.triangles,prior=n.domElement.toDataURL("image/png");
  const omittedBefore=stats.omitted,auditBefore=stats.auditTriangles;
  window.world190Disable=false;window.world190Audit=true;
  originalRender.call(n,scene,camera);
  const afterCalls=n.info.render.calls,afterTris=n.info.render.triangles,post=n.domElement.toDataURL("image/png");
  stats.auditFrames++;
  result={samePixels:prior===post,priorLength:prior.length,postLength:post.length,beforeCalls,afterCalls,beforeTris,afterTris,omitted:stats.omitted-omittedBefore,audited:stats.auditTriangles-auditBefore,errors:stats.auditErrors}
 };
 try{window.world120Residence.liftTick145(0);return result??{samePixels:false,reason:"No closed-garage render available"}}
 finally{n.render=originalRender;window.world190Disable=previous;window.world190Audit=priorAudit}
};
'''

for variant,doc,desk,mob in [('baseline',basehtml,base,basemobile),('qa',html,desktop,mobile)]:
    name='world159-'+variant
    (site/(name+'.js')).write_text(desk+'\n'+hook)
    (site/(name+'.js.gz')).write_bytes(gzip.compress((desk+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'-mobile.js.gz')).write_bytes(gzip.compress((mob+'\n'+hook).encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game-mobile.js.gz',name+'-mobile.js.gz').replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))

Path("qa.mjs").write_text(r"""

import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import {createHash} from 'node:crypto';import zlib from 'node:zlib';import assert from 'node:assert/strict';

const rows=[],fixtures=[];
const percentile=(xs,p)=>{const a=[...xs].sort((x,y)=>x-y);return a[Math.max(0,Math.ceil(a.length*p)-1)]??null};
async function run(mobile,candidate){
 const device=mobile?'mobile-landscape':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?844:1000,height:mobile?390:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false,JSON.stringify(await q.evaluate("({error:window.boot47?.state?.error,stats:window.world181Stats})")));assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 if(candidate){assert.deepEqual(await q.evaluate("window.world181Stats"),{ws:true,towers:true});assert.equal(start.ready,true);assert.ok(Math.abs(full.gameMs-full.fullMs)<30);assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.preload.requested,mobile?8:0);assert.equal(full.preload.prepared,mobile?8:0);assert.equal(full.preload.attached,mobile?8:0);assert.equal(full.preload.failed,0)}
 // Equal settling period; initial load measurements above are not influenced.
 if(mobile)await q.evaluate("window.world188AuditRemaining=5");
 await q.frames(full.frame,18,90000);
 if(mobile){const a=await q.evaluate("window.world188Stats");assert.equal(a.lightAuditFrames,5);assert.ok(a.lightCacheHits>0);}

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=24,'twenty-four actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const visual=await q.evaluate("window.world181Visual()");const vehicle=await q.evaluate("window.world187VehicleQA()");
 const stats={device,variant,coastal,terrain,visual,vehicle,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 const partition=await q.evaluate("window.world184Stats");stats.partition=partition;
 assert.equal(partition.replayed,5);assert.equal(partition.misses,0);
 
 assert.equal(partition.codec,2);stats.render186=await q.evaluate("window.world186RenderStats");assert.ok(stats.render186.boxesBefore>stats.render186.boxesAfter);
 if(mobile){stats.gpu=await q.evaluate("window.world188Stats");assert.equal(stats.gpu.lightAuditFrames,5);assert.ok(stats.gpu.lightCacheHits>0);assert.equal(stats.gpu.warmFrames,0)}
 if(!mobile){assert.equal(await q.evaluate("typeof window.world188Stats"),"undefined");}
 stats.module=await q.evaluate("({transfer:window.__WORLD159_GZIP_TRANSFER_BYTES__,source:window.__WORLD159_GZIP_SOURCE_BYTES__,decompress:window.__WORLD159_GZIP_DECOMPRESS_MS__,import:window.__WORLD159_MODULE_IMPORT_MS__,importDone:window.__WORLD159_MODULE_IMPORT_DONE_MS__,stream:window.world189Boot??null,car:window.world189Stats??null})");
 if(candidate){assert.equal(stats.module.stream.bodyStream,true);assert.equal(stats.module.stream.fallback,false);assert.equal(stats.module.car.carBytes,11778688);assert.ok(stats.module.stream.sourceBytes>20000000);assert.ok(stats.module.stream.transferBytes>1000000);}
 if(candidate){
  stats.cull=await q.evaluate("({...window.world190Stats})");
  stats.pixelProof=await q.evaluate("window.world190VisualProof()");
  fs.writeFileSync('qa-results/performance190b.json',JSON.stringify([...rows,stats],null,2));
  assert.ok(stats.cull.registered>0,"no eligible display meshes registered");
  assert.ok(stats.cull.omitted>0,"nothing culled in actual movement");
  assert.ok(stats.pixelProof.priorLength>10000,"missing actual canvas proof");
  assert.equal(stats.pixelProof.samePixels,true,JSON.stringify(stats.pixelProof));
  assert.equal(stats.pixelProof.errors,0);
  assert.ok(stats.pixelProof.audited>0,"no real omitted triangles audited");
 }
 rows.push(stats);fs.writeFileSync('qa-results/performance190b.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage190B PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<1000,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[1]],[rows[2],rows[3]]]){
 assert.equal(trial.partition.replayed,ref.partition.replayed,"all original partition jobs replayed");
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.deepEqual(trial.visual,ref.visual,"district and tower instance matrices must exactly match");
 assert.deepEqual(trial.vehicle,ref.vehicle,"primary car mesh geometry and triangle indices must exactly match");
 assert.ok(trial.fullMs<=ref.fullMs*1.07,trial.device+" full load regression");
 assert.ok(trial.fps>=ref.fps*.99,trial.device+" movement FPS regression");
 assert.ok(trial.p95<=ref.p95*1.06,trial.device+" long-frame regression");
 assert.ok(trial.cpuP50<=ref.cpuP50*1.18,trial.device+" CPU frame regression");
 assert.ok(trial.triangles<ref.triangles*.94,trial.device+" exact culling must reduce actual submitted triangles by 6%");
 assert.ok(trial.calls<=ref.calls*1.22,"draw calls materially increased");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const variant of ['baseline','qa'])fs.rmSync('_site/world159-'+variant+'-mobile.js.gz',{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world190-protected.json','utf8')))){
 assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash,"protected asset changed")
}
assert.ok(rows[1].fps>=rows[0].fps*1.06||rows[3].fps>=rows[2].fps*1.06,"no meaningful real movement FPS gain");

console.log('STAGE190B_RELEASE_QA_PASSED');

""")
print("Stage190 candidate applied; publish only after actual browser and exact pixel checks")
