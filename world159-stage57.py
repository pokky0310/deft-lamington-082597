def stage57(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage57 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Small opaque core plus bent, individually shaped leaf planes.
    # 4*20 + 28*4 = 192 triangles per cluster, comparable to the old 180.
    once("geometry47.leaf=mergedGeometry47(Array.from({length:9},(_,i)=>{const a=i*2.39996323,r=i===0?0:.23;return {part:{shape:'crown56'},matrix:new THREE.Matrix4().makeTranslation(Math.cos(a)*r,((i%4)-1.5)*.12,Math.sin(a)*r).multiply(new THREE.Matrix4().makeScale(.58+(i%3)*.10,.61+(i%2)*.13,.65))};}));",
         """{
 const core=mergedGeometry47(Array.from({length:4},(_,i)=>{const a=i*2.39996323,r=i===0?0:.15;return {part:{shape:'crown56'},matrix:new THREE.Matrix4().makeTranslation(Math.cos(a)*r,((i%3)-1)*.09,Math.sin(a)*r).multiply(new THREE.Matrix4().makeScale(.38,.44,.40))};}));
 const positions=Array.from(core.attributes.position.array),indices=Array.from(core.index.array),v=new THREE.Vector3(),u=new THREE.Vector3(),w=new THREE.Vector3(),centre=new THREE.Vector3();
 for(let i=0;i<28;i++){const a=i*2.39996323,h=-.78+1.56*(i+.5)/28,r=Math.sqrt(1-h*h),size=.12+.09*((i*37%17)/16),b=positions.length/3;
 centre.set(Math.cos(a)*r*.31,h*.36,Math.sin(a)*r*.31);
 u.set(Math.cos(a+.85),.22+Math.sin(i*1.37)*.45,Math.sin(a+.85)).normalize();
 w.set(Math.cos(a+2.3)*.65,.65+Math.cos(i*1.73)*.2,Math.sin(a+2.3)*.65).normalize();
 for(const [x,y,z] of [[-1,0,0],[-.24,-.47,.10],[.32,-.35,.12],[1,0,0],[.32,.35,.12],[-.24,.47,.10],[0,0,.24]]){
  v.copy(centre).addScaledVector(u,x*size).addScaledVector(w,y*size);v.y+=z*size;positions.push(v.x,v.y,v.z);
 }
 indices.push(b,b+1,b+6,b+1,b+2,b+6,b+2,b+3,b+6,b+3,b+4,b+6,b+4,b+5,b+6,b+5,b,b+6);
 }
 geometry47.leaf=new THREE.BufferGeometry();geometry47.leaf.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));geometry47.leaf.setIndex(indices);geometry47.leaf.computeVertexNormals();core.dispose();
 }""")
    # 248 triangles per leaf cluster, so reduce the number of secondary clumps.
    once("for(let k=0;k<12;k++){const q=k*2.39996323+type*.47,r=.13+.045*(k%4);",
         "for(let k=0;k<8;k++){const q=k*2.39996323+type*.47,r=.13+.048*(k%4);")
    once("textureNature55(material,shape.material==='bark'?'bark':'leaf');material.transparent=true;nearMats.push(material);",
         "textureNature55(material,shape.material==='bark'?'bark':'leaf');if(shape.material!=='bark')material.side=THREE.DoubleSide;material.transparent=true;nearMats.push(material);")
    # Narrow near LOD radius on mobile; preserve the distant representation and window scenery.
    once("const fade=THREE.MathUtils.smoothstep(distance,65+lead,115+lead),nearAlpha=1-fade;",
         "const fade=THREE.MathUtils.smoothstep(distance,(touchDevice40?42:65)+lead,(touchDevice40?76:115)+lead),nearAlpha=1-fade;")
    # Smooth shading on larger irregular rocks; the original collision meshes are untouched.
    once("bedRock52=new THREE.IcosahedronGeometry(1,0);",
         """bedRock52=new THREE.IcosahedronGeometry(1,1);
 {const p=bedRock52.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i);const f=.88+.18*Math.sin(x*7.1+y*3.7)*Math.cos(z*6.3-y*2.5)+.09*Math.sin(x*17.+z*11.);p.setXYZ(i,x*f,y*f*.77,z*f);}bedRock52.computeVertexNormals();}""")
    once("const bedDebrisMaterials52=[mat(0x666b65,1),mat(0x335d39,1),mat(0x6c5140,1)];",
         "const bedDebrisMaterials52=[mat(0x777970,1),mat(0x335d39,1),mat(0x6c5140,1)];textureNature55(bedDebrisMaterials52[0],'rock');")
    once("'float b=sin(p.x*11.+sin(p.y*16.))*cos(p.z*14.+p.y*9.);float c=sin(p.x*43.+p.z*31.)*cos(p.y*37.-p.z*11.);diffuseColor.rgb*=mix(1.,.78+.25*b+.12*c,natureEnabled55*near55);'",
         "'vec3 n=normalize(vNormal);vec2 q=p.xz+p.y*vec2(.31,.67);float b=texture2D(natureStone57,q*1.7).r;float c=texture2D(natureStone57,mat2(.8,-.6,.6,.8)*q*.26).r;float fleck=smoothstep(.12,.48,b);float vein=smoothstep(.39,.62,c);vec3 stone=mix(vec3(.40,.43,.39),vec3(.95,.93,.86),fleck);stone*=.73+.43*vein;diffuseColor.rgb*=mix(vec3(1.),stone*1.5,natureEnabled55*near55);'")
    once("old.call(m,s);s.uniforms.natureEnabled55=natureEnabled55;",
         "old.call(m,s);s.uniforms.natureEnabled55=natureEnabled55;s.uniforms.natureStone57={value:sandMap56};")
    once("s.fragmentShader='uniform float natureEnabled55;varying vec3 localNature55;",
         "s.fragmentShader='uniform sampler2D natureStone57;uniform float natureEnabled55;varying vec3 localNature55;")
    # Texture in dry/wet sand remains continuous across the existing ribbon seam.
    once("vec3 sand=mix(vec3(.46,.36,.23),grain*vec3(1.13,1.05,.94),.66*near56)*(.74+.44*macro);diffuseColor.rgb=mix(diffuseColor.rgb,sand",
         "float ridges=smoothstep(.19,.5,texture2D(sandMap56,p*vec2(.21,1.38)).r);vec3 sand=mix(vec3(.39,.30,.19),grain*vec3(1.10,1.0,.86),.83*near56)*(.72+.38*macro+.12*ridges);diffuseColor.rgb=mix(diffuseColor.rgb,sand")
    # Narrow low-contrast animated shoreline foam, no extra water meshes.
    once("diffuseColor.rgb+=vec3(.07,.10,.14)*gleam55*(1.-smoothstep(85.,350.,length(vViewPosition)));",
         "diffuseColor.rgb+=vec3(.07,.10,.14)*gleam55*(1.-smoothstep(85.,350.,length(vViewPosition)));float edge57=1.-smoothstep(.35,2.7,shoreDist63);float foam57=smoothstep(.55,.88,sin(shoreDist63*4.2-waterTime63*1.55+sin(waterXZ63.x*.48)*.7));diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.36,.49,.48),edge57*foam57*.52);")
    # More varied grass blade heights with no increase to the pool size or triangle count.
    once("w=.024+(i%3)*.008,h=.22+(i%4)*.065",
         "w=.012+(i%3)*.005,h=.18+(i%4)*.085")
    once("color.setHSL(.11+.15*d,.23+.18*d,.40+.19*r);",
         "color.setHSL(.085+.155*d,.20+.20*d,.29+.23*r);")
    # Additional true camera views: inspect leaf silhouette under a nearby tree,
    # and frame seabed rocks in water rather than taking a distant empty-water shot.
    once("['forest_ground',120,-1010,1.8,3,-6],['forest_distance',-70,-1030,5.5,38,-50]",
         "['forest_ground',120,-1010,1.8,3,-6],['forest_distance',-70,-1030,5.5,38,-50],['grass_detail',120,-1010,1.25,2,-2]")
    once("}return {rows,terrain:terrainAudit44,swimWater:waterAt52(0,shore+35),warmup:warm52,grass:window.world159Grass56()};",
         """}
 const tree=forestRecords47.find(t=>t.x> -580&&t.x<580&&t.z< -650&&t.z> -1300&&t.h>6);
 if(tree){
  scene.fog=fog48;scene.background=saved.background;updateBed52(false);
  camera.position.set(tree.x+tree.cw*.72,tree.y+1.9,tree.z+tree.cw*.85);
  camera.lookAt(tree.x,tree.y+tree.h*.70,tree.z);camera.updateMatrixWorld(true);
  updateTreeLOD47();cityLod118?.update(camera);renderer.render(scene,camera);
  rows.push({name:'tree_detail',calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,contextLost:renderer.getContext().isContextLost(),image:renderer.domElement.toDataURL('image/png')});
 }
 return {rows,terrain:terrainAudit44,swimWater:waterAt52(0,shore+35),warmup:warm52,grass:window.world159Grass56(),leafTriangles:geometry47.leaf.index.count/3};""")
    return html
