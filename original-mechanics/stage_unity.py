#!/usr/bin/env python3
"""Stage the verified U03 and U04 native assets into the existing Unity project.
Never overwrite different bytes. The caller supplies the exact capture archive/checkpoint.
"""
import argparse,hashlib,json,pathlib,shutil
P=pathlib.Path
a=argparse.ArgumentParser();a.add_argument("u03",type=P);a.add_argument("extra",type=P);a.add_argument("mechanics",type=P);a.add_argument("unity",type=P);q=a.parse_args()
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def copy(p,t,digest=None):
    if digest:assert sha(p)==digest,(p,"checksum")
    t.parent.mkdir(parents=True,exist_ok=True)
    if t.exists():
        assert sha(t)==sha(p),("Different existing asset; preserve it",str(t))
    else:shutil.copyfile(p,t)
    assert sha(t)==sha(p)
r=json.loads((q.u03/"native-export-report.json").read_text())
index=json.loads((q.extra/"native-scene-index.json").read_text())
assert index["representedNodes"]==index["capturedNodes"]==29298
dest=q.unity/"Assets/Models/World159/Captured"
for rows,base in [(r,q.u03),(index["additionalAssets"]+index["startupAssets"]+index["deferredDeckAssets"],q.extra)]:
    for x in rows:
        p=base/x["filename"];b=p.with_suffix(".binding.json")
        copy(p,dest/p.name,x["sha256"]);copy(b,dest/b.name,x["bindingSha256"])
assert sha(q.mechanics)=="668f54cf816d73c45c7f8cf0edb2ea439abe0b1fce67ab43256861bdefbb15e3", "Mechanics must be the exact verified owner checkpoint"
m=json.loads(q.mechanics.read_text())
assert m["schema"]=="W159_ORIGINAL_MECHANICS_1" and m["stats"]=={"surfaces":78,"basementSteps":22,"walls":534,"dynamic":10}
for x in m["walls"]+m["dynamic"]:x.setdefault("meshIndex",-1)
origin=[m["spawn"][0]-2.8,m["spawn"][1],m["spawn"][2]-4.95]
m["garageOrigin"]=origin
m["sourceArtifactSha256"]="38fe6cf7c2418178559068ecfa2b34cd7dd393261deddb35646405e32def23f1"
m["sourceMechanicsSha256"]=sha(q.mechanics)
resources=q.unity/"Assets/Resources/World159/U04"
resources.mkdir(parents=True,exist_ok=True)
def write_json(t,data):
    b=(json.dumps(data,ensure_ascii=False,separators=(",",":"))+"\n").encode()
    if t.exists():assert t.read_bytes()==b,("Different asset; preserve existing",str(t))
    else:t.write_bytes(b)
write_json(resources/"mechanics.json",m);copy(q.extra/"native-scene-index.json",resources/"native-scene-index.json")
print("STAGED",len(r)+len(index["additionalAssets"])+len(index["startupAssets"])+len(index["deferredDeckAssets"]),"GLB and bindings;",index["representedNodes"],"nodes; garage origin",origin, "floor/obstacles",m["stats"])
