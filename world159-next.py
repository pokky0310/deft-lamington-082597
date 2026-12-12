from pathlib import Path
import re, gzip, json
BASE_RUN=48523818137
LABEL="WORLD159 Stage159 — focused first-view shader preparation"
QA="movement"
site=Path("_site")
js=site/"world159-game.js"
page=site/"world159-preview.html"
src=js.read_text()
html=page.read_text()
# Identify the real minified boot compile call, not historical unmangled names.
mark='world118:city-lod-ready'
at=src.index(mark)
region=src[at:at+1800]
print("Stage159 boot source",region[:1000])
match=re.search(r'([\w$]+)\.compileAsync\?(\1)\.compileAsync\(([\w$]+),([\w$]+)\):Promise\.resolve\(\1\.compile\(\3,\4\)\)',region)
assert match, 'Unexpected boot compiler expression; original retained'
r,s,c=match.group(1,3,4)
assert src.count(match.group(0))==1
# The Three renderer compiles EVERY material even invisible/distant meshes.
# Supply an iterable facade, with the real world as targetScene so lights and
# material parameters remain unchanged. No scene mutation or geometry removal.
# The unmodified renderer still renders and checks the actual first frame.
helper="""
function world159CompileStartup159(renderer,scene,camera){
 const started=performance.now();
 camera.updateMatrixWorld(true);
 const projection=camera.projectionMatrix.clone().multiply(camera.matrixWorldInverse).elements;
 const planes=[];
 for(const i of [0,1,2])for(const sign of [-1,1]){
   const a=projection[3]+sign*projection[i],b=projection[7]+sign*projection[i+4],c=projection[11]+sign*projection[i+8],d=projection[15]+sign*projection[i+12],n=Math.hypot(a,b,c);
   if(n>0)planes.push([a/n,b/n,c/n,d/n]);
 }
 const list=[];let visible=0,rejected=0;
 scene.traverseVisible(o=>{
   if(!o.material||!o.layers.test(camera.layers))return;
   visible++;
   // Conservative test: no computed bounds needed; unknown or non-cullable
   // objects are included. Use object bounds for instanced/skinned meshes.
   const sphere='boundingSphere' in o?o.boundingSphere:o.geometry?.boundingSphere;
   if(o.frustumCulled!==false&&sphere&&o.matrixWorld&&Number.isFinite(sphere.radius)){
     const e=o.matrixWorld.elements,p=sphere.center;
     const x=e[0]*p.x+e[4]*p.y+e[8]*p.z+e[12],y=e[1]*p.x+e[5]*p.y+e[9]*p.z+e[13],z=e[2]*p.x+e[6]*p.y+e[10]*p.z+e[14];
     const radius=sphere.radius*Math.max(Math.hypot(e[0],e[1],e[2]),Math.hypot(e[4],e[5],e[6]),Math.hypot(e[8],e[9],e[10]));
     if(planes.some(([a,b,c,d])=>a*x+b*y+c*z+d < -radius)){rejected++;return;}
   }
   list.push(o);
 });
 const subset={traverse(cb){for(const o of list)cb(o)},traverseVisible(){}};
 // The targetScene parameter keeps the exact world lighting/environment.
 window.world159StartupCompile159={visible,rejected,prepared:list.length,selectionMs:performance.now()-started};
 return Promise.resolve(renderer.compileAsync?renderer.compileAsync(subset,camera,scene):renderer.compile(subset,camera,scene)).then(()=>{window.world159StartupCompile159.totalMs=performance.now()-started;});
}
"""
src=src.replace(match.group(0),f"world159CompileStartup159({r},{s},{c})",1)
src=helper+src
# Keep the existing safety and startup phase markers.
for k in ['world118:interactive','world118:woodland-ready','world118:shaders-ready','world145:residence-warmup-ready']:
 assert k in src,k
# Start the mobile house transfer early on touch devices, where the selected
# asset is unambiguous. Same URL and credentials as the existing loader.
preload="""<script>
(()=>{if(matchMedia("(hover:none) and (pointer:coarse)").matches||navigator.maxTouchPoints>0){const l=document.createElement("link");l.rel="preload";l.as="fetch";l.crossOrigin="anonymous";l.href=new URL("assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz",document.baseURI).href;document.head.append(l);}})();
</script>"""
assert (site/"assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz").is_file()
html,n=re.subn(r'(<head\b[^>]*>)',lambda m:m.group(1)+preload,html,count=1,flags=re.I)
assert n==1
# Only modify expected public assets. HTML marker describes this release.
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
 compile:window.world159StartupCompile159??null
});
""".replace("RENDERER",r).replace("CAMERA",c)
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
   assert.ok(ready.compile?.prepared>0&&ready.compile.rejected>0,'shader work was not reduced');
   assert.ok(ready.marks['world118:woodland-ready']&&ready.marks['world145:residence-warmup-ready'],'Missing original startup gates');
   console.log('WORLD159 Stage159 startup',JSON.stringify({device,...ready}));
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
   assert.ok(ready.bootMs<old*.85,'Less than 15% startup improvement: '+ready.bootMs);
 });
}
""")
print("Stage159 focused compiler and touch asset preload installed")
