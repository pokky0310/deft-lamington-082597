function buildMorphis119(T,mode){
 const root=new T.Group(), V=(x,y,z)=>new T.Vector3(x,y,z);
 const mat=(c,m=.65,r=.32)=>new T.MeshStandardMaterial({color:c,metalness:m,roughness:r,side:T.DoubleSide});
 const metal=mat(0xb4c4d6,.88,.19),edge=mat(0x394958,.83,.22),black=mat(0x080f19,.58,.12),rubber=mat(0x16191d,.05,.8),core=mat(0x202b39),pore=mat(0x0a1118,.12,.96),light=new T.MeshBasicMaterial({color:0x75e4f5});
 const add=(g,m)=>{let o=new T.Mesh(g,m);root.add(o);return o};
 const stations=(p)=>new T.CatmullRomCurve3(p.map(a=>V(...a)));
 // Elliptical structural ribbons: broad load-bearing surfaces, not circular pipes.
 function beam(p,w,h,m){let c=stations(p),g=new T.BufferGeometry(),a=[],ix=[],N=80,K=20;for(let i=0;i<=N;i++){let t=i/N,q=c.getPoint(t),d=c.getTangent(t),b=V(0,1,0).cross(d).normalize(),n=d.clone().cross(b).normalize(),f=.13+.87*Math.sin(Math.PI*t)**.55;for(let j=0;j<K;j++){let th=j/K*2*Math.PI;a.push(...q.clone().addScaledVector(b,w*f*Math.cos(th)).addScaledVector(n,h*f*Math.sin(th)).toArray());}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){let a=i*K+j,b=i*K+(j+1)%K;ix.push(a,b,a+K,b,b+K,a+K)}g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();return add(g,m)}
 function ell(x,y,z,sx,sy,sz,m){let o=add(new T.SphereGeometry(1,32,20),m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);return o}
 // Curved titanium shells with tapered ends and a rolled section.
 function petal(p,width,depth,m){const c=stations(p),N=76,K=24,a=[],ix=[];for(let i=0;i<=N;i++){let t=i/N,q=c.getPoint(t),d=c.getTangent(t),b=V(0,1,0).cross(d).normalize(),n=d.clone().cross(b).normalize(),f=.035+.965*Math.pow(Math.sin(Math.PI*t),.64);for(let j=0;j<K;j++){let th=2*Math.PI*j/K;a.push(...q.clone().addScaledVector(b,width*f*Math.cos(th)).addScaledVector(n,depth*f*Math.sin(th)*(Math.sin(th)>0?1:.55)).toArray())}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){let k=i*K+j,l=i*K+(j+1)%K;ix.push(k,l,k+K,l,l+K,k+K)}for(let j=1;j<K-1;j++)ix.push(0,j+1,j,N*K,N*K+j,N*K+j+1);let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();return add(g,m)}
 function porous(p,w,h,m){const c=stations(p),a=[],ix=[],R=58,C=11,K=16;function pt(t,u){let q=c.getPoint(t),d=c.getTangent(t),b=V(0,1,0).cross(d).normalize(),n=d.clone().cross(b).normalize(),f=.12+.88*Math.sin(Math.PI*t)**.65;return q.addScaledVector(b,u*w*f).addScaledVector(n,h*f*(1-u*u));}function v(t,u){let i=a.length/3;a.push(...pt(t,u).toArray());return i;}function quad(a,b,c,d){ix.push(a,b,c,a,c,d)}for(let i=0;i<R;i++)for(let j=0;j<C;j++){let t0=i/R,t1=(i+1)/R,u0=-1+2*j/C,u1=-1+2*(j+1)/C,tc=(t0+t1)/2,uc=(u0+u1)/2,outer=[],inner=[];let radius=(i===0||i===R-1||j===0||j===C-1)?0:(.24+.19*Math.pow(Math.sin(Math.PI*tc),.8)*(1-.4*Math.abs(uc))+.065*Math.sin(tc*23+uc*8));for(let k=0;k<K;k++){let th=2*Math.PI*k/K,x=Math.cos(th),y=Math.sin(th),f=1/Math.max(Math.abs(x),Math.abs(y));outer.push(v(tc+x*f*(t1-t0)/2,uc+y*f*(u1-u0)/2));inner.push(v(tc+(radius===0?0:x*radius*(1+.18*Math.cos(uc*4+tc*9))+.10*Math.sin(j*2.1+i*.48))*(t1-t0)/2,uc+(radius===0?0:y*radius*(1-.16*Math.cos(uc*4+tc*9))+.10*Math.sin(i*.45+j*.7))*(u1-u0)/2));}for(let k=0;k<K;k++){if(radius===0)ix.push(outer[k],outer[(k+1)%K],inner[k]);else quad(outer[k],outer[(k+1)%K],inner[(k+1)%K],inner[k]);}}let map=new Map(),vv=[],remap=[];for(let i=0;i<a.length;i+=3){let key=a.slice(i,i+3).map(x=>Math.round(x*1e6)).join(',');if(!map.has(key)){map.set(key,vv.length/3);vv.push(...a.slice(i,i+3));}remap.push(map.get(key));}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vv,3));g.setIndex(ix.map(i=>remap[i]));g.computeVertexNormals();return add(g,m);}
 // Wheel shell wraps the tire along its circumference, leaving its outside face open.
 function arch(x,z,s){let a=[],ix=[],N=48,K=12;for(let i=0;i<=N;i++){let t=i/N,th=-.19+t*(Math.PI+.38);let r=.80+.035*Math.sin(Math.PI*t);let f=.18+.82*Math.pow(Math.sin(Math.PI*t),.65);for(let j=0;j<=K;j++){let u=j/K*2-1;a.push(x+s*.18+u*.22*f,.74+(r+.07*(1-u*u))*Math.sin(th),z+(r+.07*(1-u*u))*Math.cos(th))}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){let k=i*(K+1)+j,l=k+K+1;ix.push(k,k+1,l,k+1,l+1,l)}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();add(g,metal);}
 const land=mode===0,bike=mode===1,air=mode===2,sea=mode===3,dive=mode===4,S=bike?.42:air?1.12:sea?1.13:dive?.77:1;
 const path=(s,a)=>a.map(([x,y,z])=>[x*s*S,y,z]);
 // Narrow central cockpit and chassis leave actual open space on both sides.
 ell(0,.62,.03,.61*S,.25,2.85,core);if(!bike)ell(0,1.13,-.10,.85*Math.min(S,1),.35,2.12,black);
 beam([[0,.43,-3.85],[0,.51,-2.7],[0,.66,-1.6],[0,.61,1.2],[0,.54,3.35]],.29,.13,metal);
 for(let s of [-1,1]){
 const B=(p,w,h,m=metal)=>beam(path(s,p),w*(bike?.67:1),h,m);
 const P=(p,w,h,m=metal)=>petal(path(s,p),w*(bike?.65:1),h,m); const Q=(p,w,h,m=metal)=>porous(path(s,p),w*(bike?.65:1),h,m);
 // Forked nose, sweeping shoulder and rear haunch; surfaces leave real apertures.
 P([[.12,.52,-3.80],[.40,.69,-2.98],[.78,.91,-2.18],[.91,1.18,-1.28],[.83,1.32,-.52]],.25,.095,edge);
 P([[.85,1.18,.62],[.80,1.31,1.30],[1.06,1.23,2.02],[.90,.88,2.80],[.24,.52,3.72]],.28,.10,edge);
 P([[.22,.25,-3.78],[.96,.24,-3.20],[1.64,.25,-2.68],[1.88,.32,-1.94]],.26,.055,edge);
 P([[1.76,.35,1.48],[1.99,.37,2.19],[1.51,.34,3.02],[.53,.30,3.78]],.25,.06,edge);
 
 

 B([[.14,.27,-3.65],[1.47,.26,-2.82],[1.86,.30,-1.72],[1.48,.34,-.45],[1.52,.38,.88],[1.98,.32,2.3],[.62,.32,3.65]],.30,.055,edge);
 B([[1.72,1.04,-2.43],[1.95,.66,-1.91],[1.48,.34,-.45],[.96,.67,.38],[.90,1.13,.45]],.24,.060);
 B([[.92,1.16,.48],[.75,1.30,1.25],[.62,1.04,2.15],[.30,.58,3.45]],.24,.060);
 B([[.15,.51,-3.77],[.91,.70,-3.03],[1.43,.93,-2.57]],.035,.018,light);
 
 B([[1.7,1.05,2.32],[1.20,.86,3.06],[.68,.64,3.48]],.038,.022,light);
 P([[1.75,.87,2.48],[1.57,1.05,3.02],[1.16,.90,3.57],[.35,.54,3.92]],.29,.10,metal);
 B([[1.55,.94,3.04],[1.13,.78,3.68],[.38,.51,3.94]],.027,.018,light);
 P([[1.54,.38,2.8],[1.17,.25,3.34],[.57,.20,3.91]],.16,.06,edge);
 for(let j=0;j<2;j++){let z=-.78+j*1.0;B([[.82,.70,z-.2],[1.15,.55,z],[1.48,.37,z+.23]],.065,.05,edge)}

 // Broad, twisted titanium membranes connect the existing structural nodes.
 Q([[.08,.20,-4.12],[.99,.30,-3.49],[1.55,.76,-2.84],[1.36,1.37,-2.35],[1.25,1.20,-1.78],[.79,1.20,-.82]],.49,.095,metal);
 Q([[.79,1.20,-.82],[.87,1.31,-.10],[1.12,1.23,.71],[1.41,1.40,1.66],[1.39,1.48,2.25],[1.35,1.18,3.05],[.89,.94,3.40]],.48,.10,metal);
 P([[.39,.93,-2.0],[.64,1.24,-1.36],[.81,1.38,-.43],[.80,1.39,.38],[.65,1.25,1.45],[.40,.94,2.31]],.14,.055,metal);
 P([[1.76,1.54,2.25],[1.60,1.40,2.81],[1.16,1.14,3.30],[.70,1.02,3.48]],.25,.075,edge);
 P([[1.83,.39,-1.90],[1.51,.47,-1.35],[1.13,.83,-.72],[.85,1.25,-.22]],.29,.075,metal);
 P([[.87,1.25,.32],[1.14,.79,.84],[1.54,.43,1.34],[1.95,.39,2.17]],.30,.08,metal);
 // nested tension ribs, spanning real openings rather than decorating a solid shell
 for(let k=0;k<1;k++){let q=k/2;P([[.94+q*.20,1.19,-.80+q*.55],[1.12+q*.15,.91,-.55+q*.55],[1.38+q*.12,.59,-.26+q*.55],[1.48+q*.04,.36,.04+q*.55]],.09,.042,edge);}
 P([[1.73,1.02,-2.43],[1.48,.97,-2.02],[1.17,.80,-1.65],[.82,.70,-1.35]],.14,.055,metal);
 P([[1.48,.34,-.45],[1.46,.54,-.85],[1.20,.87,-1.08],[.94,1.25,-.82]],.16,.075,metal);
 P([[.90,1.13,.45],[1.16,.95,.78],[1.55,.77,.96],[1.76,.38,1.16]],.19,.075,metal);
 P([[1.44,1.28,1.54],[1.30,1.14,1.93],[1.13,.86,2.43],[.90,.88,2.80]],.15,.065,metal);
 P([[1.62,1.27,-1.62],[1.73,.91,-1.20],[1.63,.64,-.70],[1.48,.34,-.45]],.21,.065,edge);
 P([[1.52,.38,.88],[1.76,.59,1.38],[1.88,.89,1.86],[1.81,1.22,1.83]],.24,.075,edge);
 // Branching buttresses: each branch terminates on the existing primary ribbons.
 P([[1.95,.68,2.12],[1.63,.64,2.49],[1.19,.56,2.88],[.62,.32,3.65]],.20,.065,edge);
 // nested leaf-like apertures near the nose; sharp silver edges, dark inner faces
 P([[.22,.25,-3.78],[.78,.40,-3.29],[1.16,.63,-2.88],[1.27,.74,-2.85]],.18,.055,edge);
 
 if(land||bike){for(let z of [-2.35,2.25]){if(bike&&s<0)continue;let x=bike?0:s*1.69;let o=add(new T.TorusGeometry(.56,.17,16,48),rubber);o.rotation.y=Math.PI/2;o.position.set(x,.74,z);o=add(new T.CylinderGeometry(.43,.43,.23,48),core);o.rotation.z=Math.PI/2;o.position.set(x,.74,z);for(let j=0;j<9;j++){let th=j*Math.PI*2/9;Bwheel(x+s*.145,.74,z,th)} let hub=add(new T.TorusGeometry(.24,.025,10,48),light);hub.rotation.y=Math.PI/2;hub.position.set(x+s*.15,.74,z);let ring=add(new T.TorusGeometry(.43,.028,8,48),metal);ring.rotation.y=Math.PI/2;ring.position.set(x+s*.14,.74,z);if(land){arch(x,z,s);}}}
 if(air){B([[.65,.65,-1.5],[2.6,.68,-.65],[4.8,.57,.65],[3.0,.51,1.48],[.9,.55,2.4]],.32,.09);B([[1,.65,-.9],[2.7,.62,.1],[4.65,.58,.66]],.14,.06,light);}
 if(sea){ell(s*2.05,.33,.1,.48,.33,3.1,edge);B([[1.1,.65,-2.5],[2.05,.59,-1.5],[2.05,.59,2.5]],.32,.065);}
 if(dive){ell(s*.95,.66,.3,.36,.40,2.4,edge);B([[.45,.5,1],[1.7,.5,2],[1.95,.42,2.6]],.18,.07);}
 }
 function Bwheel(x,y,z,t){let p=[.12,.24,.37,.43].map((r,i)=>[x,y+Math.cos(t+i*.19)*r,z+Math.sin(t+i*.19)*r]);petal(p,.052,.035,metal);}


 if(bike){
 const saddle=ell(0,1.42,.30,.29,.12,.63,black);ell(0,1.27,-.85,.38,.28,.64,edge);
 for(const sign of [-1,1]){beam([[sign*.13,1.45,-1.22],[sign*.30,1.68,-1.18],[sign*.55,1.72,-.98]],.055,.045,metal);let peg=add(new T.BoxGeometry(.24,.075,.16),edge);peg.position.set(sign*.53,.79,.33);}
 ell(0,1.49,-1.58,.30,.25,.28,black);
 }
 return root;
}


