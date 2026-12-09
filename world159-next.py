BASE_RUN = 0
LABEL = "WORLD159 Stage140: module-aware semantics-preserving JS whitespace minification; gameplay runtime unchanged"
QA = "visual"

import gzip
import re
import subprocess
import tempfile
from pathlib import Path

from world159_batch import write_qa

def make_loader(gzip_name, fallback_name):
    return f"""<script type="module" id="world47Module">
/* WORLD159 Stage140: gzip bootstrap for minified production module. */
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
if not source.strip():
    raise RuntimeError("Stage139: game module is empty")
# Blob modules must not rely on a relative module graph or import.meta URL.
if re.search(r"(?m)^\s*import\s+(?!\()", source):
    raise RuntimeError("Stage139: static imports found; blob module loading would change their resolution")
if re.search(r"\bimport\s*\(", source) or "import.meta" in source:
    raise RuntimeError("Stage139: dynamic import or import.meta found; retain file URL semantics")

# Inject QA only into a separate instrumented copy; never ship this copy.
hook = r"""
window.world139QA=()=>{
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
  contextLost:renderer.getContext().isContextLost(),geometries:renderer.info.memory.geometries,
  textures:renderer.info.memory.textures,pixelRatio:renderer.getPixelRatio(),
  documentTransfer:doc?.transferSize??null,documentDecoded:doc?.decodedBodySize??null,
  moduleTransfer:module?.transferSize??null,moduleEncoded:module?.encodedBodySize??null,moduleDuration:module?.duration??null,
  gzipTransferBytes:window.__WORLD159_GZIP_TRANSFER_BYTES__??null,
  gzipDecompressMs:window.__WORLD159_GZIP_DECOMPRESS_MS__??null,
  gzipSourceBytes:window.__WORLD159_GZIP_SOURCE_BYTES__??null
 };
};
"""
qa_js = source.replace("function animate(manual63){", hook + "\nfunction animate(manual63){", 1)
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

async function checkStartup(mobile){
 await withGame({hook:'world139QA',bootMs:420000,commandMs:180000,width:mobile?390:1000,height:mobile?844:650,mobile},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,(mobile?'mobile':'desktop')+' first interactive frame',420000);
  assert.equal(ready.failed,false);
  assert.equal(ready.ready,true);
  assert.equal(ready.world143Done,true);
  assert.equal(ready.houseLoaded,true);
  assert.ok(ready.calls>0);
  assert.equal(ready.touch,mobile);
  assert.equal(ready.contextLost,false);
  assert.ok(ready.documentDecoded>0&&ready.documentDecoded<4000000,'HTML shell should stay under 4 MB: '+ready.documentDecoded);
  assert.ok(ready.gzipTransferBytes>0&&ready.gzipTransferBytes<16000000,'Compressed game module transfer should be under 16 MB: '+ready.gzipTransferBytes);
  assert.ok(ready.gzipSourceBytes>25000000,'Browser should reconstruct the complete game module: '+ready.gzipSourceBytes);
  assert.ok(ready.gzipDecompressMs>=0&&ready.gzipDecompressMs<15000,'Gzip decompression took too long: '+ready.gzipDecompressMs);
  assert.ok(ready.bootMs<55000,'First interactive frame regressed beyond 55 seconds: '+ready.bootMs);
  await q.shot(mobile?'stage139_mobile_interactive':'stage139_desktop_interactive');
  await q.frames(ready.frame,20,120000);
  const background=await q.wait(s=>s.ready&&s.coastLoaded>=1,'background scenery begins after interactive',180000);
  assert.equal(background.contextLost,false);
  assert.equal(background.ready,true,'Background streaming must not block or reset gameplay');
  await q.shot(mobile?'stage139_mobile_streaming':'stage139_desktop_streaming');
  console.log('WORLD159 Stage139 gzip QA',JSON.stringify({
   device:mobile?'mobile emulation':'desktop headless',
   bootMs:ready.bootMs,documentDecoded:ready.documentDecoded,
   gzipTransferBytes:ready.gzipTransferBytes,gzipSourceBytes:ready.gzipSourceBytes,
   gzipDecompressMs:ready.gzipDecompressMs,moduleDuration:ready.moduleDuration,
   backgroundCoastLoaded:background.coastLoaded,triangles:ready.triangles,calls:ready.calls,contextLost:background.contextLost
  }));
 });
}
await checkStartup(false);
await checkStartup(true);
""")
