from pathlib import Path
def stage75(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage75 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Input modal is isolated above all gameplay layers; floor buttons occupy
    # a dedicated non-overlapping area, independent of the saved HUD coordinates.
    css=r"""<style>
html:has(#settings:not(.hidden)) #ui{position:fixed!important;inset:0!important;z-index:9000!important;display:block!important;pointer-events:none!important;transform:none!important}
html:has(#settings:not(.hidden)) #ui > :not(#settings){pointer-events:none!important}
html:has(#settings:not(.hidden)) #settings:not(.hidden){position:fixed!important;z-index:9001!important;left:auto!important;right:max(12px,env(safe-area-inset-right))!important;top:max(12px,env(safe-area-inset-top))!important;bottom:auto!important;transform:none!important;opacity:1!important;width:min(370px,calc(100vw - 24px))!important;max-height:calc(100dvh - 24px)!important;overflow-y:auto!important;touch-action:pan-y!important;pointer-events:auto!important;display:block!important}
html:has(#settings:not(.hidden)) #settings *{pointer-events:auto!important}
html:has(#settings:not(.hidden)) #settings .panelHandle45{display:none!important}
html:has(#settings:not(.hidden)) :is(#apView159,#apQuick159,#apLiftPanel159,#stanceActions42,#move,#homeMore31,#homeAction29,#apSettingsDock38,#viewTouch,#view75){pointer-events:none!important}
#apLiftPanel159:not([hidden]){position:fixed!important;top:max(10px,env(safe-area-inset-top))!important;right:max(10px,env(safe-area-inset-right))!important;bottom:auto!important;left:auto!important;transform:none!important;z-index:500!important;opacity:1!important;min-width:154px;max-width:180px!important;max-height:80dvh!important;pointer-events:auto!important;overflow:auto!important}
#apLiftPanel159:not([hidden]) .apRow{display:grid!important;grid-template-columns:repeat(2,minmax(60px,1fr))!important;gap:8px!important}
#apLiftPanel159 [data-floor]{position:static!important;transform:none!important;min-height:44px!important;width:100%!important;margin:0!important}
#apLiftPanel159 .panelHandle45{display:none!important}
html:has(#apLiftPanel159:not([hidden])) :is(#apQuick159,#apSettingsDock38,#stanceActions42,#homeMore31,#homeAction29,#view75){display:none!important}
#view75{position:fixed;right:max(12px,env(safe-area-inset-right));top:calc(max(12px,env(safe-area-inset-top)) + 65px);z-index:146;min-height:44px;min-width:78px;background:#162832dd;border:1px solid #96b5bf;border-radius:10px;color:white;pointer-events:auto;touch-action:manipulation}
#view75[hidden]{display:none!important}
</style>"""
    once("</head>",css+"</head>")
    once("const qualityQuick38=document.createElement('div');",r"""const view75=document.createElement('button');view75.id='view75';view75.type='button';view75.hidden=true;view75.textContent='視点：後方';document.body.append(view75);window.world159WalkView75=0;
function cycleView75(){window.world159WalkView75=(window.world159WalkView75+1)%3;view75.textContent=['視点：後方','視点：一人称','視点：前方'][window.world159WalkView75];}
view75.onclick=cycleView75;
const qualityQuick38=document.createElement('div');""")
    once("function qualityRatio38(q,w,h,dpr,touch){const target=q==='high'?(touch?1.6:1.75):q==='low'?.65:q==='mobile'?.85:q==='auto'?1.15:1.25;",
         "function qualityRatio38(q,w,h,dpr,touch){const target=q==='high'?(touch?2.0:2.0):q==='low'?.65:q==='mobile'?1.0:q==='auto'?1.35:1.50;")
    once("touch?3200000:6400000","touch?3600000:6400000")
    once("mobile?2200000:5500000","mobile?3000000:5500000")
    # Use a separate anatomical pose rather than applying Stage74's broken vertex corrections.
    once(" const limbCache73=new WeakMap();",Path(__file__).with_name("world159-motion75.js").read_text()+"\n const limbCache73=new WeakMap();")
    once("const q=prone42,c=Math.max(crouch42*(1-q),land42*.20);",
         "const q=prone42,c=crouch42*(1-q);if(q<.002&&(c>.002||reachUntil75>performance.now()))return articulated75(p,data[person],{crouch:c,phase:crawlPhase73,moving,reach:Math.max(0,Math.sin(Math.PI*T.MathUtils.clamp((reachUntil75-performance.now())/650,0,1)))});")
    once("airDuration42=Math.max(.48,Math.min(.85,(m.counts.jump-1)/30));",
         "airDuration42=.90;")
    once("airTime42+=dt;const t=Math.min(1,airTime42/airDuration42);air42=4*airPeak42*t*(1-t);",
         "airTime42+=dt;const t=Math.min(1,airTime42/airDuration42),u=T.MathUtils.clamp((t-.19)/.60,0,1);air42=4*airPeak42*u*(1-u);")
    once("if(stance42!=='stand'){stance42='stand';return true;}\n   if(crouch42+prone42>.08)return false;",
         "if(stance42==='prone')return false;stance42='stand';crouch42=0;")
    once("let p=kind==='walk'?walking(m,gaitClock30):kind==='run'?pose(m,'run',gaitClock30):pose(m,kind,clock);",
         "let p=kind==='walk'?walking(m,gaitClock30):kind==='run'?pose(m,'run',gaitClock30):pose(m,kind,clock),airPose75=false;")
    start=html.index(b"if(jump>=0){jump=airTime42;")
    end=html.index(b"else {stancePose42",start)
    html=html[:start]+r"""if(jump>=0){jump=airTime42;const phase=Math.min(1,airTime42/airDuration42),j=jump75(m,phase,moving);
 p=j.p;air42=j.h;airPose75=j.inAir;
 if(jump<.08&&jumpFrom72)blend(p,jumpFrom72,1-ease(jump/.08));
 if(phase>=1){jump=-1;air42=0;airTime42=0;land42=1;jumpFrom72=null;prev=p.slice();blendTime=0;}
 }""".encode()+html[end:]
    once("groundPose72(p,air42);}motion72.frames++;",
         "if(!airPose75)groundPose72(p,air42);else{let lo=Infinity,hi=-Infinity;for(let i=1;i<p.length;i+=3){lo=Math.min(lo,p[i]*2);hi=Math.max(hi,p[i]*2);}motion72.lastMin=lo;motion72.lastHeight=hi-lo;}}motion72.frames++;")
    # Three camera modes use the same character and collision camera.
    once("const a=game.cameraYaw(),pitch=T.MathUtils.clamp((game.cameraPitch?.()??.22),-1.55334,1.55334),",
         "const a=game.cameraYaw()+(window.world159WalkView75===2?Math.PI:0),pitch=T.MathUtils.clamp((game.cameraPitch?.()??.22),-1.55334,1.55334),")
    once("if(swimming55&&submerge55)view.y=Math.min(view.y,pos.y+1.25);game.camera.position.copy(view);game.camera.lookAt(walkLook41);",
         "if(swimming55&&submerge55)view.y=Math.min(view.y,pos.y+1.25);game.camera.position.copy(view);game.camera.lookAt(walkLook41);if(window.world159WalkView75===1){const yaw=game.cameraYaw(),p=-pitch;game.camera.position.set(pos.x,pos.y+eyeHeight42(),pos.z);game.camera.lookAt(game.camera.position.clone().add(new T.Vector3(Math.sin(yaw)*Math.cos(p),Math.sin(p),Math.cos(yaw)*Math.cos(p))));}")
    once("return {step,camera,cameraTarget41:()=>walkLook41.clone(),eyeHeight42,toggle,spawnWalk,",
         "return {step,camera,cameraTarget41:()=>walkLook41.clone(),eyeHeight42,seatPose75,viewArms75,reach75:()=>{reachUntil75=performance.now()+650;},toggle,spawnWalk,")
    once("ap159.eye=!ap159.eye;clearInput41();",
         "cycleView75();ap159.eye=window.world159WalkView75===1;clearInput41();")
    once("apEl159('apWalkCamera159').textContent=ap159.eye?'三人称':'一人称';",
         "apEl159('apWalkCamera159').textContent=['視点：後方','視点：一人称','視点：前方'][window.world159WalkView75||0];")
    # First-person hands from the actual original avatar geometry, only during
    # first-person gameplay, not screenshots or third-person cameras.
    once("if(!replace)return renderBeforeGrass56(s,c);",
         """view75.hidden=!ready||human119.state!=='walk'||document.documentElement.classList.contains('autoParking159')||photos59.active;
 const actor75=ready?human119.actor():null,fp75=ready&&human119.state==='walk'&&window.world159WalkView75===1&&c.isPerspectiveCamera&&!photos59.active;
 const prevVisible75=actor75?.visible;let arms75=null;
 if(fp75&&actor75){actor75.visible=false;arms75=human119.viewArms75(c,s);}
 if(!replace){try{return renderBeforeGrass56(s,c);}finally{arms75?.removeFromParent();if(actor75)actor75.visible=prevVisible75;}}""")
    once("try{return renderBeforeGrass56(s,c);}finally{s.background=background;}",
         "try{return renderBeforeGrass56(s,c);}finally{s.background=background;arms75?.removeFromParent();if(actor75)actor75.visible=prevVisible75;}")
    # Seat action uses the actual seat mesh center and a posed visible avatar.
    once("homeAction29.rest=item;return true;}if(item.kind==='tap'",
         "homeAction29.rest=item;human119.seatPose75();return true;}if(item.kind==='tap'")
    once("if(homeAction29.rest?.kind==='bed')human119.finishSleep32();",
         "if(homeAction29.rest?.kind==='bed'||homeAction29.rest?.kind==='seat')human119.finishSleep32();")
    once("const item=homeAction29.near;if(!item||!ap159.atHouse||homeMore31.hidden)return false;",
         "const item=homeAction29.near;if(!item||!ap159.atHouse||homeMore31.hidden)return false;if(item.kind!=='seat'&&item.kind!=='bed')human119.reach75();")
    start=html.index(b"else{const eye=coords(c.x,c.y,item.b.max.z+.78);")
    end=html.index(b"actor.visible=false;}",start)+len(b"actor.visible=false;}")
    html=html[:start]+r"""else{actor.position.copy(coords(c.x,c.y,item.b.max.z+.19));actor.visible=!ap159.eye;
 const eye=coords(c.x,c.y,item.b.max.z+.76),a=carYaw+orbitYaw,pitch=THREE.MathUtils.clamp(-orbitPitch,-1.55334,1.55334);
 if(ap159.eye){camera.position.copy(eye);camera.lookAt(eye.clone().add(new THREE.Vector3(Math.sin(a)*Math.cos(pitch),Math.sin(pitch),Math.cos(a)*Math.cos(pitch))));}
 else{const t=new THREE.Vector3(c.x,c.y,item.b.max.z+.45),d=new THREE.Vector3(c.x+1.65,c.y-1.55,item.b.max.z+1.20),safe=collision159?.cameraClear(t,d)||d;camera.position.copy(coords(safe.x,safe.y,safe.z));camera.lookAt(coords(t.x,t.y,t.z));}}""".encode()+html[end:]
    # QA uses actual movement inputs and captures the running jump/crouch.
    once("if(mode==='walk'||mode==='run')pressed.add('KeyW');if(mode==='run')pressed.add('ShiftLeft');if(['jump','crouch','prone'].includes(mode))",
         "if(['walk','run','runJump','runCrouch'].includes(mode))pressed.add('KeyW');if(['run','runJump','runCrouch'].includes(mode))pressed.add('ShiftLeft');if(mode==='runJump')action42('jump');if(mode==='runCrouch')action42('crouch');if(['jump','crouch','prone'].includes(mode))")
    once("capture('motion_jump_1','jump',8);capture('motion_jump_2','idle',12);capture('motion_land','idle',60);",
         "capture('motion_jump_1','jump',10);capture('motion_jump_2','idle',17);capture('motion_land','idle',60);capture('motion_running_jump','runJump',25);capture('motion_running_land','idle',65);capture('motion_running_crouch','runCrouch',35);capture('motion_running_recover','crouch',35);")
    # Seat motion is frozen while resting; do not rebuild/upload the same pose each frame.
    once("if(game.sleeping?.()){pressed.clear();",
         "if(window.world120Residence?.seated75?.()){pressed.clear();walkVelocity29.set(0,0,0);return;}if(game.sleeping?.()){pressed.clear();")
    once("sleeping32:()=>homeAction29.rest?.kind==='bed',",
         "sleeping32:()=>homeAction29.rest?.kind==='bed',seated75:()=>homeAction29.rest?.kind==='seat',")
    # Test actual modal hit targets and elevator button rectangles on the mobile viewport.
    once("return {rows,icons:[...document.querySelectorAll('#stanceActions42 button')].map",
         """const settings=$('settings'),lift=apLiftPanel159,oldSettings=settingsVisible,oldLift=lift.hidden,ui75={};
   function hit(e){const b=e.getBoundingClientRect(),target=document.elementFromPoint(b.left+b.width/2,b.top+b.height/2);return b.width>0&&b.height>0&&!!target&&(target===e||e.contains(target));}
   try{
    settingsVisible=true;applySettingsVisibility();
    ui75.settingsClose=hit($('closeSettings38'));ui75.quality=hit($('quality'));
    settingsVisible=false;applySettingsVisibility();lift.hidden=false;
    const floors=[...lift.querySelectorAll('[data-floor]')],rects=floors.map(e=>e.getBoundingClientRect());
    ui75.liftCount=floors.length;ui75.liftOverlap=rects.some((a,i)=>rects.slice(i+1).some(b=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom));
    ui75.liftHits=floors.map(hit);
   }finally{lift.hidden=oldLift;settingsVisible=oldSettings;applySettingsVisibility();}
   const oldView=window.world159WalkView75;let rear,front;
   try{window.world159WalkView75=0;human119.camera(1);rear=camera.position.clone();window.world159WalkView75=2;human119.camera(1);front=camera.position.clone();ui75.frontDistance=rear.distanceTo(front);
    const probe=human119.viewArms75(cam,parkingScene159.scene);ui75.armTriangles=probe?probe.geometry.attributes.position.count/3:0;probe?.removeFromParent();
   }finally{window.world159WalkView75=oldView;human119.camera(1);}
   return {rows,ui75,icons:[...document.querySelectorAll('#stanceActions42 button')].map""")
    return html
