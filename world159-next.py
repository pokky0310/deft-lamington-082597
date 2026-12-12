from pathlib import Path
import re, gzip, base64, struct, hashlib
BASE_RUN=0
LABEL="WORLD159 Stage160 — parallel binary vehicle loading"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
src=js.read_text()
html=page.read_text()
assert "world159CompileStartup159" in src, "Require verified Stage159 baseline"
pattern=r'const P=atob\("([A-Za-z0-9+/=]{1000000,})"\),D=new Uint8Array\(P.length\);for\(let A=0;A<P.length;A\+\+\)D\[A\]=P.charCodeAt\(A\);Xz.parse\(D.buffer,"",function\(P\)\{'
matches=list(re.finditer(pattern,src))
assert len(matches)==1, ("car asset anchor",len(matches))
m=matches[0]
raw=base64.b64decode(m.group(1),validate=True)
assert raw[:4]==b"glTF" and struct.unpack_from("<I",raw,8)[0]==len(raw)
asset="assets/WORLD160_original_vehicle.glb.gz"
packed=gzip.compress(raw,compresslevel=6,mtime=0)
assert gzip.decompress(packed)==raw
assert not (site/asset).exists()
(site/asset).write_bytes(packed)
before=len(src.encode())
src=src[:m.start()]+'window.world160CarPromise.then(D=>Xz.parse(D,"",function(P){'+src[m.end():]
end='Kz()},Zz)}catch(A){Zz(A)}function qz('
assert src.count(end)==1
src=src.replace(end,'Kz()},Zz)).catch(Zz)}catch(A){Zz(A)}function qz(',1)
assert len(src.encode())<before*.60, "Expected large module reduction"
preload="""<script>
(()=>{const start=performance.now();const url=new URL("assets/WORLD160_original_vehicle.glb.gz",document.baseURI);window.world160CarPromise=fetch(url,{cache:"force-cache"}).then(async response=>{if(!response.ok)throw Error("Vehicle asset HTTP "+response.status);const packed=await response.arrayBuffer();const data=new Uint8Array(packed);const raw=data[0]===0x67&&data[1]===0x6c?packed:await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();const view=new DataView(raw);if(view.getUint32(0,true)!==0x46546c67||view.getUint32(8,true)!==raw.byteLength)throw Error("Invalid vehicle GLB");window.world160CarAsset={bytes:raw.byteLength,transferBytes:packed.byteLength,ms:performance.now()-start};return raw;});window.world160CarPromise.catch(()=>{});})();
</script>"""
html,n=re.subn(r'(<head\b[^>]*>)',lambda m:m.group(1)+preload,html,count=1,flags=re.I)
assert n==1
# Preserve the original vehicle GLB byte-for-byte, including geometry and textures.
print("Stage160 vehicle SHA256",hashlib.sha256(raw).hexdigest(),"module bytes",before,"->",len(src.encode()),"vehicle gzip bytes",len(packed))
js.write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
page.write_text(html)
# Separate QA modules use the same actual production code plus read-only counters.
hook="""
window.world159StartupQA=()=>({
 ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
 frame:RENDERER.info.render.frame,calls:RENDERER.info.render.calls,triangles:RENDERER.info.render.triangles,contextLost:RENDERER.getContext().isContextLost(),
 camera:CAMERA.position.toArray(),
 house:window.world120Residence?.audit()?.loaded??false,
 player:window.world120Residence?.parkingStatus159?.()?.player??null,
 bootMs:performance.getEntriesByName('world118:interactive')[0]?.startTime??null,
 marks:Object.fromEntries(performance.getEntriesByType('mark').filter(x=>/^world(118|145):/.test(x.name)).map(x=>[x.name,Math.round(x.startTime)])),
 compile:window.world159StartupCompile159??null,carAsset:window.world160CarAsset??null
});
""".replace("RENDERER","n").replace("CAMERA","a")
qa=src+"\n"+hook
(site/"world159-game-qa.js").write_text(qa)
(site/"world159-game-qa.js.gz").write_bytes(gzip.compress(qa.encode(),compresslevel=6,mtime=0))
# Substitute only module file references. No public diagnostic hook.
qa_html=html.replace("world159-game.js.gz","world159-game-qa.js.gz").replace("world159-game.js","world159-game-qa.js")
assert qa_html!=html
(site/"world159-qa.html").write_text(qa_html)
Path("qa.mjs").write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';
for(const mobile of [false,true]){
 const device=mobile?'mobile':'desktop';
 await withGame({hook:'world159StartupQA',width:mobile?390:1000,height:mobile?844:650,mobile,output:'qa-results/'+device,bootMs:120000},async q=>{
   const ready=await q.wait(s=>s.ready||s.failed,'real interactive startup',120000);
   assert.equal(ready.failed,false);assert.equal(ready.contextLost,false);assert.ok(ready.house);
   assert.ok(ready.carAsset?.bytes>1000000,'external car asset did not load');
   assert.ok(ready.marks['world118:woodland-ready']&&ready.marks['world145:residence-warmup-ready'],'Missing original startup gates');
   console.log('WORLD159 Stage160 startup',JSON.stringify({device,...ready}));
   const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
   if(play){if(mobile)await q.tap(...play);else await q.click(...play);}
   const before=await q.call();
   await q.frames(before.frame,2,90000);
   const initial=await q.shot('01_playable');
   const moved=await q.withKey('KeyS',()=>q.wait(s=>s.camera&&Math.hypot(...s.camera.map((x,i)=>x-initial.camera[i]))>.15,'actual walking camera displacement',60000));
   await q.shot('02_walked');
   assert.equal(moved.contextLost,false);
   assert.ok(moved.calls>0&&moved.triangles>0);
   const old=mobile?32976.8:36018.4;
   assert.ok(ready.bootMs<old*.85,'Startup regression versus Stage156: '+ready.bootMs);
 });
}
""")
print("Stage160 binary car asset separation installed")
