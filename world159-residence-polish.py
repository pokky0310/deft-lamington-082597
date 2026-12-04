from pathlib import Path

def residence_polish(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1, (old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Reuse original selector, options, unlock state and vehicle handler.
    once('bar.append(label,controls);document.body.append(bar);', '''bar.append(label,controls);document.body.append(bar);
 const mobileFleet=document.documentElement.classList.contains('touch42');
 if(mobileFleet){const section=document.createElement('div');section.className='section';section.id='world159VehicleSettings';const heading=document.createElement('h4');heading.textContent='車両選択';section.append(heading,label);label.style.display='block';select.style.width='100%';document.getElementById('settings').querySelector('h3').after(section);const tip=document.createElement('small');tip.textContent='陸上で停止・乗車中に変更できます。';section.append(tip);}''')
    once('select.onchange=()=>{if(!game.blocked()&&!game.busy())game.select(select.value);refresh();select.blur();};','select.onchange=()=>{if(!game.blocked()&&!game.busy()&&(!mobileFleet||game.canSwitch()))game.select(select.value);refresh();select.blur();};')
    once("bar.style.display=game.ready()&&!studio&&!game.hidden()?'grid':'none';", "bar.style.display=game.ready()&&!studio&&!game.hidden()?'grid':'none';if(mobileFleet)select.disabled=studio||game.blocked()||game.busy()||!game.canSwitch();")
    once('blocked:()=>!ready||human119?.active()||Boolean(garage56.previous||photos59.active||nextP2?.paused()||transition||pendingFlight),','blocked:()=>!ready||human119?.active()||Boolean(garage56.previous||photos59.active||nextP2?.paused()||transition||pendingFlight),\n canSwitch:()=>ready&&Math.abs(moveSpeed)<.3&&mode62()===\'land\'&&![\'capture\',\'ascending\',\'descending\'].includes(window.world120Residence?.liftPhase145()),')
    # The exterior lift's actual collar has an outer radius of 4.65 m; retain moving deck and clear shaft.
    once('root.add(gltf.scene);root.updateWorldMatrix(true,true);collision159=createResidenceCollision159(THREE,root,gltf.scene);', '''root.add(gltf.scene);
   const collar159=gltf.scene.getObjectByName('V68_ring_collar');
   if(!collar159?.isMesh)throw Error('Lift ring mesh missing');
   const apron159=new THREE.Mesh(new THREE.RingGeometry(4.65,5.15,96),collar159.material);apron159.name='V159_lift_surround';apron159.position.set(41.5,7,.13);gltf.scene.add(apron159);
   root.updateWorldMatrix(true,true);collision159=createResidenceCollision159(THREE,root,gltf.scene);''')
    once('V75_exterior_terrace|entry_floor','V75_exterior_terrace|V159_lift_surround|entry_floor')
    once('/^V68_lift_(split_deck|platform_base)$/.test(o.name)', '/^(V68_lift_(split_deck|platform_base)|V72_H_inlay)$/.test(o.name)')
    once('if(lift145.parts.length!==2)', 'if(lift145.parts.length!==3)')
    # Pre-warm the actual above-ground exit view during the existing loading phase.
    once('function warm145(){const saved=rig.position.clone(),rot=rig.quaternion.clone(),eye=camera.position.clone(),q=camera.quaternion.clone();const phase=lift145.phase;setLiftLevel145(liftFloor145);liftPlace145(liftFloor145);try{liftRender145(true);}finally{setLiftLevel145(liftSurface145);rig.position.copy(saved);rig.quaternion.copy(rot);camera.position.copy(eye);camera.quaternion.copy(q);lift145.phase=phase;}}', '''function warm145(){const saved=rig.position.clone(),rot=rig.quaternion.clone(),eye=camera.position.clone(),q=camera.quaternion.clone(),yawSaved=carYaw,levelSaved=lift145.level;
  const phase=lift145.phase,scissor=renderer.getScissor(new THREE.Vector4()),test=renderer.getScissorTest();
  try{renderer.setScissor(0,0,1,1);renderer.setScissorTest(true);setLiftLevel145(liftFloor145);liftPlace145(liftFloor145);liftRender145(true);
   lift145.phase='ascending';setLiftLevel145(liftSurface145);liftPlace145(liftSurface145);liftCamera145();updateTreeLOD47();cityLod118?.update(camera);renderer.render(scene,camera);
  }finally{setLiftLevel145(levelSaved);rig.position.copy(saved);rig.quaternion.copy(rot);carYaw=yawSaved;camera.position.copy(eye);camera.quaternion.copy(q);lift145.phase=phase;renderer.setScissor(scissor);renderer.setScissorTest(test);}}
'''.rstrip())
    once('root.updateWorldMatrix(true,true);rig.updateWorldMatrix(true,true);}', 'root.updateWorldMatrix(true,false);rig.updateWorldMatrix(true,false);}')
    # Record a recoverable diagnostic for WebGL loss, without increasing persistent rendering work.
    once("renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();gpuStopped52=true;clearInput41();window.boot47.fail('WebGLコンテキストが失われたため停止しました。');});", "renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();gpuStopped52=true;clearInput41();try{localStorage.setItem('world159-last-gpu-error',JSON.stringify({time:new Date().toISOString(),quality:$('quality').value,geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures,position:rig.position.toArray(),lift:window.world120Residence?.liftPhase145()}));}catch(_){}window.boot47.fail('WebGL描画が停止しました。再読み込みしてください。');});")
    return html

if __name__=='__main__':
    import sys
    src,dst=map(Path,sys.argv[1:]);dst.write_bytes(residence_polish(src.read_bytes()))
