#!/usr/bin/env python3
"""Verify actual captured runtime data, without treating missing resources or untested Unity as done."""
import argparse, hashlib, json, pathlib, re
import numpy as np
P=pathlib.Path
DTYPES={"Float32Array":"<f4","Float64Array":"<f8","Int8Array":"i1","Uint8Array":"u1","Uint8ClampedArray":"u1","Int16Array":"<i2","Uint16Array":"<u2","Int32Array":"<i4","Uint32Array":"<u4"}
def verify(root):
    d=json.loads((root/"scene-manifest.json").read_text());rep=json.loads((root/"capture-report.json").read_text())
    assert d["schema"]=="W159_RUNTIME_CAPTURE_1"
    chunks={x["file"]:x["bytes"] for x in d["chunks"]}
    assert len(chunks)==len(d["chunks"])
    files={}; hashes={}
    for name,length in chunks.items():
        assert re.fullmatch(r"data-\d{4}\.bin",name) and (root/name).stat().st_size==length
        files[name]=np.memmap(root/name,dtype="u1",mode="r")
        h=hashlib.sha256()
        with (root/name).open("rb") as f:
            for b in iter(lambda:f.read(2**20),b""):h.update(b)
        hashes[name]=h.hexdigest()
    def attr(a):
        if a is None:return None
        raw=a["data"];assert raw and raw["file"] in files
        dt=np.dtype(DTYPES[raw["type"]]); assert raw["bytes"]==raw["length"]*dt.itemsize
        assert 0<=raw["offset"]<=raw["offset"]+raw["bytes"]<=chunks[raw["file"]]
        ar=np.ndarray((a["count"],a["itemSize"]),dtype=dt,buffer=files[raw["file"]],
             offset=raw["offset"]+a["offsetElements"]*dt.itemsize,strides=(a["stride"]*dt.itemsize,dt.itemsize))
        assert a["count"]==0 or (a["count"]-1)*a["stride"]+a["offsetElements"]+a["itemSize"]<=raw["length"]
        return ar
    total_positions=0;triangle_indices=0;types={};missing_position=[];missing_material=[]
    for uid,g in d["geometries"].items():
        pos=g["attributes"].get("position")
        if pos is None:missing_position.append(uid);continue
        ar=attr(pos);assert ar.shape[1]==3 and np.isfinite(ar).all(),uid;total_positions+=len(ar)
        if g["index"] is not None:
            ix=attr(g["index"]);assert not len(ix) or (int(ix.min())>=0 and int(ix.max())<len(ar)),uid;triangle_indices+=ix.size
        for a in g["attributes"].values():attr(a)
        for a in [x for rows in g["morphAttributes"].values() for x in rows]:attr(a)
    for uid,n in d["nodes"].items():
        assert uid==n["uuid"];assert all(np.isfinite(n["matrixWorld"]));assert len(n["matrixWorld"])==16
        assert n["geometry"] in d["geometries"] if "geometry" in n else True
        assert all(c in d["nodes"] for c in n["children"])
        missing_material.extend(m for m in n.get("materials",[]) if m not in d["materials"])
        types[n["type"]]=types.get(n["type"],0)+1
        if n.get("instanceMatrix"):
            ar=attr(n["instanceMatrix"]);assert ar.shape[1]==16 and n["instanceCount"]<=len(ar) and np.isfinite(ar).all()
    assert not missing_material
    car=d.get("carRoot")
    car_parts=[]
    if car:
        def visit(uid):
            n=d["nodes"][uid];car_parts.append({"uuid":uid,"name":n["name"],"type":n["type"],"visible":n["visible"]})
            for c in n["children"]:visit(c)
        visit(car)
    images_verified=0
    for uid,t in d["textures"].items():
        s=t["source"]
        if s and "file" in s:
            f=root/s["file"];assert f.stat().st_size==s["bytes"]
            with f.open("rb") as stream: assert stream.read(8)==b"\x89PNG\r\n\x1a\n"
            images_verified+=1
    report={"source_boot_ready":bool(d["runtime"]["bootReady"]),"nodes":len(d["nodes"]),"geometries":len(d["geometries"]),
            "vertex_positions":total_positions,"indexed_elements":triangle_indices,"node_types":types,
            "geometries_without_position":missing_position,"images_verified":images_verified,
            "textures_unavailable":rep["unavailableTextures"],"car_runtime_nodes":len(car_parts),
            "car_rig_captured":bool(d["rig"]),"binary_sha256":hashes,
            "scope":"Captured CPU runtime geometry integrity only. Not a Unity import or complete migration."}
    (root/"capture-integrity.json").write_text(json.dumps(report,indent=2)+"\n")
    (root/"car-runtime-parts.json").write_text(json.dumps(car_parts,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k not in ("binary_sha256","geometries_without_position")},indent=2))
    if not d["runtime"]["bootReady"]:raise RuntimeError("Source runtime did not fully boot; capture is partial")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("directory",type=P);a=p.parse_args();verify(a.directory)
