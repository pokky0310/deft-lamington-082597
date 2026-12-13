from pathlib import Path
import gzip
BASE_RUN=49105111870
LABEL="WORLD159 Stage184 — offline baked coastal mesh partitions and binary replay"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Baseline only captures live plan references; export happens after the timed
# boot and movement. Candidate fingerprints the same survey before use.
src=once(src,'const world174Capture={road:null,plan45:null,plan46:null,land45:null};',"""const world174Capture={road:null,plan45:null,plan46:null,land45:null};
const world181Fixture=/*WORLD181_FIXTURE*/null/*END_WORLD181_FIXTURE*/;
const world181Captures={};
const world181Stats={ws:false,towers:false};window.world181Stats=world181Stats;
window.world181Export=()=>({ws:world181Captures.ws?.(),towers:world181Captures.towers?.()});
function world181Find(key,hash){return world181Fixture?.find(f=>f[key]?.hash===hash)?.[key]}
""")
# WORLD47: baked lot choices and exact transforms, retaining the original
# current-world parcel/part audits and instanced mesh construction.
src=once(src,'const x=world168Blocks(P,lP);function G(){hs.status="placing west industrial parcels";',"""const x=world168Blocks(P,lP);
const world181WsHash=()=>world174Hash([g],[lP,fg,jg.buildings,Aw,hs.culture,rs.placements]);
function world181ReplayWs(){
 const baked=world181Fixture&&world181Find("ws",world181WsHash());
 if(baked){
  // A changed dynamic obstacle can invalidate an otherwise matching static plan.
  const check=new P.Grid;let valid=true;
  for(const item of baked.U){const lot=item.lot;if(!L(lot.poly)||D.collides(lot.poly)||g.collides(lot.poly)||v.collides(lot.poly)||check.collides(lot.poly)||item.records.some(r=>!P.contains(lot.poly,r.poly))){valid=false;break}check.add({poly:lot.poly})}
  if(valid){
  for(const item of baked.U){const rec={lot:item.lot,records:item.records.map(r=>({part:r.part,matrix:new A.Matrix4().fromArray(r.matrix),poly:r.poly}))};U.push(rec);v.add({poly:rec.lot.poly})}
  hs.industry=structuredClone(baked.industry);hs.industryRegion=structuredClone(baked.industryRegion);
  hs.towerCounts=structuredClone(baked.towerCounts);hs.towerBlocks=structuredClone(baked.towerBlocks);hs.attachedExistingCrowns=baked.attachedExistingCrowns;
  hs.progress.done=4;world181Stats.ws=true;performance.mark("world181:district-plan-reused");Fs(d);return true
  }
 }return false
}
function G(){hs.status="placing west industrial parcels";if(world181ReplayWs())return;
""")
src=once(src,'function d(){hs.status="auditing additions";const v=new P.Grid;',"""function d(){hs.status="auditing additions";
if(!world181Fixture)world181Captures.ws=()=>({hash:world181WsHash(),
 U:U.map(item=>({lot:item.lot,records:item.records.map(r=>({part:r.part,matrix:r.matrix.toArray(),poly:r.poly}))})),industry:hs.industry,industryRegion:hs.industryRegion,towerCounts:hs.towerCounts,towerBlocks:hs.towerBlocks,attachedExistingCrowns:hs.attachedExistingCrowns});
const v=new P.Grid;""")
# WORLD48: existing geometry owners and surrounding volumes are hashed. All
# original replacement body audits and exact matrix creation still run.
src=once(src,'let T=0;!function r(){const C=performance.now();for(;T<g.length&&performance.now()-C<24;)',"""const world181TowerHash=()=>world174Hash([],[jg.buildings,hs.placements,rs.placements,g.map(([owner,members])=>[owner,members.length])]);
let T=0;!function r(){
 if(T===0&&world181Fixture){
  const baked=world181Find("towers",world181TowerHash());
  if(baked){
   const prepared=baked.w.map(item=>({...item,members:v.get(item.owner),records:item.records.map(r=>({part:r.part,matrix:new A.Matrix4().fromArray(r.matrix),poly:r.poly,box:new A.Box3(new A.Vector3().fromArray(r.box[0]),new A.Vector3().fromArray(r.box[1]))}))}));
   let valid=true;const check=new D.Grid;
   for(const item of prepared){if(!item.members){valid=false;break}for(const rec of item.records){
     if(P.grid.query(D.bounds(rec.poly)).some(q=>q.owner!==item.owner&&IQ(rec.box,q.box)&&D.hit(rec.poly,q.poly))||check.query(D.bounds(rec.poly)).some(q=>IQ(rec.box,q.box)&&D.hit(rec.poly,q.poly))){valid=false;break}
   }if(!valid)break;for(const rec of item.records)check.add({poly:rec.poly,box:rec.box})}
   if(valid){
   for(const rebuilt of prepared){w.push(rebuilt);for(const record of rebuilt.records)z.add({poly:record.poly,box:record.box})}
   gQ.unchanged=structuredClone(baked.unchanged);T=g.length;world181Stats.towers=true;performance.mark("world181:tower-plan-reused")
   }
  }
 }
 const C=performance.now();for(;T<g.length&&performance.now()-C<24;)""")
