def stage50(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage50 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    once("loadAsset159('assets/CLIFF_HOUSE_V84_WORLD.glb')",
         "loadAsset159(touchDevice40?'assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb':'assets/CLIFF_HOUSE_V84_WORLD.glb')")
    once("const fog48=new THREE.Fog(0x99b6cc,32,64);let lastDraw49=-Infinity;const hiddenForest49=[];",
         """const fog48=new THREE.Fog(0x99b6cc,32,64);let lastDraw49=-Infinity;const hiddenForest49=[];
 const viewPos50=new THREE.Vector3(),viewDir50=new THREE.Vector3(),invRoot50=new THREE.Matrix4();
 let scenic50=false,lastScenic50=-Infinity;
 function scenicView50(now,force=false){
  if(!force&&now-lastScenic50<150)return scenic50;
  lastScenic50=now;invRoot50.copy(root.matrixWorld).invert();
  viewPos50.copy(camera.position).applyMatrix4(invRoot50);camera.getWorldDirection(viewDir50).transformDirection(invRoot50);
  const p=viewPos50,d=viewDir50;
  // Recognize seaward-facing glazing from actual house-local coordinates, not a global compass guess.
  scenic50=p.z>.4&&p.z<8.6&&((p.x>0&&p.x<34&&p.y<5.6&&p.y>-.7&&d.y<-.35)||(p.y>0&&p.y<13&&p.x<3&&p.x>-.7&&d.x<-.55));
  return scenic50;
 }
""")
    once("function leaveResidence48(){lastDraw49=-Infinity;",
         "function leaveResidence48(){lastDraw49=-Infinity;scenic50=false;lastScenic50=-Infinity;")
    once("residenceCap48(touchDevice40?Math.min(v.factor,s.outside?.78:.68):v.factor);",
         """const scenic=scenicView50(now,forcedOutside!==null)&&!s.outside;
  // Priority belongs to the actual scenery. Preserve the adaptive pressure safeguard.
  const scenicCap=Math.max(.62,.90-s.pressure*.28);
  residenceCap48(touchDevice40?(scenic?scenicCap:Math.min(v.factor,s.outside?.75:.62)):v.factor);""")
    once("const far=Math.min(oldFar,touchDevice40?Math.max(380,v.range):Math.max(750,v.range));",
         "const far=Math.min(oldFar,touchDevice40?(scenic?950:Math.max(380,v.range)):(scenic?1600:Math.max(750,v.range)));")
    once("fog48.near=Math.max(85,far*.58);fog48.far=far*.98;",
         "fog48.near=Math.max(85,far*(scenic?.76:.58));fog48.far=far*.98;")
    once("const detail=Math.max(s.outside?65:42,Math.min(v.range,s.outside?120:68));",
         "const detail=scenic?Math.max(80,120-s.pressure*35):Math.max(s.outside?60:38,Math.min(v.range,s.outside?105:60));")
    # Fix obstructed QA viewpoint (the first floor prior shot was inside a plant).
    once("['window_1f',[9.9,2.4,1.65],[9.9,-22,1.1],false]",
         "['window_1f',[6.4,2.4,1.65],[6.4,-55,1.1],false]")
    once("['window_2f',[9.1,2.2,5.7],[9.1,-40,4.1],false]",
         "['window_2f',[9.1,2.2,5.7],[9.1,-65,4.1],false]")
    once("rows.push({name,range:nearResidence48.range,calls:",
         "rows.push({name,scenic:scenic50,range:nearResidence48.range,calls:")
    return html
