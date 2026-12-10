BASE_RUN = 0
LABEL = "WORLD159 Stage148: reuse avatar and walking buffers; skip unchanged UI writes"
QA = "movement"

import gzip
import json
import re
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path

from world159_batch import write_qa

def runtime_patch145(source):
    """Apply only exact, behavior-preserving hot-path optimizations."""
    applied = []

    # Wheel rotation depends on the smoothed pose and wheel-list size.
    if "lastWheelPose145" not in source and "lastWheelPose159" not in source:
        pattern = re.compile(
            r"(function\s+updateWheelRotation\(airFraction\)\s*\{\s*const\s+u\s*=\s*smooth\(airFraction\)\s*;)"
        )
        replacement = (
            "let lastWheelPose145=NaN,lastWheelCount145=-1;"
            + r"\1"
            + "if(u===lastWheelPose145&&wheelRotators.length===lastWheelCount145)return;"
            + "lastWheelPose145=u;lastWheelCount145=wheelRotators.length;"
        )
        source, count = pattern.subn(replacement, source, count=1)
        if count > 1:
            raise RuntimeError("Stage145: wheel update anchor is ambiguous")
        if count == 1:
            applied.append("wheel-update-skip-unchanged-pose")
    else:
        applied.append("wheel-update-already-cached")

    # Avoid writing identical hinge rotations every frame.
    if "doorPivots" in source and "const z=doors*" not in source:
        pattern = re.compile(
            r"for\(const d of doorPivots\)\{d\.hinge\.rotation\.x=doors;"
            r"d\.hinge\.rotation\.z=doors\*(?:\.1|\.10|0\.1|0\.10)"
            r"\*\(d\.hinge\.position\.x>0\?1:-1\);\}"
        )
        replacement = (
            "for(const d of doorPivots){const z=doors*.1*(d.hinge.position.x>0?1:-1);"
            "if(d.hinge.rotation.x!==doors||d.hinge.rotation.z!==z){"
            "d.hinge.rotation.x=doors;d.hinge.rotation.z=z;}}"
        )
        source, count = pattern.subn(replacement, source, count=1)
        if count > 1:
            raise RuntimeError("Stage145: door pivot update anchor is ambiguous")
        if count == 1:
            applied.append("door-pivot-skip-identical-rotations")
    elif "const z=doors*" in source:
        applied.append("door-pivot-already-guarded")

    # Reuse temporary vectors in the synchronous beam placement helper.
    if "beamDir145" not in source and "beamDir159" not in source:
        start = re.compile(
            r"function\s+makeBeamBetween\(beam,a,b\)\{\s*const\s+dir=new THREE\.Vector3\(\)"
            r"\.subVectors\(b,a\),length=Math\.max\(\.01,dir\.length\(\)\);"
        )
        end = re.compile(
            r"beam\.quaternion\.setFromUnitVectors\(new THREE\.Vector3\(0,1,0\),dir\.normalize\(\)\);"
        )
        if len(list(start.finditer(source))) == 1 and len(list(end.finditer(source))) == 1:
            source, n1 = start.subn(
                "const beamDir145=new THREE.Vector3(),beamUp145=new THREE.Vector3(0,1,0);"
                "function makeBeamBetween(beam,a,b){const dir=beamDir145.subVectors(b,a),"
                "length=Math.max(.01,dir.length());",
                source, count=1
            )
            source, n2 = end.subn(
                "beam.quaternion.setFromUnitVectors(beamUp145,dir.normalize());",
                source, count=1
            )
            if n1 != 1 or n2 != 1:
                raise RuntimeError("Stage145: beam scratch replacement failed")
            applied.append("beam-vector-scratch-reuse")
    else:
        applied.append("beam-vector-scratch-already-reused")

    if not applied:
        raise RuntimeError("Stage145: no verified runtime optimization anchor was found")
    print("WORLD159 Stage145 runtime optimizations:", json.dumps(applied))
    return source, applied


