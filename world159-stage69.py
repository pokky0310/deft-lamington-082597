def stage69(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage69 anchor",old[:110],html.count(old))
        html=html.replace(old,new,1)
    anchor="function makeStick(id,cb){"
    once(anchor,r"""// Land driving model. Inputs are normalized; speed is in metres/sec.
function driveAxis69(v,dead=.08){
 const a=Math.max(0,Math.min(1,(Math.abs(v)-dead)/(1-dead)));
 return Math.sign(v)*a;
}
function landSpeed69(speed,pedal,brake,dt,garage=false){
 const target=brake?0:pedal*(garage?(pedal<0?2.1:3.3):(pedal<0?5:110/3.6));
 const opposing=speed*target<0;
 const goal=opposing?0:target;
 const reducing=opposing||Math.abs(goal)<Math.abs(speed);
 const rate=brake?13:opposing?10:reducing?(Math.abs(pedal)<.001?(garage?6:5.5):8):(garage?5:8.5);
 const next=speed+Math.max(-rate*dt,Math.min(rate*dt,goal-speed));
 return Math.abs(next)<.001?0:next;
}
function landYaw69(speed,steer,dt,garage=false){
 const v=Math.abs(speed);
 if(v<.02)return 0;
 // Bicycle-like curvature at parking speeds, tapered to a stable
 // maximum lateral acceleration at road speeds.
 const curvature=garage?.42:.32;
 const grip=garage?3.0:6.2;
 const rate=Math.min(v*curvature,garage?1.65:1.45,grip/Math.max(v,.1));
 return -steer*rate*dt*Math.sign(speed);
}
let lastDriveLook69=-Infinity;
function driveAudit69(){
 const out={};
 for(const hz of [30,60,120]){
  let speed=0,heading=0,dt=1/hz;
  for(let i=0;i<hz*3;i++){speed=landSpeed69(speed,1,false,dt);heading+=landYaw69(speed,.35,dt);}
  const forward=speed*3.6;
  for(let i=0;i<hz*3;i++)speed=landSpeed69(speed,1,true,dt);
  const stopped=speed;
  for(let i=0;i<hz*6;i++)speed=landSpeed69(speed,-1,false,dt);
  out[hz]={forward,heading,stopped,reverse:speed*3.6};
 }
 return {rates:out,lowSpeedYaw:Math.abs(landYaw69(2,1,1)),highSpeedYaw:Math.abs(landYaw69(30,1,1)),reverseYaw:landYaw69(-2,1,1),neutral:driveAxis69(.04),max:driveAxis69(1)};
}
"""+anchor)
    once("let pointer=null,sx=0,sy=0,walking=false,run=false,capture=null;",
         "let pointer=null,sx=0,sy=0,walking=false,run=false,capture=null,driveRadius69=42;")
    once("el.style.removeProperty('--knobY30');cb(0,0,false);",
         "el.style.removeProperty('--knobY30');el.classList.remove('driveHeld69');cb(0,0,false);")
    once("sx=e.clientX;sy=e.clientY;if(walk){",
         "sx=e.clientX;sy=e.clientY;driveRadius69=Math.max(24,Math.min(72,Math.min(r.width,r.height)*.40));if(walk){")
    once("el.classList.add('walkHeld30');}capture.setPointerCapture(pointer);",
         """el.classList.add('walkHeld30');}else{el.classList.add('driveHeld69');el.style.setProperty('--knobX30','0px');el.style.setProperty('--knobY30','0px');}capture.setPointerCapture(pointer);""")
    once("else cb(THREE.MathUtils.clamp(dx/42,-1,1),THREE.MathUtils.clamp(dy/42,-1,1),false);",
         """else{const x=THREE.MathUtils.clamp(dx/driveRadius69,-1,1),y=THREE.MathUtils.clamp(dy/driveRadius69,-1,1),d=Math.max(1,Math.hypot(x,y));el.style.setProperty('--knobX30',(x/d*driveRadius69*.66)+'px');el.style.setProperty('--knobY30',(y/d*driveRadius69*.66)+'px');cb(driveAxis69(x),driveAxis69(y,.10),false);}""")
    html=html.replace(b'</style>',b'\n/* Stage69: driving input feedback */\n#move.driveHeld69:after{transform:translate(var(--knobX30,0px),var(--knobY30,0px));background:#d9edecb0}\n</style>',1)
    once("const aimed=!human119?.active()&&!guide118&&viewSteering117&&aim117.yaw!==null;",
         "const aimed=!human119?.active()&&!guide118&&viewSteering117&&aim117.yaw!==null;const landManual69=!human119?.active()&&!guide118&&!marineMode18&&!diving52&&!transition&&flight<.015;")
    once("moveSpeed+=THREE.MathUtils.clamp(targetSpeed-moveSpeed,-acceleration20*dt,acceleration20*dt);\n  if(!guide118&&keys.Space)moveSpeed*=Math.max(0,1-5*dt);",
         """if(landManual69)moveSpeed=landSpeed69(moveSpeed,pedal,!!keys.Space,dt,indoors);
  else{moveSpeed+=THREE.MathUtils.clamp(targetSpeed-moveSpeed,-acceleration20*dt,acceleration20*dt);
   if(!guide118&&keys.Space)moveSpeed*=Math.max(0,1-5*dt);}""")
    once("if(!indoors&&!guide118&&!touchDevice40&&!aimed&&!marineMode18&&!firstPerson&&Math.abs(moveSpeed)>.8&&Math.abs(orbitYaw)>.012){",
         "if(!landManual69&&!indoors&&!guide118&&!touchDevice40&&!aimed&&!marineMode18&&!firstPerson&&Math.abs(moveSpeed)>.8&&Math.abs(orbitYaw)>.012){")
    once("const manualYaw=-steer*(flight>.4?.75:1.28)*dt*handling*(moveSpeed<0?-1:1);",
         "const manualYaw=landManual69?landYaw69(moveSpeed,steer,dt,indoors):-steer*(flight>.4?.75:1.28)*dt*handling*(moveSpeed<0?-1:1);")
    # Explicit view-steering mode still works, but a stale aim cannot override mobile steering.
    once("!guide118&&viewSteering117&&aim117.yaw!==null;const landManual69",
         "!guide118&&!touchDevice40&&viewSteering117&&aim117.yaw!==null;const landManual69")
    # Ordinary land camera drag must not change the physical heading of the car.
    once("if(touchDevice40){\n  if(diving52){",
         "if(touchDevice40||(!marineMode18&&!diving52&&flight<.015&&!transition)){\n  lastDriveLook69=performance.now();if(diving52){")
    once("orbitYaw=THREE.MathUtils.lerp(orbitYaw,0,Math.min(1,dt*.22));",
         """if(!landManual69||performance.now()-lastDriveLook69>1100){const k=landManual69&&Math.abs(moveSpeed)>1?1.65:.22;orbitYaw=wrap117(orbitYaw+wrap117(-orbitYaw)*(1-Math.exp(-k*dt)));}""")
    once("camera.position.lerp(cPos,dragging?1:1-Math.exp(-7.67*dt));",
         "camera.position.lerp(cPos,dragging?1:1-Math.exp(-((!marineMode18&&!diving52&&!transition&&flight<.015)?13:7.67)*dt));")
    # Apply the same acceleration/reverse behavior in the residence basement.
    once("moveSpeed=THREE.MathUtils.damp(moveSpeed,pedal*3.3,8,dt);if(keys.Space)moveSpeed*=Math.exp(-14*dt);\n  carYaw-=steer*2.15*dt*Math.min(1,Math.abs(moveSpeed)/.40)*(moveSpeed<0?-1:1);",
         "moveSpeed=landSpeed69(moveSpeed,pedal,!!keys.Space,dt,true);\n  carYaw+=landYaw69(moveSpeed,steer,dt,true);")
    once("houseBatch:houseBatch66,daySky:!!sky66,",
         "drive69:driveAudit69(),houseBatch:houseBatch66,daySky:!!sky66,")
    return html
