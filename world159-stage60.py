from pathlib import Path
def stage60(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage60 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # GLSL patch is a reserved keyword (observed actual Stage58 shader compile failure).
    once("float patch=clamp(dot(broad,vec3(.25,.65,.10))*3.0,0.,1.);vec3 litter=mix(vec3(.115,.077,.040),fine*vec3(1.10,1.0,.80),.52+.42*patch);litter*=.74+.55*patch;",
         "float groundPatch60=clamp(dot(broad,vec3(.25,.65,.10))*3.0,0.,1.);vec3 litter=mix(vec3(.115,.077,.040),fine*vec3(1.10,1.0,.80),.52+.42*groundPatch60);litter*=.74+.55*groundPatch60;")
    anchor="function mergedGeometry47(records){"
    once(anchor,Path(__file__).with_name("world159-grass60.js").read_text()+"\n"+anchor)
    start=html.index(b"function initGrass56(){")
    end=html.index(b"const renderBeforeGrass56=",start)
    html=html[:start]+r"""// Retain nearby grass while the next area is prepared. Bounded per-frame sampling.
const grassTiles60=new Map(),grassScratch60={matrix:new THREE.Matrix4(),rotation:new THREE.Quaternion(),position:new THREE.Vector3(),scale:new THREE.Vector3(),axis:new THREE.Vector3(0,1,0),color:new THREE.Color()};
let grassRequest60=null;
function initGrass56(){
 const g=curvedGrass60(),m=new THREE.MeshStandardMaterial({color:0xb4ad72,roughness:1,side:THREE.DoubleSide,envMapIntensity:.13});
 const mesh=new THREE.InstancedMesh(g,m,touchDevice40?900:1200);mesh.name='WORLD159 near grass60';mesh.count=0;mesh.frustumCulled=false;mesh.castShadow=false;mesh.receiveShadow=false;scene.add(mesh);grass56.mesh=mesh;
}
function grassTile60(tx,tz){
 const rows=[];
 for(let iz=tz*8;iz<tz*8+8;iz++)for(let ix=tx*8;ix<tx*8+8;ix++){
  if(iz>=-620||iz<=-1330||Math.abs(ix)>=590)continue;
  const r=grassHash56(ix,iz,0),d=grassHash56(Math.floor(ix/4),Math.floor(iz/4),1);
  if(r>.19+.68*d)continue;
  const px=ix+.15+.7*grassHash56(ix,iz,2),pz=iz+.15+.7*grassHash56(ix,iz,3),y=joinedHeight36E(px,pz);
  if(y<1.5||waterAt52(px,pz)||probeDrivePoint11(px,y,pz)!==null)continue;
  rows.push([px,y-.025,pz,.7+grassHash56(ix,iz,4)*.95,grassHash56(ix,iz,5)*6.283,d,r]);
 }
 return rows;
}
function updateGrass56(cam){
 const x=cam.position.x,z=cam.position.z,valid=z<-620&&z>-1330&&Math.abs(x)<590&&cam.position.y-joinedHeight36E(x,z)<12;
 if(!valid){if(grass56.mesh)grass56.mesh.visible=false;grassRequest60=null;return;}
 if(!grass56.mesh)initGrass56();const mesh=grass56.mesh;mesh.visible=true;
 const cx=Math.floor(x/8),cz=Math.floor(z/8);
 if(!grassRequest60&&(cx!==grass56.cx||cz!==grass56.cz)||grassRequest60&&(cx!==grassRequest60.cx||cz!==grassRequest60.cz)){
  const tiles=[];for(let r=0;r<=2;r++)for(let dz=-r;dz<=r;dz++)for(let dx=-r;dx<=r;dx++)if(Math.max(Math.abs(dx),Math.abs(dz))===r)tiles.push([cx+dx,cz+dz]);
  grassRequest60={cx,cz,tiles,index:0};
  for(const k of grassTiles60.keys()){const [tx,tz]=k.split(':').map(Number);if(Math.max(Math.abs(tx-cx),Math.abs(tz-cz))>3)grassTiles60.delete(k);}
 }
 const req=grassRequest60;if(!req)return;
 let remaining=touchDevice40?2:5;
 while(req.index<req.tiles.length){
  const [tx,tz]=req.tiles[req.index],key=tx+':'+tz;
  if(!grassTiles60.has(key)){if(remaining<=0)break;grassTiles60.set(key,grassTile60(tx,tz));remaining--;}
  req.index++;
 }
 if(req.index<req.tiles.length)return;
 const {matrix,rotation,position,scale,axis,color}=grassScratch60;let n=0;
 const limit=mesh.instanceMatrix.count;
 for(const [tx,tz] of req.tiles){
  const key=tx+':'+tz,rows=grassTiles60.get(key);
  for(const [px,y,pz,h,a,d,r] of rows){if(n>=limit)break;position.set(px,y,pz);rotation.setFromAxisAngle(axis,a);scale.set(.7+h*.4,h,.7+h*.4);matrix.compose(position,rotation,scale);mesh.setMatrixAt(n,matrix);color.setHSL(.085+.155*d,.20+.20*d,.29+.23*r);mesh.setColorAt(n,color);n++;}
 }
 mesh.count=n;mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
 grass56.cx=cx;grass56.cz=cz;grass56.tufts=n;grass56.calls++;grassRequest60=null;
 for(const k of grassTiles60.keys()){const [tx,tz]=k.split(':').map(Number);if(Math.max(Math.abs(tx-cx),Math.abs(tz-cz))>3)grassTiles60.delete(k);}
}
""".encode()+html[end:]
    once("window.world159Grass56=()=>({tufts:grass56.tufts,updates:grass56.calls});",
         "window.world159Grass56=()=>({tufts:grass56.tufts,updates:grass56.calls,cachedTiles:grassTiles60.size,pending:!!grassRequest60,triangles:grass56.mesh?grass56.mesh.count*12:0});")
    # Hysteresis avoids rapidly switching between swim and walk in shallow water.
    once("swimming55=!!wet55&&wet55.depth>.72;",
         "swimming55=!!wet55&&wet55.depth>(swimming55?.58:.82);")
    once("swimming55=!!finalWater55&&finalWater55.depth>.72;",
         "swimming55=!!finalWater55&&finalWater55.depth>(swimming55?.58:.82);")
    once("w.depth>.72?(submerge55?2.1:.88):w.depth",
         "w.depth>(swimming55?.58:.82)?(submerge55?2.1:.88):w.depth")
    once("floor=game.ground(nx,pos.y,nz);let y=w?",
         "floor=w?null:game.ground(nx,pos.y,nz);let y=w?")
    once("(!w&&!swimming55&&Math.abs(y-pos.y)>.36)",
         "(!w&&(!swimming55?Math.abs(y-pos.y)>.36:y-pos.y>3.1))")
    once("if(swimming55){if(action==='crouch'||action==='prone'){submerge55=!submerge55;return true;}if(action==='jump'){submerge55=false;return true;}}",
         "if(swimming55){if(action==='crouch'){submerge55=true;return true;}if(action==='prone'){submerge55=!submerge55;return true;}if(action==='jump'){submerge55=false;return true;}}")
    once("on=stance42===a,pressed=String(on),label=a==='jump'?'跳ぶ':on?'立つ':a==='crouch'?'しゃがむ':'伏せる';",
         "on=swimming55?(a==='crouch'&&submerge55):stance42===a,pressed=String(on),label=swimming55?(a==='jump'?'浮上':a==='crouch'?'潜る':'深さ切替'):a==='jump'?'跳ぶ':on?'立つ':a==='crouch'?'しゃがむ':'伏せる';")
    # Build small seabed chunks in advance when the swimmer is near the surface.
    once("function updateBed52(active){",
         "let lastBedPreload60=-Infinity;function updateBed52(active,preload=false){")
    once("bedRoot52.visible=active;\n if(!active)return;",
         "bedRoot52.visible=active;\n if(!active){if(!preload||performance.now()-lastBedPreload60<350)return;lastBedPreload60=performance.now();}")
    once("let remaining=2;\n for(let r=0;r<=(mobile?1:2);r++)",
         "let remaining=mobile||touchDevice40?1:2;\n for(let r=0;r<=(mobile?1:2);r++)")
    once("updateBed52(Boolean(underwater));",
         "updateBed52(Boolean(underwater),Boolean(cameraWater&&camera.position.y<cameraWater.surface+2.2&&cameraWater.depth>.7));")
    # Preserve the real initialization error rather than reporting a null QA result.
    once("if(state.done||state.failed)return;state.failed=true;overlay.classList.remove('hidden');",
         "if(state.done||state.failed)return;state.failed=true;state.error=String(error?.stack||error?.message||error);console.error('WORLD159 startup failure:',state.error);overlay.classList.remove('hidden');")
    return html
