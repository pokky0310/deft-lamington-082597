from pathlib import Path
import gzip,json,hashlib
BASE_RUN=49267350317
LABEL="WORLD159 Stage197 — conservative hierarchical tile occlusion"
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
    s=once(s,"const world186RenderStats=", '\n// Conservative software hierarchical occlusion buffer. It never changes visibility,\n// transforms, geometry, shadows, materials or collisions, and applies only to the main camera.\nconst world197Stats={scans:0,solids:0,quads:0,frames:0,tiles:0,tested:0,rejected:0,savedTriangles:0,frameRejected:0,frameTriangles:0,prepareMs:0,peakPrepareMs:0};\nwindow.world197Stats=world197Stats;\nconst world197Cache=new WeakMap,world197Contexts=new WeakMap;\nfunction world197Opaque(o){\n const m=o.material;\n return o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&!o.morphTargetInfluences&&!o.userData.batchOriginal129&&!o.userData.batchProxy129&&o.frustumCulled&&m&&!Array.isArray(m)&&m.visible!==false&&!m.transparent&&m.opacity===1&&!m.alphaTest&&!m.alphaHash&&!m.alphaMap&&!m.displacementMap&&!m.clippingPlanes?.length&&m.depthWrite&&m.depthTest&&m.colorWrite&&!m.wireframe&&!m.stencilWrite&&!m.polygonOffset&&!m.alphaToCoverage&&(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshLambertMaterial||m.isMeshPhongMaterial)&&m.onBeforeCompile===A.Material.prototype.onBeforeCompile&&m.blending===A.NormalBlending&&m.depthFunc===A.LessEqualDepth;\n}\nfunction world197Visible(o,scene,cam){\n if(!o.layers.test(cam.layers))return false;\n let p=o;while(p&&p.visible!==false&&!cam.userData.skipRoots130?.has(p)&&p!==scene)p=p.parent;\n return p===scene\n}\n// A pair of actual coplanar triangles is accepted only if convex, sharing\n// precisely the diagonal; their union is a complete quad, never a guessed box.\nfunction world197Quads(o){\n if(!world197Opaque(o)||o.matrixWorld.determinant()<=0)return null;\n const g=o.geometry,p=g?.attributes?.position,ix=g?.index,n=ix?.count??p?.count??0;\n if(!p||n<6||n>1200||n%3||g.drawRange.start!==0||g.drawRange.count<n||g.groups.length>1)return null;\n const bb=g.boundingBox;if(bb){const e=o.matrixWorld.elements,dx=bb.max.x-bb.min.x,dy=bb.max.y-bb.min.y,dz=bb.max.z-bb.min.z;const radius=Math.max(Math.abs(e[0])*dx+Math.abs(e[4])*dy+Math.abs(e[8])*dz,Math.abs(e[1])*dx+Math.abs(e[5])*dy+Math.abs(e[9])*dz,Math.abs(e[2])*dx+Math.abs(e[6])*dy+Math.abs(e[10])*dz);if(radius<1.2)return null}\n const vertices=new Map,edges=new Map,tri=[],vec=new A.Vector3;\n function point(k){vec.fromBufferAttribute(p,k).applyMatrix4(o.matrixWorld);const a=vec.toArray();const key=a.join(\',\');let v=vertices.get(key);if(!v){v={a,id:vertices.size};vertices.set(key,v)}return v}\n const sub=(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];\n for(let i=0;i<n;i+=3){\n  const q=[point(ix?ix.getX(i):i),point(ix?ix.getX(i+1):i+1),point(ix?ix.getX(i+2):i+2)],normal=cross(sub(q[1].a,q[0].a),sub(q[2].a,q[0].a)),area=Math.hypot(...normal);\n  if(area<.75||!Number.isFinite(area))continue;\n  const t={q,normal:normal.map(v=>v/area),area,used:false};tri.push(t);\n  for(let j=0;j<3;j++){const a=q[j],b=q[(j+1)%3],key=Math.min(a.id,b.id)+\':\'+Math.max(a.id,b.id);const e=edges.get(key)||[];e.push({t,j});edges.set(key,e)}\n }\n const faces=[];\n for(const e of edges.values()){\n  if(e.length!==2)continue;\n  const [{t:a,j:i},{t:b,j:k}]=e;if(a.used||b.used||dot(a.normal,b.normal)<.99999999)continue;\n  const p0=a.q[i],p1=a.q[(i+1)%3],p2=a.q[(i+2)%3],p3=b.q[(k+2)%3];\n  if(b.q[k]!==p1||b.q[(k+1)%3]!==p0||p2===p3)continue;\n  if(Math.abs(dot(a.normal,sub(p3.a,p0.a)))>1e-6)continue;\n  const q=[p0.a,p3.a,p1.a,p2.a];\n  // Strict convexity preserves the exact union of both source triangles.\n  if(q.some((v,j)=>dot(cross(sub(q[(j+1)%4],v),sub(q[(j+2)%4],q[(j+1)%4])),a.normal)<=1e-8))continue;\n  if(a.area+b.area<3)continue;\n  faces.push({q,normal:a.normal});a.used=b.used=true\n }\n // Large unpaired opaque triangles are also valid occluders.\n for(const t of tri)if(!t.used&&t.area>=5)faces.push({q:t.q.map(v=>v.a),normal:t.normal});\n if(!faces.length)return null;\n return {o,g,position:p,index:ix,pVersion:p.version,iVersion:ix?.version,matrix:Array.from(o.matrixWorld.elements),faces}\n}\nfunction world197View(v,m){return [m[0]*v[0]+m[4]*v[1]+m[8]*v[2]+m[12],m[1]*v[0]+m[5]*v[1]+m[9]*v[2]+m[13],-(m[2]*v[0]+m[6]*v[1]+m[10]*v[2]+m[14])]}\nfunction world197Clip(q,z){\n const out=[];\n for(let i=0;i<q.length;i++){const a=q[i],b=q[(i+1)%q.length],inside=a[2]>=z,other=b[2]>=z;if(inside)out.push(a);if(inside!==other){const t=(z-a[2])/(b[2]-a[2]);out.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,z])}}\n return out\n}\nfunction world197Project(q,c){return [(q[0]/q[2]*c.sx-c.ox+1)*c.w*.5,(q[1]/q[2]*c.sy-c.oy+1)*c.h*.5,1/q[2]]}\nfunction world197Raster(q,c){\n q=world197Clip(q,c.near);if(q.length<3)return;\n const p=q.map(v=>world197Project(v,c));if(p.some(v=>!v.every(Number.isFinite)))return;\n let xmin=Infinity,xmax=-Infinity,ymin=Infinity,ymax=-Infinity;\n for(const v of p){xmin=Math.min(xmin,v[0]);xmax=Math.max(xmax,v[0]);ymin=Math.min(ymin,v[1]);ymax=Math.max(ymax,v[1])}\n // Only fully covered tiles of a real visible face qualify.\n const x0=Math.max(0,Math.ceil(xmin+.002)),x1=Math.min(c.w-1,Math.floor(xmax-1-.002)),y0=Math.max(0,Math.ceil(ymin+.002)),y1=Math.min(c.h-1,Math.floor(ymax-1-.002));\n if(x0>x1||y0>y1)return;\n let area=0;for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length];area+=a[0]*b[1]-a[1]*b[0]}if(Math.abs(area)<1e-6)return;\n const sign=area>0?1:-1,edges=[];\n for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length],dx=(b[0]-a[0])*sign,dy=(b[1]-a[1])*sign,len=Math.hypot(dx,dy);if(len<1e-8)continue;\n  const X=-dy,Y=dx,C=dy*a[0]-dx*a[1]+Math.min(0,X)+Math.min(0,Y)-.002*len;edges.push([X,Y,C]);\n }\n // Inverse perspective depth is affine over a planar face. Compute its\n // conservative minimum over a tile (farthest occluder) from the four corners.\n const a=p[0];let gx=0,gy=0,found=false;\n for(let i=1;i<p.length-1&&!found;i++){const b=p[i],d=p[i+1],bx=b[0]-a[0],by=b[1]-a[1],dx=d[0]-a[0],dy=d[1]-a[1],det=bx*dy-by*dx;\n  if(Math.abs(det)>1e-8){gx=((b[2]-a[2])*dy-(d[2]-a[2])*by)/det;gy=(bx*(d[2]-a[2])-dx*(b[2]-a[2]))/det;found=true}}\n if(!found||!Number.isFinite(gx+gy))return;\n const add=a[2]-gx*a[0]-gy*a[1]+Math.min(0,gx)+Math.min(0,gy)-1e-7;\n const depth=c.levels[0];\n for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){let ok=true;for(const e of edges)if(e[0]*x+e[1]*y+e[2]<0){ok=false;break}if(ok){const iz=gx*x+gy*y+add;if(iz>0){const i=y*c.w+x,z=1/iz+.025;if(z<depth[i])depth[i]=z}}}\n}\nfunction world197Prepare(scene,cam){\n const root=scene.children.find(o=>o.name==="CLIFF RESIDENCE V84 / WORLD120");\n if(!root||!cam.isPerspectiveCamera)return null;\n if(cam.projectionMatrix.elements[3]!==0||cam.projectionMatrix.elements[7]!==0||cam.projectionMatrix.elements[11]!==-1)return null;\n const begin=performance.now();let record=world197Cache.get(root);\n if(!record){\n  record={list:[],ready:false};world197Cache.set(root,record);\n  if(!window.boot47?.state?.done){world197Cache.delete(root);return null}\n  const queue=[];root.traverse(o=>{if(o.isMesh)queue.push(o)});let index=0;\n  const scan=()=>{const deadline=performance.now()+8;while(index<queue.length&&performance.now()<deadline){const d=world197Quads(queue[index++]);if(d)record.list.push(d)}\n   if(index<queue.length){setTimeout(scan,0);return}\n   record.ready=true;world197Stats.scans++;world197Stats.solids=record.list.length;world197Stats.quads=record.list.reduce((s,r)=>s+r.faces.length,0);\n  };\n  setTimeout(scan,0)\n }\n if(!record.ready)return null;\n const me=cam.matrixWorld.elements,eye=[me[12],me[13],me[14]],m=cam.matrixWorldInverse.elements,pr=cam.projectionMatrix.elements;\n const c={m,w:64,h:32,near:Math.max(cam.near+.015,.02),sx:pr[0],sy:pr[5],ox:pr[8],oy:pr[9],levels:[],eye};\n let w=c.w,h=c.h;while(w>=1&&h>=1){const l=new Float64Array(w*h);l.fill(Infinity);c.levels.push(l);w>>=1;h>>=1}\n for(const b of record.list){\n  const o=b.o;\n  if(o.geometry!==b.g||o.geometry.attributes.position!==b.position||b.position.version!==b.pVersion||o.geometry.index!==b.index||b.index?.version!==b.iVersion||!world197Opaque(o)||!world197Visible(o,scene,cam)||!b.matrix.every((v,i)=>v===o.matrixWorld.elements[i]))continue;\n  const e=o.matrixWorld.elements;if((e[12]-eye[0])**2+(e[13]-eye[1])**2+(e[14]-eye[2])**2>40**2)continue;\n  if(cam.userData.fast127){const b=o.geometry.boundingSphere;if(!b)continue;const e=o.matrixWorld.elements,x=e[0]*b.center.x+e[4]*b.center.y+e[8]*b.center.z+e[12]-eye[0],y=e[1]*b.center.x+e[5]*b.center.y+e[9]*b.center.z+e[13]-eye[1],z=e[2]*b.center.x+e[6]*b.center.y+e[10]*b.center.z+e[14]-eye[2],D=x*x+y*y+z*z,r=b.radius*o.matrixWorld.getMaxScaleOnAxis();if(D>2025&&r*r<D*cam.userData.fast127)continue}\n  const side=o.material.side;\n  for(const f of b.faces){const a=f.q[0],n=f.normal,front=(eye[0]-a[0])*n[0]+(eye[1]-a[1])*n[1]+(eye[2]-a[2])*n[2];\n   if(side===A.FrontSide&&front<=1e-5||side===A.BackSide&&front>=-1e-5)continue;\n   world197Raster(f.q.map(v=>world197View(v,m)),c)\n  }\n }\n const l=c.levels[0];world197Stats.tiles=0;for(const x of l)if(Number.isFinite(x))world197Stats.tiles++;\n for(let i=1;i<c.levels.length;i++){const src=c.levels[i-1],dst=c.levels[i],pw=c.w>>(i-1),dw=pw>>1,dh=c.h>>i;for(let y=0;y<dh;y++)for(let x=0;x<dw;x++){const j=y*2*pw+x*2;dst[y*dw+x]=Math.max(src[j],src[j+1],src[j+pw],src[j+pw+1])}}\n world197Stats.frames++;world197Stats.frameRejected=0;world197Stats.frameTriangles=0;const ms=performance.now()-begin;world197Stats.prepareMs+=ms;world197Stats.peakPrepareMs=Math.max(world197Stats.peakPrepareMs,ms);\n return c\n}\n// Query the complete projected AABB. Every covered tile must have a proven\n// closer opaque depth; partial tiles/windows/doorways fail open.\nfunction world197Occluded(o,c){\n if(!c||!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||o.morphTargetInfluences||!o.frustumCulled)return false;\n const m=o.material,g=o.geometry,b=g?.boundingBox;\n if(!b||!m||Array.isArray(m)||m.depthTest!==true||m.stencilWrite||m.displacementMap||m.onBeforeCompile!==A.Material.prototype.onBeforeCompile||m.depthFunc!==A.LessEqualDepth||g.attributes.position?.isInstancedBufferAttribute)return false;\n const nt=(g.index?.count??g.attributes.position?.count??0)/3;if(nt<24)return false;\n const e=o.matrixWorld.elements,v=c.m;\n const cx=(b.min.x+b.max.x)*.5,cy=(b.min.y+b.max.y)*.5,cz=(b.min.z+b.max.z)*.5,hx=(b.max.x-b.min.x)*.5,hy=(b.max.y-b.min.y)*.5,hz=(b.max.z-b.min.z)*.5;\n const center=[e[0]*cx+e[4]*cy+e[8]*cz+e[12],e[1]*cx+e[5]*cy+e[9]*cz+e[13],e[2]*cx+e[6]*cy+e[10]*cz+e[14]];\n const half=[Math.abs(e[0])*hx+Math.abs(e[4])*hy+Math.abs(e[8])*hz,Math.abs(e[1])*hx+Math.abs(e[5])*hy+Math.abs(e[9])*hz,Math.abs(e[2])*hx+Math.abs(e[6])*hy+Math.abs(e[10])*hz];\n const base=world197View(center,v),a=[v[0]*half[0],v[1]*half[0],-v[2]*half[0]],d=[v[4]*half[1],v[5]*half[1],-v[6]*half[1]],f=[v[8]*half[2],v[9]*half[2],-v[10]*half[2]];\n const near=base[2]-Math.abs(a[2])-Math.abs(d[2])-Math.abs(f[2]);\n if(!Number.isFinite(near)||near<=c.near+.05)return false;\n let loX=Infinity,hiX=-Infinity,loY=Infinity,hiY=-Infinity;\n for(let k=0;k<8;k++){const x=k&1?1:-1,y=k&2?1:-1,z=k&4?1:-1,D=base[2]+x*a[2]+y*d[2]+z*f[2],px=((base[0]+x*a[0]+y*d[0]+z*f[0])/D*c.sx-c.ox+1)*c.w*.5,py=((base[1]+x*a[1]+y*d[1]+z*f[1])/D*c.sy-c.oy+1)*c.h*.5;loX=Math.min(loX,px);hiX=Math.max(hiX,px);loY=Math.min(loY,py);hiY=Math.max(hiY,py)}\n if(!Number.isFinite(loX+hiX+loY+hiY)||hiX<0||hiY<0||loX>=c.w||loY>=c.h)return false;\n let x0=Math.max(0,Math.floor(loX-.003)),x1=Math.min(c.w-1,Math.floor(hiX+.003)),y0=Math.max(0,Math.floor(loY-.003)),y1=Math.min(c.h-1,Math.floor(hiY+.003)),level=0;\n // Coarser enclosing cells can only turn a valid rejection into a fail-open.\n while(level+1<c.levels.length&&(x1-x0>5||y1-y0>5)){x0>>=1;x1>>=1;y0>>=1;y1>>=1;level++}\n const buf=c.levels[level],width=c.w>>level;world197Stats.tested++;\n for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++)if(!(buf[y*width+x]+.05<near))return false;\n world197Stats.rejected++;world197Stats.frameRejected++;world197Stats.savedTriangles+=nt;world197Stats.frameTriangles+=nt;return true\n}\n\n'+"const world186RenderStats=")
    s=once(s,"zQ.apply(this,P);const D=P[2];","zQ.apply(this,P);const D=P[2];if(D?.userData.world159Residence65)world197Contexts.set(D,world197Prepare(c,D));")
    s=once(s,"(P.userData.closedGarage130||P.userData.world159Residence65)&&A.frustumCulled&&world186OutsideBox(A,W))){","(P.userData.closedGarage130||P.userData.world159Residence65)&&A.frustumCulled&&world186OutsideBox(A,W))&&!(P.userData.world159Residence65&&world197Occluded(A,world197Contexts.get(P)))){")
    return s
