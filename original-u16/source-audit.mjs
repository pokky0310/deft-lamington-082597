import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
const base='https://pokky0310.github.io/deft-lamington-082597/';
const get=async u=>{const r=await fetch(base+u,{signal:AbortSignal.timeout(90000)});if(!r.ok)throw Error(r.status);return Buffer.from(await r.arrayBuffer());};
const sha=x=>createHash('sha256').update(x).digest('hex');
const [h,g]=await Promise.all([get('world159-preview.html'),get('world159-game-mobile.js.gz?v=207')]);
const raw=gunzipSync(g),s=raw.toString(),html=h.toString();
if(sha(h)!=='0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d'||sha(raw)!=='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4')throw Error('source mismatch');
function out(label,at,src){for(let i=0;i<src.length;i+=1900)console.log('U16_SOURCE '+JSON.stringify({label,at,part:i,source:src.slice(i,i+1900)}));}
const end=s.indexOf('const dQ={value:.63}');if(end<0)throw Error('water anchor missing');out('waterShader',end-13000,s.slice(end-13000,end+200));
function find(q,pre,post,min=19000000,max=20){let i=min-1,n=0;while((i=s.indexOf(q,i+1))>=0&&n++<max)out(q,i,s.slice(i-pre,i+q.length+post));}
for(const q of ['=dQ','waterQuality63','waterDetail63','function Hz','Hz=','roofOpen','roof117','roofToggle','FullOpenRoadsterRoof','bodyRoof','BodyRoofPanel','waterQuality','waterMaterial'])find(q,400,900);
for(const q of ['function qz(', 'qz=', 'az=A.MathUtils', 'az+=', 'az=', 'function Kz('])find(q,250,500,0,14);
const m=html.match(/<script[^>]*>\s*\/\/ Bundled from WORLD118_HISTORY.js([\s\S]*?)<\/script>/);if(!m)throw Error('history script');const boot=m[1].replace(/[A-Za-z0-9+/=]{300,}/g,'[embedded source image]');out('boot',0,boot);
console.log('WORLD159_U16_SOURCE_PASS');
