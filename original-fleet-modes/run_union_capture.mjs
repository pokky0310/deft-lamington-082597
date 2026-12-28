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
const OUT=path.resolve(process.env.W159_CAPTURE_OUT||"original-fleet-modes-results");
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
const capture="(window.__w159FleetModes=(id)=> {\n const catalog=IC.map(([id,name,dimensions])=>({id,name,dimensions,available:gB.canUse(id),duration:gB.models.get(id)?.duration??(id===\"nexus01\"||gB.models.has(id)?NEXUS01_DURATION:3.4)}));\n if(id===null)return {schema:\"W159_U11_MODE_SOURCE_2\",catalog,sourceHash:\"e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4\",sourceFunctions:{mode:aE.toString(),airProgress:qz.toString(),reset:to.toString(),draw:wB.toString()}};\n const spec=catalog.find(x=>x.id===id);if(!spec||!spec.available)throw Error(\"Unavailable original vehicle \"+id);\n const originalState={id:cC.id,mode:aE(),position:Az.position.clone(),rotation:Az.quaternion.clone()};\n const frames=[],geometryKeys={},dynamic={},counts={dynamicBytes:0,omitted:0},geometryCache=new Map();\n const maxDynamic=64*1024*1024;\n const union=new A.Group();union.uuid=Az.uuid;union.name=\"W159 original mode union \"+id;\n const proxies=new Map([[Az.uuid,union]]),geometries=new Map(),materials=new Map();\n window.__w159ModeUnion=union;\n function preserve(node,land){\n   if(proxies.has(node.uuid))return;\n   const clone=node.clone(false);clone.uuid=node.uuid;\n   clone.children=[];clone.matrixAutoUpdate=false;clone.matrix.copy(node.matrix);\n   clone.visible=land;\n   if(node.geometry){\n     if(!geometries.has(node.geometry.uuid)){const g=node.geometry.clone();g.uuid=node.geometry.uuid;geometries.set(g.uuid,g);}\n     clone.geometry=geometries.get(node.geometry.uuid);\n   }\n   if(node.material){\n     const copy=m=>{if(!materials.has(m.uuid)){const c=m.clone();c.uuid=m.uuid;materials.set(m.uuid,c);}return materials.get(m.uuid);};\n     clone.material=Array.isArray(node.material)?node.material.map(copy):copy(node.material);\n   }\n   const parent=proxies.get(node.parent?.uuid);if(!parent)throw Error(\"Original mode union missing visible parent \"+node.uuid);\n   parent.add(clone);proxies.set(node.uuid,clone);\n }\n // Always preserve source path/cardinality; geometry UUIDs only identify buffers inside this capture.\n function fingerprint(attribute){\n   if(!attribute)return null;\n   const a=attribute.isInterleavedBufferAttribute?attribute.data?.array:attribute.array;\n   if(!a)return null;\n   const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);\n   let hash=2166136261;\n   for(let i=0;i<bytes.length;i++)hash=Math.imul(hash^bytes[i],16777619);\n   return [bytes.length,hash>>>0];\n }\n function geometryInfo(node,path,endpoint){\n   const g=node.geometry;if(!g)return null;\n   let entry=geometryCache.get(g.uuid);\n   if(!entry){entry={origin:path.slice(),base:null,last:null};geometryCache.set(g.uuid,entry);}\n   const position=g.attributes?.position,normal=g.attributes?.normal;\n   if(!position)return null;\n   const version=(position.isInterleavedBufferAttribute?position.data.version:position.version)||0;\n   const normalVersion=(normal?.isInterleavedBufferAttribute?normal.data.version:normal?.version)||0;\n   let state=entry.last;\n   if(!state||state.version!==version||state.normalVersion!==normalVersion||endpoint){\n     state={version,normalVersion,position:fingerprint(position),normal:fingerprint(normal)};\n     if(!entry.base)entry.base=state;\n     entry.last=state;\n   }\n   const changed=JSON.stringify(state.position)!==JSON.stringify(entry.base.position)||JSON.stringify(state.normal)!==JSON.stringify(entry.base.normal);\n   const sig=[state.position,state.normal].map(x=>x?x.join(\"-\"):\"none\").join(\"_\");\n   const key=g.uuid+\"_\"+sig;\n   if(changed&&!dynamic[key]){\n     const n=position.count;\n     // Exact original float32 attribute values, including interleaved source geometry.\n     const byteCount=n*3*4*(normal?2:1);\n     if(counts.dynamicBytes+byteCount<=maxDynamic){\n       const values=new Float32Array(n*3*(normal?2:1));\n       for(let i=0;i<n;i++){values[i*3]=position.getX(i);values[i*3+1]=position.getY(i);values[i*3+2]=position.getZ(i);}\n       if(normal){for(let i=0;i<n;i++){const k=n*3+i*3;values[k]=normal.getX(i);values[k+1]=normal.getY(i);values[k+2]=normal.getZ(i);}}\n       const bytes=new Uint8Array(values.buffer);let encoded=\"\";\n       // btoa is chunked on a 3-byte boundary.\n       for(let i=0;i<bytes.length;i+=24576)encoded+=btoa(String.fromCharCode(...bytes.subarray(i,i+24576)));\n       dynamic[key]={path:entry.origin,positionCount:n,normal:!!normal,base64:encoded};\n       counts.dynamicBytes+=byteCount;\n     }else{dynamic[key]={path:entry.origin,positionCount:n,omitted:true};counts.omitted++;}\n   }\n   return {key:g.uuid,positionCount:position.count,indexCount:g.index?.count||0,position:state.position,normal:state.normal,version:state.version,changed,normalVersion:state.normalVersion,dynamic:changed?key:null};\n }\n function walk(node,path,visible,out,endpoint,land){\n   const effective=visible&&node.visible;if(!effective)return;\n   preserve(node,land);\n   const gs=geometryInfo(node,path,endpoint);\n   const mat=Array.isArray(node.material)?node.material:[node.material];\n   const appearance=mat.filter(Boolean).map(m=>({name:m.name||\"\",rgb:m.color?[m.color.r,m.color.g,m.color.b]:null,opacity:m.opacity??1,visible:m.visible!==false}));\n   out.push({uuid:node.uuid,parent:node.parent?.uuid,path,name:node.name||\"\",type:node.type,matrix:node.matrix.toArray(),position:node.position.toArray(),rotation:node.quaternion.toArray(),scale:node.scale.toArray(),geometry:gs,weights:node.morphTargetInfluences?Array.from(node.morphTargetInfluences):null,instanceCount:node.isInstancedMesh?node.count:0,appearance});\n   node.children.forEach((n,i)=>walk(n,[...path,i],effective,out,endpoint,land));\n }\n function frame(mode,t,endpoint){\n   Az.updateMatrixWorld(true);const nodes=[];\n   Az.children.forEach((n,i)=>walk(n,[i],true,nodes,endpoint,mode===\"land\"));\n   const rootMin=_i(A,Az);\n   frames.push({mode,t,actual:BC(),air:vz,sea:vT,dive:rr,bike:DB,sourceProgress:gB.models.get(id)?.progress??null,min:Number.isFinite(rootMin)?rootMin:null,nodes});\n }\n function stableLand(){to();DB=false;for(let i=0;i<240;i++)wB(1/60,false);}\n try{\n   cC.id=id;Az.position.set(0,0,0);Az.quaternion.identity();stableLand();\n   // Inventory the initial hidden/visible geometry once so newly revealed geometry can be compared.\n   function inventory(node,path){const g=node.geometry;if(g&&!geometryCache.has(g.uuid))geometryInfo(node,path,true);node.children.forEach((n,i)=>inventory(n,[...path,i]));}\n   Az.children.forEach((n,i)=>inventory(n,[i]));\n   frame(\"land\",0,true);\n   const modes=[\"air\",\"sea\",\"dive\",...([\"fractal01\",\"aconcept95\",\"morphis01\"].includes(id)?[\"bike\"]:[])];\n   for(const mode of modes){\n     stableLand();\n     const duration=spec.duration;\n     const sampleFrames=new Set([0,15,30,60,120,180,240,360,600,Math.round(duration*60)]);\n     const total=Math.max(600,Math.ceil(duration*60)+120);\n     for(let i=0;i<=total;i++){\n       const t=i/60;\n       if(mode===\"air\"){wz=Math.min(1,t/duration);vz=qz(wz);zz=0;Tz=1;gz=wz<1;}\n       else if(mode===\"sea\"){vT=true;rr=false;}\n       else if(mode===\"dive\"){vT=true;rr=true;}\n       else if(mode===\"bike\"){DB=true;}\n       wB(i===0?0:1/60,false);\n       if(sampleFrames.has(i)||i===total)frame(mode,t,i===total);\n     }\n     // Also capture return to land for completeness; exact source wB state transition, not gameplay physics.\n     if(mode===\"air\"){gz=false;}\n     stableLand();frame(\"land-return-\"+mode,total/60,true);\n   }\n }finally{cC.id=originalState.id;Az.position.copy(originalState.position);Az.quaternion.copy(originalState.rotation);to();DB=false;for(let i=0;i<240;i++)wB(1/60,false);Az.updateMatrixWorld(true);}\n union.updateMatrixWorld(true);return {id,spec,root:union.uuid,unionNodes:proxies.size,frames,dynamic,counts};\n }),";
source=source.replace(anchor,capture+anchor);
const patched=gzipSync(Buffer.from(source));
await fs.writeFile(path.join(OUT,"source-proof.json"),JSON.stringify({html_sha256:HTML_SHA,game_sha256:GAME_SHA,fleetModeCapture:true,sourceByteLength:decoded.length,patchedCaptureOnly:true},null,2));
const logs=[], assets=new Map(), failedAssets=[];
const server=http.createServer(async (req,res)=>{
  try{
    const url=new URL(req.url,"http://127.0.0.1");
    if(req.method==="POST"){
      if(!/^\/__capture\/[a-z0-9-]+\/(?:data-[0-9]{4}\.bin|texture-[a-f0-9-]+\.png|scene-manifest\.json|capture-report\.json)$/.test(url.pathname))throw Error("Rejected capture endpoint");
      const [, ,car,filename]=url.pathname.split("/");const target=path.join(OUT,"raw",car,filename);await fs.mkdir(path.dirname(target),{recursive:true});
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
  const state=await page.evaluate(()=>({done:!!window.boot47?.state.done,failed:!!window.boot47?.state.failed,error:String(window.boot47?.state.error||""),car:!!window.boot47?.state.car,fleetModes:!!window.__w159FleetModes}));
  await fs.writeFile(path.join(OUT,"boot-state.json"),JSON.stringify(state,null,2));
  console.log("ORIGINAL_BOOT",JSON.stringify(state));
  await page.screenshot({path:path.join(OUT,"original-runtime.png"),timeout:60000}).catch(e=>logs.push({type:"screenshot",text:String(e)}));
  if(!state.fleetModes)throw Error("Original fleet mode collector not initialized");
  await page.evaluate(()=>{window.__w159Frozen=true});
  const catalog=await page.evaluate(()=>window.__w159FleetModes(null));
  if(catalog.catalog.length!==27||catalog.catalog.some(x=>!x.available))throw Error("Original catalog mismatch");
  await fs.writeFile(path.join(OUT,"catalog.json"),JSON.stringify(catalog));
  await page.addScriptTag({path:path.join(ROOT,"capture_union_browser.js")});
  const summary=[];
  for(const car of catalog.catalog){
    const captured=await page.evaluate(id=>window.__w159FleetModes(id),car.id);
    const rawReport=await page.evaluate(id=>window.__world159Capture(id),car.id);
    if(rawReport.nodes!==captured.unionNodes||rawReport.carRoot!==captured.root)throw Error("Union capture mismatch "+car.id);
    await page.evaluate(()=>{window.__w159ModeUnion=null});
    const bytes=Buffer.from(JSON.stringify(captured));
    const gz=gzipSync(bytes,{level:6});
    await fs.writeFile(path.join(OUT,car.id+".json.gz"),gz);
    const endpoints=captured.frames.filter(x=>x.t===0||x.mode.startsWith("land-return")||x.t>=10);
    const row={id:car.id,unionNodes:captured.unionNodes,rawGeometryBytes:rawReport.rawGeometryBytes,frames:captured.frames.length,modeCount:new Set(captured.frames.map(x=>x.mode)).size,dynamicBytes:captured.counts.dynamicBytes,omitted:captured.counts.omitted,compressedBytes:gz.length,sha256:sha(gz),endpoints:endpoints.map(x=>({mode:x.mode,t:x.t,actual:x.actual,nodes:x.nodes.length,min:x.min}))};
    summary.push(row);console.log("FLEET_MODE_CAPTURE",JSON.stringify(row));
  }
  report=summary;await fs.writeFile(path.join(OUT,"capture-report.json"),JSON.stringify({schema:"W159_U11_MODE_SOURCE_2",summary},null,2));
  if(!state.done||state.failed)throw Error("Partial capture: original boot did not complete");
} catch(e){failed=e;console.error(e)}
finally{
  await fs.writeFile(path.join(OUT,"runtime-logs.json"),JSON.stringify({logs,failedAssets},null,2));
  if(browser)await browser.close();
  await new Promise(ok=>server.close(ok));
}
if(failed)process.exitCode=1;
