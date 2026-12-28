#!/usr/bin/env python3
"""Extract the actual source GLB, never regenerate an approximation.
The mobile JavaScript and its embedded GLB are independently pinned by SHA-256.
"""
import argparse, base64, gzip, hashlib, json, math, pathlib, re, struct, urllib.request
from collections import Counter
import numpy as np

JS_SHA="e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4"
CAR_SHA="c272098089d78c5cd9fd9f24ff50ee8acf8d932c55f2d55fc10adb6c8998966b"
BASE="https://pokky0310.github.io/deft-lamington-082597"
P=pathlib.Path

def sha(b): return hashlib.sha256(b).hexdigest()

def extract_car(source):
    source=gzip.decompress(source) if source[:2]==b"\x1f\x8b" else source
    if sha(source)!=JS_SHA: raise ValueError("Not the pinned WORLD159 Stage207 mobile script")
    matches=re.findall(rb'world189CarBytes\("([A-Za-z0-9+/=]+)"\)',source)
    if len(matches)!=1: raise ValueError("Original GLB expression not uniquely found")
    glb=base64.b64decode(matches[0],validate=True)
    if sha(glb)!=CAR_SHA: raise ValueError("Embedded GLB mismatch")
    return source,glb

def parse(glb):
    magic,version,size=struct.unpack_from("<4sII",glb,0)
    if (magic,version,size)!=(b"glTF",2,len(glb)): raise ValueError("Invalid GLB header")
    n,typ=struct.unpack_from("<I4s",glb,12)
    if typ!=b"JSON": raise ValueError("Missing JSON chunk")
    d=json.loads(glb[20:20+n]); nbin,typ=struct.unpack_from("<I4s",glb,20+n)
    if typ!=b"BIN\0" or 28+n+nbin!=len(glb): raise ValueError("Bad BIN chunk")
    buf=memoryview(glb)[28+n:]; assert len(d["buffers"])==1 and d["buffers"][0]["byteLength"]<=len(buf)
    types={5120:"i1",5121:"u1",5122:"<i2",5123:"<u2",5125:"<u4",5126:"<f4"}
    dims={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}
    def access(i):
        a=d["accessors"][i]; v=d["bufferViews"][a["bufferView"]]; assert v["buffer"]==0 and not a.get("sparse")
        dt=np.dtype(types[a["componentType"]]); dim=dims[a["type"]]; step=v.get("byteStride",dt.itemsize*dim)
        offset=v.get("byteOffset",0)+a.get("byteOffset",0); count=a["count"]; end=offset+(count-1)*step+dim*dt.itemsize
        assert end<=v.get("byteOffset",0)+v["byteLength"]<=len(buf)
        arr=np.ndarray((count,dim),dtype=dt,buffer=buf,offset=offset,strides=(step,dt.itemsize))
        assert np.isfinite(arr).all()
        return arr
    return d,buf,access

def matrix(n):
    if "matrix" in n: return np.array(n["matrix"],dtype=float).reshape(4,4,order="F")
    x,y,z,w=n.get("rotation",[0,0,0,1]); t=n.get("translation",[0,0,0]); s=n.get("scale",[1,1,1])
    m=np.eye(4);m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag(s);m[:3,3]=t
    return m

