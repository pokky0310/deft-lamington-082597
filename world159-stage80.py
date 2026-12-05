from pathlib import Path
def stage80(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage80 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    once(" const deliveryCam79=",Path(__file__).with_name("world159-camera80.js").read_text()+"\n const deliveryCam79=")
    once("expandByScalar(.09);if(box.containsPoint(a))continue;",
         "expandByScalar(.23);if(box.containsPoint(a)){if(!bounds(w).containsPoint(a))best=Math.min(best,.06);continue;}")
    # House safety uses the correct collision set rather than the archive's
    # no-op result outside the secret room. Use the actor itself as anchor.
    once("const al=root.worldToLocal(actor.position.clone()),loc=root.worldToLocal(camera.position.clone());const target=al.clone().add(new THREE.Vector3(0,0,.17));const safe=secret36?.cameraClear(target,loc)||collision159?.cameraClear(target,loc)||loc;camera.position.copy(coords(safe.x,safe.y,safe.z));",
         "const anchor80=actor.position.clone().add(new THREE.Vector3(0,.30,0));camera.position.copy(houseCamera80(camera,anchor80,camera.position.clone(),dt));")
    once("if(camera.position.distanceTo(actor.position)<.65)actor.visible=false;",
         "if(camera.position.distanceTo(actor.position)<.85)actor.visible=false;")
    # In the garage, use actual mesh collisions after the existing bounds
    # clamp. First person is not pulled away from the eye.
    once("else pc.lookAt(human119.cameraTarget41().sub(origin));pc.fov=62;",
         """else{const target80=actor.position.clone().sub(origin).add(new THREE.Vector3(0,.25,0));garageCamera80(pc,parkingScene159.scene,target80,dt);if(pc.position.distanceTo(target80)<.72)actor.visible=false;}pc.fov=62;""")
    once("if(cinematic79)followCamera79(pc,p,dt);else deliveryCam79.active=false;",
         "if(cinematic79){followCamera79(pc,p,dt);garageCamera80(pc,parkingScene159.scene,new THREE.Vector3(p.x,p.y+1.05,p.z),dt);}else deliveryCam79.active=false;")
    # Native screen target; no hidden residence cap on the explicit high preset.
    once("const target=q==='high'?(touch?2.0:2.0):q==='low'?.65:q==='mobile'?1.0:q==='auto'?1.35:1.50;",
         "const target=q==='high'?(touch?3.0:2.5):q==='low'?.65:q==='mobile'?1.0:q==='auto'?1.50:1.80;")
    once("q==='high'?(touch?3600000:6400000)","q==='high'?(touch?5200000:9000000)")
    once("(touch?1800000:4200000)","(touch?2700000:4800000)")
    once("const transitionCap=window.world159OutdoorCap48||1;if(!enabled)return desired*transitionCap;const pixels=Math.max(1,innerWidth*innerHeight),budget=mobile?3000000:5500000;",
         "const high80=$('quality').value==='high',transitionCap=high80?1:(window.world159OutdoorCap48||1);if(!enabled)return desired*transitionCap;const pixels=Math.max(1,innerWidth*innerHeight),budget=high80?(mobile?5200000:9000000):(mobile?3000000:5500000);")
    once("Math.min(desired*factor*transitionCap,Math.sqrt(budget/pixels))",
         "Math.min(desired*(high80?Math.max(.78,factor):factor)*transitionCap,Math.sqrt(budget/pixels))")
    once("t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy());",
         "t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=Math.min(12,renderer.capabilities.getMaxAnisotropy());")
    once("const sandMap56=sandTexture56();",
         "const sandMap56=sandTexture56();sandMap56.anisotropy=Math.min(12,renderer.capabilities.getMaxAnisotropy());")
    once("function setupHouse71(house){",
         """function setupHouse71(house){
 const maxAniso80=Math.min(12,renderer.capabilities.getMaxAnisotropy()),textures80=new Set();
 house.traverse(o=>{if(!o.isMesh)return;for(const m of (Array.isArray(o.material)?o.material:[o.material])){if(!m)continue;for(const k of ['map','normalMap','roughnessMap','aoMap']){const t=m[k];if(t&&!textures80.has(t)){textures80.add(t);if(t.generateMipmaps||t.mipmaps?.length){t.anisotropy=Math.max(t.anisotropy,maxAniso80);t.needsUpdate=true;}}}}});""")
    # Reduce shader pattern aliasing on the walls at oblique angles.
    once("float fine=sin(wallP71.y*260.)*sin((wallP71.x+wallP71.z)*280.);",
         "float fine=sin(wallP71.y*260.)*sin((wallP71.x+wallP71.z)*280.)*(1.-smoothstep(.008,.025,max(length(dFdx(wallP71)),length(dFdy(wallP71)))));")
    # Actual garage mesh probe and close-up capture. Test a wall with a
    # thin X or Z dimension and a sufficiently high vertical face.
    once("if(new URLSearchParams(location.search).has('verify79'))window.world159Delivery79=",
         r"""if(new URLSearchParams(location.search).has('verify80'))window.world159Camera80=()=>{
  if(!ready||!parkingScene159)return null;
  const s=parkingScene159.scene,index=garageIndex80(s),cam=new THREE.PerspectiveCamera(62,innerWidth/innerHeight,.035,120);
  const candidates=index.items.filter(({o,b})=>{const z=b.getSize(new THREE.Vector3());return visible80(o)&&!o.isInstancedMesh&&z.y>2&&Math.min(z.x,z.z)<.55&&Math.max(z.x,z.z)>2;});
  const rows=[];
  for(const {o,b} of candidates.slice(0,30)){
   const size=b.getSize(new THREE.Vector3()),center=b.getCenter(new THREE.Vector3()),axis=size.x<size.z?'x':'z';
   for(const side of [-1,1]){
    const a=center.clone(),d=center.clone();a[axis]+=side*1.4;d[axis]-=side*2.1;
    const safe=garageClear80(s,a,d),distance=a.distanceTo(safe);
    if(distance>=a.distanceTo(d)-.2)continue;
    cam.position.copy(safe);cam.lookAt(a);cam.updateMatrixWorld(true);renderer.render(s,cam);
    rows.push({name:'camera_wall_'+rows.length,wall:o.name||'garage structural mesh',wanted:a.distanceTo(d),actual:distance,inside:b.containsPoint(safe),calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
    if(rows.length>=4)break;
   }if(rows.length>=4)break;
  }
  const residence80=[];
  if(collision159?.walls)for(const wall of collision159.walls){
   const b=wall.b;if(!b)continue;const sz=b.getSize(new THREE.Vector3());if(sz.z<1.5||Math.min(sz.x,sz.y)>.48||Math.max(sz.x,sz.y)<2)continue;
   const center=b.getCenter(new THREE.Vector3()),axis=sz.x<sz.y?'x':'y',a=center.clone(),d=center.clone();a[axis]+=1.15;d[axis]-=2;
   const safe=collision159.cameraClear(a,d);if(a.distanceTo(safe)>=a.distanceTo(d)-.2)continue;
   residence80.push({name:wall.name,wanted:a.distanceTo(d),actual:a.distanceTo(safe),inside:b.containsPoint(safe)});
   if(residence80.length>=5)break;
  }
  return {rows,residence80,audit:{...cameraAudit80},highTarget:qualityRatio38('high',innerWidth,innerHeight,devicePixelRatio,true),standardTarget:qualityRatio38('standard',innerWidth,innerHeight,devicePixelRatio,true),anisotropy:groundTexture54.anisotropy};
 };
 if(new URLSearchParams(location.search).has('verify79'))window.world159Delivery79=""")
    return html
