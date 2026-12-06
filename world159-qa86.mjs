// Actual game smoke probe using Chromium CDP, not a mock renderer.
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const port=9222, out='residence-qa86';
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
 await send('Emulation.setDeviceMetricsOverride',{width:1000,height:650,deviceScaleFactor:1,mobile:false});
 await send('Emulation.setTouchEmulationEnabled',{enabled:false,maxTouchPoints:1});
 await send('Page.navigate',{url:'http://127.0.0.1:8765/world159-preview.html?verify72=1&verify86=1&verify79=1'});

 let report=null;
 for(let i=0;i<180;i++){
 const r=await send('Runtime.evaluate',{expression:'window.world159Seam86?.()',returnByValue:true,awaitPromise:true});
 if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
 if(r.result?.value){report=r.result.value;break;}
 if(i%10===0){const p=await send('Runtime.evaluate',{expression:'JSON.stringify(window.boot47?.state)',returnByValue:true}); console.log('boot',i,p.result?.value,errors.slice(-2));}await sleep(1200);
 }
 if(!report)throw Error('Game not ready: '+JSON.stringify(errors));
 for(const row of report.shots){if(row.image?.startsWith('data:image/png;base64,'))fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));delete row.image;}
 fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));console.log(JSON.stringify({report,errors}));
 const l90=await send('Runtime.evaluate',{expression:'window.world159Lift90?.()',returnByValue:true});
 if(l90.exceptionDetails)throw Error(l90.exceptionDetails.exception?.description||l90.exceptionDetails.text);
 const lift90=l90.result?.value;
 if(!lift90)throw Error('Stage90 live world lift probe unavailable');
 for(const row of lift90.rows){if(row.image?.startsWith('data:image/png;base64,'))fs.writeFileSync(out+'/'+row.name+'.png',Buffer.from(row.image.split(',')[1],'base64'));delete row.image;}
 report.lift90=lift90;fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));console.log('Stage90 SAME WORLD LIFT',JSON.stringify(lift90));
 if(!lift90.worldGarage||!lift90.worldLink||!lift90.houseParent||!lift90.rigParent||lift90.rows.length!==5||lift90.rows.some(r=>!r.main||!r.background||r.contextLost||!r.calls)||lift90.rows.slice(0,4).some((r,i,a)=>i>0&&r.rig[1]<=a[i-1].rig[1])||lift90.rows[3].kind!=='exterior-exit'||lift90.rows[3].phase!=='outside'||lift90.rows[4].kind!=='vehicle-link')throw Error('Stage90 actual common-scene ascent gate failed: '+JSON.stringify(lift90));
 if(lift90.rows.some(r=>r.radius>3.35||!r.carScreen?.every(Number.isFinite)||Math.abs(r.carScreen[0])>.06||Math.abs(r.carScreen[1])>.06))throw Error("Stage91 shaft camera or projected car failed "+JSON.stringify(lift90));
 if(!(lift90.aperture92?.cutTriangles>0)||lift90.rows.some(r=>!r.occlusion92?.valid||r.occlusion92.blocked||r.occlusion92.land!==null||!Number.isFinite(r.occlusion92.edgeLand)))throw Error('Stage92 terrain still occludes the actual vehicle or aperture edge missing: '+JSON.stringify(lift90));
 console.log('Stage92 physical terrain aperture, clear camera rays',JSON.stringify(lift90.aperture92));
 const q=async(mode)=>{const e=await send('Runtime.evaluate',{expression:'window.world159Input86('+JSON.stringify(mode)+')',returnByValue:true});if(e.exceptionDetails)throw Error(e.exceptionDetails.exception?.description||e.exceptionDetails.text);return e.result.value;};
 const nextFrame=async(previous)=>{const finish=Date.now()+45000;let v;
  do{await sleep(250);v=await q(null);if(v.frame!==previous.frame)return v;}while(Date.now()<finish);
  throw Error('Live render did not advance after input');
 };
 // Real CDP drag in parked-car follow and a controlled ascent slice. Only
 // lift age is held for screenshot/input latency; renderer and real input tick.
 // The independent verify94 startup/departure test never uses this fixture.
 const locked91=[];
 for(const mode of ['garageVehicle91','liftControl91']){
  const seed=await q(mode),a=await nextFrame(seed),x=Math.round(a.width*.65),y=Math.round(a.height*.45);
  const snap=async(name)=>{const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(!shot.data)throw Error('Missing Stage91 actual screenshot');fs.writeFileSync(out+'/'+name+'.png',Buffer.from(shot.data,'base64'));};
  await snap(mode+'_before');
  await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
  await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:x+65,y:y+45,button:'left',buttons:1});
  await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:x+65,y:y+45,button:'left',buttons:0,clickCount:1});
  const b=await nextFrame(await q(null));await snap(mode+'_after');
  const direction=Math.hypot(...b.cameraDir91.map((v,i)=>v-a.cameraDir91[i]));
  const heading=Math.abs(Math.atan2(Math.sin(b.heading-a.heading),Math.cos(b.heading-a.heading)));
  locked91.push({mode,a,b,direction,heading});report.locked91=locked91;fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));
  if((mode==='liftControl91'&&(!a.hold98||!b.hold98||a.phase91!=='ascending'||b.age98!==a.age98||Math.abs(a.rig91[1]-b.rig91[1])>.0001||!a.shaft92?.valid||a.shaft92.blocked||!b.shaft92?.valid||b.shaft92.blocked))||b.frame<=a.frame||a.target!=='CANVAS'||b.phase91!==a.phase91||!(b.pitch>a.pitch+.06)||!(direction>.06)||heading>.025)throw Error('Stage91 locked transport real drag gate failed '+JSON.stringify({mode,a,b,direction,heading}));
  if(mode==='liftControl91'){
   const released=await q('releaseLift98');
   const resumed=await nextFrame(released);
   locked91.at(-1).release98={released,resumed};
   fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));
   if(released.hold98||resumed.hold98||resumed.frame<=released.frame||resumed.phase91!=='ascending'||!(resumed.age98>released.age98)||!(resumed.rig91[1]>released.rig91[1]))throw Error('Stage98 ascent failed to resume after real drag '+JSON.stringify({released,resumed}));
  }
 }
 console.log('Stage91 real transport drag',JSON.stringify(locked91));
 // Independent B1 terminal check before slower city/house regressions.
 // The actor is seeded on the supported aisle; every button uses CDP input.
 await q('garage');
 const terminalState93=async(prepare=false)=>{const r=await send('Runtime.evaluate',{expression:'window.world159Delivery79?.('+prepare+')',returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value;};
 const terminalSeed93=await terminalState93(true);
 await nextFrame(await q(null));
 const terminalBefore93=await terminalState93();
 const report93={seed:terminalSeed93,before:terminalBefore93};
 const save93=async(name)=>{const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(!shot.data)throw Error('No Stage93 actual capture '+name);fs.writeFileSync(out+'/'+name+'.png',Buffer.from(shot.data,'base64'));};
 await save93('terminal93_approach');
 const gate93=()=>{report.terminal93=report93;fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));};
 gate93();
 if(!terminalBefore93?.supported93||terminalBefore93.floor93!==0||terminalBefore93.house93||!terminalBefore93.near||terminalBefore93.ui93.hidden||terminalBefore93.render93!=='garage-walk'||!terminalBefore93.main93)throw Error('Stage93 physical aisle or live HUD failed '+JSON.stringify(report93));
 const key93={key:'f',code:'KeyF',windowsVirtualKeyCode:70,nativeVirtualKeyCode:70};
 await send('Input.dispatchKeyEvent',{type:'keyDown',...key93});await send('Input.dispatchKeyEvent',{type:'keyUp',...key93});
 await nextFrame(await q(null));report93.keyboard=await terminalState93();await save93('terminal93_keyboard');gate93();
 if(!report93.keyboard?.terminal)throw Error('Stage93 real F failed '+JSON.stringify(report93));
 await send('Input.dispatchKeyEvent',{type:'keyDown',...key93});await send('Input.dispatchKeyEvent',{type:'keyUp',...key93});
 await nextFrame(await q(null));report93.closed=await terminalState93();gate93();
 if(report93.closed?.terminal)throw Error('Stage93 real F failed to close');
 await send('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:2,mobile:true});
 await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:2});
 await nextFrame(await q(null));
 const touch93=async(id)=>{const r=await send('Runtime.evaluate',{expression:"(()=>{const e=document.getElementById("+JSON.stringify(id)+"),b=e.getBoundingClientRect(),x=b.left+b.width/2,y=b.top+b.height/2,t=document.elementFromPoint(x,y);return {x,y,w:b.width,h:b.height,hit:t===e||e.contains(t),target:t?.id||t?.tagName}})()",returnByValue:true});
 const v=r.result.value;if(!v.hit||!v.w||!v.h)return {...v,ok:false};
 await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x:v.x,y:v.y}]});await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});return {...v,ok:true};};
 report93.tap=await touch93('apTerminalOpen159');await nextFrame(await q(null));report93.touched=await terminalState93();await save93('terminal93_touch');gate93();
 if(!report93.tap.ok||!report93.touched?.terminal)throw Error('Stage93 real touch failed '+JSON.stringify(report93));
 report93.closeTap=await touch93('apTerminalClose159');await nextFrame(await q(null));report93.afterClose=await terminalState93();gate93();
 if(!report93.closeTap.ok||report93.afterClose?.terminal)throw Error('Stage93 real close touch failed '+JSON.stringify(report93));
 await send('Emulation.setTouchEmulationEnabled',{enabled:false,maxTouchPoints:1});
 await send('Emulation.setDeviceMetricsOverride',{width:1000,height:650,deviceScaleFactor:1,mobile:false});
 console.log('Stage93 real keyboard + touch terminal',JSON.stringify(report93));

 const input=[];
 for(const mode of ['outside','house','garage','car','outsideEye','houseEye']){
  const current=await q(mode);await sleep(600);const first=await nextFrame(current),x=Math.round(first.width*.65),y=Math.round(first.height*.45);
  await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
  await send('Input.dispatchMouseEvent',{type:'mouseMoved',x,y:y+60,button:'left',buttons:1});
  await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y:y+60,button:'left',buttons:0,clickCount:1});await sleep(400);
  const down=await nextFrame(await q(null));await sleep(900);const held=await nextFrame(down);
  await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
  await send('Input.dispatchMouseEvent',{type:'mouseMoved',x,y:y-60,button:'left',buttons:1});
  await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y:y-60,button:'left',buttons:0,clickCount:1});await sleep(400);
  const up=await nextFrame(await q(null));
  if(['outside','house','car','outsideEye','houseEye'].includes(mode)){const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(shot.data)fs.writeFileSync(out+'/view_'+mode+'.png',Buffer.from(shot.data,'base64'));}
  let zoom=null;if(mode!=='car'){await send('Input.dispatchMouseEvent',{type:'mouseWheel',x,y,deltaX:0,deltaY:100});await sleep(300);zoom=await q(null);}
  input.push({mode,first,down,held,up,zoom});console.log('LIVE CAMERA',mode,JSON.stringify({first,down,held,up,zoom}));
 }
 const car= input.find(t=>t.mode==='car');
 if(!car||[car.first,car.down,car.up].some(v=>!Number.isFinite(v.carScreenX)||Math.abs(v.carScreenX)>.055))throw Error('Stage87 car not centered on steering axis: '+JSON.stringify(car));
 const carStart=await q('car');const aligned=await nextFrame(carStart),cx=Math.round(aligned.width*.65),cy=Math.round(aligned.height*.45);
 await send('Input.dispatchMouseEvent',{type:'mousePressed',x:cx,y:cy,button:'left',buttons:1,clickCount:1});
 await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:cx+55,y:cy,button:'left',buttons:1});
 await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:cx+55,y:cy,button:'left',buttons:0,clickCount:1});const carTurn=await nextFrame(await q(null));
 const headingDelta=Math.atan2(Math.sin(carTurn.heading-aligned.heading),Math.cos(carTurn.heading-aligned.heading));
 if(Math.abs(headingDelta)<.15||!Number.isFinite(carTurn.carScreenX)||Math.abs(carTurn.carScreenX)>.055)throw Error('Stage87 direct car turn lost center: '+JSON.stringify({aligned,carTurn,headingDelta}));
 report.carCenter87={aligned,carTurn,headingDelta};const carShot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(carShot.data)fs.writeFileSync(out+'/car_center87.png',Buffer.from(carShot.data,'base64'));
 const touch=[];
 await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:2});
 for(const mode of ['outside','house']){
  await q(mode);await sleep(500);const start=await q(null),x=Math.round(start.width*.65),y=Math.round(start.height*.45);
  await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});
  await send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x,y:y+70}]});
  await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});await sleep(400);
  const down=await q(null);touch.push({mode,start,down});
 }
 await send('Emulation.setTouchEmulationEnabled',{enabled:false,maxTouchPoints:1});
 report.touch=touch;console.log('REAL TOUCH',JSON.stringify(touch));
 if(touch.some(t=>!(t.down.pitch>t.start.pitch+.1)))throw Error('Stage86 shared touch direction gate failed');
 report.input=input;fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));console.log('REAL POINTER',JSON.stringify(input));
 if(input.some(t=>!(t.down.pitch>t.first.pitch+.1)||Math.abs(t.held.pitch-t.down.pitch)>.05||!(t.up.pitch<t.down.pitch-.1)))throw Error('Stage86 real pointer direction/persistence gate failed');
 if(input.some(t=>t.first.target!=='CANVAS'||(t.mode!=='car'&&!(t.zoom.zoom>t.up.zoom+.2))))throw Error('Stage86 shared canvas and pedestrian zoom gate failed');
 if(input.filter(t=>['outside','car','outsideEye'].includes(t.mode)).some(t=>t.first.legacyLift||t.first.homeGuide))throw Error('Stale house or basement HUD in outside world');
 if(input.filter(t=>['outside','car','outsideEye'].includes(t.mode)).some(t=>t.first.wet||t.first.swimming||t.first.marine||t.down.wet||t.down.swimming||t.down.marine))throw Error('Dry land QA moved onto water');
 if(input.some(t=>!(t.down.renderPitch<t.first.renderPitch-.15)||!(t.up.renderPitch>t.down.renderPitch+.15)))throw Error('Stage86 actual rendered direction gate failed');
 // Visit the real city road, then verify the same world tick advances
 // the actual remote garage, passenger lift and home device state.
 const outside88=await q('outside');await nextFrame(outside88);
 const r88=await send('Runtime.evaluate',{expression:'window.world159Background88?.()',returnByValue:true});
 if(r88.exceptionDetails)throw Error(r88.exceptionDetails.exception?.description||r88.exceptionDetails.text);
 const result88=r88.result?.value;
 if(!result88||!result88.outside||!result88.parked||!result88.retrieved||!result88.liftMoved||!result88.houseDeviceMoved||!result88.actorUnchanged)throw Error('Stage88 background state gate failed: '+JSON.stringify(result88));
 report.background88=result88;console.log('Stage88 real outdoor world background',JSON.stringify(result88));
 fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));
 // Real keyboard events, with a single initial placement and no teleport on return.
 const liveStart=await q('entryLive');await nextFrame(liveStart);
 const liveLeg=async(name,predicate)=>{
  const key={key:'w',code:'KeyW',windowsVirtualKeyCode:87,nativeVirtualKeyCode:87};
  const start=await q(null),history=[{frame:start.frame,foot:start.localFoot}];
  await send('Input.dispatchKeyEvent',{type:'keyDown',...key});
  let v=start,lastLog=start.frame;
  try{
   // SwiftShader can take seconds per rendered frame. Budget actual simulation
   // frames, not just elapsed time, while retaining a bounded CI watchdog.
   const deadline=Date.now()+15*60*1000,frameBudget=180;
   do{
    await sleep(350);v=await q(null);
    if(v.frame>=lastLog+10){history.push({frame:v.frame,foot:v.localFoot});lastLog=v.frame;console.log('Stage87 live keyboard progress',name,JSON.stringify(history.at(-1)));}
    if(v.localFoot&&predicate(v.localFoot))break;
   }while(Date.now()<deadline&&v.frame-start.frame<frameBudget);
   if(!v?.localFoot||!predicate(v.localFoot))throw Error('Stage87 live keyboard '+name+' failed: '+JSON.stringify({start,v,history,frames:v.frame-start.frame}));
  }finally{
   await send('Input.dispatchKeyEvent',{type:'keyUp',...key});
   fs.writeFileSync(out+'/live_'+name+'87.json',JSON.stringify({start,end:v,history},null,2));
  }
  const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(shot.data)fs.writeFileSync(out+'/live_'+name+'87.png',Buffer.from(shot.data,'base64'));
  return v;
 };
 const liveIn=await liveLeg('entry_in',p=>p[0]<34.65);
 await q('entryReverse');
 const liveOut=await liveLeg('entry_out',p=>p[0]>35.05);
 report.liveContinuous87={start:liveStart,inward:liveIn,returned:liveOut};
 fs.writeFileSync(out+'/report.json',JSON.stringify({report,errors},null,2));
 console.log('Stage87 live keyboard round trip',JSON.stringify(report.liveContinuous87));
 const continuous=Object.fromEntries(report.continuous87.map(r=>[r.name,r]));
 const entry=continuous.entry,terrace=continuous.terrace;
 if(!entry||!terrace||!(entry.inward[0]<34.8&&entry.returned[0]>35.05&&terrace.inward[1]>.22&&terrace.returned[1]<-.48))throw Error('Stage87 uninterrupted door round trip failed: '+JSON.stringify(report.continuous87));
 const local=report.garageCar87,remote=report.remoteCar87;
 if(!local?.garageAttached||!local.rigInWorld||local.garageParent||!local.sameParent||local.phase!=='basement'||!remote||remote.phase!=='outside'||!remote.garageAttached||!remote.rigInWorld||remote.garageParent||!remote.sameWorldPosition||!remote.sameParent||!remote.avatarParent||!(remote.distanceFromGarage>10))throw Error('Stage87 actual vehicle location gate failed: '+JSON.stringify({local,remote}));
 console.log('Stage87 uninterrupted movement and vehicle location',JSON.stringify({continuous,local,remote}));
 const rows=Object.fromEntries(report.rows.map(r=>[r.name,r.point]));
 if(!report.fromOutside||!report.opened||!report.glassNearby||!report.glassOpened||!(rows.entry_from_world86[0]<34.8)||!(rows.entry_to_world86[0]>35.05)||!(rows.terrace_from_world86[1]>.22)||!(rows.terrace_to_world86[1]<-.48)||!(report.garageDistance>1)||!(report.runSpeed>1)||report.shots.some(r=>!r.calls||r.contextLost))throw Error('Stage86 seamless movement gate failed');
}finally{ws?.close();chrome.kill();server.kill();}

