def stage42(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, ("Stage42 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Existing avatar uses animated vertices in half-metre units, not a skeletal rig.
    # Continuous knee/hip/torso bend and a separate prone rotation retain the original mesh.
    once("let gaitClock30=0;const walkVelocity29=new T.Vector3();", """let gaitClock30=0;const walkVelocity29=new T.Vector3();
 let stance42='stand',crouch42=0,prone42=0,air42=0,land42=0,airTime42=0,airDuration42=.65,airPeak42=.45;
 const stanceButtons42=document.createElement('div');stanceButtons42.id='stanceActions42';stanceButtons42.hidden=true;
 for(const [action,label] of [['jump','跳ぶ'],['crouch','しゃがむ'],['prone','伏せる']]){
  const b=document.createElement('button');b.type='button';b.dataset.action42=action;b.textContent=label;
  b.addEventListener('pointerdown',e=>{e.stopPropagation();});b.addEventListener('click',e=>{e.stopPropagation();action42(action);});stanceButtons42.append(b);
 }document.body.append(stanceButtons42);
 function resetStance42(){stance42='stand';crouch42=prone42=air42=land42=airTime42=0;}
 function action42(action){
  if(state!=='walk'||!mesh||!data||!game.allowed()||game.sleeping?.()||!document.getElementById('settings').classList.contains('hidden'))return false;
  if(action==='jump'){
   if(jump>=0||air42>.01||land42>.08)return false;
   if(stance42!=='stand'){stance42='stand';return true;}
   if(crouch42+prone42>.08)return false;
   const m=data[person];airDuration42=Math.max(.48,Math.min(.85,(m.counts.jump-1)/30));
   airPeak42=game.jumpPeak42?.()??.25;if(airPeak42<.08)return false;
   airTime42=0;jump=0;return true;
  }
  if(jump>=0||air42>.01)return false;
  stance42=stance42===action?'stand':action;return true;
 }
 window.addEventListener('keydown',e=>{
  if(state!=='walk'||e.target?.closest?.('input,select,textarea,button')||!game.allowed()||!document.getElementById('settings').classList.contains('hidden'))return;
  const action={KeyC:'crouch',KeyZ:'prone',Space:'jump'}[e.code];if(!action)return;
  e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)action42(action);
 },true);
 function stanceTick42(dt,allowed){
  const k=1-Math.exp(-Math.min(.1,dt)*15);
  crouch42+=((stance42==='crouch'?1:0)-crouch42)*k;prone42+=((stance42==='prone'?1:0)-prone42)*k;
  if(!allowed){air42=0;airTime42=0;jump=-1;}else if(jump>=0){
   airTime42+=dt;const t=Math.min(1,airTime42/airDuration42);air42=4*airPeak42*t*(1-t);
   if(t>=1){air42=0;land42=1;}
  }else air42=0;
  land42*=Math.exp(-Math.min(.1,dt)*13);
  stanceButtons42.hidden=!(mobilePlayer&&allowed&&state==='walk'&&!game.sleeping?.()&&document.getElementById('settings').classList.contains('hidden'));
  for(const b of stanceButtons42.children){const a=b.dataset.action42,on=stance42===a;b.classList.toggle('active42',on);b.setAttribute('aria-pressed',String(on));b.textContent=a==='jump'?'跳ぶ':on?'立つ':a==='crouch'?'しゃがむ':'伏せる';}
 }
 function stancePose42(p,t,moving){
  const c=Math.max(crouch42,land42*.30),q=prone42;
  if(c<.002&&q<.002&&jump<0&&air42<.001)return p;
  const smooth=(a,b,v)=>{const u=Math.max(0,Math.min(1,(v-a)/(b-a)));return u*u*(3-2*u);};
  let min=Infinity;
  for(let i=0;i<p.length;i+=3){
   let x=p[i]*2,y=p[i+1]*2,z=p[i+2]*2;
   // Feet stay anchored; the knees bend forward and the hips move back/down.
   const thigh=smooth(-.92,-.49,y),hips=smooth(-.58,-.12,y),torso=smooth(-.1,.62,y);
   const knee=Math.exp(-Math.pow((y+.48)/.23,2));
   y-=c*(.16*thigh+.22*hips+.05*torso);
   z+=c*(.24*knee-.13*hips+.19*torso);
   // Prone body pitches toward the ground; alternate limbs slightly while crawling.
   if(q>.002){
    const a=q*1.46,cy=y*Math.cos(a)-z*Math.sin(a),cz=y*Math.sin(a)+z*Math.cos(a);
    const limb=smooth(.16,.34,Math.abs(x)),wave=moving?Math.sin(t*7.5+(x<0?Math.PI:0)):0;
    y=cy+q*(.035*limb+.025*wave*limb);z=cz+q*.055*wave*limb;
   }
   p[i]=x*.5;p[i+1]=y*.5;p[i+2]=z*.5;min=Math.min(min,y);
  }
  const offset=(-1.01+air42-min)*.5;
  if(Number.isFinite(offset))for(let i=1;i<p.length;i+=3)p[i]+=offset;
  return p;
 }
 function eyeHeight42(){return Math.max(.32,1.57-.45*crouch42-1.12*prone42)+air42;}
""")
    # Preserve Stage41 camera and movement, adjusting the look height during stance transitions.
    once("walkFocus41.y+1.73", "walkFocus41.y+1.73-.42*crouch42-1.02*prone42+air42*.65")
    once("const walkAllowed=game.allowed();if(!walkAllowed)", "const walkAllowed=game.allowed();stanceTick42(dt,walkAllowed);if(!walkAllowed)")
    once("targetSpeed=moving?(run?5.0:2.97)*(run?inputMagnitude:Math.max(0,(inputMagnitude-.10)/.90)):0;",
         "targetSpeed=moving?(run&&stance42==='stand'?5.0:2.97)*(run?inputMagnitude:Math.max(0,(inputMagnitude-.10)/.90))*Math.max(.24,1-.44*crouch42-.74*prone42):0;")
    once("nextKind=moving?(run&&actualSpeed>1.65?'run':'walk'):'idle';", "nextKind=moving?(run&&stance42==='stand'&&crouch42+prone42<.1&&actualSpeed>1.65?'run':'walk'):'idle';")
    # Apply deformation before mesh upload and avoid deforming the previous displayed pose twice.
    once("if(jump<.2&&shown)blend(p,shown,1-ease(jump/.2));if(jump>=duration){jump=-1;prev=p.slice();blendTime=0;}}else if(prev&&blendTime<(kind==='idle'?.18:.12))",
         "stancePose42(p,gaitClock30,moving);if(jump<.12&&shown)blend(p,shown,1-ease(jump/.12));if(jump>=duration){jump=-1;air42=0;airTime42=0;land42=1;prev=p.slice();blendTime=0;}}else {stancePose42(p,gaitClock30,moving);if(prev&&blendTime<(kind==='idle'?.18:.12))")
    once("blend(p,prev,1-ease(blendTime/blendDuration));}if(mesh.parent!==game.scene)", "blend(p,prev,1-ease(blendTime/blendDuration));}}if(mesh.parent!==game.scene)")
    once("const label159=jump>=0?'ジャンプ':moving?(kind==='run'?'走行':'歩行'):'徒歩待機';", "const label159=jump>=0?'ジャンプ':stance42==='prone'?(moving?'匍匐移動':'伏せ'):stance42==='crouch'?(moving?'しゃがみ移動':'しゃがみ'):moving?(kind==='run'?'走行':'歩行'):'徒歩待機';")
    once("state='walk';walkCamReady41=false;walkVelocity29.set(0,0,0);", "state='walk';resetStance42();walkCamReady41=false;walkVelocity29.set(0,0,0);")
    once("function spawnWalk(point,yaw=0){walkCamReady41=false;", "function spawnWalk(point,yaw=0){resetStance42();walkCamReady41=false;")
    once("resetToCar(){state='car';kind='idle';", "resetToCar(){resetStance42();stanceButtons42.hidden=true;state='car';kind='idle';")
    once("return {step,camera,cameraTarget41:()=>walkLook41.clone(),toggle,spawnWalk,", "return {step,camera,cameraTarget41:()=>walkLook41.clone(),eyeHeight42,toggle,spawnWalk,")
    once("prepareSleep31(){if(state!=='walk'||!mesh||!data)return false;", "prepareSleep31(){if(state!=='walk'||!mesh||!data)return false;resetStance42();stanceButtons42.hidden=true;")
    once("relocateWalk(point){if(state!=='walk'||!mesh)return false;", "relocateWalk(point){if(state!=='walk'||!mesh)return false;resetStance42();")
    # In first-person mode eye height tracks the pose without changing the collision anchor.
    once("camera.position.copy(actor.position).add(new THREE.Vector3(0,.56,0));", "camera.position.copy(actor.position).add(new THREE.Vector3(0,human119.eyeHeight42()-1.01,0));")
    once("actor.position.clone().sub(origin).add(new THREE.Vector3(0,.56,0))", "actor.position.clone().sub(origin).add(new THREE.Vector3(0,human119.eyeHeight42()-1.01,0))")
    # Conservative jump height indoors; no new ability to cross collision walls or unsupported ground.
    once("sleeping:()=>window.world120Residence?.sleeping32?.()===true,", "sleeping:()=>window.world120Residence?.sleeping32?.()===true,\n jumpPeak42:()=>window.world120Residence?.liftPhase145()==='outside'?.48:.20,")
    once("</style>", """/* Stage42 pedestrian posture buttons; avoid left movement and right look area. */
 #stanceActions42{position:fixed;right:max(12px,env(safe-area-inset-right));bottom:calc(max(12px,env(safe-area-inset-bottom)) + 70px);z-index:133;display:grid;grid-template-columns:repeat(2,48px);gap:7px;pointer-events:auto}
 #stanceActions42[hidden],html:not(.walking159) #stanceActions42,html:has(#settings:not(.hidden)) #stanceActions42,body:has(#garageUi56:not([hidden])) #stanceActions42{display:none!important}
 #stanceActions42 button{height:48px;min-width:48px;border-radius:50%;border:1px solid #c1d9d1;background:#162622bd;color:#f3f8f6;font:600 10px system-ui;touch-action:manipulation}
 #stanceActions42 button:first-child{grid-column:2}#stanceActions42 button.active42{background:#487b69;border-color:#dcffec}
 </style>""") if html.count(b"</style>")==1 else None
    # The game contains several style tags; inject once at the first closing tag.
    if b'#stanceActions42{position:fixed' not in html:
        css=b"""<style>#stanceActions42{position:fixed;right:max(12px,env(safe-area-inset-right));bottom:calc(max(12px,env(safe-area-inset-bottom)) + 70px);z-index:133;display:grid;grid-template-columns:repeat(2,48px);gap:7px;pointer-events:auto}#stanceActions42[hidden],html:not(.walking159) #stanceActions42,html:has(#settings:not(.hidden)) #stanceActions42,body:has(#garageUi56:not([hidden])) #stanceActions42{display:none!important}#stanceActions42 button{height:48px;min-width:48px;border-radius:50%;border:1px solid #c1d9d1;background:#162622bd;color:#f3f8f6;font:600 10px system-ui;touch-action:manipulation}#stanceActions42 button:first-child{grid-column:2}#stanceActions42 button.active42{background:#487b69;border-color:#dcffec}</style>"""
        assert b"</head>" in html
        html=html.replace(b"</head>",css+b"</head>",1)
    return html
