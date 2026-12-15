from pathlib import Path
import gzip,json,hashlib
BASE_RUN=49267350317
LABEL="WORLD159 Stage196 — screen-space render-only triangle LOD"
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
    s=once(s,"const world186RenderStats=", '\n// Screen-space, render-only LOD: original vertex positions, collisions and game objects stay unchanged.\nconst world196Stats={scheduled:false,ready:false,meshes:0,eligible:0,unique:0,levels:0,sourceTriangles:0,levelTriangles:0,indexBytes:0,buildMs:0,workerFailures:0,draws:0,saved:0,peakLevelError:0,frameDraws:0,frameSaved:0};\nwindow.world196Stats=world196Stats;\nconst world196Objects=new WeakMap;let world196Center,world196Eye;\nfunction world196WorkerMain(){\n function simplify(r){\n  const {p,ix,id}=r,n=p.length/3,nt=(ix?ix.length:n)/3;\n  let lo=[Infinity,Infinity,Infinity],hi=[-Infinity,-Infinity,-Infinity];\n  for(let i=0;i<p.length;i++){let a=i%3;lo[a]=Math.min(lo[a],p[i]);hi[a]=Math.max(hi[a],p[i])}\n  const span=Math.max(...hi.map((v,i)=>v-lo[i]));if(!(span>0&&Number.isFinite(span)))return {id,levels:[]};\n  const levels=[];\n  for(const steps of [8,16,32]){\n   const side=steps+2,c=steps/span,remap=new Uint32Array(n),cells=new Map;\n   let maxErr=0;\n   for(let i=0;i<n;i++){\n    let j=i*3,k=Math.floor((p[j]-lo[0])*c)+side*(Math.floor((p[j+1]-lo[1])*c)+side*Math.floor((p[j+2]-lo[2])*c));\n    let v=cells.get(k);if(v===undefined){v=i;cells.set(k,v)}remap[i]=v;\n    const q=v*3,dx=p[j]-p[q],dy=p[j+1]-p[q+1],dz=p[j+2]-p[q+2];maxErr=Math.max(maxErr,dx*dx+dy*dy+dz*dz)\n   }\n   const Type=n<=65536?Uint16Array:Uint32Array,out=new Type(nt*3),seen=new Set;let w=0;\n   for(let i=0;i<nt*3;i+=3){\n    let a=remap[ix?ix[i]:i],b=remap[ix?ix[i+1]:i+1],d=remap[ix?ix[i+2]:i+2];\n    if(a===b||b===d||d===a)continue;\n    // Preserve winding, remove only identical oriented triangles.\n    if(b<a&&b<d){let t=a;a=b;b=d;d=t}else if(d<a&&d<b){let t=a;a=d;d=b;b=t}\n    const key=n<=200000?a*n*n+b*n+d:a+\',\'+b+\',\'+d;\n    if(seen.has(key))continue;seen.add(key);out[w++]=a;out[w++]=b;out[w++]=d;\n   }\n   // Never replace the entire silhouette with an empty geometry.\n   if(w>=12&&w<nt*3*.75&&(!levels.length||w>levels.at(-1).index.length*1.10))levels.push({index:out.slice(0,w),error:Math.sqrt(maxErr)})\n  }\n  return {id,levels}\n }\n self.onmessage=e=>{\n  const started=performance.now(),results=[],transfers=[];\n  for(const r of e.data){try{const q=simplify(r);for(const l of q.levels)transfers.push(l.index.buffer);results.push(q)}catch(_){results.push({id:r.id,levels:[],failed:true})}}\n  self.postMessage({results,ms:performance.now()-started},transfers)\n }\n}\nfunction world196MaterialOK(m){\n return m&&!Array.isArray(m)&&m.visible!==false&&m.flatShading===true&&!m.transparent&&!m.wireframe&&!m.alphaTest&&!m.displacementMap&&!m.skeleton&&!m.vertexColors&&!m.clippingPlanes?.length\n}\nfunction world196Schedule(root,model){\n if(world196Stats.scheduled)return;world196Stats.scheduled=true;\n const begin=()=>{\n  if(!window.boot47?.state?.done){setTimeout(begin,250);return}\n  if(typeof Worker!=="function"){world196Stats.ready=true;world196Stats.workerFailures++;return}\n  try{\n   const groups=new Map;\n   model.traverse(o=>{\n    if(!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh)return;world196Stats.meshes++;\n    const g=o.geometry,m=o.material,p=g?.attributes.position,nt=(g?.index?.count??p?.count??0)/3;\n    if(!g||!p||nt<180||!Number.isInteger(nt)||nt>250000||p.itemSize!==3||p.isInterleavedBufferAttribute||p.normalized||!(p.array instanceof Float32Array)||Object.keys(g.attributes).length!==1||Object.keys(g.morphAttributes).length||g.groups.length>1||g.drawRange.start!==0||g.drawRange.count<nt*3||!world196MaterialOK(m))return;\n    world196Stats.eligible++;\n    let r=groups.get(g);if(!r){if(!g.boundingSphere)g.computeBoundingSphere();if(!g.boundingSphere||!Number.isFinite(g.boundingSphere.radius))return;r={g,p,objects:[],nt,levels:[]};groups.set(g,r)}\n    r.objects.push(o);\n   });\n   const records=[...groups.values()].sort((a,b)=>b.nt*b.objects.length-a.nt*a.objects.length);\n   world196Stats.unique=records.length;world196Stats.sourceTriangles=records.reduce((s,r)=>s+r.nt*r.objects.length,0);\n   const workerURL=URL.createObjectURL(new Blob(["("+world196WorkerMain.toString()+")()"],{type:"text/javascript"})),worker=new Worker(workerURL);URL.revokeObjectURL(workerURL);\n   let cursor=0,pending=0,closed=false;\n   const finish=()=>{if(closed)return;closed=true;worker.terminate();world196Stats.ready=true};\n   worker.onerror=()=>{world196Stats.workerFailures++;finish()};\n   function feed(){\n    if(closed)return;\n    if(cursor===records.length){if(!pending)finish();return}\n    const jobs=[],transfer=[];\n    let bytes=0;\n    while(cursor<records.length&&jobs.length<24&&bytes<5e6){\n     const id=cursor++,r=records[id],p=r.p.array.slice(),ix=r.g.index?.array.slice()??null;\n     jobs.push({id,p,ix});transfer.push(p.buffer);bytes+=p.byteLength;if(ix){transfer.push(ix.buffer);bytes+=ix.byteLength}\n    }\n    pending++;worker.postMessage(jobs,transfer)\n   }\n   worker.onmessage=e=>{\n    if(closed)return;\n    try{\n     world196Stats.buildMs+=e.data.ms;\n     for(const x of e.data.results){\n      const r=records[x.id];if(x.failed)world196Stats.workerFailures++;\n      for(const l of x.levels){\n       if(world196Stats.indexBytes+l.index.byteLength>16*1024*1024)continue;\n       const geo=new A.BufferGeometry;geo.setAttribute("position",r.p);geo.setIndex(new A.BufferAttribute(l.index,1));geo.boundingSphere=r.g.boundingSphere.clone();geo.boundingBox=r.g.boundingBox?.clone()??null;\n       r.levels.push({geo,error:l.error,saved:r.nt-l.index.length/3});world196Stats.levels++;world196Stats.levelTriangles+=l.index.length/3;world196Stats.indexBytes+=l.index.byteLength;\n      }\n      if(r.levels.length)for(const o of r.objects)world196Objects.set(o,r)\n     }\n     pending--;feed();\n    }catch(_){world196Stats.workerFailures++;finish()}\n   };\n   feed();feed();\n  }catch(_){world196Stats.workerFailures++;world196Stats.ready=true}\n };\n setTimeout(begin,250)\n}\nfunction world196RenderGeometry(o,cam,manager){\n const r=world196Objects.get(o),g=o.geometry;\n if(!r||r.g!==g||r.p!==g.attributes.position||!world196MaterialOK(o.material))return manager.update(o);\n const sphere=g.boundingSphere,scale=o.matrixWorld.getMaxScaleOnAxis();\n if(!world196Center){world196Center=new A.Vector3;world196Eye=new A.Vector3}world196Center.copy(sphere.center).applyMatrix4(o.matrixWorld);world196Eye.setFromMatrixPosition(cam.matrixWorld);\n const distance=world196Eye.distanceTo(world196Center),near=distance-sphere.radius*scale;\n // Never simplify objects within reach; compare error in actual framebuffer pixels.\n if(near<2.25||!cam.isPerspectiveCamera)return manager.update(o);\n const focal=cam.projectionMatrix.elements[5]*n.domElement.height*.5;\n for(const l of r.levels){\n  const error=l.error*scale*focal/near;\n  if(error>1.20)continue;\n  o.geometry=l.geo;\n  try{const result=manager.update(o);world196Stats.draws++;world196Stats.saved+=l.saved;world196Stats.frameDraws++;world196Stats.frameSaved+=l.saved;world196Stats.peakLevelError=Math.max(world196Stats.peakLevelError,error);return result}\n  finally{o.geometry=g}\n }\n return manager.update(o)\n}\n\n'+"const world186RenderStats=")
    s=once(s,'s.loaded=!0,I.textContent="車両 "+s.models.length','s.loaded=!0,world196Schedule(P,D.scene),I.textContent="車両 "+s.models.length')
    s=once(s,"closed:!!z}}(D))};const TQ=","closed:!!z}}(D));world196Stats.frameDraws=0;world196Stats.frameSaved=0};const TQ=")
    s=once(s,"function dA(A,P,D,v){if(!1===A.visible||P.userData.skipRoots130?.has(A))return;","function dA(A,P,D,v){if(!1===A.visible||P.userData.skipRoots130?.has(A))return;const world196Cam=P;")
    anchor=s.index("world186OutsideBox(A,W)",s.index("function dA(A,P,D,v){")); at=s.index("const P=wA.update(A),g=A.material;",anchor)
    print("render selection anchor",s[anchor-130:at+70][:1200], "distance",at-anchor)
    assert at-anchor<500
    s=s[:at]+s[at:].replace("const P=wA.update(A),g=A.material;","const P=world196Cam.userData.world159Residence65?world196RenderGeometry(A,world196Cam,wA):wA.update(A),g=A.material;",1)
    return s
