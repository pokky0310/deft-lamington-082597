def stage52(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage52 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    for name in ('forest_ferns140','forest_floor138'):
        once("loadAsset159('assets/"+name+".glb')",
             "loadAsset159(touchDevice40?'assets/"+name+"_mobile52.glb':'assets/"+name+".glb')")

    # A fixed horizon and local foliage budget across the entire residence prevent
    # a camera turn or doorway crossing from instantaneously changing draw distance.
    once("let scenic50=false,lastScenic50=-Infinity,viewRange51=230,lastRange51=0;",
         """let scenic50=false,lastScenic50=-Infinity,viewRange51=950,lastRange51=0;
 let cap52=.60,lastCap52=-Infinity;
 const warm52={done:false,views:[],pinnedBytes:0,pinnedTiles:0,error:null};
 const warmOrigin52=new THREE.Vector3(),warmViewport52=new THREE.Vector4(),warmScissor52=new THREE.Vector4();
 async function warmResidence52(){
  if(!touchDevice40||warm52.done||!root.parent)return;
  const previousPause=nextAuditPaused;nextAuditPaused=true;
  const eye=camera.position.clone(),rotation=camera.quaternion.clone(),far=camera.far,aspect=camera.aspect,vis=root.visible;
  const oldFog=scene.fog,shadow=renderer.shadowMap.enabled,lampParent=liftLamp145.parent,lampPosition=liftLamp145.position.clone(),scissorTest=renderer.getScissorTest();
  renderer.getViewport(warmViewport52);renderer.getScissor(warmScissor52);
  try{
   // Keep the same renderer, fog variant, scene, lighting and shader path as gameplay.
   // A 1-pixel scissor avoids spending fragment work on boot-only drawing.
   root.visible=true;root.updateWorldMatrix(true,true);camera.far=Math.min(far,950);camera.aspect=innerWidth/Math.max(1,innerHeight);camera.updateProjectionMatrix();
   if(oldFog?.color)fog48.color.copy(oldFog.color);else if(scene.background?.isColor)fog48.color.copy(scene.background);
   fog48.near=722;fog48.far=931;scene.fog=fog48;renderer.shadowMap.enabled=false;
   if(lampParent!==scene){liftLamp145.position.copy(coords(32.6,17.4,3.1));scene.add(liftLamp145);}
   renderer.setScissor(0,0,1,1);renderer.setScissorTest(true);
   for(const [name,pos,target] of [
    ['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1]],
    ['window_2f',[9.1,2.2,5.7],[9.1,-65,4.1]],
    ['garden',[20,43,1.65],[20,65,1.2]],
    ['terrace',[10,-2.6,1.65],[10,-35,.6]]
   ]){
    if(renderer.getContext().isContextLost())break;
    camera.position.copy(coords(...pos));camera.lookAt(coords(...target));camera.updateMatrixWorld(true);
    updateTreeLOD47();cityLod118?.update(camera);
    hiddenForest49.length=0;
    for(const c of residenceForestChunks145)if(c.mesh.visible&&c.bounds.distanceToPoint(camera.position)>96){c.mesh.visible=false;hiddenForest49.push(c.mesh);}
    const start=performance.now(),before=renderer.info.memory.geometries;
    try{renderer.render(scene,camera);}finally{for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;}
    warm52.views.push({name,cpuMs:Math.round(performance.now()-start),calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,newGeometries:renderer.info.memory.geometries-before});
    await new Promise(resolve=>requestAnimationFrame(resolve));
   }
   // Preserve nearby already uploaded foliage under a bounded 24 MiB pin budget.
   // Unpinned cold geometry still follows the previous memory eviction policy.
   warmOrigin52.copy(coords(15,12,1.5));
   const bounds=new Map(residenceForestChunks145.map(c=>[c.mesh,c.bounds]));
   const candidates=forestGpuRecords159.filter(r=>r.resident&&bounds.has(r.mesh)&&bounds.get(r.mesh).distanceToPoint(warmOrigin52)<105)
    .map(r=>({r,d:bounds.get(r.mesh).distanceToPoint(warmOrigin52)})).sort((a,b)=>a.d-b.d||a.r.bytes-b.r.bytes);
   for(const {r} of candidates){if(warm52.pinnedBytes+r.bytes>24*1048576)continue;r.mesh.userData.warmResidence52=true;warm52.pinnedBytes+=r.bytes;warm52.pinnedTiles++;}
   warm52.done=warm52.views.length===4&&!renderer.getContext().isContextLost();
  }catch(error){warm52.error=String(error);console.warn('Residence prewarm incomplete',error);}
  finally{
   for(const m of hiddenForest49)m.visible=true;hiddenForest49.length=0;
   if(lampParent&&liftLamp145.parent!==lampParent)lampParent.add(liftLamp145);else if(!lampParent)scene.remove(liftLamp145);
   liftLamp145.position.copy(lampPosition);root.visible=vis;scene.fog=oldFog;renderer.shadowMap.enabled=shadow;
   camera.position.copy(eye);camera.quaternion.copy(rotation);camera.far=far;camera.aspect=aspect;camera.updateProjectionMatrix();camera.updateMatrixWorld(true);
   renderer.setViewport(warmViewport52);renderer.setScissor(warmScissor52);renderer.setScissorTest(scissorTest);
   nextAuditPaused=previousPause;forestCheck159.count=-1;
  }
  console.log('WORLD159 warm52',JSON.stringify(warm52));
 }
""")
    once("if(!touchDevice40)window.world120Residence.warm145();",
         "if(touchDevice40)await window.world120Residence.warmResidence52();else window.world120Residence.warm145();")
    once("liftTick145,warm145,basementFloor145,",
         "liftTick145,warm145,warmResidence52,basementFloor145,")
    once("scenic50=false;lastScenic50=-Infinity;viewRange51=230;lastRange51=0;",
         "scenic50=false;lastScenic50=-Infinity;viewRange51=950;lastRange51=0;cap52=.60;lastCap52=-Infinity;")
    once("residenceCap48(touchDevice40?(scenic?scenicCap:Math.min(v.factor,s.outside?.68:.58)):v.factor);",
         """const targetCap52=scenic?scenicCap:Math.min(v.factor,s.outside?.64:.57);
  if(forcedOutside!==null)cap52=targetCap52;
  else if(now-lastCap52>=700){cap52+=Math.max(-.10,Math.min(.05,targetCap52-cap52));lastCap52=now;}
  residenceCap48(touchDevice40?cap52:v.factor);""")
    once("if(touchDevice40&&forcedOutside===null&&!photos59.active&&!first&&now-lastDraw49<(scenic?30:40))return;",
         "if(touchDevice40&&forcedOutside===null&&!photos59.active&&!first&&now-lastDraw49<(scenic?30:42))return;")
    once("""const target51=scenic?950:(s.outside?260:190);
   const dt51=Math.max(0,Math.min(.15,lastRange51?(now-lastRange51)/1000:.04));lastRange51=now;
   if(forcedOutside!==null||scenic)viewRange51=target51;else viewRange51+=(target51-viewRange51)*Math.min(1,dt51*3.5);
   const far=Math.min(oldFar,touchDevice40?viewRange51:(scenic?1600:Math.max(750,v.range)));""",
         """viewRange51=touchDevice40?950:1600;
   const far=Math.min(oldFar,viewRange51);""")
    once("fog48.near=Math.max(85,far*(scenic?.76:.58));fog48.far=far*.98;",
         "fog48.near=Math.max(85,far*.76);fog48.far=far*.98;")
    once("const detail=scenic?Math.max(80,120-s.pressure*35):Math.max(s.outside?48:30,Math.min(v.range,s.outside?78:46));",
         "const detail=96;")
    # Near-residence meshes warmed at boot are not immediately evicted when a camera turns.
    # Release even pinned ones if the forest exceeds 125% of the existing soft budget.
    once("if(!r.resident||r.mesh.visible||now-r.lastDraw<age)continue;",
         "if(!r.resident||r.mesh.visible||now-r.lastDraw<age||(r.mesh.userData.warmResidence52&&forestGpu159.residentBytes<forestGpu159.softBudgetBytes*1.25))continue;")
    # Stop recomputing viewport/projection values at every residential frame if unchanged.
    once("const size=renderer.getSize(new THREE.Vector2());\n  renderer.setViewport(0,0,size.x,size.y);\n  camera.aspect=size.x/Math.max(1,size.y);camera.updateProjectionMatrix();",
         """const size=renderer.getSize(outdoorViewportSize52);
  renderer.setViewport(0,0,size.x,size.y);
  const aspect=size.x/Math.max(1,size.y);if(camera.aspect!==aspect){camera.aspect=aspect;camera.updateProjectionMatrix();}""")
    once("function restoreOutdoorViewport40(){",
         "const outdoorViewportSize52=new THREE.Vector2();\n function restoreOutdoorViewport40(){")
    # Same-view QA + an indoor-to-window camera turn and first-frame upload diagnostics.
    once("['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1],false],",
         """['room_1f',[6.4,2.4,1.65],[15,9,1.1],false],
    ['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1],false],""")
    once("for(let i=0;i<3;i++){renderResidence48(null,performance.now(),outside,true);}",
         """const before52=renderer.info.memory.geometries,t52=performance.now();
    renderResidence48(null,performance.now(),outside,true);
    const firstCpu52=performance.now()-t52,firstUploads52=renderer.info.memory.geometries-before52;
    for(let i=0;i<2;i++){renderResidence48(null,performance.now(),outside,true);}""")
    once("rows.push({name,scenic:scenic50,viewRange:Math.round(viewRange51),",
         "rows.push({name,firstCpuMs:Math.round(firstCpu52*10)/10,firstNewGeometries:firstUploads52,scenic:scenic50,viewRange:Math.round(viewRange51),")
    once("return {rows,perf:window.world159ResidencePerf48()};",
         "return {rows,warmup:warm52,perf:window.world159ResidencePerf48()};")
    return html
