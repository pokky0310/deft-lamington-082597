def stage55(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage55 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Reference-inspired, not copied screenshots. Dark grass litter, soil and stones;
    # retain original terrain, road geometry and the Stage52 prewarm.
    once("113-35*d+n;im.data[i+1]=88+13*d+n;im.data[i+2]=54-11*d+n*.6",
         "83-31*d+n;im.data[i+1]=65+10*d+n;im.data[i+2]=39-10*d+n*.6")
    once("const l=rand(),dry=rand()<.23,len=2+rand()*7",
         "const l=rand(),dry=rand()<.43,len=3+rand()*10")
    once("float mask=smoothstep(-.018,.035,diffuseColor.g-diffuseColor.r)*smoothstep(.48,.88,slope);",
         "float mask=smoothstep(-.09,.015,diffuseColor.g-diffuseColor.r)*smoothstep(.28,.78,slope);")
    once("vec3 tint=mix(vec3(.80,.72,.48),vec3(.72,.92,.50),smoothstep(.15,.8,broad));diffuseColor.rgb=mix(diffuseColor.rgb,grass*tint*2.05,mask*fade*.84);",
         "vec3 tint=mix(vec3(.88,.80,.64),vec3(.68,.87,.57),smoothstep(.15,.8,broad));diffuseColor.rgb=mix(diffuseColor.rgb*.76,grass*tint*1.18,mask*fade*.96);")
    # Apply to every natural-ground clone, including the water cut shader path.
    once("const affected=new Map(),masked63=new WeakSet();",
         """const affected=new Map(),masked63=new WeakSet();window.world159GroundMaterials55=affected;""")
    # Use the actual masked material's shader chain, not the original source material, in QA.
    once("const groundCompile54=mountainFinish118.onBeforeCompile,groundKey54=mountainFinish118.customProgramCacheKey;",
         """const groundCompile54=mountainFinish118.onBeforeCompile,groundKey54=mountainFinish118.customProgramCacheKey;
const natureEnabled55={value:1};
function textureNature55(m,role){
 if(m.userData.nature55)return;m.userData.nature55=role;
 const old=m.onBeforeCompile,key=m.customProgramCacheKey.bind(m);
 m.onBeforeCompile=function(s){
  old.call(m,s);s.uniforms.natureEnabled55=natureEnabled55;
  s.vertexShader='varying vec3 localNature55;\\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nlocalNature55=position;');
  const detail=role==='bark'?
   'float b=sin(p.x*74.+p.z*91.+sin(p.y*9.)*1.8)*cos(p.z*47.-p.x*35.);float f=.62+.38*smoothstep(-.45,.55,b);diffuseColor.rgb*=mix(1.,f,natureEnabled55*near55);':
   role==='rock'?
   'float b=sin(p.x*11.+sin(p.y*16.))*cos(p.z*14.+p.y*9.);float c=sin(p.x*43.+p.z*31.)*cos(p.y*37.-p.z*11.);diffuseColor.rgb*=mix(1.,.78+.25*b+.12*c,natureEnabled55*near55);':
   'float b=sin(p.x*87.+p.z*73.)*cos(p.y*96.-p.x*37.);float c=sin(p.x*32.+p.y*39.)*cos(p.z*41.);diffuseColor.rgb*=mix(1.,.84+.23*b+.18*c,natureEnabled55*near55);';
  s.fragmentShader='uniform float natureEnabled55;varying vec3 localNature55;\\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\\n{vec3 p=localNature55;float near55=1.-smoothstep(30.,135.,length(vViewPosition));'+detail+'}');
 };
 m.customProgramCacheKey=()=>key()+'|nature55-'+role;
 m.needsUpdate=true;
}
""")
    once("const material=materials47[shape.material].clone();material.transparent=true;nearMats.push(material);",
         "const material=materials47[shape.material].clone();textureNature55(material,shape.material==='bark'?'bark':'leaf');material.transparent=true;nearMats.push(material);")
    once("const material=materials47[role].clone();material.transparent=true;farMats.push(material);",
         "const material=materials47[role].clone();textureNature55(material,role==='bark'?'bark':'leaf');material.transparent=true;farMats.push(material);")
    # Detailed near crowns reuse existing merged species geometry and instancing.
    once("geometry47.leaf=new THREE.IcosahedronGeometry(.5,2);",
         """geometry47.leaf=new THREE.IcosahedronGeometry(.5,2);
 {const p=geometry47.leaf.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const f=1+.12*Math.sin(x*23+y*11)*Math.cos(z*29-y*17);p.setXYZ(i,x*f,y*f,z*f);}geometry47.leaf.computeVertexNormals();}""")
    # Less expensive water BRDF and stronger blue sea/ripple highlights, using existing water shader.
    once("material.roughness=sea?.39:.32;material.metalness=.04;material.clearcoat=.24;material.clearcoatRoughness=.41;material.envMapIntensity=.78;",
         "material.roughness=sea?.30:.34;material.metalness=.03;material.clearcoat=touchDevice40?0:.16;material.clearcoatRoughness=.46;material.envMapIntensity=.70;")
    once("diffuseColor.rgb=mix(vec3(.044,.134,.171),diffuseColor.rgb*.55,smoothstep(0.,150.,shoreDist63))*(.93+.11*ripple63);",
         "diffuseColor.rgb=mix(vec3(.076,.176,.190),vec3(.022,.075,.22),smoothstep(0.,110.,shoreDist63))*(.88+.15*ripple63);float wave55=sin(dot(waterXZ63,vec2(.37,.91))-waterTime63*1.12);float gleam55=pow(max(0.,wave55*ripple63),6.);diffuseColor.rgb+=vec3(.07,.10,.14)*gleam55*(1.-smoothstep(85.,350.,length(vViewPosition)));")
    once("bedEco52=bedMaterial52.clone();",
         "bedEco52=bedMaterial52.clone();textureNature55(bedEco52,'rock');")
    once("bedRock52=new THREE.IcosahedronGeometry(1,0);",
         "textureNature55(bedMaterial52,'rock');bedRock52=new THREE.IcosahedronGeometry(1,0);")
    # Swimming uses existing water depth query and walking collisions; bridge decks stay walkable.
    once("ground:(x,y,z)=>{if(window.world120Residence?.liftPhase145()==='basement')",
         """swimWater55:(x,y,z)=>{if(window.world120Residence?.liftPhase145()==='basement')return null;const w=waterAt52(x,z);if(!w||y>w.surface+.65)return null;const deck=probeDrivePoint11(x,y+.69,z);if(deck!==null&&deck-.69>w.surface+.25)return null;return w;},
 ground:(x,y,z)=>{if(window.world120Residence?.liftPhase145()==='basement')""")
    once("let gaitClock30=0;const walkVelocity29=new T.Vector3();",
         "let gaitClock30=0,swimming55=false,submerge55=false,swimClock55=0;const walkVelocity29=new T.Vector3();")
    once("const walkAllowed=game.allowed();stanceTick42(dt,walkAllowed);",
         """const walkAllowed=game.allowed();const wet55=game.swimWater55?.(pos.x,pos.y,pos.z);swimming55=!!wet55&&wet55.depth>.72;if(!swimming55)submerge55=false;if(swimming55){resetStance42();jump=-1;swimClock55+=dt;}stanceTick42(dt,walkAllowed);""")
    once("Math.sin(desired)*targetSpeed,0,Math.cos(desired)*targetSpeed",
         "Math.sin(desired)*targetSpeed*(swimming55?.46:1),0,Math.cos(desired)*targetSpeed*(swimming55?.46:1)")
    once("const nx=pos.x+dx,nz=pos.z+dz,y=game.ground(nx,pos.y,nz);if(y===null||!Number.isFinite(y)||Math.abs(y-pos.y)>.36)return false;nextWalk159.set(nx,y,nz);",
         """const nx=pos.x+dx,nz=pos.z+dz,w=game.swimWater55?.(nx,pos.y,nz),floor=game.ground(nx,pos.y,nz);let y=w?Math.max(w.bottom,w.surface-(w.depth>.72?(submerge55?2.1:.88):w.depth)):floor;if(y===null||!Number.isFinite(y)||(!w&&!swimming55&&Math.abs(y-pos.y)>.36))return false;nextWalk159.set(nx,y,nz);""")
    once("moving=moved>.0008;const actualSpeed=",
         """const finalWater55=game.swimWater55?.(pos.x,pos.y,pos.z);swimming55=!!finalWater55&&finalWater55.depth>.72;if(swimming55){const level=Math.max(finalWater55.bottom+.15,finalWater55.surface-(submerge55?2.1:.88));pos.y+=(level-pos.y)*(1-Math.exp(-dt*8));}else submerge55=false;
 moving=moved>.0008;const actualSpeed=""")
    once("mesh.rotation.set(0,heading,0);mesh.visible=true;updateMesh(p);const label159=",
         """mesh.rotation.set(0,heading,0);if(swimming55){mesh.rotateX(1.28);for(let i=0;i<p.length;i+=3){const x=p[i],y=p[i+1],limb=T.MathUtils.smoothstep(Math.abs(x),.12,.34);p[i+2]+=Math.sin(swimClock55*5.6+(x<0?Math.PI:0))*limb*.09*T.MathUtils.smoothstep(y,-.1,.35);}}mesh.visible=true;updateMesh(p);const label159=""")
    once("const label159=jump>=0?'ジャンプ':stance42",
         "const label159=swimming55?(submerge55?'潜水':'水泳'):jump>=0?'ジャンプ':stance42")
    once("if(action==='jump'){\n   if(jump>=0",
         "if(swimming55){if(action==='crouch'||action==='prone'){submerge55=!submerge55;return true;}if(action==='jump'){submerge55=false;return true;}}\n  if(action==='jump'){\n   if(jump>=0")
    once("walkFocus41.y+1.73-.42*crouch42-1.02*prone42+air42*.65",
         "walkFocus41.y+(swimming55?(submerge55?.62:1.38):1.73)-.42*crouch42-1.02*prone42+air42*.65")
    once("game.camera.position.copy(view);game.camera.lookAt(walkLook41);",
         "if(swimming55&&submerge55)view.y=Math.min(view.y,pos.y+1.25);game.camera.position.copy(view);game.camera.lookAt(walkLook41);")
    once("snapshot:()=>({person,state,loaded:!!data,kind,jump})",
         "snapshot:()=>({person,state,loaded:!!data,kind,jump,swimming:swimming55,submerged:submerge55})")
    once("if(ready&&!isolated63){human119.step(dt);human119.camera(dt);}",
         "if(ready&&!isolated63){human119.step(dt);human119.camera(dt);if(human119.active())updateDiveView52(dt);}")
    # Bounded seaside prewarm, and verify actual scene views with distinct captures.
    anchor="if(new URLSearchParams(location.search).has('verify54'))window.world159Verify54=()=>{"
    once(anchor, r"""if(new URLSearchParams(location.search).has('verify55'))window.world159Verify55=()=>{
 if(!ready||!collision159||!root.parent)return null;
 const saved={position:camera.position.clone(),quaternion:camera.quaternion.clone(),far:camera.far,fog:scene.fog,background:scene.background,shadow:renderer.shadowMap.enabled,visible:root.visible};const rows=[];
 try{root.visible=true;camera.far=950;camera.updateProjectionMatrix();renderer.shadowMap.enabled=false;scene.fog=fog48;fog48.near=722;fog48.far=931;
 const shore=shoreZ52(0);
 for(const [name,x,z,alt,dx,dz] of [['forest_ground',120,-1010,1.8,3,-6],['forest_distance',-70,-1030,5.5,38,-50],['shore',0,shore-12,2.0,10,25],['water_surface',0,shore+30,1.2,10,50],['underwater',0,shore+35,-1.6,8,16]]){
  const underwater=name==='underwater',onWater=name==='water_surface'||underwater;
  const w=waterAt52(x,z);if(underwater&&(!w||w.depth<2))continue;
  camera.position.set(x,onWater?(w?.surface??.075)+alt:joinedHeight36E(x,z)+alt,z);
  camera.lookAt(x+dx,onWater?(w?.surface??.075)+(underwater?-2.2:.12):name==='shore'?.12:joinedHeight36E(x+dx,z+dz)+.1,z+dz);camera.updateMatrixWorld(true);
  scene.fog=underwater?diveFog52:fog48;scene.background=underwater?diveSky52:saved.background;
  if(underwater){for(let i=0;i<5;i++)updateBed52(true);}else updateBed52(false);
  updateTreeLOD47();cityLod118?.update(camera);renderer.render(scene,camera);
  const start=performance.now();for(let i=0;i<2;i++)renderer.render(scene,camera);
  rows.push({name,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,cpuMs:(performance.now()-start)/2,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
 }return {rows,terrain:terrainAudit44,swimWater:waterAt52(0,shore+35),warmup:warm52};
 }finally{updateBed52(false);camera.position.copy(saved.position);camera.quaternion.copy(saved.quaternion);camera.far=saved.far;camera.updateProjectionMatrix();scene.fog=saved.fog;scene.background=saved.background;renderer.shadowMap.enabled=saved.shadow;root.visible=saved.visible;}
};
"""+anchor)
    return html
