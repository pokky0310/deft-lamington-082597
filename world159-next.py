from pathlib import Path
import gzip,base64,re,hashlib
BASE_RUN=49105111870
LABEL="WORLD159 Stage180 — exact cached collision axes and conservative garage mesh culling"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Preserve the exact 11.8MB primary GLB, but avoid parsing and decoding a 15.7MB
# base64 literal in the normal compressed runtime. Fetch compressed binary in
# parallel with the engine; retain the old embedded source in the raw fallback.
m=re.search(r'Xz=new T;try\{const P=atob\("([A-Za-z0-9+/=]+)"\),D=new Uint8Array\(P.length\);for\(let A=0;A<P.length;A\+\+\)D\[A\]=P.charCodeAt\(A\);Xz.parse\(D.buffer,"",',src)
assert m
encoded=m.group(1)
binary=base64.b64decode(encoded,validate=True)
assert len(binary)==11778688 and hashlib.sha256(binary).hexdigest()=='c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b'
(site/'assets').mkdir(exist_ok=True)
(site/'assets/world159-primary-car.glb.gz').write_bytes(gzip.compress(binary,compresslevel=6,mtime=0))
car='Xz=new T;const world179CarData="__EMBED__";\nasync function world179CarBuffer(){\n const decoded=s=>{const p=atob(s),d=new Uint8Array(p.length);for(let k=0;k<p.length;k++)d[k]=p.charCodeAt(k);return d.buffer};\n if(world179CarData){window.world179CarSource="embedded";return decoded(world179CarData)}\n const candidate=await window.world179CarPromise;\n if(candidate&&candidate.byteLength===11778688){window.world179CarSource="binary";return candidate}\n const response=await fetch(new URL(window.world179CarFallback||"world159-game.js",document.baseURI),{cache:"force-cache"});\n if(!response.ok)throw Error("Primary car fallback request failed: "+response.status);\n const source=await response.text(),match=source.match(/const world179CarData="([A-Za-z0-9+/=]+)";/);\n if(!match)throw Error("Primary car fallback data missing");window.world179CarSource="fallback";return decoded(match[1]);\n}\ntry{world179CarBuffer().then(buffer=>Xz.parse(buffer,"",'
src=once(src,m.group(),car.replace("__EMBED__",encoded))
src=once(src,'Kz()},Zz)}catch(A){Zz(A)}function qz(', 'Kz()},Zz)).catch(Zz)}catch(A){Zz(A)}function qz(')
def packed(s):
    return once(s,'const world179CarData="'+encoded+'";','const world179CarData=null;')
