// Actual game smoke probe using Chromium CDP, not a mock renderer.
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const port=9222, out='residence-qa94';
fs.mkdirSync(out,{recursive:true});
const chrome=spawn(process.env.CHROME_BIN||'google-chrome',['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port='+port,'--user-data-dir=/tmp/world159-qa94','--window-size=1000,650','about:blank'],{stdio:'ignore'});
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
 await send('Page.navigate',{url:'http://127.0.0.1:8765/world159-preview.html?verify94=1'});


 const rows=[],checks={};let latest=null;
 const save=()=>fs.writeFileSync(out+'/report.json',JSON.stringify({checks,rows,latest,errors},null,2));
 const read=async()=>{const r=await send('Runtime.evaluate',{expression:'window.world159Flow94?.()',returnByValue:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);latest=r.result?.value;return latest;};
 async function until(label,predicate,ms){
  const end=Date.now()+ms;let v,i=0;
  do{v=await read();if(v?.lost)throw Error('Stage94 lost WebGL during '+label);if(v&&predicate(v)){checks[label]=v;save();return v;}if(i++%20===0){console.log('Stage94 wait',label,JSON.stringify(v));save();}await sleep(350);}while(Date.now()<end);
  save();throw Error('Stage94 '+label+' timed out: '+JSON.stringify(v));
 }
 const snap=async(name)=>{const v=await read();if(!v?.main||!v.background||v.lost||!v.calls)throw Error('Stage94 not a live common-world frame '+name+' '+JSON.stringify(v));const shot=await send('Page.captureScreenshot',{format:'png',fromSurface:true});if(!shot.data)throw Error('Missing actual frame '+name);fs.writeFileSync(out+'/'+name+'.png',Buffer.from(shot.data,'base64'));rows.push({name,...v});save();};
 const key=(letter)=>({key:letter.toLowerCase(),code:'Key'+letter,windowsVirtualKeyCode:letter.charCodeAt(0),nativeVirtualKeyCode:letter.charCodeAt(0)});
 async function keyTap(letter){await send('Input.dispatchKeyEvent',{type:'keyDown',...key(letter)});await send('Input.dispatchKeyEvent',{type:'keyUp',...key(letter)});}
 async function click(v){if(!v?.hit||v.hidden||!v.w||!v.h)throw Error('Actual control not hittable '+JSON.stringify(v));const {x,y}=v;await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',buttons:0,clickCount:1});}
 // No QA spawn or mode setter: initial location is the real boot sequence.
 const boot=await until('boot_B1',v=>v.phase==='basement'&&v.player==='walk'&&v.near&&v.terminalButton.hit&&!v.terminalButton.hidden&&v.render==='garage-walk'&&v.main,300000);
 if(Math.abs(boot.local[0]-2.8)>.3||Math.abs(boot.local[2]-4.95)>.3)throw Error('Original spawn moved '+JSON.stringify(boot));
 await snap('01_boot_B1');
 await keyTap('F');await until('terminal_open',v=>v.terminal,60000);await snap('02_terminal_open');
 await keyTap('F');await until('terminal_closed',v=>!v.terminal,60000);
 // Walk backwards from the console toward the handoff deck, using genuine input.
 await send('Input.dispatchKeyEvent',{type:'keyDown',...key('S')});
 try{await until('walk_to_car',v=>v.player==='walk'&&v.distance<2.98&&!v.ride.hidden&&v.ride.hit,600000);}
 finally{await send('Input.dispatchKeyEvent',{type:'keyUp',...key('S')});}
 await snap('03_walk_to_car');
 const near=await read();await click(near.ride);
 await until('ride',v=>v.player==='car'&&!v.exit.hidden&&v.exit.hit,90000);await snap('04_ride');
 const mounted=await read();await click(mounted.exit);
 const link=await until('exit_started',v=>v.phase==='linkOut'&&v.render==='vehicle-link'&&v.main,90000);await snap('05_connection_start');
 // Normal animation only. No time injection, pose replacement, or scene selection.
 const deadline=Date.now()+30*60*1000;let v=link,lastLog=0;
 const marks=new Set();
 while(Date.now()<deadline){
  v=await read();
  if(!v||v.lost||!v.main||!v.background||v.player!=='car')throw Error('Stage94 departure lost world/vehicle '+JSON.stringify(v));
  if(v.phase==='linkOut'&&v.age>=8&&!marks.has('link')){marks.add('link');await snap('06_connection_mid');}
  if(v.phase==='ascending'&&v.age>=1.5&&!marks.has('ascent')){marks.add('ascent');await snap('07_ascent_mid');}
  if(v.phase==='outside'){await snap('08_surface');break;}
  if(Date.now()-lastLog>30000){lastLog=Date.now();console.log('Stage94 live departure',JSON.stringify(v));save();}
  await sleep(500);
 }
 if(v?.phase!=='outside'||!marks.has('link')||!marks.has('ascent')||!rows.some(x=>x.name==='08_surface')||!(v.rig[1]>link.rig[1]+2))throw Error('Stage94 continuous departure not completed '+JSON.stringify({v,marks:[...marks]}));
 checks.completed=v;save();console.log('Stage94 original startup and continuous departure PASS',JSON.stringify(checks));
}finally{ws?.close();chrome.kill();server.kill();}
