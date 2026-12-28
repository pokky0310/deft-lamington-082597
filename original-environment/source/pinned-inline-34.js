
// Bundled from WORLD_NEXT_P4_RACE.js
function createWorldNextTimeAttack(THREE,scene){
 const course='neo-loop-v1',key='transforming_world_next_time_attack_v1';
 const gates=[[1034,-298.5],[1034,-128.5],[1125,-128.5],[1125,-298.5]];
 const radius=11;
 const marker=new THREE.Mesh(new THREE.TorusGeometry(3.0,.105,6,28),
  new THREE.MeshBasicMaterial({color:0xffcb61}));
 marker.name='Time attack checkpoint';marker.visible=false;scene.add(marker);
 let armed=false,active=false,index=0,elapsed=0,previous=null,last=null,best=null,frames=[],sampleClock=0;
 try{
  const parsed=JSON.parse(localStorage.getItem(key)||'null');
  if(parsed?.version===1&&parsed.course===course&&Number.isFinite(parsed.seconds)&&parsed.seconds>0&&
   Array.isArray(parsed.frames)&&parsed.frames.length<=12000&&parsed.frames.every(f=>Array.isArray(f)&&f.length===6&&f.every(Number.isFinite)))best=parsed;
 }catch{}
 const panel=document.createElement('div');panel.className='section';
 panel.innerHTML='<h4>NEO CENTRAL タイムアタック</h4><button id="p4RaceStart" type="button">タイムアタック開始・中止</button><p>市街ループ · 陸上 · 4チェックポイント</p>';
 document.getElementById('settings').append(panel);
 const hud=document.createElement('output');hud.id='p4RaceHud';
 hud.style.cssText='position:fixed;left:16px;top:105px;background:#132032e8;padding:8px;color:#eef8fc;z-index:5;border-radius:5px';hud.hidden=true;document.body.append(hud);
 function arm(){
  armed=!armed;active=false;elapsed=0;index=0;previous=null;frames=[];sampleClock=0;hud.hidden=!armed;marker.visible=armed;
 }
 document.getElementById('p4RaceStart').onclick=arm;
 function crossing(a,b,gate){
  const [x,z]=gate,dx=b.x-a.x,dz=b.z-a.z;
  const length=dx*dx+dz*dz;
  const t=length?Math.max(0,Math.min(1,((x-a.x)*dx+(z-a.z)*dz)/length)):0;
  return Math.hypot(a.x+dx*t-x,a.z+dz*t-z)<=radius;
 }
 function tick(dt,state){
  if(!armed){marker.visible=false;return;}
  hud.hidden=state.hidden;marker.visible=!state.hidden;if(state.hidden){previous=null;return;}
  if(active)elapsed+=dt;
  const p=state.position;
  if(state.mode==='land'&&!state.transition&&previous&&Math.hypot(p.x-previous.x,p.z-previous.z)<4){
   const goal=gates[index%gates.length];
   if(crossing(previous,p,goal)){
    if(!active){active=true;elapsed=0;index=1;frames=[];sampleClock=0;}
    else if(++index===gates.length+1){
     last=elapsed;active=false;armed=false;marker.visible=false;
     if(!best||last<best.seconds){
      best={version:1,course,vehicle:state.vehicle,seconds:last,rateHz:10,frames};
      try{localStorage.setItem(key,JSON.stringify(best));}catch{}
     }
     hud.textContent='ゴール · '+last.toFixed(2)+' s · ベスト '+best.seconds.toFixed(2)+' s';
     setTimeout(()=>{if(!armed)hud.hidden=true;},3500);
     return;
    }
   }
  }
  previous={x:p.x,z:p.z};
  if(active&&(sampleClock+=dt)>=.1&&frames.length<12000){
   sampleClock-=.1;frames.push([elapsed,p.x,p.y,p.z,state.yaw,state.speed]);
  }
  const [x,z]=gates[index%gates.length];
  marker.position.set(x,3.3,z);marker.rotation.y=(index%2)*Math.PI/2;
  hud.textContent=(active?'ラップ '+elapsed.toFixed(2)+' s · CP '+(index-1)+'/3':'スタートへ')+
   ' · '+Math.round(Math.hypot(p.x-x,p.z-z))+' m · '+Math.round(Math.abs(state.speed)*3.6)+' km/h';
 }
 return {arm,tick,audit:()=>({armed,active,index,elapsed,last,best,gates})};
}
