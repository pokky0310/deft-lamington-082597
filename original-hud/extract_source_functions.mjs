import fs from "node:fs/promises";
import {createHash} from "node:crypto";
import {gunzipSync} from "node:zlib";
import * as acorn from "acorn";
const base="https://pokky0310.github.io/deft-lamington-082597/";
const sha=b=>createHash("sha256").update(b).digest("hex");
async function get(url){const r=await fetch(url,{signal:AbortSignal.timeout(120000)});if(!r.ok)throw Error(r.status+" "+url);return Buffer.from(await r.arrayBuffer());}
const [htmlRaw,gzip]=await Promise.all([get(base+"world159-preview.html"),get(base+"world159-game-mobile.js.gz?v=207")]);
const gameRaw=gunzipSync(gzip);
if(sha(htmlRaw)!=="0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d"||sha(gameRaw)!=="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4")throw Error("Pinned original Stage207 source mismatch");
const html=htmlRaw.toString("utf8"),game=gameRaw.toString("utf8");
const scripts=[...html.matchAll(/<script\b[^>]*\bsrc\s*=\s*["']([^"']+)["'][^>]*>/gi)].map(m=>m[1]);
console.log("SOURCE_SCRIPT_LIST",JSON.stringify(scripts));
const sources=[];
for(const x of scripts){const u=new URL(x,base);if(!u.href.startsWith(base)||!/\.(?:m?js)(?:\.gz)?$/i.test(u.pathname)||/world159-game|three|vendor|loader|fflate|draco|meshopt/i.test(u.pathname))continue;
 try{const raw=await get(u);const bytes=/\.gz$/i.test(u.pathname)?gunzipSync(raw):raw;let text=bytes.toString("utf8");sources.push({url:u.href,sha256:sha(bytes),text});console.log("SOURCE_LINKED_SCRIPT",JSON.stringify({url:u.href,bytes:bytes.length,sha256:sha(bytes),p4:text.includes("p4-")}));}catch(e){console.log("SOURCE_LINKED_SCRIPT_ERROR",u.href,String(e));}
}
// Inline JS is also part of the hash-pinned source HTML.
for(const [i,m] of [...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)].entries()){if(/\bsrc\s*=/.test(m[1])||/importmap|application\/json/.test(m[1])||!m[2].trim())continue;const text=m[2];sources.push({url:"pinned-inline-"+i,sha256:sha(Buffer.from(text)),text});}
const functions=["aE","BC","to","qz","AT","wT","ar","Vz","zT","cT","iT","wj","jj","XT","KT","VT","wB"];
const tree=acorn.parse(game,{ecmaVersion:"latest",sourceType:"module"});
const found=[];
const wanted=new Set(functions);
function walk(n){if(!n||typeof n!=="object")return;
 if(n.type==="FunctionDeclaration"&&wanted.has(n.id?.name)){const code=game.slice(n.start,n.end);found.push({name:n.id.name,start:n.start,end:n.end,code});console.log("SOURCE_FUNCTION",JSON.stringify({name:n.id.name,bytes:code.length,code:code.length<=7000?code:code.slice(0,3500)+" ... "+code.slice(-2000)}));}
 for(const [k,v] of Object.entries(n))if(k!=="start"&&k!=="end"&&k!=="loc"){if(Array.isArray(v))for(const i of v)walk(i);else if(v&&typeof v==="object")walk(v);}
}
walk(tree);
const env=[];
for(const s of sources){const words=["p4-weather","p4-time","p4-water","p4-effects","p4-camera","p4-auto","p4RaceStart","p4-volume","p4-","weather","sandstorm","timeOfDay"];const hits=[];for(const id of words){let i=-1,k=0;while((i=s.text.indexOf(id,i+1))!==-1){if(k++>=8)break;hits.push({id,index:i,context:s.text.slice(Math.max(0,i-300),i+id.length+700)});}}
 if(hits.length){env.push({url:s.url,sha256:s.sha256,text:s.text,hits});for(const h of hits.filter(x=>x.id.startsWith("p4")).slice(0,15))console.log("SOURCE_ENV_CONTEXT",JSON.stringify({url:s.url,...h}));}
}
await fs.mkdir("original-function-audit-results",{recursive:true});
await fs.writeFile("original-function-audit-results/functions.json",JSON.stringify({schema:"W159_U13_SOURCE_FUNCTIONS_1",found,externalScripts:scripts,env},null,2));
console.log("SOURCE_FUNCTION_AUDIT_PASS",found.length,"functions",env.length,"linked or inline environment scripts");
