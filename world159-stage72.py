def stage72(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage72 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Bold pictograms with distinct silhouettes and a directional arrow.
    a=html.index(b" const icons71=")
    b=html.index(b" function resetStance42(){",a)
    html=html[:a]+r""" const icons71={
 jump:'<circle cx="17" cy="6" r="3.2"/><path d="M16 11l-4 8 8 2 3 8M13 17l-6 8-4 1M15 12l9 2 3-5M14 13l-7-2-3-5"/><path class="arrow72" d="M3 12V3m-3 4 3-4 3 4"/>',
 crouch:'<circle cx="23" cy="8" r="3.4"/><path d="M20 13l-9 5 9 4 5 7M11 18l-5 8h10M18 14l8 4 4-2"/>',
 prone:'<circle cx="27" cy="19" r="3.1"/><path d="M23 22l-11 2-9-3M12 24l-7 4H1M21 23l6 5h6"/><path class="ground72" d="M1 32h32"/>',
 stand:'<circle cx="17" cy="6" r="3.4"/><path d="M17 12v10m0-9-7 6m7-6 7 6m-7 3-5 10m5-10 5 10"/>',
 surface:'<path d="M17 23V4m-7 7 7-7 7 7M2 28q4-4 8 0t8 0 8 0 8 0"/>',
 dive:'<path d="M17 4v19m-7-7 7 7 7-7M2 28q4-4 8 0t8 0 8 0 8 0"/>',
 depth:'<path d="M10 4v24m-5-5 5 5 5-5M24 28V4m-5 5 5-5 5 5"/>'};
 const iconStyle72=document.createElement('style');iconStyle72.textContent='#stanceActions42{grid-template-columns:repeat(2,54px);gap:9px}#stanceActions42 button{height:54px;min-width:54px;background:#15242cdd;border:1.5px solid #e2f0f1aa;box-shadow:0 2px 7px #0005}#stanceActions42 button svg{width:35px!important;height:35px!important;overflow:visible}#stanceActions42 button svg circle{fill:currentColor;stroke:none}#stanceActions42 .arrow72{stroke:#e5eeb2;stroke-width:2.5}#stanceActions42 .ground72{stroke:#b7cbd2;stroke-width:1.6}#stanceActions42 button.active42{background:#487b69;border-color:#e6fff1}';document.head.append(iconStyle72);
 function stanceIcon71(b,key,label){if(b.dataset.icon71===key)return;b.dataset.icon71=key;b.setAttribute('aria-label',label);b.title=label;b.innerHTML='<svg viewBox="-1 0 36 35" fill="none" stroke="currentColor" stroke-width="4.0" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+icons71[key]+'</svg>';}
""".encode()+html[b:]
    # Locomotion starts with a short crossfade, never replays the long start clip.
    once("function walking(m,t){const dur=(m.counts.start-1)/15;if(t<=dur)return pose(m,'start',t);return pose(m,'walk',t-dur)}",
         "function walking(m,t){return pose(m,'walk',t);}")
    once("function gaitRate31(speed,run){return run?Math.max(.12,Math.min(1.12,speed/4.6)):Math.max(.12,Math.min(1,speed/2.97));}",
         "function gaitRate31(speed,run){return run?Math.max(.06,Math.min(1.55,speed/3.3)):Math.max(.06,Math.min(2.05,speed/1.05));}")
    once("if(kind!==nextKind){const oldKind=kind;change(nextKind);gaitClock30=nextKind==='walk'&&oldKind==='run'?(m.counts.start-1)/15:0;}",
         """if(kind!==nextKind){const oldKind=kind;change(nextKind);
 if(oldKind==='walk'&&nextKind==='run')gaitClock30=gaitClock30*m.counts.run/m.counts.walk;
 else if(oldKind==='run'&&nextKind==='walk')gaitClock30=gaitClock30*m.counts.walk/m.counts.run;
 }""")
    once("if(moving)gaitClock30+=dt*gaitRate31(actualSpeed,nextKind==='run');",
         "if(moving)gaitClock30+=dt*gaitRate31(actualSpeed,nextKind==='run');")
    # Original walk/run clips both run at 15 fps; actual stance foot speed is
    # about 1.0 m/s walking and 3.3 m/s running. Keep sprint available, but
    # use natural walking speed and match the cycle rate to translation.
    once("targetSpeed=moving?(window.world120Residence?.exploring71?.()?(run&&stance42==='stand'?3.5:2.35):(run&&stance42==='stand'?5.0:2.97))*",
         "targetSpeed=moving?(window.world120Residence?.exploring71?.()?(run&&stance42==='stand'?3.5:1.55):(run&&stance42==='stand'?5.0:1.85))*")
    # Keep the original vertex animation, with grounded feet, a gentler flexion
    # and a stable jump blend source. No mesh resampling or new skeleton.
    once("let stance42='stand',crouch42=0,prone42=0,air42=0,land42=0,airTime42=0,airDuration42=.65,airPeak42=.45;",
         "let stance42='stand',crouch42=0,prone42=0,air42=0,land42=0,airTime42=0,airDuration42=.65,airPeak42=.45,jumpFrom72=null;const verifyMotion72=new URLSearchParams(location.search).has('verify72'),motion72={frames:0,groundError:0,lastSpeed:0,lastMin:0,lastHeight:0};")
    once("airTime42=0;jump=0;return true;",
         "airTime42=0;jumpFrom72=shown?.slice()||null;jump=0;return true;")
    once("if(t>=1){air42=0;land42=1;}",
         "if(t>=1)air42=0;")
    a=html.index(b" function stancePose42(p,t,moving){")
    b=html.index(b" function eyeHeight42(){",a)
    html=html[:a]+r""" const footCache72=new WeakMap();
 function correctFeet72(p,m){
  let feet=footCache72.get(m);if(!feet){const idle=m.frames.idle,left=[],right=[];for(let i=0;i<m.nv;i++){const x=idle[i*3]*2,y=idle[i*3+1]*2;if(y<-.32&&Math.abs(x)>.035){const weight=1-T.MathUtils.smoothstep(y,-.78,-.32);(x<0?left:right).push({i:i*3+1,w:weight});}}feet=[left,right];footCache72.set(m,feet);}
  for(const foot of feet){let low=Infinity;for(const v of foot)if(v.w>.98)low=Math.min(low,p[v.i]*2);const lift=Math.min(.26,Math.max(0,-1.01-low));if(lift>.0001)for(const v of foot)p[v.i]+=lift*v.w*.5;}
 }
 function groundPose72(p,air=0){
  let low=Infinity,high=-Infinity;for(let i=1;i<p.length;i+=3){low=Math.min(low,p[i]*2);high=Math.max(high,p[i]*2);}
  if(!Number.isFinite(low)||!Number.isFinite(high))return p;
  const shift=(-1.01+air-low)*.5;for(let i=1;i<p.length;i+=3)p[i]+=shift;
  motion72.lastMin=low+shift*2;motion72.lastHeight=high-low;if(verifyMotion72){let actual=Infinity;for(let i=1;i<p.length;i+=3)actual=Math.min(actual,p[i]*2);motion72.lastMin=actual;}motion72.groundError=Math.max(motion72.groundError,Math.abs(motion72.lastMin+1.01-air));return p;
 }
 function stancePose42(p,t,moving){
  if(swimming55)return p;
  const c=Math.max(crouch42,land42*.20),q=prone42;
  if(c>.002||q>.002){
   const S=(a,b,v)=>T.MathUtils.smoothstep(v,a,b);
   // Preserve the ankle region and soften the knee/hip transitions.
   for(let i=0;i<p.length;i+=3){
    let x=p[i]*2,y=p[i+1]*2,z=p[i+2]*2;
    const thigh=S(-.91,-.47,y),hip=S(-.59,-.18,y),torso=S(-.12,.64,y);
    const knee=Math.exp(-Math.pow((y+.49)/.24,2));
    y-=c*(.19*thigh+.15*hip+.055*torso);
    z+=c*(.20*knee-.105*hip+.11*torso);
    if(q>.002){
     const angle=q*1.47,cy=y*Math.cos(angle)-z*Math.sin(angle),cz=y*Math.sin(angle)+z*Math.cos(angle);
     y=cy;z=cz;
    }
    p[i]=x*.5;p[i+1]=y*.5;p[i+2]=z*.5;
   }
  }
  return p;
 }
""".encode()+html[b:]
    # Match the vertical arc and the source clip to one normalized clock.
    once("if(jump>=0){jump+=dt;let duration=(m.counts.jump-1)/30;p=pose(m,'jump',Math.min(jump,duration));stancePose42(p,gaitClock30,moving);if(jump<.12&&shown)blend(p,shown,1-ease(jump/.12));if(jump>=duration){jump=-1;air42=0;airTime42=0;land42=1;prev=p.slice();blendTime=0;}}",
         """if(jump>=0){jump=airTime42;const duration=Math.max(.001,(m.counts.jump-1)/30),phase=Math.min(1,airTime42/airDuration42);
  p=pose(m,'jump',Math.min(duration-.00001,duration*phase));
  stancePose42(p,gaitClock30,moving);
  if(jump<.10&&jumpFrom72)blend(p,jumpFrom72,1-ease(jump/.10));
  if(phase>=1){jump=-1;air42=0;airTime42=0;land42=1;jumpFrom72=null;prev=p.slice();blendTime=0;}
 }""")
    once("if(prev&&blendTime<(kind==='idle'?.18:.12)){const blendDuration=kind==='idle'?.18:.12;",
         "if(prev&&blendTime<(kind==='idle'?.23:.20)){const blendDuration=kind==='idle'?.23:.20;")
    once("blend(p,prev,1-ease(blendTime/blendDuration));}}if(mesh.parent!==game.scene)",
         "blend(p,prev,1-ease(blendTime/blendDuration));}}if(!swimming55){if(kind==='walk'&&jump<0&&crouch42+prone42<.08)correctFeet72(p,m);groundPose72(p,air42);}motion72.frames++;motion72.lastSpeed=actualSpeed;if(mesh.parent!==game.scene)")
    # Expose an opt-in QA control inside the actual avatar closure; step() is
    # the gameplay function and queries the real garage floor/collision system.
    once("snapshot:()=>({person,state,loaded:!!data,kind,jump,swimming:swimming55,submerged:submerge55})",
         """motionProbe72(mode,frames){if(!new URLSearchParams(location.search).has('verify72'))return null;pressed.clear();if(mode==='walk'||mode==='run')pressed.add('KeyW');if(mode==='run')pressed.add('ShiftLeft');if(['jump','crouch','prone'].includes(mode))stanceButtons42.querySelector('[data-action42="'+mode+'"]').click();for(let i=0;i<frames;i++)step(1/60);pressed.clear();return {kind,stance:stance42,jump,air:air42,speed:motion72.lastSpeed,position:pos.toArray(),height:motion72.lastHeight,foot:motion72.lastMin,frames:motion72.frames,error:motion72.groundError};},snapshot:()=>({person,state,loaded:!!data,kind,jump,swimming:swimming55,submerged:submerge55})""")
    anchor=" function apAlignRig159(){"
    once(anchor,r""" if(new URLSearchParams(location.search).has('verify72'))window.world159Motion72=()=>{
  if(!ready||!parkingScene159||human119.state!=='walk'||lift145.phase!=='basement')return null;
  const actor=human119.actor(),origin=parkingOrigin159(),saved=actor.position.clone().add(new THREE.Vector3(0,-1.01,0)),savedYaw=actor.rotation.y,oldYaw=orbitYaw,oldPitch=orbitPitch,rows=[],oldPause=nextAuditPaused;
  nextAuditPaused=true;
  const cam=new THREE.PerspectiveCamera(43,innerWidth/Math.max(1,innerHeight),.1,100);
  function capture(name,mode,n){
   const state=human119.motionProbe72(mode,n),p=actor.position.clone().sub(origin),parent=actor.parent,visible=actor.visible;
   const local=actor.position.clone(),rotation=actor.quaternion.clone();
   try{
    parkingScene159.scene.add(actor);actor.position.copy(p);actor.visible=true;
    cam.position.copy(p).add(new THREE.Vector3(3.9,.85,2.7));cam.lookAt(p.x,p.y-.18,p.z);cam.updateMatrixWorld(true);
    renderer.render(parkingScene159.scene,cam);
    rows.push({name,...state,calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
   }finally{parent.add(actor);actor.position.copy(local);actor.quaternion.copy(rotation);actor.visible=visible;}
  }
  try{
   human119.spawnWalk(origin.clone().add(new THREE.Vector3(0,0,17)),0);orbitYaw=-carYaw;orbitPitch=.10;
   capture('motion_idle','idle',20);capture('motion_walk_1','walk',24);capture('motion_walk_2','walk',14);
   capture('motion_run_1','run',24);capture('motion_run_2','run',14);capture('motion_stop','idle',32);
   capture('motion_jump_1','jump',8);capture('motion_jump_2','idle',12);capture('motion_land','idle',60);
   capture('motion_crouch','crouch',26);capture('motion_stand','crouch',28);capture('motion_prone','prone',30);capture('motion_recover','prone',30);
   return {rows,icons:[...document.querySelectorAll('#stanceActions42 button')].map(b=>({action:b.dataset.action42,svg:!!b.querySelector('svg'),label:b.getAttribute('aria-label')}))};
  }finally{human119.spawnWalk(saved,savedYaw);orbitYaw=oldYaw;orbitPitch=oldPitch;nextAuditPaused=oldPause;human119.camera(1);}
 };
"""+anchor)
    return html
