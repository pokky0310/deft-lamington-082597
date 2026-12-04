def stage49(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage49 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Use prebuilt lower-poly copies only on touch devices. Original assets and all collision data are untouched.
    for name in ('coastal_woodland142','garden_canopy142'):
        once("loadAsset159('assets/"+name+".glb')",
             "loadAsset159(touchDevice40?'assets/"+name+"_mobile49.glb':'assets/"+name+".glb')")
    # Keep the horizon visible while controlling the detailed forest range separately.
    once("const far=Math.min(oldFar,v.range);",
         "const far=Math.min(oldFar,touchDevice40?Math.max(380,v.range):Math.max(750,v.range));")
    once("fog48.near=Math.max(12,far*.56);fog48.far=far*.98;scene.fog=fog48;",
         "fog48.near=Math.max(85,far*.58);fog48.far=far*.98;scene.fog=fog48;")
    once("const fog48=new THREE.Fog(0x99b6cc,32,64);",
         "const fog48=new THREE.Fog(0x99b6cc,32,64);let lastDraw49=-Infinity;const hiddenForest49=[];")
    once("function leaveResidence48(){if(!nearResidence48.active)return;",
         "function leaveResidence48(){lastDraw49=-Infinity;if(!nearResidence48.active)return;")
    # Pace mobile drawing, while all movement, input and collisions continue every simulation step.
    once("residenceCap48(v.factor);\n  restoreOutdoorViewport40();",
         """residenceCap48(touchDevice40?Math.min(v.factor,s.outside?.78:.68):v.factor);
  if(touchDevice40&&forcedOutside===null&&!photos59.active&&!first&&now-lastDraw49<30)return;
  lastDraw49=now;
  restoreOutdoorViewport40();""")
    once("if(first||now-s.lastLod>750){updateTreeLOD47();cityLod118?.update(camera);updateResidenceForest145(camera.position);s.lastLod=now;}\n   renderer.render(scene,camera);",
         """if(first||now-s.lastLod>750){updateTreeLOD47();cityLod118?.update(camera);s.lastLod=now;}
   // The distant terrain/ocean is not hidden by the local foliage budget.
   hiddenForest49.length=0;
   if(touchDevice40){const detail=Math.max(s.outside?65:42,Math.min(v.range,s.outside?120:68));for(const c of residenceForestChunks145){if(c.mesh.visible&&c.bounds.distanceToPoint(camera.position)>detail){c.mesh.visible=false;hiddenForest49.push(c.mesh);}}}
   try{renderer.render(scene,camera);}finally{for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;}""")
    # QA views use measured coordinates from the actual facade glazing geometry, rather than the terrace bounding-box centre.
    once("for(const [name,c,outside] of [['doorway',door.center,false],['terrace',surface.b.getCenter(new THREE.Vector3()),true]]){\n    camera.position.copy(coords(c.x,c.y-2,c.z+1.7));camera.lookAt(coords(c.x,c.y+3,c.z+1.1));",
         """for(const [name,pos,target,outside] of [
    ['window_1f',[9.9,2.4,1.65],[9.9,-22,1.1],false],
    ['window_2f',[9.1,2.2,5.7],[9.1,-40,4.1],false],
    ['terrace',[10,-2.6,1.65],[10,-35,.6],true],
    ['garden',[20,43,1.65],[20,65,1.2],true]
   ]){
    camera.position.copy(coords(...pos));camera.lookAt(coords(...target));""")
    return html
