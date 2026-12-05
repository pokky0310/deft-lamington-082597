def stage79(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage79 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Override the older, more-specific game HUD selectors. A real grid with
    # two rows, not two independent fixed-position elements.
    once("</head>",r"""<style>
html.settingsModal77 #settingsModal77#settingsModal77[open]{position:fixed!important;inset:0!important;margin:auto!important;width:min(560px,calc(100vw - 24px))!important;height:calc(100dvh - 20px)!important;max-width:none!important;max-height:none!important;padding:0!important;display:grid!important;grid-template-rows:auto minmax(0,1fr)!important;grid-template-columns:minmax(0,1fr)!important;align-items:stretch!important;justify-items:stretch!important;align-content:stretch!important;gap:0!important;background:#172b2e!important;border:1px solid #63887c!important;border-radius:12px!important;overflow:hidden!important;box-sizing:border-box!important}
html.settingsModal77 #settingsModal77#settingsModal77 > #settingsToolbar78#settingsToolbar78{position:relative!important;inset:auto!important;transform:none!important;display:flex!important;width:100%!important;height:auto!important;min-height:52px!important;max-width:none!important;margin:0!important;padding:4px 10px!important;box-sizing:border-box!important;grid-row:1!important;grid-column:1!important;z-index:1!important;align-items:center!important;justify-content:space-between!important;border:0!important;border-bottom:1px solid #63887c!important;touch-action:pan-y!important}
html.settingsModal77 #settingsModal77#settingsModal77 > #settingsToolbar78 #closeSettings38{position:relative!important;inset:auto!important;transform:none!important;display:block!important;flex:0 0 auto!important;width:auto!important;min-width:96px!important;max-width:55%!important;margin:0!important;min-height:44px!important}
html.settingsModal77 #settingsModal77#settingsModal77 > #settings#settings:not(.hidden){position:relative!important;inset:auto!important;transform:none!important;display:block!important;grid-row:2!important;grid-column:1!important;width:100%!important;height:100%!important;min-width:0!important;min-height:0!important;max-width:none!important;max-height:none!important;margin:0!important;padding:12px!important;z-index:auto!important;overflow-x:hidden!important;overflow-y:auto!important;touch-action:pan-y!important;opacity:1!important;border:0!important;border-radius:0!important;box-sizing:border-box!important}
html.settingsModal77 #settingsModal77#settingsModal77 #qualityQuick38{position:static!important;inset:auto!important;transform:none!important;z-index:auto!important}
html.settingsModal77 :is(#ui,#apQuick159,#apLiftPanel159,#view75,#aimDot71,#apSettingsDock38){visibility:hidden!important;pointer-events:none!important}
html.delivery79 :is(#aimDot71,#stanceActions42,#mobile,#homeMore31,#homeActionButton29,#view75){visibility:hidden!important;pointer-events:none!important}
html.delivery79 #apQuick159 button:not(#apSkip159):not(#apSettings159){display:none!important}
html.delivery79 #apQuick159{max-width:calc(100vw - 24px)!important;white-space:normal!important}
</style></head>""")
    # The existing layout editor's resize observer must not reposition the
    # settings panel while it is owned by the modal.
    once("function positionPanel45(e,k,x,y){",
         "function positionPanel45(e,k,x,y){if(e.id==='settings'&&e.closest('#settingsModal77'))return;")
    # Keep the full original view behavior for inspection/walk; cinematic
    # transport uses a stable FOV, relative camera offset and clear ceiling.
    once("function view(p,mode='follow',angle=.58,zoom=1,walkFloor=0){cam.aspect=1;cam.fov=mode==='gallery'?65:43;",
         "function view(p,mode='follow',angle=.58,zoom=1,walkFloor=0,delivery79=false){cam.fov=delivery79?52:mode==='gallery'?65:43;")
    once("residentialCeiling.visible=mode!=='overview'&&mode!=='mechanism';",
         "residentialCeiling.visible=!delivery79&&mode!=='overview'&&mode!=='mechanism';")
    once("const pc=parkingScene159.view(p,ap159.view,ap159.angle,ap159.zoom,ap159.walkFloor);",
         """const cinematic79=busy&&ap159.view==='follow'&&!ap159.inPassenger&&!ap159.atHouse;
 const pc=parkingScene159.view(p,ap159.view,ap159.angle,ap159.zoom,ap159.walkFloor,cinematic79);
 document.documentElement.classList.toggle('delivery79',cinematic79);
 if(cinematic79)followCamera79(pc,p,dt);else deliveryCam79.active=false;""")
    once(" function apReset159(full=false){",
         r""" const deliveryCam79={active:false,offset:new THREE.Vector3(),target:new THREE.Vector3(),frames:0,changes:0};
 function followCamera79(cam,p,dt){
  const t=deliveryCam79.target.set(p.x,p.y+1.05,p.z);
  const desired=cam.position.clone().sub(t);
  if(!Number.isFinite(desired.lengthSq())||desired.lengthSq()<.1)desired.set(4.2,2.6,-5.4);
  desired.setLength(THREE.MathUtils.clamp(desired.length(),4.5,9));
  desired.y=THREE.MathUtils.clamp(desired.y,.9,3.4);
  if(!deliveryCam79.active){deliveryCam79.active=true;deliveryCam79.offset.copy(desired);deliveryCam79.changes++;}
  else deliveryCam79.offset.lerp(desired,1-Math.exp(-Math.min(.1,Math.max(.001,dt))*5));
  cam.position.copy(t).add(deliveryCam79.offset);cam.lookAt(t);cam.fov=52;cam.updateProjectionMatrix();deliveryCam79.frames++;
 }
 function apReset159(full=false){deliveryCam79.active=false;document.documentElement.classList.remove('delivery79');""")
    once("function apVisible159(on){",
         "function apVisible159(on){if(!on)document.documentElement.classList.remove('delivery79');")
    # Do not render first-person viewmodel during an automatic follow camera.
    once("const actor75=ready?human119.actor():null,fp75=ready&&human119.state==='walk'&&window.world159WalkView75===1",
         "const actor75=ready?human119.actor():null,fp75=ready&&!document.documentElement.classList.contains('delivery79')&&human119.state==='walk'&&window.world159WalkView75===1")
    # The actual app loop drives parking and retrieval; QA only places the
    # avatar next to the physical terminal and reads state.
    once(" function apAlignRig159(){",
         r""" if(new URLSearchParams(location.search).has('verify79'))window.world159Delivery79=(prepare=false)=>{
  if(!ready||!parkingScene159||lift145.phase!=='basement'||human119.state!=='walk')return null;
  if(prepare){if(ap159.state!=='ready')return null;ap159.view='walk';human119.relocateWalk(parkingOrigin159().add(new THREE.Vector3(2.8,0,7.15)));clearInput41();human119.camera(1);}
  const cam=parkingScene159.cam;
  return {state:ap159.state,t:ap159.t,view:ap159.view,follow:ap159.follow,terminal:ap159.terminalOpen,near:apNearTerminal159(),camera:cam.position.toArray(),aspect:cam.aspect,fov:cam.fov,frames:deliveryCam79.frames,changes:deliveryCam79.changes,cinematic:document.documentElement.classList.contains('delivery79'),lost:renderer.getContext().isContextLost()};
 };
 function apAlignRig159(){""")
    return html
