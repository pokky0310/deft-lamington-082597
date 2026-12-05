def stage65(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage65 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # City detail follows the viewing character, rather than a parked vehicle.
    # All city proxies remain visible at the appropriate distance; no horizon deletion.
    once("let mode='lod',revision=0,lastRevision=-1,lastFlight=false;",
         "let mode='lod',revision=0,lastRevision=-1,lastFlight=false,lastCameraOnly65=false,updates65=0,skips65=0;")
    once("const inFlight=flight>.5;\n  if(revision===lastRevision&&inFlight===lastFlight&&lastView.distanceToSquared(view.position)<.25&&lastRig.distanceToSquared(rig.position)<.25)return;\n  lastRevision=revision;lastFlight=inFlight;",
         """const cameraOnly65=!!view.userData.world159Residence65||(ready&&human119.state==='walk'),inFlight=!cameraOnly65&&flight>.5;
  if(revision===lastRevision&&inFlight===lastFlight&&cameraOnly65===lastCameraOnly65&&lastView.distanceToSquared(view.position)<.25&&(cameraOnly65||lastRig.distanceToSquared(rig.position)<.25)){skips65++;return;}
  lastRevision=revision;lastFlight=inFlight;lastCameraOnly65=cameraOnly65;updates65++;""")
    once("const flightRange=flight>.5?1.25:1;\n  const limits=[180*flightRange,300*flightRange,600*flightRange];",
         "const flightRange=inFlight?1.25:1;\n  const limits=cameraOnly65&&touchDevice40?[110,250,520]:[180*flightRange,300*flightRange,600*flightRange];")
    once("const distance=Math.min(cell.bounds.distanceToPoint(view.position),cell.bounds.distanceToPoint(rig.position));",
         "const eyeDistance65=cell.bounds.distanceToPoint(view.position),distance=cameraOnly65?eyeDistance65:Math.min(eyeDistance65,cell.bounds.distanceToPoint(rig.position));")
    once("return {tiers,overlap};\n }};",
         "return {tiers,overlap,cameraOnly:lastCameraOnly65,updates:updates65,skips:skips65};\n }};")
    # Apply the SAME residence LOD policy during preload and normal rendering.
    once("const previousPause=nextAuditPaused;nextAuditPaused=true;\n  const eye=camera.position.clone()",
         "const previousPause=nextAuditPaused,previousCity65=camera.userData.world159Residence65;nextAuditPaused=true;camera.userData.world159Residence65=true;\n  const eye=camera.position.clone()")
    once("nextAuditPaused=previousPause;forestCheck159.count=-1;",
         "nextAuditPaused=previousPause;camera.userData.world159Residence65=previousCity65;forestCheck159.count=-1;")
    once("const start=performance.now();\n  try{\n   // Camera far and fog",
         "const start=performance.now(),previousCity65=camera.userData.world159Residence65;camera.userData.world159Residence65=true;\n  try{\n   // Camera far and fog")
    once("scene.fog=oldFog;renderer.shadowMap.enabled=oldShadow;camera.far=oldFar;camera.updateProjectionMatrix();\n  }\n }\n window.world159ResidencePerf48",
         "scene.fog=oldFog;renderer.shadowMap.enabled=oldShadow;camera.far=oldFar;camera.updateProjectionMatrix();camera.userData.world159Residence65=previousCity65;\n  }\n }\n window.world159ResidencePerf48")
    # Keep the same number of texture lookups, but decorrelate the regular terrain and sand patterns.
    once("vec2 warp=vec2(sin(p.y*.084+sin(p.x*.039)),cos(p.x*.067+sin(p.y*.049)));vec3 fine=texture2D(groundTexture54,p*.85+warp*.43).rgb;",
         "vec2 warp=vec2(sin(p.y*.084+sin(p.x*.039)*1.7),cos(p.x*.067+sin(p.y*.049)*1.9));vec2 fineUV65=mat2(.94,-.342,.342,.94)*p*.76+warp*.58;vec3 fine=texture2D(groundTexture54,fineUV65).rgb;")
    once("litter*=.60+.53*groundPatch60;diffuseColor.rgb=mix(diffuseColor.rgb*.78,litter,mask*fade*.93);",
         "litter*=.60+.53*groundPatch60;float bare65=smoothstep(.52,.94,dry61)*(1.-groundPatch60*.65);litter=mix(litter,vec3(.105,.071,.040)*(.78+.50*groundPatch60),bare65*.48);diffuseColor.rgb=mix(diffuseColor.rgb*.78,litter,mask*fade*.93);")
    once("vec3 grain=texture2D(sandMap56,p*.82).rgb;float macro=texture2D(sandMap56,mat2(.8,-.6,.6,.8)*p*.058).r;",
         "vec2 sw65=vec2(sin(p.y*.18+sin(p.x*.054)),cos(p.x*.13+sin(p.y*.063)));vec3 grain=texture2D(sandMap56,mat2(.91,-.414,.414,.91)*p*.71+sw65*.39).rgb;float macro=texture2D(sandMap56,mat2(.8,-.6,.6,.8)*p*.039+sw65*.13).r;")
    once("texture2D(sandMap56,p*vec2(.21,1.38)).r",
         "texture2D(sandMap56,mat2(.8,-.6,.6,.8)*p*vec2(.14,.93)+sw65*.27).r")
    once("(.72+.38*macro+.12*ridges)","(.82+.26*macro+.045*ridges)")
    # Smaller, less uniform ground grass tufts do not add triangles.
    once("const spread=.48+.77*r;scale.set(spread*(.7+h*.4),h*(.68+.57*d),spread*(.7+h*.4));",
         "const spread=.56+.90*r;scale.set(spread*(.7+h*.4),h*(.72+.75*d),spread*(.7+h*.4));")
    # Record city LOD state from the actual residence capture, not a simulated camera.
    once("rows.push({name,firstCpuMs:Math.round(firstCpu52*10)/10,firstNewGeometries:",
         "rows.push({name,cityLOD:cityLod118?.audit(),firstCpuMs:Math.round(firstCpu52*10)/10,firstNewGeometries:")
    return html
