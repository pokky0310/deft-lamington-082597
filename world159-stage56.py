def stage56(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage56 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)

    # Use two decorrelated texture scales; suppress repeating squares and stripes.
    once("vec3 grass=texture2D(groundTexture54,p*.53).rgb;float broad=.5+.25*sin(p.x*.31+sin(p.y*.16)*1.2)+.25*cos(p.y*.27-p.x*.13);vec3 tint=mix(vec3(.88,.80,.64),vec3(.68,.87,.57),smoothstep(.15,.8,broad));diffuseColor.rgb=mix(diffuseColor.rgb*.76,grass*tint*1.18,mask*fade*.96);",
         "vec2 q=mat2(.81,-.59,.59,.81)*p;vec3 fine=texture2D(groundTexture54,p*.74).rgb;vec3 broad=texture2D(groundTexture54,q*.043+vec2(.37,.19)).rgb;float patch=clamp(dot(broad,vec3(.25,.65,.10))*3.0,0.,1.);vec3 litter=mix(vec3(.115,.077,.040),fine*vec3(1.10,1.0,.80),.52+.42*patch);litter*=.74+.55*patch;diffuseColor.rgb=mix(diffuseColor.rgb*.78,litter,mask*fade*.93);")
    once("const l=rand(),dry=rand()<.43,len=3+rand()*10",
         "const l=rand(),dry=rand()<.56,len=4+rand()*13")
    # A shared sand/stone atlas. No external image loads or extra terrain meshes.
    anchor="const natureEnabled55={value:1};"
    once(anchor,anchor+r"""
function sandTexture56(){
 const n=256,c=document.createElement('canvas');c.width=c.height=n;const ctx=c.getContext('2d'),im=ctx.createImageData(n,n);let seed=873219;
 function rand(){seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return(seed>>>0)/4294967296;}
 for(let y=0;y<n;y++)for(let x=0;x<n;x++){const u=x/n*6.2831853,v=y/n*6.2831853;const m=.5+.22*Math.sin(u*3+v*2+.8*Math.sin(v*3))+.12*Math.cos(v*5-u*2);const ripple=.5+.5*Math.sin(v*17+Math.sin(u*3)*1.6);const grain=(rand()-.5)*42;const a=139+44*m+8*ripple+grain,i=(y*n+x)*4;im.data[i]=a;im.data[i+1]=a*.86;im.data[i+2]=a*.66;im.data[i+3]=255;}ctx.putImageData(im,0,0);
 const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;return t;
}
const sandMap56=sandTexture56();
function sandFinish56(m,wet){
 const prev=m.onBeforeCompile;
 m.onBeforeCompile=function(s,r){
  prev.call(m,s,r);s.uniforms.sandMap56={value:sandMap56};
  s.vertexShader='varying vec3 sandP56;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nsandP56=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader='uniform sampler2D sandMap56;varying vec3 sandP56;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n{vec2 p=sandP56.xz;vec3 grain=texture2D(sandMap56,p*.82).rgb;float macro=texture2D(sandMap56,mat2(.8,-.6,.6,.8)*p*.058).r;float near56=1.-smoothstep(45.,220.,distance(cameraPosition,sandP56));vec3 sand=mix(vec3(.46,.36,.23),grain*vec3(1.13,1.05,.94),.66*near56)*(.74+.44*macro);diffuseColor.rgb=mix(diffuseColor.rgb,sand'+(wet?'*.65':'')+',.89);}');
 };
 m.customProgramCacheKey=()=>wet?'sand56-wet':'sand56-dry';m.needsUpdate=true;
}
""")
    once("const beachWet31=new THREE.MeshBasicMaterial({color:0xc7b78f,side:THREE.DoubleSide,depthWrite:true});",
         "const beachWet31=new THREE.MeshBasicMaterial({color:0xc7b78f,side:THREE.DoubleSide,depthWrite:true});sandFinish56(beachDry31,false);sandFinish56(beachWet31,true);")
    # Break up the unnaturally conical pine tiers and faceted solid broadleaf crowns.
    once("const farLeaf145=new THREE.IcosahedronGeometry(.5,0);",
         """const crown56=new THREE.IcosahedronGeometry(.5,0);
 geometry47.crown56=crown56;
 const farLeaf145=mergedGeometry47([
  {part:{shape:'crown56'},matrix:new THREE.Matrix4().makeScale(.86,.95,.86)},
  ...Array.from({length:4},(_,i)=>{const a=i*1.5707963+.3;return {part:{shape:'crown56'},matrix:new THREE.Matrix4().makeTranslation(Math.cos(a)*.24,(i%2)*.09-.06,Math.sin(a)*.24).multiply(new THREE.Matrix4().makeScale(.62,.70,.63))};})
 ]);""")
    once("geometry47.leaf=new THREE.IcosahedronGeometry(.5,2);",
         """geometry47.leaf=mergedGeometry47(Array.from({length:9},(_,i)=>{const a=i*2.39996323,r=i===0?0:.23;return {part:{shape:'crown56'},matrix:new THREE.Matrix4().makeTranslation(Math.cos(a)*r,((i%4)-1.5)*.12,Math.sin(a)*r).multiply(new THREE.Matrix4().makeScale(.58+(i%3)*.10,.61+(i%2)*.13,.65))};}));""")
    once("if(type===1){for(let k=0;k<3;k++)a('cone',0,.48+k*.18,0,.82-k*.18,.45,.82-k*.18,'pine');}",
         "if(type===1){for(let k=0;k<4;k++)a('leaf',.025*Math.sin(k*3),.43+k*.15,.025*Math.cos(k*3),.78-k*.145,.38,.80-k*.15,'pine');}")
    once("if(type===1){for(let k=0;k<5;k++)a('cone',.025*Math.sin(k*2.2),.40+k*.115,.025*Math.cos(k*2.2),.72-k*.105,.34,.72-k*.105,'pine');}",
         "if(type===1){for(let k=0;k<5;k++)a('leaf',.07*Math.sin(k*2.2),.40+k*.115,.07*Math.cos(k*2.2),.60-k*.085,.29,.60-k*.085,'pine');}")
    # Vary species colors without replacing the existing tree instances.
    once("const color=new THREE.Color().setHSL(.29+(t.id%7)*.007,.24+(t.id%5)*.015,.45+(t.id%9)*.016);",
         "const autumn=(t.id%13===0||t.id%17===0)&&shape.material!=='pine';const color=autumn?new THREE.Color().setHSL(.085+(t.id%5)*.009,.58,.43):new THREE.Color().setHSL(.23+(t.id%9)*.009,.26+(t.id%5)*.018,.42+(t.id%9)*.019);")
    # Lower the very bright water glare while retaining a directional ripple.
    once("material.roughness=sea?.30:.34;material.metalness=.03;material.clearcoat=touchDevice40?0:.16;material.clearcoatRoughness=.46;material.envMapIntensity=.70;",
         "material.roughness=sea?.43:.39;material.metalness=.015;material.clearcoat=0;material.clearcoatRoughness=.55;material.envMapIntensity=.42;")
    once("vec3(.076,.176,.190),vec3(.022,.075,.22)",
         "vec3(.054,.124,.150),vec3(.017,.049,.14)")
    once("normal=normalize(normal+phase4Wave*vec3(ripple63*.12,cos(waterXZ63.y*.63+waterTime63*.9)*.055,0.));",
         "normal=normalize(normal+phase4Wave*vec3(ripple63*.16+sin(dot(waterXZ63,vec2(1.19,-.83))+waterTime63*1.7)*.065,cos(waterXZ63.y*.63+waterTime63*.9)*.085,0.));")
    # A capped, instanced near-field grass pool. Only shift when entering a different
    # 8 m cell, never on a camera turn. Restrict it to the natural northern terrain;
    # exclude known water and road/bridge surfaces.
    anchor="if(new URLSearchParams(location.search).has('verify55'))window.world159Verify55=()=>{"
    once(anchor,r"""const grass56={mesh:null,cx:Infinity,cz:Infinity,calls:0,tufts:0};
function grassHash56(x,z,k){let n=Math.imul(x+345678,374761393)^Math.imul(z+87912,668265263)^Math.imul(k+7,1274126177);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967296;}
function initGrass56(){
 const p=[],idx=[];
 for(let i=0;i<5;i++){const a=i*2.39996323,dx=Math.cos(a),dz=Math.sin(a),w=.024+(i%3)*.008,h=.22+(i%4)*.065,b=i*4;
 p.push(-dz*w,0,dx*w,dz*w,0,-dx*w,dx*.11-dz*w*.55,h*.68,dz*.11+dx*w*.55,dx*.19,h,dz*.19);idx.push(b,b+1,b+2,b+1,b+3,b+2);}
 const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();
 const m=new THREE.MeshStandardMaterial({color:0xb4ad72,roughness:1,side:THREE.DoubleSide,envMapIntensity:.13});
 const mesh=new THREE.InstancedMesh(g,m,1200);mesh.name='WORLD159 near grass56';mesh.count=0;mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=false;scene.add(mesh);grass56.mesh=mesh;
}
function updateGrass56(cam){
 const x=cam.position.x,z=cam.position.z,valid=z<-620&&z>-1330&&Math.abs(x)<590&&cam.position.y-joinedHeight36E(x,z)<12;
 if(!valid){if(grass56.mesh)grass56.mesh.visible=false;return;}
 if(!grass56.mesh)initGrass56();const mesh=grass56.mesh;mesh.visible=true;
 const cx=Math.floor(x/8),cz=Math.floor(z/8);if(cx===grass56.cx&&cz===grass56.cz)return;
 grass56.cx=cx;grass56.cz=cz;grass56.calls++;let n=0;const matrix=new THREE.Matrix4(),rot=new THREE.Quaternion(),pos=new THREE.Vector3(),scale=new THREE.Vector3(),axis=new THREE.Vector3(0,1,0),color=new THREE.Color();
 for(let iz=cz*8-15;iz<cz*8+23;iz++)for(let ix=cx*8-15;ix<cx*8+23;ix++){
  if(n>=1200)break;const r=grassHash56(ix,iz,0),d=grassHash56(Math.floor(ix/4),Math.floor(iz/4),1);
  if(r>.19+.68*d)continue;const px=ix+.15+.7*grassHash56(ix,iz,2),pz=iz+.15+.7*grassHash56(ix,iz,3),y=joinedHeight36E(px,pz);
  if(y<1.5||waterAt52(px,pz)||probeDrivePoint11(px,y,pz)!==null)continue;
  const h=.7+grassHash56(ix,iz,4)*.95;pos.set(px,y-.025,pz);rot.setFromAxisAngle(axis,grassHash56(ix,iz,5)*6.283);scale.set(.7+h*.4,h,.7+h*.4);
  matrix.compose(pos,rot,scale);mesh.setMatrixAt(n,matrix);color.setHSL(.11+.15*d,.23+.18*d,.40+.19*r);mesh.setColorAt(n,color);n++;
 }
 mesh.count=n;mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;grass56.tufts=n;
}
const renderBeforeGrass56=renderer.render.bind(renderer);
renderer.render=function(s,c){if(s===scene&&ready&&c===camera)updateGrass56(c);return renderBeforeGrass56(s,c);};
window.world159Grass56=()=>({tufts:grass56.tufts,updates:grass56.calls});
"""+anchor)
    once("return {rows,terrain:terrainAudit44,swimWater:waterAt52(0,shore+35),warmup:warm52};",
         "return {rows,terrain:terrainAudit44,swimWater:waterAt52(0,shore+35),warmup:warm52,grass:window.world159Grass56()};")
    return html