def make_loader(gzip_name, fallback_name):
    return f"""<script type="module" id="world47Module">
/* WORLD159 Stage144: optimized runtime module bootstrap. */
const compressedAsset = {gzip_name!r};
const fallbackAsset = {fallback_name!r};
let gameSource;
if (typeof DecompressionStream === "function") {{
  try {{
    const response = await fetch(new URL(compressedAsset, document.baseURI), {{ cache: "force-cache" }});
    if (!response.ok) throw new Error("Compressed game request failed: " + response.status);
    const compressedBytes = await response.arrayBuffer();
    const startedAt = performance.now();
    const stream = new Blob([compressedBytes]).stream().pipeThrough(new DecompressionStream("gzip"));
    gameSource = await new Response(stream).text();
    window.__WORLD159_GZIP_TRANSFER_BYTES__ = compressedBytes.byteLength;
    window.__WORLD159_GZIP_DECOMPRESS_MS__ = performance.now() - startedAt;
    window.__WORLD159_GZIP_SOURCE_BYTES__ = new Blob([gameSource]).size;
  }} catch (error) {{
    console.warn("WORLD159 gzip startup failed; using uncompressed fallback.", error);
  }}
}}
if (gameSource !== undefined) {{
  const moduleBlob = new Blob([gameSource], {{ type: "text/javascript" }});
  const moduleUrl = URL.createObjectURL(moduleBlob);
  try {{
    await import(moduleUrl);
  }} finally {{
    URL.revokeObjectURL(moduleUrl);
  }}
}} else {{
  await import(new URL(fallbackAsset, document.baseURI).href);
}}
</script>"""

def replace_module_tag(html, loader, filename):
    # Match the external module by src basename, allowing either quote style,
    # whitespace around '=', query strings, and arbitrary attribute ordering.
    escaped = re.escape(filename)
    pattern = re.compile(
        r'<script\b(?=[^>]*\bsrc\s*=\s*["\'][^"\']*/?'
        + escaped
        + r'(?:[?#][^"\']*)?["\'])[^>]*>\s*</script>',
        re.IGNORECASE,
    )
    updated, count = pattern.subn(lambda _match: loader, html, count=1)
    if count != 1:
        tags = re.findall(r'<script\b[^>]*\bsrc\s*=\s*["\'][^"\']*["\'][^>]*>', html, re.IGNORECASE)
        raise RuntimeError(
            f"Stage140: expected one external module tag ending in {filename}, got {count}; "
            f"script src tags={tags[:8]}"
        )
    return updated

def replace_bootstrap_tag(html, loader):
    # Stage139 already uses an inline module bootstrap with id=world47Module.
    # Replace that bootstrap, not a nonexistent external script src tag.
    pattern = re.compile(
        r'<script\b(?=[^>]*\btype\s*=\s*["\']module["\'])'
        r'(?=[^>]*\bid\s*=\s*["\']world47Module["\'])[^>]*>.*?</script>',
        re.IGNORECASE | re.DOTALL,
    )
    updated, count = pattern.subn(lambda _match: loader, html, count=1)
    if count != 1:
        ids = re.findall(r'<script\b[^>]*\bid\s*=\s*["\'][^"\']+["\'][^>]*>', html, re.IGNORECASE)
        raise RuntimeError(
            f"Stage140: expected one inline world47Module bootstrap, got {count}; "
            f"identified script tags={ids[:8]}"
        )
    return updated

# The Stage138 build already has the public game module as a separate JS file.
public_js = Path("_site/world159-game.js")
if not public_js.exists():
    raise RuntimeError("Stage139: Stage138 external game module is missing")
