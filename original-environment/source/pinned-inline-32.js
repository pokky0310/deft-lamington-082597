
// Bundled from WORLD_NEXT_P4_ENVIRONMENT.js
function createWorldNextEnvironment(THREE, game){
 const key='transforming_world_next_phase4_environment_v1';
 const defaults={version:1,weather:'clear',time:'day',water:'medium',effects:'medium',camera:'weak',volume:0,auto:false,shadow:'off',quality:'standard'};
 const choices={weather:['region','clear','rain','fog','storm','sand','off'],time:['clock','dawn','day','dusk','night'],water:['low','medium','high'],effects:['off','low','medium','high'],camera:['off','weak','standard'],shadow:['off','low','medium','high'],quality:['low','standard','high','auto']};
 let settings={...defaults};
 try{
  const saved=JSON.parse(localStorage.getItem(key)||'null');
  if(saved?.version===1){
   for(const [id,values] of Object.entries(choices))if(values.includes(saved[id]))settings[id]=saved[id];
   if(Number.isFinite(saved.volume))settings.volume=Math.min(1,Math.max(0,saved.volume));
   settings.auto=saved.auto===true;
  }
 }catch{}
 const root=new THREE.Group();root.name='PHASE 4 environment';game.scene.add(root);
 const moon=new THREE.Mesh(new THREE.SphereGeometry(13,12,8),new THREE.MeshBasicMaterial({color:0xd7e5ff,fog:false}));
 moon.visible=false;root.add(moon);
 const pool=new Float32Array(720*3);
 const geometry=new THREE.BufferGeometry();geometry.setAttribute('position',new THREE.BufferAttribute(pool,3).setUsage(THREE.DynamicDrawUsage));
 const textureCanvas=document.createElement('canvas');textureCanvas.width=textureCanvas.height=32;
 const pen=textureCanvas.getContext('2d'),falloff=pen.createRadialGradient(16,16,0,16,16,16);
 falloff.addColorStop(0,'rgba(255,255,255,1)');falloff.addColorStop(.38,'rgba(255,255,255,.75)');
 falloff.addColorStop(1,'rgba(255,255,255,0)');pen.fillStyle=falloff;pen.fillRect(0,0,32,32);
 const material=new THREE.PointsMaterial({color:0xc1e1ff,map:new THREE.CanvasTexture(textureCanvas),
  size:.21,opacity:.55,transparent:true,depthWrite:false});
 const particles=new THREE.Points(geometry,material);particles.frustumCulled=false;root.add(particles);
 const rainGeometry=new THREE.BufferGeometry(),streaks=new Float32Array(480*6);
 rainGeometry.setAttribute('position',new THREE.BufferAttribute(streaks,3).setUsage(THREE.DynamicDrawUsage));
 const rain=new THREE.LineSegments(rainGeometry,new THREE.LineBasicMaterial({color:0xb5d9eb,transparent:true,opacity:.46,depthWrite:false}));
 rain.frustumCulled=false;rain.visible=false;particles.visible=false;root.add(rain);
 const frames={city:'rain',blue:'storm',abyss:'deep',red:'sand',sky:'cloud',forest:'fog'};
 const areas=['neo-central','blue-coast','abyss-9','red-wasteland','sky-archipelago','verdant-range'];
 const regionNames=['city','blue','abyss','red','sky','forest'];
 const lamps=new THREE.InstancedMesh(new THREE.BoxGeometry(.48,.24,.085),new THREE.MeshBasicMaterial({color:0xffcd80}),70);
 lamps.visible=false;root.add(lamps);
 const matrix=new THREE.Matrix4();
 let installed=false, lastTime='',weather='clear',region='city',seconds=0,lastStorm=0,count=0,scale=.86,map=null;
 let phase=0;
 const overlay=document.createElement('output');overlay.id='worldNextEnvironment';
 overlay.style.cssText='position:fixed;left:16px;bottom:65px;padding:.24rem .52rem;border-radius:5px;background:#132032d9;color:#d8efff;font:12px sans-serif;pointer-events:none;z-index:4';
 document.body.append(overlay);
 const css=document.createElement('style');css.textContent='body:has(#garageUi56:not([hidden])) :is(#worldNextEnvironment,#p4RaceHud){display:none!important}';document.head.append(css);
 const ui=document.createElement('div');ui.className='section';ui.innerHTML='<h4>環境・演出</h4>';
 document.getElementById('settings').append(ui);
 const display={weather:'天候',time:'時間帯',water:'水面品質',effects:'エフェクト量',camera:'カメラ振動'};
 const labels={region:'地域連動',clear:'晴れ',rain:'雨',fog:'霧',storm:'雷雨',sand:'砂嵐',off:'OFF',clock:'自動進行',dawn:'朝',day:'昼',dusk:'夕方',night:'夜',low:'低',medium:'中',high:'高',weak:'弱',standard:'標準',cloud:'雲海',deep:'深海'};
 const fields={};
 function persist(){try{localStorage.setItem(key,JSON.stringify(settings));}catch{}}
 function set(id,value){
  if(choices[id]&&!choices[id].includes(value))return false;
  if(id==='volume')value=Number.isFinite(+value)?Math.max(0,Math.min(1,+value)):0;
  if(!(id in defaults)||id==='version')return false;
  settings[id]=value;
  if(fields[id])fields[id].value=value;
  if(id==='shadow'||id==='quality'){
   const select=document.getElementById(id==='shadow'?'shadowMode47':'quality');
   select.value=value;select.dispatchEvent(new Event('change'));
  }
  persist();return true;
 }
 for(const [id,name] of Object.entries(display)){
  const label=document.createElement('label'),select=document.createElement('select');select.id='p4-'+id;
  label.htmlFor=select.id;label.textContent=name;
  for(const value of choices[id])select.add(new Option(labels[value]||value,value));
  select.value=settings[id];select.onchange=()=>set(id,select.value);fields[id]=select;ui.append(label,select);
 }
 const auto=document.createElement('label'),check=document.createElement('input');check.type='checkbox';check.id='p4-auto';check.checked=settings.auto;
 check.onchange=()=>set('quality',check.checked?'auto':'standard');auto.append(check,' FPSに合わせて低・中・高を自動設定');ui.append(auto);
 const label=document.createElement('label'),volume=document.createElement('input');volume.type='range';volume.min='0';volume.max='1';volume.step='.05';volume.value=settings.volume;volume.id='p4-volume';
 label.textContent='音量';label.htmlFor=volume.id;volume.oninput=()=>set('volume',volume.value);ui.append(label,volume);
 for(const [id,control] of [['quality','quality'],['shadow','shadowMode47']]){
  document.getElementById(control).addEventListener('change',event=>{settings[id]=event.target.value;if(id==='quality'){settings.auto=settings.quality==='auto';check.checked=settings.auto;}persist();});
 }
 const baseFog=new THREE.Color(), tint=new THREE.Color(), aim=new THREE.Vector3();
 const colors={sand:0xb48a5d,fog:0xa6bdba,storm:0x4d6477,rain:0x829caf,cloud:0xd0e1ea,deep:0x103b50};
 function boot(regionList){
  map=areas.map(id=>regionList.find(r=>r.id===id));
  const city=map[0];
  for(let i=0;i<lamps.count;i++){
   matrix.makeTranslation(city.x-140+i%14*22,2.9+Math.floor(i/14)*1.25,city.z-62+Math.floor(i/14)*26);
   lamps.setMatrixAt(i,matrix);
  }
  lamps.computeBoundingSphere();lastTime='';installed=true;
  if(settings.shadow!=='off')set('shadow',settings.shadow);
 }
 function animate(dt,state,real){
  if(!installed)return;
  seconds+=dt;phase=(phase+dt/210)%1;
  const p=state.position;
  const tier=state.quality;
  scale=game.renderer.getPixelRatio();
  let nearest=Infinity;
  for(const [i,r] of map.entries()){
   if(!r)continue;
   const distance=Math.hypot(p.x-r.x,p.z-r.z)+(i===4&&p.y<60?370:0);
   if(distance<nearest){nearest=distance;region=regionNames[i];}
  }
  if(state.mode==='dive')region='abyss';
  const timing=['dawn','day','dusk','night'];
  const current=settings.time==='clock'?timing[Math.floor(phase*4)]:settings.time;
  if(lastTime!==current&&game.time()!==current)game.changeTime(current);
  lastTime=current;
  const activeTime=game.time();
  const arc=settings.time==='clock'?phase*2*Math.PI:({dawn:.26,day:1.25,dusk:2.84,night:4.7})[activeTime]??1.25;
  game.sun.position.set(p.x+Math.cos(arc)*900,Math.max(40,Math.sin(arc)*430),p.z-860);
  moon.position.set(p.x-Math.cos(arc)*810,Math.max(90,-Math.sin(arc)*380),p.z-930);
  moon.visible=activeTime==='night'&&state.mode!=='dive';lamps.visible=moon.visible&&Math.hypot(p.x-map[0].x,p.z-map[0].z)<1220;
  weather=settings.weather==='off'?'clear':state.mode==='dive'?'deep':settings.weather==='region'?(nearest<360?frames[region]:'clear'):settings.weather;
  const source=state.mode==='dive'?game.underwaterFog:game.airFog;
  baseFog.copy(source.color);
  const density={sand:.008,fog:.006,storm:.004,rain:.0028,cloud:.003,deep:source.density};
  if(colors[weather]&&weather!=='deep'){
   if(!game.scene.userData.p4Fog)game.scene.userData.p4Fog=new THREE.FogExp2();
   const fog=game.scene.userData.p4Fog;fog.color.copy(baseFog).lerp(tint.setHex(colors[weather]),.58);
   fog.density=density[weather];game.scene.fog=fog;
  }
  const multiplier={off:0,low:.36,medium:.68,high:1}[settings.effects]*(tier==='low'?.55:tier==='high'?1:.78);
  const wet=weather==='rain'||weather==='storm';
  count=Math.floor((wet?420:weather==='deep'?260:weather==='sand'?310:weather==='cloud'?115:0)*multiplier);
  rain.visible=wet&&count>0;particles.visible=!wet&&count>0;
  if(wet){
   for(let i=0;i<count;i++){
    const y=((i*1.713-seconds*19)%20+20)%20;
    const x=Math.sin(i*5.37)*28+(20-y)*.15,z=Math.cos(i*2.93)*28;
    streaks.set([x,y-8,z,x+.12,y-8-.66,z+.03],i*6);
   }
   rain.position.copy(p);rainGeometry.setDrawRange(0,count*2);rainGeometry.attributes.position.needsUpdate=true;
  }else if(count){
   for(let i=0;i<count;i++){
    const x=((i*17.31+seconds*(weather==='sand'?10:1))%46)-23;
    pool.set([x,Math.sin(i*2.3+seconds*.28)*8,Math.cos(i*3.2)*23],i*3);
   }
   particles.position.copy(p);geometry.setDrawRange(0,count);geometry.attributes.position.needsUpdate=true;
   material.color.setHex(colors[weather]||0xc5e2ff);material.size=weather==='cloud'?3.7:weather==='sand'?.31:.15;material.opacity=weather==='cloud'?.29:.58;
  }
  let thunder=false;
  if(weather==='storm'&&seconds-lastStorm>8.2){lastStorm=seconds;thunder=true;}
  if(weather==='storm'&&seconds-lastStorm<.12&&lastStorm>0&&game.scene.fog!==source)
   game.scene.fog.color.lerp(tint.setHex(0xcbd9f4),.65);
  if(settings.camera!=='off'&&!state.firstPerson){
   const strength=settings.camera==='weak'?.45:1;
   const speed=Math.min(1,Math.abs(state.speed)/52);
   const bob=state.mode==='land'?Math.sin(seconds*20)*.041*speed:Math.sin(seconds*3)*.028*speed;
   game.camera.position.y+=bob*strength;
   aim.set(p.x+Math.sin(state.yaw)*(state.mode==='air'?3.9:1.65),p.y+1,p.z+Math.cos(state.yaw)*(state.mode==='air'?3.9:1.65));
   if(state.mode==='air'&&speed>.025)game.camera.lookAt(aim);
  }
  overlay.hidden=state.hidden;
  const caption=(labels[activeTime]||activeTime)+' · '+(labels[weather]||weather);
  if(overlay.textContent!==caption)overlay.textContent=caption;
  game.water(settings.water==='low'?0:settings.water==='high'?1:.63);
  if(real)game.audio.tick(settings.volume,state,weather,thunder);
 }
 return {boot,animate,set,cameraEffects:()=>settings.camera,effects:()=>settings.effects,audit:()=>({settings:{...settings},weather,region,time:game.time(),count,scale,moon:moon.visible,rain:rain.visible})};
}