html=once(html,"const fallbackAsset = 'world159-game.js';", """const fallbackAsset = 'world159-game.js';
window.world179CarFallback=fallbackAsset;
if(typeof DecompressionStream==="function"){
 window.world179CarPromise=fetch(new URL("assets/world159-primary-car.glb.gz",document.baseURI),{cache:"force-cache"})
 .then(response=>{if(!response.ok)throw Error("Primary car request failed");return new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()})
 .catch(error=>{console.warn("Primary car binary fallback",error);return null});
}""")
# Index immutable urban floor rectangles. Original inclusive rectangle
# boundaries and exact ridge/outline formula are retained.
src=once(src,'function Ht(A,P){const D=globalThis.urban121;if(!D)return null;if(D.rects.some(D=>A>=D[0]&&A<=D[2]&&P>=D[1]&&P<=D[3]))return.1;',"""var world179UrbanGrid;
function world179UrbanRect(D,x,z){
 if(!world179UrbanGrid||world179UrbanGrid.source!==D){
  const cells=new Map,size=64;
  for(const r of D.rects){for(let a=Math.floor(r[0]/size);a<=Math.floor(r[2]/size);a++)for(let b=Math.floor(r[1]/size);b<=Math.floor(r[3]/size);b++){const key=a+","+b;let cell=cells.get(key);if(!cell){cell=[];cells.set(key,cell)}cell.push(r)}}
  world179UrbanGrid={source:D,cells}
 }
 const cell=world179UrbanGrid.cells.get(Math.floor(x/64)+","+Math.floor(z/64));
 if(cell)for(const r of cell)if(x>=r[0]&&x<=r[2]&&z>=r[1]&&z<=r[3])return true;
 return false
}
function Ht(A,P){const D=globalThis.urban121;if(!D)return null;if(world179UrbanRect(D,A,P))return.1;""")
# Lazy polygon bounds skip unnecessary exact point-in-polygon edge tests.
old='function lD(A,P){for(const D of[...bD,{poly:LD}]){let v=!1,g=D.poly;'
new="""var world179LakeBounds;
function lD(A,P){if(!world179LakeBounds)world179LakeBounds=[...bD,{poly:LD}].map(({poly})=>({poly,minX:Math.min(...poly.map(p=>p[0])),maxX:Math.max(...poly.map(p=>p[0])),minZ:Math.min(...poly.map(p=>p[1])),maxZ:Math.max(...poly.map(p=>p[1]))}));
for(const D of world179LakeBounds){if(A<D.minX-1e-5||A>D.maxX+1e-5||P<D.minZ||P>D.maxZ)continue;let v=!1,g=D.poly;"""
src=once(src,old,new)
# Compute each shared geometry envelope once in the synchronous collision scan.
src=once(src,'c.updateMatrixWorld(!0);const v=new A.Matrix4,g=new A.Matrix4;for(const A of D){let P=!0;', 'c.updateMatrixWorld(!0);const v=new A.Matrix4,g=new A.Matrix4,world179Boxes=new WeakSet;for(const A of D){let P=!0;')
src=once(src,'P.geometry.computeBoundingBox();for(let D=0;D<(P.isInstancedMesh?P.count:1);D++)','if(!world179Boxes.has(P.geometry)){P.geometry.computeBoundingBox();world179Boxes.add(P.geometry)}for(let D=0;D<(P.isInstancedMesh?P.count:1);D++)')
# Exact compact-tile vertex remap in one source-index pass. Keep original
# first-use vertex order, index width, normalized attributes and all bytes.
old='function ni(P,D,v,g){const w=3*D.length,z=A=>g.getX(D[Math.floor(A/3)]+A%3);let T=0;for(let A=0;A<w;A++){const P=z(A);0===v[P]&&(v[P]=++T)}const j=new(T<=65536?Uint16Array:Uint32Array)(w),o={},e=[];for(const[D,v]of Object.entries(P)){const P=new v.array.constructor(T*v.itemSize);o[D]=new A.BufferAttribute(P,v.itemSize,v.normalized),e.push([v.array,P,v.itemSize])}for(let A=0;A<w;A++){const P=z(A),D=v[P];if(D>0){const g=D-1;for(const[A,D,v]of e){const w=P*v,z=g*v;for(let P=0;P<v;P++)D[z+P]=A[w+P]}v[P]=-D,j[A]=g}else j[A]=-D-1}for(let A=0;A<w;A++)v[z(A)]=0;return{attributes:o,indices:j,count:T}}'
new='''function ni(P,D,v,g){
 const w=3*D.length,unique=[],remap=new Uint32Array(w);let k=0;
 for(const start of D)for(let b=0;b<3;b++){const old=g.getX(start+b);let id=v[old];if(!id){unique.push(old);id=unique.length;v[old]=id}remap[k++]=id-1}
 const T=unique.length,j=T<=65536?new Uint16Array(remap):remap,o={};
 for(const [key,attr] of Object.entries(P)){const size=attr.itemSize,input=attr.array,out=new input.constructor(T*size);
 for(let q=0;q<T;q++){const from=unique[q]*size,to=q*size;for(let b=0;b<size;b++)out[to+b]=input[from+b]}
 o[key]=new A.BufferAttribute(out,size,attr.normalized)}
 for(const original of unique)v[original]=0;
 return {attributes:o,indices:j,count:T}
}'''
src=once(src,old,new)
# Desktop: preload only the first two, non-tiled coastal models to overlap
# work without queuing the large desktop woodland assets during city creation.
src=once(src,'for(const P of world176Specs()){','for(const P of (M?world176Specs():world176Specs().slice(0,2))){')
src=once(src,'let Bc=!1;if(M)window.world120Residence.preloadCoastal159();','let Bc=!1;window.world120Residence.preloadCoastal159();')
# Reuse each convex polygon's own exact SAT-axis projection during a grid
# query. Stored polygons are immutable (grid insertion sets only bounds).
# Generic Ke.hit remains uncached, so callers that edit polygons retain semantics.
old='function w(P,D,boxP=v(P),boxD=v(D)){if(!g(boxP,boxD))return!1;for(const v of[P,D])for(let g=0;g<v.length;g++){const w=v[g],z=v[(g+1)%v.length],T=z[1]-w[1],j=w[0]-z[0],unused=0;let loP=Infinity,hiP=-Infinity,loD=Infinity,hiD=-Infinity;for(const p of P){const q=p[0]*T+p[1]*j;loP=Math.min(loP,q);hiP=Math.max(hiP,q)}for(const p of D){const q=p[0]*T+p[1]*j;loD=Math.min(loD,q);hiD=Math.max(hiD,q)}if(hiP<=loD+A||hiD<=loP+A)return!1}return!0}'
new='''const world180AxesCache=new WeakMap;
function world180Axes(poly){const out=new Float64Array(poly.length*4);
 for(let k=0;k<poly.length;k++){const a=poly[k],b=poly[(k+1)%poly.length],x=b[1]-a[1],z=a[0]-b[0];let lo=Infinity,hi=-Infinity;
 for(const p of poly){const q=p[0]*x+p[1]*z;lo=Math.min(lo,q);hi=Math.max(hi,q)}
 const j=k*4;out[j]=x;out[j+1]=z;out[j+2]=lo;out[j+3]=hi}
 return out
}
function world180Stored(poly){let axes=world180AxesCache.get(poly);if(!axes){axes=world180Axes(poly);world180AxesCache.set(poly,axes)}return axes}
function world180Separated(axes,poly){for(let k=0;k<axes.length;k+=4){const x=axes[k],z=axes[k+1],ownLo=axes[k+2],ownHi=axes[k+3];let lo=Infinity,hi=-Infinity;
 for(const p of poly){const q=p[0]*x+p[1]*z;lo=Math.min(lo,q);hi=Math.max(hi,q)}
 if(ownHi<=lo+A||hi<=ownLo+A)return true}return false
}
function w(P,D,boxP=v(P),boxD=v(D),pa=null,da=null){if(!pa||!da)return world180OriginalHit(P,D,boxP,boxD);return g(boxP,boxD)&&!world180Separated(pa,D)&&!world180Separated(da,P)}
'''
src=once(src,old,old.replace("function w(","function world180OriginalHit(")+new)
src=once(src,'''z1=Math.floor(D.maxZ/this.cell),seen=new Set;
 for(let x=x0;x<=x1;x++)''','''z1=Math.floor(D.maxZ/this.cell),seen=new Set;let axes=null;
 if(x0===x1&&z0===z1){const cell=this.map.get(this.key(x0,z0));if(!cell)return false;for(const item of cell)if(P(item)&&g(D,item.bounds)&&w(A,item.poly,D,item.bounds,axes||(axes=world180Axes(A)),world180Stored(item.poly)))return true;return false}
 for(let x=x0;x<=x1;x++)''')
