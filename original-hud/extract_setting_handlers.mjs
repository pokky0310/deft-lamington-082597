import fs from "node:fs/promises";
import {createHash} from "node:crypto";
import {gunzipSync} from "node:zlib";
const BASE="https://pokky0310.github.io/deft-lamington-082597/";
const hashes={html:"0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d",game:"e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"};
const sha=b=>createHash("sha256").update(b).digest("hex");
async function get(url){const r=await fetch(url,{signal:AbortSignal.timeout(120000)});if(!r.ok)throw Error(r.status+" "+url);return Buffer.from(await r.arrayBuffer());}
const [html,gzip]=await Promise.all([get(BASE+"world159-preview.html"),get(BASE+"world159-game-mobile.js.gz?v=207")]);const game=gunzipSync(gzip);
if(sha(html)!==hashes.html||sha(game)!==hashes.game)throw Error("Pinned original Stage207 source mismatch");
const source={html:html.toString("utf8"),game:game.toString("utf8")};
const ids=["p4-weather","p4-time","p4-water","p4-effects","p4-camera","p4-auto","p4RaceStart","p4-volume","viewSteering117","pitchSense118","pitchDead118","buildingCollision118","reset117","roof117","photo117","captureStart59","compareSettings61","historyMenu118","trafficDebug55","debugToggle62","autoCam","cameraX83","cameraY83","sensitivity","quality","layoutOpen43","apWalkCamera159","apSettingsDock38"];
const results=[];
for(const id of ids){
 const hits=[];
 for(const [file,text] of Object.entries(source)){
   let i=-1,n=0;
   while((i=text.indexOf(id,i+1))!==-1){n++;if(hits.length<35){const start=Math.max(0,i-500),end=Math.min(text.length,i+id.length+850);hits.push({file,index:i,context:text.slice(start,end)});}}
   if(n)console.log("SOURCE_ID_COUNT",id,file,n);
 }
 results.push({id,hits});
 // Context is user software source; output compact strings for independent review.
 for(const h of hits.filter(x=>x.file==="game").slice(0,5))console.log("SOURCE_SETTING_HANDLER",JSON.stringify({id,...h}));
 for(const h of hits.filter(x=>x.file==="html"&&/addEventListener|onchange|onclick|localStorage/.test(x.context)).slice(0,4))console.log("SOURCE_SETTING_HANDLER",JSON.stringify({id,...h}));
}
await fs.mkdir("original-settings-handler-results",{recursive:true});
await fs.writeFile("original-settings-handler-results/source-handlers.json",JSON.stringify({schema:"W159_U13_SETTINGS_HANDLERS_1",hashes,results},null,2));
console.log("SOURCE_HANDLER_AUDIT_PASS",results.length,"original IDs",results.reduce((n,x)=>n+x.hits.length,0),"bounded source contexts");
