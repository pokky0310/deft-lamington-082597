// Actual game smoke probe using Chromium CDP, not a mock renderer.
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const quick=process.argv.includes('--entrance-only'),port=9222,out=quick?'residence-qa101-early':'residence-qa99';
fs.mkdirSync(out,{recursive:true});
const chrome=spawn(process.env.CHROME_BIN||'google-chrome',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port='+port,'--user-data-dir=/tmp/world159-qa101-'+(quick?'early':'full'),'--window-size=1000,650','about:blank'],{stdio:'ignore'});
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
 await send('Page.navigate',{url:'http://127.0.0.1:8765/world159-preview.html?verify99=1&verify86=1&verify100=1&verify101=1'});


 const report={rows:[],controls:[],ride:[],route:[],entrance:[],walkRoute:[],houseCollision:null,errors};
 const save=()=>fs.writeFileSync(out+'/report.json',JSON.stringify(report,null,2));
 const run=async(expression)=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result?.value;};
 const q=mode=>run('window.world159Input86?.('+JSON.stringify(mode)+')');
 const lift=()=>run('window.world159LiftState99?.()');
 async function until(label,reader,predicate,ms=180000){const end=Date.now()+ms;let v,n=0;do{v=await reader();if(v?.lost)throw Error('WebGL lost '+label);if(v&&predicate(v))return v;if(n++%15===0){console.log('Stage99 wait',label,JSON.stringify(v));}await sleep(350);}while(Date.now()<end);throw Error('Stage99 '+label+' timeout '+JSON.stringify(v));}
 await until('boot',lift,v=>v.main&&v.background&&v.visible,300000);
 async function survey(name){
  const v=await run('window.world159Survey99('+JSON.stringify(name)+')');
  if(!v?.image?.startsWith('data:image/png;base64,'))throw Error('Missing actual capture '+name);
  fs.writeFileSync(out+'/'+name.replace(':','_')+'.png',Buffer.from(v.image.split(',')[1],'base64'));delete v.image;
  report.rows.push(v);save();console.log('Stage99 physical survey',JSON.stringify(v));
  if(!v.main||!v.background||v.lost||!v.calls||!v.floor)throw Error('Unsupported or disconnected survey '+JSON.stringify(v));
  return v;
 }
 // Publish entrance screenshots promptly, independently from the long regressions.
 async function entrance(floor,name){
  await survey(name);
  const v=await run('window.world159Entrance101('+floor+')');report.entrance.push(v);save();
  if(!v?.main||!v.header.belongs||!v.left.belongs||!v.right.belongs)throw Error('Stage101 physical elevator entrance obstructed '+JSON.stringify(v));
 }
 if(quick){
  await survey('terminal:forward');await survey('galleryRear:forward');
  await entrance(0,'liftApproach:forward');
 }else{
 // Sample the real transport on the live world renderer at many points.
 for(const age of [0,.7,2,4,6,8,10,12,14,16,17.3,17.95]){
  const v=await run('window.world159Route100('+age+')');
  if(!v?.image?.startsWith('data:image/png;base64,'))throw Error('Stage100 missing route capture '+age);
  fs.writeFileSync(out+'/route_'+String(age).padStart(5,'0')+'.png',Buffer.from(v.image.split(',')[1],'base64'));delete v.image;
  report.route.push(v);save();console.log('Stage100 live world route',JSON.stringify(v));
 }
 report.houseCollision=await run('window.world159HouseCollision100()');save();
 if(!report.houseCollision||report.houseCollision.count<5||report.houseCollision.miss.length)throw Error('Stage100 physical house walls '+JSON.stringify(report.houseCollision));
 if(report.route.some(v=>!v.main||!v.background||v.contextLost||!v.calls||!v.group||!v.permanent||v.hidden.length||v.shell<20||Math.abs(v.carScreen[0])>.015))throw Error('Stage100 route obscured or disconnected '+JSON.stringify(report.route));
 if(Math.hypot(...report.route[0].local)>1e-5||Math.abs(report.route.at(-1).local[2]-67.96)>.15)throw Error('Stage100 route endpoints mismatch');
 // Four directions in the actual start room, aisle, and rear landing; all
 // stops have real camera, actual geometry and original collision support.
 for(const name of ['terminal:forward','terminal:back','terminal:left','terminal:right','front:back','front:left','galleryNear:forward','galleryMid:forward','galleryMid:left','galleryMid:right','galleryMid:back','galleryRear:forward','liftApproach:forward','liftApproach:back','b2:forward','b2:back','b3:forward','b3:back','houseLanding:back']){
  await survey(name);
 }
 // Roof/side enclosure and clear elevator corridor are physical ray gates,
 // not a screen-color heuristic. The complete capture set remains on failure.
 const boot=report.rows.find(r=>r.name==='terminal:forward'),front=report.rows.find(r=>r.name==='front:back'),rear=report.rows.find(r=>r.name==='galleryRear:forward'),door=report.rows.find(r=>r.name==='liftApproach:forward');
 if([boot,front].some(r=>!r.above||r.above.owner!=='garage'||!r.left||r.left.owner!=='garage'||!r.right||r.right.owner!=='garage'||!r.back||r.back.owner!=='garage'))throw Error('Stage99 enclosure open or occluded '+JSON.stringify({boot,front}));
 if(!rear.ahead||rear.ahead.owner!=='garage'||rear.ahead.distance<7||!door.ahead||door.ahead.owner!=='garage'||door.ahead.distance<.8)throw Error('Stage99 elevator corridor blocked '+JSON.stringify({rear,door}));
 // Actual real desktop drag and touch drag, right and left, plus inversion.
 const signed=(a,b)=>{const x=a.cameraDir91[0],z=a.cameraDir91[2],n=Math.hypot(x,z);return (-z*b.cameraDir91[0]+x*b.cameraDir91[2])/n;};
 const dYaw=(a,b)=>Math.atan2(Math.sin(b.yaw-a.yaw),Math.cos(b.yaw-a.yaw));
 const capture=async(name)=>{const r=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(!r.data)throw Error('No CDP capture '+name);fs.writeFileSync(out+'/'+name+'.png',Buffer.from(r.data,'base64'));};
 const next=previous=>until('new rendered frame',()=>q(null),v=>v.frame>previous.frame,90000);
 async function drag(mode,touch,dx,invert){
  // The checkbox is the user's real existing preference. Do not modify
  // the game input handler in test code.
  await run('document.getElementById("cameraX83").checked='+invert);
  const seed=await q(mode),a=await next(seed),x=Math.round(a.width*.65),y=Math.round(a.height*.45);
  if(touch){await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y}]});await send('Input.dispatchTouchEvent',{type:'touchMove',touchPoints:[{x:x+dx,y}]});await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});}
  else{await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:x+dx,y,button:'left',buttons:1});await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:x+dx,y,button:'left',buttons:0,clickCount:1});}
  const b=await next(await q(null)),sign=Math.sign(dx)*(invert?-1:1),dir=signed(a,b),yaw=dYaw(a,b);
  report.controls.push({mode,touch,dx,invert,a,b,dir,yaw});save();await capture('look_'+mode+'_'+(touch?'touch':'mouse')+'_'+dx+'_'+invert);
  if(a.target!=='CANVAS'||!(dir*sign>.04)||!(-yaw*sign>.08))throw Error('Stage99 actual horizontal direction mismatch '+JSON.stringify(report.controls.at(-1)));
 }
 for(const mode of ['garage','house','outside','car']){await drag(mode,false,65,false);await drag(mode,false,-65,false);}
 await drag('garage',false,65,true);
 await send('Emulation.setDeviceMetricsOverride',{width:844,height:390,deviceScaleFactor:2,mobile:true});await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:2});
 await drag('garage',true,75,false);await drag('garage',true,-75,false);await drag('garage',true,75,true);
 await run('document.getElementById("cameraX83").checked=false');
 await send('Emulation.setTouchEmulationEnabled',{enabled:false,maxTouchPoints:1});await send('Emulation.setDeviceMetricsOverride',{width:1000,height:650,deviceScaleFactor:1,mobile:false});
 // Enter from a supported aisle position with the actual W key, not an
 // inPassenger setter. Select 1F using the real cabin UI and observe travel.
 await q('garage');await entrance(0,'liftApproach:forward');
 // Start at the actual initial B1 terminal position and navigate continuously.
 // No survey, teleport, camera reseed or pose setter is used after this point.
 await survey('terminal:forward');
 const key={key:'w',code:'KeyW',windowsVirtualKeyCode:87,nativeVirtualKeyCode:87};
 const lateral=(positive)=>({key:positive?'a':'d',code:positive?'KeyA':'KeyD',windowsVirtualKeyCode:positive?65:68,nativeVirtualKeyCode:positive?65:68});
 async function hold(k,label,predicate,ms=180000){await send('Input.dispatchKeyEvent',{type:'keyDown',...k});try{return await until(label,lift,predicate,ms);}finally{await send('Input.dispatchKeyEvent',{type:'keyUp',...k});}}
 const sampleWalk=async(label,v)=>{if(!v?.main||!v.visible||v.lost||!v.background)throw Error('Stage102 pedestrian disconnected '+JSON.stringify(v));report.walkRoute.push({label,...v});save();await capture('walkroute_'+label);};
 let centered=await lift();await sampleWalk('01_terminal',centered);
 for(let n=0;n<8&&Math.abs(centered.foot[0])>.32;n++){
  const positive=centered.foot[0]<0;
  centered=await hold(lateral(positive),'center aisle',v=>positive?v.foot[0]>=-.20:v.foot[0]<=.20);
  centered=await until('release lateral',lift,v=>v.frame>centered.frame,90000);
 }
 if(Math.abs(centered.foot[0])>.32)throw Error('Stage102 could not reach entrance centerline '+JSON.stringify(centered));
 await sampleWalk('02_centerline',centered);
 const shift={key:'Shift',code:'ShiftLeft',windowsVirtualKeyCode:16,nativeVirtualKeyCode:16};
 await send('Input.dispatchKeyEvent',{type:'keyDown',...shift});await send('Input.dispatchKeyEvent',{type:'keyDown',...key});
 try{
  for(const z of [12,24,36,45]){
   const v=await until('walk full B1 aisle '+z,lift,v=>v.foot[2]>=z,420000);
   if(Math.abs(v.foot[0])>.42||v.inCabin)throw Error('Stage102 route drift '+JSON.stringify(v));
   await sampleWalk('at_'+z,v);
  }
 }finally{await send('Input.dispatchKeyEvent',{type:'keyUp',...key});await send('Input.dispatchKeyEvent',{type:'keyUp',...shift});}

 await send('Input.dispatchKeyEvent',{type:'keyDown',...key});
 let entered;try{entered=await until('walk inside elevator',lift,v=>v.inCabin&&v.foot[2]>=50.8&&v.foot[2]<53.4&&v.button?.hit&&!v.button.hidden,420000);}
 finally{await send('Input.dispatchKeyEvent',{type:'keyUp',...key});}
 report.ride.push({label:'entered',...entered});save();await capture('elevator_entered');
 const before=await lift(),{x,y}=before.button;await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',buttons:0,clickCount:1});
 const moving=await until('elevator physically moving',lift,v=>v.inCabin&&v.y>.3&&v.y<5.9&&v.visible&&v.main,300000);report.ride.push({label:'moving',...moving});save();await capture('elevator_moving');
 const arrived=await until('1F doors open',lift,v=>v.inCabin&&Math.abs(v.y-6.106)<.04&&v.phase==='idle'&&v.door>.97&&v.visible&&v.main,300000);report.ride.push({label:'arrived',...arrived});save();await capture('elevator_1F');
 if(!(arrived.foot[1]>entered.foot[1]+5.9)||arrived.camera[1]<moving.camera[1])throw Error('Stage99 passenger or camera did not travel continuously');
 const exited=await hold(key,'walk through 1F rear door',v=>!v.inCabin&&v.foot[2]>54.28&&v.foot[2]<56.0&&Math.abs(v.foot[1]-6.106)<.35,420000);
 await sampleWalk('07_house_exit',exited);

 console.log('Stage99 physical room, signed pointer/touch and actual elevator PASS');save();
 }
}finally{ws?.close();chrome.kill();server.kill();}
