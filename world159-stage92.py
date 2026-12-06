"""Stage92: a real circular terrain aperture, not a camera-only workaround."""
import json, math
from pathlib import Path

# From the original V84 GLB: shaft local center (41.5,7),
# moveSouth143 maps (x,y,z) -> (-925+x,36+z,310-y).
# Collar spans radii 4.12..4.65; foundation spans 3.99..4.65.
# Cut below the collar, preserving the paved ring and every GLB part.
CX, CZ, R, N = -883.5, 303.0, 4.16, 48
POLY = [(CX+R*math.cos(2*math.pi*i/N),CZ+R*math.sin(2*math.pi*i/N)) for i in range(N)]

def cross(a,b,p):
    return (b[0]-a[0])*(p[2]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def half(poly,a,b,inside):
    out=[]
    for p,q in zip(poly,poly[1:]+poly[:1]):
        dp,dq=cross(a,b,p),cross(a,b,q)
        pin=dp>=-1e-9 if inside else dp<=1e-9
        qin=dq>=-1e-9 if inside else dq<=1e-9
        if pin:out.append(p)
        if pin!=qin:
            t=dp/(dp-dq);out.append(tuple(x+(y-x)*t for x,y in zip(p,q)))
    return out

def area(poly):
    if len(poly)<3:return 0
    return sum(abs((poly[i][0]-poly[0][0])*(poly[i+1][2]-poly[0][2])-(poly[i][2]-poly[0][2])*(poly[i+1][0]-poly[0][0])) for i in range(1,len(poly)-1))

def cut_terrain(d):
    v,c,f=d['v'],d['c'],d['f']
    out=[];changed=0;new={};original=len(v)//3;old_faces=len(f)//3
    def add(p):
        # Reuse the same interpolated vertices at adjacent cut edges.
        key=tuple(round(x,7) for x in p)
        if key not in new:
            new[key]=len(v)//3;v.extend(key[:3]);c.extend(key[3:])
        return new[key]
    for j in range(0,len(f),3):
        ids=f[j:j+3];rows=[tuple(v[3*i:3*i+3]+c[3*i:3*i+3]) for i in ids]
        if max(p[0] for p in rows)<CX-R or min(p[0] for p in rows)>CX+R or max(p[2] for p in rows)<CZ-R or min(p[2] for p in rows)>CZ+R:
            out.extend(ids);continue
        inside=rows;pieces=[]
        for a,b in zip(POLY,POLY[1:]+POLY[:1]):
            if len(inside)<3:break
            outside=half(inside,a,b,False)
            if area(outside)>1e-9:pieces.append(outside)
            inside=half(inside,a,b,True)
        if area(inside)<=1e-9:
            out.extend(ids);continue
        changed+=1
        for piece in pieces:
            for k in range(1,len(piece)-1):
                t=[piece[0],piece[k],piece[k+1]]
                if area(t)>1e-9:out.extend(add(p) for p in t)
    assert 0<changed<1000,changed
    d['f']=out
    # Evaluate the cut, independent of any in-game camera and visibility flag.
    for x,z in [(CX,CZ)]+[(CX+3.8*math.cos(i*math.pi/8),CZ+3.8*math.sin(i*math.pi/8)) for i in range(16)]:
        for j in range(0,len(out),3):
            p,q,r=[v[3*i:3*i+3] for i in out[j:j+3]]
            if not min(p[0],q[0],r[0])-1e-7<=x<=max(p[0],q[0],r[0])+1e-7 or not min(p[2],q[2],r[2])-1e-7<=z<=max(p[2],q[2],r[2])+1e-7:continue
            det=(q[0]-p[0])*(r[2]-p[2])-(q[2]-p[2])*(r[0]-p[0])
            if abs(det)<1e-10:continue
            a=((x-p[0])*(r[2]-p[2])-(z-p[2])*(r[0]-p[0]))/det
            b=((q[0]-p[0])*(z-p[2])-(q[2]-p[2])*(x-p[0]))/det
            assert not(a>=-1e-7 and b>=-1e-7 and a+b<=1+1e-7),(x,z,p,q,r)
    audit={'center':[CX,CZ],'radius':R,'cutTriangles':changed,'oldFaces':old_faces,'newFaces':len(out)//3,'newVertices':len(v)//3-original}
    print('Stage92 physical aperture:',audit)
    return audit

def stage92(src):
    binary=isinstance(src,bytes)
    if binary:src=src.decode()
    def rep(a,b):
        nonlocal src
        if src.count(a)!=1:raise ValueError(f'Stage92 anchor {src.count(a)}: {a[:100]}')
        src=src.replace(a,b,1)
    marker='coast143Terrain='
    i=src.index(marker)+len(marker)
    data,end=json.JSONDecoder().raw_decode(src[i:])
    audit=cut_terrain(data)
    src=src[:i]+json.dumps(data,separators=(',',':'))+src[i+end:]
    # The original terrain height fallback used a phantom plane over the
    # aperture. Sample the real platform instead, only at this exact opening.
    rep("function estateHeight122(x,z){const b=", "function estateHeight122(x,z){if(window.world143Done&&Math.hypot(x+883.5,z-303)<3.98){const h=window.world120Residence?.shaftDeckHeight92?.();if(Number.isFinite(h))return h;}const b=")
    rep("function estateGroundFix(x,z){\n if(!window.world143Done)return null;", "function estateGroundFix(x,z){\n if(!window.world143Done)return null;\n if(Math.hypot(x+883.5,z-303)<3.98){const h=window.world120Residence?.shaftDeckHeight92?.();return Number.isFinite(h)?h:null;}")
    # Prevent invisible ground over an open shaft for walking; allow the actual
    # deck at its level. Only modify the shaft's interior, not the approach.
    rep("function ground83(x,y,z){\n const p=root.worldToLocal(new THREE.Vector3(x,y,z));", """function ground83(x,y,z){
 const p=root.worldToLocal(new THREE.Vector3(x,y,z));
 if(Math.hypot(p.x-41.5,p.y-7)<3.98&&p.z>=liftFloor145-.35&&p.z<1.2){
  return Math.abs(p.z-lift145.level)<.85?coords(p.x,p.y,lift145.level).y:null;
 }""")
    rep("const la=root.worldToLocal(a.clone()),lb=root.worldToLocal(b.clone());\n if(secret36?.inside)", """const la=root.worldToLocal(a.clone()),lb=root.worldToLocal(b.clone());
 if(Math.hypot(lb.x-41.5,lb.y-7)<3.98&&lb.z>=liftFloor145-.35&&lb.z<1.2&&Math.abs(lb.z-lift145.level)>.85)return true;
 if(secret36?.inside)""")
    rep("window.world120Residence={lockedLook91,refreshWorld90:", "window.world120Residence={lockedLook91,shaftDeckHeight92:()=>coords(41.5,7,lift145.level).y,refreshWorld90:")
    # Audit actual world triangles between eye and vehicle, not projection
    # alone (Stage91's centered projection was still hidden by the terrain).
    # Only run the expensive mesh intersection in the explicit QA probes.
    rep("const snap=(name)=>rows.push({name,...lastWorldRender90,image:renderer.domElement.toDataURL('image/png')});", """const snap=(name)=>rows.push({name,...lastWorldRender90,occlusion92:shaftSight92(),image:renderer.domElement.toDataURL('image/png')});""")
    # The ray uses the actual mesh and current camera in world coordinates.
    # Check both directions because the terrain can have front-face-only material.
    rep(" function liftCamera145(){", """ function shaftSight92(){
  const mesh=northernTerrain28.getObjectByName('WORLD143_SouthCliffTerrain');
  if(!mesh)return {valid:false};
  const target=rig.position.clone().add(new THREE.Vector3(0,.65,0)),eye=camera.position.clone();
  const ray=new THREE.Raycaster(),seg=target.clone().sub(eye),length=seg.length();mesh.updateWorldMatrix(true,false);
  ray.set(eye,seg.clone().normalize());ray.near=.03;ray.far=length-.03;const a=ray.intersectObject(mesh,false);
  ray.set(target,seg.clone().normalize().negate());const b=ray.intersectObject(mesh,false);
  return {valid:true,blocked:a.length+b.length>0,dist:length,land:estateTopFix(estateCells122,-883.5,303),edgeLand:estateTopFix(estateCells122,-878.7,303),deck:coords(41.5,7,lift145.level).y};
 }
 function liftCamera145(){""")
    rep("return {phase91:lift145.phase,camera91:", "return {shaft92:lift145.phase==='ascending'?shaftSight92():null,phase91:lift145.phase,camera91:")
    rep("return {rows,worldGarage:ensureGarage90().parent===scene,", "return {aperture92:"+json.dumps(audit,separators=(',',':'))+",rows,worldGarage:ensureGarage90().parent===scene,")
    return src.encode() if binary else src

if __name__=='__main__':
    import sys
    Path(sys.argv[2]).write_bytes(stage92(Path(sys.argv[1]).read_bytes()))