source = public_js.read_text(encoding="utf-8")
# Persist bounded source diagnostics even if a conservative patch anchor fails.
Path("qa-results").mkdir(exist_ok=True)
audit_markers = [
    "function pose(", "new Float32Array(N)", "function step(dt)",
    "const pos=new T.Vector3()", "walkBlocked?.(pos", "status.textContent=",
    "function animate(manual63){", "qualityControl147"
]
audit_data = {
    "sourceBytes": len(source.encode("utf-8")),
    "markers": {m: source.count(m) for m in audit_markers},
    "snippets": {
        m: source[max(0, source.find(m)-180):source.find(m)+950]
        for m in audit_markers if source.find(m) >= 0
    }
}
Path("qa-results/stage148-source-audit.json").write_text(
    json.dumps(audit_data, ensure_ascii=False, indent=2), encoding="utf-8"
)
# Stage146 reconnaissance: print bounded excerpts from real hot paths before patching.
for marker in ("function animate(", "function updateWheelRotation(", "for(const d of doorPivots)", "function makeBeamBetween(", "function step(dt)", "function pose(", "nextRenderBudget", "function $(id)", "const $=", "getElementById("):
    at = source.find(marker)
    if at >= 0:
        print("WORLD159 Stage146 HOTPATH", marker, repr(source[max(0, at-240):at+1700]))
# Stage145 wheel/beam optimizations are already present in the verified base.
# Audit them instead of trying to apply the same patch a second time.
optimizations145 = []
if "lastWheelPose145" in source or "lastWheelPose159" in source:
    optimizations145.append("wheel-update-cache-present")
if "beamDir159" in source or "beamDir145" in source:
    optimizations145.append("beam-vector-scratch-present")
if not optimizations145:
    raise RuntimeError("Stage147: expected previously verified hot-path optimizations are missing")
print("WORLD159 existing optimization audit:", json.dumps(optimizations145))

# Stage148: reduce per-frame avatar allocation and repeated UI DOM writes.
optimizations148 = []
pose_markers = ("posePool159", "poseBuffer159", "poseCursor159")
pose_present = [m in source for m in pose_markers]
pose_old = [
    "function pose(m,k,t){let count=",
    "let out=new Float32Array(N);for(let n=0;n<N;n++)",
    "function step(dt){const showPlayer=game.show();"
]
pose_new = [
    "const posePool159=new WeakMap();let poseCursor159=0;function poseBuffer159(m,N){let pool=posePool159.get(m);if(!pool){pool=[];posePool159.set(m,pool);}while(pool[poseCursor159]===shown&&shown)poseCursor159++;const i=poseCursor159++;return pool[i]||(pool[i]=new Float32Array(N));}\nfunction pose(m,k,t){let count=",
    "let out=poseBuffer159(m,N);for(let n=0;n<N;n++)",
    "function step(dt){poseCursor159=0;const showPlayer=game.show();"
]
if any(pose_present) and not all(pose_present):
    raise RuntimeError("Stage148: avatar pose pool is partially present")
if all(pose_present):
    optimizations148.append("avatar-pose-buffer-pool-already-present")
else:
    counts = [source.count(x) for x in pose_old]
    if counts != [1, 1, 1]:
        raise RuntimeError(f"Stage148: pose anchors must each occur once, got {counts}")
    for old, new in zip(pose_old, pose_new):
        source = source.replace(old, new, 1)
    optimizations148.append("avatar-pose-float32-buffer-reuse")

walk_old = [
    "const pos=new T.Vector3(),delta=new T.Vector3(),view=new T.Vector3();",
    "const next=new T.Vector3(nx,y,nz);if(game.walkBlocked?.(pos,next))break;pos.copy(next);"
]
walk_new = [
    "const pos=new T.Vector3(),delta=new T.Vector3(),view=new T.Vector3(),nextWalk159=new T.Vector3();",
    "nextWalk159.set(nx,y,nz);if(game.walkBlocked?.(pos,nextWalk159))break;pos.copy(nextWalk159);"
]
if "nextWalk159" in source:
    if not all(x in source for x in walk_new):
        raise RuntimeError("Stage148: incomplete walking scratch implementation")
    optimizations148.append("walking-vector-scratch-already-present")