src=once(src,'gQ.status="auditing whole-body replacements";for(const A of w)',"""gQ.status="auditing whole-body replacements";
if(!world181Fixture)world181Captures.towers=()=>({hash:world181TowerHash(),unchanged:gQ.unchanged,w:w.map(({members,records,...item})=>({...item,records:records.map(r=>({part:r.part,matrix:r.matrix.toArray(),poly:r.poly,box:[r.box.min.toArray(),r.box.max.toArray()]}))}))});
for(const A of w)""")
# Offline partition snapshot: actual baseline mesh triangle assignments and
# exact bounding boxes are exported after timing, then replayed from a binary
# data file instead of repeating both geometry partition passes at boot.
src=once(src,'async function Oi(P,D){', '''const world184Mode=/*WORLD184_MODE*/"capture"/*END_WORLD184_MODE*/;
const world184Plans=new Map,world184Stats={captured:0,replayed:0,misses:0,bytes:0,loadMs:0};
window.world184Stats=world184Stats;
let world184Promise=null,world184ExportBuffer=null;
function world184Key(root,mesh,z,T,j,Q,e,o){
 const sample=[];for(let k=0;k<16;k++){const i=Math.floor((z.count-1)*k/15);sample.push(z.getX(i),z.getY(i),z.getZ(i));if(T)sample.push(T.getX(Math.floor((j-1)*k/15)))}
 return JSON.stringify([root.name,mesh.name,z.count,j,Q,e,Array.from(o),sample]);
}
function world184Start(){
 if(world184Mode!=="replay"||world184Promise)return world184Promise;
 const started=performance.now();
 world184Promise=(async()=>{if(typeof DecompressionStream!=="function")return null;
 const response=await fetch(new URL("assets/world184-partitions-"+(M?"mobile":"desktop")+".bin.gz",document.baseURI),{cache:"force-cache"});
 if(!response.ok)throw Error("Partition cache unavailable");
 const buffer=await new Response(response.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer(),length=new DataView(buffer).getUint32(0,true),offset=4+((length+3)&~3);
 if(length>buffer.byteLength-4||offset>buffer.byteLength)throw Error("Invalid partition manifest");
 const manifest=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,4,length)));
 if(manifest.version!==1)throw Error("Partition schema mismatch");
 world184Stats.bytes=buffer.byteLength;world184Stats.loadMs=performance.now()-started;
 const entries=new Map(manifest.entries.map(row=>[row.key,row.tiles]));return {entries,buffer,offset}
 })().catch(error=>{console.warn("WORLD184 partition fallback",error);return null});
 return world184Promise
}
function world184Capture(key,s){
 if(world184Plans.has(key))return;
 const tiles=[...s.entries()].map(([key,x])=>({key,indices:x.indices,box:[...x.box.min.toArray(),...x.box.max.toArray()]}));
 world184Plans.set(key,tiles);world184Stats.captured++;
}
async function world184Replay(key,s,j,Q){
 const data=await world184Start();const tiles=data?.entries.get(key);
 if(!tiles){world184Stats.misses++;return false}
 let count=0;
 try{for(const row of tiles){
 const [key,start,length,box]=row;if(!Number.isInteger(start)||!Number.isInteger(length)||start<0||length<1||box.length!==6||!box.every(Number.isFinite)||data.offset+4*(start+length)>data.buffer.byteLength)throw Error("Invalid tile record");
 const indices=new Uint32Array(data.buffer,data.offset+start*4,length);
 s.set(key,{indices,box:new A.Box3(new A.Vector3(...box.slice(0,3)),new A.Vector3(...box.slice(3))),count:Q?length*3:length,at:length});count+=Q?length*3:length
 }if(count!==j)throw Error("Partition triangle count mismatch");world184Stats.replayed++;return true
 }catch(error){s.clear();world184Stats.misses++;return false}
}
window.world184Export=()=>{
 const entries=[];let words=0;for(const [key,tiles] of world184Plans){const rows=[];for(const tile of tiles){rows.push([tile.key,words,tile.indices.length,tile.box]);words+=tile.indices.length}entries.push({key,tiles:rows})}
 world184ExportBuffer=new Uint32Array(words);let cursor=0;for(const tiles of world184Plans.values())for(const t of tiles){world184ExportBuffer.set(t.indices,cursor);cursor+=t.indices.length}
 world184Plans.clear();return {version:1,entries,words};
};
window.world184Chunk=(offset,length)=>{const a=new Uint8Array(world184ExportBuffer.buffer,offset,length);let s="";for(let i=0;i<a.length;i+=16384)s+=String.fromCharCode(...a.subarray(i,i+16384));return btoa(s)};
async function Oi(P,D){''')
src=once(src,'const world175Slots=new Uint32Array(Math.ceil(j/3)),world175Buckets=[];', '''const world184Eligible=!!P.userData.coast143,world184ID=world184Eligible?world184Key(P,g,z,T,j,Q,e,o):null;
const world184Hit=world184Eligible&&world184Mode==="replay"&&await world184Replay(world184ID,s,j,Q);
if(!world184Hit){const world175Slots=new Uint32Array(Math.ceil(j/3)),world175Buckets=[];''')
src=once(src,'k.box.expandByPoint(B.fromBufferAttribute(z,m))}}const I=Q?', 'k.box.expandByPoint(B.fromBufferAttribute(z,m))}}if(world184Eligible&&world184Mode==="capture")world184Capture(world184ID,s)}const I=Q?')
src=once(src,'let Bc=!1;if(M)window.world120Residence.preloadCoastal159();','let Bc=!1;world184Start();if(M)window.world120Residence.preloadCoastal159();')
base=src
src=once(src,'/*WORLD184_MODE*/"capture"/*END_WORLD184_MODE*/','/*WORLD184_MODE*/"replay"/*END_WORLD184_MODE*/')
# Scope expensive geometry surveys to the only region that their caller
# can query. The default whole-world survey is unchanged. AABB rejection
# is conservative; original footprint, SAT and triangle predicates remain.
src=once(src,'function BQ(){const P=Ke,D=new P.Grid','function BQ(world182Region=null){const P=Ke,D=new P.Grid')
src=once(src,'if(w.max.x-w.min.x>500||w.max.z-w.min.z>500||w.max.y<.12)return;const z=T(A.geometry,P);','if(w.max.x-w.min.x>500||w.max.z-w.min.z>500||w.max.y<.12)return;if(world182Region&&(w.max.x<world182Region.minX||w.min.x>world182Region.maxX||w.max.z<world182Region.minZ||w.min.z>world182Region.maxZ))return;const z=T(A.geometry,P);')
src=once(src,'const w=g.map(A=>[A[0],A[2]]),z=P.bounds(w),T={poly:w,box:', 'const w=g.map(A=>[A[0],A[2]]),z=P.bounds(w);if(world182Region&&(z.maxX<world182Region.minX||z.minX>world182Region.maxX||z.maxZ<world182Region.minZ||z.minZ>world182Region.maxZ))continue;const T={poly:w,box:')
# Lake candidate +/-133m relocation radius plus largest tree crown and
# spatial grid margin. All lake, bank and relocation queries fit this bound.
src=once(src,'const lakeSurvey168=BQ(),D=Ke,v=function(){', 'const world182Crown=Yv.reduce((m,t)=>Math.max(m,t.cw),0),world182Pad=180+world182Crown;const lakeSurvey168=BQ({minX:735-world182Pad,maxX:750+world182Pad,minZ:-292-world182Pad,maxZ:-287+world182Pad}),D=Ke,v=function(){')
# Industrial yard searches extend at most 15m past their candidate centers.
src=once(src,'const P=Ke,D=BQ(),v=new P.Grid,g=[],w=fg.map', 'const P=Ke,v=new P.Grid,g=[],w=fg.map')
src=once(src,'C=Math.max(...w.map(A=>A.z+A.d/2))+16,B=[];for(let A=r+10;', 'C=Math.max(...w.map(A=>A.z+A.d/2))+16,B=[],D=BQ({minX:z-24,maxX:T+24,minZ:r-24,maxZ:C+24});for(let A=r+10;')
# Transport uses only six fixed yards; retain every envelope in their range.
src=once(src,'const P=Ke,D=BQ(),v=new A.Group,g=new Map;v.name="WORLD51_TransportFinish"', 'const P=Ke,D=BQ({minX:-380,maxX:-70,minZ:410,maxZ:500}),v=new A.Group,g=new Map;v.name="WORLD51_TransportFinish"')
# Original nQ retriangulated the same opposing polygon for every triangle.
# Cache exact triangulation arrays for immutable polygons only in this helper.
src=once(src,'function nQ(P,D){const v=P=>A.ShapeUtils.triangulateShape(P.map(P=>new A.Vector2(...P)),[]).map(A=>A.map(A=>P[A]));return v(P).some(A=>v(D).some(P=>Ke.hit(A,P)))}', '''const world182Triangles=new WeakMap;
function world182Triangulate(P){let tris=world182Triangles.get(P);if(!tris){tris=A.ShapeUtils.triangulateShape(P.map(P=>new A.Vector2(...P)),[]).map(A=>A.map(A=>P[A]));world182Triangles.set(P,tris)}return tris}
function nQ(P,D){const v=world182Triangulate(P),g=world182Triangulate(D);return v.some(A=>g.some(P=>Ke.hit(A,P)))}
function world182MemoPoint(fn){const cache=new Map;return point=>{let row=cache.get(point[0]);if(!row){row=new Map;cache.set(point[0],row)}if(row.has(point[1]))return row.get(point[1]);const result=fn(point);row.set(point[1],result);return result}}
''')
# Preserve the original distance formula bit-for-bit; reuse only identical
# double-precision input coordinates during terrain clipping.
src=once(src,'const T=A=>g.some(P=>D.inside(A,P)),j=A=>{if(T(A))return 0;', 'const T=A=>g.some(P=>D.inside(A,P)),j=world182MemoPoint(A=>{if(T(A))return 0;')
src=once(src,'return P},o={minX:w.minX-z,maxX:w.maxX+z,minZ:w.minZ-z,maxZ:w.maxZ+z},e=lakeSurvey168', 'return P}),o={minX:w.minX-z,maxX:w.maxX+z,minZ:w.minZ-z,maxZ:w.maxZ+z},world182InsideBank=(x,y)=>x>=o.minX-1e-6&&x<=o.maxX+1e-6&&y>=o.minZ-1e-6&&y<=o.maxZ+1e-6,e=lakeSurvey168')
src=once(src,'const r=A=>(A=Math.max(0,Math.min(1,A)))*A*(3-2*A),C=(A,P,D=ND(A,P)-.14)=>{const g=[A,P],w=j(g),T=(A=>{let P=z;for(const D of s)P=Math.min(P,Math.max(0,MQ(A,D.poly)-2));return P})(g);', '''const r=A=>(A=Math.max(0,Math.min(1,A)))*A*(3-2*A),
world182Obstacle=world182MemoPoint(A=>{let P=z;for(const D of s){if(P===0)return 0;const b=D.bounds,limit=P+2+1e-6;
if(b&&(A[0]<b.minX-limit||A[0]>b.maxX+limit||A[1]<b.minZ-limit||A[1]>b.maxZ+limit))continue;
P=Math.min(P,Math.max(0,MQ(A,D.poly)-2))}return P}),
C=(A,P,D=ND(A,P)-.14)=>{const g=[A,P],w=j(g),T=world182Obstacle(g);''')
src=once(src,'if(j([g.x,g.z])>=z)continue;let w=g.x,o=g.z;', 'if(!world182InsideBank(g.x,g.z)||j([g.x,g.z])>=z)continue;let w=g.x,o=g.z;')
src=once(src,'const D=P.slice(),v=j([D[0],D[2]]);if(v<z){','const D=P.slice(),v=world182InsideBank(D[0],D[2])?j([D[0],D[2]]):z;if(v<z){')
# Detailed marks capture work rather than reducing readiness criteria.
src=once(src,'gQ.status="checking airport-side lake";','gQ.status="checking airport-side lake";performance.mark("world182:lake-start");')
src=once(src,'hs.progress.done=8,P()}();','hs.progress.done=8,performance.mark("world182:lake-ready"),P()}();')
src=once(src,'iQ.status="planning industrial gaps";','iQ.status="planning industrial gaps";performance.mark("world182:industry-start");')
src=once(src,'vs(T),function(){xQ=uQ','vs(T),performance.mark("world182:industry-ready"),function(){xQ=uQ')
# Exact broad-phase rejection for the immutable road/protected triangles.
src=once(src,'function he(A,P){let D=A;', '''const world183TriBounds=new WeakMap;
function he(A,P){let b=world183TriBounds.get(A);if(!b){let x=Infinity,z=Infinity,X=-Infinity,Z=-Infinity;for(const v of A){x=Math.min(x,v[0]);z=Math.min(z,v[2]);X=Math.max(X,v[0]);Z=Math.max(Z,v[2])}b=[x,z,X,Z];world183TriBounds.set(A,b)}
 const w=P.maxX-P.minX,h=P.maxZ-P.minZ;
 if(w>.001&&h>.001&&(b[2]<P.minX-1e-5||b[0]>P.maxX+1e-5||b[3]<P.minZ-1e-5||b[1]>P.maxZ+1e-5))return false;
 if(b[0]>=P.minX&&b[2]<=P.maxX&&b[1]>=P.minZ&&b[3]<=P.maxZ){let area=0;for(let i=1;i+1<A.length;i++)area+=Math.abs(KD(A[0],A[i],A[i+1]));return area>1e-7}
 let D=A;''')