desktop=base;mobile=optimize(basemobile)
html=once(html,"world159-game-mobile.js.gz?v=189","world159-game-mobile.js.gz?v=196")
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world196-protected.json").write_text(json.dumps(protected))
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
 if(candidate){const end=Date.now()+90000;while(!(await q.evaluate("window.world196Stats.ready"))&&Date.now()<end)await new Promise(r=>setTimeout(r,500));report.lod=await q.evaluate("window.world196Stats");console.log("WORLD196 LOD INVENTORY",JSON.stringify(report.lod));assert.ok(report.lod.ready&&report.lod.levels>0,"LOD preparation failed")}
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
   if(candidate)room.lod=await q.evaluate('window.world196Stats');report.rooms.push(room);await q.shot('floor_'+floor+'_moving');console.log("WORLD191 ROOM",JSON.stringify(room));
 }
 rows.push(report);fs.writeFileSync('qa-results/performance196.json',JSON.stringify(rows,null,2));
 });
}
await run(true);await run(false);
const [test,ref]=rows;
assert.deepEqual(test.signature,ref.signature);
assert.ok(test.loadMs<=ref.loadMs*1.05,'full load regression');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.ok(b.fps>=a.fps*.99,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.05,'frame spike regression floor '+a.floor)}
assert.ok(test.rooms.some((b,i)=>b.fps>=ref.rooms[i].fps*1.05),"no meaningful indoor FPS improvement");assert.ok(test.rooms.every((r,i)=>r.triangles<=ref.rooms[i].triangles*.85),"insufficient triangle reduction");assert.ok(test.rooms.every(r=>r.lod.draws>0),"LOD never rendered");
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world196-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE196_RELEASE_QA_PASSED');
""")
print("Stage196 candidate applied — background screen-space index LOD")
