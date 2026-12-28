import fs from 'node:fs';
const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),traffic=JSON.parse(fs.readFileSync(process.argv[3],'utf8'));
const tE={current:null,progress:{}},ME={enabled:false,level:0,quiet:0,car:null,clock:0,signature:null};
let Yj=0, mode='land', Az={position:{}},jz=0,oz=0;
const aE=()=>mode,nE=()=>tE.current?tE.current.route.points[tE.current.index]:null,
E=()=>({textContent:''}),localStorage={setItem(){}},iE='test';
const uj=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
const Fj=traffic.approaches.map(a=>({...a,signal:{...traffic.signals[a.signal],state:{x:'green',z:'green'}}}));
let zo=[];
function eo(A,P){const D=Math.sin(P),v=Math.cos(P);let g=null,w=55;for(const P of Fj){const z=P.x-A.x,T=P.z-A.z,j=z*P.dx+T*P.dz;j>=-1&&j<w&&D*P.dx+v*P.dz>=.78&&Math.abs(z*P.dz-T*P.dx)<.52*P.width&&(g=P,w=j)}return g}
function bE(A){ME.enabled&&"land"===aE()&&(ME.level=Math.min(3,Math.max(A,ME.level)),ME.quiet=0)}
function activity(A){const P=tE.current;if(!P)return;null!==P.start&&(P.elapsed+=A);const D=nE(),v=Az.position.y,g=aE()===P.route.mode;if(g&&Math.hypot(Az.position.x-D.x,Az.position.z-D.z)<D.r&&(null===D.y||Math.abs(v-D.y)<=Math.min(14,D.r))&&(null===P.start&&(P.start=Yj,P.elapsed=0),P.index++,P.index>=P.route.points.length)){const A=tE.progress[P.route.id]||{best:null,completed:0,reward:0},D=null===A.best?P.elapsed:Math.min(A.best,P.elapsed);tE.progress[P.route.id]={best:D,completed:A.completed+1,reward:A.reward+P.route.reward};try{localStorage.setItem(iE,JSON.stringify({version:1,results:tE.progress}))}catch(A){}return E("challengeText62").textContent="完了 "+P.elapsed.toFixed(2)+"秒 · ベスト "+D.toFixed(2)+"秒",void(tE.current=null)}}
function police(A){if(!ME.enabled)return;const P=Az.position;if(ME.quiet+=A,ME.clock+=A,ME.clock>=.18){if(ME.clock=0,"land"===aE()){const A=eo(P,jz);if(A){const D=A.signal.name+A.axis+A.sign,v=(A.x-P.x)*A.dx+(A.z-P.z)*A.dz;v>-1&&v<1.6&&oz>3&&"red"===A.signal.state[A.axis]&&ME.signature!==D&&(ME.signature=D,bE(Math.max(2,ME.level+1)))}else ME.signature=null;A&&oz>21&&0===ME.level&&bE(1)}const A=ME.car;ME.level&&(!A||!zo.includes(A)||uj(A.pose,P)>160)&&(ME.car=zo.filter(A=>uj(A.pose,P)>12&&uj(A.pose,P)<140).sort((A,D)=>uj(A.pose,P)-uj(D.pose,P))[0]||null),ME.quiet>24&&ME.level&&(ME.level--,ME.quiet=0,ME.level||(ME.car=null));}}
const records=[];
for(const raw of d.catalog){
 const route={...raw,points:raw.points.map(p=>({...p,y:p.hasAltitude?p.y:null}))};
 for(let repeat=0;repeat<2;repeat++){
  tE.current={route,index:0,start:null,elapsed:0};records.push({action:'start',id:route.id});
  const step=(dt,m,x,y,z)=>{Yj+=dt;mode=m;Az.position={x,y,z};activity(dt);records.push({action:'tick',dt,mode:m,x,y,z,index:tE.current?.index??-1,elapsed:tE.current?.elapsed??null,started:tE.current?.start!=null,result:tE.progress[route.id]??null,id:route.id})};
  for(let i=0;i<route.points.length;i++){const p=route.points[i],y=p.y??.69;
   step(.23,route.mode==='air'?'land':'air',p.x,y,p.z);step(.1,route.mode,p.x+p.r+.01,y,p.z);
   if(p.y!==null)step(.12,route.mode,p.x,y+Math.min(14,p.r)+.01,p.z);
   step(repeat?.7:1.1,route.mode,p.x,y,p.z);
  }
 }
}
const caseRows=[];
const a=Fj.find(a=>Math.abs(a.dx)>0.9||Math.abs(a.dz)>0.9),heading=Math.atan2(a.dx,a.dz);
// Recreate source signal clocks independently, matching the original dj() rules used in U06.
function signals(t){for(const v of Fj){const s=v.signal,h=s.period/2,p=((t+s.offset)%s.period+s.period)%s.period,axis=p<h?'x':'z',local=p%h;for(const ax of ['x','z'])s.state[ax]=ax!==axis||local>=h-1?'red':local<h-4?'green':'yellow';}}
let t=0;while(t<1000){signals(t);if(a.signal.state[a.axis]==='red')break;t+=.2;}
const center={x:a.x-.5*a.dx,z:a.z-.5*a.dz};zo=[{id:0,pose:{x:center.x+30,z:center.z}},{id:1,pose:{x:center.x+60,z:center.z}},{id:2,pose:{x:center.x+8,z:center.z}}];
const setup={center,heading,time:t,cars:zo,approach:a.id};
ME.enabled=true;
function pt(dt,m,x,z,yaw,speed,raise=0){mode=m;Az.position={x,z};jz=yaw;oz=speed;if(raise)bE(raise);police(dt);caseRows.push({dt,mode:m,x,z,yaw,speed,raise,level:ME.level,target:ME.car?.id??-1});}
pt(.2,'land',center.x,center.z,heading,5);
pt(.2,'land',center.x,center.z,heading,5);
pt(.2,'land',center.x+500,center.z+500,heading,0);
pt(.2,'land',center.x,center.z,heading,5);
for(let i=0;i<130;i++)pt(.2,'air',center.x,center.z,heading,0);
for(let i=0;i<260;i++)pt(.2,'land',center.x+500,center.z+500,heading,0);
pt(.2,'land',center.x,center.z,heading,0,1);
fs.writeFileSync(process.argv[4],JSON.stringify({records,setup,caseRows}));