function buildFittedMorphis119(T,mode,female=false){
 const root=new T.Group(), V=(x,y,z)=>new T.Vector3(x,y,z);
 const mat=(c,m=.65,r=.32)=>new T.MeshStandardMaterial({color:c,metalness:m,roughness:r,side:T.DoubleSide});
 const metal=mat(0xb4c4d6,.88,.19),edge=mat(0x394958,.83,.22),black=mat(0x080f19,.58,.12),rubber=mat(0x16191d,.05,.8),core=mat(0x202b39),pore=mat(0x0a1118,.12,.96),light=new T.MeshBasicMaterial({color:0x75e4f5});
 const add=(g,m)=>{let o=new T.Mesh(g,m);root.add(o);return o};
 const stations=(p)=>new T.CatmullRomCurve3(p.map(a=>V(...a)));
 // Elliptical structural ribbons: broad load-bearing surfaces, not circular pipes.
 function beam(p,w,h,m){let c=stations(p),g=new T.BufferGeometry(),a=[],ix=[],N=80,K=20;for(let i=0;i<=N;i++){let t=i/N,q=c.getPoint(t),d=c.getTangent(t),b=V(0,1,0).cross(d).normalize(),n=d.clone().cross(b).normalize(),f=.13+.87*Math.sin(Math.PI*t)**.55;for(let j=0;j<K;j++){let th=j/K*2*Math.PI;a.push(...q.clone().addScaledVector(b,w*f*Math.cos(th)).addScaledVector(n,h*f*Math.sin(th)).toArray());}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){let a=i*K+j,b=i*K+(j+1)%K;ix.push(a,b,a+K,b,b+K,a+K)}g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();return add(g,m)}
 function ell(x,y,z,sx,sy,sz,m){let o=add(new T.SphereGeometry(1,32,20),m);o.position.set(x,y,z);o.scale.set(sx,sy,sz);return o}
 // Curved titanium shells with tapered ends and a rolled section.
 function petal(p,width,depth,m){const c=stations(p),N=76,K=24,a=[],ix=[];for(let i=0;i<=N;i++){let t=i/N,q=c.getPoint(t),d=c.getTangent(t),b=V(0,1,0).cross(d).normalize(),n=d.clone().cross(b).normalize(),f=.035+.965*Math.pow(Math.sin(Math.PI*t),.64);for(let j=0;j<K;j++){let th=2*Math.PI*j/K;a.push(...q.clone().addScaledVector(b,width*f*Math.cos(th)).addScaledVector(n,depth*f*Math.sin(th)*(Math.sin(th)>0?1:.55)).toArray())}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){let k=i*K+j,l=i*K+(j+1)%K;ix.push(k,l,k+K,l,l+K,k+K)}for(let j=1;j<K-1;j++)ix.push(0,j+1,j,N*K,N*K+j,N*K+j+1);let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();return add(g,m)}
 function porous(p,w,h,m){const c=stations(p),a=[],ix=[],R=58,C=11,K=16;function pt(t,u){let q=c.getPoint(t),d=c.getTangent(t),b=V(0,1,0).cross(d).normalize(),n=d.clone().cross(b).normalize(),f=.12+.88*Math.sin(Math.PI*t)**.65;return q.addScaledVector(b,u*w*f).addScaledVector(n,h*f*(1-u*u));}function v(t,u){let i=a.length/3;a.push(...pt(t,u).toArray());return i;}function quad(a,b,c,d){ix.push(a,b,c,a,c,d)}for(let i=0;i<R;i++)for(let j=0;j<C;j++){let t0=i/R,t1=(i+1)/R,u0=-1+2*j/C,u1=-1+2*(j+1)/C,tc=(t0+t1)/2,uc=(u0+u1)/2,outer=[],inner=[];let radius=(i===0||i===R-1||j===0||j===C-1)?0:(.24+.19*Math.pow(Math.sin(Math.PI*tc),.8)*(1-.4*Math.abs(uc))+.065*Math.sin(tc*23+uc*8));for(let k=0;k<K;k++){let th=2*Math.PI*k/K,x=Math.cos(th),y=Math.sin(th),f=1/Math.max(Math.abs(x),Math.abs(y));outer.push(v(tc+x*f*(t1-t0)/2,uc+y*f*(u1-u0)/2));inner.push(v(tc+(radius===0?0:x*radius*(1+.18*Math.cos(uc*4+tc*9))+.10*Math.sin(j*2.1+i*.48))*(t1-t0)/2,uc+(radius===0?0:y*radius*(1-.16*Math.cos(uc*4+tc*9))+.10*Math.sin(i*.45+j*.7))*(u1-u0)/2));}for(let k=0;k<K;k++){if(radius===0)ix.push(outer[k],outer[(k+1)%K],inner[k]);else quad(outer[k],outer[(k+1)%K],inner[(k+1)%K],inner[k]);}}let map=new Map(),vv=[],remap=[];for(let i=0;i<a.length;i+=3){let key=a.slice(i,i+3).map(x=>Math.round(x*1e6)).join(',');if(!map.has(key)){map.set(key,vv.length/3);vv.push(...a.slice(i,i+3));}remap.push(map.get(key));}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vv,3));g.setIndex(ix.map(i=>remap[i]));g.computeVertexNormals();return add(g,m);}
 // Wheel shell wraps the tire along its circumference, leaving its outside face open.
 function arch(x,z,s){let a=[],ix=[],N=48,K=12;for(let i=0;i<=N;i++){let t=i/N,th=-.19+t*(Math.PI+.38);let r=.80+.035*Math.sin(Math.PI*t);let f=.18+.82*Math.pow(Math.sin(Math.PI*t),.65);for(let j=0;j<=K;j++){let u=j/K*2-1;a.push(x+s*.18+u*.22*f,.74+(r+.07*(1-u*u))*Math.sin(th),z+(r+.07*(1-u*u))*Math.cos(th))}}for(let i=0;i<N;i++)for(let j=0;j<K;j++){let k=i*(K+1)+j,l=k+K+1;ix.push(k,k+1,l,k+1,l+1,l)}let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setIndex(ix);g.computeVertexNormals();add(g,metal);}
 const land=mode===0,bike=mode===1,air=mode===2,sea=mode===3,dive=mode===4,S=bike?.42:air?1.12:sea?1.13:dive?.77:1;
 const path=(s,a)=>a.map(([x,y,z])=>[x*s*S,y,z]);
 // Narrow central cockpit and chassis leave actual open space on both sides.
 ell(0,.62,.03,.61*S,.25,2.85,core);if(!bike)ell(0,1.13,-.10,.85*Math.min(S,1),.35,2.12,black);
 beam([[0,.43,-3.85],[0,.51,-2.7],[0,.66,-1.6],[0,.61,1.2],[0,.54,3.35]],.29,.13,metal);
 for(let s of [-1,1]){
 const B=(p,w,h,m=metal)=>beam(path(s,p),w*(bike?.67:1),h,m);
 const P=(p,w,h,m=metal)=>petal(path(s,p),w*(bike?.65:1),h,m); const Q=(p,w,h,m=metal)=>porous(path(s,p),w*(bike?.65:1),h,m);
 // Forked nose, sweeping shoulder and rear haunch; surfaces leave real apertures.
 P([[.12,.52,-3.80],[.40,.69,-2.98],[.78,.91,-2.18],[.91,1.18,-1.28],[.83,1.32,-.52]],.25,.095,edge);
 P([[.85,1.18,.62],[.80,1.31,1.30],[1.06,1.23,2.02],[.90,.88,2.80],[.24,.52,3.72]],.28,.10,edge);
 P([[.22,.25,-3.78],[.96,.24,-3.20],[1.64,.25,-2.68],[1.88,.32,-1.94]],.26,.055,edge);
 P([[1.76,.35,1.48],[1.99,.37,2.19],[1.51,.34,3.02],[.53,.30,3.78]],.25,.06,edge);
 
 

 B([[.14,.27,-3.65],[1.47,.26,-2.82],[1.86,.30,-1.72],[1.48,.34,-.45],[1.52,.38,.88],[1.98,.32,2.3],[.62,.32,3.65]],.30,.055,edge);
 B([[1.72,1.04,-2.43],[1.95,.66,-1.91],[1.48,.34,-.45],[.96,.67,.38],[.90,1.13,.45]],.24,.060);
 B([[.92,1.16,.48],[.75,1.30,1.25],[.62,1.04,2.15],[.30,.58,3.45]],.24,.060);
 B([[.15,.51,-3.77],[.91,.70,-3.03],[1.43,.93,-2.57]],.035,.018,light);
 
 B([[1.7,1.05,2.32],[1.20,.86,3.06],[.68,.64,3.48]],.038,.022,light);
 P([[1.75,.87,2.48],[1.57,1.05,3.02],[1.16,.90,3.57],[.35,.54,3.92]],.29,.10,metal);
 B([[1.55,.94,3.04],[1.13,.78,3.68],[.38,.51,3.94]],.027,.018,light);
 P([[1.54,.38,2.8],[1.17,.25,3.34],[.57,.20,3.91]],.16,.06,edge);
 for(let j=0;j<2;j++){let z=-.78+j*1.0;B([[.82,.70,z-.2],[1.15,.55,z],[1.48,.37,z+.23]],.065,.05,edge)}

 // Broad, twisted titanium membranes connect the existing structural nodes.
 Q([[.08,.20,-4.12],[.99,.30,-3.49],[1.55,.76,-2.84],[1.36,1.37,-2.35],[1.25,1.20,-1.78],[.79,1.20,-.82]],.49,.095,metal);
 Q([[.79,1.20,-.82],[.87,1.31,-.10],[1.12,1.23,.71],[1.41,1.40,1.66],[1.39,1.48,2.25],[1.35,1.18,3.05],[.89,.94,3.40]],.48,.10,metal);
 P([[.39,.93,-2.0],[.64,1.24,-1.36],[.81,1.38,-.43],[.80,1.39,.38],[.65,1.25,1.45],[.40,.94,2.31]],.14,.055,metal);
 P([[1.76,1.54,2.25],[1.60,1.40,2.81],[1.16,1.14,3.30],[.70,1.02,3.48]],.25,.075,edge);
 P([[1.83,.39,-1.90],[1.51,.47,-1.35],[1.13,.83,-.72],[.85,1.25,-.22]],.29,.075,metal);
 P([[.87,1.25,.32],[1.14,.79,.84],[1.54,.43,1.34],[1.95,.39,2.17]],.30,.08,metal);
 // nested tension ribs, spanning real openings rather than decorating a solid shell
 for(let k=0;k<1;k++){let q=k/2;P([[.94+q*.20,1.19,-.80+q*.55],[1.12+q*.15,.91,-.55+q*.55],[1.38+q*.12,.59,-.26+q*.55],[1.48+q*.04,.36,.04+q*.55]],.09,.042,edge);}
 P([[1.73,1.02,-2.43],[1.48,.97,-2.02],[1.17,.80,-1.65],[.82,.70,-1.35]],.14,.055,metal);
 P([[1.48,.34,-.45],[1.46,.54,-.85],[1.20,.87,-1.08],[.94,1.25,-.82]],.16,.075,metal);
 P([[.90,1.13,.45],[1.16,.95,.78],[1.55,.77,.96],[1.76,.38,1.16]],.19,.075,metal);
 P([[1.44,1.28,1.54],[1.30,1.14,1.93],[1.13,.86,2.43],[.90,.88,2.80]],.15,.065,metal);
 P([[1.62,1.27,-1.62],[1.73,.91,-1.20],[1.63,.64,-.70],[1.48,.34,-.45]],.21,.065,edge);
 P([[1.52,.38,.88],[1.76,.59,1.38],[1.88,.89,1.86],[1.81,1.22,1.83]],.24,.075,edge);
 // Branching buttresses: each branch terminates on the existing primary ribbons.
 P([[1.95,.68,2.12],[1.63,.64,2.49],[1.19,.56,2.88],[.62,.32,3.65]],.20,.065,edge);
 // nested leaf-like apertures near the nose; sharp silver edges, dark inner faces
 P([[.22,.25,-3.78],[.78,.40,-3.29],[1.16,.63,-2.88],[1.27,.74,-2.85]],.18,.055,edge);
 
 if(land||bike){for(let z of [-2.35,2.25]){if(bike&&s<0)continue;let x=bike?0:s*1.69;let o=add(new T.TorusGeometry(.56,.17,16,48),rubber);o.rotation.y=Math.PI/2;o.position.set(x,.74,z);o=add(new T.CylinderGeometry(.43,.43,.23,48),core);o.rotation.z=Math.PI/2;o.position.set(x,.74,z);for(let j=0;j<9;j++){let th=j*Math.PI*2/9;Bwheel(x+s*.145,.74,z,th)} let hub=add(new T.TorusGeometry(.24,.025,10,48),light);hub.rotation.y=Math.PI/2;hub.position.set(x+s*.15,.74,z);let ring=add(new T.TorusGeometry(.43,.028,8,48),metal);ring.rotation.y=Math.PI/2;ring.position.set(x+s*.14,.74,z);if(land){arch(x,z,s);}}}
 if(air){B([[.65,.65,-1.5],[2.6,.68,-.65],[4.8,.57,.65],[3.0,.51,1.48],[.9,.55,2.4]],.32,.09);B([[1,.65,-.9],[2.7,.62,.1],[4.65,.58,.66]],.14,.06,light);}
 if(sea){ell(s*2.05,.33,.1,.48,.33,3.1,edge);B([[1.1,.65,-2.5],[2.05,.59,-1.5],[2.05,.59,2.5]],.32,.065);}
 if(dive){ell(s*.95,.66,.3,.36,.40,2.4,edge);B([[.45,.5,1],[1.7,.5,2],[1.95,.42,2.6]],.18,.07);}
 }
 function Bwheel(x,y,z,t){let p=[.12,.24,.37,.43].map((r,i)=>[x,y+Math.cos(t+i*.19)*r,z+Math.sin(t+i*.19)*r]);petal(p,.052,.035,metal);}


 if(bike){
 const saddle=ell(0,1.42+(female?.10:0),.30,.29,.12,.63,black);ell(0,1.27,-.85,.38,.28,.64,edge);
 for(const sign of [-1,1]){beam([[sign*.13,1.45,-1.22],[sign*.30,2.03,-1.20],[sign*(female?.43:.55),female?2.48:2.42,-1.16]],.055,.045,metal);let peg=add(new T.BoxGeometry(.24,.075,.16),edge);peg.position.set(sign*(female?.38:.53),female?.71:.64,-.22);}
 ell(0,1.49,-1.58,.30,.25,.28,black);
 }
 return root;
}




