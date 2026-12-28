import fs from "node:fs/promises";
import {createWriteStream} from "node:fs";
import path from "node:path";
import {fileURLToPath} from "node:url";
import {createHash} from "node:crypto";
import {gzipSync,gunzipSync} from "node:zlib";
import http from "node:http";
import {pipeline} from "node:stream/promises";
import {chromium} from "playwright";
const ROOT=path.dirname(fileURLToPath(import.meta.url));
const OUT=path.resolve(process.env.W159_CAPTURE_OUT||"original-hud-audit-results");
const BASE="https://pokky0310.github.io/deft-lamington-082597/";
const HTML_SHA="0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d";
const GAME_SHA="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4";
const sha=b=>createHash("sha256").update(b).digest("hex");
async function download(url){
  const r=await fetch(url,{signal:AbortSignal.timeout(180000)});
  if(!r.ok)throw Error("GET "+url+": "+r.status);
  return {bytes:Buffer.from(await r.arrayBuffer()),contentType:r.headers.get("content-type")||"application/octet-stream"};
}
await fs.mkdir(OUT,{recursive:true});
const [html,compressed]=await Promise.all([download(BASE+"world159-preview.html"),download(BASE+"world159-game-mobile.js.gz?v=207")]);
if(sha(html.bytes)!==HTML_SHA)throw Error("Original HTML is not the pinned Stage207 source");
const decoded=gunzipSync(compressed.bytes);if(sha(decoded)!==GAME_SHA)throw Error("Original mobile JS hash changed");
let source=decoded.toString("utf8");
// Exact pinned source only; expose original collision and control state without changing gameplay.
const anchor='window.world55Debug={snapshot:';
if(source.split(anchor).length!==2)throw Error("Morph source anchor mismatch");
const capture="(window.__w159HudAuditSource=()=>({mode:aE(),snapshot:window.world55Debug?.snapshot?.(),boot:window.boot47?.state?.done})),";
source=source.replace(anchor,capture+anchor);
const patched=gzipSync(Buffer.from(source));
await fs.writeFile(path.join(OUT,"source-proof.json"),JSON.stringify({html_sha256:HTML_SHA,game_sha256:GAME_SHA,hudAuditCapture:true,sourceByteLength:decoded.length,patchedCaptureOnly:true},null,2));
const logs=[], assets=new Map(), failedAssets=[];
const server=http.createServer(async (req,res)=>{
  try{
    const url=new URL(req.url,"http://127.0.0.1");
    if(req.method==="POST"){
      if(!/^\/__capture\/(?:data-[0-9]{4}\.bin|texture-[a-f0-9-]+\.png|scene-manifest\.json|capture-report\.json)$/.test(url.pathname))throw Error("Rejected capture endpoint");
      const filename=path.basename(url.pathname),target=path.join(OUT,filename);
      await pipeline(req,createWriteStream(target,{flags:"wx"}));res.writeHead(200);res.end("ok");return;
    }
    if(req.method!=="GET"&&req.method!=="HEAD"){res.writeHead(405);res.end();return}
    const name=url.pathname.replace(/^\//,"");
    if(name===""||name==="world159-preview.html"){res.writeHead(200,{"content-type":"text/html; charset=utf-8"});res.end(html.bytes);return}
    if(name==="world159-game-mobile.js.gz"){res.writeHead(200,{"content-type":"application/gzip"});res.end(patched);return}
    if(name==="world159-game.js"||name==="world159-game.js.gz"){res.writeHead(409);res.end("Desktop source not included in pinned mobile capture");return}
    if(!name||name.includes("..")||name.includes("\\")||name.includes(":"))throw Error("Rejected path");
    const remote=new URL(name+url.search,BASE);
    if(!remote.href.startsWith(BASE))throw Error("Rejected remote");
    if(/\.(mp3|aac|m4a|wav|ogg|flac)$/i.test(remote.pathname)){res.writeHead(204);res.end();return}
    if(!assets.has(remote.href))assets.set(remote.href,download(remote.href).catch(e=>{assets.delete(remote.href);throw e}));
    const result=await assets.get(remote.href);
    res.writeHead(200,{"content-type":result.contentType});res.end(result.bytes);
  }catch(e){failedAssets.push({path:req.url,error:String(e)});res.writeHead(404);res.end("Asset capture unavailable")}
});
await new Promise((ok,fail)=>{server.once("error",fail);server.listen(0,"127.0.0.1",ok)});
const address="http://127.0.0.1:"+server.address().port;
let browser,report,failed;
try{
  browser=await chromium.launch({headless:true,args:["--no-sandbox","--enable-webgl","--ignore-gpu-blocklist","--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--disable-dev-shm-usage"]});
  const context=await browser.newContext({viewport:{width:844,height:390},deviceScaleFactor:1,isMobile:true,hasTouch:true});
  const page=await context.newPage();
  page.on("console",m=>{if(logs.length<2000)logs.push({type:m.type(),text:m.text().slice(0,1600)})});
  page.on("pageerror",e=>logs.push({type:"pageerror",text:String(e)}));
  await page.addInitScript(()=>{
    const native=window.requestAnimationFrame.bind(window);
    window.__w159Frozen=false;
    window.requestAnimationFrame=cb=>native(now=>{if(!window.__w159Frozen)cb(now)});
  });
  await page.goto(address+"/world159-preview.html",{waitUntil:"domcontentloaded",timeout:180000});
  try{
    await page.waitForFunction(()=>window.boot47?.state?.done||window.boot47?.state?.failed,{},{timeout:480000,polling:1000});
  }catch(e){logs.push({type:"boot-timeout",text:String(e)})}
  const state=await page.evaluate(()=>({done:!!window.boot47?.state.done,failed:!!window.boot47?.state.failed,error:String(window.boot47?.state.error||""),car:!!window.boot47?.state.car,hudAudit:!!window.__w159HudAuditSource}));
  await fs.writeFile(path.join(OUT,"boot-state.json"),JSON.stringify(state,null,2));
  console.log("ORIGINAL_BOOT",JSON.stringify(state));
  await page.screenshot({path:path.join(OUT,"original-runtime.png"),timeout:60000}).catch(e=>logs.push({type:"screenshot",text:String(e)}));
  if(!state.hudAudit)throw Error("Original HUD collector not initialized");
  // A clean browser context makes all edits local; source gameplay is not published or changed.
  await page.evaluate(()=>{window.__w159Frozen=true});
  const snapshots=[];
  async function audit(name){
    const data=await page.evaluate(()=>{
      const visible=o=>{const r=o.getBoundingClientRect(),s=getComputedStyle(o);return r.width>0&&r.height>0&&s.display!=="none"&&s.visibility!=="hidden"&&s.opacity!=="0"&&o.getClientRects().length>0};
      const rect=o=>{const r=o.getBoundingClientRect();return {x:r.x,y:r.y,w:r.width,h:r.height}};
      const owner=o=>{const a=[];for(let p=o.parentElement;p&&a.length<6;p=p.parentElement)a.push({tag:p.tagName,id:p.id,classes:typeof p.className==="string"?p.className:""});return a};
      const css=o=>{const s=getComputedStyle(o);const fields=["display","position","visibility","pointerEvents","opacity","fontSize","fontWeight","lineHeight","color","backgroundColor","borderRadius","border","boxShadow","transform","zIndex","padding","margin","alignItems","justifyContent"];return Object.fromEntries(fields.map(k=>[k,s[k]]))};
      const controls=[...document.querySelectorAll("button,input,select,textarea,[role=button],[role=slider],[role=switch]")].map(o=>({id:o.id,tag:o.tagName,type:o.type||"",role:o.getAttribute("role")||"",label:o.getAttribute("aria-label")||o.title||o.textContent.trim().slice(0,180),parentText:o.parentElement?.textContent.trim().replace(/\s+/g," ").slice(0,160)||"",associatedLabels:[...o.labels||[]].map(x=>x.textContent.trim().replace(/\s+/g," ").slice(0,160)),text:o.textContent.trim().slice(0,180),value:o.value??null,checked:o.checked??null,min:o.min??null,max:o.max??null,step:o.step??null,disabled:!!o.disabled,visible:visible(o),inViewport:visible(o)&&o.getBoundingClientRect().bottom>0&&o.getBoundingClientRect().right>0&&o.getBoundingClientRect().left<innerWidth&&o.getBoundingClientRect().top<innerHeight,rect:rect(o),css:css(o),owners:owner(o),options:o.tagName==="SELECT"?[...o.options].map(x=>({value:x.value,text:x.textContent,selected:x.selected})):null}));
      const containers=[...document.querySelectorAll("[id]")].filter(o=>/hud|menu|map|joystick|control|touch|setting|config|option|dialog|panel|modal|overlay|status|fps|loading|speed|camera/i.test(o.id)).map(o=>({id:o.id,visible:visible(o),rect:rect(o),css:css(o),children:o.childElementCount,text:o.textContent.trim().slice(0,180)}));
      return {viewport:{width:innerWidth,height:innerHeight,dpr:devicePixelRatio,orientation:screen.orientation?.type||""},controls,containers,sourceState:window.__w159HudAuditSource(),storageKeys:Object.keys(localStorage).sort()};
    });
    const p=path.join(OUT,name+".json");await fs.writeFile(p,JSON.stringify(data,null,2));
    await page.screenshot({path:path.join(OUT,name+".png"),timeout:60000}).catch(e=>logs.push({type:"screenshot",text:String(e)}));
    snapshots.push({name,controls:data.controls.length,visible:data.controls.filter(x=>x.visible).length,containers:data.containers.length,sha256:sha(await fs.readFile(p)),visibleControls:data.controls.filter(x=>x.visible).map(x=>({id:x.id,label:x.label,rect:x.rect}))});
    console.log("HUD_AUDIT",JSON.stringify(snapshots.at(-1)));
    return data;
  }
  const before=await audit("landscape-original");
  const candidate=before.controls.find(x=>x.visible&&x.tag==="BUTTON"&&(/設定|settings/i.test(x.label)||/^(?:btn)?settings(?:Btn|Button)?$/i.test(x.id)));
  if(candidate){
    await page.evaluate(id=>{const el=document.getElementById(id);if(el)el.click();},candidate.id);
    await page.waitForTimeout(350);
    const settings=await audit("landscape-settings");
    const pick=x=>({id:x.id,tag:x.tag,type:x.type,label:x.label,parentText:x.parentText,associatedLabels:x.associatedLabels,value:x.value,checked:x.checked,min:x.min,max:x.max,step:x.step,options:x.options,inViewport:x.inViewport,rect:x.rect});
    console.log("HUD_SETTINGS_SCHEMA",JSON.stringify(settings.controls.filter(x=>x.visible).map(pick)));
    console.log("HUD_ALL_CONTROLS",JSON.stringify(settings.controls.map(x=>({id:x.id,tag:x.tag,type:x.type,label:x.label,parentText:x.parentText,visible:x.visible}))));
    if(settings.controls.some(x=>x.id==="layoutOpen43"&&x.visible)){
      await page.evaluate(()=>document.getElementById("layoutOpen43")?.click());
      await page.waitForTimeout(350);
      const layout=await audit("landscape-layout-editor");
      console.log("HUD_LAYOUT_SCHEMA",JSON.stringify(layout.controls.filter(x=>x.visible).map(pick)));
      // The source layout editor has its own close/cancel control. Never save modified input layout.
      const exit=layout.controls.find(x=>x.visible&&x.id&&/close|cancel|back/i.test(x.id)&&/layout/i.test(x.id));
      if(exit)await page.evaluate(id=>document.getElementById(id)?.click(),exit.id);
    }
    await page.evaluate(()=>document.getElementById("closeSettings38")?.click());
  }else console.log("HUD_SETTINGS_CANDIDATE_NOT_VISIBLE");
  await page.setViewportSize({width:390,height:844});
  await page.waitForTimeout(350);
  await audit("portrait-original");
  await page.evaluate(()=>document.getElementById("apSettingsDock38")?.click());
  await page.waitForTimeout(350);
  await audit("portrait-settings");
  report={schema:"W159_U12_HUD_SOURCE_1",sourceHash:GAME_SHA,htmlHash:HTML_SHA,snapshots,scope:"Original DOM/computed layout only; no native comparison yet."};
  await fs.writeFile(path.join(OUT,"hud-report.json"),JSON.stringify(report,null,2));
  if(!state.done||state.failed)throw Error("Partial capture: original boot did not complete");
} catch(e){failed=e;console.error(e)}
finally{
  await fs.writeFile(path.join(OUT,"runtime-logs.json"),JSON.stringify({logs,failedAssets},null,2));
  if(browser)await browser.close();
  await new Promise(ok=>server.close(ok));
}
if(failed)process.exitCode=1;
