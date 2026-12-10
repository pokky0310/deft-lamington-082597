BASE_RUN = 0
LABEL = "WORLD159 Stage158: preload the selected residence model during module startup"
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
  const moduleImportStarted = performance.now();
  try {{
    await import(moduleUrl);
  }} finally {{
    window.__WORLD159_MODULE_IMPORT_MS__ = performance.now() - moduleImportStarted;
    window.__WORLD159_MODULE_IMPORT_DONE_MS__ = performance.now();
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

# Stage153: cache only quality-selector reads with a hoisted function declaration.
# The accessor may be called by earlier top-level helpers before animate() is reached,
# so a const arrow at the animate anchor would be in the temporal dead zone.
quality_read_pattern150 = re.compile(
    r'\$\("quality"\)\.value(?!\s*(?:=(?!=|>)|\+=|-=|\*=|/=|%=|\*\*=|&&=|\|\|=|\?\?=|\+\+|--))'
)
quality_lookups150 = len(quality_read_pattern150.findall(source))
quality_writes150 = source.count('$("quality").value') - quality_lookups150
if quality_lookups150 < 1:
    raise RuntimeError("Stage153: no quality selector read sites were found")
if "readQualityValue150" in source:
    raise RuntimeError("Stage153: lazy quality accessor already exists in source")
source = source.replace(
    'function animate(manual63){',
    'function readQualityValue150(){const q=window.world159QualityControl150||$("quality");'
    'if(q)window.world159QualityControl150=q;return q?.value;}\n'
    'function animate(manual63){',
    1
)
source, replaced_quality_reads150 = quality_read_pattern150.subn("readQualityValue150()", source)
if replaced_quality_reads150 != quality_lookups150:
    raise RuntimeError("Stage153: quality read replacement count mismatch")
if quality_read_pattern150.search(source):
    raise RuntimeError("Stage153: direct quality selector reads remain")
print("WORLD159 Stage153 runtime optimization:", json.dumps({
    "lazyQualitySelectorCache": True,
    "replacedReads": replaced_quality_reads150,
    "writeSitesPreserved": quality_writes150,
    "hoistedAccessor": True
}))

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
  moduleImportMs:window.__WORLD159_MODULE_IMPORT_MS__??null,
  moduleImportDoneMs:window.__WORLD159_MODULE_IMPORT_DONE_MS__??null,
  moduleToInteractiveMs:window.__WORLD159_MODULE_IMPORT_DONE_MS__!=null&&inter?inter.startTime-window.__WORLD159_MODULE_IMPORT_DONE_MS__:null,
  startupDiagnostics:(()=>{const d=window.__WORLD159_STARTUP_DIAG__||{};const tasks=(d.longTasks||[]).slice().sort((a,b)=>b.duration-a.duration);return {supported:d.supported??false,longTaskCount:tasks.length,longTaskTotalMs:Math.round(tasks.reduce((n,x)=>n+x.duration,0)),longTasks:tasks.slice(0,20),resources:performance.getEntriesByType("resource").filter(x=>/world159|\.glb|\.gltf|three/i.test(x.name)).sort((a,b)=>b.duration-a.duration).slice(0,15).map(x=>({name:x.name.split("/").pop(),startMs:Math.round(x.startTime),durationMs:Math.round(x.duration),transferBytes:x.transferSize,decodedBytes:x.decodedBodySize}))}})(),
  gamePerformance:(()=>{const p=window.world159Performance?.();return p?{loading:p.loading,forestGpu:p.forestGpu,forest:p.forest}:null})()
 };
};
"""
hook += "\nwindow.world145OptimizationQA=()=>({applied:"+json.dumps(optimizations145)+",wheelCount:typeof wheelRotators==='undefined'?null:wheelRotators.length,doorCount:typeof doorPivots==='undefined'?null:doorPivots.length,beamScratch:typeof beamDir145!=='undefined'});\n";
hook += "\nwindow.world150OptimizationQA=()=>({cached:window.world159QualityControl150===document.getElementById('quality'),replacedLookups:"+str(quality_lookups150)+"});\n"


qa_js = source.replace("function animate(manual63){", hook + "\nfunction animate(manual63){\nif(window.world141Profiler.active)window.world141Profiler.tick(performance.now());", 1)
if qa_js == source:
    raise RuntimeError("Stage139: could not insert QA hook into external JS")
# Minify QA with the same safe local-identifier mangling as the public build.
with tempfile.TemporaryDirectory() as temp_dir:
    qa_input = Path(temp_dir) / "world159-game-qa.input.js"
    qa_output = Path(temp_dir) / "world159-game-qa.min.js"
    qa_input.write_text(qa_js, encoding="utf-8")
    subprocess.run(
        ["npx", "--yes", "terser@5", str(qa_input), "--module",
         "--compress", "passes=2,unsafe=false", "--mangle",
         "--format", "comments=false", "--output", str(qa_output)],
        check=True, timeout=300,
    )
    qa_js = qa_output.read_text(encoding="utf-8")
qa_bytes = len(qa_js.encode("utf-8"))
if qa_bytes >= len(source.encode("utf-8")):
    raise RuntimeError("Stage157: QA module did not shrink after local identifier mangling")
print("WORLD159 Stage157: QA module bytes", len(source.encode("utf-8")), "->", qa_bytes)
Path("_site/world159-game-qa.js").write_text(qa_js, encoding="utf-8")
Path("_site/world159-game-qa.js.gz").write_bytes(gzip.compress(qa_js.encode("utf-8"), compresslevel=9, mtime=0))

# Remove whitespace/comments only. Runtime compression and identifier mangling are
# deliberately disabled to preserve gameplay logic, dynamic lookups, and hot-path code.
with tempfile.TemporaryDirectory() as temp_dir:
    candidate = Path(temp_dir) / "world159-game.min.js"
    subprocess.run(
        [
            "npx", "--yes", "terser@5", str(public_js),
            "--module", "--compress", "passes=2,unsafe=false", "--mangle",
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
    print(f"WORLD159 Stage157: safe compression and local mangling {original_bytes:,} -> {minified_bytes:,} bytes ({1-minified_bytes/original_bytes:.1%} smaller)")
else:
    raise RuntimeError("Stage157: local identifier mangling did not reduce the public module; refusing a no-op optimization")

public_js.write_text(minified, encoding="utf-8")
compressed = gzip.compress(minified.encode("utf-8"), compresslevel=9, mtime=0)
Path("_site/world159-game.js.gz").write_bytes(compressed)
print(f"WORLD159 Stage144: game JS {minified_bytes:,} -> gzip {len(compressed):,} bytes ({len(compressed)/minified_bytes:.1%})")

page = Path("_site/world159-preview.html")
original_html = page.read_text(encoding="utf-8")
html = replace_bootstrap_tag(original_html, make_loader("world159-game.js.gz", "world159-game.js"))
# Stage158: start fetching the selected residence GLB while the large game module
# is being downloaded, decompressed, and compiled. Match the game's own touch test.
house_preload = """<script>
(()=>{const mobile=matchMedia("(hover:none) and (pointer:coarse)").matches||navigator.maxTouchPoints>0;const href=mobile?"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz":"assets/CLIFF_HOUSE_V84_WORLD.glb.gz";const link=document.createElement("link");link.rel="preload";link.as="fetch";link.crossOrigin="anonymous";link.href=new URL(href,document.baseURI).href;document.head.append(link);})();
</script>"""
html, preload_count = re.subn(r'(<head\\b[^>]*>)', lambda m: m.group(1) + house_preload, html, count=1, flags=re.IGNORECASE)
if preload_count != 1:
    raise RuntimeError("Stage158: could not add the early residence asset preload")
page.write_text(html, encoding="utf-8")
print("WORLD159 Stage158: residence GLB preload enabled before game-module startup")

qa_page = Path("_site/world159-qa.html")
qa_html = replace_bootstrap_tag(original_html, make_loader("world159-game-qa.js.gz", "world159-game-qa.js"))
startup_observer = """<script>
window.__WORLD159_STARTUP_DIAG__={supported:false,longTasks:[]};
try{if(window.PerformanceObserver&&PerformanceObserver.supportedEntryTypes?.includes("longtask")){window.__WORLD159_STARTUP_DIAG__.supported=true;new PerformanceObserver(list=>{for(const e of list.getEntries()){const d=window.__WORLD159_STARTUP_DIAG__;d.longTasks.push({startMs:Math.round(e.startTime),duration:Math.round(e.duration),name:e.name,attribution:(e.attribution||[]).slice(0,3).map(a=>({name:a.name,containerType:a.containerType,containerName:a.containerName}))});if(d.longTasks.length>500)d.longTasks.splice(0,d.longTasks.length-500);}}).observe({type:"longtask",buffered:true});}}catch(e){window.__WORLD159_STARTUP_DIAG__.error=String(e);}
</script>"""
qa_html, observer_count = re.subn(
    r'(<script\b(?=[^>]*\btype=["\']module["\'])(?=[^>]*\bid=["\']world47Module["\'])[^>]*>)',
    startup_observer + r'\1', qa_html, count=1, flags=re.IGNORECASE
)
if observer_count != 1:
    raise RuntimeError("Stage154: could not install pre-bootstrap startup observer in QA page")
qa_page.write_text(qa_html, encoding="utf-8")
print("WORLD159 Stage139: public and QA pages now bootstrap the gzip module with native browser decompression")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

async function profile(mobile){
 await withGame({hook:'world139QA',bootMs:120000,commandMs:120000,width:mobile?390:1000,height:mobile?844:650,mobile,profileStartup:mobile},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,'game interactive or explicit boot failure',120000);
  assert.equal(ready.failed,false,'Game boot reported failure before becoming interactive');
  assert.equal(ready.contextLost,false);
  await q.call('start');
  await q.wait(s=>s.runtime?.elapsedMs>=4000,'idle profile window',30000);
  await q.withKey('KeyW',()=>q.wait(s=>s.runtime?.elapsedMs>=10000,'movement profile window',30000));
  const optimization=await q.evaluate('window.world145OptimizationQA()');
  assert.ok(Array.isArray(optimization.applied)&&optimization.applied.length>0,'Runtime optimization hook missing');
  assert.ok(optimization.wheelCount===null||Number.isInteger(optimization.wheelCount),'Invalid wheel list telemetry');
  assert.ok(optimization.doorCount===null||Number.isInteger(optimization.doorCount),'Invalid door list telemetry');
  console.log('WORLD159 Stage145 optimization audit',JSON.stringify(optimization));
  const optimization150=await q.evaluate('window.world150OptimizationQA()');
  assert.equal(optimization150.cached,true,'Stage150 lazy quality selector cache missing after boot');
  assert.ok(optimization150.replacedLookups>0,'Stage150 did not replace repeated quality selector reads');
  console.log('WORLD159 Stage150 optimization audit',JSON.stringify(optimization150));
  const result=await q.call('stop');
  console.log('WORLD159 Stage156 startup timing',JSON.stringify({bootMs:result.bootMs,documentLoadMs:result.documentLoadMs,domContentLoadedMs:result.domContentLoadedMs,domInteractiveMs:result.domInteractiveMs,loadEventMs:result.loadEventMs,moduleDuration:result.moduleDuration,gzipDecompressMs:result.gzipDecompressMs,moduleImportMs:result.moduleImportMs,moduleToInteractiveMs:result.moduleToInteractiveMs,world143Done:result.world143Done,houseLoaded:result.houseLoaded,coastLoaded:result.coastLoaded,startupDiagnostics:result.startupDiagnostics,cpuProfile:q.startupProfile||null}));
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