function createWorldMorphis119(T){
 const car=new T.Group();car.name='MORPHIS-01 V14';const scale=.58;const shell=new T.Group();shell.scale.setScalar(scale);shell.rotation.y=Math.PI;shell.position.y=-.69;car.add(shell);
 const names=['land','bike','air','sea','dive'];const modes=names.map((n,i)=>i===1?buildFittedMorphis119(T,1,false):buildMorphis119(T,i));const femaleBike=buildFittedMorphis119(T,1,true);femaleBike.visible=false; shell.add(...modes,femaleBike);for(const g of [modes[1],femaleBike]){g.position.set(0,.03/.58,-.16/.58);}
 const core=new T.Mesh(new T.SphereGeometry(1,32,20),new T.MeshStandardMaterial({color:0x101923,metalness:.6,roughness:.18}));core.scale.set(.6,.36,1.4);core.position.y=1.0;core.visible=false;shell.add(core);
 const N=1800,particles=new T.InstancedMesh(new T.BoxGeometry(.105,.018,.080),new T.MeshStandardMaterial({color:0xffffff,metalness:.78,roughness:.24}),N);particles.frustumCulled=false;particles.visible=false;shell.add(particles);
 let current=0,target=0,progress=1,female=false,seed=9182;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};const dummy=new T.Object3D(),col=new T.Color(),phase=Array.from({length:N},()=>random()*6.283);const samples=new Map(),lists=new Map();
 function active(i){return i===1&&female?femaleBike:modes[i]}
 function parts(g){if(lists.has(g))return lists.get(g);g.updateMatrixWorld(true);const list=[];g.traverse(o=>{if(!o.isMesh)return;o.geometry.computeBoundingBox();const p=o.geometry.boundingBox.getCenter(new T.Vector3()).applyMatrix4(o.matrix).applyMatrix4(g.matrix);list.push({o,z:p.z});});lists.set(g,list);return list}
 function sample(g){if(samples.has(g))return samples.get(g);const list=parts(g),out=[];for(let i=0;i<N;i++){const o=list[Math.floor(random()*list.length)].o,p=o.geometry.attributes.position,j=Math.floor(random()*p.count);out.push({p:new T.Vector3().fromBufferAttribute(p,j).applyMatrix4(o.matrix).applyMatrix4(g.matrix),c:o.material.color.clone()});}out.sort((a,b)=>a.p.z-b.p.z);samples.set(g,out);return out}
 const smooth=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
 function update(mode,dt){let next=names.indexOf(String(mode).toLowerCase());if(next<0)return;if(next!==target){current=progress<.5?current:target;target=next;progress=0}progress=Math.min(1,progress+Math.max(0,dt)/5.2);let a=active(current),b=active(target);for(const g of [...modes,femaleBike])g.visible=false;
 if(progress>=1){b.visible=true;for(const {o} of parts(b))o.visible=true;particles.visible=core.visible=false;current=target;return}
 a.visible=b.visible=true;core.visible=true;particles.visible=true;let t=progress;
 for(const {o,z} of parts(a)){let d=Math.max(0,Math.min(.62,(z+4.2)/8.4*.62));o.visible=t<d+.22;}
 for(const {o,z} of parts(b)){let d=Math.max(0,Math.min(.62,(z+4.2)/8.4*.62));o.visible=t>d+.30;}
 const A=sample(a),B=sample(b);let n=0;for(let j=0;j<N;j++){let d=Math.max(0,Math.min(.62,(A[j].p.z+4.2)/8.4*.62)),k=smooth((t-d)/.38);if(k<=0||k>=1)continue;let sp=Math.sin(Math.PI*k),ph=phase[j]+k*4.8;dummy.position.copy(A[j].p).lerp(B[j].p,k);dummy.position.x+=Math.cos(ph)*sp*.24;dummy.position.y+=sp*.17;dummy.position.z+=Math.sin(ph)*sp*.19;dummy.rotation.set(ph*.22,k*2.9,ph*.12);dummy.scale.set(1.2,.65,1);dummy.updateMatrix();particles.setMatrixAt(n,dummy.matrix);col.copy(A[j].c).lerp(B[j].c,k);particles.setColorAt(n,col);n++;}particles.count=n;particles.instanceMatrix.needsUpdate=true;if(particles.instanceColor)particles.instanceColor.needsUpdate=true;
 }
 const channels={main:[],sub:[],energy:[],jet:[]};for(const g of [...modes,femaleBike])g.traverse(o=>{if(o.isMesh&&o.material?.color){let c=o.material.color.getHex();let k=c===0xb4c4d6?'main':c===0x75e4f5?'energy':c===0x394958?'sub':null;if(k&&!channels[k].includes(o.material))channels[k].push(o.material)}});
 const api={car,length:4.78,width:2.35,duration:5.2,channels,color:channels.main[0],get progress(){return progress},update,snapshot:()=>({mode:names[target],progress,variant:female?'FEMALE':'MALE'}),setGender(n){female=n==='FEMALE';},bikeOffset:new T.Vector3(0,.03,.16)};update('land',5.2);return api;
}


