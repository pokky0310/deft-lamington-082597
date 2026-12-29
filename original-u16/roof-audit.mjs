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
const OUT=path.resolve(process.env.W159_CAPTURE_OUT||"u16-roof-eligibility");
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
const capture=`(window.__w159U16Roof=()=>{
 const initial={car:cC.id,az,nz,position:Az.position.clone(),quat:Az.quaternion.clone()};
 const eligible=[];
 const visible=o=>{for(let q=o;q;q=q.parent)if(!q.visible)return false;return !!o};
 const state=()=>({roof:visible(Mz),body:visible(Pz),rear:Yz.filter(q=>visible(q.mesh)).map(q=>q.mesh.name),front:Pz?visible(Pz.getObjectByName("BodyWindshield")):false});
 try{
  Az.position.set(0,0,0);Az.quaternion.identity();
  for(const [id] of IC){
   cC.id=id;az=0;nz=0;for(let i=0;i<25;i++)wB(.05,false);Hz();wB(.05,false);const closed=state();
   az=1;nz=1;Hz();for(let i=0;i<25;i++)wB(.05,false);const opened=state();
   eligible.push({id,closed,opened,legacyRoofVisible:closed.roof,legacyRearVisible:closed.rear.length>0});
  }
 }finally{cC.id=initial.car;az=initial.az;nz=initial.nz;Az.position.copy(initial.position);Az.quaternion.copy(initial.quat);for(let i=0;i<25;i++)wB(.05,false);}
 return {schema:"W159_U16_ROOF_ELIGIBILITY_1",sourceHash:"e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4",eligible};
 }),`;
source=source.replace(anchor,capture+anchor);
const patched=gzipSync(Buffer.from(source));
await fs.writeFile(path.join(OUT,"source-proof.json"),JSON.stringify({html_sha256:HTML_SHA,game_sha256:GAME_SHA,u16Capture:true,sourceByteLength:decoded.length,patchedCaptureOnly:true},null,2));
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
  const state=await page.evaluate(()=>({done:!!window.boot47?.state.done,failed:!!window.boot47?.state.failed,error:String(window.boot47?.state.error||""),car:!!window.boot47?.state.car,capture:!!window.__w159U16Roof}));
  await fs.writeFile(path.join(OUT,"boot-state.json"),JSON.stringify(state,null,2));
  console.log("ORIGINAL_BOOT",JSON.stringify(state));
  await page.screenshot({path:path.join(OUT,"original-runtime.png"),timeout:60000}).catch(e=>logs.push({type:"screenshot",text:String(e)}));
  if(!state.capture)throw Error("Original capture functions not initialized");
  await page.evaluate(()=>{window.__w159Frozen=true});
  report=await page.evaluate(()=>window.__w159U16Roof());
  for(const row of report.eligible)console.log("U16_ROOF_ELIGIBLE",JSON.stringify(row));
  console.log("U16_ROOF_TOTAL",report.eligible.length);
  await fs.writeFile(path.join(OUT,"source-roof-eligibility.json"),JSON.stringify(report,null,2));
  if(report.eligible.length!==27)throw Error("Original fleet cardinality mismatch");
  if(!state.done||state.failed)throw Error("Partial capture: original boot did not complete");
} catch(e){failed=e;console.error(e)}
finally{
  await fs.writeFile(path.join(OUT,"runtime-logs.json"),JSON.stringify({logs,failedAssets},null,2));
  if(browser)await browser.close();
  await new Promise(ok=>server.close(ok));
}
if(failed)process.exitCode=1;
