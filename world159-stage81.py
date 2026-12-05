from pathlib import Path
def stage81(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage81 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    once(" function setupHouse71(house){",Path(__file__).with_name("world159-interior81.js").read_text()+"\n function setupHouse71(house){")
    once('setupHouse71(gltf.scene);setupHomeActions29(gltf.scene);','setupHouse71(gltf.scene);setupInterior81(gltf.scene);setupHomeActions29(gltf.scene);')
    # Preserve adaptive budget but avoid the excessive residential resolution penalty
    # even on standard; high already bypasses it in Stage80.
    once("const targetCap52=scenic?scenicCap:Math.min(v.factor,s.outside?.64:.57);",
         "const targetCap52=scenic?Math.max(.85,scenicCap):s.outside?Math.max(.78,Math.min(1,v.factor)) : Math.max(.82,1-s.pressure*.18);")
    once("if(!enabled)return desired*transitionCap;","if(!enabled)return desired;")
    # Display the actual framebuffer, not just the requested ratio.
    once("diag.bufferPixels=renderer.domElement.width*renderer.domElement.height;}",
         """diag.bufferPixels=renderer.domElement.width*renderer.domElement.height;const label=$('resolution38'),actual=renderer.getPixelRatio();if(label){const value='実描画 '+renderer.domElement.width+' × '+renderer.domElement.height+' / '+actual.toFixed(2)+'倍';if(label.textContent!==value)label.textContent=value;}}""")
    once("function capture(){try{return !!photos59.active;}catch{return false;}}","function capture(){if(window.world159InteriorCapture81)return true;try{return !!photos59.active;}catch{return false;}}")
    # Visual before/after captures with the same real camera and same framebuffer.
    once("return {rows,warmup:warm52,perf:window.world159ResidencePerf48(),home71:{finish:",
         r"""const oldQ81=$('quality').value,oldStrength81=interiorStrength81.value,comparison81=[];
    try{
     window.world159InteriorCapture81=true;$('quality').value='high';setQuality();
     for(const [name,pos,target] of [['living',[6.4,2.4,1.65],[15,9,1.1]],['study',[26.6,3.5,5.6],[27.0,6.5,5.15]],['bedroom',[15.25,7.3,5.7],[15.25,5,5.1]]]){
      camera.position.copy(coords(...pos));camera.lookAt(coords(...target));camera.updateMatrixWorld(true);
      for(const enabled of [false,true]){
       interiorStrength81.value=enabled?1:0;if(contact81)contact81.visible=enabled;
       renderResidence48(null,performance.now(),false,true);
       const name81='interior81_'+name+(enabled?'_after':'_before'),buffer=[renderer.domElement.width,renderer.domElement.height];
       comparison81.push({name:name81,buffer,calls:renderer.info.render.calls,contextLost:renderer.getContext().isContextLost(),enabled});
       rows.push({name:name81,range:nearResidence48.range,firstNewGeometries:0,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures,buffer,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
      }
     }
    }finally{interiorStrength81.value=oldStrength81;if(contact81)contact81.visible=true;window.world159InteriorCapture81=false;$('quality').value=oldQ81;setQuality();}
    return {rows,warmup:warm52,perf:window.world159ResidencePerf48(),home71:{interior81:{...interior81,comparison:comparison81},finish:""")
    return html
