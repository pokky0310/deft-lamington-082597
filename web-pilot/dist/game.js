const $=id=>document.getElementById(id),canvas=$('screen'),clamp=(x,a,b)=>Math.max(a,Math.min(b,x)),rad=Math.PI/180;
const gl=canvas.getContext('webgl2',{alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:false,depth:true});
const qs=new URLSearchParams(location.search),qaMode=qs.has('qa');
const state={ready:false,first:true,gender:'male',crouch:false,run:false,jump:false,grounded:false,x:6.4,y:.16,z:-2.4,yaw:0,pitch:0,vy:0,floor:1,moveX:0,moveZ:0,walking:0,elapsed:0,loadedFar:false,LOD:true,draws:0,tris:0,fps:0,frame:0,loadMs:0};
let near=[],far=new Map(),physics,avatar=null,avatarLoading=false,avatarReq=0,noticeTimer=0,frameToken=0,stopped=false;
const key=new Set(),assetRoot=new URL('./assets/',location.href),startTime=performance.now();
function notify(message){$('notice').textContent=message;$('notice').hidden=false;clearTimeout(noticeTimer);noticeTimer=setTimeout(()=>$('notice').hidden=true,1800)}
function err(e){console.error(e);state.ready=false;stopped=true;$('loading').hidden=false;$('loadText').textContent='起動できませんでした。\n'+(e.message||e);$('retry').hidden=false}
$('retry').onclick=()=>location.reload();
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();cancelAnimationFrame(frameToken);err(new Error('描画メモリ不足。再読み込みしてください。'))});
function progress(p,t){$('bar').style.width=p+'%';$('loadText').textContent=Math.round(p)+'%  '+t}
async function fetchBinary(name,onProgress){
 const res=await fetch(new URL(name,assetRoot));if(!res.ok)throw Error(name+' HTTP '+res.status);
 const length=Number(res.headers.get('content-length'))||0;let bytes;
 if(res.body&&onProgress){const reader=res.body.getReader(),parts=[];let sum=0;for(;;){const {value,done}=await reader.read();if(done)break;parts.push(value);sum+=value.byteLength;onProgress(length?sum/length:Math.min(.95,sum/9000000))}bytes=new Uint8Array(sum);let offset=0;for(const p of parts){bytes.set(p,offset);offset+=p.byteLength}}
 else bytes=new Uint8Array(await res.arrayBuffer());
 if(bytes[0]===31&&bytes[1]===139){if(typeof DecompressionStream!=='function')throw Error('Safariを最新の状態にしてください。');return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}
 return bytes.buffer;
}
class Reader{
 constructor(buf){this.b=buf;this.v=new DataView(buf);this.p=0}
 take(n){if(n<0||this.p+n>this.b.byteLength)throw Error('データ破損');const x=this.p;this.p+=n;return x}
 magic(m){let a=new TextDecoder().decode(new Uint8Array(this.b,this.take(8),8));if(a!==m)throw Error('データ形式 '+a)}
 u32(){return this.v.getUint32(this.take(4),true)} i32(){return this.v.getInt32(this.take(4),true)} u16(){return this.v.getUint16(this.take(2),true)} f32(){return this.v.getFloat32(this.take(4),true)}
 string(){let n=this.u16();return new TextDecoder().decode(new Uint8Array(this.b,this.take(n),n))}
 arr(T,n){const off=this.take(T.BYTES_PER_ELEMENT*n);if(off%T.BYTES_PER_ELEMENT===0)return new T(this.b,off,n);return new T(this.b.slice(off,off+T.BYTES_PER_ELEMENT*n))}
 align(){this.take((4-this.p%4)%4)} done(){if(this.p!==this.b.byteLength)throw Error('余分なデータ')}
}
function shader(type,s){const h=gl.createShader(type);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(h));return h}
function program(v,f){let p=gl.createProgram();gl.attachShader(p,shader(gl.VERTEX_SHADER,v));gl.attachShader(p,shader(gl.FRAGMENT_SHADER,f));gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p}
let houseProg,avatarProg,hu,au;
function initGL(){
 if(!gl)throw Error('WebGL2を利用できません。別のSafari/Chromeで開いてください。');
 houseProg=program(`#version 300 es
 layout(location=0) in vec3 q;layout(location=1) in vec4 color;uniform vec3 lo,sc;uniform mat4 vp;out lowp vec4 c;void main(){c=color;gl_Position=vp*vec4(lo+q*sc,1.);}`,
 `#version 300 es
 precision mediump float;in lowp vec4 c;out vec4 frag;void main(){frag=c;}`);
 hu={};for(const n of ['lo','sc','vp'])hu[n]=gl.getUniformLocation(houseProg,n);
 avatarProg=program(`#version 300 es
 layout(location=0) in vec3 pos;layout(location=1) in vec2 uv;uniform mat4 vp;uniform vec3 root;uniform float yaw;out vec2 t;void main(){float c=cos(yaw),s=sin(yaw);vec3 p=vec3(c*pos.x+s*pos.z,pos.y,-s*pos.x+c*pos.z)+root;t=uv;gl_Position=vp*vec4(p,1.);}`,
 `#version 300 es
 precision mediump float;uniform sampler2D tex;in vec2 t;out vec4 frag;void main(){frag=texture(tex,t);}`);
 au={};for(const n of ['vp','root','yaw','tex'])au[n]=gl.getUniformLocation(avatarProg,n);
 gl.enable(gl.DEPTH_TEST);gl.depthFunc(gl.LEQUAL);gl.clearColor(.61,.73,.82,1);gl.disable(gl.CULL_FACE);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);
}
function buffer(target,data,usage=gl.STATIC_DRAW){let b=gl.createBuffer();gl.bindBuffer(target,b);gl.bufferData(target,data,usage);return b}
function loadRender(buf){
 const r=new Reader(buf);r.magic('W159R003');const n=r.u32(),a=[];
 if(n>500)throw Error('描画データ数');
 for(let j=0;j<n;j++){
  const id=r.u32(),mat=r.u32(),nv=r.u32(),ni=r.u32(),wide=r.u32(),lo=Array.from(r.arr(Float32Array,3)),sc=Array.from(r.arr(Float32Array,3)),hi=Array.from(r.arr(Float32Array,3));
  if(nv>500000||ni>3000000||ni%3||mat>1)throw Error('描画データ範囲');
  const q=r.arr(Uint16Array,nv*3);r.align();const c=r.arr(Uint8Array,nv*4),ix=r.arr(wide?Uint32Array:Uint16Array,ni);r.align();
  const vao=gl.createVertexArray();gl.bindVertexArray(vao);let v=buffer(gl.ARRAY_BUFFER,q);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.UNSIGNED_SHORT,false,0,0);let col=buffer(gl.ARRAY_BUFFER,c);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,4,gl.UNSIGNED_BYTE,true,0,0);let ib=buffer(gl.ELEMENT_ARRAY_BUFFER,ix);
  a.push({id,mat,vao,v,col,ib,ni,type:wide?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT,lo,hi,sc,isFar:false,c:lo.map((x,k)=>(x+hi[k])*.5)});
 }
 gl.bindVertexArray(null);r.done();return a;
}
function loadPhysics(buf){
 const r=new Reader(buf);r.magic('W159P003');const nb=r.u32(),boxes=r.arr(Float32Array,nb*6);function section(){let nt=r.u32(),ng=r.u32(),tri=r.arr(Float32Array,nt*9),g=new Map();for(let i=0;i<ng;i++){const x=r.i32(),z=r.i32(),n=r.u32();g.set(x+','+z,r.arr(Uint32Array,n))}return {tri,g}}let floor=section(),walls=section();r.done();return {boxes,floor,walls};
}
function cell(section,x,z){return section.g.get(Math.floor(x/2)+','+Math.floor(z/2))}
function floorAt(x,z,limit){
 let best=-Infinity,p=physics.floor.tri,ids=cell(physics.floor,x,z);if(!ids)return best;
 for(const id of ids){const i=id*9,ax=p[i],az=p[i+2],ux=p[i+3]-ax,uz=p[i+5]-az,vx=p[i+6]-ax,vz=p[i+8]-az,det=ux*vz-uz*vx;if(Math.abs(det)<1e-8)continue;
 const rx=x-ax,rz=z-az,b=(rx*vz-rz*vx)/det,c=(ux*rz-uz*rx)/det;if(b<-.001||c<-.001||b+c>1.001)continue;
 const y=p[i+1]+b*(p[i+4]-p[i+1])+c*(p[i+7]-p[i+1]);if(y<=limit&&y>best)best=y;
 }return best;
}
function segmentDistance(x,z,ax,az,bx,bz){let vx=bx-ax,vz=bz-az,l=vx*vx+vz*vz,t=l>1e-10?clamp(((x-ax)*vx+(z-az)*vz)/l,0,1):0;return Math.hypot(x-ax-vx*t,z-az-vz*t)}
const radius=.20;
function wallPenalty(x,z,y,h){
 let penalty=0,p=physics.walls.tri,ids=cell(physics.walls,x,z);
 // Box proxy and vertical wall cross-section tests, independent of rendered LOD.
 for(let i=0;i<physics.boxes.length;i+=6){let b=physics.boxes;if(y+h<=b[i+1]+.03||y+.10>=b[i+4])continue;let dx=Math.max(b[i]-x,0,x-b[i+3]),dz=Math.max(b[i+2]-z,0,z-b[i+5]);if(dx<radius&&dz<radius)penalty=Math.max(penalty,radius-Math.hypot(dx,dz))}
 if(!ids)return penalty;
 const levels=[y+.22,y+h*.51,y+h-.12];
 for(const id of ids){
  let i=id*9,ax=p[i],ay=p[i+1],az=p[i+2],bx=p[i+3],by=p[i+4],bz=p[i+5],cx=p[i+6],cy=p[i+7],cz=p[i+8];
  if(x<Math.min(ax,bx,cx)-radius||x>Math.max(ax,bx,cx)+radius||z<Math.min(az,bz,cz)-radius||z>Math.max(az,bz,cz)+radius||y+h<Math.min(ay,by,cy)||y>Math.max(ay,by,cy))continue;
  for(let k=0;k<3;k++){let ht=levels[k];if(ht<Math.min(ay,by,cy)||ht>Math.max(ay,by,cy))continue;
   let n=0,px=0,pz=0,qx=0,qz=0;
   // Intersection of each triangle edge with a horizontal slice.
   for(let j=0;j<3;j++){let a=i+j*3,b=i+((j+1)%3)*3,ya=p[a+1],yb=p[b+1];if((ht<Math.min(ya,yb))||(ht>Math.max(ya,yb))||Math.abs(yb-ya)<1e-8)continue;let t=(ht-ya)/(yb-ya),xx=p[a]+(p[b]-p[a])*t,zz=p[a+2]+(p[b+2]-p[a+2])*t;if(n===0){px=xx;pz=zz;n++}else{qx=xx;qz=zz;n++;break}}
   if(n===2){let d=segmentDistance(x,z,px,pz,qx,qz);penalty=Math.max(penalty,radius-d);if(penalty>=radius-.002)return penalty}
  }
 }return penalty;
}
function setFloor(n){state.floor=n;state.x=n===1?6.4:17.35;state.z=n===1?-2.4:-7.3;state.y=n===1?.16:4.12;state.yaw=n===1?0:Math.PI/2;state.pitch=0;state.vy=0;state.jump=false;state.grounded=false;state.crouch=false;$('crouch').classList.remove('active');$('floor1').classList.toggle('active',n===1);$('floor2').classList.toggle('active',n===2)}
function setCrouch(v){if(!state.ready)return;if(!v&&wallPenalty(state.x,state.z,state.y,1.65)>wallPenalty(state.x,state.z,state.y,1.05)+.02){notify('上に障害物があります');return}state.crouch=v;$('crouch').classList.toggle('active',v)}
function simulate(dt){
 let mx=state.moveX+(key.has('KeyD')?1:0)-(key.has('KeyA')?1:0),mz=state.moveZ+(key.has('KeyW')?1:0)-(key.has('KeyS')?1:0);let mag=Math.hypot(mx,mz);if(mag>1){mx/=mag;mz/=mag}
 const speed=state.crouch?1.4:(state.run||key.has('ShiftLeft')||key.has('ShiftRight'))?5:3,co=Math.cos(state.yaw),si=Math.sin(state.yaw),vx=(mx*co+mz*si)*speed,vz=(mx*si-mz*co)*speed;
 let height=state.crouch?1.02:1.65,startX=state.x,startZ=state.z;
 if(state.jump&&state.grounded&&!state.crouch){state.vy=5;state.grounded=false}state.jump=false;
 let steps=Math.max(1,Math.ceil(dt/(1/90))),t=dt/steps;
 for(let j=0;j<steps;j++){
  let old=wallPenalty(state.x,state.z,state.y,height);if(Math.abs(vx)>.001){let nx=state.x+vx*t;if(wallPenalty(nx,state.z,state.y,height)<=Math.max(.001,old+.00001))state.x=nx}
  old=wallPenalty(state.x,state.z,state.y,height);if(Math.abs(vz)>.001){let nz=state.z+vz*t;if(wallPenalty(state.x,nz,state.y,height)<=Math.max(.001,old+.00001))state.z=nz}
  let prev=state.y;state.vy-=19*t;let target=prev+state.vy*t;let y=floorAt(state.x,state.z,prev+(state.grounded?.28:.06));
  if(state.vy<=0&&Number.isFinite(y)&&y>=target-.035&&y<=prev+(state.grounded?.28:.06)){state.y=y+.012;state.vy=0;state.grounded=true}
  else{state.y=target;state.grounded=false}
 }
 state.walking=Math.hypot(state.x-startX,state.z-startZ)/Math.max(dt,.0001);
 if(state.walking>.12)state.bodyYaw=Math.atan2(-(state.x-startX),-(state.z-startZ)); // GL rotation toward movement
 if(state.y<-12||Math.abs(state.x)>180||Math.abs(state.z)>180){setFloor(state.floor);notify('住宅へ復帰')}
}
const vecNorm=(a)=>{let l=Math.hypot(...a)||1;return a.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
function mul(a,b){let c=new Float32Array(16);for(let col=0;col<4;col++)for(let row=0;row<4;row++)for(let i=0;i<4;i++)c[col*4+row]+=a[i*4+row]*b[col*4+i];return c}
function camera(){
 let f=[Math.sin(state.yaw)*Math.cos(state.pitch),Math.sin(state.pitch),-Math.cos(state.yaw)*Math.cos(state.pitch)],s=vecNorm(cross(f,[0,1,0])),u=cross(s,f),eye=[state.x,state.y+(state.crouch?.99:1.60),state.z];
 if(!state.first&&avatar){let dist=3;for(let i=1;i<=12;i++){let t=i*.25;let p=[eye[0]-f[0]*t,eye[1]-f[1]*t,eye[2]-f[2]*t];if(wallPenalty(p[0],p[2],p[1]-.25,.5)>.015){dist=Math.max(.06,t-.25);break}}eye=eye.map((x,i)=>x-f[i]*dist)}
 let view=new Float32Array([s[0],u[0],-f[0],0,s[1],u[1],-f[1],0,s[2],u[2],-f[2],0,-dot(s,eye),-dot(u,eye),dot(f,eye),1]),q=1/Math.tan(69*rad/2),aspect=canvas.width/canvas.height,nn=.07,ff=160,
 proj=new Float32Array([q/aspect,0,0,0,0,q,0,0,0,0,-(ff+nn)/(ff-nn),-1,0,0,-2*ff*nn/(ff-nn),0]);return {vp:mul(proj,view),eye};
}
function planes(m){let p=[];for(let j=0;j<3;j++)for(const s of [-1,1])p.push([m[3]+s*m[j],m[7]+s*m[4+j],m[11]+s*m[8+j],m[15]+s*m[12+j]]);return p}
function visible(b,p){for(let a of p)if(a[0]*(a[0]>0?b.hi[0]:b.lo[0])+a[1]*(a[1]>0?b.hi[1]:b.lo[1])+a[2]*(a[2]>0?b.hi[2]:b.lo[2])+a[3]<0)return false;return true}
function distance(b,e){return Math.hypot(...e.map((x,i)=>Math.max(b.lo[i]-x,0,x-b.hi[i])))}
function drawHouse(m){gl.uniform3fv(hu.lo,m.lo);gl.uniform3fv(hu.sc,m.sc);gl.bindVertexArray(m.vao);gl.drawElements(gl.TRIANGLES,m.ni,m.type,0);state.draws++;state.tris+=m.ni/3}
let faring=new Set();
function render(dt){
 const c=camera(),p=planes(c.vp),glass=[];state.draws=state.tris=0;
 gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.depthMask(true);gl.disable(gl.BLEND);gl.useProgram(houseProg);gl.uniformMatrix4fv(hu.vp,false,c.vp);
 for(const b of near){if(!visible(b,p))continue;let alt=far.get(b.id),m=b;if(state.LOD&&alt){let d=distance(b,c.eye),px=.043*canvas.height/(2*Math.tan(69*rad/2)*Math.max(d,.001));if(px<=(faring.has(b.id)?2:1.5)){m=alt;faring.add(b.id)}else faring.delete(b.id)}
  if(b.mat)glass.push(m);else drawHouse(m)
 }
 if(!state.first&&avatar)drawAvatar(c.vp,dt);
 gl.useProgram(houseProg);gl.uniformMatrix4fv(hu.vp,false,c.vp);gl.enable(gl.BLEND);gl.depthMask(false);glass.sort((a,b)=>Math.hypot(...b.c.map((x,i)=>x-c.eye[i]))-Math.hypot(...a.c.map((x,i)=>x-c.eye[i])));for(const b of glass)drawHouse(b);gl.depthMask(true);gl.disable(gl.BLEND);gl.bindVertexArray(null);
}
function freeAvatar(a){if(!a)return;gl.deleteTexture(a.tex);gl.deleteBuffer(a.vbo);gl.deleteBuffer(a.ubo);gl.deleteBuffer(a.ibo);gl.deleteVertexArray(a.vao)}
async function loadAvatar(g){
 if(avatar&&avatar.gender===g)return true;if(avatarLoading){notify('キャラクター読込中');return false}avatarLoading=true;let request=++avatarReq;notify('キャラクターを読み込んでいます');
 try{
  const [buf,img]=await Promise.all([fetchBinary('avatar_'+g+'.bin.gz'),new Promise((y,n)=>{let i=new Image;i.onload=()=>y(i);i.onerror=()=>n(Error('キャラクター画像'));i.src=new URL('avatar_'+g+'.jpg',assetRoot)})]);
  if(request!==avatarReq)return false;
  const r=new Reader(buf);r.magic('W159A001');let nv=r.u32(),n=r.u32(),ni=r.u32(),nc=r.u32(),map=r.arr(Uint32Array,n),uv=r.arr(Float32Array,n*2),ix0=r.arr(Uint32Array,ni),clips={};
  for(let j=0;j<nc;j++){let name=r.string(),frames=r.u32(),rate=r.f32(),min=r.arr(Float32Array,3),step=r.arr(Float32Array,3),samples=r.arr(Uint16Array,frames*nv*3);clips[name]={frames,rate,min,step,samples}}r.done();
  let data=new Float32Array(n*3),pose=new Float32Array(nv*3),vao=gl.createVertexArray();gl.bindVertexArray(vao);
  let vbo=buffer(gl.ARRAY_BUFFER,data,gl.DYNAMIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,3,gl.FLOAT,false,0,0);
  let ubo=buffer(gl.ARRAY_BUFFER,uv);gl.enableVertexAttribArray(1);gl.vertexAttribPointer(1,2,gl.FLOAT,false,0,0);
  let wide=n>65535,ibo=buffer(gl.ELEMENT_ARRAY_BUFFER,wide?ix0:new Uint16Array(ix0));gl.bindVertexArray(null);
  let tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,true);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.generateMipmap(gl.TEXTURE_2D);
  let a={gender:g,vao,vbo,ubo,ibo,tex,data,pose,nv,map,ni,wide,clips,time:0,last:'',accum:0};freeAvatar(avatar);avatar=a;state.bodyYaw=-state.yaw;notify(g==='male'?'Dreyar':'Eve');return true;
 }catch(e){notify('キャラクター読込に失敗しました');console.error(e);return false}finally{avatarLoading=false}
}
function drawAvatar(vp,dt){
 let a=avatar,s=state.grounded?(state.walking>.1?(state.walking>3.5?'run':'walk'):'idle'):'jump',c=a.clips[s]||a.clips.idle;
 if(s!==a.last){a.last=s;a.time=0;a.accum=.1}a.time+=dt;a.accum+=dt;
 if(a.accum>=1/30){a.accum=0;let loop=s==='walk'||s==='run',f=a.time*c.rate;f=loop?f%c.frames:Math.min(c.frames-1,f);let i=Math.floor(f),j=loop?(i+1)%c.frames:Math.min(i+1,c.frames-1),k=loop?(i+c.frames-1)%c.frames:Math.max(i-1,0),l=loop?(j+1)%c.frames:Math.min(j+1,c.frames-1),w=f-i,n=a.nv*3,fy=Infinity;
  for(let x=0;x<n;x++){let A=c.samples[k*n+x],B=c.samples[i*n+x],C=c.samples[j*n+x],D=c.samples[l*n+x],v=B+.5*w*(C-A+w*(2*A-5*B+4*C-D+w*(-A+3*B-3*C+D))),axis=x%3;a.pose[x]=c.min[axis]+v*c.step[axis];if(axis===1)fy=Math.min(fy,a.pose[x])}
  let h=state.crouch?.63:1;for(let x=0;x<a.map.length;x++){let j=a.map[x]*3;a.data[x*3]=a.pose[j];a.data[x*3+1]=(a.pose[j+1]-fy)*h;a.data[x*3+2]=-a.pose[j+2]}
  gl.bindBuffer(gl.ARRAY_BUFFER,a.vbo);gl.bufferSubData(gl.ARRAY_BUFFER,0,a.data);
 }
 gl.useProgram(avatarProg);gl.uniformMatrix4fv(au.vp,false,vp);gl.uniform3f(au.root,state.x,state.y,state.z);gl.uniform1f(au.yaw,state.bodyYaw||0);gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,a.tex);gl.uniform1i(au.tex,0);gl.bindVertexArray(a.vao);gl.drawElements(gl.TRIANGLES,a.ni,a.wide?gl.UNSIGNED_INT:gl.UNSIGNED_SHORT,0);state.draws++;state.tris+=a.ni/3;
}
async function switchView(){if(!state.ready)return;if(state.first){if(!await loadAvatar(state.gender))return;state.first=false;$('view').textContent='一人称'}else{state.first=true;$('view').textContent='三人称'}}
function resize(){if(!gl)return;let scale=Number($('resolution').value)||1,rect=canvas.getBoundingClientRect(),w=Math.max(1,Math.round(rect.width*scale)),h=Math.max(1,Math.round(rect.height*scale));let ratio=Math.min(1,1280/Math.max(w,h));w=Math.round(w*ratio);h=Math.round(h*ratio);if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;gl.viewport(0,0,w,h)}}
window.addEventListener('resize',resize);$('resolution').onchange=resize;
$('floor1').onclick=()=>{if(state.ready)setFloor(1)};$('floor2').onclick=()=>{if(state.ready)setFloor(2)};$('reset').onclick=()=>{if(state.ready)setFloor(state.floor)};$('view').onclick=switchView;
$('crouch').onclick=()=>setCrouch(!state.crouch);$('jump').onclick=()=>{state.jump=true};
$('gender').onchange=async e=>{state.gender=e.target.value;if(!state.first){if(!await loadAvatar(state.gender))$('gender').value=avatar?.gender||'male'}};
$('lod').onchange=e=>{state.LOD=e.target.checked;faring.clear()};
$('settings').onclick=()=>$('panel').hidden=!$('panel').hidden;$('closePanel').onclick=()=>$('panel').hidden=true;
function sprint(v){state.run=v;$('sprint').classList.toggle('active',v)}
$('sprint').addEventListener('pointerdown',e=>{e.preventDefault();$('sprint').setPointerCapture(e.pointerId);sprint(true)});
for(let e of ['pointerup','pointercancel','lostpointercapture'])$('sprint').addEventListener(e,()=>sprint(false));
let stickId=null,lookId=null,stickStart=[0,0],lookStart=[0,0];
function stick(e){let dx=e.clientX-stickStart[0],dy=e.clientY-stickStart[1],r=43,l=Math.hypot(dx,dy);if(l>r){dx*=r/l;dy*=r/l}state.moveX=dx/r;state.moveZ=-dy/r;$('knob').style.transform='translate('+dx+'px,'+dy+'px)'}
$('joystick').addEventListener('pointerdown',e=>{if(stickId!==null)return;stickId=e.pointerId;$('joystick').setPointerCapture(stickId);let r=$('joystick').getBoundingClientRect();stickStart=[r.left+r.width/2,r.top+r.height/2];stick(e)});
$('joystick').addEventListener('pointermove',e=>{if(e.pointerId===stickId)stick(e)});
function stopStick(){stickId=null;state.moveX=state.moveZ=0;$('knob').style.transform='none'}
for(const ev of ['pointerup','pointercancel','lostpointercapture'])$('joystick').addEventListener(ev,e=>{if(stickId===e.pointerId)stopStick()});
canvas.addEventListener('pointerdown',e=>{if(lookId!==null)return;lookId=e.pointerId;canvas.setPointerCapture(lookId);lookStart=[e.clientX,e.clientY]});
canvas.addEventListener('pointermove',e=>{if(e.pointerId!==lookId)return;let dx=e.clientX-lookStart[0],dy=e.clientY-lookStart[1];state.yaw+=dx*.004;state.pitch=clamp(state.pitch+dy*.0035*($('invert').checked?1:-1),-60*rad,65*rad);lookStart=[e.clientX,e.clientY]});
for(const e of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(e,ev=>{if(lookId===ev.pointerId)lookId=null});
window.addEventListener('keydown',e=>{if(e.target.tagName==='SELECT'||e.target.tagName==='INPUT')return;key.add(e.code);if(['Space','ArrowUp','ArrowDown'].includes(e.code))e.preventDefault();if(!e.repeat){if(e.code==='Space')state.jump=true;if(e.code==='KeyC')setCrouch(!state.crouch);if(e.code==='KeyV')switchView();if(e.code==='Digit1'&&state.ready)setFloor(1);if(e.code==='Digit2'&&state.ready)setFloor(2)}});
window.addEventListener('keyup',e=>key.delete(e.code));window.addEventListener('blur',()=>{key.clear();stopStick();lookId=null;sprint(false)});
document.addEventListener('visibilitychange',()=>{if(document.hidden){key.clear();stopStick();lookId=null;sprint(false)}});
let previous=0,lastHud=0,fpsFrames=0,fpsTime=0;
function loop(time){if(stopped)return;let raw=previous?(time-previous)/1000:1/60,dt=clamp(raw,0,.075);previous=time;
 try{simulate(dt);render(dt);state.elapsed+=dt;state.frame++;fpsFrames++;fpsTime+=raw;if(time-lastHud>500){state.fps=fpsFrames/Math.max(fpsTime,.001);$('stats').textContent='FPS '+state.fps.toFixed(0)+' · '+Math.round(state.tris/1000)+'k tris';fpsFrames=0;fpsTime=0;lastHud=time}frameToken=requestAnimationFrame(loop)}catch(e){err(e)}
}
function snapshot(){return {ready:state.ready,floor:state.floor,x:state.x,y:state.y,z:state.z,yaw:state.yaw,pitch:state.pitch,grounded:state.grounded,crouch:state.crouch,first:state.first,gender:avatar?.gender,draws:state.draws,triangles:state.tris,fps:state.fps,frame:state.frame,loadMs:state.loadMs,loadedFar:state.loadedFar,webglError:gl?.getError(),renderer:gl?.getParameter(gl.RENDERER)}}
window.WORLD159_TRIAL={snapshot};
async function boot(){
 try{
  initGL();resize();progress(3,'住宅データ');
  const [r,p]=await Promise.all([fetchBinary('near.bin.gz',v=>progress(5+v*68,'住宅データ')),fetchBinary('physics.bin.gz')]);
  progress(78,'描画と衝突判定を準備');await new Promise(requestAnimationFrame);
  near=loadRender(r);physics=loadPhysics(p);if(near.reduce((n,b)=>n+b.ni/3,0)!==1410409)throw Error('住宅データ不一致');
  setFloor(1);state.ready=true;progress(100,'準備完了');$('loading').hidden=true;state.loadMs=performance.now()-startTime;frameToken=requestAnimationFrame(loop);
  // Far variants are lazy: gameplay starts before download. Failure keeps valid near geometry.
  setTimeout(async()=>{try{let b=await fetchBinary('far.bin.gz');for(let m of loadRender(b))far.set(m.id,m);state.loadedFar=true}catch(e){console.warn('Far variant unavailable: using near geometry',e)}},700);
  if(qaMode)$('qa').hidden=false;
 }catch(e){err(e)}
}
setInterval(()=>{if(qaMode&&state.ready)$('qa').textContent=JSON.stringify(snapshot(),null,1)},500);
boot();
