def stage51(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage51 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Load only one mesh per asset; do not double up mobile and desktop foliage in memory.
    once("loadAsset159(touchDevice40?'assets/garden_canopy142_mobile49.glb':'assets/garden_canopy142.glb')",
         "loadAsset159(touchDevice40?'assets/garden_canopy142_mobile51.glb':'assets/garden_canopy142.glb')")
    for name in ('garden_shrubs141','coastal_understory141'):
        once("loadAsset159('assets/"+name+".glb')",
             "loadAsset159(touchDevice40?'assets/"+name+"_mobile51.glb':'assets/"+name+".glb')")
    # Subdivide garden into smaller world-space tiles to avoid drawing the whole garden at once.
    # Compact every eligible indexed foliage tile, including low-poly mobile meshes.
    once("const matrix=o.matrixWorld.elements,step=32,tiles=new Map();",
         "const matrix=o.matrixWorld.elements,step=touchDevice40?(/garden/i.test(root.name)?16:24):32,tiles=new Map();")
    once("const pack=!!idx&&pa.count>=100000&&!Object.keys(g.morphAttributes).length",
         "const pack=!!idx&&pa.count>=(touchDevice40?8000:100000)&&!Object.keys(g.morphAttributes).length")
    # Serialize large GLB decoding on mobile to lower the transient memory peak during boot.
    once("limit:touchDevice40?2:4", "limit:touchDevice40?1:4")
    # Keep the high-quality scenic path unchanged; lower the ordinary view cost only.
    once("let scenic50=false,lastScenic50=-Infinity;",
         "let scenic50=false,lastScenic50=-Infinity,viewRange51=230,lastRange51=0;")
    once("scenic50=false;lastScenic50=-Infinity;if(!nearResidence48.active)return;",
         "scenic50=false;lastScenic50=-Infinity;viewRange51=230;lastRange51=0;if(!nearResidence48.active)return;")
    once("residenceCap48(touchDevice40?(scenic?scenicCap:Math.min(v.factor,s.outside?.75:.62)):v.factor);",
         "residenceCap48(touchDevice40?(scenic?scenicCap:Math.min(v.factor,s.outside?.68:.58)):v.factor);")
    once("if(touchDevice40&&forcedOutside===null&&!photos59.active&&!first&&now-lastDraw49<30)return;",
         "if(touchDevice40&&forcedOutside===null&&!photos59.active&&!first&&now-lastDraw49<(scenic?30:40))return;")
    once("const far=Math.min(oldFar,touchDevice40?(scenic?950:Math.max(380,v.range)):(scenic?1600:Math.max(750,v.range)));",
         """const target51=scenic?950:(s.outside?260:190);
   const dt51=Math.max(0,Math.min(.15,lastRange51?(now-lastRange51)/1000:.04));lastRange51=now;
   if(forcedOutside!==null||scenic)viewRange51=target51;else viewRange51+=(target51-viewRange51)*Math.min(1,dt51*3.5);
   const far=Math.min(oldFar,touchDevice40?viewRange51:(scenic?1600:Math.max(750,v.range)));""")
    once("const detail=scenic?Math.max(80,120-s.pressure*35):Math.max(s.outside?60:38,Math.min(v.range,s.outside?105:60));",
         "const detail=scenic?Math.max(80,120-s.pressure*35):Math.max(s.outside?48:30,Math.min(v.range,s.outside?78:46));")
    # Add diagnostics to same-view browser tests. Keep original camera coordinates exactly.
    once("rows.push({name,scenic:scenic50,range:nearResidence48.range,calls:",
         "rows.push({name,scenic:scenic50,viewRange:Math.round(viewRange51),range:nearResidence48.range,calls:")
    return html
