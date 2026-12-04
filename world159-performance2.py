from pathlib import Path


def performance2(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,(old[:100],html.count(old))
        html=html.replace(old,new,1)
    # Keep one source triangle offset instead of three copied source vertex indices.
    once('function packTile159(attributes,indices,remap){\n let count=0;', '''function packTile159(attributes,triangles,remap,sourceIndex){
 const length=triangles.length*3;
 const vertexAt=i=>sourceIndex.getX(triangles[Math.floor(i/3)]+i%3);
 let count=0;''')
    once('for(let i=0;i<indices.length;i++){const j=indices[i];if(remap[j]===0)remap[j]=++count;}', 'for(let i=0;i<length;i++){const j=vertexAt(i);if(remap[j]===0)remap[j]=++count;}')
    once('(count<=65536?Uint16Array:Uint32Array)(indices.length),attrs={}', '(count<=65536?Uint16Array:Uint32Array)(length),attrs={}')
    once('for(let i=0;i<indices.length;i++){\n  const j=indices[i],n=remap[j];', 'for(let i=0;i<length;i++){\n  const j=vertexAt(i),n=remap[j];')
    once('for(let i=0;i<indices.length;i++)remap[indices[i]]=0;', 'for(let i=0;i<length;i++)remap[vertexAt(i)]=0;')
    once('const matrix=o.matrixWorld.elements,world=new THREE.Vector3(),step=32,tiles=new Map();\n  const coords=(i)=>[pa.getX(i),pa.getY(i),pa.getZ(i)];', '''const matrix=o.matrixWorld.elements,step=32,tiles=new Map();
  const pack=!!idx&&pa.count>=100000&&!Object.keys(g.morphAttributes).length&&Object.values(g.attributes).every(a=>a.array&&a.count===pa.count&&!a.isInterleavedBufferAttribute&&!a.isInstancedBufferAttribute&&!a.isGLBufferAttribute);
  let sliceStart=performance.now();''')
    once('if(i%12288===0)await yieldBoot146();const key=keyAt(i);', 'if(i%12288===0&&performance.now()-sliceStart>=8){await yieldBoot146();sliceStart=performance.now();}const key=keyAt(i);')
    once('for(const t of tiles.values())t.indices=new Uint32Array(t.count);','for(const t of tiles.values())t.indices=new Uint32Array(pack?t.count/3:t.count);')
    once('if(i%12288===0)await yieldBoot146();const t=tiles.get(keyAt(i));for(let k=0;k<3;k++){const j=idx?idx.getX(i+k):i+k;t.indices[t.at++]=j;t.box.expandByPoint(v.fromBufferAttribute(pa,j));}', 'if(i%12288===0&&performance.now()-sliceStart>=8){await yieldBoot146();sliceStart=performance.now();}const t=tiles.get(keyAt(i));if(pack)t.indices[t.at++]=i;for(let k=0;k<3;k++){const j=idx?idx.getX(i+k):i+k;if(!pack)t.indices[t.at++]=j;t.box.expandByPoint(v.fromBufferAttribute(pa,j));}')
    once('  const pack=!!idx&&pa.count>=100000&&!Object.keys(g.morphAttributes).length&&Object.values(g.attributes).every(a=>a.array&&a.count===pa.count&&!a.isInterleavedBufferAttribute&&!a.isInstancedBufferAttribute&&!a.isGLBufferAttribute);\n  const remap=pack?', '  const remap=pack?')
    once('packTile159(g.attributes,t.indices,remap)', 'packTile159(g.attributes,t.indices,remap,idx)')
    once('mesh.visible=false;o.parent.add(mesh);mesh.updateWorldMatrix(true,false);residenceForestChunks145.push', 'mesh.visible=false;mesh.updateMatrix();mesh.matrixAutoUpdate=false;o.parent.add(mesh);mesh.updateWorldMatrix(true,false);residenceForestChunks145.push')
    once('largestTileBytes:largest,uint16Tiles:small}', 'largestTileBytes:largest,uint16Tiles:small,temporaryIndexBytes:n/3*4,previousTemporaryIndexBytes:n*4}')
    # Keep boot responsive but avoid the fixed thousands of timer yields.
    once('for(const o of meshes){const p=o.geometry.attributes.position,tmp=new THREE.Vector3(),inv=o.matrixWorld.clone().invert();\n for(let i=0;i<p.count;i++){if(i%4096===0)await yieldBoot146();', 'for(const o of meshes){const p=o.geometry.attributes.position,tmp=new THREE.Vector3(),inv=o.matrixWorld.clone().invert();let sliceStart=performance.now();\n for(let i=0;i<p.count;i++){if(i%4096===0&&performance.now()-sliceStart>=8){await yieldBoot146();sliceStart=performance.now();}')
    # Exact conservative hysteresis: distance to a box is 1-Lipschitz, so no visibility can change until the nearest boundary is reached.
    once('function updateResidenceForest145(position){\n for(const c of residenceForestChunks145){const d=c.bounds.distanceToPoint(position);c.mesh.visible=d<(c.mesh.visible?c.range+18:c.range);}\n}', '''const forestCheck159={position:new THREE.Vector3(),margin:0,count:-1};
function updateResidenceForest145(position){
 const cache=forestCheck159;
 if(cache.count===residenceForestChunks145.length&&position.distanceToSquared(cache.position)<cache.margin*cache.margin)return;
 let margin=Infinity;
 for(const c of residenceForestChunks145){const d=c.bounds.distanceToPoint(position);c.mesh.visible=d<(c.mesh.visible?c.range+18:c.range);margin=Math.min(margin,Math.abs(d-(c.mesh.visible?c.range+18:c.range)));}
 cache.position.copy(position);cache.count=residenceForestChunks145.length;cache.margin=Math.max(0,margin-1e-6);
}''')
    # Retain exact collision decisions; only prefilter nearby wall candidates using a 3m grid.
    once(' const stepCount=surfaces.filter(e=>', ''' const wallGrid159=new Map();
 for(const w of walls){const b=w.b;for(let i=Math.floor((b.min.x-.20)/cell);i<=Math.floor((b.max.x+.20)/cell);i++)for(let j=Math.floor((b.min.y-.20)/cell);j<=Math.floor((b.max.y+.20)/cell);j++){const k=i+','+j;if(!wallGrid159.has(k))wallGrid159.set(k,[]);wallGrid159.get(k).push(w);}}
 const stepCount=surfaces.filter(e=>''')
    once('  for(const w of walls){const q=w.b;if(q.max.z<=foot+.30', '  for(const w of wallGrid159.get(key(b.x,b.y))||[]){const q=w.b;if(q.max.z<=foot+.30')
    # Reduce redundant HUD writes, not physics or input sampling.
    once(" $('spd').textContent=String(Math.round(Math.abs(moveSpeed)*3.6));$('alt').textContent='高度 '+Math.max(0,rig.position.y-.05).toFixed(1)+' m';", " const speedText159=String(Math.round(Math.abs(moveSpeed)*3.6)),altText159='高度 '+Math.max(0,rig.position.y-.05).toFixed(1)+' m';if($('spd').textContent!==speedText159)$('spd').textContent=speedText159;if($('alt').textContent!==altText159)$('alt').textContent=altText159;")
    once(" if(mapClock59<.115||(opener.hidden&&$('mapDialog59').hidden))return;", " if(mapClock59<(touchDevice40&&$('mapDialog59').hidden?.18:.115)||(opener.hidden&&$('mapDialog59').hidden))return;")
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(performance2(src.read_bytes()))
