def stage53(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage53 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Refine existing grid intervals only over the northern natural landscape.
    # All original grid lines remain; protected southern/coastal features keep their coordinates.
    once("const joinedGeo36E=new THREE.PlaneGeometry(2140,1580,140,96);\njoinedGeo36E.rotateX(-Math.PI/2);joinedGeo36E.translate(0,0,-590);",
         """function terrainAxis53(start,end,n,lo,hi){
 const a=[start],step=(end-start)/n;
 for(let i=0;i<n;i++){const x=start+i*step,y=x+step,refine=x>=lo&&y<=hi;const pieces=refine?3:1;for(let j=1;j<=pieces;j++)a.push(j===pieces?y:x+(y-x)*j/pieces);}
 return a;
}
const terrainX53=terrainAxis53(-1070,1070,140,-640,640),terrainZ53=terrainAxis53(-1380,200,96,-1380,-580);
const joinedGeo36E=new THREE.PlaneGeometry(2140,1580,terrainX53.length-1,terrainZ53.length-1);
joinedGeo36E.rotateX(-Math.PI/2);
{const p=joinedGeo36E.attributes.position,uv=joinedGeo36E.attributes.uv;let i=0;
 for(const z of terrainZ53)for(const x of terrainX53){p.setXYZ(i,x,0,z);uv.setXY(i,(x+1070)/2140,1-(z+1380)/1580);i++;}}
""")
    once("function joinedHeight36E(x,z){\n const modified=estateHeight122(x,z);",
         """// Immutable road/lake proximity index. Smoothly fade relief outside the protected natural region.
const terrainKeep53=new Map(),terrainKeepCell53=48;
function terrainProtectSegment53(ax,az,bx,bz,r){
 const s={ax,az,bx,bz,r},pad=r+28;
 if(Math.max(ax,bx)+pad<-600||Math.min(ax,bx)-pad>600||Math.max(az,bz)+pad<-1380||Math.min(az,bz)-pad>-620)return;
 for(let x=Math.floor((Math.min(ax,bx)-pad)/terrainKeepCell53);x<=Math.floor((Math.max(ax,bx)+pad)/terrainKeepCell53);x++)
  for(let z=Math.floor((Math.min(az,bz)-pad)/terrainKeepCell53);z<=Math.floor((Math.max(az,bz)+pad)/terrainKeepCell53);z++){const k=x+','+z;if(!terrainKeep53.has(k))terrainKeep53.set(k,[]);terrainKeep53.get(k).push(s);}
}
for(const road of [...roadPaths45,...guardrailPaths20]){
 const pts=road.points;if(!pts||pts.length<2)continue;
 for(let i=1;i<pts.length;i++){const a=pts[i-1],b=pts[i];if(a.length<2||b.length<2)continue;terrainProtectSegment53(a[0],a.length===3?a[2]:a[1],b[0],b.length===3?b[2]:b[1],Math.max(14,(road.width||8)*.5+9));}
}
for(const poly of [...lakePolys27.map(l=>l.poly),westLakeClosure27]){
 for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];terrainProtectSegment53(a[0]-WATER_MAP_W*.5,a[1]-WATER_MAP_H*.5,b[0]-WATER_MAP_W*.5,b[1]-WATER_MAP_H*.5,22);}
}
function terrainMask53(x,z,h){
 if(z>=-620||z<=-1380||Math.abs(x)>=600||h<8)return 0;
 if(lakeContains35(x+WATER_MAP_W*.5,z+WATER_MAP_H*.5))return 0;
 let w=THREE.MathUtils.smoothstep(-z,620,710)*(1-THREE.MathUtils.smoothstep(-z,1300,1380))*(1-THREE.MathUtils.smoothstep(Math.abs(x),530,600))*THREE.MathUtils.smoothstep(h,8,19);
 for(const s of terrainKeep53.get(Math.floor(x/48)+','+Math.floor(z/48))||[]){
  const dx=s.bx-s.ax,dz=s.bz-s.az,t=THREE.MathUtils.clamp(((x-s.ax)*dx+(z-s.az)*dz)/Math.max(.001,dx*dx+dz*dz),0,1);
  const d=Math.hypot(x-s.ax-dx*t,z-s.az-dz*t);
  w=Math.min(w,THREE.MathUtils.smoothstep(d,s.r,s.r+28));if(w===0)break;
 }
 return w;
}
function terrainRelief53(x,z,w){
 // Rounded hills plus smaller asymmetric ridges and erosion gullies. No randomness per frame.
 const a=x*.061+1.4*Math.sin(z*.024),b=z*.073+1.2*Math.sin(x*.031);
 const broad=3.1*Math.sin(a)*Math.cos(b)+1.8*Math.sin(x*.112-z*.064+.9*Math.sin(z*.051));
 const small=.85*Math.sin(x*.215+z*.143)*Math.cos(z*.189-x*.086);
 const gully=-.85*Math.pow(.5+.5*Math.sin(x*.12+z*.091+.8*Math.sin(z*.044)),3);
 return w*(broad+small+gully);
}
function joinedHeight36E(x,z){
 const h=baseJoinedHeight53(x,z),w=terrainMask53(x,z,h);return w===0?h:Math.max(0,h+terrainRelief53(x,z,w));
}
function baseJoinedHeight53(x,z){
 const modified=estateHeight122(x,z);""")
    # Avoid applying relief to the separate estate heightfield (already returned unchanged by the mask).
    # Preserve existing slope-aware terrain colors, then add moss/earth patches only on the refined natural land.
    once("terrainAudit44.outputTriangles=idx44.length/3;",
         """{const pp=joinedGeo36E.attributes.position,cc=joinedGeo36E.attributes.color,nn=joinedGeo36E.attributes.normal;
 for(let i=0;i<pp.count-estateTerrain122.v.length/3;i++){
  const x=pp.getX(i),y=pp.getY(i),z=pp.getZ(i);if(z>=-620||z<=-1380||Math.abs(x)>=600)continue;
  const w=terrainMask53(x,z,baseJoinedHeight53(x,z));if(w<.01)continue;
  const patch=.5+.5*Math.sin(x*.127+1.1*Math.sin(z*.059))*Math.cos(z*.116-x*.027);
  const earth=w*THREE.MathUtils.smoothstep(patch,.58,.91)*.47*(.4+.6*Math.abs(nn.getY(i)));
  const variation=1+w*.09*Math.sin(x*.21+z*.19);
  cc.setXYZ(i,THREE.MathUtils.lerp(cc.getX(i),.31,earth)*variation,THREE.MathUtils.lerp(cc.getY(i),.275,earth)*variation,THREE.MathUtils.lerp(cc.getZ(i),.155,earth)*variation);
 }cc.needsUpdate=true;}
terrainAudit44.outputTriangles=idx44.length/3;""")
    # More terrain culling granularity without duplicating the shared attribute buffers.
    once("const key=Math.floor(x/3/256)+','+Math.floor(z/3/256);",
         "const key=Math.floor(x/3/160)+','+Math.floor(z/3/160);")
    # Warm the interior sightline too; it was the largest remaining first-view upload spike.
    once("['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1]],",
         """['room_1f',[6.4,2.4,1.65],[15,9,1.1]],
    ['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1]],""")
    once("warm52.done=warm52.views.length===4", "warm52.done=warm52.views.length===5")
    # Keep additional verification separate from the residence's previous four test views.
    once("return {rows,warmup:warm52,perf:window.world159ResidencePerf48()};",
         """// Actual world terrain views, separate from the house frames.
   const oldFog53=scene.fog,oldFar53=camera.far,oldShadow53=renderer.shadowMap.enabled;
   try{
    scene.fog=fog48;camera.far=950;camera.updateProjectionMatrix();renderer.shadowMap.enabled=false;
    for(const [name,x,z,alt,dx,dz] of [['terrain_ground',120,-1010,2.2,32,-42],['terrain_overview',-70,-1030,58,110,-165]]){
     const h=joinedHeight36E(x,z);camera.position.set(x,h+alt,z);camera.lookAt(x+dx,joinedHeight36E(x+dx,z+dz)+1.2,z+dz);
     updateTreeLOD47();cityLod118?.update(camera);renderer.render(scene,camera);
     rows.push({name,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
    }
   }finally{scene.fog=oldFog53;camera.far=oldFar53;camera.updateProjectionMatrix();renderer.shadowMap.enabled=oldShadow53;}
   return {rows,warmup:warm52,terrain:{gridX:terrainX53.length-1,gridZ:terrainZ53.length-1,outputTriangles:terrainAudit44.outputTriangles},perf:window.world159ResidencePerf48()};""")
    return html
