import {createHash} from 'node:crypto';
import {gunzipSync} from 'node:zlib';
import fs from 'node:fs/promises';
const url='https://pokky0310.github.io/deft-lamington-082597/world159-game-mobile.js.gz?v=207';
const response=await fetch(url,{signal:AbortSignal.timeout(120000)});if(!response.ok)throw Error('source download '+response.status);
const bytes=gunzipSync(Buffer.from(await response.arrayBuffer()));
if(createHash('sha256').update(bytes).digest('hex')!=='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4')throw Error('original source hash changed');
const js=bytes.toString('utf8');
function fragment(start,end){let i=js.indexOf(start);if(i<0||js.indexOf(start,i+1)>=0)throw Error('source anchor missing or ambiguous '+start);let j=js.indexOf(end,i+start.length);if(j<0||j-i>1600)throw Error('source boundary missing');return js.slice(i,j);}
const input=fragment('fT.yaw=ZT((fT.yaw??jz)-w*D);','return}if(M||!vT');
const motion=fragment('fT.turnRate=A.MathUtils.damp(fT.turnRate,T,24,w);','(!vT||Math.abs(j)<1e-4');
const releaseText='function VT(){fT.lift=0,RT.x=RT.y=0,RT.vertical=!1}';
const resetText='function KT(){fT.yaw=null,fT.pitch=0,fT.turnRate=0,JT=!1,VT()}';
if(!js.includes(releaseText)||!js.includes(resetText))throw Error('source release/reset mismatch');
const inputFn=new Function('fT','RT','jz','w','z','D','ST','NT','ZT','JQ',input);
const motionFn=new Function('fT','T','w','z','jz','A','ZT',motion+'return o;');
const releaseFn=new Function('fT','RT',releaseText+';VT();');
const resetFn=new Function('fT','RT',releaseText+';'+resetText+';let JT=false;KT();');
const wrap=x=>Math.atan2(Math.sin(x),Math.cos(x)),clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
const A={MathUtils:{damp:(x,y,l,dt)=>x+(y-x)*(1-Math.exp(-l*dt))}};
const rows=[];let yaw=0,fT={yaw:null,pitch:0,turnRate:0,lift:0},RT={x:0,y:0,vertical:false};
function item(op,params={}){
 const cmd={op,...params};let result=yaw;
 if(op==='reset'){resetFn(fT,RT);yaw=params.yaw;}
 if(op==='drag'){const {dx,dy,touch,width,sensitivity,pitchGain,deadzone,invertX,invertY}=params;const d=clamp(sensitivity,1,20)*(touch?Math.PI/(6*Math.max(360,width)):.00115);inputFn(fT,RT,yaw,dx*(invertX?-1:1),dy*(invertY?-1:1),d,clamp(pitchGain,20,100),clamp(deadzone,6,42),wrap,clamp);}
 if(op==='release')releaseFn(fT,RT);
 if(op==='manual'){yaw=wrap(yaw+params.delta);if(fT.yaw!==null)fT.yaw=wrap(fT.yaw+params.delta);}
 if(op==='step'&&fT.yaw!==null){const z=wrap(fT.yaw-yaw),T=clamp(11*z,-params.rate,params.rate);yaw=motionFn(fT,T,params.dt,z,yaw,A,wrap);}
 if(op==='lift')result=params.held?clamp(params.explicit,-1,1):fT.lift;else result=yaw;
 rows.push({...cmd,expected:{yaw,target:fT.yaw,pitch:fT.pitch,turnRate:fT.turnRate,lift:fT.lift,x:RT.x,y:RT.y,vertical:RT.vertical,result}});
}
for(let i=0;i<24;i++){
 item('reset',{yaw:i%2?3.13:-3.13});
 let p={touch:i%2===1,width:i%3?844:320,sensitivity:1+i%20,pitchGain:20+i*3,deadzone:6+i%37,invertX:i%4===0,invertY:i%3===0};
 for(const [dx,dy] of [[22,1],[1,3],[0,9],[-3,23],[0,70],[-20,-150],[250,0],[0,300]]){item('drag',{...p,dx,dy});item('step',{dt:1/60,rate:[4.25,3.8,4.35,4.1][i%4]});}
 item('lift',{explicit:-1,held:true});item('lift',{explicit:0,held:true});item('lift',{explicit:1,held:false});
 item('release');item('lift',{explicit:0,held:false});item('manual',{delta:.17});
 for(let j=0;j<10;j++)item('step',{dt:j%2?.1:1/60,rate:[4.25,3.8,4.35,4.1][i%4]});
 item('reset',{yaw:0});
}
await fs.writeFile('original-control-audit/tests/oracle.json',JSON.stringify(rows));
console.log('U14 original pointer+heading source oracle rows',rows.length);
