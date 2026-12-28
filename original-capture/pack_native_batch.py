#!/usr/bin/env python3
"""Reproduce the audited set of native assets from a verified runtime capture.
A failure is recorded, never substituted with a replacement mesh.
"""
import argparse, hashlib, json, pathlib, struct, subprocess, sys
P=pathlib.Path
here=P(__file__).resolve().parent
a=argparse.ArgumentParser();a.add_argument("capture",type=P);a.add_argument("output",type=P);args=a.parse_args()
src=json.loads((args.capture/"scene-manifest.json").read_text())
roots=src["nodes"][src["scenes"][0]["root"]]["children"]
plan=json.loads((here/"native-export-plan.json").read_text())
args.output.mkdir(parents=True,exist_ok=True)
report=[]
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
for entry in plan:
    name=entry["sourceName"];fn=entry["filename"];target=args.output/fn
    row={"sourceName":name,"filename":fn}
    try:
        ids=[src["carRoot"]] if name=="@carRoot" else [i for i in roots if src["nodes"][i]["name"]==name]
        if len(ids)!=1:raise ValueError("Root resolution is not unique")
        command=[sys.executable,str(here/"pack_runtime_subtree.py"),str(args.capture),"--root",ids[0],"--output",str(target)]
        if not entry["reset"]:command.append("--preserve-root-transform")
        r=subprocess.run(command,text=True,capture_output=True,check=True)
        stats=json.loads(r.stdout);binding=json.loads(target.with_suffix(".binding.json").read_text())
        with target.open("rb") as f:
            magic,version,length=struct.unpack("<4sII",f.read(12));assert magic==b"glTF" and version==2 and length==target.stat().st_size
            n,typ=struct.unpack("<I4s",f.read(8));assert typ==b"JSON";doc=json.loads(f.read(n))
            assert len(doc["nodes"])==len(binding["nodes"])==stats["nodes"]
            if doc.get("buffers"):
                n,typ=struct.unpack("<I4s",f.read(8));assert typ==b"BIN\0";assert n>=doc["buffers"][0]["byteLength"] and n<=doc["buffers"][0]["byteLength"]+3
                assert f.tell()+n==length
            else:assert f.tell()==length
        assert len({x["uuid"] for x in binding["nodes"]})==len(binding["nodes"])
        assert all("expectedPositionMirrorZ" in x for x in binding["nodes"])
        stats.pop("output")
        row.update(status="packed",root=ids[0],**stats,sha256=sha(target),bindingSha256=sha(target.with_suffix(".binding.json")))
    except Exception as e:
        row.update(status="blocked",error=str(e)+("\n"+e.stderr[-1500:] if isinstance(e,subprocess.CalledProcessError) else ""))
        for x in (target,target.with_suffix(".binding.json")):
            if x.exists():x.unlink()
    report.append(row)
    print(row["status"],name,row.get("nodes",""),row.get("warnings",""),flush=True)
    (args.output/"native-export-report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print("packed",sum(x["status"]=="packed" for x in report),"of",len(report),flush=True)
sys.exit(0 if all(x["status"]=="packed" for x in report) else 2)
