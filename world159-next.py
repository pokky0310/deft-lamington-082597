BASE_RUN = 0
LABEL = "WORLD159 Stage142: cache forest LOD visibility checks until camera nears a visibility boundary"
QA = "movement"

import gzip
import re
import subprocess
import tempfile
from pathlib import Path

from world159_batch import write_qa

def make_loader(gzip_name, fallback_name):
    return f"""<script type="module" id="world47Module">
/* WORLD159 Stage141: production runtime unchanged; profiling exists only in QA copy. */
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
# Stage142: avoid rechecking every forest chunk while the camera remains
# farther from every LOD visibility boundary than its own movement distance.
old_forest_visibility = """function updateResidenceForest145(position){
 for(const c of residenceForestChunks145){const d=c.bounds.distanceToPoint(position);c.mesh.visible=d<(c.mesh.visible?c.range+18:c.range);}
}"""
new_forest_visibility = """const forestCheck159={position:new THREE.Vector3(),margin:0,count:-1};
function updateResidenceForest145(position){
 const cache=forestCheck159;
 if(cache.count===residenceForestChunks145.length&&position.distanceToSquared(cache.position)<cache.margin*cache.margin)return;
 let margin=Infinity;
 for(const c of residenceForestChunks145){const d=c.bounds.distanceToPoint(position);c.mesh.visible=d<(c.mesh.visible?c.range+18:c.range);margin=Math.min(margin,Math.abs(d-(c.mesh.visible?c.range+18:c.range)));}
 cache.position.copy(position);cache.count=residenceForestChunks145.length;cache.margin=Math.max(0,margin-1e-6);
}"""
forest_anchor_count = source.count(old_forest_visibility)
if forest_anchor_count != 1:
    raise RuntimeError(f"Stage142: expected one forest visibility function, got {forest_anchor_count}")
source = source.replace(old_forest_visibility, new_forest_visibility, 1)
print("WORLD159 Stage142: installed camera-boundary cache for forest visibility checks")
if not source.strip():
    raise RuntimeError("Stage139: game module is empty")
# Blob modules must not rely on a relative module graph or import.meta URL.
if re.search(r"(?m)^\s*import\s+(?!\()", source):
    raise RuntimeError("Stage139: static imports found; blob module loading would change their resolution")
if re.search(r"\bimport\s*\(", source) or "import.meta" in source:
    raise RuntimeError("Stage139: dynamic import or import.meta found; retain file URL semantics")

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
  moduleTransfer:module?.transferSize??null,moduleEncoded:module?.encodedBodySize??null,moduleDuration:module?.duration??null,
  gzipTransferBytes:window.__WORLD159_GZIP_TRANSFER_BYTES__??null,
  gzipDecompressMs:window.__WORLD159_GZIP_DECOMPRESS_MS__??null,
  gzipSourceBytes:window.__WORLD159_GZIP_SOURCE_BYTES__??null
 };
};
"""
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
            "--module", "--no-compress", "--no-mangle",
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
    print(f"WORLD159 Stage140: whitespace-only minification {original_bytes:,} -> {minified_bytes:,} bytes ({1-minified_bytes/original_bytes:.1%} smaller)")
else:
    minified = source
    minified_bytes = original_bytes
    print("WORLD159 Stage140: minification did not reduce source; retaining original")

public_js.write_text(minified, encoding="utf-8")
compressed = gzip.compress(minified.encode("utf-8"), compresslevel=9, mtime=0)
Path("_site/world159-game.js.gz").write_bytes(compressed)
print(f"WORLD159 Stage140: game JS {minified_bytes:,} -> gzip {len(compressed):,} bytes ({len(compressed)/minified_bytes:.1%})")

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
  const result=await q.call('stop');
  const p=result.runtime;
  assert.equal(result.contextLost,false);
  console.log('WORLD159 Stage141 gameplay profile',JSON.stringify({device:mobile?'mobile emulation':'desktop headless',samples:p.samples,fps:p.fps,frameMsP50:p.frameMsP50,frameMsP95:p.frameMsP95,frameMsP99:p.frameMsP99,frameMsMax:p.frameMsMax,over33ms:p.over33ms,over50ms:p.over50ms,renderer:p.renderer,memory:p.memory,contextLost:result.contextLost}));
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
