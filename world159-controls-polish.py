from pathlib import Path

def controls_polish(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, (old[:100],html.count(old))
        html=html.replace(old,new,1)
    # Undo the mistakenly enlarged lift collar; preserve lift warmup and H marker tracking.
    once("   const collar159=gltf.scene.getObjectByName('V68_ring_collar');\n   if(!collar159?.isMesh)throw Error('Lift ring mesh missing');\n   const apron159=new THREE.Mesh(new THREE.RingGeometry(4.65,5.15,96),collar159.material);apron159.name='V159_lift_surround';apron159.position.set(41.5,7,.13);gltf.scene.add(apron159);\n",'')
    once('V75_exterior_terrace|V159_lift_surround|entry_floor','V75_exterior_terrace|entry_floor')
    once("let mode='land',progress=1,spinAngle=0,orbit=0;","let mode='land',progress=1,spinAngle=0,orbit=0,garageFold159=0;")
    once('assembly.position.y=(NEXUS01_EFFECTIVE_RADIUS-.69)*land+(NEXUS01_EFFECTIVE_RADIUS-1.82)*air+.18*sea;', 'assembly.position.y=THREE.MathUtils.lerp((NEXUS01_EFFECTIVE_RADIUS-.69)*land+(NEXUS01_EFFECTIVE_RADIUS-1.82)*air+.18*sea,.30,garageFold159*land);')
    once('Math.sin(angle*.73)*.58*free+Math.PI/2*sea,','Math.sin(angle*.73)*.58*free+Math.PI/2*(sea+land*garageFold159),')
    once('function update(target,dt){\n  if(!NEXUS01_MODES.includes(target))','function update(target,dt,park159=false){\n  garageFold159=park159?1:Math.max(0,garageFold159-dt*2);\n  if(!NEXUS01_MODES.includes(target))')
    once("if(id==='nexus01')nexus01.update('land',6);","if(id==='nexus01')nexus01.update('land',6,true);")
    once('const object=source.clone(true);\n object.visible=true;',"const object=source.clone(true);\n if(id==='nexus01')nexus01.update('land',6,false);\n object.visible=true;")
    once('(studio?nexusPreview:nexus01).update(studioMode||nexusVisualMode(),dt);',"(studio?nexusPreview:nexus01).update(studioMode||nexusVisualMode(),dt,!studio&&['basement','descending','ascending'].includes(window.world120Residence?.liftPhase145()));")
    # Horizontal ring is wider than the original parking pose; offset only its display bay.
    once('17+5*(i%4),i<4?Math.PI/2:-Math.PI/2',"(id==='nexus01'?16.2:17+5*(i%4)),i<4?Math.PI/2:-Math.PI/2")
    once("state='walk';clock=0;kind='idle';jump=-1;heading=game.yaw();", "state='walk';game.walkViewStart?.();clock=0;kind='idle';jump=-1;heading=game.yaw();")
    once('function step(dt){const showPlayer=game.show();','function step(dt){const showPlayer=game.show();document.documentElement.classList.toggle(\'walking159\',state!==\'car\'&&showPlayer);')
    once("function camera(dt){if(state!=='walk'||!mesh)return;let a=heading+game.orbit();if(game.touchCamera?.()){a=game.cameraYaw();const pitch=T.MathUtils.clamp((game.cameraPitch?.()??.22)+.11,-.22,1.15),radius=4.3*Math.cos(pitch);view.set(pos.x-Math.sin(a)*radius,pos.y+1.18+4.3*Math.sin(pitch),pos.z-Math.cos(a)*radius);}else{view.set(pos.x-Math.sin(a)*4.3,pos.y+2.65,pos.z-Math.cos(a)*4.3);}game.camera.position.lerp(view,1-Math.exp(-8*dt));game.camera.lookAt(pos.x,pos.y+1.18,pos.z);}", "function camera(dt){if(state!=='walk'||!mesh)return;const a=game.cameraYaw(),pitch=T.MathUtils.clamp((game.cameraPitch?.()??.22)+.11,-.55,1.15),distance=game.walkDistance?.()??4.3,radius=distance*Math.cos(pitch);view.set(pos.x-Math.sin(a)*radius,pos.y+1.18+distance*Math.sin(pitch),pos.z-Math.cos(a)*radius);game.camera.position.lerp(view,game.cameraDragging?.()?1:1-Math.exp(-14*Math.max(dt,.001)));game.camera.lookAt(pos.x,pos.y+1.18,pos.z);}")
    once('function toggleCamera(){\n resetAim117();','function toggleCamera(){\n if(human119?.active())return;\n resetAim117();')
    once('let firstPerson=false,frontView108=false,hudVisible=true,settingsVisible=false,orbitYaw=0,orbitPitch=.22,camDistance=12,sensitivity=12,autoCamera=true;','let firstPerson=false,frontView108=false,hudVisible=true,settingsVisible=false,orbitYaw=0,orbitPitch=.22,camDistance=12,sensitivity=12,autoCamera=true,walkDistance159=4.3;')
    once('if(diving52)diveOrbit63.radius=clamp52(diveOrbit63.radius*ratio,3.8,25);','if(human119?.active())walkDistance159=clamp52(walkDistance159*ratio,2,6);\n    else if(diving52)diveOrbit63.radius=clamp52(diveOrbit63.radius*ratio,3.8,25);')
    once(' const gain=sensitivity*.00115,dx=e.clientX-mx,dy=e.clientY-my;',' const gain=sensitivity*(e.pointerType===\'touch\'?Math.PI/(Math.max(360,innerWidth)*6):.00115),dx=e.clientX-mx,dy=e.clientY-my;')
    once(' if(viewSteering117&&!(e.pointerType===\'touch\'&&(human119?.active()||window.world120Residence?.liftPhase145()===\'basement\'))){'," if(human119?.active()){orbitYaw=wrap117(orbitYaw-dx*gain);orbitPitch=clamp52(orbitPitch+dy*gain*.8,-.66,1.04);return;}\n if(viewSteering117&&e.pointerType!=='touch'){")
    once('if(!aimed&&autoCamera&&!dragging&&!firstPerson&&!diving52)', 'if(!human119?.active()&&!aimed&&autoCamera&&!dragging&&!firstPerson&&!diving52)')
    once(' const nexusEye=nexusSelected()?.26+nexus01.car.children[0].position.y:0;', ' if(!human119?.active()){\n const nexusEye=nexusSelected()?.26+nexus01.car.children[0].position.y:0;')
    once(" $('spd').textContent=String(Math.round(Math.abs(moveSpeed)*3.6));$('alt').textContent='高度 '+Math.max(0,rig.position.y-.05).toFixed(1)+' m';", " }\n $('spd').textContent=String(Math.round(Math.abs(moveSpeed)*3.6));$('alt').textContent='高度 '+Math.max(0,rig.position.y-.05).toFixed(1)+' m';")
    once('if(!firstPerson&&!indoors)nextExtended?.adjustCamera(camera,rig.position);','if(!human119?.active()&&!firstPerson&&!indoors)nextExtended?.adjustCamera(camera,rig.position);')
    once('touchCamera:()=>touchDevice40,cameraPitch:()=>orbitPitch,','touchCamera:()=>touchDevice40,cameraPitch:()=>orbitPitch,walkDistance:()=>walkDistance159,cameraDragging:()=>dragging,walkViewStart:()=>{firstPerson=false;frontView108=false;orbitPitch=.22;walkDistance159=4.3;resetAim117();},')
    once("bar.style.display=game.ready()&&!studio&&!game.hidden()?'grid':'none';", "bar.style.display=game.ready()&&!studio&&!game.hidden()&&!game.walking?.()?'grid':'none';")
    once('ready:()=>ready,selected:()=>userGarage58.id,','ready:()=>ready,selected:()=>userGarage58.id,walking:()=>human119?.active(),')
    css='''\n/* WORLD159 walking HUD */\n.walking159 #camera,.walking159 #transform,.walking159 #roof,.walking159 #marine,.walking159 #mobileTransform,.walking159 #mobileRoof,.walking159 #mobileMarine,.walking159 #brake,.walking159 #mode118,.walking159 #modePanel118,.walking159 #altButtons,.walking159 #world100Fleet{display:none!important}\n'''
    html=html.replace(b'</style>',css.encode()+b'</style>',1)
    once(' function liftTick145(dt){',''' let labArmed159=true;
 function checkLab159(){
  const actor=human119.active()?human119.actor():null,p=root.worldToLocal((actor?.visible?actor:rig).position.clone());
  const inside=p.x>=20&&p.x<=32&&p.y>=32&&p.y<=40&&Math.abs(p.z-liftFloor145)<1.8;
  if(!inside){if(p.y<30||p.x<18||p.x>34)labArmed159=true;return false;}
  if(!labArmed159||Math.abs(moveSpeed)>1.5||human119.state==='mount')return false;
  labArmed159=false;moveSpeed=0;setGarageCategory56('paint');return enterGarage56(true);
 }
 function liftTick145(dt){''')
    once("}else if(phase==='basement'){liftDrive145(dt);liftUi145();}","}else if(phase==='basement'){liftDrive145(dt);if(checkLab159())return true;liftUi145();}")
    once("if(human119?.active()){$('vehicle58').value=userGarage58.id;return;}","if(human119?.active()&&!garage56.previous){$('vehicle58').value=userGarage58.id;return;}")
    once('firstPerson:firstPerson||frontView108||diving52,cap:', 'firstPerson:firstPerson||frontView108||diving52||!!human119?.active(),cap:')
    once('for(let j of [a,b,c]){nn[j]+=x;nn[j+1]+=y;nn[j+2]+=z;}', 'nn[a]+=x;nn[a+1]+=y;nn[a+2]+=z;nn[b]+=x;nn[b+1]+=y;nn[b+2]+=z;nn[c]+=x;nn[c+1]+=y;nn[c+2]+=z;')
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(controls_polish(src.read_bytes()))