# One bounding box computation per geometry in the original synchronous
# survey. Shared instance geometry is not mutated during this scan.
src=once(src,'function Ye(A,P){A.geometry.computeBoundingBox();','const world183SurveyBoxes=new WeakSet;function Ye(A,P){if(!world183SurveyBoxes.has(A.geometry)){A.geometry.computeBoundingBox();world183SurveyBoxes.add(A.geometry)}')
# Immutable floor rectangles: inclusive bounds and original terrain formulas.
src=once(src,'function Ht(A,P){const D=globalThis.urban121;if(!D)return null;if(D.rects.some(D=>A>=D[0]&&A<=D[2]&&P>=D[1]&&P<=D[3]))return.1;', '''var world183UrbanIndex;
function world183UrbanHit(D,x,z){if(!world183UrbanIndex||world183UrbanIndex.source!==D||world183UrbanIndex.rects!==D.rects||world183UrbanIndex.count!==D.rects.length){
 const cells=new Map,wide=[];for(const b of D.rects){const x0=Math.floor(b[0]/64),x1=Math.floor(b[2]/64),z0=Math.floor(b[1]/64),z1=Math.floor(b[3]/64);if((x1-x0+1)*(z1-z0+1)>100){wide.push(b);continue}for(let a=x0;a<=x1;a++)for(let c=z0;c<=z1;c++){const key=a*1048576+c;let row=cells.get(key);if(!row){row=[];cells.set(key,row)}row.push(b)}}
 world183UrbanIndex={source:D,rects:D.rects,count:D.rects.length,cells,wide}}
 const cell=world183UrbanIndex.cells.get(Math.floor(x/64)*1048576+Math.floor(z/64));
 if(cell)for(const b of cell)if(x>=b[0]&&x<=b[2]&&z>=b[1]&&z<=b[3])return true;
 for(const b of world183UrbanIndex.wide)if(x>=b[0]&&x<=b[2]&&z>=b[1]&&z<=b[3])return true;return false
}
function Ht(A,P){const D=globalThis.urban121;if(!D)return null;if(world183UrbanHit(D,A,P))return.1;''')
# Compact tile remap: original first-use index order and attribute bytes.
start=src.index('function ni(P,D,v,g){');end=src.index('ti.position.set(0,0,-2.37)',start)
old=src[start:end];assert old.endswith('return{attributes:o,indices:j,count:T}}')
new='''function ni(P,D,v,g){
 const w=3*D.length,unique=new Uint32Array(Math.min(w,v.length)),remap=new Uint32Array(w);let k=0,T=0;
 for(const start of D)for(let b=0;b<3;b++){const old=g.getX(start+b);let id=v[old];if(!id){unique[T++]=old;id=T;v[old]=id}remap[k++]=id-1}
 const j=T<=65536?new Uint16Array(remap):remap,o={};
 for(const [key,attr] of Object.entries(P)){const size=attr.itemSize,input=attr.array,out=new input.constructor(T*size);
 for(let q=0;q<T;q++){const from=unique[q]*size,to=q*size;for(let b=0;b<size;b++)out[to+b]=input[from+b]}
 o[key]=new A.BufferAttribute(out,size,attr.normalized)}
 for(let q=0;q<T;q++)v[unique[q]]=0;
 return {attributes:o,indices:j,count:T}
}'''
src=once(src,old,new)
# Avoid allocating a new coordinate pair for every coastal vertex, preserving
# the exact arithmetic and the original normals, bounds and mesh subdivisions.
src=once(src,'const z=v.x,T=v.z,[j,o]=vc(z,T);v.set(j,v.y+gc(z,T)+zc(j,o),o).applyMatrix4(g)', 'const z=v.x,T=v.z,world183D=Math.min(1,Math.max(0,(z+947)/270)),world183V=Math.max(0,z+677),j=-925+T+128.5*world183D-.85*world183D*(T-119.5)+.08*world183V,o=310-(z+1022)+154.5*world183D+.8*world183V;v.set(j,v.y+gc(z,T)+zc(j,o),o).applyMatrix4(g)')
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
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