desktop=base;mobile=optimize(basemobile)
html=once(html,"world159-game-mobile.js.gz?v=189","world159-game-mobile.js.gz?v=197")
(site/"world159-game-mobile.js.gz").write_bytes(gzip.compress(mobile.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
protected={n:hashlib.sha256((site/n).read_bytes()).hexdigest() for n in ["world159-assets.js","assets/world184-partitions-mobile.bin.gz","assets/world184-partitions-desktop.bin.gz"]}
Path("world191-protected.json").write_text(json.dumps(protected))
# QA-only hooks. Real player and real camera, deterministic safe start and
# a collision-checked walk. No test teleportation in the published modules.
house=r"""
window.world197TurnQA=()=>{sT+=Math.PI/2;PB.camera(1);return true};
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
 for(const floor of [0,4])for(const shot of ['start','moving','side']){
  const name='floor_'+floor+'_'+shot+'.png',a=pixels('qa-results/mobile-baseline/'+name),b=pixels('qa-results/mobile-candidate/'+name);
  assert.equal(a.w,b.w);assert.equal(a.h,b.h);
  let sum=0,big=0;for(let i=0;i<a.w*a.h;i++){let max=0;for(let k=0;k<3;k++){const d=Math.abs(a.out[i*a.channels+k]-b.out[i*b.channels+k]);sum+=d;max=Math.max(max,d)}if(max>35)big++}
  results.push({name,mean:sum/(a.w*a.h*3),changed:big/(a.w*a.h)});
 }
 fs.writeFileSync('qa-results/visual197.json',JSON.stringify(results,null,2));console.log('WORLD197 VISUAL',JSON.stringify(results));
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
 const report={variant,loadMs:full.fullMs,signature:full.signature,rooms:[]};
 for(const floor of [0,4]){
   const spawn=await q.evaluate("window.world191HouseQA("+floor+")");assert.equal(spawn.active,true,JSON.stringify(spawn));
   await q.frames((await q.call('state')).frame,5,90000);
   if(candidate&&floor===0){const limit=Date.now()+60000;while(!(await q.evaluate("window.world197Stats.scans>0&&window.world197Stats.frames>0"))&&Date.now()<limit)await new Promise(r=>setTimeout(r,350));assert.ok(await q.evaluate("window.world197Stats.solids>0&&window.world197Stats.frames>0"),"occlusion index not ready")}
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
   if(candidate)room.occlusion=await q.evaluate('window.world197Stats');report.rooms.push(room);await q.shot('floor_'+floor+'_moving');console.log("WORLD191 ROOM",JSON.stringify(room));
   await q.evaluate("window.world197TurnQA()");await q.frames((await q.call('state')).frame,3,90000);await q.shot('floor_'+floor+'_side');
 }
 rows.push(report);fs.writeFileSync('qa-results/performance197.json',JSON.stringify(rows,null,2));
 });
}
await run(false);await run(true);
const [ref,test]=rows;
assert.deepEqual(test.signature,ref.signature);
visualAudit();
assert.ok(test.loadMs<=ref.loadMs*1.03,'full load regression');
for(let i=0;i<2;i++){const a=ref.rooms[i],b=test.rooms[i];assert.deepEqual(b.begin.route,a.begin.route,"route changed");assert.equal(a.ratio,b.ratio,'render resolution changed');assert.ok(b.fps>=a.fps*.995,'FPS regression floor '+a.floor);assert.ok(b.p95<=a.p95*1.03,'frame spike regression floor '+a.floor)}
assert.ok(test.rooms.some((b,i)=>b.fps>=ref.rooms[i].fps*1.08),'no meaningful indoor FPS improvement');assert.ok(test.rooms.every(r=>r.occlusion.solids>0&&r.occlusion.rejected>0),'no proven hidden geometry rejected');assert.ok(test.rooms.every((b,i)=>b.triangles<=ref.rooms[i].triangles*.90),'insufficient triangle reduction');
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html','-mobile.js.gz'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
for(const [name,hash] of Object.entries(JSON.parse(fs.readFileSync('world191-protected.json','utf8'))))assert.equal(createHash('sha256').update(fs.readFileSync('_site/'+name)).digest('hex'),hash);
console.log('STAGE197_RELEASE_QA_PASSED');
""")
print("Stage197 candidate applied — conservative multi-face tile occlusion")
