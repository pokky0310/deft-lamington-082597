from pathlib import Path
def stage70(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage70 anchor",old[:110],html.count(old))
        html=html.replace(old,new,1)
    # Reverse the CURRENT drag direction (as requested), not the earlier description.
    once("dx=e.clientX-mx,dy=e.clientY-my;", "dx=e.clientX-mx,dy=my-e.clientY;")
    once("orbitPitch-(e.clientY-ap159.drag.y)*.005,-.75,1.1", "orbitPitch+(e.clientY-ap159.drag.y)*.005,-1.55334,1.55334")
    once("orbitPitch+dy*gain*.8,-.66,1.04", "orbitPitch+dy*gain*.8,-1.55334,1.55334")
    once("orbitPitch+dy*gain*.7,firstPerson?-.83:-.52,1.25", "orbitPitch+dy*gain*.7,-1.55334,1.55334")
    once("orbitPitch+dy*gain*.7,firstPerson?-1.05:-.38,firstPerson?1.05:1.25", "orbitPitch+dy*gain*.7,-1.55334,1.55334")
    once("(game.cameraPitch?.()??.22)-.22+.15,-.66,1.10", "(game.cameraPitch?.()??.22),-1.55334,1.55334")
    # Same near-pole angle for first person, third person and underwater orbit.
    # Keep the 1 degree margin to avoid lookAt singularities.
    html=html.replace(b"orbitPitch-.22,-.75,1.0",b"-orbitPitch,-1.55334,1.55334")
    html=html.replace(b"Math.tan(orbitPitch-.22)",b"Math.tan(THREE.MathUtils.clamp(orbitPitch,-1.55334,1.55334))")
    html=html.replace(b"-1.33,1.33",b"-1.55334,1.55334")
    # Do not force the vertical angle back to its initial position after the user lets go.
    once("if(frontView108||Math.abs(orbitPitch-.22)>.001)orbitPitch=THREE.MathUtils.damp(orbitPitch,.22,.22,dt);",
         "/* Stage70: preserve manually selected vertical orbit. */")
    # Keep the terrain target and camera orbit on the same pivot, eliminating the
    # offset that previously prevented a nearly vertical view from being reached.
    once("cPos.set(rig.position.x-Math.sin(angle)*radius,rig.position.y+2.4+distance*Math.sin(orbitPitch)+lift,rig.position.z-Math.cos(angle)*radius);",
         "cPos.copy(followAim114.copy(look).addScaledVector(forward,1.5+2.4*airCamera114));cPos.x-=Math.sin(angle)*radius;cPos.y+=distance*Math.sin(orbitPitch);cPos.z-=Math.cos(angle)*radius;")
    # Separate natural height from the imported coastal mesh. The original coarse
    # surface at the old north edge must no longer inherit a rectangular plateau.
    once("function joinedHeight36E(x,z){\n const modified=estateHeight122(x,z);if(modified!==null)return modified;",
         "function joinedHeight36E(x,z){\n const modified=estateHeight122(x,z);if(modified===null)return naturalHeight70(x,z);if(window.world143Done)return modified;const edge=THREE.MathUtils.smoothstep(z,estateTerrain122.bounds[2],estateTerrain122.bounds[2]+112);return THREE.MathUtils.lerp(naturalHeight70(x,z),modified,edge);\n}\nfunction naturalHeight70(x,z){")
    # Real coast patch is modified before creating the mesh and collision index.
    anchor="let estateProgress146=0;\nasync function applySouth143(){"
    once(anchor,Path(__file__).with_name("world159-valley70.js").read_text()+"\n"+anchor)
    once("const eb=coast143Terrain.bounds;let count=0;const keep=(x,z)=>!(x>eb[0]&&x<eb[1]&&z>eb[2]&&z<eb[3]);",
         "const eb=coast143Terrain.bounds;let count=0;blendValley70(coast143Terrain);")
    start=html.index(b" for(const o of tiles){const g=o.geometry,p=g.attributes.position,idx=g.index;const ids=[];")
    end=html.index(b" const geo=new THREE.BufferGeometry();geo.setAttribute('position',new THREE.Float32BufferAttribute(coast143Terrain.v,3));",start)
    html=html[:start]+b" for(const o of tiles){count+=cutTerrain70(o,eb);}\n valleyAudit70.cutTriangles=count;\n"+html[end:]
    # Thin the existing forest further. Reserve 80 new anchors on the far side
    # of the western valley, using the actual rendered surface height.
    once("const target=Math.min(treeCount32,1200),grid=new Map(),kept=[],chosen=new Set();",
         "const target=Math.min(treeCount32,820),grid=new Map(),kept=[],chosen=new Set();")
    once("forestRecords47.length=0;for(const r of records)forestRecords47.push(r);treeCount32=records.length;\n return {before:originalForestCount63,after:treeCount32,retainedOriginalPositions:true};",
         """let farAdded70=0;
 for(let i=0;i<2200&&farAdded70<80;i++){
  const x=-1010+hash(i+9000)*365,z=-568+hash(i+14000)*210,y=woodlandSurface118.height(x,z);
  if(!Number.isFinite(y)||y<20||y>165||lakeContains35(x+WATER_MAP_W*.5,z+WATER_MAP_H*.5))continue;
  if(Math.hypot(naturalHeight70(x+2,z)-naturalHeight70(x-2,z),naturalHeight70(x,z+2)-naturalHeight70(x,z-2))>2.7)continue;
  const cx=Math.floor(x/size),cz=Math.floor(z/size);let free=true;
  for(let dz=-2;dz<=2;dz++)for(let dx=-2;dx<=2;dx++)for(const q of grid.get(key(cx+dx,cz+dz))||[])if((x-q.x)**2+(z-q.z)**2<19*19)free=false;
  if(!free)continue;const h=6.2+hash(i+22000)*6.8,cw=2.3+hash(i+27000)*1.7,rec={x,z,y:y-.03,h,cw};
  const k=key(cx,cz);if(!grid.has(k))grid.set(k,[]);grid.get(k).push(rec);
  const j=records.length;forestDummy32.position.set(x,rec.y+h*.37,z);forestDummy32.scale.set(.55,h*.73,.55);forestDummy32.rotation.set(0,0,0);forestDummy32.updateMatrix();treeStem32.setMatrixAt(j,forestDummy32.matrix);
  forestDummy32.position.set(x,rec.y+h*.83,z);forestDummy32.scale.set(cw,cw*1.18,cw);forestDummy32.updateMatrix();treeCanopy32.setMatrixAt(j,forestDummy32.matrix);
  records.push(rec);farAdded70++;
 }
 forestRecords47.length=0;for(const r of records)forestRecords47.push(r);treeCount32=records.length;
 return {before:originalForestCount63,after:treeCount32,retainedOriginalPositions:false,farMountainAdded:farAdded70};""")
    # Add a view explicitly looking across the formerly rectangular north boundary.
    once("['grass_detail',120,-1010,1.25,2,-2],['shore'",
         "['grass_detail',120,-1010,1.25,2,-2],['valley_join',-850,-350,68,65,115],['far_mountain',-850,-245,82,0,-200],['shore'")
    once("drive69:driveAudit69(),houseBatch:",
         "valley70:valleyAudit70,drive69:driveAudit69(),houseBatch:")
    return html
