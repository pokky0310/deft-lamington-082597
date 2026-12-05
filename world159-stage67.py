from pathlib import Path
def stage67(html):
    def once(old,new):
        nonlocal html
        old=old.encode();new=new.encode()
        assert html.count(old)==1,("Stage67 anchor",old[:120],html.count(old))
        html=html.replace(old,new,1)
    # Keep a shared material; the photographic ground is loaded once during boot.
    once("const groundTexture54=makeGround54(),previousGround54=",
         """const groundTexture54=makeGround54(),groundPhoto67={ready:false,error:null};
const groundReady67=new Promise(resolve=>{
 const image=new Image();image.onload=()=>{groundTexture54.image=image;groundTexture54.needsUpdate=true;groundPhoto67.ready=true;resolve(true);};
 image.onerror=()=>{groundPhoto67.error='ground atlas could not load';resolve(false);};image.src='assets/ground_photo67.jpg';
});const previousGround54=""")
    once("if(touchDevice40)await window.world120Residence.warmResidence52();else window.world120Residence.warm145();",
         "await groundReady67;if(touchDevice40)await window.world120Residence.warmResidence52();else window.world120Residence.warm145();")
    # True 2m ground material scale, subtle macro variation; don't flatten the fine photographic detail.
    once("vec2 fineUV65=mat2(.94,-.342,.342,.94)*p*.76+warp*.58;",
         "vec2 fineUV65=mat2(.94,-.342,.342,.94)*p*.50+warp*.24;")
    once("vec3 litter=mix(vec3(.115,.077,.040),fine*vec3(1.10,1.0,.80),.52+.42*groundPatch60);",
         "vec3 litter=fine*vec3(1.05,1.03,.97);")
    once("litter*=.60+.53*groundPatch60;float bare65=smoothstep(.52,.94,dry61)*(1.-groundPatch60*.65);litter=mix(litter,vec3(.105,.071,.040)*(.78+.50*groundPatch60),bare65*.48);",
         "litter*=.87+.25*groundPatch60;float bare65=smoothstep(.52,.94,dry61)*(1.-groundPatch60*.65);litter=mix(litter,litter*vec3(1.12,.92,.72),bare65*.26);")
    # Eight slender leaves per tuft, each a bent ribbon with two segments. Same instancing,
    # one draw call; cap near tufts to 900 and retain the existing tiled preparation.
    start=html.index(b"function curvedGrass60(){")
    end=html.index(b"function mergedGeometry47(records){",start)
    # Other declarations may be present between these functions: replace only the first function.
    tail=html.index(b"return curveMesh58(p,idx);",start)
    end=html.index(b"}",tail)+1
    html=html[:start]+r"""function curvedGrass60(){
 const p=[],idx=[];
 for(let i=0;i<8;i++){
  const a=i*2.39996323,dx=Math.cos(a),dz=Math.sin(a),h=.17+.035*(i%6),w=.007+.002*(i%3),root=.014*(i%3);
  const bend=.045+.027*(i%5);
  const path=new THREE.QuadraticBezierCurve3(new THREE.Vector3(dx*root,0,dz*root),new THREE.Vector3(dx*.024,h*.72,dz*.024),new THREE.Vector3(dx*bend,h,dz*bend));
  const base=p.length/3;
  for(const t of [0,.58]){const c=path.getPoint(t),r=w*(1-.45*t);p.push(c.x-dz*r,c.y,c.z+dx*r,c.x+dz*r,c.y,c.z-dx*r);}
  p.push(...path.getPoint(1).toArray());idx.push(base,base+1,base+2,base+1,base+3,base+2,base+2,base+3,base+4);
 }
 return curveMesh58(p,idx);
}""".encode()+html[end:]
    once("color:0xb4ad72,roughness:1,side:THREE.DoubleSide,envMapIntensity:.13",
         "color:0xc7bc85,roughness:1,side:THREE.DoubleSide,envMapIntensity:.20")
    once("color.setHSL(.085+.155*d,.20+.20*d,.29+.23*r);",
         "color.setHSL(.10+.12*d,.25+.22*d,.38+.23*r);")
    once("triangles:grass56.mesh?grass56.mesh.count*12:0",
         "triangles:grass56.mesh?grass56.mesh.count*24:0")
    once("houseBatch:houseBatch66,daySky:!!sky66,",
         "groundPhoto:groundPhoto67,grassBladeTriangles:24,houseBatch:houseBatch66,daySky:!!sky66,")
    return html
