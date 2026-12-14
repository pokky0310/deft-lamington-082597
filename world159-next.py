from pathlib import Path
import gzip,json,hashlib
BASE_RUN=49267350317
LABEL="WORLD159 Stage192 — conservative solid-wall occlusion for residence"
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
    s=once(s,"const world186RenderStats=",'\nconst world192OcclusionStats={scans:0,solids:0,active:0,frames:0,tests:0,rejects:0};window.world192OcclusionStats=world192OcclusionStats;\nconst world192HouseSolids=new WeakMap,world192Contexts=new WeakMap;\nfunction world192Opaque(o){\n const m=o.material;\n return o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&!o.morphTargetInfluences&&!o.userData.batchOriginal129&&!o.userData.batchProxy129&&o.frustumCulled&&m&&!Array.isArray(m)&&m.visible!==false&&!m.transparent&&m.opacity===1&&!m.alphaTest&&!m.alphaHash&&!m.alphaMap&&!m.displacementMap&&!m.clippingPlanes?.length&&m.depthWrite&&m.depthTest&&m.colorWrite&&!m.wireframe&&(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshLambertMaterial||m.isMeshPhongMaterial)&&m.onBeforeCompile===A.Material.prototype.onBeforeCompile\n}\n// Accept only closed rectangular cuboids with six fully covered faces and\n// outward winding. Every original position and triangle is examined. No\n// guesses based on object names, rooms or artist bounding boxes.\nfunction world192VerifySolid(o){\n if(!world192Opaque(o))return null;\n const g=o.geometry,p=g?.attributes?.position,ix=g?.index;\n if(!p||(ix?ix.count:p.count)!==36||g.drawRange.start!==0||g.drawRange.count<36)return null;\n const vv=new A.Vector3,points=[],lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];\n for(let i=0;i<36;i++){\n  vv.fromBufferAttribute(p,ix?ix.getX(i):i).applyMatrix4(o.matrixWorld);\n  const q=vv.toArray();points.push(q);\n  for(let j=0;j<3;j++){lo[j]=Math.min(lo[j],q[j]);hi[j]=Math.max(hi[j],q[j])}\n }\n const d=hi.map((v,i)=>v-lo[i]),big=[...d].sort((a,b)=>b-a);\n if(big[0]<2||big[1]<1.2||big[2]>.95||big[2]<.015)return null;\n const eps=.00005;\n if(points.some(v=>v.some((x,i)=>Math.min(Math.abs(x-lo[i]),Math.abs(x-hi[i]))>eps)))return null;\n const masks=Array.from({length:6},()=>[]);\n for(let i=0;i<36;i+=3){\n  const q=points.slice(i,i+3),axis=[0,1,2].find(a=>q.every(v=>Math.abs(v[a]-q[0][a])<eps));\n  if(axis===undefined)return null;\n  const side=Math.abs(q[0][axis]-hi[axis])<eps?1:0,u=(axis+1)%3,v=(axis+2)%3;\n  const cr=(q[1][u]-q[0][u])*(q[2][v]-q[0][v])-(q[1][v]-q[0][v])*(q[2][u]-q[0][u]);\n  if(Math.abs(Math.abs(cr)-d[u]*d[v])>eps*Math.max(1,d[u]*d[v])||((cr>0)!==!!side))return null;\n  const mask=q.reduce((m,x)=>m|(1<<((Math.abs(x[u]-hi[u])<eps?1:0)+(Math.abs(x[v]-hi[v])<eps?2:0))),0);\n  if(![7,11,13,14].includes(mask))return null;\n  masks[2*axis+side].push(mask)\n }\n if(masks.some(m=>m.length!==2||m[0]===m[1]||(m[0]|m[1])!==15||![6,9].includes(m[0]&m[1])))return null;\n return {o,geometry:g,lo,hi,matrix:Array.from(o.matrixWorld.elements)}\n}\nfunction world192Prepare(scene,cam){\n if(!cam.userData.world159Residence65)return null;\n const root=scene.children.find(o=>o.name==="CLIFF RESIDENCE V84 / WORLD120");\n if(!root)return null;\n let list=world192HouseSolids.get(root);\n if(!list){list=[];root.traverse(o=>{const b=world192VerifySolid(o);if(b)list.push(b)});world192HouseSolids.set(root,list);world192OcclusionStats.scans++;world192OcclusionStats.solids=list.length}\n const me=cam.matrixWorld.elements,eye=[me[12],me[13],me[14]],faces=[];\n for(const b of list){\n   const o=b.o;if(o.geometry!==b.geometry||!world192Opaque(o)||!o.layers.test(cam.layers)||!b.matrix.every((v,i)=>v===o.matrixWorld.elements[i]))continue;\n   let p=o;while(p&&p.visible!==false&&!cam.userData.skipRoots130?.has(p)&&p!==scene)p=p.parent;\n   if(p!==scene)continue;\n   const {lo,hi}=b;\n   for(let axis=0;axis<3;axis++){\n    const u=(axis+1)%3,v=(axis+2)%3;if(hi[u]-lo[u]<1.15||hi[v]-lo[v]<1.15)continue;\n    const side=eye[axis]<lo[axis]?-1:eye[axis]>hi[axis]?1:0;if(!side)continue;\n    const plane=side<0?lo[axis]:hi[axis],dist=Math.abs(eye[axis]-plane);if(dist<.1||dist>30)continue;\n    const cx=(lo[u]+hi[u])*.5,cy=(lo[v]+hi[v])*.5,score=(hi[u]-lo[u])*(hi[v]-lo[v])/(dist*dist+(eye[u]-cx)**2+(eye[v]-cy)**2);\n    faces.push({o,axis,u,v,side,plane,loU:lo[u]+.035,hiU:hi[u]-.035,loV:lo[v]+.035,hiV:hi[v]-.035,score})\n   }\n }\n faces.sort((a,b)=>b.score-a.score);faces.length=Math.min(faces.length,16);\n world192OcclusionStats.active=faces.length;world192OcclusionStats.frames++;\n return {eye,faces,house:root}\n}\nfunction world192Occluded(o,ctx){\n if(!ctx||!ctx.faces.length||!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||o.morphTargetInfluences||!o.frustumCulled||Array.isArray(o.material)||o.material?.displacementMap||o.material?.onBeforeCompile!==A.Material.prototype.onBeforeCompile)return false;\n // Only residence meshes qualify. Keep all outdoor scene objects untouched.\n let root=o;while(root.parent&&root.parent!==ctx.house&&root!==ctx.house)root=root.parent;\n if(root!==ctx.house&&root.parent!==ctx.house)return false;\n const b=o.geometry?.boundingBox;if(!b)return false;\n const e=o.matrixWorld.elements,cx=(b.min.x+b.max.x)*.5,cy=(b.min.y+b.max.y)*.5,cz=(b.min.z+b.max.z)*.5,hx=(b.max.x-b.min.x)*.5,hy=(b.max.y-b.min.y)*.5,hz=(b.max.z-b.min.z)*.5;\n const center=[e[0]*cx+e[4]*cy+e[8]*cz+e[12],e[1]*cx+e[5]*cy+e[9]*cz+e[13],e[2]*cx+e[6]*cy+e[10]*cz+e[14]];\n const half=[Math.abs(e[0])*hx+Math.abs(e[4])*hy+Math.abs(e[8])*hz,Math.abs(e[1])*hx+Math.abs(e[5])*hy+Math.abs(e[9])*hz,Math.abs(e[2])*hx+Math.abs(e[6])*hy+Math.abs(e[10])*hz];\n if(!center.every(Number.isFinite)||!half.every(Number.isFinite))return false;\n const eye=ctx.eye;\n for(const f of ctx.faces){\n  if(f.o===o)continue;\n  const {axis,u,v,side,plane}=f;\n  // All eight corners behind the same opaque rectangle. Since the\n  // rectangle\'s shadow volume is convex, this proves whole-mesh occlusion.\n  if(side<0?center[axis]-half[axis]<=plane+.035:center[axis]+half[axis]>=plane-.035)continue;\n  let ok=true;world192OcclusionStats.tests++;\n  for(const k of [-1,1]){\n   const t=(plane-eye[axis])/(center[axis]+k*half[axis]-eye[axis]);\n   if(!(t>0&&t<1)){ok=false;break}\n   const u0=eye[u]+t*(center[u]-half[u]-eye[u]),u1=eye[u]+t*(center[u]+half[u]-eye[u]);\n   const v0=eye[v]+t*(center[v]-half[v]-eye[v]),v1=eye[v]+t*(center[v]+half[v]-eye[v]);\n   if(u0<f.loU||u1>f.hiU||v0<f.loV||v1>f.hiV){ok=false;break}\n  }\n  if(ok){world192OcclusionStats.rejects++;return true}\n }\n return false\n}\n'+ "const world186RenderStats=")
    s=once(s,"zQ.apply(this,P);const D=P[2];","zQ.apply(this,P);const D=P[2];if(D?.userData.world159Residence65)world192Contexts.set(D,world192Prepare(c,D));")
    s=once(s,"(P.userData.closedGarage130||P.userData.world159Residence65)&&A.frustumCulled&&world186OutsideBox(A,W))){","(P.userData.closedGarage130||P.userData.world159Residence65)&&A.frustumCulled&&world186OutsideBox(A,W))&&!(P.userData.world159Residence65&&world192Occluded(A,world192Contexts.get(P)))){")
    return s
