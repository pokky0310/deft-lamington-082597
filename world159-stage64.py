def stage64(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage64 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Per-leaf parametric coordinates: identical topology, continuous veins and rim shading.
    once("const pos=[],norm=[],index=[];let offset=0;const v=new THREE.Vector3(),nn=new THREE.Vector3();",
         "const pos=[],norm=[],index=[],leafCoords=[];const hasLeaf=records.some(r=>!!geometry47[r.part.shape].attributes.leafCoord64);let offset=0;const v=new THREE.Vector3(),nn=new THREE.Vector3();")
    once("norm.push(nn.x,nn.y,nn.z);}\n  if(g.index)",
         "norm.push(nn.x,nn.y,nn.z);if(hasLeaf){const a=g.attributes.leafCoord64;leafCoords.push(a?a.getX(i):0,a?a.getY(i):0,a?a.getZ(i):0);}}\n  if(g.index)")
    once("g.setAttribute('normal',new THREE.Float32BufferAttribute(norm,3));g.setIndex(index);g.computeBoundingSphere();g.computeBoundingBox();return g;",
         "g.setAttribute('normal',new THREE.Float32BufferAttribute(norm,3));if(hasLeaf)g.setAttribute('leafCoord64',new THREE.Float32BufferAttribute(leafCoords,3));g.setIndex(index);g.computeBoundingSphere();g.computeBoundingBox();return g;")
    once("const positions=Array.from(core.attributes.position.array),indices=Array.from(core.index.array),v=new THREE.Vector3(),u=new THREE.Vector3(),w=new THREE.Vector3(),centre=new THREE.Vector3();",
         "const positions=Array.from(core.attributes.position.array),indices=Array.from(core.index.array),leafCoords=new Array(positions.length).fill(0),v=new THREE.Vector3(),u=new THREE.Vector3(),w=new THREE.Vector3(),centre=new THREE.Vector3();")
    once("w.set(Math.cos(a+2.3)*.65,.65+Math.cos(i*1.73)*.2,Math.sin(a+2.3)*.65).normalize();",
         "w.set(Math.cos(a+2.3)*.65,.65+Math.cos(i*1.73)*.2,Math.sin(a+2.3)*.65);w.addScaledVector(u,-w.dot(u)).normalize();")
    once("v.y+=z*size;positions.push(v.x,v.y,v.z);",
         "v.y+=z*size;positions.push(v.x,v.y,v.z);leafCoords.push(x,y,1);")
    once("geometry47.leaf.setIndex(indices);geometry47.leaf.computeVertexNormals();core.dispose();",
         "geometry47.leaf.setAttribute('leafCoord64',new THREE.Float32BufferAttribute(leafCoords,3));geometry47.leaf.setIndex(indices);geometry47.leaf.computeVertexNormals();core.dispose();")
    anchor="function naturalizeTrees47(done){"
    once(anchor,r"""function leafFinish64(m){
 const old=m.onBeforeCompile,key=m.customProgramCacheKey();
 m.roughness=.84;
 m.onBeforeCompile=function(s,r){
  old.call(m,s,r);
  s.vertexShader='attribute vec3 leafCoord64;varying vec3 leafUV64;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nleafUV64=leafCoord64;');
  s.fragmentShader='varying vec3 leafUV64;\n'+s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n{vec2 l=leafUV64.xy;float aa=max(fwidth(l.y),.012);float centre64=1.-smoothstep(.018,.045+aa,abs(l.y));float branch64=1.-smoothstep(.018,.065+aa,abs(sin((l.x-abs(l.y)*1.1)*18.85)));float rim64=smoothstep(.23,.44,abs(l.y));float detail64=1.-smoothstep(18.,55.,length(vViewPosition));float vein64=max(centre64*.8,branch64*.36)*(1.-rim64);vec3 color64=mix(vec3(.82,.88,.69),vec3(1.24,1.16,.81),vein64);color64*=1.-rim64*.17;if(!gl_FrontFacing)color64*=vec3(1.13,1.16,.94);diffuseColor.rgb*=mix(vec3(1.),color64,leafUV64.z*detail64);}');
 };
 m.customProgramCacheKey=()=>key+'|leaf-veins64';m.needsUpdate=true;
}
"""+anchor)
    once("if(shape.material!=='bark'){material.side=THREE.DoubleSide;material.forceSinglePass=true;}",
         "if(shape.material!=='bark'){material.side=THREE.DoubleSide;material.forceSinglePass=true;if(shape.geometry.attributes.leafCoord64)leafFinish64(material);}")
    # Avoid scanning all tree LOD cells again while the view and player remain stationary.
    once("function updateTreeLOD47(){\n const lead=Math.min(22,Math.abs(moveSpeed)*.15);",
         """const treeScan64={x:Infinity,y:Infinity,z:Infinity,rx:Infinity,ry:Infinity,rz:Infinity,lead:-1,count:-1,walk:false,scans:0,skips:0};
function updateTreeLOD47(){
 const lead=Math.min(22,Math.abs(moveSpeed)*.15),p=camera.position,r=rig.position,walk=ready&&human119.state==='walk',c64=treeScan64;
 if(c64.count===treeLODs47.length&&walk===c64.walk&&Math.abs(lead-c64.lead)<.3&&(p.x-c64.x)**2+(p.y-c64.y)**2+(p.z-c64.z)**2<.64&&(walk||(r.x-c64.rx)**2+(r.y-c64.ry)**2+(r.z-c64.rz)**2<.64)){
  c64.skips++;updateResidenceForest145(p);return;
 }
 Object.assign(c64,{x:p.x,y:p.y,z:p.z,rx:r.x,ry:r.y,rz:r.z,lead,count:treeLODs47.length,walk});c64.scans++;""")
    once("const distance=Math.min(c.bounds.distanceToPoint(camera.position),c.bounds.distanceToPoint(rig.position));",
         "const distance=walk?c.bounds.distanceToPoint(p):Math.min(c.bounds.distanceToPoint(p),c.bounds.distanceToPoint(r));")
    # Reuse a motion vector and avoid a duplicate stationary water query.
    once("const walkVelocity29=new T.Vector3();","const walkVelocity29=new T.Vector3(),walkTarget64=new T.Vector3();")
    once("walkVelocity29.lerp(new T.Vector3(Math.sin(desired)*targetSpeed*(swimming55?.46:1),0,Math.cos(desired)*targetSpeed*(swimming55?.46:1)),",
         "walkVelocity29.lerp(walkTarget64.set(Math.sin(desired)*targetSpeed*(swimming55?.46:1),0,Math.cos(desired)*targetSpeed*(swimming55?.46:1)),")
    once("const finalWater55=game.swimWater55?.(pos.x,pos.y,pos.z);",
         "const finalWater55=moved>0?game.swimWater55?.(pos.x,pos.y,pos.z):wet55;")
    # Add diagnostics to the actual browser report.
    once("forestDensity:forestDensity63,curveRockTriangles:",
         "forestDensity:forestDensity63,leafVertexAttributes:geometry47.leaf.attributes.leafCoord64.count,treeLOD:{scans:treeScan64.scans,skips:treeScan64.skips},curveRockTriangles:")
    return html