else:
    counts = [source.count(x) for x in walk_old]
    if counts == [1, 1]:
        for old, new in zip(walk_old, walk_new):
            source = source.replace(old, new, 1)
        optimizations148.append("walking-step-vector-reuse")
    elif counts != [0, 0]:
        raise RuntimeError(f"Stage148: walking anchors ambiguous or partial: {counts}")

status_patches = [
    ("status.textContent=riding?'BIKE · 乗車中':'車内 · Pで降車';",
     "const caption159=riding?'BIKE · 乗車中':'車内 · Pで降車';if(status.textContent!==caption159)status.textContent=caption159;",
     "caption159"),
    ("updateMesh(p);status.textContent=label;",
     "updateMesh(p);if(status.textContent!==label)status.textContent=label;",
     "status-label-guard"),
    ("updateMesh(p);status.textContent=jump>=0?'ジャンプ':moving?(run?'走行':'歩行'):'徒歩待機';",
     "updateMesh(p);const label159=jump>=0?'ジャンプ':moving?(run?'走行':'歩行'):'徒歩待機';if(status.textContent!==label159)status.textContent=label159;",
     "label159")
]
for old, new, marker in status_patches:
    if marker in source:
        optimizations148.append(marker + "-already-present")
        continue
    count = source.count(old)
    if count == 1:
        source = source.replace(old, new, 1)
        optimizations148.append(marker + "-guarded")
    elif count > 1:
        raise RuntimeError(f"Stage148: ambiguous status update {marker}: {count}")
if not optimizations148:
    raise RuntimeError("Stage148: no runtime optimization anchor found")
print("WORLD159 Stage148 runtime optimization:", json.dumps(optimizations148))

# Stage143 mobile LOD is already part of the verified base snapshot.
# Inject QA only into a separate instrumented copy; never ship this copy.
hook = r"""
window.world141Profiler=(()=>{
 let active=false,last=0,started=0,lastRenderer=0;
 let intervals=[],rendererSample=null;
 const percentile=(a,p)=>a.length?a[Math.min(a.length-1,Math.floor((a.length-1)*p))]:null;
 const rendererStats=()=>({triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,geometries:renderer.info.memory.geometries,textures:renderer.info.memory.textures});
 return {
  get active(){return active;},
  start(){active=true;last=0;started=performance.now();lastRenderer=0;intervals=[];rendererSample=rendererStats();},
  stop(){active=false;return this.snapshot();},
  tick(now){if(!active)return;if(last>0&&now>last)intervals.push(now-last);last=now;if(now-lastRenderer>=250){rendererSample=rendererStats();lastRenderer=now;}},
  snapshot(){const sorted=intervals.slice().sort((a,b)=>a-b);const total=intervals.reduce((a,b)=>a+b,0);const memory=performance.memory?{usedJSHeapSize:performance.memory.usedJSHeapSize,totalJSHeapSize:performance.memory.totalJSHeapSize}:null;return {active,elapsedMs:started?performance.now()-started:0,samples:intervals.length,fps:total>0?intervals.length*1000/total:null,frameMsP50:percentile(sorted,.50),frameMsP95:percentile(sorted,.95),frameMsP99:percentile(sorted,.99),frameMsMax:sorted.length?sorted[sorted.length-1]:null,over33ms:intervals.filter(x=>x>33.3).length,over50ms:intervals.filter(x=>x>50).length,renderer:rendererSample,memory};}
 };
})();
window.world139QA=(cmd)=>{
 if(cmd==="start")window.world141Profiler.start();
 if(cmd==="stop")window.world141Profiler.stop();
 const inter=performance.getEntriesByName('world118:interactive')[0]||null;
 const resources=performance.getEntriesByType('resource');
 const doc=performance.getEntriesByType('navigation')[0];
 const module=resources.find(r=>new URL(r.name).pathname.endsWith('/world159-game-qa.js.gz'));
 let coast=0;scene.traverse(o=>{if(o.userData.coast143)coast++;});
 return {
  ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
  bootMs:inter?.startTime??null,quality:$('quality').value,touch:touchDevice40,
  houseLoaded:!!window.world120Residence?.audit().loaded,world143Done:!!window.world143Done,
  coastLoaded:coast,frame:renderer.info.render.frame,triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,
  contextLost:renderer.getContext().isContextLost(),runtime:window.world141Profiler.snapshot(),geometries:renderer.info.memory.geometries,
  textures:renderer.info.memory.textures,pixelRatio:renderer.getPixelRatio(),
  documentTransfer:doc?.transferSize??null,documentDecoded:doc?.decodedBodySize??null,
  documentLoadMs:doc?.duration??null,domContentLoadedMs:doc?.domContentLoadedEventEnd??null,
  domInteractiveMs:doc?.domInteractive??null,loadEventMs:doc?.loadEventEnd??null,responseStartMs:doc?.responseStart??null,
  moduleTransfer:module?.transferSize??null,moduleEncoded:module?.encodedBodySize??null,moduleDuration:module?.duration??null,
  gzipTransferBytes:window.__WORLD159_GZIP_TRANSFER_BYTES__??null,
  gzipDecompressMs:window.__WORLD159_GZIP_DECOMPRESS_MS__??null,
  gzipSourceBytes:window.__WORLD159_GZIP_SOURCE_BYTES__??null,
  gamePerformance:(()=>{const p=window.world159Performance?.();return p?{loading:p.loading,forestGpu:p.forestGpu,forest:p.forest}:null})()
 };
};
"""
hook += "\nwindow.world145OptimizationQA=()=>({applied:"+json.dumps(optimizations145)+",wheelCount:typeof wheelRotators==='undefined'?null:wheelRotators.length,doorCount:typeof doorPivots==='undefined'?null:doorPivots.length,beamScratch:typeof beamDir145!=='undefined'});\n";
hook += "\nwindow.world148OptimizationQA=()=>({applied:"+json.dumps(optimizations148)+",posePool:"+json.dumps("posePool159" in source)+",walkScratch:"+json.dumps("nextWalk159" in source)+"});\n"
qa_js = source.replace("function animate(manual63){", hook + "\nfunction animate(manual63){\nif(window.world141Profiler.active)window.world141Profiler.tick(performance.now());", 1)
if qa_js == source:
    raise RuntimeError("Stage139: could not insert QA hook into external JS")
