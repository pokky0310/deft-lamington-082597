BASE_RUN = 0
LABEL = "WORLD159 Stage138: external game module for smaller HTML and independent browser caching"
QA = "visual"

import re
from pathlib import Path

from world159_batch import qa_page, write_qa

qa_page('function animate(manual63){', r"""
window.world138QA=()=>{
 const inter=performance.getEntriesByName('world118:interactive')[0]||null;
 const before=performance.getEntriesByType('resource').filter(r=>inter&&r.startTime<=inter.startTime);
 const bytes=a=>a.reduce((n,r)=>n+(r.transferSize||r.encodedBodySize||0),0);
 const glb=before.filter(r=>/\\.glb\\.gz(?:$|\\?)/i.test(r.name));
 const human=before.filter(r=>/human_(male|female)\\.json\\.gz(?:$|\\?)/i.test(r.name));
 const oldHuman=before.filter(r=>/human_0[1-5]\\.js(?:$|\\?)/i.test(r.name));
 const doc=performance.getEntriesByType('navigation')[0];
 const module=performance.getEntriesByType('resource').find(r=>/world159-game-qa\\.js(?:$|\\?)/i.test(r.name));
 let coast=0;scene.traverse(o=>{if(o.userData.coast143)coast++;});
 const perf=window.world159Performance?.();
 return {
  ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
  bootMs:inter?.startTime??null,quality:$('quality').value,touch:touchDevice40,
  houseLoaded:!!window.world120Residence?.audit().loaded,world143Done:!!window.world143Done,
  bootGlbRequests:glb.length,bootGlbBytes:bytes(glb),
  bootHumanRequests:human.length,bootHumanBytes:bytes(human),oldHumanChunks:oldHuman.length,
  coastLoaded:coast,frame:renderer.info.render.frame,triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,
  contextLost:renderer.getContext().isContextLost(),geometries:renderer.info.memory.geometries,
  textures:renderer.info.memory.textures,pixelRatio:renderer.getPixelRatio(),
  fps:perf?.last?.fps??null,assetManager:window.WORLD159_ASSETS?.stats(),
  documentTransfer:doc?.transferSize??null,documentEncoded:doc?.encodedBodySize??null,documentDecoded:doc?.decodedBodySize??null,
  moduleTransfer:module?.transferSize??null,moduleEncoded:module?.encodedBodySize??null,moduleDecoded:module?.decodedBodySize??null,
  moduleDuration:module?.duration??null
 };
};
""")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

async function checkStartup(mobile){
 await withGame({hook:'world138QA',bootMs:420000,commandMs:180000,width:mobile?390:1000,height:mobile?844:650,mobile},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,(mobile?'mobile':'desktop')+' first interactive frame',420000);
  assert.equal(ready.failed,false);
  assert.equal(ready.ready,true);
  assert.equal(ready.world143Done,true);
  assert.equal(ready.houseLoaded,true);
  assert.ok(ready.calls>0);
  assert.equal(ready.touch,mobile);
  assert.ok(ready.bootHumanRequests<=1,'At most the selected gender pack may load before play: '+ready.bootHumanRequests);
  assert.equal(ready.oldHumanChunks,0,'Legacy five-part human pack must not load at startup');
  assert.ok(ready.bootGlbRequests>=1&&ready.bootGlbRequests<=2,'Only core GLBs should load before play: '+ready.bootGlbRequests);
  assert.ok(ready.bootGlbBytes<35000000,'Compressed core GLB transfer too large: '+ready.bootGlbBytes);
  assert.ok(ready.bootHumanBytes<33000000,'Selected human pack transfer too large: '+ready.bootHumanBytes);
  assert.ok(ready.bootGlbBytes+ready.bootHumanBytes<65000000,'Combined startup asset transfer too large');
  assert.equal(ready.contextLost,false);
  await q.shot(mobile?'stage138_mobile_interactive':'stage138_desktop_interactive');
  await q.frames(ready.frame,20,120000);
  const background=await q.wait(s=>s.ready&&s.coastLoaded>=1,'background scenery begins after interactive',180000);
  assert.equal(background.contextLost,false);
  assert.equal(background.ready,true,'Background streaming must not block or reset gameplay');
  assert.ok(background.documentDecoded<2000000,'HTML should now contain only the shell, not the game module: '+background.documentDecoded);
  assert.ok(background.moduleDecoded>1000000,'External game module should be present and substantial');
  await q.shot(mobile?'stage138_mobile_streaming':'stage138_desktop_streaming');
  console.log('WORLD159 Stage138 module split QA',JSON.stringify({
   device:mobile?'mobile emulation':'desktop headless',
   bootMs:ready.bootMs,documentTransfer:ready.documentTransfer,documentEncoded:ready.documentEncoded,documentDecoded:ready.documentDecoded,
   moduleTransfer:ready.moduleTransfer,moduleEncoded:ready.moduleEncoded,moduleDecoded:ready.moduleDecoded,moduleDuration:ready.moduleDuration,
   bootGlbBytes:ready.bootGlbBytes,bootHumanBytes:ready.bootHumanBytes,oldHumanChunks:ready.oldHumanChunks,
   backgroundCoastLoaded:background.coastLoaded,triangles:ready.triangles,calls:ready.calls,contextLost:background.contextLost
  }));
 });
}
await checkStartup(false);
await checkStartup(true);
""")

def externalize_module(html_path, js_name):
    html_path = Path(html_path)
    source = html_path.read_text(encoding="utf-8")
    pattern = re.compile(r'<script type="module" id="world47Module">(.*?)</script>', re.S)
    match = pattern.search(source)
    if not match:
        raise RuntimeError(f"Stage138: inline game module missing in {html_path}")
    module = match.group(1)
    if not module.strip():
        raise RuntimeError(f"Stage138: empty game module in {html_path}")
    (Path("_site") / js_name).write_text(module, encoding="utf-8")
    replacement = f'<script type="module" id="world47Module" src="{js_name}"></script>'
    html_path.write_text(source[:match.start()] + replacement + source[match.end():], encoding="utf-8")
    print(f"WORLD159 Stage138: externalized {len(module.encode('utf-8')):,} module bytes -> {js_name}")

# The QA hook was inserted into the temporary HTML above; keep that instrumented
# module separate from the public module so no QA code ships to players.
externalize_module("_site/world159-preview.html", "world159-game.js")
externalize_module("_site/world159-qa.html", "world159-game-qa.js")
