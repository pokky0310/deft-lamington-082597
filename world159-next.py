from pathlib import Path
import gzip, json, struct, shutil, hashlib
BASE_RUN=50621426125
LABEL="WORLD159 Stage204 — read-only residence mesh inspection (never deploy)"
QA="movement"
site=Path("_site")
out=Path("qa-results")
out.mkdir(exist_ok=True)
src=site/"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz"
assert src.is_file()
raw=gzip.decompress(src.read_bytes())
assert raw[:4]==b"glTF"
length,typ=struct.unpack_from("<II",raw,12)
assert typ==0x4e4f534a
g=json.loads(raw[20:20+length])
info={"nodes":g["nodes"],"meshes":g["meshes"],"accessors":g["accessors"],"materials":g.get("materials",[]),"scenes":g["scenes"],"sha":hashlib.sha256(raw).hexdigest()}
(out/"house-metadata.json").write_text(json.dumps(info,separators=(",",":")))
shutil.copyfile(src,out/"house.glb.gz")
Path("qa.mjs").write_text("console.log('Stage204 read-only extraction; intentionally stop before publication'); process.exit(1);\\n".replace("\\n","\n"))
# No modification to static site files; test exits nonzero by design.