desktop=base;mobile=optimize(basemobile)
html=once(html,"world159-game-mobile.js.gz?v=189","world159-game-mobile.js.gz?v=192")
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world191-protected.json").write_text(json.dumps(protected))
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
   if(candidate)room.occlusion=await q.evaluate('window.world192OcclusionStats');report.rooms.push(room);await q.shot('floor_'+floor+'_moving');console.log("WORLD191 ROOM",JSON.stringify(room));
 }
 rows.push(report);fs.writeFileSync('qa-results/performance192.json',JSON.stringify(rows,null,2));
 });
}
await run(false);await run(true);
const [ref,test]=rows;
assert.deepEqual(test.signature,ref.signature);
assert.ok(test.loadMs<=ref.loadMs*1.05,'full load regression');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.ok(b.fps>=a.fps*.99,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.05,'frame spike regression floor '+a.floor)}
assert.ok(test.rooms.some((b,i)=>b.fps>=ref.rooms[i].fps*1.05),'no meaningful indoor FPS improvement');assert.ok(test.rooms.every(r=>r.occlusion.solids>0&&r.occlusion.rejects>0),'no proven hidden geometry rejected');
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world191-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE192_RELEASE_QA_PASSED');
""")
print("Stage191 candidate applied — exact rendering and collision broad phase")
