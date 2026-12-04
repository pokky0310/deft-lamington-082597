def stage41(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, ("Stage41 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Close right-shoulder third-person framing. Input is still the Stage39 inverted Y.
    once("let gaitClock30=0;const walkVelocity29=new T.Vector3();",
         "let gaitClock30=0;const walkVelocity29=new T.Vector3();let walkCamReady41=false,walkYaw41=0,walkPitch41=0,walkZoom41=3.15;const walkFocus41=new T.Vector3(),walkLook41=new T.Vector3();")
    once("autoCamera=true,walkDistance159=4.3;", "autoCamera=true,walkDistance159=3.15;")
    once("orbitPitch=.22;walkDistance159=4.3;resetAim117();", "orbitPitch=.22;walkDistance159=3.15;resetAim117();")
    once("walkDistance159=clamp52(walkDistance159*ratio,2,6);","walkDistance159=clamp52(walkDistance159*ratio,1.85,5.5);")
    once("function camera(dt){if(state!=='walk'||!mesh)return;const a=game.cameraYaw(),pitch=T.MathUtils.clamp((game.cameraPitch?.()??.22)+.11,-.55,1.15),distance=game.walkDistance?.()??4.3,radius=distance*Math.cos(pitch);view.set(pos.x-Math.sin(a)*radius,pos.y+1.18+distance*Math.sin(pitch),pos.z-Math.cos(a)*radius);game.camera.position.lerp(view,game.cameraDragging?.()?1:1-Math.exp(-14*Math.max(dt,.001)));game.camera.lookAt(pos.x,pos.y+1.18,pos.z);}",
         """function camera(dt){
 if(state!=='walk'||!mesh)return;
 const a=game.cameraYaw(),pitch=T.MathUtils.clamp((game.cameraPitch?.()??.22)-.22+.15,-.66,1.10),distance=game.walkDistance?.()??3.15;
 const snap=!walkCamReady41||dt>=.5||walkFocus41.distanceToSquared(pos)>9;
 const elapsed=T.MathUtils.clamp(dt,.001,.1),turn=snap?1:1-Math.exp(-elapsed*28),follow=snap?1:1-Math.exp(-elapsed*22);
 if(snap){walkYaw41=a;walkPitch41=pitch;walkZoom41=distance;walkFocus41.copy(pos);walkCamReady41=true;}
 else{walkYaw41+=Math.atan2(Math.sin(a-walkYaw41),Math.cos(a-walkYaw41))*turn;walkPitch41+=(pitch-walkPitch41)*turn;walkZoom41+=(distance-walkZoom41)*follow;walkFocus41.lerp(pos,follow);}
 const sa=Math.sin(walkYaw41),ca=Math.cos(walkYaw41),radius=walkZoom41*Math.cos(walkPitch41),shoulder=.52*Math.min(1,walkZoom41/3.15);
 walkLook41.set(walkFocus41.x-ca*shoulder,walkFocus41.y+1.73,walkFocus41.z+sa*shoulder);
 view.set(walkLook41.x-sa*radius,walkLook41.y+walkZoom41*Math.sin(walkPitch41),walkLook41.z-ca*radius);
 game.camera.position.copy(view);game.camera.lookAt(walkLook41);
}""")
    once("state='walk';game.walkViewStart?.();clock=0;kind='idle';jump=-1;heading=game.yaw();",
         "state='walk';walkCamReady41=false;walkVelocity29.set(0,0,0);game.walkViewStart?.();clock=0;kind='idle';jump=-1;heading=game.yaw();")
    once("function spawnWalk(point,yaw=0){walkVelocity29.set(0,0,0);","function spawnWalk(point,yaw=0){walkCamReady41=false;walkVelocity29.set(0,0,0);")
    once("return {step,camera,toggle,spawnWalk,prepareSleep31()", "return {step,camera,cameraTarget41:()=>walkLook41.clone(),toggle,spawnWalk,prepareSleep31()")
    # Indoor camera safety and first-person modes stay intact; only change the third-person aim.
    once("camera.position.copy(coords(safe.x,safe.y,safe.z));camera.lookAt(actor.position);if(camera.position.distanceTo(actor.position)<.65)",
         "camera.position.copy(coords(safe.x,safe.y,safe.z));camera.lookAt(camera.position.distanceTo(actor.position)<1.1?actor.position:human119.cameraTarget41());if(camera.position.distanceTo(actor.position)<.65)")
    once("else pc.lookAt(actor.position.clone().sub(origin));pc.fov=62;",
         "else pc.lookAt(human119.cameraTarget41().sub(origin));pc.fov=62;")
    # Camera-relative motion follows the stick immediately; mesh heading turns smoothly independently.
    once("let moving=Math.hypot(x,z)>.12&&walkAllowed,run=pressed.has('ShiftLeft')||pressed.has('ShiftRight')||!!stick?.run;const inputMagnitude=Math.min(1,Math.hypot(x,z)),targetSpeed=moving?(run?4.6:2.97)*(run?inputMagnitude:Math.max(0,(inputMagnitude-.12)/.88)):0;if(moving){const desired=game.cameraYaw()+Math.atan2(-x,z);heading+=Math.atan2(Math.sin(desired-heading),Math.cos(desired-heading))*(1-Math.exp(-18*dt));}walkVelocity29.lerp(new T.Vector3(Math.sin(heading)*targetSpeed,0,Math.cos(heading)*targetSpeed),1-Math.exp(-dt*(moving?16:23)));",
         "let moving=Math.hypot(x,z)>.10&&walkAllowed,run=pressed.has('ShiftLeft')||pressed.has('ShiftRight')||!!stick?.run;const inputMagnitude=Math.min(1,Math.hypot(x,z)),targetSpeed=moving?(run?5.0:2.97)*(run?inputMagnitude:Math.max(0,(inputMagnitude-.10)/.90)):0;const desired=moving?game.cameraYaw()+Math.atan2(-x,z):heading;if(moving){heading+=Math.atan2(Math.sin(desired-heading),Math.cos(desired-heading))*(1-Math.exp(-26*dt));}walkVelocity29.lerp(new T.Vector3(Math.sin(desired)*targetSpeed,0,Math.cos(desired)*targetSpeed),1-Math.exp(-dt*(moving?23:32)));if(!moving&&walkVelocity29.lengthSq()<.0025)walkVelocity29.set(0,0,0);")
    once("nextKind=moving?(run&&actualSpeed>2.0?'run':'walk'):'idle';if(kind!==nextKind){change(nextKind);gaitClock30=0;}",
         "nextKind=moving?(run&&actualSpeed>1.65?'run':'walk'):'idle';if(kind!==nextKind){const oldKind=kind;change(nextKind);gaitClock30=nextKind==='walk'&&oldKind==='run'?(m.counts.start-1)/15:0;}")
    once("else if(prev&&blendTime<(kind==='walk'?.12:.4)){const blendDuration=kind==='walk'?.12:.4;",
         "else if(prev&&blendTime<(kind==='idle'?.18:.12)){const blendDuration=kind==='idle'?.18:.12;")
    once("const run=m>=(wasRun?.72:.88)&&forward>=(wasRun?.48:.65);","const run=m>=(wasRun?.65:.82)&&forward>=(wasRun?.42:.60);")
    return html
