import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import {parse} from 'acorn';
const base='https://pokky0310.github.io/deft-lamington-082597/';
const sha=b=>createHash('sha256').update(b).digest('hex');
async function get(url){const r=await fetch(url,{signal:AbortSignal.timeout(120000)});if(!r.ok)throw Error(r.status+' '+url);return Buffer.from(await r.arrayBuffer());}
const [h,g]=await Promise.all([get(base+'world159-preview.html'),get(base+'world159-game-mobile.js.gz?v=207')]);
const gameRaw=gunzipSync(g),game=gameRaw.toString('utf8'),html=h.toString('utf8');
if(sha(h)!=='0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d'||sha(gameRaw)!=='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4')throw Error('Stage207 source hash changed');
const entries=[];
function record(kind,label,source,offset=0){
 const row={kind,label,offset,length:source.length,sha256:sha(Buffer.from(source)),source};entries.push(row);
 for(let i=0;i<source.length;i+=2600)console.log('U14_EVIDENCE',JSON.stringify({kind,label,offset,fragmentOffset:i,source:source.slice(i,i+2600)}));
}
function contexts(data,label,needle,before=500,after=1000,max=16){
 let i=-1,k=0;while((i=data.indexOf(needle,i+1))>=0){if(k++>=max)break;let start=Math.max(0,i-before);record(label,needle,data.slice(start,i+needle.length+after),start);}
 console.log('U14_MATCH',label,needle,k);
}
// Exact input-state usage: include tick call sites, mouse/touch pointer paths and reset.
for(const needle of ['fT.yaw','fT.pitch','fT.lift','fT.turnRate','RT.vertical','viewSteering117','spawn145','p4RaceStart'])contexts(game,'game',needle,440,740,24);
for(const needle of ['spawn145','world120Residence','createWorldNextEnvironment(THREE','water:','time:()=>','changeTime:','historyMenu118'])contexts(html,'html',needle,360,680,8);
// Extract narrowly targeted declarations from the actual game (including duplicates, identified by offset).
const tree=parse(game,{ecmaVersion:'latest',sourceType:'module'}),names=new Set(['RE','si','Qi','tt','ct','fI','wj','jj','KT','VT','XT','zT','Vz']);
function walk(n){
 if(!n||typeof n!=='object')return;
 if(n.type==='FunctionDeclaration'&&names.has(n.id?.name)&&n.start>19000000){
  const code=game.slice(n.start,n.end);
  if(code.length<=30000)record('function',n.id.name,code,n.start);else console.log('U14_LONG_FUNCTION',n.id.name,n.start,code.length,sha(Buffer.from(code)));
 }
 for(const [k,v] of Object.entries(n))if(k!=='start'&&k!=='end'&&k!=='loc'){if(Array.isArray(v))for(const x of v)walk(x);else if(v&&typeof v==='object')walk(v);}
}
walk(tree);
// Identify the exact inline source blocks needed for the slideshow and environment integration.
const inline=[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
for(const [i,m] of inline.entries()){
 if(/\bsrc\s*=|importmap|application\/json/.test(m[1]))continue;
 const js=m[2];
 if(js.includes('historyMenu118')||js.includes('spawn145')||js.includes('createWorldNextEnvironment(')){
  const row={index:i,length:js.length,sha256:sha(Buffer.from(js)),history:js.includes('historyMenu118'),reset:js.includes('spawn145'),environment:js.includes('createWorldNextEnvironment(')};
  console.log('U14_INLINE_INDEX',JSON.stringify(row));
  if(js.length<=26000)record('inline',String(i),js,m.index);
  else if(js.includes('historyMenu118')) {
   const refs=[...js.matchAll(/["'`]([^"'`\r\n]{1,200}\.(?:png|jpe?g|webp|avif|mp4)(?:\?[^"'`\r\n]{0,80})?)["'`]/gi)].map(x=>x[1]);
   console.log('U14_HISTORY_ASSET_REFS',JSON.stringify([...new Set(refs)].slice(0,250)));
  }
 }
}
await fs.mkdir('u14-source-evidence',{recursive:true});
await fs.writeFile('u14-source-evidence/source.json',JSON.stringify({schema:'W159_U14_SOURCE_EVIDENCE_1',htmlSha:sha(h),gameSha:sha(gameRaw),entries},null,2));
console.log('U14_SOURCE_EVIDENCE_PASS',entries.length);
