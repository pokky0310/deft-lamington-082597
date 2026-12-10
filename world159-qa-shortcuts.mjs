// WORLD159 reusable actual-game QA launcher. Use only for the affected feature.
// qa.mjs example:
// import {withGame} from './world159-qa-shortcuts.mjs';
// await withGame({hook:'archive108QA'}, async q=>{
//   const a=await q.call('seed');
//   await q.frames(a.frame);
//   await q.shot('01_before');
//   await q.withKey('KeyW',()=>q.wait(s=>s.state.transfer>0,'walk-in'));
//   await q.shot('02_after');
// });
// Fast visual QA: withGame({hook:'myQA',captureCommand:'capture'}, async q=>{
//   await q.shots(['hall','bedroom','cinema']); // seed each QA pose, wait actual frame, capture
// });
// captureCommand must return the live renderer canvas PNG data URL, not a generated image.
// Real movement QA still uses withKey / drag / touchSwipe / click / tap and asserts the result.
// The hook must read real renderer.info.render.frame/calls and isContextLost().
// It lives in _site/world159-qa.html only; the release workflow removes that page.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import net from 'node:net';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
import assert from 'node:assert/strict';

export function assertRendered(s){
  assert.ok(s && Number.isFinite(s.frame) && s.frame>0,'No actual WebGL frame');
  assert.ok(Number.isFinite(s.calls) && s.calls>0,'No actual WebGL draw calls');
  assert.equal(s.contextLost,false,'WebGL context unavailable/lost');
  return s;
}
// Exported for inexpensive unit checks without launching the game.
export function decodeCapturePng(url){
  assert.ok(typeof url==='string'&&url.startsWith('data:image/png;base64,'),'Actual canvas PNG missing');
  const data=url.slice('data:image/png;base64,'.length);
  const bytes=Buffer.from(data,'base64');
  assert.ok(bytes.length>24&&bytes.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])),'Invalid actual PNG');
  return data;
}
const safeName=s=>{
  assert.match(s,/^[A-Za-z0-9][A-Za-z0-9_-]*$/,'Unsafe screenshot name');
  return s;
};
async function port(){
  const srv=net.createServer();
  await new Promise((resolve,reject)=>{srv.once('error',reject);srv.listen(0,'127.0.0.1',resolve)});
  const value=srv.address().port;
  await new Promise(resolve=>srv.close(resolve));
  return value;
}
async function bounded(fn,label,ms){
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(Error(label+' timeout')),ms);
  try{return await fn(controller.signal)}finally{clearTimeout(timer)}
}
function makeCDP(ws,errors,timeoutMs){
  let seq=0;const pending=new Map();
  const flush=reason=>{
    for(const p of pending.values()){clearTimeout(p.timer);p.reject(reason)}
    pending.clear();
  };
  ws.addEventListener('close',()=>flush(Error('CDP disconnected')));
  ws.addEventListener('error',()=>flush(Error('CDP socket error')));
  ws.addEventListener('message',e=>{
    const m=JSON.parse(e.data);
    if(m.id){
      const p=pending.get(m.id);if(!p)return;
      pending.delete(m.id);clearTimeout(p.timer);
      m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);
    }else if(m.method==='Runtime.exceptionThrown'){
      errors.push(m.params.exceptionDetails?.exception?.description||m.params.exceptionDetails?.text||'Runtime exception');
    }else if(m.method==='Runtime.consoleAPICalled'&&m.params.type==='error'){
      errors.push('console.error: '+(m.params.args||[]).map(a=>a.value??a.description??'').join(' ').slice(0,700));
    }else if(m.method==='Log.entryAdded'&&m.params.entry?.level==='error'){
      errors.push('browser log: '+String(m.params.entry.text||'').slice(0,700));
    }else if(m.method==='Network.loadingFailed'){
      errors.push('network failed: '+String(m.params.errorText||'unknown')+' '+String(m.params.requestId||''));
    }
  });
  return (method,params={})=>new Promise((resolve,reject)=>{
    const id=++seq;
    const timer=setTimeout(()=>{pending.delete(id);reject(Error('CDP command timed out: '+method))},timeoutMs);
    pending.set(id,{resolve,reject,timer});
    try{ws.send(JSON.stringify({id,method,params}))}
    catch(e){pending.delete(id);clearTimeout(timer);reject(e)}
  });
}
const keys={
  KeyW:['w',87],KeyA:['a',65],KeyS:['s',83],KeyD:['d',68],KeyF:['f',70],
  Space:[' ',32],ShiftLeft:['Shift',16],ArrowUp:['ArrowUp',38],
  ArrowDown:['ArrowDown',40],ArrowLeft:['ArrowLeft',37],ArrowRight:['ArrowRight',39]
};
export async function withGame(options,task){
  const {hook,page='world159-qa.html',width=1000,height=650,mobile=false,
         output='qa-results',bootMs=240000,commandMs=120000,captureCommand=null,profileStartup=false}=options;
  assert.ok(captureCommand===null||(typeof captureCommand==='string'&&captureCommand.trim()),'Invalid capture command');
  assert.match(hook,/^[A-Za-z_$][\w$]*$/,'Specify actual game QA hook');
  assert.match(page,/^[\w.-]+\.html$/,'Specify a local game HTML filename');
  assert.ok(fs.existsSync(path.join('_site',page)),'Actual game QA page missing');
  fs.mkdirSync(output,{recursive:true});
  const rows=[],errors=[];let server,chrome,ws,send;
  const profile=fs.mkdtempSync(path.join(os.tmpdir(),'world159-qa-'));
  const report=(failure)=>fs.writeFileSync(path.join(output,'report.json'),
    JSON.stringify({rows,errors,...(failure?{failure:String(failure.stack||failure)}:{})},null,2));
  try{
    const [httpPort,cdpPort]=await Promise.all([port(),port()]);
    assert.notEqual(httpPort,cdpPort);
    server=spawn('python3',['-m','http.server',String(httpPort),'--bind','127.0.0.1','--directory','_site'],{stdio:'ignore'});
    chrome=spawn(process.env.WORLD159_CHROME||'google-chrome',
      ['--headless=new','--no-sandbox','--disable-dev-shm-usage','--use-angle=swiftshader',
       '--enable-unsafe-swiftshader','--remote-debugging-port='+cdpPort,
       '--user-data-dir='+profile,'--window-size='+width+','+height,'about:blank'],{stdio:'ignore'});
    let startupError;
    for(const p of [server,chrome])p.on('error',e=>{startupError=e});
    let tab;const until=Date.now()+30000;
    while(Date.now()<until){
      if(startupError)throw startupError;
      if(chrome.exitCode!==null||server.exitCode!==null)throw Error('Browser or local server exited');
      try{
        tab=await bounded(async signal=>(await(await fetch('http://127.0.0.1:'+cdpPort+'/json/list',{signal})).json()).find(x=>x.type==='page'),'CDP discovery',2000);
        if(tab)break;
      }catch{}
      await sleep(300);
    }
    assert.ok(tab,'Chrome debugging target not ready');
    ws=new WebSocket(tab.webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{
      const t=setTimeout(()=>reject(Error('CDP connect timed out')),15000);
      ws.addEventListener('open',()=>{clearTimeout(t);resolve()},{once:true});
      ws.addEventListener('error',()=>{clearTimeout(t);reject(Error('CDP connect failed'))},{once:true});
    });
    send=makeCDP(ws,errors,commandMs);
    await send('Runtime.enable');await send('Page.enable');await send('Log.enable');await send('Network.enable');
    await send('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile});
    if(mobile)await send('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
    const evaluate=async expression=>{
      const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});
      if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);
      return r.result?.value;
    };
    const call=(cmd='state')=>evaluate('window['+JSON.stringify(hook)+']?.('+JSON.stringify(cmd)+') ?? (window.boot47?.state ? {ready:!!window.boot47.state.done,failed:!!window.boot47.state.failed,bootState:window.boot47.state} : undefined)');
    const wait=async(predicate,label='condition',ms=180000)=>{
      const end=Date.now()+ms;let state;
      do{state=await call();if(state&&predicate(state))return state;await sleep(350)}while(Date.now()<end);
      let browser={};
      try{browser=await evaluate("(()=>{const r=performance.getEntriesByType('resource');return {readyState:document.readyState,title:document.title,href:location.href,boot:window.boot47?.state??null,scripts:[...document.scripts].map(x=>({src:x.src,type:x.type})),resources:r.filter(x=>/world159|three|\\\\.glb|\\\\.gltf/i.test(x.name)).slice(-30).map(x=>({name:x.name.split('/').pop(),duration:Math.round(x.duration),transfer:x.transferSize,decoded:x.decodedBodySize}))}})()")}catch(e){browser={diagnosticError:String(e)}}
      throw Error(label+' timeout; last state '+JSON.stringify(state)+'; browser='+JSON.stringify(browser)+'; errors='+JSON.stringify(errors.slice(-30)));
    };
    const frames=(frame,count=1,ms)=>wait(s=>s.frame>=frame+count,'actual rendered frames',ms);
    const capture=async()=>{
      if(captureCommand!==null)return {data:decodeCapturePng(await call(captureCommand))};
      const data=await send('Page.captureScreenshot',{format:'png',fromSurface:true});
      return data;
    };
    const shot=async(name)=>{
      safeName(name);
      const s=assertRendered(await call());
      const data=await capture();
      assert.ok(data.data,'Empty actual screenshot');
      fs.writeFileSync(path.join(output,name+'.png'),Buffer.from(data.data,'base64'));
      rows.push({name,...s});report();console.log(name,JSON.stringify({frame:s.frame,calls:s.calls,contextLost:s.contextLost}));
      return s;
    };
    // Seeded photos are not a substitute for real keyboard/touch movement checks.
    const poseShot=async(cmd,name=cmd,{count=1,ms=180000}={})=>{
      safeName(name);
      const seeded=assertRendered(await call(cmd));
      await frames(seeded.frame,count,ms);
      return shot(name);
    };
    const shots=async(commands,options={})=>{
      assert.ok(Array.isArray(commands)&&commands.length>0&&commands.length<=40,'Invalid shot list');
      const results=[];
      for(const cmd of commands)results.push(await poseShot(cmd,cmd,options));
      return results;
    };
    const click=async(x,y)=>{
      assert.ok(Number.isFinite(x)&&Number.isFinite(y),'Invalid click coordinates');
      await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
      await send('Input.dispatchMouseEvent',{type:'mouseReleased',x,y,button:'left',buttons:0,clickCount:1});
    };
    const tap=async(x,y)=>{
      assert.ok(Number.isFinite(x)&&Number.isFinite(y),'Invalid tap coordinates');
      await send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[{x,y,id:1}]});
      await send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    };
    const key=async(code,down)=>{
      const [k,v]=keys[code]||[code,0];
      await send('Input.dispatchKeyEvent',{type:down?'keyDown':'keyUp',key:k,code,windowsVirtualKeyCode:v});
    };
    const withKey=async(code,fn)=>{
      await key(code,true);try{return await fn()}finally{await key(code,false)}
    };
    const drag=async(x,y,dx,dy,steps=8)=>{
      assert.ok(Number.isInteger(steps)&&steps>=1&&steps<=60);
      await send('Input.dispatchMouseEvent',{type:'mouseMoved',x,y});
      await send('Input.dispatchMouseEvent',{type:'mousePressed',x,y,button:'left',buttons:1,clickCount:1});
      try{for(let i=1;i<=steps;i++)await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:x+dx*i/steps,y:y+dy*i/steps,button:'left',buttons:1})}
      finally{await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:x+dx,y:y+dy,button:'left',buttons:0,clickCount:1})}
    };
    const touchSwipe=async(x,y,dx,dy,steps=8)=>{
      assert.ok(Number.isInteger(steps)&&steps>=1&&steps<=60);
      const touch=(type,a,b)=>send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x:a,y:b,id:1}]});
      await touch('touchStart',x,y);
      try{for(let i=1;i<=steps;i++)await touch('touchMove',x+dx*i/steps,y+dy*i/steps)}
      finally{await touch('touchEnd',0,0)}
    };
    if(profileStartup){await send('Profiler.enable');await send('Profiler.start');}
    await send('Page.navigate',{url:'http://127.0.0.1:'+httpPort+'/'+page+'?verify86=1'});
    const boot=await wait(s=>s.failed||s.frame>0&&s.calls>0&&s.contextLost===false,'actual game boot or explicit boot failure',bootMs);
    if(boot.failed)throw Error('Game boot reported failure before first rendered frame: '+JSON.stringify(boot));
    let startupProfile=null;
    if(profileStartup){const raw=await send('Profiler.stop');const totals=new Map();for(let i=0;i<(raw.profile.samples||[]).length;i++){const id=raw.profile.samples[i],delta=raw.profile.timeDeltas?.[i]||0;totals.set(id,(totals.get(id)||0)+delta);}const nodes=new Map((raw.profile.nodes||[]).map(n=>[n.id,n]));startupProfile={totalSampledMs:[...totals.values()].reduce((a,b)=>a+b,0)/1000,top:[...totals].map(([id,us])=>{const n=nodes.get(id),f=n?.callFrame||{};return {functionName:f.functionName||'(anonymous)',url:(f.url||'').split('/').pop(),lineNumber:f.lineNumber,columnNumber:f.columnNumber,selfMs:Math.round(us/1000),hitCount:n?.hitCount||0};}).sort((a,b)=>b.selfMs-a.selfMs).slice(0,35)};console.log('WORLD159 startup CPU profile',JSON.stringify(startupProfile));await send('Profiler.disable');}
    await task({send,evaluate,call,wait,frames,shot,poseShot,shots,click,tap,key,withKey,drag,touchSwipe,errors,startupProfile});
    assert.ok(rows.length>0,'No actual game screenshots collected');
    assert.equal(errors.length,0,errors.join('\n'));
    report();
  }catch(e){report(e);throw e}
  finally{
    try{ws?.close()}catch{}
    chrome?.kill();server?.kill();
    // Do not block the workflow on browser shutdown or leave a shared profile.
    await sleep(250);
    try{fs.rmSync(profile,{recursive:true,force:true})}catch{}
  }
}