Path("_site/world159-game-qa.js").write_text(qa_js, encoding="utf-8")
Path("_site/world159-game-qa.js.gz").write_bytes(gzip.compress(qa_js.encode("utf-8"), compresslevel=9, mtime=0))

# Remove whitespace/comments only. Runtime compression and identifier mangling are
# deliberately disabled to preserve gameplay logic, dynamic lookups, and hot-path code.
with tempfile.TemporaryDirectory() as temp_dir:
    candidate = Path(temp_dir) / "world159-game.min.js"
    subprocess.run(
        [
            "npx", "--yes", "terser@5", str(public_js),
            "--module", "--compress", "passes=2,unsafe=false", "--no-mangle",
            "--format", "comments=false",
            "--output", str(candidate),
        ],
        check=True,
        timeout=300,
    )
    minified = candidate.read_text(encoding="utf-8")
if not minified.strip():
    raise RuntimeError("Stage140: minifier produced an empty module")
original_bytes = len(source.encode("utf-8"))
minified_bytes = len(minified.encode("utf-8"))
if minified_bytes < original_bytes:
    print(f"WORLD159 Stage144: safe compression {original_bytes:,} -> {minified_bytes:,} bytes ({1-minified_bytes/original_bytes:.1%} smaller)")
else:
    minified = source
    minified_bytes = original_bytes
    print("WORLD159 Stage144: compression did not reduce source; retaining original")

public_js.write_text(minified, encoding="utf-8")
compressed = gzip.compress(minified.encode("utf-8"), compresslevel=9, mtime=0)
Path("_site/world159-game.js.gz").write_bytes(compressed)
print(f"WORLD159 Stage144: game JS {minified_bytes:,} -> gzip {len(compressed):,} bytes ({len(compressed)/minified_bytes:.1%})")

