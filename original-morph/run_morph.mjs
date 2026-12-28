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
const OUT=path.resolve(process.env.W159_CAPTURE_OUT||"original-morph-results");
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
const capture=`(window.__w159Morph=()=>{
 const model=createNexus01(A);
 // The original root hierarchy is stable across runs; use child-index paths rather than random UUIDs.
 const nodes=[];
 function visit(o,path){nodes.push({o,path});o.children.forEach((c,i)=>visit(c,path.concat(i)))}
 visit(model.car,[]);
 const record=()=>nodes.map(({o,path})=>({path,name:o.name,type:o.type,p:o.position.toArray(),q:o.quaternion.toArray(),s:o.scale.toArray(),v:o.visible}));
 const paths=record();
 const frames=[];
 for(const [target,park,steps,dt] of [["land",true,1,0],["land",false,30,.1],["air",false,28,.1],["air",false,12,.1],["sea",false,28,.1],["dive",false,28,.1],["dive",false,12,.1],["sea",false,28,.1],["land",false,28,.1]]){
  for(let i=0;i<steps;i++){model.update(target,dt,park);frames.push({target,park,dt,state:model.snapshot(),nodes:record()});}
 }
 // Sea/river/lake source query. 8m sample coverage, no invented water outside the captured domain.
 const x0=-960,z0=-920,step=8,cols=234,rows=316,water=[];
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){const w=ZQ(x0+i*step,z0+j*step);water.push(w?[Math.round(w.surface*1000),Math.round(w.depth*1000)]:null);}
 return {paths,frames,water:{x0,z0,step,cols,rows,cells:water},sourceVehicle:CC()?"nexus01":String(cC.id),duration:NEXUS01_DURATION,radius:NEXUS01_EFFECTIVE_RADIUS};
}),`;
source=source.replace(anchor,capture+anchor);
const patched=gzipSync(Buffer.from(source));
await fs.writeFile(path.join(OUT,"source-proof.json"),JSON.stringify({html_sha256:HTML_SHA,game_sha256:GAME_SHA,morphCapture:true,sourceByteLength:decoded.length,patchedCaptureOnly:true},null,2));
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
  const state=await page.evaluate(()=>({done:!!window.boot47?.state.done,failed:!!window.boot47?.state.failed,error:String(window.boot47?.state.error||""),car:!!window.boot47?.state.car,morph:!!window.__w159Morph}));
  await fs.writeFile(path.join(OUT,"boot-state.json"),JSON.stringify(state,null,2));
  console.log("ORIGINAL_BOOT",JSON.stringify(state));
  await page.screenshot({path:path.join(OUT,"original-runtime.png"),timeout:60000}).catch(e=>logs.push({type:"screenshot",text:String(e)}));
  if(!state.morph)throw Error("Original morph not initialized");
  await page.evaluate(()=>{window.__w159Frozen=true});
  report=await page.evaluate(()=>window.__w159Morph());
  await fs.writeFile(path.join(OUT,"morph.json"),JSON.stringify(report));
  console.log("MORPH_REPORT",JSON.stringify({nodes:report.paths.length,frames:report.frames.length,waterCells:report.water.cells.length,wet:report.water.cells.filter(Boolean).length,duration:report.duration,radius:report.radius,vehicle:report.sourceVehicle}));
  if(!state.done||state.failed)throw Error("Partial capture: original boot did not complete");
} catch(e){failed=e;console.error(e)}
finally{
  await fs.writeFile(path.join(OUT,"runtime-logs.json"),JSON.stringify({logs,failedAssets},null,2));
  if(browser)await browser.close();
  await new Promise(ok=>server.close(ok));
}
if(failed)process.exitCode=1;
