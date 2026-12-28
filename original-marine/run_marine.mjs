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
const OUT=path.resolve(process.env.W159_CAPTURE_OUT||"original-marine-results");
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
const capture=`(window.__w159Marine=()=> {
 const x0=-960,z0=-920,step=2,cols=932,rows=1261;
 const kinds={river:1,lake:2,sea:3},names=["","river","lake","sea"];
 const bytes=new Uint8Array(cols*rows*3),view=new DataView(bytes.buffer),surface=k=>k===3?.066:.075;
 const counts=[0,0,0,0];let maxDepth=0,lake=null,river=null;
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
   const x=x0+i*step,z=z0+j*step,w=ZQ(x,z),idx=j*cols+i;
   if(!w){counts[0]++;continue;}
   const k=kinds[w.kind];if(!k||Math.abs(w.surface-surface(k))>1e-6||w.depth>65.535)throw Error("Unsupported water sample "+JSON.stringify(w));
   bytes[idx*3]=k;view.setUint16(idx*3+1,Math.round(w.depth*1000),true);counts[k]++;maxDepth=Math.max(w.depth,maxDepth);
   if(!lake&&k===2&&w.depth>12)lake={x,z,y:w.surface-4};
   if(!river&&k===1&&w.depth>5)river={x,z,y:w.surface-2};
 }
 function sample(x,z){
   const fx=(x-x0)/step,fz=(z-z0)/step,i=Math.floor(fx),j=Math.floor(fz),u=fx-i,v=fz-j;
   if(i<0||j<0||i>=cols||j>=rows)return null;
   const a=j*cols+i,kind=bytes[a*3],depth=n=>view.getUint16(n*3+1,true)/1000;
   if(!kind)return null;
   let h;
   if(u===0&&v===0)h=depth(a);
   else{if(i>=cols-1||j>=rows-1)return null;const b=a+1,c=a+cols,d=c+1;
    if(bytes[b*3]!==kind||bytes[c*3]!==kind||bytes[d*3]!==kind)return null;
    h=(depth(a)*(1-u)+depth(b)*u)*(1-v)+(depth(c)*(1-u)+depth(d)*u)*v;
   }
   const s=surface(kind);return {kind:names[kind],surface:s,bottom:s-h,depth:h};
 }
 const audit=aB.audit(),ref=audit.references;
 const plain=o=>o?{x:o.x,z:o.z,y:o.y||0,shore:o.shore||0}:null;
 const refs={wreck:plain(ref.wreck),relay:plain(ref.relay),port:plain(ref.port)};
 const fakeScene=new A.Group();let grid=false;
 const marine=createWorld107Marine(A,fakeScene,(x,z)=>grid?sample(x,z):ZQ(x,z));
 marine.build(refs.wreck,refs.relay,refs.port);
 const rawSampler=createWorld106Fish(ZQ,70),gridSampler=createWorld106Fish(sample,70);
 const tests=[];
 const poses=[{x:-385,z:799.2123459778031,y:-14},{x:-374,z:805,y:-18},{x:-339,z:826,y:-16},{x:-490,z:670,y:-9},...(refs.relay?[{x:refs.relay.x+35,z:refs.relay.z+30,y:-24}]:[]),{x:0,z:1410,y:-30},...(lake?[lake]:[]),...(river?[river]:[])];
 for(let p=0;p<poses.length;p++){
   const player=poses[p];for(const [enabled,budget,t] of [[true,32,0],[true,32,1.7+p*.4],[true,12,22.5+p],[false,32,23+p],[true,0,25+p],[true,54,25.5+p]]){
     grid=false;const original=rawSampler.sample(player,enabled,budget,(seed,t)=>marine.pose(seed,t,player),t);
     const raw=original.map(row=>({seed:{...row.seed},p:{...row.p},fade:row.fade}));
     grid=true;const sampled=gridSampler.sample(player,enabled,budget,(seed,t)=>marine.pose(seed,t,player),t);
     tests.push({player,enabled,budget,t,raw,items:sampled.map(row=>({seed:{...row.seed},p:{...row.p},fade:row.fade})),stats:{...gridSampler.stats()}});
   }
 }
 const probes=[];for(let j=0;j<257;j++){let x=-960+((j*1597)%1860)+.31,z=-920+((j*3571)%2518)+.43;probes.push({x,z,raw:ZQ(x,z),grid:sample(x,z)});}
 // Capture the real continuous-query output for nearby underwater regions, including shore rejection.
 const outside=[[-1200,800],[1100,800],[-2400,1400],[1500,1000],[0,1601],[0,2000],[-900,1610],[900,1599]].map(([x,z])=>({x,z,water:ZQ(x,z)}));
 let base64="";for(let k=0;k<bytes.length;k+=24576)base64+=btoa(String.fromCharCode(...bytes.subarray(k,Math.min(bytes.length,k+24576))));
 return {grid:{x0,z0,step,cols,rows,counts,maxDepth,base64},refs,decor:audit.decor,species:audit.species,tests,probes,outside,defaults:{fish:Number(E("fish58").value)},sourceHash:"e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"};
 }),`;
