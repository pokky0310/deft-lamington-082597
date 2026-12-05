def stage61(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage61 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Use non-periodic large-scale variation with the existing small grass atlas.
    once("vec3 fine=texture2D(groundTexture54,p*.74).rgb;vec3 broad=texture2D(groundTexture54,q*.043+vec2(.37,.19)).rgb;",
         "vec2 warp=vec2(sin(p.y*.084+sin(p.x*.039)),cos(p.x*.067+sin(p.y*.049)));vec3 fine=texture2D(groundTexture54,p*.85+warp*.43).rgb;vec3 broad=texture2D(groundTexture54,q*.027+warp*.21+vec2(.37,.19)).rgb;")
    once("litter*=.74+.55*groundPatch60;",
         "float dry61=.5+.5*sin(p.x*.064+sin(p.y*.035)*2.1)*cos(p.y*.081-p.x*.021);litter=mix(litter,litter*vec3(1.26,.89,.63),smoothstep(.52,.92,dry61)*.54);litter*=.60+.53*groundPatch60;")
    # Grass follows the actual rendered triangulated surface and not the ideal height function.
    once("pz=iz+.15+.7*grassHash56(ix,iz,3),y=joinedHeight36E(px,pz);",
         "pz=iz+.15+.7*grassHash56(ix,iz,3),y=woodlandSurface118.height(px,pz);")
    once("if(y<1.5||waterAt52(px,pz)||probeDrivePoint11(px,y,pz)!==null)continue;",
         "if(!Number.isFinite(y)||y<1.5||waterAt52(px,pz))continue;if(driveCells41.has(Math.floor(px/driveCellSize41)+','+Math.floor(pz/driveCellSize41))&&probeDrivePoint11(px,y,pz)!==null)continue;")
    # Keep the current grass until the new center cells are ready, then show incremental results.
    once("grassRequest60={cx,cz,tiles,index:0};",
         "grassRequest60={cx,cz,tiles,index:0,lastPublished:0};")
    once("if(req.index<req.tiles.length)return;",
         "const complete61=req.index===req.tiles.length;if(!complete61&&(req.index===req.lastPublished||(req.lastPublished>0&&req.index-req.lastPublished<4)))return;req.lastPublished=req.index;")
    once("const key=tx+':'+tz,rows=grassTiles60.get(key);",
         "const key=tx+':'+tz,rows=grassTiles60.get(key);if(!rows)continue;")
    once("grass56.cx=cx;grass56.cz=cz;grass56.tufts=n;grass56.calls++;grassRequest60=null;",
         "grass56.tufts=n;grass56.calls++;if(complete61){grass56.cx=cx;grass56.cz=cz;grassRequest60=null;}")
    once("scale.set(.7+h*.4,h,.7+h*.4);matrix.compose(position,rotation,scale);",
         "const spread=.48+.77*r;scale.set(spread*(.7+h*.4),h*(.68+.57*d),spread*(.7+h*.4));matrix.compose(position,rotation,scale);")
    # Lower overly specular water without replacing the original ocean shape.
    once("material.roughness=sea?.43:.39;material.metalness=.015;material.clearcoat=0;material.clearcoatRoughness=.55;material.envMapIntensity=.42;",
         "material.roughness=sea?.65:.54;material.metalness=0;material.clearcoat=0;material.clearcoatRoughness=.7;material.envMapIntensity=.22;if('specularIntensity' in material)material.specularIntensity=.27;")
    once("vec3(.054,.124,.150),vec3(.017,.049,.14)",
         "vec3(.052,.136,.17),vec3(.014,.044,.135)")
    once("roughnessFactor=mix(roughnessFactor,.28+.23*coastRipple139,coastFade139);",
         "roughnessFactor=mix(roughnessFactor,.57+.15*coastRipple139,coastFade139);")
    once("outgoingLight=mix(outgoingLight,horizonWater118,smoothstep(1920.,2198.,waterXZ63.y));",
         "float wave61=.5+.5*sin(dot(waterXZ63,vec2(.24,.58))-waterTime63*.8)*sin(dot(waterXZ63,vec2(-.77,.31))+waterTime63*.52);vec3 blue61=mix(vec3(.025,.075,.19),vec3(.045,.122,.23),wave61);outgoingLight=mix(outgoingLight,blue61,.42);outgoingLight=mix(outgoingLight,horizonWater118,smoothstep(1920.,2198.,waterXZ63.y));")
    # Keep the prior material shader cache identity when adding sand detail.
    once("const prev=m.onBeforeCompile;\n m.onBeforeCompile=function(s,r){",
         "const prev=m.onBeforeCompile,key61=m.customProgramCacheKey.bind(m),baseKey61=key61();\n m.onBeforeCompile=function(s,r){")
    once("m.customProgramCacheKey=()=>wet?'sand56-wet':'sand56-dry';",
         "m.customProgramCacheKey=()=>baseKey61+(wet?'|sand61-wet':'|sand61-dry');")
    # Different sand and rock shaders: do not apply rock strata to the entire ocean floor.
    once("bedEco52=bedMaterial52.clone();textureNature55(bedEco52,'rock');",
         "bedEco52=bedMaterial52.clone();sandFinish56(bedEco52,true);")
    once("textureNature55(bedMaterial52,'rock');bedRock52=new THREE.IcosahedronGeometry(1,1);",
         "sandFinish56(bedMaterial52,true);bedRock52=new THREE.IcosahedronGeometry(1,1);")
    # Finer bark relief, without additional geometry.
    once("float f=.62+.38*smoothstep(-.45,.55,b);diffuseColor.rgb*=mix(1.,f,natureEnabled55*near55);",
         "float groove61=sin(p.x*148.+p.z*133.+sin(p.y*12.)*2.);float f=.48+.35*smoothstep(-.45,.55,b)+.17*smoothstep(-.3,.6,groove61);diffuseColor.rgb*=mix(1.,f,natureEnabled55*near55);")
    # QA must prepare grass at each actual capture point before measuring and taking the picture.
    once("updateTreeLOD47();cityLod118?.update(camera);renderer.render(scene,camera);\n  const start=performance.now();",
         "updateTreeLOD47();cityLod118?.update(camera);if(name.startsWith('forest')||name==='grass_detail'){for(let i=0;i<16;i++)updateGrass56(camera);}renderer.render(scene,camera);\n  const start=performance.now();")
    once("rows.push({name,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,cpuMs:",
         "rows.push({name,grassTufts:grass56.mesh?.visible?grass56.mesh.count:0,calls:renderer.info.render.calls,triangles:renderer.info.render.triangles,cpuMs:")
    return html
