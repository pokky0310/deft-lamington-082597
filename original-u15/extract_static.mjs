import fs from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
const base='https://pokky0310.github.io/deft-lamington-082597/';
const sha=b=>createHash('sha256').update(b).digest('hex');
async function get(url){const r=await fetch(url,{signal:AbortSignal.timeout(120000)});if(!r.ok)throw Error(r.status+' '+url);return Buffer.from(await r.arrayBuffer());}
const [h,g]=await Promise.all([get(base+'world159-preview.html'),get(base+'world159-game-mobile.js.gz?v=207')]);const raw=gunzipSync(g),html=h.toString(),game=raw.toString();
if(sha(h)!=='0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d'||sha(raw)!=='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4')throw Error('original source hash changed');
const rows=[];
function record(kind,label,source,offset=0){
 rows.push({kind,label,offset,source});for(let i=0;i<source.length;i+=2200)console.log('U15_STATIC',JSON.stringify({kind,label,offset,part:i,source:source.slice(i,i+2200)}));
}
function contexts(str,kind,needle,pre=500,post=800,minimum=0,limit=20){let n=0,i=minimum-1;while((i=str.indexOf(needle,i+1))>=0&&n++<limit){let at=Math.max(i-pre,0),s=str.slice(at,i+needle.length+post);record(kind,needle,s,at);}console.log('U15_MATCH',kind,needle,n);}
for(const needle of ['createWorldNextEnvironment','dQ={','dQ.value',':dQ','RB.children','fB.factory','Vz=','Vz(','Mz=','Mz.','function pI','function mI'])contexts(game,'game',needle,550,1350,19000000,12);
for(const needle of ['Bt=','studio_','function ri','function it','setSize(','uI.fov','uI.aspect','dQ'])contexts(game,'capture',needle,750,1800,25524500,12);
const template=[...html.matchAll(/<template\b[^>]*id=["']historySlides118["'][^>]*>([\s\S]*?)<\/template>/gi)];
if(template.length!==1)throw Error('history template anchor mismatch');
const historyTemplate=template[0][1];record('history','template',historyTemplate.replace(/[A-Za-z0-9+/=]{300,}/g,x=>'[embedded bytes '+x.length+']'),template[0].index);
await fs.mkdir('u15-static-results',{recursive:true});await fs.writeFile('u15-static-results/history-template.html',historyTemplate);
const scripts=[...html.matchAll(/<script\b([^>]*)>([\s\S]*?)<\/script>/gi)];
for(const [i,m] of scripts.entries()){
 const src=m[2];if(!src.includes('historyMenu118')||!src.includes('function dismiss'))continue;
 const clean=src.replace(/[A-Za-z0-9+/=]{300,}/g,x=>'[embedded bytes '+x.length+']');
 record('history','script-'+i,clean,m.index);
 const data=[...src.matchAll(/data:image\/([a-z0-9.+-]+);base64,([A-Za-z0-9+/=]+)/gi)];
 console.log('U15_HISTORY_EMBEDDED',JSON.stringify(data.map((x,j)=>({j,kind:x[1],size:Buffer.from(x[2],'base64').length,sha256:sha(Buffer.from(x[2],'base64'))}))));
 await fs.mkdir('u15-static-results/embedded',{recursive:true});
 for(const [j,x] of data.entries())await fs.writeFile('u15-static-results/embedded/'+j+'.'+(x[1]==='jpeg'?'jpg':x[1].replace(/[^a-z0-9]/gi,'')),Buffer.from(x[2],'base64'));
 await fs.writeFile('u15-static-results/history-source.js',src);
}
await fs.mkdir('u15-static-results',{recursive:true});await fs.writeFile('u15-static-results/evidence.json',JSON.stringify(rows,null,2));
console.log('U15_STATIC_PASS',rows.length);
