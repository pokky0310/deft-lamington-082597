def stage63(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,('Stage63 anchor',old[:120],html.count(old))
        html=html.replace(old,new,1)
    once('woodlandSurface118.release();\ntreeStem32.name=', '''// Thin the original procedural forest before building any LOD or collision/planning records.
const originalForestCount63=treeCount32;
const forestDensity63=(()=>{
 const target=Math.min(treeCount32,1200),grid=new Map(),kept=[],chosen=new Set();
 const hash=i=>{let n=Math.imul(i+1,0x9e3779b1);n=Math.imul(n^(n>>>16),0x85ebca6b);return ((n^(n>>>13))>>>0)/4294967296;};
 const score=(r,i)=>hash(i)+.31*Math.sin(r.x*.008+Math.cos(r.z*.006)*1.8)+.19*Math.cos(r.z*.013-r.x*.004);
 const order=forestRecords47.map((r,i)=>({i,s:score(r,i)})).sort((a,b)=>b.s-a.s||a.i-b.i);
 const size=20,key=(x,z)=>x+','+z;
 function add(i,spacing){const r=forestRecords47[i],cx=Math.floor(r.x/size),cz=Math.floor(r.z/size);
  for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++)for(const q of grid.get(key(cx+dx,cz+dz))||[]){if((r.x-q.x)**2+(r.z-q.z)**2<spacing*spacing)return false;}
  const k=key(cx,cz);if(!grid.has(k))grid.set(k,[]);grid.get(k).push(r);kept.push(i);chosen.add(i);return true;}
 for(const spacing of [18,12,7,0]){for(const {i} of order){if(kept.length>=target)break;if(!chosen.has(i))add(i,spacing);}if(kept.length>=target)break;}
 kept.sort((a,b)=>a-b);const m=new THREE.Matrix4(),records=kept.map(i=>forestRecords47[i]);
 kept.forEach((i,j)=>{treeStem32.getMatrixAt(i,m);treeStem32.setMatrixAt(j,m);treeCanopy32.getMatrixAt(i,m);treeCanopy32.setMatrixAt(j,m);});
 forestRecords47.length=0;for(const r of records)forestRecords47.push(r);treeCount32=records.length;
 return {before:originalForestCount63,after:treeCount32,retainedOriginalPositions:true};
})();
woodlandSurface118.release();
treeStem32.name=''')
    once("Array.from({length:4},(_,i)=>{const a=i*2.39996323,r=i===0?0:.15;", "Array.from({length:3},(_,i)=>{const a=i*2.39996323,r=i===0?0:.16;")
    once("makeScale(.38,.44,.40)","makeScale(.33,.40,.35)")
    once("for(let i=0;i<28;i++){const a=i*2.39996323,h=-.78+1.56*(i+.5)/28,r=Math.sqrt(1-h*h),size=.12+.09*((i*37%17)/16),b=positions.length/3;", "for(let i=0;i<52;i++){const a=i*2.39996323,h=-.91+1.82*(i+.5)/52,r=Math.sqrt(1-h*h),size=.077+.065*((i*37%17)/16),b=positions.length/3;")
    once("centre.set(Math.cos(a)*r*.31,h*.36,Math.sin(a)*r*.31);", "const layer=.88+.16*Math.sin(i*3.13);centre.set(Math.cos(a)*r*.37*layer,h*.39,Math.sin(a)*r*.37*layer);")
    once("[[-1,0,0],[-.24,-.47,.10],[.32,-.35,.12],[1,0,0],[.32,.35,.12],[-.24,.47,.10],[0,0,.24]]", "[[-1,0,0],[-.36,-.43,.08],[.38,-.31,.10],[1,0,-.12],[.38,.31,.10],[-.36,.43,.08],[0,0,.29]]")
    once("curveTube58(branch,.025-.0015*(i%4),.004,3,4,p,ix);", "curveTube58(branch,.025-.0015*(i%4),.004,4,5,p,ix);")
    once("if(shape.material!=='bark')material.side=THREE.DoubleSide;material.transparent=true;nearMats.push(material);", "if(shape.material!=='bark'){material.side=THREE.DoubleSide;material.forceSinglePass=true;}material.transparent=true;nearMats.push(material);")
    once("originalForestCount:treeCount32,newForestCount:", "originalForestCount:originalForestCount63,density:forestDensity63,newForestCount:")
    once("updateWorld46Lighting();\n updateDiveView52(dt);clearVolcanoCamera61();", "updateWorld46Lighting();\n if(!human119.active())updateDiveView52(dt);clearVolcanoCamera61();")
    once("const [x,y]=xy(p.x,p.z),[px,py]=xy(rig.position.x,rig.position.z);", "const player=mapPlayer62(),[x,y]=xy(p.x,p.z),[px,py]=xy(player.x,player.z);")
    once("curveRockTriangles:bedRock52.index.count/3,rockVariants:", "forestDensity:forestDensity63,curveRockTriangles:bedRock52.index.count/3,rockVariants:")
    return html
