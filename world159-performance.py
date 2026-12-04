from pathlib import Path

JS = r'''// WORLD159: lossless per-tile vertex packing; no geometry simplification.
function packTile159(attributes,indices,remap){
 let count=0;
 for(let i=0;i<indices.length;i++){const j=indices[i];if(remap[j]===0)remap[j]=++count;}
 const local=new (count<=65536?Uint16Array:Uint32Array)(indices.length),attrs={},pairs=[];
 for(const [name,a] of Object.entries(attributes)){
  const dest=new a.array.constructor(count*a.itemSize);attrs[name]=new THREE.BufferAttribute(dest,a.itemSize,a.normalized);pairs.push([a.array,dest,a.itemSize]);
 }
 for(let i=0;i<indices.length;i++){
  const j=indices[i],n=remap[j];
  if(n>0){const k=n-1;for(const [src,dest,stride] of pairs){const base=j*stride,to=k*stride;for(let c=0;c<stride;c++)dest[to+c]=src[base+c];}remap[j]=-n;local[i]=k;}
  else local[i]=-n-1;
 }
 for(let i=0;i<indices.length;i++)remap[indices[i]]=0;
 return {attributes:attrs,indices:local,count};
}
const perf159={forest:[],loading:{active:0,peak:0,limit:touchDevice40?2:4},last:null};
const assetQueue159=[];
function pumpAssets159(){
 while(perf159.loading.active<perf159.loading.limit&&assetQueue159.length){
  const job=assetQueue159.shift();perf159.loading.active++;perf159.loading.peak=Math.max(perf159.loading.peak,perf159.loading.active);
  Promise.resolve().then(()=>new GLTFLoader().loadAsync(job.url)).then(job.resolve,job.reject).finally(()=>{perf159.loading.active--;pumpAssets159();});
 }
}
function loadAsset159(url){return new Promise((resolve,reject)=>{assetQueue159.push({url,resolve,reject});pumpAssets159();});}
let perfTime159=0,perfFrames159=0,perfSeconds159=0;
function samplePerf159(delta){
 perfFrames159++;perfSeconds159+=delta;
 const now=performance.now();if(now-perfTime159<2000)return;perfTime159=now;
 perf159.last={fps:perfSeconds159>0?Math.round(perfFrames159/perfSeconds159):0,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures,pixelRatio:renderer.getPixelRatio(),lift:window.world120Residence?.liftPhase145(),quality:$('quality').value};
 perfFrames159=0;perfSeconds159=0;
}
window.world159Performance=()=>JSON.parse(JSON.stringify(perf159));
'''

def performance_patch(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, (old[:100],html.count(old))
        html=html.replace(old,new,1)
    once('const residenceForestChunks145=[];', JS+'\nconst residenceForestChunks145=[];')
    once('  for(const [key,t] of tiles){const geo=new THREE.BufferGeometry();for(const [name,attr] of Object.entries(g.attributes))geo.setAttribute(name,attr);geo.setIndex(new THREE.BufferAttribute(t.indices,1));geo.boundingBox=t.box;geo.boundingSphere=t.box.getBoundingSphere(new THREE.Sphere());const mesh=new THREE.Mesh(geo,o.material);mesh.name=o.name+\' / LOD \'+key;mesh.position.copy(o.position);mesh.quaternion.copy(o.quaternion);mesh.scale.copy(o.scale);mesh.receiveShadow=o.receiveShadow;mesh.castShadow=false;mesh.visible=false;o.parent.add(mesh);mesh.updateWorldMatrix(true,false);residenceForestChunks145.push({mesh,bounds:t.box.clone().applyMatrix4(mesh.matrixWorld),range});}\n  o.parent.remove(o);', '''  // For ordinary indexed forest meshes only, give each visible tile its own compact buffers.
  // Preserve every triangle, attribute component, winding and original bounds.
  const pack=!!idx&&pa.count>=100000&&!Object.keys(g.morphAttributes).length&&Object.values(g.attributes).every(a=>a.array&&a.count===pa.count&&!a.isInterleavedBufferAttribute&&!a.isInstancedBufferAttribute&&!a.isGLBufferAttribute);
  const remap=pack?new Int32Array(pa.count):null;
  const sharedBytes=Object.values(g.attributes).reduce((n,a)=>n+(a.array?.byteLength||0),0);
  let packedBytes=0,vertices=0,small=0,largest=0;
  for(const [key,t] of tiles){
   const geo=new THREE.BufferGeometry();
   if(pack){const p=packTile159(g.attributes,t.indices,remap);let bytes=p.indices.byteLength;for(const [name,attr] of Object.entries(p.attributes)){geo.setAttribute(name,attr);bytes+=attr.array.byteLength;}geo.setIndex(new THREE.BufferAttribute(p.indices,1));vertices+=p.count;packedBytes+=bytes;largest=Math.max(largest,bytes);if(p.indices instanceof Uint16Array)small++;}
   else{for(const [name,attr] of Object.entries(g.attributes))geo.setAttribute(name,attr);geo.setIndex(new THREE.BufferAttribute(t.indices,1));}
   geo.boundingBox=t.box;geo.boundingSphere=t.box.getBoundingSphere(new THREE.Sphere());const mesh=new THREE.Mesh(geo,o.material);mesh.name=o.name+' / LOD '+key;mesh.position.copy(o.position);mesh.quaternion.copy(o.quaternion);mesh.scale.copy(o.scale);mesh.receiveShadow=o.receiveShadow;mesh.castShadow=false;mesh.visible=false;o.parent.add(mesh);mesh.updateWorldMatrix(true,false);residenceForestChunks145.push({mesh,bounds:t.box.clone().applyMatrix4(mesh.matrixWorld),range});
   if(pack)t.indices=null;await yieldBoot146();
  }
  o.parent.remove(o);
  if(pack){let shared=false;root.traverse(m=>{if(m.isMesh&&m.geometry===g)shared=true;});if(!shared)g.dispose();perf159.forest.push({name:root.name||o.name,tiles:tiles.size,verticesBefore:pa.count,verticesAfter:vertices,triangles:n/3,bytesBefore:sharedBytes+n*4,bytesAfter:packedBytes,largestTileBytes:largest,uint16Tiles:small});}''')
    # Limit concurrent estate model decoding without changing the existing readiness gate.
    import re
    start=html.index(b'const cliff120=(()=>{');end=html.index(b'function coast143XZ',start)
    section=html[start:end]
    section,num=re.subn(rb"new GLTFLoader\(\)\.loadAsync\(('assets/[^']+\.glb')\)",rb'loadAsset159(\1)',section)
    assert num==13,num
    html=html[:start]+section+html[end:]
    # Layout polling remains responsive to resize events; avoid repeated style/layout reads at 60 fps.
    once(' if(uiClock60<.09)return;', ' if(uiClock60<(touchDevice40?.18:.09))return;')
    once('const frameDelta=isolated63?1/60:frameClock.getDelta(),dt=Math.min(frameDelta,.05);updateLayout60(dt);','const frameDelta=isolated63?1/60:frameClock.getDelta(),dt=Math.min(frameDelta,.05);if(ready&&!isolated63)samplePerf159(frameDelta);updateLayout60(dt);')
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(performance_patch(src.read_bytes()))
