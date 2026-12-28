// Exact non-land scalar equations extracted from the pinned Stage207 source (original source variables renamed).
import fs from "node:fs";
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x)),rows=[];
for(const mode of ["Air","Sea","Dive"])for(const flight of (mode==="Air"?[.05,.29,.31,.4,.41,1]:[0]))for(const speed of [-12,-4,0,3,12,51.3])for(const pedal of [-1,-.3,0,.5,1])for(const brake of [false,true])for(const dt of [1/60,1/30,.1]){
 const T=pedal,vz=flight,vT=mode==="Sea"||mode==="Dive",rr=mode==="Dive",r=pedal*.9,w=dt;
 const C=T*(vz>.3?185:rr?T<0?11:24:vT?T<0?14:35:110)/3.6,B=vz>.3?20:vT?4:14;
 let oz=speed;oz+=clamp(C-oz,-B*w,B*w);if(brake)oz*=Math.max(0,1-5*w);if(vT&&!T)oz*=Math.exp(-.7*w);
 const I=rr?.86:clamp(Math.abs(oz)/8,0,1),turn=-r*(vz>.4?.75:1.28)*w*I*(oz<0?-1:1);
 rows.push([mode,flight,speed,pedal,brake,dt,oz,turn]);
}
const vertical=[];
for(const y of [-50,-5,.666,4,50,178])for(const v of [-18,-4,0,4,18])for(const lift of [-1,0,1])for(const dt of [1/60,.1]){
 let ez=v+(23*lift-1.25*v)*dt;
 let air=clamp(Math.max(y+(ez+.18)*dt,1.82),.05,180);
 let buoy=v+(31*(.066+.6+.042*Math.sin(2.4*1.25)-y)-11.2*v)*dt;
 let floating=Math.max(-30+.48,y+buoy*dt);
 let dive=lift*(lift<0?2.8:3.45)+(v-lift*(lift<0?2.8:3.45))*Math.exp(-4.3*dt);
 let depth=clamp(y+dive*dt,Math.min(.066+.61,Math.max(-30+2.43*1.298+.16,.066-52)),.066+.61);
 vertical.push([y,v,lift,dt,ez,air,buoy,floating,dive,depth]);
}
fs.writeFileSync(process.argv[2],JSON.stringify({rows,vertical}));
