"""Stage95: retain real-time controls/transport on slow renderers and batch static exhibits."""
from pathlib import Path

def stage95(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f"Stage95 anchor {src.count(a)}: {a[:90]}")
        src=src.replace(a,b,1)
    # At 0.04 render FPS the previous .05 cap discarded almost the entire
    # elapsed interval. Never increase a physics collision step: use at most
    # ten 50ms substeps, bounded to prevent a tab-resume teleport.
    rep("window.world120Residence.liftTick145(dt))return;",
        "window.world120Residence.liftTick145(Math.min(frameDelta,.5)))return;")
    rep("dt=Math.min(.10,ap159.carryDt);ap159.carryDt=0;",
        "dt=Math.min(.5,ap159.carryDt);ap159.carryDt=0;")
    rep("  human119.step(dt);liftWalkStep71();",
        """  const walkSteps95=Math.max(1,Math.ceil(dt/.05));
  for(let step95=0;step95<walkSteps95;step95++){human119.step(dt/walkSteps95);liftWalkStep71();}
  """)
    rep("  passengerStep159(ap159,dt);\n  syncPassenger88();",
        """  const steps95=Math.max(1,Math.ceil(dt/.05));
  for(let i=0;i<steps95;i++)passengerStep159(ap159,dt/steps95);
  syncPassenger88();""")
    # Camera and traffic retain their original bounded smoothing step.  Only
    # physical clocks catch up; a slow renderer must not snap the viewpoint.
    rep("  if(!ap159.inPassenger)human119.camera(dt);",
        "  const cameraDt95=Math.min(dt,.05);if(!ap159.inPassenger)human119.camera(cameraDt95);")
    # Match the garage-only collision recovery with its lookAt anchor;
    # the ordinary worldCamera83 has its own dt and must stay unchanged.
    rep("recoverCamera80(camera,anchor,desired,safe,dt));camera.lookAt(anchor);avatarFade83",
        "recoverCamera80(camera,anchor,desired,safe,cameraDt95));camera.lookAt(anchor);avatarFade83")
    rep("  if(ap159.inPassenger)cabinEye71(camera,actor,null,dt);",
        "  if(ap159.inPassenger)cabinEye71(camera,actor,null,cameraDt95);")
    rep("updateTraffic55(dt);updateMap59(dt);renderMain90('garage-walk',dt);",
        "updateTraffic55(cameraDt95);updateMap59(cameraDt95);renderMain90('garage-walk',cameraDt95);")
    rep("  if(ap159.atHouse||ap159.inPassenger&&ap159.passengerY>homeLift159.height-.04&&ap159.passengerPhase!=='moving'){",
        "  dt=Math.min(dt,.05); // remaining work is visual, not simulation\n  if(ap159.atHouse||ap159.inPassenger&&ap159.passengerY>homeLift159.height-.04&&ap159.passengerPhase!=='moving'){")
    # Static gallery copies only; preserve exact opaque geometry and material.
    # Shared source meshes/materials, active rig, glass, morphs and animated
    # mechanisms are never modified. Merged geometry is owned by the clone.
    rep(" const displayClones=new Map();let nextCloneAt159=0,lastFavorites159=null;",
        """ const displayClones=new Map();let nextCloneAt159=0,lastFavorites159=null;
 function compactDisplay95(clone){
  const groups=new Map(),inverse=new T.Matrix4(),mx=new T.Matrix4();
  clone.updateWorldMatrix(true,true);inverse.copy(clone.matrixWorld).invert();
  clone.traverseVisible(o=>{
   const g=o.geometry,m=o.material;
   if(o===clone||!o.isMesh||o.isInstancedMesh||o.isSkinnedMesh||o.children.length||!g||!m||Array.isArray(m)||m.transparent||m.opacity!==1||m.alphaTest||m.transmission||m.clippingPlanes?.length||!m.visible||o.morphTargetInfluences||Object.keys(g.morphAttributes).length||g.drawRange.start!==0||g.drawRange.count!==Infinity||!g.attributes.position||/shadow/i.test(o.name))return;
   if(!(m.isMeshStandardMaterial||m.isMeshBasicMaterial||m.isMeshPhongMaterial||m.isMeshLambertMaterial))return;
   mx.multiplyMatrices(inverse,o.matrixWorld);if(mx.determinant()<=0)return;
   const entries=Object.entries(g.attributes).sort(([a],[b])=>a.localeCompare(b));
   if(entries.some(([,a])=>a.isInterleavedBufferAttribute||!a.array||a.isInstancedBufferAttribute))return;
   const key=[m.uuid,!!g.index,o.castShadow,o.receiveShadow,o.layers.mask,o.renderOrder,o.frustumCulled,...entries.map(([n,a])=>[n,a.itemSize,a.normalized,a.array.constructor.name].join(':'))].join('|');
   if(!groups.has(key))groups.set(key,[]);groups.get(key).push(o);
  });
  let before=0,after=0,triangles=0;
  for(const list of groups.values()){
   for(let offset=0;offset<list.length;offset+=64){
    const items=list.slice(offset,offset+64);if(items.length<2)continue;
    const copies=items.map(o=>o.geometry.clone().applyMatrix4(new T.Matrix4().multiplyMatrices(inverse,o.matrixWorld)));
    const merged=mergeGeometries(copies,false);
    const expected=copies.reduce((n,g)=>n+(g.index?.count??g.attributes.position.count),0);
    copies.forEach(g=>g.dispose());
    if(!merged)continue;
    if((merged.index?.count??merged.attributes.position.count)!==expected){merged.dispose();continue;}
    merged.computeBoundingBox();merged.computeBoundingSphere();
    const first=items[0],mesh=new T.Mesh(merged,first.material);
    mesh.name='B1 batched static exhibit';mesh.castShadow=first.castShadow;mesh.receiveShadow=first.receiveShadow;mesh.layers.mask=first.layers.mask;mesh.renderOrder=first.renderOrder;mesh.frustumCulled=first.frustumCulled;mesh.userData.ownedDisplay95=true;
    items.forEach(o=>o.removeFromParent());clone.add(mesh);
    before+=items.length;after++;triangles+=expected/3;
   }
  }
  clone.userData.batch95={before,after,triangles};
 }
 function invalidateDisplay97(){scene.userData.displayRevision97=(scene.userData.displayRevision97||0)+1;}
 function displayAudit95(){let before=0,after=0,triangles=0;for(const clone of displayClones.values()){const a=clone.userData.batch95;if(a){before+=a.before;after+=a.after;triangles+=a.triangles;}}return {count:displayClones.size,before,after,triangles};}
 """)
    rep("clone.removeFromParent();displayClones.delete(id);continue;",
        "clone.traverse(o=>{if(o.userData.ownedDisplay95)o.geometry.dispose();});clone.removeFromParent();displayClones.delete(id);invalidateDisplay97();continue;")
    rep("clone.name='B1 static '+id;clone.visible=true;const p=parkingPlan159(ids,id);",
        "clone.name='B1 static '+id;clone.visible=true;compactDisplay95(clone);const p=parkingPlan159(ids,id);")
    rep("displayClones.set(id,clone);nextCloneAt159=now+500;",
        "displayClones.set(id,clone);invalidateDisplay97();nextCloneAt159=now+500;")
    # Moving a favorite to another bay changes the physical collision index.
    rep("positionDisplay159(clone,p);clone.userData.slot159=fav.indexOf(id);}}if(!show",
        "positionDisplay159(clone,p);if(clone.userData.slot159!==fav.indexOf(id))invalidateDisplay97();clone.userData.slot159=fav.indexOf(id);}}if(!show")
    rep("let index=garageCameraCache80.get(s);if(index)return index;",
        "const revision97=s.userData.displayRevision97||0;let index=garageCameraCache80.get(s);if(index&&index.revision97===revision97)return index;")
    rep("index={grid,large,items,cell};garageCameraCache80.set(s,index);",
        "index={grid,large,items,cell,revision97};garageCameraCache80.set(s,index);")
    rep("view,physicalView90,lightNear91,decks,passengerPose,setDisplays,",
        "view,physicalView90,lightNear91,decks,passengerPose,setDisplays,displayAudit95,")
    rep("calls:renderer.info.render.calls,render:lastWorldRender90?.kind",
        "calls:renderer.info.render.calls,batch95:parkingScene159.displayAudit95(),render:lastWorldRender90?.kind")
    # Stage98: isolate the existing seeded ascent drag fixture from wall-clock
    # screenshot/CDP latency. Only the lift age is held; real rendering and
    # camera/input continue. Normal startup verify94 never activates this.
    rep("const lift145={phase:'outside',age:0,armed:true,parts:[],start:null,heading:0,level:.13};",
        "const lift145={phase:'outside',age:0,armed:true,parts:[],start:null,heading:0,level:.13};let liftDragHold98=false;")
    rep("window.world159Input86=(mode)=>{\n  if(!ready||!collision159)return null;",
        "window.world159Input86=(mode)=>{\n  if(!ready||!collision159)return null;\n  if(mode!=null)liftDragHold98=false;")
    rep("else{lift145.phase='ascending';lift145.age=.8;setLiftLevel145(liftFloor145);liftPlace145(liftFloor145);apVisible159(false);}",
        "else{lift145.phase='ascending';lift145.age=.8;liftDragHold98=true;setLiftLevel145(liftFloor145);liftPlace145(liftFloor145);apVisible159(false);}")
    rep("lift145.age+=dt;const phase=lift145.phase;",
        "lift145.age+=liftDragHold98&&lift145.phase==='ascending'?0:dt;const phase=lift145.phase;")
    rep("phase91:lift145.phase,camera91:",
        "phase91:lift145.phase,age98:lift145.age,hold98:liftDragHold98,camera91:")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage95(Path(sys.argv[1]).read_bytes()))
