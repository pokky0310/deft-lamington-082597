// Extracted verbatim behavioral functions from user-owned Stage207 mobile source.
import fs from "node:fs";
const lj=(A,P)=>(A%P+P)%P,mj=(A,P,D)=>Math.min(D,Math.max(P,A)),uj=(A,P)=>Math.hypot(A.x-P.x,A.z-P.z);
const ME={car:null,level:0};
function Nj(A,P){P=lj(P,A.length);let D=1,v=A.points.length-1;for(;D<v;){const g=D+v>>1;A.points[g].s<=P?D=g+1:v=g}const g=A.points[D-1],w=A.points[D],z=(P-g.s)/(w.s-g.s);return{x:g.x+(w.x-g.x)*z,z:g.z+(w.z-g.z)*z,yaw:Math.atan2(w.x-g.x,w.z-g.z)}}function Xj(A,P){const D=P.x-A.x,v=P.z-A.z;if(D*D+v*v>21.5)return!1;const g=Math.sin(A.yaw),w=Math.cos(A.yaw),z=Math.sin(P.yaw),T=Math.cos(P.yaw);for(const[A,P]of[[g,w],[w,-g],[z,T],[T,-z]]){const j=2.06*(Math.abs(A*g+P*w)+Math.abs(A*z+P*T))+.88*(Math.abs(A*w-P*g)+Math.abs(A*T-P*z));if(Math.abs(A*D+P*v)>=j)return!1}return!0}function Po(A,P){return A.stops.find(D=>{const v=lj(P-D.s,A.length);return v>.002&&v<D.clear})}function dj(A,P){const D=A.period/2,v=lj(P+A.offset,A.period),g=v<D?"x":"z",w=v%D;return{x:"red",z:"red",...w<D-1?{[g]:w<D-4?"green":"yellow"}:{}}}
const originalStep=function(A,P,D){const v=new Map,g=new Map,w=new Map;function z(A,P){const D=Math.floor(P.x/5)+","+Math.floor(P.z/5);let v=g.get(D);v||(v=[],g.set(D,v)),v.push({car:A,pose:P})}for(const P of A){let A=v.get(P.route);A||(A=[],v.set(P.route,A)),A.push({car:P,s:P.s}),z(P,P.pose);const D=Po(P.route,P.s);D&&w.set(D.key,P)}for(const T of A){const A=v.get(T.route);let j=1/0,o=null,e=T.s;for(const P of A)P.car!==T&&(j=Math.min(j,Math.max(0,lj(P.s-T.s,T.route.length)-6)));for(const P of T.route.stops){const v=lj(P.s-T.s,T.route.length);if(v>35)continue;const g=P.approach.signal.state[P.approach.axis],z=w.get(P.key),e=!A.some(A=>A.car!==T&&lj(A.s-P.s,T.route.length)<P.clear+6);if(z&&z!==T||!e){j=Math.min(j,v);continue}const s="yellow"===g&&T.yellowStop!==P&&v<T.v*T.v/8.8+T.v*D;"green"===g||s||T.committed===P?("green"===g&&(T.committed=null,T.yellowStop===P&&(T.yellowStop=null)),s&&(T.committed=P),(!o||v<o.distance)&&(o={stop:P,distance:v})):("yellow"===g&&(T.yellowStop=P),j=Math.min(j,v))}if(P){const A=P.x-T.pose.x,D=P.z-T.pose.z,v=A*Math.sin(T.pose.yaw)+D*Math.cos(T.pose.yaw),g=A*Math.cos(T.pose.yaw)-D*Math.sin(T.pose.yaw);v>0&&Math.abs(g)<2.6&&(j=Math.min(j,Math.max(0,v-5.2)))}const s=Math.min(ME.car===T&&ME.level?12:9,Math.sqrt(8.8*j));T.v=mj(s,Math.max(0,T.v-4.4*D),T.v+2.1*D);let Q=Math.min(j,T.v*D),r=Nj(T.route,e+Q);const C=A=>Xj(r,A)&&(!Xj(T.pose,A)||uj(r,A)<uj(T.pose,A)),B=Math.floor(r.x/5),I=Math.floor(r.z/5);let t=!1;for(let A=-1;A<=1&&!t;A++)for(let P=-1;P<=1&&!t;P++){const D=g.get(B+P+","+(I+A));t=Boolean(D?.some(A=>A.car!==T&&C(A.pose)))}(t||P&&uj(r,P)<4.2&&uj(r,P)<uj(T.pose,P))&&(Q=0,r=T.pose),Q<T.v*D-1e-4&&(T.v=Q/D),o&&Q>o.distance+.001&&w.set(o.stop.key,T),T.s=lj(e+Q,T.route.length),T.committed&&lj(T.committed.s-T.s,T.route.length)>40&&(T.committed=null),T.pose=r,z(T,r)}};

const data=JSON.parse(fs.readFileSync(process.argv[2],"utf8"));
for(const a of data.approaches)a.signal=data.signals[a.signal];
for(const r of data.routes)for(const t of r.stops)t.approach=data.approaches[t.approach];
function init(count){
 const cars=[];
 for(const c of data.cars.slice(0,count)){
  const route=data.routes[c.route];let s=lj(c.spawn,route.length),pose=Nj(route,s);
  for(let n=0;n<140&&(Po(route,s)||cars.some(a=>Xj(pose,a.pose)||a.route===route&&Math.min(lj(a.s-s,route.length),lj(s-a.s,route.length))<6));n++){s=lj(s+3.17,route.length);pose=Nj(route,s)}
  cars.push({id:c.id,route,s,pose,v:0,committed:null,yellowStop:null});
 }return cars;
}
const tests=[];
for(const [count,x,z,radius] of [[18,-500,125,287],[150,-500,125,500],[150,900,-250,500],[150,0,0,5000]]){
 const cars=init(count),frames=[];let time=0;
 for(let i=0;i<360;i++){
  time+=.1;for(const s of data.signals)s.state=dj(s,time);
  let player=i>=100&&i<180?{x:x+10,z:z+12}:null;
  originalStep(cars.filter(c=>(c.pose.x-x)**2+(c.pose.z-z)**2<radius*radius),player,.1);
  if(i%6===0||i===359)frames.push({i,cars:cars.map(c=>[c.s,c.v,c.pose.x,c.pose.z,c.pose.yaw]),signals:data.approaches.map(a=>a.signal.state[a.axis])});
 }
 tests.push({count,x,z,radius,frames});
}
fs.writeFileSync(process.argv[3],JSON.stringify(tests));
console.log("SOURCE_ORACLE",tests.reduce((n,t)=>n+t.frames.length*t.count,0),"vehicle samples");
