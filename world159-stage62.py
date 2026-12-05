def stage62(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage62 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Stage61 grass uses the real triangle height index, but the original forest builder
    # released it completely. Keep ONLY cells which intersect the grass generation area.
    once("},release(){cells.clear();}};",
         """},release(){
  for(const key of cells.keys()){
   const cx=Math.round(key/128),cz=key-cx*128;
   if(cx*size>=590||(cx+1)*size<=-590||cz*size>=-620||(cz+1)*size<=-1330)cells.delete(key);
  }
 },stats:()=>({cells:cells.size})};""")
    # Avoid repeated raycasts for each upright vehicle vertex; cache the exact
    # local extrema by attribute version. Tilted geometry still uses the exact old scan.
    once("function parkingMinY39(T,object){",
         "const parkingYBounds62=new WeakMap();\nfunction parkingMinY39(T,object){")
    once("const e=m.elements;\n  for(let i=0;i<attr.count;i++){",
         """const e=m.elements;
  if(e[1]===0&&e[9]===0){
   let b=parkingYBounds62.get(attr);
   if(!b||b.version!==attr.version||b.count!==attr.count){let lo=Infinity,hi=-Infinity;for(let i=0;i<attr.count;i++){const y=attr.getY(i);if(Number.isFinite(y)){lo=Math.min(lo,y);hi=Math.max(hi,y);}}b={lo,hi,version:attr.version,count:attr.count};parkingYBounds62.set(attr,b);}
   const y=e[5]*(e[5]>=0?b.lo:b.hi)+e[13];if(Number.isFinite(y)&&y<min)min=y;return;
  }
  for(let i=0;i<attr.count;i++){""")
    # Navigation should follow the character while walking/swimming, not the parked car.
    once("function drawMap59(canvas,full){\n const g=canvas.getContext('2d'),w=canvas.width,h=canvas.height,player=rig.position;",
         """const mapActor62=new THREE.Vector3(),mapRoadBounds62=new WeakMap();
function mapPlayer62(){
 const actor=human119.state==='walk'?human119.actor():null;
 return actor?actor.getWorldPosition(mapActor62):rig.position;
}
function mapHeading62(){
 const actor=human119.state==='walk'?human119.actor():null;return actor?actor.rotation.y:carYaw;
}
function mapRoadVisible62(road,cx,cz,s,w,h){
 let b=mapRoadBounds62.get(road);
 if(!b||b.points!==road.points||b.count!==road.points.length){
  let minX=Infinity,minZ=Infinity,maxX=-Infinity,maxZ=-Infinity;
  for(const [x,z] of road.points){minX=Math.min(minX,x);minZ=Math.min(minZ,z);maxX=Math.max(maxX,x);maxZ=Math.max(maxZ,z);}
  b={points:road.points,count:road.points.length,minX,minZ,maxX,maxZ};mapRoadBounds62.set(road,b);
 }
 const pad=(road.width||0)+5/s;
 return b.maxX>=cx-w/(2*s)-pad&&b.minX<=cx+w/(2*s)+pad&&b.maxZ>=cz-h/(2*s)-pad&&b.minZ<=cz+h/(2*s)+pad;
}
function drawMap59(canvas,full){
 const g=canvas.getContext('2d'),w=canvas.width,h=canvas.height,player=mapPlayer62();""")
    once("for(const road of mapData59.roads){\n  g.beginPath();road.points.forEach",
         "for(const road of mapData59.roads){\n  if(!full&&!mapRoadVisible62(road,cx,cz,s,w,h))continue;\n  g.beginPath();road.points.forEach")
    once("g.save();g.translate(px,py);g.rotate(-carYaw);",
         "g.save();g.translate(px,py);g.rotate(-mapHeading62());")
    once("const x=marker.x-rig.position.x,z=marker.z-rig.position.z;",
         "const player=mapPlayer62(),x=marker.x-player.x,z=marker.z-player.z;")
    once("$('mapDistance59').textContent=(target.id==='garage'?'G ':target.label+' ')+compass+' '+meters+'m';\n  $('mapGuide59').textContent=destination59?destination59.name+' · '+compass+' '+meters+'m（直線距離）':'';",
         """const distanceText=(target.id==='garage'?'G ':target.label+' ')+compass+' '+meters+'m',guideText=destination59?destination59.name+' · '+compass+' '+meters+'m（直線距離）':'';
  if($('mapDistance59').textContent!==distanceText)$('mapDistance59').textContent=distanceText;
  if($('mapGuide59').textContent!==guideText)$('mapGuide59').textContent=guideText;""")
    # Three deterministic asymmetric rock profiles, each with the exact same original bounds.
    once("new THREE.Vector2(.95,.83),new THREE.Vector2(1.04,.43),new THREE.Vector2(.91,.19)",
         "new THREE.Vector2(.95+.09*Math.sin(phase),.83-.07*Math.sin(phase)),new THREE.Vector2(1.04-.10*Math.sin(phase),.43+.08*Math.cos(phase)),new THREE.Vector2(.91+.06*Math.cos(phase),.19)")
    once("new THREE.Vector2(1.16,-.12),new THREE.Vector2(.88,-.69)",
         "new THREE.Vector2(1.16+.11*Math.sin(phase),-.12-.07*Math.sin(phase)),new THREE.Vector2(.88-.08*Math.cos(phase),-.69)")
    once("{const old=bedRock52;bedRock52=curveRock59(old);old.dispose();}",
         "{const old=bedRock52;bedRock52=curveRock59(old);bedRock52.userData.variants62=[bedRock52,curveRock59(old,3),curveRock59(old,7)];old.dispose();}")
    once("i===1?bedPlant52:i===2?geometry47.round:bedRock52,bedDebrisMaterials52[i]",
         "i===1?bedPlant52:i===2?geometry47.round:bedRock52.userData.variants62[((Math.imul(cx,31)^Math.imul(cz,17))>>>0)%3],bedDebrisMaterials52[i]")
    once("curveRockTriangles:bedRock52.index.count/3};",
         "curveRockTriangles:bedRock52.index.count/3,rockVariants:bedRock52.userData.variants62.length,grassHeightIndex:woodlandSurface118.stats()};")
    return html
