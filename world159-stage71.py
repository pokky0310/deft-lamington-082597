def stage71(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage71 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Small unobtrusive reticle and pictograms. Preserve the configurable HUD.
    once("function resetStance42(){",r"""const aim71=document.createElement('div');aim71.id='aimDot71';aim71.setAttribute('aria-hidden','true');document.body.append(aim71);
 const style71=document.createElement('style');style71.textContent='#aimDot71{position:fixed;left:50%;top:50%;width:4px;height:4px;border-radius:50%;background:#fff;box-shadow:0 0 2px 1px #0008;transform:translate(-50%,-50%);pointer-events:none;z-index:145;display:none}html.aimLive71 #aimDot71{display:block}html:has(#settings:not(.hidden)) #aimDot71,html:has(#homeMoreMenu46:not([hidden])) #aimDot71,html:has(#smart33:not([hidden])) #aimDot71{display:none!important}#stanceActions42 button svg{width:28px;height:28px;display:block;margin:auto}#stanceActions42 button{padding:5px!important}';document.head.append(style71);
 const icons71={jump:'<circle cx="13" cy="5" r="2"/><path d="m12 8-2 7-5 4m6-6 5 4 3 5M11 9 5 7m7 3 6-3M3 5V1m-2 2 2-2 2 2"/>',crouch:'<circle cx="17" cy="5" r="2"/><path d="m15 8-6 4 6 3 4 5M9 12l-3 5 5 3M14 9l6 3"/>',prone:'<circle cx="19" cy="10" r="2"/><path d="m16 12-8 3-6-1m7 1-4 4H1m14-5 5 4h3"/>',stand:'<circle cx="12" cy="4" r="2"/><path d="M12 7v8m0-5-5 4m5-4 5 4m-5 1-4 7m4-7 4 7"/>',surface:'<path d="M12 16V3m-5 5 5-5 5 5M2 19q3-3 6 0t6 0 6 0"/>',dive:'<path d="M12 3v13m-5-5 5 5 5-5M2 20q3-3 6 0t6 0 6 0"/>',depth:'<path d="M7 3v17m-3-4 3 4 3-4m7 4V3m-3 4 3-4 3 4"/>',};
 function stanceIcon71(b,key,label){if(b.dataset.icon71===key)return;b.dataset.icon71=key;b.setAttribute('aria-label',label);b.title=label;b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons71[key]+'</svg>';}
 function resetStance42(){""")
    once("if(b.textContent!==label)b.textContent=label;",
         "stanceIcon71(b,swimming55?(a==='jump'?'surface':a==='crouch'?'dive':'depth'):(on?'stand':a),label);")
    once("renderer.render=function(s,c){\n if(s===scene&&ready&&c===camera)updateGrass56(c);",
         "renderer.render=function(s,c){\n document.documentElement.classList.toggle('aimLive71',!!ready&&!photos59.active&&(!garage56.previous||!human119?.active()));\n if(s===scene&&ready&&c===camera)updateGrass56(c);")
    # Direct action when only one distinct operation exists; collapse duplicate
    # targets for the same smart device (e.g. paired curtains).
    once("homeAction29.nearby=candidates.map(v=>v.item);",
         """const unique71=new Map();for(const v of candidates){const i=v.item,k=i.kind==='luxury'||i.kind==='secret36'?i.kind+':'+i.id:i.kind+':'+i.name;if(!unique71.has(k))unique71.set(k,i);}homeAction29.nearby=[...unique71.values()];""")
    once("const count47=String(candidates.length),counter47=",
         "const count47=homeAction29.nearby.length>1?String(homeAction29.nearby.length):'',counter47=")
    once("if(!homeAction29.nearby.length)return;clearInput41();homeMenuSignature46='';",
         """if(!homeAction29.nearby.length)return;if(homeAction29.nearby.length===1){homeAction29.near=homeAction29.nearby[0];if(homeActionUse29())homeActionUpdate29();return;}clearInput41();homeMenuSignature46='';""")
    once("function homeLabel46(item){","function homeLabel46(item){\n  if(item.id==='glass')return luxury33?.devices.get('glass')?.target>.5?'テラス自動ドアを閉じる':'テラス自動ドアを開く';")
    # Add a genuine action at the approach to the existing sliding glass door.
    once(" // Electrochromic coating on original facade glass, independent from the opening mechanism.",
         """ if(glass.length){const b=new T.Box3(V(8.9,1.60,.1),V(12.6,2.7,2.1));actions.push({id:'glass',name:'terraceGlass71',label:'テラス自動ドア',kind:'luxury',b,center:b.getCenter(V(0,0,0))});}
 // Electrochromic coating on original facade glass, independent from the opening mechanism.""")
    # Continuous walking thresholds across the through-car passenger elevator.
    # Values are measured from the existing cabin's +/-1.85m door planes.
    anchor=" function parkingGround159(x,y,z){"
    once(anchor,r""" const liftWalkAudit71={entries:0,exits:0,rides:0};
 function liftDoorOpen71(floor){return ap159.passengerPhase==='idle'&&ap159.passengerDoor>.97&&Math.abs(ap159.passengerY-floor)<.04;}
 function liftGround71(x,y,z){
  const o=parkingOrigin159(),a=x-o.x,b=z-o.z,f=ap159.inPassenger?ap159.passengerY:ap159.atHouse?homeLift159.height:ap159.walkFloor,top=Math.abs(f-homeLift159.height)<.04;
  if(Math.abs(y-o.y-f)>.85)return undefined;
  if(ap159.inPassenger){
   if(ap159.passengerPhase!=='idle')return null;
   if(Math.abs(a)<=.80&&b>=50.34&&b<=53.65)return o.y+f;
   if(liftDoorOpen71(f)&&Math.abs(a)<=.49&&(top?b>=53.55&&b<=55.60:b>=48.95&&b<=50.45))return o.y+f;
   return null;
  }
  const atGate=top?b>=53.55&&b<=55.65:b>=49.25&&b<=50.55;
  if(!atGate||Math.abs(a)>.75)return undefined;
  if(Math.abs(a)>.49||!liftDoorOpen71(f))return undefined;
  return o.y+f;
 }
 function liftWalkStep71(){
  if(human119.state!=='walk'||!human119.actor()||state.active||homeAction29.rest||secret36?.busy)return;
  const actor=human119.actor(),o=parkingOrigin159(),a=actor.position.x-o.x,b=actor.position.z-o.z,f=ap159.inPassenger?ap159.passengerY:ap159.atHouse?homeLift159.height:ap159.walkFloor,top=Math.abs(f-homeLift159.height)<.04;
  if(!liftDoorOpen71(f)||Math.abs(a)>.75)return;
  if(!ap159.inPassenger&&(top?b>=53.55&&b<53.83:b>50.18&&b<=50.55)){
   apCloseTerminal159();ap159.inPassenger=true;ap159.atHouse=false;ap159.view='passenger';liftWalkAudit71.entries++;
  }else if(ap159.inPassenger&&(top?b>54.28:b<49.90)){
   ap159.walkFloor=f;ap159.inPassenger=false;ap159.atHouse=top;ap159.view='walk';liftWalkAudit71.exits++;
  }
 }
 function cabinEye71(cam,actor,origin=null){
  const eye=actor.position.clone().add(new THREE.Vector3(0,.56,0));if(origin)eye.sub(origin);
  const a=carYaw+orbitYaw,pitch=THREE.MathUtils.clamp(-orbitPitch,-1.55334,1.55334);
  cam.position.copy(eye);cam.lookAt(eye.clone().add(new THREE.Vector3(Math.sin(a)*Math.cos(pitch),Math.sin(pitch),Math.cos(a)*Math.cos(pitch))));cam.fov=65;actor.visible=false;
 }
"""+anchor)
    once("  if(!state.active&&!ap159.atHouse)return parkingGround159(x,y,z);",
         "  if(!state.active){const floor71=liftGround71(x,y,z);if(floor71!==undefined)return floor71;}\n  if(!state.active&&!ap159.atHouse)return parkingGround159(x,y,z);")
    once("  if(lift145.phase==='basement'&&!state.active&&!ap159.atHouse)return parkingGround159(b.x,b.y,b.z)===null;",
         "  if(lift145.phase==='basement'&&!state.active){const floor71=liftGround71(b.x,b.y,b.z);if(floor71!==undefined)return floor71===null;}\n  if(lift145.phase==='basement'&&!state.active&&!ap159.atHouse)return parkingGround159(b.x,b.y,b.z)===null;")
    once("!state.active&&!ap159.inPassenger&&!ap159.terminalOpen&&smart33.hidden&&homeMoreMenu46.hidden",
         "!state.active&&(!ap159.inPassenger||ap159.passengerPhase==='idle')&&!ap159.terminalOpen&&smart33.hidden&&homeMoreMenu46.hidden")
    once("(human119.state!=='walk'||ap159.view==='walk'));}",
         "(human119.state!=='walk'||ap159.view==='walk'||ap159.inPassenger));}")
    once("on&&human119.state==='walk'&&ap159.view==='walk');",
         "on&&human119.state==='walk'&&(ap159.view==='walk'||ap159.inPassenger&&ap159.passengerPhase==='idle'));")
    once("if(ap159.inPassenger||ap159.terminalOpen||!$('settings').classList.contains('hidden'))return;if(!['walk'",
         "if(ap159.terminalOpen||!$('settings').classList.contains('hidden'))return;if(!['walk'")
    once("if(ap159.view==='walk'){orbitYaw-=(e.clientX-ap159.drag.x)*.007;",
         "if(ap159.view==='walk'||ap159.inPassenger){orbitYaw-=(e.clientX-ap159.drag.x)*.007;")
    once("if(human119.state==='walk'&&ap159.view==='walk'&&!ap159.terminalOpen&&/^(Key",
         "if(human119.state==='walk'&&(ap159.view==='walk'||ap159.inPassenger&&ap159.passengerPhase==='idle')&&!ap159.terminalOpen&&/^(Key")
    once("else if(ap159.inPassenger)apLiftLeave159();","else if(ap159.inPassenger){/* walk through the open doorway */}")
    once("apEl159('apLiftUse159').hidden=!apNearLift159()||ap159.view!=='walk';",
         "apEl159('apLiftUse159').hidden=!apNearLift159()||ap159.view!=='walk'||Math.abs(ap159.passengerY-ap159.walkFloor)<.04;")
    once("apEl159('apLiftLeave159').disabled=ap159.passengerPhase!=='idle';",
         "apEl159('apLiftLeave159').hidden=true;apEl159('apLiftLeave159').disabled=true;")
    once("apEl159('apLiftUse159').onclick=apLiftUse159;apEl159('apLiftLeave159').onclick=apLiftLeave159;",
         "apEl159('apLiftUse159').onclick=()=>{if(apNearLift159()&&!ap159.inPassenger&&Math.abs(ap159.passengerY-ap159.walkFloor)>.04)apPassengerMove159(ap159.walkFloor);};apEl159('apLiftLeave159').onclick=null;")
    once("  human119.step(dt);if(!ap159.atHouse&&!smart33.hidden)",
         "  human119.step(dt);liftWalkStep71();if(!ap159.atHouse&&!smart33.hidden)")
    once("if(ap159.inPassenger)human119.relocateWalk(parkingOrigin159().add(new THREE.Vector3(0,ap159.passengerY,52.45)));",
         "if(ap159.inPassenger&&ap159.passengerPhase!=='idle'){const a=human119.actor()?.position;if(a)human119.relocateWalk(new THREE.Vector3(a.x,parkingOrigin159().y+ap159.passengerY,a.z));}")
    once("if(ap159.inPassenger){const e=origin.clone().add(new THREE.Vector3(0,ap159.passengerY+1.70,51.0));camera.position.copy(e);camera.lookAt(origin.clone().add(new THREE.Vector3(0,ap159.passengerY+1.40,54.8)));if(actor)actor.visible=false;}",
         "if(ap159.inPassenger&&actor){cabinEye71(camera,actor);}")
    once("else if(ap159.inPassenger){pc.position.set(0,ap159.passengerY+1.70,53.35);pc.lookAt(0,ap159.passengerY+1.35,48);pc.fov=65;actor.visible=false;}",
         "else if(ap159.inPassenger){cabinEye71(pc,actor,origin);}")
    # The keyboard shortcut and any legacy call path must not teleport a passenger.
    start=html.index(b"function apLiftUse159(){")
    end=html.index(b"function apLiftLeave159(){",start)
    html=html[:start]+b"""function apLiftUse159(){if(!apNearLift159()||ap159.passengerPhase!=='idle')return false;apCloseTerminal159();if(Math.abs(ap159.passengerY-ap159.walkFloor)>.04)return apPassengerMove159(ap159.walkFloor);return false;}
 """+html[end:]
    once("function apPassengerMove159(to){if(ap159.passengerPhase!=='idle'",
         "function apPassengerMove159(to){if(ap159.inPassenger){const a=human119.actor()?.position,o=parkingOrigin159();if(!a||Math.abs(a.x-o.x)>.72||a.z-o.z<50.60||a.z-o.z>53.40){toast('かごの中央まで歩いてください');return false;}liftWalkAudit71.rides++;}if(ap159.passengerPhase!=='idle'")
    # Actual ground query diagnostic at known cabin/door coordinates; no player relocation.
    once("function cabinEye71(cam,actor,origin=null){",
         """function liftFloorAudit71(){
  const saved={inPassenger:ap159.inPassenger,atHouse:ap159.atHouse,walkFloor:ap159.walkFloor,passengerY:ap159.passengerY,passengerPhase:ap159.passengerPhase,passengerDoor:ap159.passengerDoor};
  const o=parkingOrigin159();try{
   Object.assign(ap159,{inPassenger:false,atHouse:false,walkFloor:0,passengerY:0,passengerPhase:'idle',passengerDoor:1});
   const b1=liftGround71(o.x,o.y,o.z+50.3)===o.y;
   ap159.passengerDoor=0;const closed=liftGround71(o.x,o.y,o.z+50.3)===undefined;
   Object.assign(ap159,{inPassenger:true,passengerDoor:1});const cabin=liftGround71(o.x,o.y,o.z+52)===o.y;
   ap159.passengerPhase='moving';const moving=liftGround71(o.x,o.y,o.z+52)===null;
   Object.assign(ap159,{inPassenger:true,atHouse:false,passengerY:homeLift159.height,passengerPhase:'idle',passengerDoor:1});
   const top=liftGround71(o.x,o.y+homeLift159.height,o.z+54.4)===o.y+homeLift159.height;
   return {b1,closed,cabin,moving,top};
  }finally{Object.assign(ap159,saved);}
 }
 function cabinEye71(cam,actor,origin=null){""")
    # Ease vehicle transfer speed and fix the changing vertical offset on the pallet.
    once("const t=Math.min(1,lift145.age/18),f=inbound?t:1-t,link=vehicleLink159,",
         "const t=Math.min(1,lift145.age/18),u=t*t*(3-2*t),f=inbound?u:1-u,link=vehicleLink159,")
    once("rig.position.copy(p).add(new THREE.Vector3(0,.69+.27*f,0));rig.rotation.set(0,yaw,0);",
         "rig.position.copy(p).add(new THREE.Vector3(0,.69,0));rig.rotation.set(0,yaw,0);rig.position.y=p.y+.012+parkingRigOffset39(THREE,rig,userGarage58.id,performance.now());")
    # Replace the secret-room midpoint teleport with a continuously translated
    # enclosed transfer cabin. Keep the existing puzzle and shaft sequence.
    once("let progress=0,angles=[0,0,0],actual=[0,0,0],pull=[0,0,0],slide=0,open=0,release=false,inside=false,transfer=0,destination=false,authenticated=false,coreTurn=0;",
         """let progress=0,angles=[0,0,0],actual=[0,0,0],pull=[0,0,0],slide=0,open=0,release=false,inside=false,transfer=0,destination=false,authenticated=false,coreTurn=0;
 const transferCab71=new T.Group();transferCab71.name='Archive continuous transfer capsule';group.add(transferCab71);transferCab71.visible=false;
 box(transferCab71,'Capsule floor',0,0,-.09,2.6,2.5,.18,stone);box(transferCab71,'Capsule ceiling',0,0,2.55,2.6,2.5,.18,dark);
 for(const x of [-1.30,1.30]){box(transferCab71,'Capsule side',x,0,1.23,.12,2.5,2.55,steel);box(transferCab71,'Capsule light',x*.94,0,2.15,.025,1.9,.055,cyan);}
 for(const y of [-1.25,1.25])box(transferCab71,'Capsule end',0,y,1.23,2.6,.12,2.55,dark);
 const transferPath71={from:V(0,0,0),to:V(0,0,0),duration:0,elapsed:0};
 function startTransfer71(enter,actor){if(!actor)return false;destination=enter;transferPath71.from.copy(actor);transferPath71.to.copy(enter?V(65,1.6,-5.8):V(25.35,6.55,4));transferPath71.duration=Math.max(4,transferPath71.from.distanceTo(transferPath71.to)/4.5);transferPath71.elapsed=0;transfer=transferPath71.duration;transferCab71.position.copy(actor);transferCab71.visible=true;return true;}
""")
    once("if(id==='enter'||id==='exit'){destination=id==='enter';transfer=1.6;return '隠し区画へ移動中…';}",
         "if(id==='enter'||id==='exit'){if(!startTransfer71(id==='enter',actor))return null;return '搬送区画で移動します';}")
    once("if(transfer>0){const old=transfer;transfer=Math.max(0,transfer-dt);if(old>.8&&transfer<=.8){inside=destination;room.visible=inside;if(inside){routeStart();move?.(V(65,1.6,-5.8));}else{route.visible=false;move?.(V(25.35,6.55,4));}}if(transfer===0&&!inside){progress=0;angles=[0,0,0];release=false;authenticated=false;}}",
         """if(transfer>0){const r=transferPath71;r.elapsed=Math.min(r.duration,r.elapsed+dt);const t=r.elapsed/r.duration,u=t*t*(3-2*t),p=r.from.clone().lerp(r.to,u);transferCab71.position.copy(p);move?.(p);transfer=Math.max(0,r.duration-r.elapsed);if(transfer===0){inside=destination;room.visible=inside;transferCab71.visible=false;if(inside)routeStart();else{route.visible=false;progress=0;angles=[0,0,0];release=false;authenticated=false;}}}""")
    once("inside=false;transfer=0;destination=false;room.visible=false;route.visible=false;",
         "inside=false;transfer=0;destination=false;transferCab71.visible=false;room.visible=false;route.visible=false;")
    once("secretFade36.hidden=transfer36<=0;",
         "secretFade36.hidden=true;")
    once("secret36?.tick(dt,p=>{human119.relocateWalk(coords(p.x,p.y,p.z));clearInput41();orbitPitch=.16;human119.camera(1);},luxuryActor33());",
         "secret36?.tick(dt,p=>{human119.relocateWalk(coords(p.x,p.y,p.z));},luxuryActor33());")
    once("if(ap159.inPassenger&&actor){cabinEye71(camera,actor);}else if(actor){",
         "if((ap159.inPassenger||transfer36>0)&&actor){cabinEye71(camera,actor);}else if(actor){")
    once("if(ap159.atHouse&&!ap159.inPassenger&&!secret36?.inside&&actor){",
         "if(ap159.atHouse&&!ap159.inPassenger&&!secret36?.inside&&transfer36<=0&&actor){")
    # Guidance tied to actual floor/stair geometry, plus a gentle shared wall finish.
    anchor=" function setupHomeActions29(house){"
    once(anchor,r""" const guide71=document.createElement('div');guide71.id='homeGuide71';guide71.hidden=true;guide71.style.cssText='position:fixed;z-index:144;top:max(10px,env(safe-area-inset-top));left:50%;transform:translateX(-50%);background:#172725c9;color:#f1f4ec;border:1px solid #a6c5bc66;border-radius:8px;padding:6px 11px;font:12px system-ui;pointer-events:none;white-space:nowrap';document.body.append(guide71);
 const marker71=document.createElement('div');marker71.hidden=true;marker71.style.cssText='position:fixed;z-index:144;transform:translate(-50%,-50%);background:#192c2be8;color:#dbfff0;border:1px solid #9ed9bc;border-radius:8px;padding:5px 8px;font:12px system-ui;pointer-events:none';document.body.append(marker71);
 const houseFinishAudit71={walls:0,stairs:0};let stairs71=[];
 function setupHouse71(house){
  const inv=root.matrixWorld.clone().invert(),cache=new Map();
  house.traverse(o=>{
   if(!o.isMesh||!o.geometry||!o.visible||Array.isArray(o.material)||!o.material)return;
   const name=o.userData.name||o.name;if(!o.geometry.boundingBox)o.geometry.computeBoundingBox();o.updateWorldMatrix(true,false);
   const b=o.geometry.boundingBox.clone().applyMatrix4(inv.clone().multiply(o.matrixWorld)),sz=b.getSize(new THREE.Vector3());
   if(/^(?:step58_\d+|V83_ground_stair_oak|V68_stair_walkfloor)/.test(name)){stairs71.push(b.getCenter(new THREE.Vector3()));houseFinishAudit71.stairs++;}
   const m=o.material;if(!/wall|partition|entry_side/i.test(name)||/glass|light|screen|water|trim|rail|door|art|media|acoustic/i.test(name)||!m.isMeshStandardMaterial||m.transparent||m.metalness>.35||sz.z<1.4||Math.min(sz.x,sz.y)>.65)return;
   let next=cache.get(m.uuid);if(!next){next=m.clone();next.roughness=Math.max(.8,m.roughness);next.metalness=0;const prior=next.onBeforeCompile,key=next.customProgramCacheKey();next.onBeforeCompile=function(s,r){prior.call(next,s,r);s.vertexShader='varying vec3 wallP71;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nwallP71=(modelMatrix*vec4(transformed,1.)).xyz;');s.fragmentShader='varying vec3 wallP71;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n{float d=1.-smoothstep(3.,12.,length(vViewPosition));float fine=sin(wallP71.y*260.)*sin((wallP71.x+wallP71.z)*280.);float soft=sin(wallP71.y*12.+sin((wallP71.x+wallP71.z)*7.));diffuseColor.rgb*=1.+d*(fine*.035+soft*.018);}');};next.customProgramCacheKey=()=>key+'-wall71';cache.set(m.uuid,next);}
   o.material=next;houseFinishAudit71.walls++;
  });
 }
 let lastGuide71=-Infinity;
 function updateGuide71(now){
  if(now-lastGuide71<100)return;lastGuide71=now;
  const actor=human119.actor(),show=ap159.atHouse&&!ap159.inPassenger&&human119.state==='walk'&&!secret36?.inside&&!secret36?.busy&&!!actor&&smart33.hidden&&$('settings').classList.contains('hidden');
  guide71.hidden=!show;marker71.hidden=true;if(!show)return;
  const a=root.worldToLocal(actor.position.clone());a.z-=1.01;
  const upper=a.z>2.8,label=upper?'2F':'1F',targets=upper?stairs71.map(p=>({p,label:'階段'})): [{p:new THREE.Vector3(10.7,1.6,1.5),label:'テラス自動ドア'},{p:new THREE.Vector3(homeLift159.x,homeLift159.exitY,1.5),label:'エレベーター'},...stairs71.map(p=>({p,label:'階段'}))];
  const valid=targets.filter(t=>Math.abs(t.p.z-a.z)<2.8);valid.sort((u,v)=>Math.hypot(u.p.x-a.x,u.p.y-a.y)-Math.hypot(v.p.x-a.x,v.p.y-a.y));
  const target=valid[0];if(!target){guide71.textContent=label+' · 探索中';return;}
  const distance=Math.hypot(target.p.x-a.x,target.p.y-a.y),world=coords(target.p.x,target.p.y,target.p.z+.75),v=world.clone().project(camera);
  const text=label+' · '+target.label+' '+Math.round(distance)+'m';if(guide71.textContent!==text)guide71.textContent=text;
  if(distance<18&&v.z>=-1&&v.z<=1&&Math.abs(v.x)<.87&&Math.abs(v.y)<.76){marker71.hidden=false;marker71.textContent=target.label;marker71.style.left=((v.x+1)*50)+'%';marker71.style.top=((1-v.y)*50)+'%';}
 }
"""+anchor)
    once("setupHomeActions29(gltf.scene);console.log(\"WORLD159 residence collision\",collision159.stats);",
         "setupHouse71(gltf.scene);setupHomeActions29(gltf.scene);console.log(\"WORLD159 residence collision\",collision159.stats);")
    once("homeActionFrame47();","homeActionFrame47();updateGuide71(performance.now());")
    # Shorter, slower indoor walk without changing outdoor speed.
    once("distance=game.walkDistance?.()??3.15;",
         "distance=window.world120Residence?.exploring71?.()?Math.min(2.25,game.walkDistance?.()??3.15):(game.walkDistance?.()??3.15);")
    once("targetSpeed=moving?(run&&stance42==='stand'?5.0:2.97)*",
         "targetSpeed=moving?(window.world120Residence?.exploring71?.()?(run&&stance42==='stand'?3.5:2.35):(run&&stance42==='stand'?5.0:2.97))*")
    once("collision159Stats:()=>collision159?.stats,",
         "collision159Stats:()=>collision159?.stats,exploring71:()=>ap159.atHouse&&!ap159.inPassenger&&!secret36?.inside,")
    # Real game camera captures of the upstairs rooms and glass door.
    once("['window_2f',[9.1,2.2,5.7],[9.1,-65,4.1],",
         """['study_2f',[25.35,6.55,5.7],[24.4,6.38,5.1],false],
    ['bedroom_2f',[15.25,7.3,5.7],[15.25,5,5.1],false],
    ['glass_door_1f',[10.7,3.8,1.7],[10.7,.3,1.3],true],
    ['window_2f',[9.1,2.2,5.7],[9.1,-65,4.1],""")
    once("return {rows,warmup:warm52,perf:window.world159ResidencePerf48()};",
         "return {rows,warmup:warm52,perf:window.world159ResidencePerf48(),home71:{finish:houseFinishAudit71,glass:homeAction29.items.some(i=>i.id==='glass'),reticle:!!document.getElementById('aimDot71'),lift:{...liftWalkAudit71},liftFloor:liftFloorAudit71()}};")
    return html