def audit(source,glb):
    d,buf,acc=parse(glb)
    for a in range(len(d["accessors"])): acc(a)
    tri=verts=prims=0; refs=Counter(); allpos=[];nodes=[]
    def walk(i,parent):
        nonlocal tri,verts,prims
        n=d["nodes"][i];m=parent@matrix(n)
        entry={"index":i,"name":n.get("name",""),"matrix":m.flatten(order="F").tolist(),"triangles":0}
        if "mesh" in n:
            mesh=d["meshes"][n["mesh"]]
            for p in mesh["primitives"]:
                assert p.get("mode",4)==4
                v=acc(p["attributes"]["POSITION"]);ix=acc(p["indices"]).reshape(-1)
                assert len(ix)%3==0 and int(ix.max())<len(v) and int(ix.min())>=0
                for k,a in p["attributes"].items():assert len(acc(a))==len(v),(k,a)
                world=v@m[:3,:3].T+m[:3,3];allpos.append(world)
                tri+=len(ix)//3;entry["triangles"]+=len(ix)//3;verts+=len(v);prims+=1;refs[p["material"]]+=1
        nodes.append(entry)
        for child in n.get("children",[]):walk(child,m)
    for i in d["scenes"][d.get("scene",0)]["nodes"]:walk(i,np.eye(4))
    assert len(nodes)==len(d["nodes"])==101 and len(d["meshes"])==97 and len(d["materials"])==29 and len(d["images"])==14
    combined=np.concatenate(allpos)
    names=[n["name"] for n in nodes]
    for name in ["BodyRoofPanel","BodyPillars","BodyRearPanelsColor1","BodyWindshield","WheelFrontL","WheelFrontR","WheelRearL","WheelRearR"]:
        assert name in names,name
    images=[]
    for i,img in enumerate(d["images"]):
        v=d["bufferViews"][img["bufferView"]]; b=bytes(buf[v.get("byteOffset",0):v.get("byteOffset",0)+v["byteLength"]])
        assert img["mimeType"]=="image/png" and b.startswith(b"\x89PNG\r\n\x1a\n")
        w,h=struct.unpack_from(">II",b,16);images.append({"index":i,"width":w,"height":h,"bytes":len(b),"sha256":sha(b)})
    # Guard the rig constants below against source changes; no reconstructed missing geometry.
    required=[
       b'v.position.set(.91*D,.79,.8)',
       b'Mz.name="FullOpenRoadsterRoof"',
       b'Mz.position.set(0,.1*P,-1.92*P),Mz.rotation.x=-.1*P',
       b'v.getY(P)+v.getY(D)+v.getY(w))/3<-.43',
       b'o.y>.945&&o.z<-.455',
       b'FlightWheelPivot_',
       b'w/2.25',
       b'Az.position.set(-350,.69,215)'
    ]
    for token in required: assert token in source,token
    return {
      "baseline":"WORLD159 Stage207 mobile",
      "source_js_sha256":sha(source),"glb_sha256":sha(glb),"glb_bytes":len(glb),
      "nodes":len(nodes),"meshes":len(d["meshes"]),"primitives":prims,"vertices":verts,"triangles":tri,
      "materials":len(d["materials"]),"textures":len(d["textures"]),"images":images,
      "bounds_min":combined.min(0).tolist(),"bounds_max":combined.max(0).tolist(),
      "extensions_used":d.get("extensionsUsed",[]),"material_primitive_counts":dict(refs),
      "source_nodes":nodes,"source_materials":d["materials"],"license":d["asset"]["copyright"],
      "source_runtime_rig":{
       "source_world_spawn_rh":[-350,.69,215],
       "door_pivot_r_l_rh":[[.91,.79,.8],[-.91,.79,.8]],
       "roof_name":"FullOpenRoadsterRoof","roof_duration_s":2.25,
       "roof_translation_open_rh":[0,.1,-1.92],"roof_rotation_x_open_radians":-.1,
       "pillar_partition":"source local triangle mean Y < -0.43",
       "rear_panel_partition":"car-space triangle centroid Y > 0.945 and Z < -0.455"
      },
      "scope":"Base embedded GLB verified byte-for-byte. Procedural attachments, runtime material overrides, transformations and Unity rendered fidelity require separate runtime capture/testing."
    }

def main():
    a=argparse.ArgumentParser();a.add_argument("--source",type=P);a.add_argument("--output",type=P,required=True);a.add_argument("--report",type=P,required=True);n=a.parse_args()
    if n.source: data=n.source.read_bytes()
    else:
        with urllib.request.urlopen(BASE+"/world159-game-mobile.js.gz?v=207",timeout=90) as response:data=response.read()
    source,glb=extract_car(data);r=audit(source,glb)
    n.output.parent.mkdir(parents=True,exist_ok=True);n.output.write_bytes(glb);assert sha(n.output.read_bytes())==CAR_SHA
    n.report.parent.mkdir(parents=True,exist_ok=True);n.report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:r[k] for k in ("glb_sha256","glb_bytes","nodes","meshes","primitives","vertices","triangles","materials","textures","bounds_min","bounds_max")},indent=2))
if __name__=="__main__":main()
