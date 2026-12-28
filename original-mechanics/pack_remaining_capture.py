#!/usr/bin/env python3
"""Add every remaining scene node from the exact U03 snapshot, retaining source IDs.
No missing node is silently dropped. This is an asset conversion, not a gameplay parity claim.
Usage: python original-mechanics/pack_remaining_capture.py CAPTURE_DIR U03_EXPORT_DIR OUT_DIR
"""
import argparse,hashlib,json,pathlib,sys,struct
from collections import Counter
import numpy as np
P=pathlib.Path
sys.path.insert(0,str(P(__file__).resolve().parent.parent/'original-capture'))
# Local sibling checkout fallback (the committed layout uses the directory above).
if not (P(sys.path[0])/'pack_runtime_subtree.py').exists():
    sys.path.insert(0,str(P(__file__).resolve().parent.parent.parent/'U03-native-work/original-capture'))
from pack_runtime_subtree import Packer
a=argparse.ArgumentParser();a.add_argument("capture",type=P);a.add_argument("u03",type=P);a.add_argument("out",type=P);q=a.parse_args()
src=json.loads((q.capture/"scene-manifest.json").read_text());ns=src["nodes"]
report=json.loads((q.u03/"native-export-report.json").read_text())
used=set()
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
for r in report:
    assert r["status"]=="packed"
    p=q.u03/r["filename"];b=p.with_suffix(".binding.json")
    assert sha(p)==r["sha256"] and sha(b)==r["bindingSha256"]
    ids={v["uuid"] for v in json.loads(b.read_text())["nodes"]}
    assert not (ids&used);used|=ids
initial=len(used);q.out.mkdir(parents=True,exist_ok=True)
additional=[]
for i,row in enumerate(src["scenes"]):
    root=row["root"];p=Packer(q.capture)
    # U03 exports 54 direct main-scene subtrees, but excludes the parent Scene and four auxiliary scenes.
    if i==0:
        p.src["nodes"][root]["children"]=[x for x in ns[root]["children"] if x not in used]
    name=["OriginalMainRemainder","OriginalDesignLab","OriginalAuxiliaryScene2","OriginalAuxiliaryScene3","OriginalGarageScene"][i]
    target=q.out/(name+".glb")
    p.finish(root,target,False)
    b=target.with_suffix(".binding.json")
    binding=json.loads(b.read_text())
    ids={v["uuid"] for v in binding["nodes"]};assert not (ids&used);used|=ids
    with target.open("rb") as f:
        magic,ver,length=struct.unpack("<4sII",f.read(12));assert magic==b"glTF" and ver==2 and length==target.stat().st_size
        n,typ=struct.unpack("<I4s",f.read(8));assert typ==b"JSON";doc=json.loads(f.read(n))
        assert len(doc["nodes"])==len(ids)==len(binding["nodes"])
        if doc.get("buffers"):
            n,typ=struct.unpack("<I4s",f.read(8));assert typ==b"BIN\0" and f.tell()+n==length
        else:assert f.tell()==length
    additional.append({"scene":row["label"],"filename":target.name,"nodes":len(ids),"instancedTransforms":p.instance_count,"uniqueMeshTriangles":p.primitive_triangles,"warnings":len(p.warn),"bytes":target.stat().st_size,"sha256":sha(target),"bindingSha256":sha(b)})
assert used==set(ns),(len(used),len(ns),list(set(ns)-used)[:10])
def v3(v):return dict(zip(("x","y","z"),map(float,v)))
def lamp(n):
    l=n["light"];p=n["matrixWorld"][12:15];row={"uuid":n["uuid"],"name":n["name"],"type":n["type"],"position":v3([p[0],p[1],-p[2]]),"color":v3(l["color"]),"intensity":l["intensity"],"distance":l.get("distance") or 0,"angle":l.get("angle") or 0,"penumbra":l.get("penumbra") or 0,"visible":n["visible"],"parent":n["parent"]}
    if l.get("groundColor"):row["groundColor"]=v3(l["groundColor"])
    if l.get("target") in ns:
        t=ns[l["target"]]["matrixWorld"][12:15];row["target"]=v3([t[0],t[1],-t[2]])
    else:row["target"]=v3([0,0,0])
    return row
scenes=[]
for i,row in enumerate(src["scenes"]):
    def walk(r):
        yield r
        for c in ns[r]["children"]:yield from walk(c)
    lamps=[lamp(ns[x]) for x in walk(row["root"]) if "light" in ns[x]]
    for l in lamps:
        n=ns[l["uuid"]];visible=n["visible"];parent=n["parent"]
        while parent is not None:
            visible=visible and ns[parent]["visible"];parent=ns[parent]["parent"]
        l["visible"]=visible
    ambient=(row.get("background") or {}).get("colorLinear",[.15,.15,.15])
    fog=(row.get("fog") or {})
    entries=[r["filename"] for r in report if r["sourceName"]!="@carRoot"] if i==0 else []
    entries+=[additional[i]["filename"]]
    scenes.append({"label":row["label"],"root":row["root"],"background":v3(ambient),"hasFog":bool(fog),"fogColor":v3(fog.get("color",ambient)),"fogDensity":fog.get("density") or 0,"lighting":lamps,"assets":entries})
car=ns[src["carRoot"]]
p=car["matrixWorld"][12:15]
# Unity mirror-Z world pose. Native importer chooses orientation by node position.
result={"schema":"W159_NATIVE_SCENE_INDEX_1","baseline":src["baseline"],"capturedNodes":len(ns),"u03Nodes":initial,"additionalNodes":len(used)-initial,"representedNodes":len(used),"sceneCount":len(scenes),"scenes":scenes,"carAsset":"OriginalRuntimeVehicles.glb","carSpawn":v3([p[0],p[1],-p[2]]),"carSourceQuaternion":car["rotation"],"houseSourceRoot":src["runtime"]["residence"]["worldPosition"],"additionalAssets":additional,"unityImportVerified":False,"gameplayVerified":False,"scope":"All CPU snapshot nodes represented, including lights/empty/hidden transforms; original external streamed assets, shader and runtime parity not verified."}
(q.out/"native-scene-index.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print("COVERAGE",initial,len(used)-initial,len(ns),"all IDs unique")
