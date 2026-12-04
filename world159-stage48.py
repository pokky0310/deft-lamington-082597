def stage48(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage48 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Same outdoor world scene is used on both sides of the door, except in cabins/secret rooms.
    once(" let exterior40=false,lastExteriorLOD40=-Infinity;",r""" let exterior40=false,lastExteriorLOD40=-Infinity;
 function rangePolicy48(s,dt,outside,nearExit,mobile){
 const low=mobile?64:100,medium=mobile?115:180,high=mobile?320:700;
 const goal=outside?high:nearExit?medium:low;
 const sample=Math.max(1,Math.min(120,dt||16.7));
 s.ema=s.ema*.94+sample*.06;
 if(s.ema>42){s.pressure=Math.min(1,s.pressure+.045);}else if(s.ema<28){s.pressure=Math.max(0,s.pressure-.012);}
 const limit=low+(goal-low)*(1-s.pressure*.78);
 const step=(s.range<limit? (mobile?36:90): (mobile?100:180))*Math.min(.1,sample/1000);
 s.range=Math.max(low,Math.min(high,s.range+Math.max(-step,Math.min(step,limit-s.range))));
 const factor=mobile?Math.max(.58,Math.min(1,.72+(s.range-low)/(high-low)*.28-s.pressure*.25)):Math.max(.72,1-s.pressure*.28);
 return {range:s.range,factor,ema:s.ema,pressure:s.pressure};
}
 const nearResidence48={range:touchDevice40?64:100,ema:16.7,pressure:0,last:0,lastLod:-Infinity,lastScan:-Infinity,outside:false,nearExit:false,active:false,cap:1,frames:0,peakCpu:0,events:[]};
 const fog48=new THREE.Fog(0x99b6cc,32,64);
 const vec48=new THREE.Vector3();
 const exteriorNames48=/^(V75_exterior_terrace|V71_garden_walk|V71_entry_walk|V71_road|V72_pavilion_base|V72_pavilion_path)$/;
 function residenceCap48(v){const cap=Math.max(.55,Math.min(1,Math.round(v*20)/20));if(cap===nearResidence48.cap)return;nearResidence48.cap=cap;window.world159OutdoorCap48=cap;window.world159ApplyRatio48?.();}
 function leaveResidence48(){if(!nearResidence48.active)return;nearResidence48.active=false;nearResidence48.last=0;nearResidence48.lastScan=-Infinity;nearResidence48.range=touchDevice40?64:100;nearResidence48.pressure=0;nearResidence48.ema=16.7;nearResidence48.lastLod=-Infinity;residenceCap48(1);}
 function scanResidence48(actor,now){
  if(now-nearResidence48.lastScan<180)return;
  nearResidence48.lastScan=now;
  nearResidence48.outside=outdoorSupport40(actor.position);
  vec48.copy(actor.position);root.worldToLocal(vec48);vec48.z-=1.01;
  nearResidence48.nearExit=!!collision159?.surfaces.some(e=>exteriorNames48.test(e.name)&&Math.abs(e.b.max.z-vec48.z)<4&&Math.hypot(Math.max(e.b.min.x-vec48.x,0,vec48.x-e.b.max.x),Math.max(e.b.min.y-vec48.y,0,vec48.y-e.b.max.y))<9);
 }
 function renderResidence48(actor,now,forcedOutside=null,forcedNear=null){
  const s=nearResidence48,first=!s.active,oldOutside=s.outside;
  if(first){s.active=true;s.last=0;s.lastScan=-Infinity;s.lastLod=-Infinity;}
  if(forcedOutside===null)scanResidence48(actor,now);else{s.outside=forcedOutside;s.nearExit=!!forcedNear;}
  const delta=s.last?now-s.last:16.7;s.last=now;
  const v=rangePolicy48(s,delta,s.outside,s.nearExit,touchDevice40);
  residenceCap48(v.factor);
  restoreOutdoorViewport40();root.visible=true;
  const oldFar=camera.far,oldFog=scene.fog,oldShadow=renderer.shadowMap.enabled,lampParent=liftLamp145.parent;
  const start=performance.now();
  try{
   // Camera far and fog are changed only for this render; all simulation/collision objects stay intact.
   const far=Math.min(oldFar,v.range);
   camera.far=far;camera.updateProjectionMatrix();
   if(oldFog?.color)fog48.color.copy(oldFog.color);else if(scene.background?.isColor)fog48.color.copy(scene.background);
   fog48.near=Math.max(12,far*.56);fog48.far=far*.98;scene.fog=fog48;
   if(touchDevice40)renderer.shadowMap.enabled=false;
   if(lampParent!==scene){liftLamp145.position.copy(coords(32.6,17.4,3.1));scene.add(liftLamp145);}
   if(first||now-s.lastLod>750){updateTreeLOD47();cityLod118?.update(camera);updateResidenceForest145(camera.position);s.lastLod=now;}
   renderer.render(scene,camera);
   const cpu=performance.now()-start;s.frames++;s.peakCpu=Math.max(s.peakCpu,cpu);
   if(first||oldOutside!==s.outside||s.frames%60===0){s.events.push({time:Math.round(now),outside:s.outside,nearExit:s.nearExit,range:Math.round(v.range),factor:s.cap,frameMs:Math.round(v.ema*10)/10,cpuMs:Math.round(cpu*10)/10,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures});if(s.events.length>100)s.events.shift();}
  }finally{
   if(lampParent&&liftLamp145.parent!==lampParent)lampParent.add(liftLamp145);else if(!lampParent)scene.remove(liftLamp145);
   scene.fog=oldFog;renderer.shadowMap.enabled=oldShadow;camera.far=oldFar;camera.updateProjectionMatrix();
  }
 }
 window.world159ResidencePerf48=()=>({...nearResidence48,events:nearResidence48.events.slice()});
 // Explicit QA-only hook: render the real residence at a known doorway and outdoor support surface.
 if(new URLSearchParams(location.search).has('verify48'))window.world159Verify48=()=>{
  if(!ready||!collision159||!root.parent)return null;
  const door=homeAction29.items.find(i=>i.name==='entry_door');
  const surface=collision159.surfaces.find(e=>e.name==='V75_exterior_terrace')||collision159.surfaces.find(e=>exteriorNames48.test(e.name));
  if(!door||!surface)return {error:'door or exterior support missing'};
  const saved={position:camera.position.clone(),quaternion:camera.quaternion.clone(),visible:root.visible};
  const rows=[];
  try{
   for(const [name,c,outside] of [['doorway',door.center,false],['terrace',surface.b.getCenter(new THREE.Vector3()),true]]){
    camera.position.copy(coords(c.x,c.y-2,c.z+1.7));camera.lookAt(coords(c.x,c.y+3,c.z+1.1));
    for(let i=0;i<3;i++){renderResidence48(null,performance.now(),outside,true);}
    rows.push({name,range:nearResidence48.range,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures,buffer:[renderer.domElement.width,renderer.domElement.height],contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
   }
   return {rows,perf:window.world159ResidencePerf48()};
  }finally{camera.position.copy(saved.position);camera.quaternion.copy(saved.quaternion);root.visible=saved.visible;leaveResidence48();}
 };
""")
    once("   if(ap159.atHouse&&!ap159.inPassenger&&!secret36?.inside&&actor&&outdoorSupport40(actor.position)){\n    try{renderOutdoor40(actor,now);}finally{actor.visible=actorVisible;}\n    return true;\n   }\n   exterior40=false;",
         """   if(ap159.atHouse&&!ap159.inPassenger&&!secret36?.inside&&actor){
    try{renderResidence48(actor,now);}finally{actor.visible=actorVisible;}
    return true;
   }
   leaveResidence48();exterior40=false;""")
    once("function renderOutdoor40(actor,now){\n  restoreOutdoorViewport40();","function renderOutdoor40(actor,now){\n  leaveResidence48();restoreOutdoorViewport40();")
    once("if(!on){homeMenuClose46();homeMore31.hidden=true;","if(!on){leaveResidence48();homeMenuClose46();homeMore31.hidden=true;")
    once("function effective(){if(!enabled||capture())return desired;const pixels=",
         "function effective(){if(capture())return desired;const transitionCap=window.world159OutdoorCap48||1;if(!enabled)return desired*transitionCap;const pixels=")
    once("Math.min(desired*factor,Math.sqrt(budget/pixels))","Math.min(desired*factor*transitionCap,Math.sqrt(budget/pixels))")
    once("Math.min(desired,.65),Math.min(desired*factor*transitionCap", "Math.min(desired,.50),Math.min(desired*factor*transitionCap")
    once("renderer.setPixelRatio=function(value){","window.world159ApplyRatio48=applyRatio;\n renderer.setPixelRatio=function(value){")
    return html
