"""Stage99: permanent receiving-room enclosure, clear shared elevator corridor, signed input."""
from pathlib import Path

def stage99(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f"Stage99 anchor {src.count(a)}: {a[:140]}")
        src=src.replace(a,b,1)
    # Three's +Z forward has screen-right -X, hence a right gesture must
    # decrease the world heading. The pre-Stage83 steering path did this.
    rep("yaw:dx*gain*(document.getElementById('cameraX83')?.checked?-1:1)",
        "yaw:-dx*gain*(document.getElementById('cameraX83')?.checked?-1:1)")
    # The previous gallery lacked a front wall/roof. A separate scene hid this
    # omission. Enclose the *physical* receiving chamber permanently, with
    # sides returning to the existing gallery at z=4.2. The front room is
    # wide enough for its real deck and terminal; no camera/phase visibility.
    rep("const b1Gallery=new T.Group();b1Gallery.name='B1 open residential collection';scene.add(b1Gallery);",
        """const b1Gallery=new T.Group();b1Gallery.name='B1 open residential collection';scene.add(b1Gallery);
 const shell99=new T.Group();shell99.name='B1 permanent receiving room envelope';scene.add(shell99);
 batch(shell99,upperWall,[[0,2.31,-8.16,19.6,4.62,.32],[-9.78,2.31,-1.85,.32,4.62,12.3],[9.78,2.31,-1.85,.32,4.62,12.3],[-12.62,2.31,4.12,5.49,4.62,.32],[12.62,2.31,4.12,5.49,4.62,.32],[-15.4,4.55,26.95,.24,.20,45.7],[15.4,4.55,26.95,.24,.20,45.7],[0,4.55,49.78,31,.20,.30]]);
 batch(shell99,upperRib,[[0,4.70,-2.75,19.9,.18,11.3]]);
 batch(shell99,upperWhite,[[0,4.30,-5.5,3.4,.07,.10],[-5.2,4.30,0,3.4,.07,.10],[5.2,4.30,0,3.4,.07,.10]]);
 """)
    # The gallery roof previously projected into the passenger shaft.
    # Stop the slab inside the back wall, leaving shaft clear from B1 to 1F.
    rep("[[0,4.70,27,31,.18,49],...ribs]",
        "[[0,4.70,26.10,31,.18,47.2],...ribs]")
    rep("const passenger=new T.Group();passenger.name='Passenger lift / 1F B1 B2 B3';scene.add(passenger);",
        """const passenger=new T.Group();passenger.name='Passenger lift / 1F B1 B2 B3';scene.add(passenger);
 const shaftShell99=new T.Group();shaftShell99.name='Permanent passenger shaft enclosure';passenger.add(shaftShell99);
 batch(shaftShell99,upperWall,[[-1.31,-7.20,52.08,.22,26.8,4.54],[1.31,-7.20,52.08,.22,26.8,4.54],[0,-7.30,54.29,2.84,26.6,.22]]);
 """)
    # Original residence B1 geometry and generated garage overlap in world
    # space. Cut only the volume physically occupied by the new gallery and
    # the passage to the cabin. Clip triangles, retaining material, UVs,
    # vertex colours and normals; keep original mesh identity for actions.
    # Residence coordinates: garage origin is (33.70,74.96,-5.976),
    # garage +z is residence -y; no world transform assumption at load time.
    rep("function cutHomeShaft159(T,root,house){", r"""function cutGarageInterior99(T,root,house){
 const boxes=[
  [[23.83,70.76,-5.954],[43.57,83.12,-1.46]],
  [[18.24,25.05,-5.954],[49.16,70.76,-1.46]],
  [[32.48,20.64,-5.954],[34.92,25.38,.03]]
 ];
 root.updateWorldMatrix(true,true);const inv=root.matrixWorld.clone().invert(),stats=[];
 const overlaps=(b,l,h)=>b.min.x<h[0]&&b.max.x>l[0]&&b.min.y<h[1]&&b.max.y>l[1]&&b.min.z<h[2]&&b.max.z>l[2];
 const split=(poly,axis,lim,sign)=>{
  const inside=[],outside=[];
  for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length],da=(a.p.getComponent(axis)-lim)*sign,db=(b.p.getComponent(axis)-lim)*sign;
   (da>=0?inside:outside).push(a);
   if((da>=0)!==(db>=0)){const t=da/(da-db),p=a.p.clone().lerp(b.p,t),attrs=a.attrs.map((ar,k)=>ar.map((v,j)=>v+(b.attrs[k][j]-v)*t)),q={p,attrs};inside.push(q);outside.push(q);}
  }return [inside,outside];
 };
 house.traverse(o=>{
  if(!o.isMesh||o.isSkinnedMesh||o.isInstancedMesh||!o.geometry?.attributes.position||!o.visible)return;
  const old=o.geometry,m=inv.clone().multiply(o.matrixWorld);if(!old.boundingBox)old.computeBoundingBox();
  const bounds=old.boundingBox.clone().applyMatrix4(m),relevant=boxes.filter(([l,h])=>overlaps(bounds,l,h));if(!relevant.length)return;
  const source=old.index?old.toNonIndexed():old,entries=Object.entries(source.attributes);
  if(entries.some(([,a])=>a.isInterleavedBufferAttribute)||Object.keys(source.morphAttributes).length)return;
  const groups=source.groups.length?source.groups:[{start:0,count:source.attributes.position.count,materialIndex:0}];
  const out=entries.map(()=>[]),newGroups=[];let changed=0;
  for(const group of groups){const start=out[0].length/entries[0][1].itemSize;
   for(let i=group.start;i+2<group.start+group.count;i+=3){
    let polygons=[[0,1,2].map(j=>({p:new T.Vector3().fromBufferAttribute(source.attributes.position,i+j).applyMatrix4(m),
      attrs:entries.map(([,a])=>Array.from(a.array.subarray((i+j)*a.itemSize,(i+j+1)*a.itemSize)))}))];
    for(const [lo,hi] of relevant){const next=[];for(const poly of polygons){
     const b=new T.Box3().setFromPoints(poly.map(v=>v.p));if(!overlaps(b,lo,hi)){next.push(poly);continue;}
     let inside=poly;const outside=[];for(let k=0;k<6&&inside.length>=3;k++){const axis=k%3,sign=k<3?1:-1,[a,b]=split(inside,axis,(sign===1?lo:hi)[axis],sign);inside=a;if(b.length>=3)outside.push(b);}
     if(inside.length>=3){changed++;next.push(...outside);}else next.push(poly);
    }polygons=next;}
    for(const poly of polygons)for(let k=1;k+1<poly.length;k++)for(const vertex of [poly[0],poly[k],poly[k+1]])vertex.attrs.forEach((a,j)=>out[j].push(...a));
   }const count=out[0].length/entries[0][1].itemSize-start;if(count)newGroups.push({start,count,materialIndex:group.materialIndex});
  }
  if(changed){const g=new T.BufferGeometry();entries.forEach(([name,a],i)=>g.setAttribute(name,new T.BufferAttribute(new a.array.constructor(out[i]),a.itemSize,a.normalized)));if(source.groups.length)newGroups.forEach(x=>g.addGroup(x.start,x.count,x.materialIndex));g.computeBoundingBox();g.computeBoundingSphere();o.geometry=g;stats.push({name:o.name,cut:changed,before:source.attributes.position.count/3,after:g.attributes.position.count/3});}
  if(source!==old)source.dispose();
 });
 return stats;
}
function cutHomeShaft159(T,root,house){""")
    rep("cutHomeShaft159(THREE,root,gltf.scene);root.add(makeHomeLift159(THREE));",
        "cutHomeShaft159(THREE,root,gltf.scene);state.garageCuts99=cutGarageInterior99(THREE,root,gltf.scene);root.add(makeHomeLift159(THREE));")
    # QA: actual scene, camera, screenshot; no reparenting or hiding geometry.
    # Six supported B1 locations plus lower floors and physical 1F landing.
    rep(" if(new URLSearchParams(location.search).has('verify86'))window.world159Input86=(mode)=>{",
        r""" if(new URLSearchParams(location.search).has('verify99'))window.world159LiftState99=()=>{
  if(!ready||!collision159||!human119.actor())return null;
  const a=human119.actor(),o=parkingOrigin159(),p=a.position.clone().sub(o);p.y-=1.01;
  const button=(sel)=>{const b=document.querySelector(sel);if(!b)return null;const r=b.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2;return {x,y,hit:document.elementFromPoint(x,y)===b,hidden:!r.width||!r.height||b.disabled};};
  return {frame:renderer.info.render.frame,foot:p.toArray(),inCabin:ap159.inPassenger,y:ap159.passengerY,phase:ap159.passengerPhase,door:ap159.passengerDoor,visible:a.visible,main:a.parent===scene&&parkingScene159.scene.parent===scene,background:!!scene.background,lost:renderer.getContext().isContextLost(),camera:camera.position.toArray(),button:button('#apLiftPanel159 [data-floor="6.106"]'),leave:button('#apLiftLeave159')};
 };
 if(new URLSearchParams(location.search).has('verify99'))window.world159Survey99=(name)=>{
  if(!ready||!collision159||human119.state!=='walk')return null;
  const g=ensureGarage90(),o=parkingOrigin159(),actor=human119.actor();
  const sites={terminal:[2.8,0,4.95],front:[2.8,0,3.4],galleryNear:[0,0,12],galleryMid:[0,0,25],galleryRear:[0,0,42],liftApproach:[0,0,48.9],b2:[0,-12,47],b3:[0,-20,47],houseLanding:[0,6.106,54.8]};
  const [site,dir='forward']=String(name).split(':');if(!sites[site])throw Error('Unknown physical survey '+name);
  const [x,y,z]=sites[site],yaw={forward:0,right:-Math.PI/2,back:Math.PI,left:Math.PI/2}[dir];
  lift145.phase='basement';ap159.inPassenger=false;ap159.atHouse=site==='houseLanding';ap159.walkFloor=y;ap159.view='walk';ap159.passengerY=y;ap159.passengerDoor=1;ap159.passengerPhase='idle';syncPassenger88();
  human119.spawnWalk(o.clone().add(new THREE.Vector3(x,y,z)),yaw);window.world159WalkView75=0;orbitYaw=yaw-carYaw;orbitPitch=.15;walkDistance159=3.15;human119.camera(1);
  ap159.lastFrame=-Infinity;apTick159(.0167);camera.updateMatrixWorld(true);
  const foot=actor.position.clone().sub(o);foot.y-=1.01;
  const ray=new THREE.Raycaster();ray.near=.025;const terrain=northernTerrain28.getObjectByName('WORLD143_SouthCliffTerrain');
  const roots=[root,g,terrain].filter(Boolean);
  const cast=(start,direction,far)=>{ray.set(start,direction);ray.far=far;const hits=ray.intersectObjects(roots,true).filter(h=>visible80(h.object)&&(!h.object.material?.transparent||h.object.material.opacity>.5));
   const h=hits[0];if(!h)return null;let group=h.object;while(group.parent&&group.parent!==scene&&group.parent!==root&&group.parent!==g&&group.parent!==northernTerrain28)group=group.parent;
   const owner=(()=>{for(let a=h.object;a;a=a.parent){if(a===g)return 'garage';if(a===root)return 'residence';if(a===terrain)return 'terrain';}return 'other';})();
   return {name:h.object.name||group.name,owner,distance:h.distance,point:h.point.toArray()};};
  const eye=o.clone().add(new THREE.Vector3(x,y+1.6,z));
  const ahead=cast(eye,new THREE.Vector3(0,0,1),Math.max(3,54.5-z)),left=cast(eye,new THREE.Vector3(1,0,0),25),right=cast(eye,new THREE.Vector3(-1,0,0),25),above=cast(eye,new THREE.Vector3(0,1,0),8),back=cast(eye,new THREE.Vector3(0,0,-1),65);
  const d=camera.getWorldDirection(new THREE.Vector3()),r=new THREE.Vector3().setFromMatrixColumn(camera.matrixWorld,0);
  const floor=site==='houseLanding'?liftGround71(...actor.position.clone().add(new THREE.Vector3(0,-1.01,0)).toArray()):parkingGround159(actor.position.x,actor.position.y-1.01,actor.position.z);
  return {name,foot:foot.toArray(),camera:camera.position.toArray(),forward:d.toArray(),right:r.toArray(),frame:renderer.info.render.frame,main:root.parent===scene&&g.parent===scene&&actor.parent===scene,background:!!scene.background,lost:renderer.getContext().isContextLost(),calls:renderer.info.render.calls,floor:Number.isFinite(floor),ahead,left,right,above,back,cuts:state.garageCuts99,passenger:parkingScene159.cabin.getWorldPosition(new THREE.Vector3()).toArray(),image:renderer.domElement.toDataURL('image/png')};
 };
 if(new URLSearchParams(location.search).has('verify86'))window.world159Input86=(mode)=>{""")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage99(Path(sys.argv[1]).read_bytes()))