for variant,code,doc in [('baseline',base,basehtml),('qa',src,html)]:
    name='world159-'+variant
    out=code+'\n'+hook
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import zlib from 'node:zlib';import assert from 'node:assert/strict';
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
 await q.frames(full.frame,6,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=8,'eight actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const visual=await q.evaluate("window.world181Visual()");
 const stats={device,variant,coastal,terrain,visual,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 const partition=await q.evaluate("window.world184Stats");stats.partition=partition;
 if(!candidate){const data=JSON.parse(await q.evaluate('JSON.stringify(window.world181Export())'));assert.ok(data.ws?.hash&&data.towers?.hash);fixtures.push(data);
 const metadata=await q.evaluate("window.world184Export()");assert.ok(metadata.entries.length>0&&metadata.words>0);
 const header=Buffer.from(JSON.stringify({version:metadata.version,entries:metadata.entries})),pad=(4-header.length%4)%4,head=Buffer.alloc(4+header.length+pad);head.writeUInt32LE(header.length);header.copy(head,4);
 const blocks=[head];for(let offset=0;offset<metadata.words*4;offset+=262144){const length=Math.min(262144,metadata.words*4-offset),b64=await q.evaluate("window.world184Chunk("+offset+","+length+")");const bytes=Buffer.from(b64,'base64');assert.equal(bytes.length,length);blocks.push(bytes)}
 fs.mkdirSync('_site/assets',{recursive:true});const compressed=zlib.gzipSync(Buffer.concat(blocks),{level:6});fs.writeFileSync('_site/assets/world184-partitions-'+(mobile?'mobile':'desktop')+'.bin.gz',compressed);
 console.log('WORLD184 partition snapshot',device,metadata.entries.length,metadata.words*4,compressed.length);
 }else{assert.ok(partition.replayed>0,"offline partition snapshot was not used");assert.equal(partition.misses,0,"all coastal partition tasks must match");}

 rows.push(stats);fs.writeFileSync('qa-results/performance184.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage184 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(false,false);
const baked=fixtures.filter((x,i)=>fixtures.findIndex(y=>y.ws.hash===x.ws.hash&&y.towers.hash===x.towers.hash)===i);
const data=JSON.stringify(baked);fs.writeFileSync('qa-results/world181-baked.json.gz',zlib.gzipSync(data,{level:6}));
for(const name of ['world159-game','world159-qa']){
 const file='_site/'+name+'.js',source=fs.readFileSync(file,'utf8'),marker='/*WORLD181_FIXTURE*/null/*END_WORLD181_FIXTURE*/';
 assert.equal(source.split(marker).length,2);
 const result=source.replace(marker,()=> '/*WORLD181_FIXTURE*/JSON.parse('+JSON.stringify(data)+')/*END_WORLD181_FIXTURE*/');
 fs.writeFileSync(file,result);fs.writeFileSync(file+'.gz',zlib.gzipSync(result,{level:6}));
}
await run(true,true);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[2]],[rows[1],rows[3]]]){
 assert.equal(trial.partition.replayed,ref.partition.captured,"all original partition jobs replayed");
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.deepEqual(trial.visual,ref.visual,"district and tower instance matrices must exactly match");
 assert.ok(trial.fullMs<ref.fullMs*.97,"full load must improve by at least 3%");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE184_RELEASE_QA_PASSED');
""")
print('Stage184 release candidate applied; deploy only after actual movement verification')

# Publication recheck: verify the two generated partition assets independently.
