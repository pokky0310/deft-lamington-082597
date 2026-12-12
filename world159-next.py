from pathlib import Path
import gzip
BASE_RUN=49027244429
LABEL="WORLD159 Stage165 — pre-baked airport landscape prototype (no release)"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
baseline=src=js.read_text()
baseline_html=html=page.read_text()
def once(s,old,new):
    assert s.count(old)==1,("anchor",old[:100],s.count(old))
    return s.replace(old,new,1)
assert 'world163Shore' in src
# Capture the exact generated meshes, including all attributes and indices.
anchor='Fs(function T(){if(n>=i.length)return void function(){const z=function(P){'
capture='Fs(function T(){if(n>=i.length)window.world165Baked={rows:a.map((entry,index)=>({name:entry.mesh.name,sourceIndex:i[index].geometry.index.count,sourceVertices:i[index].geometry.attributes.position.count,geometry:entry.geometry})),changed:M,cuts:Y};if(n>=i.length)return void function(){const z=function(P){'
baseqa=once(baseline,anchor,capture)
# Real GLB asset, fetched and decompressed independent of module parsing.
early="""<script>
(()=>{if(typeof DecompressionStream!=="function")return;
window.world165Asset=fetch("assets/world165-airport-lake.glb.gz",{cache:"force-cache"}).then(async r=>{if(!r.ok||!r.body)throw Error("Baked terrain unavailable");return new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).arrayBuffer()});window.world165Asset.catch(()=>{});
})();
</script>"""
html=once(html,"<head>","<head>"+early)
helper="""
async function world165Load(three,meshes){
 const raw=await window.world165Asset;delete window.world165Asset;
 if(!raw)throw Error("No baked terrain");
 const view=new DataView(raw);if(view.getUint32(0,true)!==0x46546c67||view.getUint32(4,true)!==2||view.getUint32(8,true)!==raw.byteLength)throw Error("Invalid GLB");
 const length=view.getUint32(12,true);if(view.getUint32(16,true)!==0x4e4f534a||view.getUint32(24+length,true)!==0x004e4942)throw Error("Invalid GLB chunks");
 const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,20,length)));const offset=28+length;
 const meta=doc.extras.world165;if(meta.rows.length!==meshes.length)throw Error("Terrain chunk count changed");
 const result=[];for(let i=0;i<meshes.length;i++){const mesh=meshes[i],row=meta.rows[i];if(mesh.name!==row.name||mesh.geometry.index.count!==row.sourceIndex||mesh.geometry.attributes.position.count!==row.sourceVertices)throw Error("Terrain source mismatch");
 const geometry=new three.BufferGeometry,primitive=doc.meshes[i].primitives[0];
 function array(id){const a=doc.accessors[id],b=doc.bufferViews[a.bufferView],Ctor=a.componentType===5126?Float32Array:a.componentType===5125?Uint32Array:Uint16Array;return new Ctor(raw,offset+(b.byteOffset||0)+(a.byteOffset||0),a.count*({SCALAR:1,VEC2:2,VEC3:3}[a.type])).slice()}
 for(const [semantic,name] of [["POSITION","position"],["COLOR_0","color"],["NORMAL","normal"],["TEXCOORD_0","uv"]]){const id=primitive.attributes[semantic];geometry.setAttribute(name,new three.BufferAttribute(array(id),name==="uv"?2:3))}
 geometry.setIndex(new three.BufferAttribute(array(primitive.indices),1));geometry.computeBoundingBox();geometry.computeBoundingSphere();result.push({mesh,geometry});
 }return {rows:result,changed:meta.changed,cuts:meta.cuts};
}
"""
# Keep original generator as the fallback and preserve its finalization
# of masks, collision and woodland. Only the mesh calculation is bypassed.
candidate='let world165Tried=false;Fs(function T(){if(!world165Tried){world165Tried=true;const started=performance.now();world165Load(A,i).then(baked=>{a.push(...baked.rows);M=baked.changed;Y=baked.cuts;n=i.length;window.world165Terrain={used:true,ms:performance.now()-started,chunks:i.length};Fs(T)}).catch(error=>{window.world165Terrain={used:false,error:String(error)};Fs(T)});return}if(n>=i.length)return void function(){const z=function(P){'
src=once(src,anchor,candidate)
src=helper+src
# Diagnostics-only: validate the actual baked candidate, do not deploy
# until a separate multi-run performance gate proves improvement.
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
page.write_text(html)
hook="""
window.world165QA=()=>({
 ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
 frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),
 camera:a.position.toArray(),house:window.world120Residence?.audit()?.loaded??false,
 bootMs:performance.getEntriesByName('world118:interactive')[0]?.startTime??null,
 lake:gQ.lake??null,cache:window.world165Terrain??null,bakedRows:window.world165Baked?.rows.length??0
});
"""
def qa_build(code,doc,stem):
    out=code+"\n"+hook
    (site/(stem+".js")).write_text(out)
    (site/(stem+".js.gz")).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(stem+".html")).write_text(doc.replace("world159-game.js.gz",stem+".js.gz").replace("world159-game.js",stem+".js"))
