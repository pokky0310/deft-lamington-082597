// Actual game smoke probe using Chromium CDP, not a mock renderer.
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const port=9222, out='residence-qa48';
fs.mkdirSync(out,{recursive:true});
const chrome=spawn(process.env.CHROME_BIN||'google-chrome',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port='+port,'--user-data-dir=/tmp/world159-qa48','--window-size=1000,650','about:blank'],{stdio:'ignore'});
const server=spawn('python3',['-m','http.server','8765','--directory','_site'],{stdio:'ignore'});
let ws;
try{
 let tab;
 for(let i=0;i<40;i++){try{tab=(await (await fetch('http://127.0.0.1:'+port+'/json/list')).json()).find(x=>x.type==='page');if(tab)break;}catch{}await sleep(500);}
 if(!tab)throw Error('Chromium CDP unavailable');
 ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise((r,j)=>{ws.addEventListener('open',r,{once:true});ws.addEventListener('error',j,{once:true});});
 let seq=0;const pending=new Map(),errors=[];
 ws.addEventListener('message',e=>{let m=JSON.parse(e.data);if(m.id){const p=pending.get(m.id);if(p){pending.delete(m.id);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}}else if(m.method==='Log.entryAdded'&&/Shader Error|WebGLProgram.*error/i.test(m.params.entry.text)){errors.push(m.params.entry.text);}else if(m.method==='Runtime.consoleAPICalled'&&['error','warning'].includes(m.params.type)){errors.push(m.params.args.map(a=>a.value??a.description??a.type).join(' ').slice(0,3000));}else if(m.method==='Runtime.exceptionThrown'){errors.push(m.params.exceptionDetails?.exception?.description||m.params.exceptionDetails?.text);}});
 function send(method,params={}){const id=++seq;return new Promise((resolve,reject)=>{pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});}
 await send('Runtime.enable');await send('Page.enable');await send('Log.enable');
 await send('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:2,mobile:true});
 await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
 await send('Page.navigate',{url:'http://127.0.0.1:8765/world159-preview.html?verify55=1&verify48=1&verify72=1&verify79=1&verify80=1&verify82=1&verify83=1'});
 let report=null;
 for(let i=0;i<260;i++){
  const r=await send('Runtime.evaluate',{expression:"typeof window.world159Verify55==='function'?window.world159Verify55():null",returnByValue:true,awaitPromise:true});
  if(r.exceptionDetails){errors.push(r.exceptionDetails.exception?.description||r.exceptionDetails.text);break;}
  report=r.result?.value;if(report)break;const boot=await send('Runtime.evaluate',{expression:'window.boot47?.state',returnByValue:true});if(boot.result?.value?.failed){errors.push('Startup failed: '+JSON.stringify(boot.result.value));break;}if(i%20===0){const p=await send('Runtime.evaluate',{expression:'JSON.stringify(window.world159Boot58?.()??{boot:window.boot47?.state,report:window.world47Debug?.report}).slice(0,3000)',returnByValue:true});console.log('startup',i,p.result?.value);}await sleep(1800);
 }
 if(report?.rows){
  const home=await send('Runtime.evaluate',{expression:"window.world159Verify48?.()",returnByValue:true,awaitPromise:true});
  if(home.exceptionDetails)errors.push(home.exceptionDetails.exception?.description||home.exceptionDetails.text);
  if(home.result?.value?.rows){report.home71=home.result.value.home71;report.residence=home.result.value.rows.filter(r=>!r.name.startsWith('interior81_')).map(r=>({...r,image:undefined}));report.rows.push(...home.result.value.rows);}
 }
 // Persist residential screenshots immediately, even if later transfer QA fails.
 if(report?.home71?.interior81){
  for(const row of report.rows.filter(x=>x.name.startsWith('interior81_'))){if(row.image?.startsWith('data:image/png;base64,'))fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));}
  fs.writeFileSync(out+'/interior81-report.json',JSON.stringify({report:{home71:report.home71}},null,2));
  console.log('Interior81 actual captures',JSON.stringify(report.home71.interior81));
 }
 if(report?.rows){
  const cam80=await send('Runtime.evaluate',{expression:"window.world159Camera80?.()",returnByValue:true,awaitPromise:true});
  if(cam80.exceptionDetails)errors.push(cam80.exceptionDetails.exception?.description||cam80.exceptionDetails.text);
  if(cam80.result?.value?.rows){const {rows,...meta}=cam80.result.value;report.camera80={...meta,rows:rows.map(({image,...x})=>x)};report.rows.push(...rows);}
  const motion=await send('Runtime.evaluate',{expression:"window.world159Motion72?.()",returnByValue:true,awaitPromise:true});
  if(motion.exceptionDetails)errors.push(motion.exceptionDetails.exception?.description||motion.exceptionDetails.text);
  if(motion.result?.value?.rows){report.motion72=motion.result.value.rows.map(({image,...r})=>r);report.icons72=motion.result.value.icons;report.ui75=motion.result.value.ui75;report.rows.push(...motion.result.value.rows);}
  // Stage82: invoke the real collision/actor/action probe and save its rendered frames.
  const play83=await send('Runtime.evaluate',{expression:"window.world159Play83?.()",returnByValue:true,awaitPromise:true});
  if(play83.result?.value){const {shots,...meta}=play83.result.value;report.play83={...meta,shots:shots.map(({image,...r})=>r)};
   for(const row of shots)if(row.image?.startsWith('data:image/png;base64,'))fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));
   fs.writeFileSync(out+'/play83-report.json',JSON.stringify(report.play83,null,2));}
  const probe82=await send('Runtime.evaluate',{expression:"window.world159Passages82?.()",returnByValue:true,awaitPromise:true});
  if(probe82.exceptionDetails)errors.push(probe82.exceptionDetails.exception?.description||probe82.exceptionDetails.text);
  if(probe82.result?.value){
   const {shots,...meta}=probe82.result.value;
   report.passages82={...meta,shots:shots.map(({image,...x})=>x)};
   for(const row of shots){if(row.image?.startsWith('data:image/png;base64,'))fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));}
   fs.writeFileSync(out+'/passages82-report.json',JSON.stringify(report.passages82,null,2));
   console.log('Stage82 passage and camera verification',JSON.stringify(report.passages82));
  }
  await sleep(400);
  // Actual browser touch dispatch, not element.click or a forced visibility flag.
  async function tap76(id){
   const e=await send('Runtime.evaluate',{expression:"(()=>{const e=document.getElementById("+JSON.stringify(id)+");if(!e)return null;const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);return {x,y,w:r.width,h:r.height,hit:t===e||e.contains(t),target:t?.id||t?.tagName}})()",returnByValue:true});
   const r=e.result?.value;if(!r?.hit||!r.w||!r.h)return {ok:false,...r};
   await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:r.x,y:r.y}]});
   await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(350);return {ok:true,...r};
  }
  const visible76=async()=>{const v=await send('Runtime.evaluate',{expression:"!document.getElementById('settings').classList.contains('hidden')",returnByValue:true});return v.result?.value;};
  const start76=await visible76();
  const open76=await tap76('apSettingsDock38'),opened76=await visible76();
  // Verify native controls and real touch scrolling while the modal is open.
  const modalState77=async()=>{const r=await send('Runtime.evaluate',{expression:"(()=>{const p=document.getElementById('settings'),d=document.getElementById('settingsModal77'),b=p.getBoundingClientRect(),c=document.querySelector('#qualityQuick38 input[type=checkbox]');if(c)c.id='qaStability77';return {modal:d.open&&p.parentNode===d,scroll:p.scrollTop,max:p.scrollHeight-p.clientHeight,x:b.right-26,y:b.top+b.height*.79,end:b.top+b.height*.25,checked:c?.checked,panelRect:{top:b.top,bottom:b.bottom,left:b.left,right:b.right},toolbarRect:(()=>{const a=document.getElementById('settingsToolbar78').getBoundingClientRect();return {top:a.top,bottom:a.bottom,left:a.left,right:a.right}})(),quickTop:document.getElementById('qualityQuick38').getBoundingClientRect().top,quickPosition:getComputedStyle(document.getElementById('qualityQuick38')).position,closeTop:document.getElementById('closeSettings38').getBoundingClientRect().top,touch:getComputedStyle(document.documentElement).touchAction}})()",returnByValue:true});return r.result?.value;};
  const before77=await modalState77();
  // Apply through the real select's change handler, measure actual canvas dimensions, then restore.
  const quality80=await send('Runtime.evaluate',{expression:"(()=>{const e=document.getElementById('quality'),c=document.querySelector('#qualityQuick38 input[type=checkbox]');const old=e.value,on=c.checked;if(on)c.click();e.value='high';e.dispatchEvent(new Event('change',{bubbles:true}));return {old,on}})()",returnByValue:true});
  await sleep(600);
  const high80=await send('Runtime.evaluate',{expression:"(()=>{const c=[...document.querySelectorAll('canvas')].sort((a,b)=>b.width*b.height-a.width*a.height)[0];return {w:c.width,h:c.height,ratio:c.width/innerWidth,selected:document.getElementById('quality').value}})()",returnByValue:true});
  const saved80=quality80.result.value;
  await send('Runtime.evaluate',{expression:"(()=>{const e=document.getElementById('quality'),c=document.querySelector('#qualityQuick38 input[type=checkbox]');e.value="+JSON.stringify(saved80.old)+";e.dispatchEvent(new Event('change',{bubbles:true}));if(c.checked!=="+JSON.stringify(saved80.on)+")c.click()})()",returnByValue:true});
  report.high80=high80.result?.value;
  const check77=await tap76('qaStability77'),afterCheck77=await modalState77();
  await tap76('qaStability77');
  const restored77=await modalState77();
  await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:before77.x,y:before77.y}]});
  for(let i=1;i<=12;i++){await send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:before77.x,y:before77.y+(before77.end-before77.y)*i/12}]});await sleep(25);}
  await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(450);
  const afterScroll77=await modalState77();
  const scrollShot77=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(scrollShot77.data)fs.writeFileSync(out+'/settings_scroll77.png',Buffer.from(scrollShot77.data,'base64'));
  report.settings77={before77,check77,afterCheck77,restored77,afterScroll77};
  const shot76=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(shot76.data)fs.writeFileSync(out+'/settings_open76.png',Buffer.from(shot76.data,'base64'));
  const close76=await tap76('closeSettings38'),closed76=!(await visible76());
  const reopen76=await tap76('apSettingsDock38'),reopened76=await visible76();
  await tap76('closeSettings38');
  report.settings76={start76,open76,opened76,close76,closed76,reopen76,reopened76};
  // Actual terminal buttons and normal gameplay animation loop; no forced transfer state.
  const deliveryState=async(prepare=false)=>{const r=await send('Runtime.evaluate',{expression:'window.world159Delivery79?.('+prepare+')',returnByValue:true});return r.result?.value;};
  async function capture79(name){const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(shot.data)fs.writeFileSync(out+'/'+name+'.png',Buffer.from(shot.data,'base64'));return await deliveryState();}
  // Save every preceding real scene result before any new transfer gate can fail.
  for(const row of report.rows){if(row.image?.startsWith('data:image/png;base64,')){fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));delete row.image;}}
  const deliveryReport93={};report.delivery79=deliveryReport93;
  const persist93=(patch)=>{Object.assign(deliveryReport93,patch);fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));};
  const prepared79=await deliveryState(true);await sleep(500);persist93({prepared79});
  if(!prepared79?.supported93||prepared79.floor93!==0||!prepared79.near||prepared79.house93)throw Error('Stage93 invalid physical terminal approach '+JSON.stringify(prepared79));
  await capture79('delivery_approach93');
  async function waitTap80(id,tries=30){for(let i=0;i<tries;i++){const v=await tap76(id);if(v.ok)return v;await sleep(400);}return {ok:false,id,reason:'not hittable after 30 probes',state:await deliveryState()};}
  const terminal79=await waitTap80('apTerminalOpen159');persist93({terminal79});
  if(!terminal79.ok||!(await deliveryState())?.terminal)throw Error('Stage93 actual terminal touch failed '+JSON.stringify(terminal79));
  const pref79=await send('Runtime.evaluate',{expression:"(()=>{const p=document.getElementById('apPrefs159');p.open=true;const c=document.getElementById('apFollowSetting159');c.scrollIntoView({block:'center'});return c.checked})()",returnByValue:true});
  let followTap79=null;if(pref79.result?.value===false)followTap79=await tap76('apFollowSetting159');
  await send('Runtime.evaluate',{expression:"document.getElementById('apPrefs159').open=false;document.getElementById('apPark159').scrollIntoView({block:'center'})",returnByValue:true});
  const terminalShot79=await capture79('delivery_terminal79'),parkTap79=await waitTap80('apPark159'),parking79=[];
  async function track79(prefix,goal){
   const rows=[],marks=new Set();
   const deadline=Date.now()+720000;
   for(let i=0;i<1440&&Date.now()<deadline;i++){const s=await deliveryState();if(!s)break;
    const k=s.state===goal?'done':Math.floor((prefix==='park'?s.t:20-s.t)/5);
    if(!marks.has(k)){marks.add(k);rows.push(await capture79('delivery_'+prefix+'_'+k+'79'));}
    if(i%30===0)console.log('Stage93 transfer progress',prefix,i,JSON.stringify(s));
    if(s.state===goal)break;await sleep(500);
   }return rows;
  }
  persist93({followTap79,terminalShot79,parkTap79,parking79});
  if(!parkTap79.ok||(await deliveryState())?.state!=='parking')throw Error('Stage93 actual park touch failed '+JSON.stringify(parkTap79));
  parking79.push(...await track79('park','parked'));
  persist93({parking79});
  if(!parking79.some(x=>x.state==='parked'))throw Error('Stage93 transfer did not reach parked '+JSON.stringify(parking79));
  const terminalAgain79=await waitTap80('apTerminalOpen159');
  await send('Runtime.evaluate',{expression:"document.getElementById('apRetrieve159').scrollIntoView({block:'center'})",returnByValue:true});
  const retrieveTap79=await waitTap80('apRetrieve159');persist93({terminalAgain79,retrieveTap79});
  if(!terminalAgain79.ok||!retrieveTap79.ok||(await deliveryState())?.state!=='retrieving')throw Error('Stage93 actual retrieve touch failed '+JSON.stringify({terminalAgain79,retrieveTap79}));
  const retrieving79=await track79('retrieve','ready');persist93({retrieving79});
  report.delivery79={prepared79,terminal79,followTap79,terminalShot79,parkTap79,parking79,terminalAgain79,retrieveTap79,retrieving79};
  const hud=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(hud.data)fs.writeFileSync(out+'/motion_hud.png',Buffer.from(hud.data,'base64'));
 }
 if(report?.rows)for(const row of report.rows){if(row.image?.startsWith('data:image/png;base64,')){fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));delete row.image;}}
 const result={report,errors};fs.writeFileSync(out+'/report.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
 const motionRows=Object.fromEntries((report?.motion72||[]).map(r=>[r.name,r]));
 const p83=report?.play83,d83=p83?.drive,route83=p83?.seams?.some(r=>r.valid&&r.crossed&&r.points.some(p=>p.source==='actual_mesh'));
 if(!p83?.seat||!p83.stood||p83.rows?.length!==3||p83.rows.every(r=>r.position.join(',')===p83.rows[0].position.join(','))||!route83||!(p83.walked83?.to>75.12)||!d83||d83.initial83!==0||d83.remount83!==0||d83.held83!==null||d83.transfer83!==null||d83.afterTransfer83!==null||d83.yaw<=0||d83.pitch<=0||Math.abs(d83.stopped)>1e-9||Math.abs(d83.low)<=Math.abs(d83.high)||d83.fade[0]!==1||d83.fade.at(-1)!==0||p83.shots.some(r=>r.contextLost||!r.calls))throw Error('Stage83 seat, world crossing, camera fade or steering gate failed; inspect play83-report.json');
 const p82=report?.passages82,w82=Object.fromEntries((p82?.walks||[]).map(x=>[x.name,x.position]));
 const pass82=p82?.safe===true&&p82.ramps===2&&p82.maxChange<.005&&p82.shots?.filter(x=>x.name.startsWith('passage82_')).length===4&&p82.ride?.length>=3&&p82.ride.every(x=>x.visible&&!x.contextLost&&x.calls>0)&&p82.ride.at(-1).phase==='idle'&&p82.ride.at(-1).height>6&&p82.shots.every(x=>x.calls>0&&!x.contextLost)&&p82.probes?.filter(x=>x.name.endsWith('_open')).length===2&&p82.probes.filter(x=>x.name.endsWith('_open')).every(x=>x.support&&x.rows.every(y=>!y.blocked))&&w82.entry_out?.[0]>35.05&&w82.entry_in?.[0]<34.80&&w82.terrace_out?.[1]<-.48&&w82.terrace_in?.[1]>.22&&motionRows.motion_running_jump?.air>.35&&motionRows.motion_running_jump.speed>1;
 if(!pass82)throw Error('Stage82 passage, camera, or running-jump gate failed; inspect passages82-report.json');
 const i81=report?.home71?.interior81;
 const interiorOK81=i81?.wood>0&&i81?.fabric>0&&i81?.stone>0&&i81?.compiled>0&&i81?.comparison?.length===6&&i81.comparison.every(x=>!x.contextLost&&x.calls>0&&x.buffer[0]>=1600)&&[0,2,4].every(i=>i81.comparison[i].buffer.join(',')===i81.comparison[i+1].buffer.join(','));
 const d79=report?.delivery79,s79=report?.settings77?.before77;
 const deliveryOK79=d79?.prepared79?.near&&d79?.terminal79?.ok&&d79?.parkTap79?.ok&&d79?.terminalAgain79?.ok&&d79?.retrieveTap79?.ok&&d79?.parking79?.some(x=>x?.state==='parked'&&!x.cinematic)&&d79?.retrieving79?.some(x=>x?.state==='ready'&&!x.cinematic)&&d79?.parking79?.some(x=>x?.cinematic&&x.frames>0)&&d79?.retrieving79?.some(x=>x?.cinematic&&x.frames>0)&&[...d79.parking79,...d79.retrieving79].every(x=>x&&!x.lost&&x.camera.every(Number.isFinite)&&Math.abs(x.aspect-844/390)<.08);
 if(!interiorOK81||!(report?.camera80?.rows?.length>=2)||!report.camera80.rows.every(x=>!x.inside&&x.actual<x.wanted-.2)||!(report.camera80.residence80?.length>=2)||!report.camera80.residence80.every(x=>!x.inside&&x.actual<x.wanted-.2)||!(report.camera80.highTarget>report.camera80.standardTarget)||!(report.high80?.ratio>=1.9)||!deliveryOK79||!s79?.panelRect||s79.panelRect.top<s79.toolbarRect.bottom-1||Math.abs(s79.panelRect.left-s79.toolbarRect.left)>3||report?.settings77?.before77?.quickPosition!=='static'||Math.abs((report.settings77.before77.quickTop-report.settings77.afterScroll77.quickTop)-(report.settings77.afterScroll77.scroll-report.settings77.before77.scroll))>3||Math.abs(report.settings77.before77.closeTop-report.settings77.afterScroll77.closeTop)>2||!report?.settings77?.before77?.modal||!report?.settings77?.check77?.ok||report.settings77.afterCheck77.checked===report.settings77.before77.checked||report.settings77.restored77.checked!==report.settings77.before77.checked||!(report.settings77.afterScroll77.scroll>report.settings77.before77.scroll+25)||report?.settings76?.start76!==false||!report?.settings76?.open76?.ok||!report?.settings76?.opened76||!report?.settings76?.close76?.ok||!report?.settings76?.closed76||!report?.settings76?.reopen76?.ok||!report?.settings76?.reopened76||!report?.ui75?.settingsClose||!report?.ui75?.quality||report?.ui75?.liftCount!==4||report?.ui75?.liftOverlap||!report?.ui75?.liftHits?.every(Boolean)||!(report?.ui75?.frontDistance>1)||!(report?.ui75?.armTriangles>0)||!(motionRows.motion_running_jump?.air>.08&&motionRows.motion_running_jump?.speed>1&&motionRows.motion_running_crouch?.stance==='crouch'&&motionRows.motion_running_crouch?.speed>.3)||!(report?.icons72?.length===3&&report.icons72.every(i=>i.svg&&i.label))||!(motionRows.motion_walk_1?.kind==='walk'&&motionRows.motion_run_1?.kind==='run'&&motionRows.motion_run_1.speed>motionRows.motion_walk_1.speed&&motionRows.motion_stop?.speed<.15&&motionRows.motion_jump_2?.air>.08&&motionRows.motion_land?.jump<0&&motionRows.motion_crouch?.stance==='crouch'&&motionRows.motion_prone?.stance==='prone'&&motionRows.motion_crouch.height<motionRows.motion_idle.height&&motionRows.motion_prone.height<motionRows.motion_crouch.height&&motionRows.motion_recover?.stance==='stand'&&motionRows.motion_crouch_walk?.stance==='crouch'&&motionRows.motion_crouch_walk.speed>.3&&motionRows.motion_crawl_1?.stance==='prone'&&motionRows.motion_crawl_1.speed>.15&&motionRows.motion_crawl_2?.speed>.15&&motionRows.motion_crawl_stop?.speed<.15&&motionRows.motion_crawl_1.height<1.05&&motionRows.motion_crawl_2.height<1.05)||report.motion72.some(r=>!Number.isFinite(r.foot)||r.error>.002)||!report?.home71?.reticle||!report?.home71?.glass||!(report?.home71?.finish?.walls>0)||!(report?.home71?.finish?.stairs>0)||!report?.home71?.liftFloor||Object.values(report.home71.liftFloor).some(v=>v!==true)||!report?.residence?.some(r=>r.name==='study_2f')||!report?.residence?.some(r=>r.name==='bedroom_2f')||!report?.residence?.some(r=>r.name==='glass_door_1f')||!report?.drive69?.rates||Object.values(report.drive69.rates).some(r=>Math.abs(r.reverse+18)>.01||r.stopped!==0)||!(report.drive69.lowSpeedYaw>report.drive69.highSpeedYaw)||report.drive69.neutral!==0||!(report?.houseBatch?.originals>report?.houseBatch?.batches)||!report?.daySky||!report?.residence?.every(r=>r.cityLOD?.cameraOnly===true&&r.cityLOD?.overlap===0)||!report?.leafVertexAttributes||!report?.residence?.some(r=>r.name==='window_1f')||!report?.residence?.some(r=>r.name==='window_2f')||!(report?.forestDensity?.after>=820&&report?.forestDensity?.after<=900&&report?.forestDensity?.farMountainAdded>0)||!(report?.valley70?.vertices>0&&report?.valley70?.edgeMaxAfter<.01&&report?.valley70?.clippedTiles>0)||!report?.rows?.some(r=>r.name==='valley_join')||!report?.rows?.some(r=>r.name==='far_mountain')||report?.leafTriangles!==372||!report?.rows?.length||!report.rows.some(r=>r.name.startsWith('forest')&&r.grassTufts>0)||report.rows.some(x=>x.contextLost||!x.calls)||errors.some(e=>/Shader Error|WebGLProgram.*error/i.test(e)))throw Error('Real scene verification incomplete or WebGL lost');
}finally{ws?.close();chrome.kill();server.kill();}