src=once(src,'w(A,item.poly,D,item.bounds))return!0','w(A,item.poly,D,item.bounds,axes||(axes=world180Axes(A)),world180Stored(item.poly)))return!0')
# Before expensive cross-product intersections, exclude edges whose projected
# ranges cannot overlap. Strict original epsilon and predicate stay intact.
src=once(src,'const z=D[g],T=D[(g+1)%D.length],j=v[w],o=v[(w+1)%v.length];if(P(z,T,j)*P(z,T,o)<-A&&','const z=D[g],T=D[(g+1)%D.length],j=v[w],o=v[(w+1)%v.length];if(Math.max(z[0],T[0])+A<Math.min(j[0],o[0])||Math.max(j[0],o[0])+A<Math.min(z[0],T[0])||Math.max(z[1],T[1])+A<Math.min(j[1],o[1])||Math.max(j[1],o[1])+A<Math.min(z[1],T[1]))continue;if(P(z,T,j)*P(z,T,o)<-A&&')
# Exact conservative local bounding-box support test against the frustum's
# six planes. Applies only to fixed B1 display meshes, not active vehicles,
# deformation, custom shaders, shadow passes or other world assets.
src=once(src,'function dA(A,P,D,v){if(!1===A.visible||P.userData.skipRoots130?.has(A))return;', '''function world180InsideBox(object,frustum){
 if(!object.userData.world180StaticBox||object.isInstancedMesh||object.isSkinnedMesh||object.morphTargetInfluences)return true;
 const box=object.geometry.boundingBox;if(!box||box.isEmpty())return true;
 const mat=object.material;if(Array.isArray(mat)||!mat||mat.displacementMap||mat.isShaderMaterial||mat.onBeforeCompile!==$P.prototype.onBeforeCompile)return true;
 const e=object.matrixWorld.elements,b=box.min,c=box.max;
 const x=(b.x+c.x)/2,y=(b.y+c.y)/2,z=(b.z+c.z)/2;
 const hx=(c.x-b.x)/2,hy=(c.y-b.y)/2,hz=(c.z-b.z)/2;
 const wx=e[0]*x+e[4]*y+e[8]*z+e[12],wy=e[1]*x+e[5]*y+e[9]*z+e[13],wz=e[2]*x+e[6]*y+e[10]*z+e[14];
 for(const plane of frustum.planes){const n=plane.normal,rx=Math.abs(n.x*e[0]+n.y*e[1]+n.z*e[2])*hx,ry=Math.abs(n.x*e[4]+n.y*e[5]+n.z*e[6])*hy,rz=Math.abs(n.x*e[8]+n.y*e[9]+n.z*e[10])*hz;
 if(n.x*wx+n.y*wy+n.z*wz+plane.constant+rx+ry+rz < -0.001)return false}
 return true
}
function dA(A,P,D,v){if(!1===A.visible||P.userData.skipRoots130?.has(A))return;''')
# Check class symbol AD is the engine's generic Material base (same as A.Material).
src=once(src,'if(!g&&(!A.frustumCulled||W.intersectsObject(A))){const P=wA.update(A),g=A.material;', 'if(!g&&(!A.frustumCulled||W.intersectsObject(A)&&world180InsideBox(A,W))){const P=wA.update(A),g=A.material;')
src=once(src,'T.visible=!0,RA(T),NA(T,Zi(P,v))','T.visible=!0,RA(T),T.traverse(m=>{if(m.isMesh&&!m.isInstancedMesh&&!m.isSkinnedMesh&&!m.morphTargetInfluences){m.geometry.boundingBox||m.geometry.computeBoundingBox();m.userData.world180StaticBox=true}}),NA(T,Zi(P,v))')
# Stream decompression rather than materializing an additional compressed Blob.
html=once(html,'''const compressedBytes = await response.arrayBuffer();
    const startedAt = performance.now();
    const stream = new Blob([compressedBytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    gameSource = await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__ = compressedBytes.byteLength;''',"""const startedAt = performance.now();
    let compressedSize=0;
    const counted=response.body.pipeThrough(new TransformStream({transform(chunk,controller){compressedSize+=chunk.byteLength;controller.enqueue(chunk)}}));
    const stream = counted.pipeThrough(new DecompressionStream("gzip"));
    gameSource = await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__ = compressedSize;""")
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(packed(src).encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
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

for variant,code,doc in [('baseline',base,basehtml),('qa',src,html)]:
    name='world159-'+variant
    out=code+'\n'+hook
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress((packed(out) if variant=='qa' else out).encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import assert from 'node:assert/strict';
const rows=[];
const percentile=(xs,p)=>{const a=[...xs].sort((x,y)=>x-y);return a[Math.max(0,Math.ceil(a.length*p)-1)]??null};
async function run(mobile,candidate){
 const device=mobile?'mobile-landscape':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?844:1000,height:mobile?390:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false);assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 if(candidate){assert.equal(await q.evaluate("window.world179CarSource"),"binary");assert.equal(start.ready,true);assert.ok(Math.abs(full.gameMs-full.fullMs)<30);assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.preload.requested,mobile?8:2);assert.equal(full.preload.prepared,mobile?8:2);assert.equal(full.preload.attached,mobile?8:2);assert.equal(full.preload.failed,0)}
 // Equal settling period; initial load measurements above are not influenced.
 await q.frames(full.frame,6,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=8,'eight actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const stats={device,variant,coastal,terrain,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance180.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage180 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[1]],[rows[2],rows[3]]]){
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.ok(trial.fullMs<ref.fullMs*.97,"full load must improve by at least 3%");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE180_RELEASE_QA_PASSED');
""")
print('Stage180 release candidate applied; deploy only after actual movement verification')