qa_build(baseqa,baseline_html,"world159-baseline")
qa_build(src,html,"world159-qa")
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
const result={};
const pad=(b,c=0)=>Buffer.concat([b,Buffer.alloc((4-b.length%4)%4,c)]);
async function bake(q){
 const meta=await q.evaluate("(()=>{const b=window.world165Baked;return b&&{changed:b.changed,cuts:b.cuts,rows:b.rows.map(r=>({name:r.name,sourceIndex:r.sourceIndex,sourceVertices:r.sourceVertices}))}})()");
 assert.ok(meta?.rows?.length,'No actual generated lake meshes to bake');
 const doc={asset:{version:"2.0",generator:"WORLD159 Stage165 actual geometry"},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],buffers:[],bufferViews:[],accessors:[],extras:{world165:meta}};
 const buffers=[];let offset=0;
 for(let i=0;i<meta.rows.length;i++){
  const primitive={attributes:{},mode:4};
  for(const [name,semantic,size] of [["position","POSITION",3],["color","COLOR_0",3],["normal","NORMAL",3],["uv","TEXCOORD_0",2],["index","INDEX",1]]){
   const expr="(()=>{const g=window.world165Baked.rows["+i+"].geometry;const a="+(name==='index'?'g.index':'g.attributes.'+name)+";return {count:a.count,type:a.array.constructor.name,bytes:a.array.byteLength,min:"+ (name==='position'?'g.boundingBox.min.toArray()':'null')+",max:"+(name==='position'?'g.boundingBox.max.toArray()':'null')+"}})()";
   const info=await q.evaluate(expr);const pieces=[];
   for(let j=0;j<info.bytes;j+=393216){
    const data=await q.evaluate("(()=>{const g=window.world165Baked.rows["+i+"].geometry;const a="+(name==='index'?'g.index':'g.attributes.'+name)+".array;const v=new Uint8Array(a.buffer,a.byteOffset+"+j+","+Math.min(393216,info.bytes-j)+");return v.toBase64()})()");
    pieces.push(Buffer.from(data,'base64'));
   }
   const raw=Buffer.concat(pieces);assert.equal(raw.length,info.bytes);
   const view=doc.bufferViews.length;doc.bufferViews.push({buffer:0,byteOffset:offset,byteLength:raw.length,target:name==='index'?34963:34962});
   const accessor={bufferView:view,componentType:info.type==='Float32Array'?5126:info.type==='Uint32Array'?5125:5123,count:info.count,type:size===1?'SCALAR':size===2?'VEC2':'VEC3'};
   if(info.min){accessor.min=info.min;accessor.max=info.max;}
   const id=doc.accessors.length;doc.accessors.push(accessor);if(name==='index')primitive.indices=id;else primitive.attributes[semantic]=id;
   const aligned=pad(raw);buffers.push(aligned);offset+=aligned.length;
  }
  doc.meshes.push({primitives:[primitive]});doc.nodes.push({mesh:i,name:meta.rows[i].name});doc.scenes[0].nodes.push(i);
 }
 doc.buffers=[{byteLength:offset}];const json=pad(Buffer.from(JSON.stringify(doc)),32);const bin=Buffer.concat(buffers);const header=Buffer.alloc(12),jh=Buffer.alloc(8),bh=Buffer.alloc(8);
 header.writeUInt32LE(0x46546c67,0);header.writeUInt32LE(2,4);header.writeUInt32LE(12+8+json.length+8+bin.length,8);
 jh.writeUInt32LE(json.length,0);jh.writeUInt32LE(0x4e4f534a,4);bh.writeUInt32LE(bin.length,0);bh.writeUInt32LE(0x004e4942,4);
 const glb=Buffer.concat([header,jh,json,bh,bin]);const packed=zlib.gzipSync(glb,{level:6});fs.writeFileSync('_site/assets/world165-airport-lake.glb.gz',packed);
 console.log('Stage165 actual baked terrain',JSON.stringify({chunks:meta.rows.length,raw:glb.length,packed:packed.length}));
}
async function run(variant,mobile){
 const device=mobile?'mobile':'desktop',candidate=variant==='candidate';
 await withGame({hook:'world165QA',page:candidate?'world159-qa.html':'world159-baseline.html',width:mobile?390:1000,height:mobile?844:650,mobile,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,'actual interactive startup',180000);
  assert.equal(ready.failed,false);assert.equal(ready.contextLost,false);assert.ok(ready.house&&ready.bootMs>0);result[device+'-'+variant]=ready;
  console.log('WORLD159 Stage165 timing',JSON.stringify({device,variant,...ready}));
  if(!candidate&&!mobile)await bake(q);
  if(candidate){assert.equal(ready.cache?.used,true);const base=result[device+'-baseline'];assert.equal(ready.lake?.terrainChunks,base.lake?.terrainChunks);assert.equal(ready.lake?.changedVertexOccurrences,base.lake?.changedVertexOccurrences);assert.equal(ready.lake?.cutTriangleCandidates,base.lake?.cutTriangleCandidates);}
  const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
  if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
  const before=await q.call();await q.frames(before.frame,2);const initial=await q.shot('01_playable');if(candidate){await q.withKey('KeyS',()=>q.wait(s=>s.camera&&Math.hypot(...s.camera.map((x,i)=>x-initial.camera[i]))>.15,'walking displacement',60000));await q.shot('02_walked');}
 });
}
await run('baseline',false);await run('candidate',false);await run('baseline',true);await run('candidate',true);
fs.writeFileSync('qa-results/prebake-timings.json',JSON.stringify(result,null,2));
fs.copyFileSync('_site/assets/world165-airport-lake.glb.gz','qa-results/world165-airport-lake.glb.gz');
throw Error('PROTOTYPE_ONLY_NO_PUBLICATION');
""")
print("Stage165 real GLB pre-bake prototype prepared")
