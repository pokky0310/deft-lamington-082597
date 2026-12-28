// Read-only source mechanics snapshot from original Stage207. Original collision proxies,
// not replacement geometry. Snapshot after boot and retain actual house-local coordinate system.
window.__world159MechanicsCapture = () => {
  window.__w159Frozen=true;
  const r=window.__w159Physics();
  r.house.updateMatrixWorld(true);
  const c=r.collision, rev=r.house.matrixWorld.clone().invert(), V=r.house.position.constructor;
  const a=x=>x?.toArray?.()||null;
  const bounds=b=>({min:a(b.min),max:a(b.max)});
  const path=o=>{let p=[];for(let t=o;t&&t!==r.house;t=t.parent){p.unshift({name:t.name,childIndex:t.parent?.children.indexOf(t)??-1})}return p};
  const raw=(v)=>{const u=new Uint8Array(v.buffer,v.byteOffset,v.byteLength);let s="";for(let i=0;i<u.length;i+=16384)s+=String.fromCharCode(...u.subarray(i,i+16384));return btoa(s)};
  const meshes=[], cache=new Map();
  const mesh=o=>{
    const g=o.geometry,pos=g.attributes.position, key=g.uuid;
    let id=cache.get(key);
    if(id===undefined){
      const xyz=new Float32Array(pos.count*3);
      for(let i=0;i<pos.count;i++){xyz[3*i]=pos.getX(i);xyz[3*i+1]=pos.getY(i);xyz[3*i+2]=pos.getZ(i)}
      const idx=g.index?Uint32Array.from(g.index.array):Uint32Array.from({length:pos.count},(_,i)=>i);
      const start=g.drawRange.start,end=Math.min(idx.length,Number.isFinite(g.drawRange.count)?start+g.drawRange.count:idx.length);
      const indices=idx.slice(start,end);
      if(indices.length%3||indices.some(i=>i>=pos.count))throw Error("Invalid source collider");
      id=meshes.length;cache.set(key,id);
      meshes.push({vertexCount:pos.count,indexCount:indices.length,positionF32:raw(xyz),indicesU32:raw(indices)});
    }
    return {meshIndex:id,matrix:a(o.matrixWorld)};
  };
  const surfaces=c.surfaces.map(x=>({name:x.name,bounds:bounds(x.b),...mesh(x.m)}));
  const walls=c.walls.map(x=>({name:x.name,bounds:bounds(x.b),...(x.mesh?mesh(x.mesh):{})}));
  const dynamic=c.dynamic.map(x=>{x.o.updateWorldMatrix(true,false);return {name:x.name,path:path(x.o),bounds:bounds(x.o.geometry.boundingBox.clone().applyMatrix4(rev.clone().multiply(x.o.matrixWorld)))}});
  const local=r.house.worldToLocal(r.spawn.clone());
  const ground=c.height(local.x,local.y,local.z);
  const samples=[];
  // Actual source height/blocked oracle near the spawn, useful for native parity tests.
  for(let y=-2;y<=2;y+=.5)for(let x=-2;x<=2;x+=.5){
    const point=local.clone().add(new V(x,y,0)), h=c.height(point.x,point.y,point.z);
    samples.push({from:a(local),to:a(point),height:h,blocked:c.blocked(local,point)});
  }
  const p=r.parking,l=r.lift;
  return {schema:"W159_ORIGINAL_MECHANICS_1",baseline:"WORLD159 Stage207 mobile",stats:c.stats,houseMatrix:a(r.house.matrixWorld),
    spawn:a(r.spawn),spawnLocal:a(local),spawnFloor:ground,
    parking:Object.fromEntries(Object.entries(p).filter(([k,v])=>typeof v==="number"||typeof v==="string")),
    lift:{phase:l.phase,level:l.level,heading:l.heading,parts:l.parts.map(v=>({name:v.mesh.name,path:path(v.mesh),initialLocalZ:v.z,position:a(v.mesh.position),worldPosition:a(v.mesh.getWorldPosition(new V()))}))},
    player:r.player.snapshot?.(),carPosition:a(r.car.position),carQuaternion:a(r.car.quaternion),
    cameraPosition:a(r.camera.position),cameraQuaternion:a(r.camera.quaternion),cameraFov:r.camera.fov,cameraNear:r.camera.near,cameraFar:r.camera.far,
    surfaces,walls,dynamic,meshes,samples,scope:"Actual original residence walk surfaces, walls and dynamic door boxes. Not Unity physics verification."};
};