function createHumanWorld119(T,game){
const clamp=x=>Math.max(0,Math.min(1,x)),ease=x=>{x=clamp(x);return x*x*(3-2*x)};
function pose(m,k,t){let count=m.counts[k],N=m.nv*3,arr=m.frames[k],loop=k==='walk'||k==='run',f=Math.max(0,t*(k==='jump'?30:15));if(!loop)f=Math.min(count-1,f);let i=Math.floor(f)%count,j=loop?(i+1)%count:Math.min(count-1,i+1),w=f%1;let prev=loop?(i-1+count)%count:Math.max(0,i-1),next=loop?(j+1)%count:Math.min(count-1,j+1);let out=new Float32Array(N);for(let n=0;n<N;n++){let A=arr[prev*N+n],B=arr[i*N+n],C=arr[j*N+n],D=arr[next*N+n];out[n]=B+.5*w*(C-A+w*(2*A-5*B+4*C-D+w*(-A+3*B-3*C+D)))}return out}
function walking(m,t){const dur=(m.counts.start-1)/15;if(t<=dur)return pose(m,'start',t);return pose(m,'walk',t-dur)}
function offset(p,x,y,z){for(let i=0;i<p.length;i+=3){p[i]+=x;p[i+1]+=y;p[i+2]+=z}return p}
function blend(p,q,u){for(let i=0;i<p.length;i++)p[i]=p[i]*(1-u)+q[i]*u;return p}
// Close approach and a deliberate quarter-turn before mounting.
function turnAtFeet(p,angle){let x=0,z=0,n=0;for(let i=0;i<p.length;i+=3){if(p[i+1]<-.43){x+=p[i];z+=p[i+2];n++}}if(!n)return p;x/=n;z/=n;let c=Math.cos(angle),s=Math.sin(angle);for(let i=0;i<p.length;i+=3){let X=p[i]-x,Z=p[i+2]-z;p[i]=x+c*X+s*Z;p[i+2]=z-s*X+c*Z}return p}
function closeStand(m){return pose(m,'mount',0)}
function evaluate(m,mode,t){if(mode==='walk')return [walking(m,t),'歩行'];if(mode!=='bike')return [pose(m,mode,t),mode==='run'?'走行':'待機'];
 const approach=2.8, turn=.85, pause=.20, duration=5.4;
 if(t<approach){let w=walking(m,t),settle=ease((t-2.0)/.8);offset(w,-.27,0,-1.15*(1-ease(t/approach)));blend(w,closeStand(m),settle);return [w,'車体のすぐ横へ接近']}
 if(t<approach+turn){let k=ease((t-approach)/turn);return [turnAtFeet(closeStand(m),Math.PI*.28*k),'車体側へ横を向く']}
 if(t<approach+turn+pause)return [turnAtFeet(closeStand(m),Math.PI*.28),'車体横で準備'];
 let u=(t-approach-turn-pause)/duration;
 if(u>=1)return [pose(m,'bike',0),'乗車完了'];
 let knots=[[0,0],[.20,.13],[.38,.32],[.62,.58],[.83,.81],[1,1]];let j=0;while(j<knots.length-2&&u>knots[j+1][0])j++;let A=knots[j],B=knots[j+1],w=(u-A[0])/(B[0]-A[0]);let prev=knots[Math.max(0,j-1)],next=knots[Math.min(knots.length-1,j+2)];let d0=j===0?0:(B[1]-prev[1])/(B[0]-prev[0]),d1=j===knots.length-2?0:(next[1]-A[1])/(next[0]-A[0]);let f=(2*w*w*w-3*w*w+1)*A[1]+(w*w*w-2*w*w+w)*d0*(B[0]-A[0])+(-2*w*w*w+3*w*w)*B[1]+(w*w*w-w*w)*d1*(B[0]-A[0]);
 let p=pose(m,'mount',f*(m.counts.mount-1)/15);turnAtFeet(p,Math.PI*.28*(1-ease(u/.23)));if(u>.94)blend(p,pose(m,'bike',0),ease((u-.94)/.06));return [p,u<.23?'横向きから腰を回す':u<.78?'右足を軸に左足をまたぐ':'着座・右足をステップへ'];}

 const panel=document.createElement('div');panel.id='human119';panel.style.cssText='position:fixed;z-index:10;left:12px;top:155px;max-width:240px;padding:8px;background:#132332ed;border:1px solid #507089;border-radius:8px;color:#dbeef6;font:12px system-ui';panel.innerHTML='<div style="font-weight:bold">PLAYER · WORLD119</div><select id="humanGender119"><option value="MALE">男性 Dreyar</option><option value="FEMALE">女性 Eve</option></select> <button id="humanToggle119">降車 / 徒歩</button><div id="humanStatus119">車内・Pで降車</div><small>WASD / Shift / Space / P・E</small>';document.body.append(panel);
 const gender=panel.querySelector('select'),button=panel.querySelector('button'),status=panel.querySelector('#humanStatus119');
 let data=null,loading=null,mesh=null,person='MALE',state='car',clock=0,kind='idle',prev=null,blendTime=1,shown=null,jump=-1,heading=0;const pos=new T.Vector3(),delta=new T.Vector3(),view=new T.Vector3();let gen=0;let mountOffset=new T.Vector3(),mountYaw=0;
 function decode(s){let b=atob(s),a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i);return a}
 async function load(){if(data)return data;if(loading)return loading;loading=(async()=>{status.textContent='人物データ読み込み中';if(!window.WORLD119_HUMAN_PACKED){const chunks=[];for(let i=1;i<=5;i++){const name='human_'+String(i).padStart(2,'0')+'.js';await new Promise((resolve,reject)=>{let s=document.createElement('script');s.src=name;s.onload=()=>{s.remove();resolve()};s.onerror=()=>{s.remove();reject(Error('Missing file: '+name))};document.head.append(s)});if(typeof window.WORLD119_HUMAN_CHUNK!=='string')throw Error('Invalid file: '+name);chunks.push(window.WORLD119_HUMAN_CHUNK);delete window.WORLD119_HUMAN_CHUNK;}window.WORLD119_HUMAN_PACKED=chunks.join('');}const packed=decode(window.WORLD119_HUMAN_PACKED);const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).text();let d=JSON.parse(raw);for(const m of Object.values(d)){for(const k in m.frames)m.frames[k]=new Float32Array(decode(m.frames[k]).buffer);m.uv=new Float32Array(decode(m.uv).buffer)}data=d;delete window.WORLD119_HUMAN_PACKED;return d;})();try{return await loading}catch(e){loading=null;status.textContent='人物読み込み失敗: '+e.message;throw e}}
 async function select(n){let token=++gen;try{await load();const m=data[n],img=new Image();img.src='data:image/jpeg;base64,'+m.texture;await img.decode();if(token!==gen)return;const tex=new T.Texture(img);tex.colorSpace=T.SRGBColorSpace;tex.needsUpdate=true;tex.anisotropy=8;const ix=Uint32Array.from(m.faces.flat()),g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(ix.length*3),3));g.setAttribute('normal',new T.BufferAttribute(new Float32Array(ix.length*3),3));g.setAttribute('uv',new T.BufferAttribute(m.uv,2));if(mesh){mesh.removeFromParent();mesh.material.map.dispose();mesh.material.dispose();mesh.geometry.dispose();}mesh=new T.Mesh(g,new T.MeshStandardMaterial({map:tex,roughness:.88,side:T.DoubleSide}));mesh.frustumCulled=false;mesh.scale.setScalar(2);mesh.userData.indices=ix;mesh.userData.normals=new Float32Array(m.nv*3);mesh.visible=false;game.scene.add(mesh);person=n;game.gender(n);clock=0;kind='idle';prev=shown=null;status.textContent='人物準備完了';}catch(e){status.textContent='人物準備失敗: '+e.message}}
 gender.onchange=()=>{if(state!=='car'){gender.value=person;return;}select(gender.value)};
 function updateMesh(p){if(!mesh)return;const ix=mesh.userData.indices,nn=mesh.userData.normals,q=mesh.geometry.attributes.position.array,ns=mesh.geometry.attributes.normal.array;nn.fill(0);for(let i=0;i<ix.length;i+=3){let a=ix[i]*3,b=ix[i+1]*3,c=ix[i+2]*3,ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2],vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2],x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;for(let j of [a,b,c]){nn[j]+=x;nn[j+1]+=y;nn[j+2]+=z;}}for(let i=0;i<ix.length;i++){let j=ix[i]*3,k=i*3,L=Math.hypot(nn[j],nn[j+1],nn[j+2])||1;for(let d=0;d<3;d++){q[k+d]=p[j+d];ns[k+d]=nn[j+d]/L;}}mesh.geometry.attributes.position.needsUpdate=true;mesh.geometry.attributes.normal.needsUpdate=true;shown=p;}
 function change(next){if(kind===next)return;prev=shown?.slice()||null;blendTime=0;kind=next;clock=0;}
 async function toggle(){if(!game.allowed())return;if(!mesh){await select(gender.value);if(!mesh)return;}if(state==='mount'){return}if(state==='car'){if(!game.canExit()){status.textContent='陸上で停止してから降車';return}state='walk';clock=0;kind='idle';jump=-1;heading=game.yaw();const rig=game.rig;rig.updateMatrixWorld(true);pos.copy(rig.localToWorld(new T.Vector3(-1.5,-.69,0)));const floor=game.ground(pos.x,pos.y,pos.z);if(floor!==null&&Number.isFinite(floor))pos.y=floor;game.scene.add(mesh);mesh.visible=true;button.textContent='乗車 (E / P)';game.clear();}else if(state==='walk'){let d=pos.distanceTo(game.rig.position);if(d>3.0){status.textContent='車両の近くへ戻ってください';return}if(game.isBike()){state='mount';clock=0;prev=shown?.slice()||null;game.rig.updateMatrixWorld(true);mountOffset.copy(game.rig.worldToLocal(pos.clone()));mountOffset.y=0;mountYaw=heading-game.yaw();game.rig.add(mesh);mesh.position.set(0,.32,0);mesh.rotation.set(0,0,0);game.clear();}else{state='car';button.textContent='降車 / 徒歩';mesh.visible=false;game.clear();}}}
 button.onclick=()=>{button.blur();toggle();};
 const pressed=new Set();window.addEventListener('blur',()=>pressed.clear());window.addEventListener('keydown',e=>{if(e.target?.matches?.('input,select,textarea'))return;if(!game.allowed())return;if(e.code==='KeyP'||(e.code==='KeyE'&&(state!=='car'||game.canExit()))){e.preventDefault();e.stopImmediatePropagation();if(!e.repeat)toggle();return}if(state==='car')return;if(['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','ShiftLeft','ShiftRight','Space','KeyF','KeyB','KeyQ','KeyR','KeyG','KeyT'].includes(e.code)){e.preventDefault();e.stopImmediatePropagation();pressed.add(e.code);if(e.code==='Space'&&!e.repeat&&state==='walk'&&jump<0)jump=0;}},true);
 window.addEventListener('keyup',e=>{pressed.delete(e.code);if(state!=='car'&&['KeyW','KeyA','KeyS','KeyD','ArrowUp','ArrowDown','ArrowLeft','ArrowRight','Space','ShiftLeft','ShiftRight'].includes(e.code)){e.stopImmediatePropagation();}},true);
 function step(dt){panel.hidden=!game.show();if(!mesh){if(game.isBike()&&game.show()&&!loading)select(gender.value);return}if(!game.show()){mesh.visible=false;return}const m=data[person];clock+=dt;
 if(state==='car'){const riding=game.isBike();mesh.visible=riding;status.textContent=riding?'BIKE · 乗車中':'車内 · Pで降車';if(riding){if(mesh.parent!==game.rig)game.rig.add(mesh);mesh.position.set(0,.32,0);mesh.rotation.set(0,0,0);if(kind!=='bike'){kind='bike';updateMesh(pose(m,'bike',0));}}return}
 if(state==='mount'){mesh.visible=true;let [p,label]=evaluate(m,'bike',clock);if(clock<1.25){const k=ease(clock/1.25);if(prev)blend(p,prev,1-k);mesh.position.set(mountOffset.x*(1-k),.32,mountOffset.z*(1-k));mesh.rotation.y=mountYaw*(1-k);}else{mesh.position.set(0,.32,0);mesh.rotation.y=0;}updateMesh(p);status.textContent=label;if(clock>=9.25){state='car';kind='bike';button.textContent='降車 / 徒歩';game.clear();}return}
 if(!game.allowed())pressed.clear();let x=Number(pressed.has('KeyD')||pressed.has('ArrowRight'))-Number(pressed.has('KeyA')||pressed.has('ArrowLeft')),z=Number(pressed.has('KeyW')||pressed.has('ArrowUp'))-Number(pressed.has('KeyS')||pressed.has('ArrowDown'));const stick=game.walkInput?.();if(stick){x+=stick.x;z+=stick.z;}let moving=Math.hypot(x,z)>.12,run=pressed.has('ShiftLeft')||pressed.has('ShiftRight');if(moving){let yaw=game.cameraYaw();heading=yaw+Math.atan2(-x,z);delta.set(Math.sin(heading),0,Math.cos(heading)).multiplyScalar(dt*(run?4.6:1.65));let nx=pos.x+delta.x,nz=pos.z+delta.z,y=game.ground(nx,pos.y,nz);if(y!==null&&Math.abs(y-pos.y)<.55)pos.set(nx,y,nz);}change(moving?(run?'run':'walk'):'idle');let p=kind==='walk'?walking(m,clock):pose(m,kind,clock);if(jump>=0){jump+=dt;let duration=(m.counts.jump-1)/30;p=pose(m,'jump',Math.min(jump,duration));if(jump<.2&&shown)blend(p,shown,1-ease(jump/.2));if(jump>=duration){jump=-1;prev=p.slice();blendTime=0;}}else if(prev&&blendTime<.4){blendTime+=dt;blend(p,prev,1-ease(blendTime/.4));}if(mesh.parent!==game.scene)game.scene.add(mesh);mesh.position.set(pos.x,pos.y+1.01,pos.z);mesh.rotation.set(0,heading,0);mesh.visible=true;updateMesh(p);status.textContent=jump>=0?'ジャンプ':moving?(run?'走行':'歩行'):'徒歩待機';}
 function camera(dt){if(state!=='walk'||!mesh)return;let a=heading+game.orbit();view.set(pos.x-Math.sin(a)*4.3,pos.y+2.65,pos.z-Math.cos(a)*4.3);game.camera.position.lerp(view,1-Math.exp(-8*dt));game.camera.lookAt(pos.x,pos.y+1.18,pos.z);}
 return {step,camera,active:()=>state!=='car',get state(){return state},snapshot:()=>({person,state,loaded:!!data,kind,jump}),select};
}