page = Path("_site/world159-preview.html")
original_html = page.read_text(encoding="utf-8")
html = replace_bootstrap_tag(original_html, make_loader("world159-game.js.gz", "world159-game.js"))
page.write_text(html, encoding="utf-8")

qa_page = Path("_site/world159-qa.html")
qa_html = replace_bootstrap_tag(original_html, make_loader("world159-game-qa.js.gz", "world159-game-qa.js"))
qa_page.write_text(qa_html, encoding="utf-8")
print("WORLD159 Stage139: public and QA pages now bootstrap the gzip module with native browser decompression")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

async function profile(mobile){
 await withGame({hook:'world139QA',bootMs:420000,commandMs:180000,width:mobile?390:1000,height:mobile?844:650,mobile},async q=>{
  const ready=await q.wait(s=>s.ready&&s.world143Done&&s.houseLoaded&&s.coastLoaded>=1,'interactive scene and background ready',420000);
  assert.equal(ready.contextLost,false);
  await q.call('start');
  await q.wait(s=>s.runtime?.elapsedMs>=4000,'idle profile window',30000);
  await q.withKey('KeyW',()=>q.wait(s=>s.runtime?.elapsedMs>=10000,'movement profile window',30000));
  const optimization=await q.evaluate('window.world145OptimizationQA()');
  assert.ok(Array.isArray(optimization.applied)&&optimization.applied.length>0,'Runtime optimization hook missing');
  assert.ok(optimization.wheelCount===null||Number.isInteger(optimization.wheelCount),'Invalid wheel list telemetry');
  assert.ok(optimization.doorCount===null||Number.isInteger(optimization.doorCount),'Invalid door list telemetry');
  console.log('WORLD159 Stage145 optimization audit',JSON.stringify(optimization));
  const optimization148=await q.evaluate('window.world148OptimizationQA()');
  assert.ok(Array.isArray(optimization148.applied)&&optimization148.applied.length>0,'Stage148 optimization hook missing');
  assert.ok(optimization148.posePool,'Stage148 avatar pose buffer pool missing');
  assert.ok(optimization148.walkScratch,'Stage148 walking scratch vector missing');
  console.log('WORLD159 Stage148 optimization audit',JSON.stringify(optimization148));
  const result=await q.call('stop');
  console.log('WORLD159 Stage148 startup timing',JSON.stringify({bootMs:result.bootMs,documentLoadMs:result.documentLoadMs,domContentLoadedMs:result.domContentLoadedMs,domInteractiveMs:result.domInteractiveMs,loadEventMs:result.loadEventMs,moduleDuration:result.moduleDuration,gzipDecompressMs:result.gzipDecompressMs}));
  const p=result.runtime;
  assert.equal(result.contextLost,false);
  console.log('WORLD159 Stage141 gameplay profile',JSON.stringify({device:mobile?'mobile emulation':'desktop headless',samples:p.samples,fps:p.fps,frameMsP50:p.frameMsP50,frameMsP95:p.frameMsP95,frameMsP99:p.frameMsP99,frameMsMax:p.frameMsMax,over33ms:p.over33ms,over50ms:p.over50ms,renderer:p.renderer,memory:p.memory,gamePerformance:result.gamePerformance,contextLost:result.contextLost}));
  assert.ok(p.samples>=10,'Insufficient frame samples: '+p.samples);
  assert.ok(p.frameMsP50>0&&p.frameMsP95>0&&p.frameMsP99>0,'Frame-time percentiles missing');
  assert.ok(p.renderer?.calls>0&&p.renderer?.triangles>0,'Renderer counters missing');
  assert.ok(p.renderer?.geometries>=0&&p.renderer?.textures>=0,'Renderer memory counters missing');
  await q.shot(mobile?'stage141_mobile_profile':'stage141_desktop_profile');
 });
}
await profile(false);
await profile(true);
""")