source=source.replace(anchor,capture+anchor);
const patched=gzipSync(Buffer.from(source));
await fs.writeFile(path.join(OUT,"source-proof.json"),JSON.stringify({html_sha256:HTML_SHA,game_sha256:GAME_SHA,marineCapture:true,sourceByteLength:decoded.length,patchedCaptureOnly:true},null,2));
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
  const state=await page.evaluate(()=>({done:!!window.boot47?.state.done,failed:!!window.boot47?.state.failed,error:String(window.boot47?.state.error||""),car:!!window.boot47?.state.car,marine:!!window.__w159Marine}));
  await fs.writeFile(path.join(OUT,"boot-state.json"),JSON.stringify(state,null,2));
  console.log("ORIGINAL_BOOT",JSON.stringify(state));
  await page.screenshot({path:path.join(OUT,"original-runtime.png"),timeout:60000}).catch(e=>logs.push({type:"screenshot",text:String(e)}));
  if(!state.marine)throw Error("Original marine not initialized");
  await page.evaluate(()=>{window.__w159Frozen=true});
  report=await page.evaluate(()=>window.__w159Marine());
  const grid=Buffer.from(report.grid.base64,"base64");delete report.grid.base64;
  if(grid.length!==report.grid.cols*report.grid.rows*3)throw Error("Bad source grid");
  const header=Buffer.alloc(32);header.writeUInt32LE(0x5739334d);header.writeUInt32LE(report.grid.cols,4);header.writeUInt32LE(report.grid.rows,8);header.writeUInt32LE(report.grid.step,12);header.writeDoubleLE(report.grid.x0,16);header.writeDoubleLE(report.grid.z0,24);
  await fs.writeFile(path.join(OUT,"marine-water.bytes"),gzipSync(Buffer.concat([header,grid]),{level:9}));
  await fs.writeFile(path.join(OUT,"marine.json"),JSON.stringify(report));
  console.log("MARINE_REPORT",JSON.stringify({grid:report.grid,refs:report.refs,decor:report.decor.length,fishSpecies:report.species,tests:report.tests.length,sourceFish:report.tests.reduce((n,r)=>n+r.raw.length,0),gridFish:report.tests.reduce((n,r)=>n+r.items.length,0),outside:report.outside,default:report.defaults}));
  if(!state.done||state.failed)throw Error("Partial capture: original boot did not complete");
} catch(e){failed=e;console.error(e)}
finally{
  await fs.writeFile(path.join(OUT,"runtime-logs.json"),JSON.stringify({logs,failedAssets},null,2));
  if(browser)await browser.close();
  await new Promise(ok=>server.close(ok));
}
if(failed)process.exitCode=1;
