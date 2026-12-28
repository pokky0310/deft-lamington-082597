#!/usr/bin/env python3
"""Build native-importable glTF assets from captured original scene subtrees.
No decimation, no replacement meshes. Original CPU payload remains authoritative.
The binding sidecar preserves original node identifiers and hidden state.
"""
import argparse, io, json, math, pathlib, struct
import numpy as np
from PIL import Image
P=pathlib.Path
DT={"Float32Array":"<f4","Float64Array":"<f8","Int8Array":"i1","Uint8Array":"u1","Uint8ClampedArray":"u1","Int16Array":"<i2","Uint16Array":"<u2","Int32Array":"<i4","Uint32Array":"<u4"}
CT={"i1":5120,"u1":5121,"<i2":5122,"<u2":5123,"<u4":5125,"<f4":5126}
SEM={"position":"POSITION","normal":"NORMAL","tangent":"TANGENT","uv":"TEXCOORD_0","uv1":"TEXCOORD_1","uv2":"TEXCOORD_2","uv3":"TEXCOORD_3","color":"COLOR_0","skinIndex":"JOINTS_0","skinWeight":"WEIGHTS_0"}
TYPE={1:"SCALAR",2:"VEC2",3:"VEC3",4:"VEC4",16:"MAT4"}
WRAP={1000:10497,1001:33071,1002:33648}
FILTER={1003:9728,1004:9984,1005:9986,1006:9729,1007:9985,1008:9987}
def fallback(x,y):return y if x is None else x
def quaternion(r):
    # Stable rotation matrix to glTF XYZW.
    t=float(np.trace(r))
    if t>0:
        s=math.sqrt(t+1)*2; q=[(r[2,1]-r[1,2])/s,(r[0,2]-r[2,0])/s,(r[1,0]-r[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(r)));j=(i+1)%3;k=(i+2)%3
        s=math.sqrt(max(0,1+r[i,i]-r[j,j]-r[k,k]))*2
        q=[0.,0.,0.,0.];q[i]=s/4;q[3]=(r[k,j]-r[j,k])/s;q[j]=(r[j,i]+r[i,j])/s;q[k]=(r[k,i]+r[i,k])/s
    q=np.array(q);q/=np.linalg.norm(q);return q

class Packer:
 def __init__(self,root):
    self.root=P(root);self.src=json.loads((self.root/"scene-manifest.json").read_text())
    assert self.src["schema"]=="W159_RUNTIME_CAPTURE_1"
    self.chunks={x["file"]:np.memmap(self.root/x["file"],mode="r",dtype="u1") for x in self.src["chunks"]}
    self.doc={"asset":{"version":"2.0","generator":"WORLD159 exact runtime subtree migration U03","copyright":"Original WORLD159 user game; CarConcept © Eric Chadwick / Darmstadt Graphics Group GmbH, CC BY 4.0 International"},
      "scene":0,"scenes":[{"nodes":[]}],"nodes":[],"meshes":[],"accessors":[],"bufferViews":[],"buffers":[{}],"materials":[],"textures":[],"images":[],"samplers":[]}
    self.bin=bytearray();self.warn=[];self.extensions=set();self.mat_cache={};self.tex_cache={};self.mesh_cache={};self.attr_cache={};self.binding=[]
    self.primitive_triangles=0;self.instance_count=0
 def raw(self,r):
    assert r["file"] in self.chunks and r["offset"]+r["bytes"]<=len(self.chunks[r["file"]])
    return np.frombuffer(self.chunks[r["file"]],dtype=np.dtype(DT[r["type"]]),count=r["length"],offset=r["offset"])
 def array(self,a):
    raw=a["data"];dt=np.dtype(DT[raw["type"]]);assert a["count"]==0 or (a["count"]-1)*a["stride"]+a["offsetElements"]+a["itemSize"]<=raw["length"]
    return np.ndarray((a["count"],a["itemSize"]),dtype=dt,buffer=self.chunks[raw["file"]],offset=raw["offset"]+a["offsetElements"]*dt.itemsize,strides=(a["stride"]*dt.itemsize,dt.itemsize))
 def view(self,b,target=None):
    while len(self.bin)%4:self.bin.append(0)
    v={"buffer":0,"byteOffset":len(self.bin),"byteLength":len(b)}
    if target:v["target"]=target
    self.bin.extend(b);index=len(self.doc["bufferViews"]);self.doc["bufferViews"].append(v);return index
 def accessor(self,a,semantic="",normalized=False):
    a=np.asarray(a)
    if a.ndim==1:a=a.reshape(-1,1)
    if a.dtype.kind=="f" and a.dtype.itemsize!=4:
        self.warn.append("Float64 attribute converted to Float32: "+semantic);a=a.astype("<f4")
    if a.dtype.kind=="i" and a.dtype.itemsize==4:
        raise ValueError("Unsupported signed 32-bit vertex data: "+semantic)
    d=a.dtype.str;ct=CT.get(d.lstrip("|"),CT.get(d))
    if ct is None:raise ValueError(f"Unsupported accessor dtype {d}")
    if not len(a):raise ValueError("Empty accessor: "+semantic)
    a=np.ascontiguousarray(a.astype(a.dtype.newbyteorder("<"),copy=False));assert np.isfinite(a).all()
    target=34963 if semantic=="INDEX" else (34962 if semantic not in ["INSTANCE","MORPH"] else None)
    x={"bufferView":self.view(a.tobytes(),target),"componentType":ct,"count":len(a),"type":TYPE[a.shape[1]]}
    if normalized and ct!=5126:x["normalized"]=True
    if semantic in ["POSITION","INDEX"]:x["min"]=a.min(0).tolist();x["max"]=a.max(0).tolist()
    i=len(self.doc["accessors"]);self.doc["accessors"].append(x);return i
 def attr(self,gid,name,a,semantic):
    key=(gid,name,semantic)
    if key not in self.attr_cache:
        arr=self.array(a)
        if semantic in ("POSITION","NORMAL","TANGENT") and arr.dtype.kind!="f":
            raise ValueError("Nonfloat geometric vector requires explicit dequantization: "+gid+" "+name)
        self.attr_cache[key]=self.accessor(arr,semantic,a["normalized"])
    return self.attr_cache[key]
 def texture(self,uid):
    if uid in self.tex_cache:return self.tex_cache[uid]
    t=self.src["textures"][uid];s=t.get("source") or {}
    if "file" in s:
        b=(self.root/s["file"]).read_bytes()
        if t["flipY"]:
            im=Image.open(io.BytesIO(b)); out=io.BytesIO();im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(out,format="PNG");b=out.getvalue()
    elif "raw" in s:
        a=self.raw(s["raw"]);w,h=s["width"],s["height"]
        if a.dtype!=np.uint8 or a.size not in (w*h*3,w*h*4):
            self.warn.append("Raw texture requires dedicated conversion: "+uid);self.tex_cache[uid]=None;return None
        im=Image.fromarray(a.reshape(h,w,-1));out=io.BytesIO()
        if t["flipY"]:im=im.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im.save(out,format="PNG");b=out.getvalue()
    else:
        self.warn.append("Missing CPU texture: "+uid+" "+str(s.get("unavailable")));self.tex_cache[uid]=None;return None
    img=len(self.doc["images"]);self.doc["images"].append({"bufferView":self.view(b),"mimeType":"image/png","name":t["name"] or uid})
    sampler={"wrapS":WRAP.get(t["wrapS"],10497),"wrapT":WRAP.get(t["wrapT"],10497),"magFilter":FILTER.get(t["magFilter"],9729),"minFilter":FILTER.get(t["minFilter"],9987)}
    si=len(self.doc["samplers"]);self.doc["samplers"].append(sampler)
    i=len(self.doc["textures"]);self.doc["textures"].append({"source":img,"sampler":si});self.tex_cache[uid]=i;return i
 def texinfo(self,v):
    if not isinstance(v,dict) or "texture" not in v:return None
    uid=v["texture"];i=self.texture(uid)
    if i is None:return None
    t=self.src["textures"][uid];ret={"index":i,"texCoord":int(t.get("channel") or 0)}
    center=t.get("center",[0,0]);rot=t.get("rotation",0);scale=t.get("repeat",[1,1]);offset=t.get("offset",[0,0])
    if rot!=0 and (center!=[0,0] or abs(scale[0]-scale[1])>1e-8):
        self.warn.append("Nontrivial original UV transform requires render validation: "+uid)
    if rot or scale!=[1,1] or offset!=[0,0]:
        self.extensions.add("KHR_texture_transform")
        ret["extensions"]={"KHR_texture_transform":{"offset":offset,"scale":scale,"rotation":-rot}}
    return ret
 def material(self,uid):
    if uid in self.mat_cache:return self.mat_cache[uid]
    row=self.src["materials"][uid];p=row["properties"];kind=row["type"]
    c=p.get("color",{});rgb=c.get("colorLinear",[1,1,1]) if isinstance(c,dict) else [1,1,1]
    alpha=fallback(p.get("opacity"),1)
    out={"name":row["name"] or uid,"pbrMetallicRoughness":{"baseColorFactor":[*rgb,alpha],"metallicFactor":fallback(p.get("metalness"),0),"roughnessFactor":fallback(p.get("roughness"),1)},
        "doubleSided":p.get("side")==2,"extras":{"world159OriginalMaterial":uid,"world159OriginalType":kind}}
    f=out["pbrMetallicRoughness"]
    for key,name in [("map","baseColorTexture")]:
        value=self.texinfo(p.get(key))
        if value:f[name]=value
    mr=p.get("metalnessMap");rr=p.get("roughnessMap")
    if mr or rr:
        if mr==rr:
            value=self.texinfo(mr)
            if value:f["metallicRoughnessTexture"]=value
        else:self.warn.append("Separate original metallic/roughness maps need channel packing: "+uid)
    for key,name in [("normalMap","normalTexture"),("aoMap","occlusionTexture"),("emissiveMap","emissiveTexture")]:
        value=self.texinfo(p.get(key))
        if value:
            if key=="normalMap" and isinstance(p.get("normalScale"),list):value["scale"]=p["normalScale"][0]
            if key=="aoMap":value["strength"]=fallback(p.get("aoMapIntensity"),1)
            out[name]=value
    if p.get("transparent"):out["alphaMode"]="BLEND"
    elif fallback(p.get("alphaTest"),0)>0:out["alphaMode"]="MASK";out["alphaCutoff"]=p["alphaTest"]
    em=p.get("emissive")
    if isinstance(em,dict) and em.get("colorLinear"):
        out["emissiveFactor"]=em["colorLinear"];strength=fallback(p.get("emissiveIntensity"),1)
        if strength!=1:self.extensions.add("KHR_materials_emissive_strength");out.setdefault("extensions",{})["KHR_materials_emissive_strength"]={"emissiveStrength":strength}
    if kind=="MeshBasicMaterial":
        self.extensions.add("KHR_materials_unlit");out.setdefault("extensions",{})["KHR_materials_unlit"]={}
    elif kind not in ["MeshStandardMaterial","MeshPhysicalMaterial"]:
        self.warn.append("Original shader requires native-specific port: "+kind+" "+uid)
    if fallback(p.get("clearcoat"),0)>0:
        self.extensions.add("KHR_materials_clearcoat");out.setdefault("extensions",{})["KHR_materials_clearcoat"]={"clearcoatFactor":p["clearcoat"],"clearcoatRoughnessFactor":fallback(p.get("clearcoatRoughness"),0)}
    if fallback(p.get("transmission"),0)>0:
        self.extensions.add("KHR_materials_transmission");out.setdefault("extensions",{})["KHR_materials_transmission"]={"transmissionFactor":p["transmission"]}
    if fallback(p.get("iridescence"),0)>0:
        self.extensions.add("KHR_materials_iridescence");out.setdefault("extensions",{})["KHR_materials_iridescence"]={"iridescenceFactor":p["iridescence"]}
    i=len(self.doc["materials"]);self.doc["materials"].append(out);self.mat_cache[uid]=i;return i
 def mesh(self,n):
    gid=n["geometry"];g=self.src["geometries"][gid];mats=n.get("materials",[])
    mode=0 if n["type"]=="Points" else 1 if n["type"]=="LineSegments" else 3 if n["type"]=="Line" else 2 if n["type"]=="LineLoop" else 4
    key=(gid,tuple(mats),mode)
    if key in self.mesh_cache:return self.mesh_cache[key]
    if "position" not in g["attributes"]:raise ValueError("Geometry position missing: "+gid)
    attributes={name:self.attr(gid,k,a,name) for k,a in g["attributes"].items() if (name:=SEM.get(k))}
    if any(k not in SEM for k in g["attributes"]):self.warn.append("Custom vertex attributes preserved in capture only: "+gid)
    pos=g["attributes"]["position"];count=pos["count"]
    idx=self.array(g["index"]).reshape(-1) if g["index"] else np.arange(count,dtype="<u4")
    assert not len(idx) or int(idx.min())>=0 and int(idx.max())<count
    start=g["drawRange"]["start"];end=len(idx) if g["drawRange"]["count"] is None else min(len(idx),start+g["drawRange"]["count"])
    groups=g["groups"] if g["groups"] and len(mats)>1 else [{"start":0,"count":len(idx),"materialIndex":0}]
    prims=[]
    for group in groups:
        a=max(start,group["start"]);b=min(end,group["start"]+group["count"])
        if b<=a:continue
        sub=idx[a:b].astype("<u2" if int(idx[a:b].max())<65536 else "<u4")
        if mode==4:
            assert len(sub)%3==0,(gid,a,b);self.primitive_triangles+=len(sub)//3
        x={"attributes":attributes,"indices":self.accessor(sub,"INDEX"),"mode":mode}
        if mats:x["material"]=self.material(mats[group["materialIndex"]])
        if g.get("morphAttributes"):
            morph=g["morphAttributes"];targets=[]
            for i in range(max(map(len,morph.values()))):
                target={}
                for k,rows in morph.items():
                    if k not in ("position","normal","tangent") or i>=len(rows):continue
                    ar=self.array(rows[i]).astype("<f4")
                    if not g["morphTargetsRelative"]:ar=ar-self.array(g["attributes"][k]).astype("<f4")
                    target[SEM[k]]=self.accessor(ar,"MORPH")
                targets.append(target)
            x["targets"]=targets
        prims.append(x)
    if not prims:raise ValueError("Empty mesh draw range: "+gid)
    result=len(self.doc["meshes"]);self.doc["meshes"].append({"name":g["name"] or gid,"primitives":prims});self.mesh_cache[key]=result;return result
 def instances(self,n,out):
    count=n.get("instanceCount")
    if count is None:return
    assert count>0
    rows=self.array(n["instanceMatrix"])[:count];translations=[];rotations=[];scales=[]
    for ar in rows:
        m=ar.reshape(4,4,order="F");p=m[:3,:3].astype(float);s=np.linalg.norm(p,axis=0)
        # Complete missing axes only for exactly degenerate source transforms.
        # The omitted axis has zero scale, so the rotation there cannot change the geometry.
        nonzero=np.where(s>=1e-10)[0].tolist()
        if len(nonzero)==3:
            if np.linalg.det(p)<0:s[0]*=-1
            r=p/s
        else:
            r=np.zeros((3,3));s[s<1e-10]=0
            for j in nonzero:r[:,j]=p[:,j]/s[j]
            if len(nonzero)==2:
                j=next(x for x in range(3) if x not in nonzero)
                r[:,j]=np.cross(r[:,(j+1)%3],r[:,(j+2)%3])
            elif len(nonzero)==1:
                j=nonzero[0];k=(j+1)%3;ell=(j+2)%3
                axis=np.eye(3)[:,int(np.argmin(np.abs(r[:,j])))]
                r[:,k]=np.cross(axis,r[:,j]);r[:,k]/=np.linalg.norm(r[:,k]);r[:,ell]=np.cross(r[:,j],r[:,k])
            else:r=np.eye(3)
        if np.max(np.abs(r*s-p))>2e-5:raise ValueError("Degenerate transform reconstruction differs")
        if np.max(np.abs(r.T@r-np.eye(3)))>2e-4:raise ValueError("Sheared instance cannot become glTF TRS without loss")
        translations.append(m[:3,3]);rotations.append(quaternion(r));scales.append(s)
    a={"TRANSLATION":self.accessor(np.array(translations,dtype="<f4"),"INSTANCE"),"ROTATION":self.accessor(np.array(rotations,dtype="<f4"),"INSTANCE"),"SCALE":self.accessor(np.array(scales,dtype="<f4"),"INSTANCE")}
    if n.get("instanceColor"):
        a["_COLOR_0"]=self.accessor(self.array(n["instanceColor"])[:count],"INSTANCE");self.warn.append("Instance color extension needs Unity shader verification")
    out.setdefault("extensions",{})["EXT_mesh_gpu_instancing"]={"attributes":a};self.extensions.add("EXT_mesh_gpu_instancing");self.instance_count+=count
 def node(self,uid,root_uid,identity,parent=None):
    n=self.src["nodes"][uid]
    if n.get("skeleton"):raise ValueError("Skinned mesh needs bone import: "+uid)
    name="W159_"+uid.replace("-","")
    out={"name":name,"matrix":np.eye(4).flatten(order="F").tolist() if identity and uid==root_uid else n["matrix"],
         "extras":{"world159SourceUUID":uid,"world159OriginalName":n["name"],"world159OriginalVisible":n["visible"]}}
    i=len(self.doc["nodes"]);self.doc["nodes"].append(out)
    world=(np.eye(4) if parent is None else parent)@np.asarray(out["matrix"]).reshape(4,4,order="F")
    self.binding.append({"uuid":uid,"nativeName":name,"originalName":n["name"],"visible":n["visible"],"layers":n["layers"],"renderOrder":n["renderOrder"],"castShadow":n["castShadow"],"receiveShadow":n["receiveShadow"],"expectedPositionMirrorZ":{"x":float(world[0,3]),"y":float(world[1,3]),"z":float(-world[2,3])}})
    if n.get("geometry"):
        g=self.src["geometries"][n["geometry"]]
        capacity=g["index"]["count"] if g["index"] else g["attributes"]["position"]["count"]
        start=g["drawRange"]["start"];end=capacity if g["drawRange"]["count"] is None else min(capacity,start+g["drawRange"]["count"])
        if n.get("instanceCount")==0 or end<=start:
            self.binding[-1]["sourceDrawDisabled"]=True
            self.warn.append("Original zero-instance or empty draw range: transform only "+uid)
        else:
            out["mesh"]=self.mesh(n);self.instances(n,out)
            if n.get("morphTargetInfluences") is not None:out["weights"]=n["morphTargetInfluences"]
    if n["children"]:out["children"]=[self.node(c,root_uid,identity,world) for c in n["children"]]
    if n.get("light") or n.get("camera"):self.warn.append("Light/camera properties retained in scene capture; native binding required: "+uid)
    return i
 def finish(self,uid,out,identity):
    self.doc["scenes"][0]["nodes"]=[self.node(uid,uid,identity)]
    self.doc["buffers"][0]["byteLength"]=len(self.bin)
    if self.extensions:self.doc["extensionsUsed"]=sorted(self.extensions)
    if "EXT_mesh_gpu_instancing" in self.extensions:self.doc["extensionsRequired"]=["EXT_mesh_gpu_instancing"]
    for k in ["materials","textures","images","samplers","meshes","accessors","bufferViews"]:
        if not self.doc[k]:del self.doc[k]
    if not self.bin:del self.doc["buffers"]
    b=json.dumps(self.doc,separators=(",",":"),ensure_ascii=False).encode();b+=b" "*((-len(b))%4)
    self.bin.extend(b"\0"*((-len(self.bin))%4));total=12+8+len(b)+(8+len(self.bin) if self.bin else 0)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_bytes(struct.pack("<4sII",b"glTF",2,total)+struct.pack("<I4s",len(b),b"JSON")+b+(struct.pack("<I4s",len(self.bin),b"BIN\0")+self.bin if self.bin else b""))
    binding={"baseline":self.src["baseline"],"root":uid,"rootTransformReset":identity,"nodes":self.binding,"rig":self.src.get("rig") if uid==self.src.get("carRoot") else None,
      "geometryTrianglesInUniqueNativeMeshes":self.primitive_triangles,"instanceCount":self.instance_count,"warnings":self.warn,
      "scope":"Native glTF asset; original hidden-state sidecar must be applied. Unity visual and runtime equivalence unverified."}
    out.with_suffix(".binding.json").write_text(json.dumps(binding,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({"output":str(out),"bytes":out.stat().st_size,"nodes":len(self.binding),"uniqueMeshTriangles":self.primitive_triangles,"instances":self.instance_count,"warnings":len(self.warn)},indent=2))

if __name__=="__main__":
 a=argparse.ArgumentParser();a.add_argument("capture",type=P);a.add_argument("--root");a.add_argument("--car",action="store_true");a.add_argument("--output",type=P,required=True);a.add_argument("--preserve-root-transform",action="store_true");n=a.parse_args();p=Packer(n.capture);uid=p.src.get("carRoot") if n.car else n.root
 if not uid or uid not in p.src["nodes"]:raise ValueError("Select a captured source root")
 p.finish(uid,n.output,not n.preserve_root_transform)
