from pathlib import Path
import gzip,re
BASE_RUN=48969894692
LABEL="WORLD159 Stage162 — parallel startup transfer and native binary decode"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
baseline=src=js.read_text()
baseline_html=html=page.read_text()
def once(s,old,new):
    assert s.count(old)==1,("anchor",old[:80],s.count(old))
    return s.replace(old,new,1)
# Preserve byte identity of the original embedded car model. Native decode
# removes the intermediate 11 MB string and per-byte JavaScript loop.
pattern=r'const P=atob\("([A-Za-z0-9+/=]{1000000,})"\),D=new Uint8Array\(P.length\);for\(let A=0;A<P.length;A\+\+\)D\[A\]=P.charCodeAt\(A\);Xz.parse\(D.buffer'
m=list(re.finditer(pattern,src))
assert len(m)==1
value=m[0].group(1)
src=src[:m[0].start()]+'const D=typeof Uint8Array.fromBase64==="function"?Uint8Array.fromBase64("'+value+'"):world162Decode("'+value+'");Xz.parse(D.buffer'+src[m[0].end():]
# Keep a single large literal even on old browsers (avoid copying it in source).
src=src.replace('const D=typeof Uint8Array.fromBase64==="function"?Uint8Array.fromBase64("'+value+'"):world162Decode("'+value+'");','const D=world162Decode("'+value+'");',1)
src='function world162Decode(value){if(typeof Uint8Array.fromBase64==="function"){window.world162NativeDecode=true;return Uint8Array.fromBase64(value)}const raw=atob(value),out=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)out[i]=raw.charCodeAt(i);return out}\n'+src
# The document contains 2.5 MB of HTML and scripts before the module tag.
# Start the compressed transfer immediately, then stream-decompress without
# creating redundant ArrayBuffer/Blob copies. The raw-JS fallback remains.
early="""<script>
(()=>{if(typeof DecompressionStream!=="function")return;
 const started=performance.now();
 window.world162GameSource=fetch(new URL("world159-game.js.gz",document.baseURI),{cache:"force-cache"}).then(async r=>{
 if(!r.ok||!r.body)throw Error("Compressed module HTTP "+r.status);
 const source=await new Response(r.body.pipeThrough(new DecompressionStream("gzip"))).text();
 window.world162TransferMs=performance.now()-started;return source;
 });
 window.world162GameSource.catch(()=>{});
})();
</script>"""
html=once(html,"<head>","<head>"+early)
start=html.index('    const response = await fetch(new URL(compressedAsset')
end=html.index('  } catch (error) {',start)
old=html[start:end]
assert 'window.__WORLD159_GZIP_SOURCE_BYTES__' in old
html=html[:start]+'''    gameSource = await window.world162GameSource;
    delete window.world162GameSource;
    if(typeof gameSource!=="string"||!gameSource.length)throw Error("Empty compressed module");
    window.__WORLD159_GZIP_SOURCE_BYTES__=new Blob([gameSource]).size;
'''+html[end:]
# Keep the original page fallback and all simulation / scene data unchanged.
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
page.write_text(html)
# Same instrumentation for both variants, on the same GitHub runner.
hook="""
window.world162QA=()=>({
 ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
 frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),
 camera:a.position.toArray(),house:window.world120Residence?.audit()?.loaded??false,
 bootMs:performance.getEntriesByName('world118:interactive')[0]?.startTime??null,
 marks:Object.fromEntries(performance.getEntriesByType('mark').filter(x=>/^world(118|145):/.test(x.name)).map(x=>[x.name,Math.round(x.startTime)])),
 native:window.world162NativeDecode??false,transfer:window.world162TransferMs??null
});
"""
def qa_build(code,doc,stem):
    out=code+"\n"+hook
    (site/(stem+".js")).write_text(out)
    (site/(stem+".js.gz")).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(stem+".html")).write_text(doc.replace("world159-game.js.gz",stem+".js.gz").replace("world159-game.js",stem+".js"))
qa_build(baseline,baseline_html,"world159-baseline")
qa_build(src,html,"world159-qa")
# Workflow expects world159-game-qa but removes world159-qa.html; clean up
# the extra files here before the unchanged-assets gate.
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const result={desktop:{baseline:[],candidate:[]},mobile:{baseline:[],candidate:[]}};
async function measure(mobile,variant,round){
 const device=mobile?'mobile':'desktop',candidate=variant==='candidate';
 await withGame({hook:'world162QA',page:candidate?'world159-qa.html':'world159-baseline.html',width:mobile?390:1000,height:mobile?844:650,mobile,output:'qa-results/'+device+'-'+variant+'-'+round,bootMs:120000},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,'actual playable boot',120000);
  assert.equal(ready.failed,false);assert.equal(ready.contextLost,false);assert.ok(ready.house);
  assert.ok(ready.bootMs>0);result[device][variant].push(ready.bootMs);
  console.log('WORLD159 Stage162 timing',JSON.stringify({device,variant,round,...ready}));
  const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
  if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
  const before=await q.call();await q.frames(before.frame,2,90000);
  if(candidate){
   const initial=await q.shot('01_playable');
   const moved=await q.withKey('KeyS',()=>q.wait(s=>s.camera&&Math.hypot(...s.camera.map((x,i)=>x-initial.camera[i]))>.15,'walking displacement',60000));
   assert.equal(moved.contextLost,false);assert.ok(moved.calls>0&&moved.triangles>0);await q.shot('02_walked');
  }
 });
}
try{
 for(const mobile of [false,true]){
  await measure(mobile,'baseline',1);
  await measure(mobile,'candidate',1);
  await measure(mobile,'candidate',2);
  await measure(mobile,'baseline',2);
 }
 const median=a=>[...a].sort((x,y)=>x-y).reduce((s,x)=>s+x,0)/a.length;
 const summary={};
 for(const [device,o] of Object.entries(result)){
   const baseline=median(o.baseline),candidate=median(o.candidate);
   summary[device]={baseline,candidate,improvement:100*(1-candidate/baseline),samples:o};
 }
 console.log('WORLD159 Stage162 paired result',JSON.stringify(summary));
 fs.writeFileSync('qa-results/paired-timings.json',JSON.stringify(summary,null,2));
 for(const [device,o] of Object.entries(summary))assert.ok(o.candidate<o.baseline*.99,device+' no measured improvement');
}finally{
 for(const f of ['world159-baseline.html','world159-baseline.js','world159-baseline.js.gz','world159-qa.js','world159-qa.js.gz'])fs.rmSync('_site/'+f,{force:true});
}
""")
print("Stage162 paired performance experiment prepared")
