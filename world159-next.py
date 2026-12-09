BASE_RUN = 0
LABEL = "WORLD159 Stage138: external game module for smaller HTML and independent browser caching"
QA = "visual"

import base64
import gzip
import json
import re
from pathlib import Path

from world159_batch import patch_many, qa_page, write_qa


ASSET_MANAGER_JS = r"""(() => {
  const queue = [], cache = new Map();
  const state = { active: 0, peak: 0, limit: 2, loaded: 0, failed: 0, queued: 0, compressedBytes: 0, decodedBytes: 0, assets: [] };
  let sequence = 0;
  function configure(options = {}) {
    if (Number.isInteger(options.limit) && options.limit > 0) state.limit = options.limit;
    pump();
  }
  async function fetchAndParse(job) {
    const started = performance.now();
    try {
      const response = await fetch(job.url + '.gz', { cache: 'force-cache' });
      if (response.ok && 'DecompressionStream' in window) {
        const packed = await response.arrayBuffer();
        const magic = packed.byteLength >= 4 ? new TextDecoder().decode(new Uint8Array(packed, 0, 4)) : '';
        const unpacked = magic === 'glTF'
          ? packed
          : await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
        const base = new URL('.', new URL(job.url, location.href)).href;
        const gltf = await job.loaderFactory().parseAsync(unpacked, base);
        state.loaded++;
        state.compressedBytes += packed.byteLength;
        state.decodedBytes += unpacked.byteLength;
        state.assets.push({ url: job.url, compressedBytes: packed.byteLength, decodedBytes: unpacked.byteLength, ms: Math.round(performance.now() - started), compressed: true });
        if (state.assets.length > 40) state.assets.shift();
        return gltf;
      }
    } catch (error) {
      console.warn('WORLD159 compressed GLB fallback:', job.url, error);
    }
    const gltf = await job.loaderFactory().loadAsync(job.url);
    state.loaded++;
    state.assets.push({ url: job.url, ms: Math.round(performance.now() - started), compressed: false });
    if (state.assets.length > 40) state.assets.shift();
    return gltf;
  }
  function pump() {
    queue.sort((a, b) => b.priority - a.priority || a.sequence - b.sequence);
    while (state.active < state.limit && queue.length) {
      const job = queue.shift();
      state.queued = queue.length;
      state.active++;
      state.peak = Math.max(state.peak, state.active);
      Promise.resolve().then(() => fetchAndParse(job)).then(job.resolve, error => {
        state.failed++;
        job.reject(error);
      }).finally(() => {
        state.active--;
        state.queued = queue.length;
        pump();
      });
    }
  }
  function load(url, loaderFactory, priority = 0) {
    if (cache.has(url)) return cache.get(url);
    let resolve, reject;
    const promise = new Promise((yes, no) => { resolve = yes; reject = no; });
    cache.set(url, promise);
    queue.push({ url, loaderFactory, priority: Number(priority) || 0, sequence: sequence++, resolve, reject });
    state.queued = queue.length;
    pump();
    promise.catch(() => cache.delete(url));
    return promise;
  }
  function stats() {
    return { ...state, assets: state.assets.slice(), queued: queue.length };
  }
  window.WORLD159_ASSETS = { configure, load, stats };
})();
"""


def generate_runtime_assets():
    site = Path("_site")
    assets = site / "assets"
    glbs = sorted(assets.glob("*.glb"))
    if not glbs:
        raise RuntimeError("No GLB assets found in the verified Pages snapshot")
    total_source = total_packed = 0
    for source in glbs:
        packed_path = Path(str(source) + ".gz")
        raw = source.read_bytes()
        packed = gzip.compress(raw, compresslevel=6, mtime=0)
        packed_path.write_bytes(packed)
        total_source += len(raw)
        total_packed += len(packed)
    print(f"WORLD159 Stage137: gzip {len(glbs)} GLBs, {total_source} -> {total_packed} bytes")

    chunks = []
    for index in range(1, 6):
        source = site / f"human_{index:02d}.js"
        match = re.search(r'WORLD119_HUMAN_CHUNK="([^"]+)"', source.read_text(encoding="utf-8"))
        if not match:
            raise RuntimeError(f"Invalid human data chunk: {source.name}")
        chunks.append(match.group(1))
    decoded = gzip.decompress(base64.b64decode("".join(chunks)))
    people = json.loads(decoded)
    if set(people) != {"MALE", "FEMALE"}:
        raise RuntimeError(f"Unexpected human data keys: {sorted(people)}")
    for gender in ("MALE", "FEMALE"):
        compact = json.dumps(people[gender], separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        packed = gzip.compress(compact, compresslevel=6, mtime=0)
        (site / f"human_{gender.lower()}.json.gz").write_bytes(packed)
        print(f"WORLD159 Stage137: {gender} human pack {len(compact)} -> {len(packed)} bytes")

    (site / "world159-assets.js").write_text(ASSET_MANAGER_JS, encoding="utf-8")


generate_runtime_assets()


from world159_batch import patch_many, qa_page, write_qa

patch_many([
    (
        '<script type="module" id="world47Module">',
        '<script src="world159-assets.js"></script>\n<script type="module" id="world47Module">'
    ),
    (
        """const perf159={forest:[],loading:{active:0,peak:0,limit:touchDevice40?1:4},last:null};
const assetQueue159=[];
function pumpAssets159(){
 while(perf159.loading.active<perf159.loading.limit&&assetQueue159.length){
  const job=assetQueue159.shift();perf159.loading.active++;perf159.loading.peak=Math.max(perf159.loading.peak,perf159.loading.active);
  Promise.resolve().then(()=>new GLTFLoader().loadAsync(job.url)).then(job.resolve,job.reject).finally(()=>{perf159.loading.active--;pumpAssets159();});
 }
}
function loadAsset159(url){return new Promise((resolve,reject)=>{assetQueue159.push({url,resolve,reject});pumpAssets159();});}""",
        """const perf159={forest:[],last:null};
window.WORLD159_ASSETS.configure({limit:touchDevice40?2:3});
function loadAsset159(url,priority=0){return window.WORLD159_ASSETS.load(url,()=>new GLTFLoader(),priority);}"""
    ),
    (
        "window.world159Performance=()=>JSON.parse(JSON.stringify(perf159));",
        "window.world159Performance=()=>JSON.parse(JSON.stringify({...perf159,loading:window.WORLD159_ASSETS.stats()}));"
    ),
    (
        "let data=null,loading=null,mesh=null,person='MALE'",
        "let data={},loadings=new Map(),mesh=null,person='MALE'"
    ),
    (
        """async function load(){if(data)return data;if(loading)return loading;loading=(async()=>{status.textContent='人物データ読み込み中';if(!window.WORLD119_HUMAN_PACKED){const chunks=[];for(let i=1;i<=5;i++){const name='human_'+String(i).padStart(2,'0')+'.js';await new Promise((resolve,reject)=>{let s=document.createElement('script');s.src=name;s.onload=()=>{s.remove();resolve()};s.onerror=()=>{s.remove();reject(Error('Missing file: '+name))};document.head.append(s)});if(typeof window.WORLD119_HUMAN_CHUNK!=='string')throw Error('Invalid file: '+name);chunks.push(window.WORLD119_HUMAN_CHUNK);delete window.WORLD119_HUMAN_CHUNK;window.boot47?.progress('human',i,6,'人物データ '+i+'/5');}window.WORLD119_HUMAN_PACKED=chunks.join('');}const packed=decode(window.WORLD119_HUMAN_PACKED);const raw=await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).text();let d=JSON.parse(raw);for(const m of Object.values(d)){for(const k in m.frames)m.frames[k]=new Float32Array(decode(m.frames[k]).buffer);m.uv=new Float32Array(decode(m.uv).buffer)}data=d;delete window.WORLD119_HUMAN_PACKED;return d;})();try{return await loading}catch(e){loading=null;status.textContent='人物読み込み失敗: '+e.message;throw e}}""",
        """async function load(n=gender.value){
  if(data[n])return data[n];
  if(loadings.has(n))return loadings.get(n);
  const task=(async()=>{
    status.textContent='人物データ読み込み中';
    let m;
    try{
      const response=await fetch('human_'+String(n).toLowerCase()+'.json.gz',{cache:'force-cache'});
      if(!response.ok)throw Error('人物データが見つかりません: '+n);
      const packed=await response.arrayBuffer();
      const raw=packed.byteLength&&new Uint8Array(packed)[0]===123?new TextDecoder().decode(packed):await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).text();
      m=JSON.parse(raw);
    }catch(error){
      if(!('DecompressionStream' in window))throw error;
      throw error;
    }
    for(const k in m.frames)m.frames[k]=new Float32Array(decode(m.frames[k]).buffer);
    m.uv=new Float32Array(decode(m.uv).buffer);
    data[n]=m;
    return m;
  })();
  loadings.set(n,task);
  try{return await task;}catch(e){status.textContent='人物読み込み失敗: '+e.message;throw e;}
  finally{loadings.delete(n);}
}"""
    ),
    (
        "async function select(n){let token=++gen;try{await load();const m=data[n]",
        "async function select(n){let token=++gen;try{await load(n);const m=data[n]"
    ),
    (
        "$('quality').onchange=()=>{try{localStorage.setItem(qualityKey38,$('quality').value);}catch{}setQuality();if(!['low','mobile'].includes($('quality').value))ensureCoastalDetail141a159().catch(()=>{});nextP2?.snapshot();};",
        "$('quality').onchange=()=>{try{localStorage.setItem(qualityKey38,$('quality').value);}catch{}setQuality();if(!['low','mobile'].includes($('quality').value)){if(ready)ensureCoastalDetail141a159().catch(()=>{});else coastalDetail141aState159='deferred';}nextP2?.snapshot();};"
    ),
    (
        """loadAsset159('assets/coastal_shallows134.glb').then(g=>{g.scene.userData.coast143=true;g.scene.traverse(o=>{if(o.isMesh){o.material.transparent=true;o.material.depthWrite=false;o.material.side=THREE.DoubleSide;}});scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159('assets/coastal_deck135.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD135 overlook terrace';scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159((touchDevice40||$('quality').value==='low')?'assets/coastal_understory141_mobile51.glb':'assets/coastal_understory141.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD136 shrub transition';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159((touchDevice40||$('quality').value==='low')?'assets/forest_ferns140_mobile52.glb':'assets/forest_ferns140.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD140 fern floor';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/forest_floor138_mobile52.glb':'assets/forest_floor138.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD138 forest floor';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159((touchDevice40||$('quality').value==='low')?'assets/coastal_woodland142_mobile49.glb':'assets/coastal_woodland142.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD136 layered coastal woodland';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159('assets/coastal_detail141b.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD134 coastal groves and paving';scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 loadAsset159('assets/coastal_detail133.glb').then(g=>{g.scene.userData.coast143=true;g.scene.name='WORLD133 coastal grasses and shoreline foam';scene.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);
 if(['low','mobile'].includes($('quality').value)){coastalDetail141aState159='skipped';countCoastalDetail141a159();}else{ensureCoastalDetail141a159().catch(()=>{});}
 """,
        """let coastStreaming159=null;
function attachCoastAsset159(spec){
 return loadAsset159(spec.url,spec.priority||0).then(async g=>{
  const o=g.scene;o.userData.coast143=true;o.name=spec.name;
  if(spec.transparent)o.traverse(m=>{if(m.isMesh){m.material.transparent=true;m.material.depthWrite=false;m.material.side=THREE.DoubleSide;}});
  else if(spec.doubleSide)o.traverse(m=>{if(m.isMesh)m.material.side=THREE.DoubleSide;});
  scene.add(o);
  if(window.world143Done)await moveCoast143(o);
  if(spec.range)await partitionForest145(o,spec.range);
  updateResidenceForest145(camera.position);residenceAssetReady145();
  return o;
 }).catch(e=>{residenceAssetFailed145(e);return null;});
}
function startCoastalStreaming159(){
 if(coastStreaming159)return coastStreaming159;
 const mobile=touchDevice40||['low','mobile'].includes($('quality').value);
 const small=touchDevice40?60:80,large=touchDevice40?100:125;
 const specs=[
  {url:'assets/coastal_shallows134.glb',name:'WORLD134 coastal shallows',priority:30,transparent:true},
  {url:'assets/coastal_deck135.glb',name:'WORLD135 overlook terrace',priority:25},
  {url:mobile?'assets/coastal_woodland142_mobile49.glb':'assets/coastal_woodland142.glb',name:'WORLD136 layered coastal woodland',priority:20,doubleSide:true,range:large},
  {url:mobile?'assets/coastal_understory141_mobile51.glb':'assets/coastal_understory141.glb',name:'WORLD136 shrub transition',priority:15,doubleSide:true,range:small},
  {url:mobile?'assets/forest_ferns140_mobile52.glb':'assets/forest_ferns140.glb',name:'WORLD140 fern floor',priority:12,doubleSide:true,range:small},
  {url:mobile?'assets/forest_floor138_mobile52.glb':'assets/forest_floor138.glb',name:'WORLD138 forest floor',priority:10,doubleSide:true,range:small},
  {url:'assets/coastal_detail141b.glb',name:'WORLD134 coastal groves and paving',priority:5,range:large},
  {url:'assets/coastal_detail133.glb',name:'WORLD133 coastal grasses and shoreline foam',priority:0}
 ];
 const tasks=specs.map(attachCoastAsset159);
 if(mobile){if(coastalDetail141aState159!=='skipped'){coastalDetail141aState159='skipped';countCoastalDetail141a159();}}
 else tasks.push(ensureCoastalDetail141a159().catch(e=>{console.error('WORLD159 coastal detail deferred load failed',e);return null;}));
 coastStreaming159=Promise.allSettled(tasks);
 return coastStreaming159;
}
 """
    ),
    (
        "function residenceAssetReady145(){residenceAssetCount145++;window.boot47.progress('estateAssets',residenceAssetCount145,residenceAssetTotal145,'自宅・森林の外部モデル '+residenceAssetCount145+'/'+residenceAssetTotal145);}",
        "function residenceAssetReady145(){residenceAssetCount145++;if(!window.boot47?.state?.done)window.boot47.progress('estateAssets',residenceAssetCount145,residenceAssetTotal145,'周辺・住宅の追加モデル '+residenceAssetCount145+'/'+residenceAssetTotal145);}"
    ),
    (
        "function residenceAssetFailed145(error){residenceAssetError145=error;window.boot47.fail('自宅・森林モデルの読み込み失敗：'+String(error));}",
        "function residenceAssetFailed145(error){residenceAssetError145=error;if(!window.boot47?.state?.done)window.boot47.fail('自宅・森林モデルの読み込み失敗：'+String(error));else console.error('WORLD159 background asset failed',error);}"
    ),
    (
        "if(residenceAssetError145)throw residenceAssetError145;",
        "if(residenceAssetError145&&!window.boot47.state.done)throw residenceAssetError145;"
    ),
    (
        "&&window.world143Done&&residenceAssetCount145===residenceAssetTotal145&&humanPreload145",
        "&&window.world143Done&&humanPreload145"
    ),
    (
        "const coast143Timer=setInterval(()=>{if(report47.status!=='ready'||!window.world120Residence.audit().loaded||residenceAssetCount145!==residenceAssetTotal145)return;let n=0;scene.traverse(o=>{if(o.userData.coast143)n++;});if(n<(['low','mobile'].includes($('quality').value)?8:9))return;clearInterval(coast143Timer);",
        "const coast143Timer=setInterval(()=>{if(report47.status!=='ready'||!window.world120Residence.audit().loaded)return;clearInterval(coast143Timer);"
    ),
    (
        "if(touchDevice40)await window.world120Residence.warmResidence52();else window.world120Residence.warm145();",
        "if(!touchDevice40)window.world120Residence.warm145();"
    ),
    (
        "window.boot47.finish();toast('WORLD159 · B1で徒歩から開始');",
        "window.boot47.finish();toast('WORLD159 · B1で徒歩から開始');setTimeout(()=>window.world120Residence?.startCoastalStreaming159(),2500);"
    ),
    (
        "window.world120Residence={enter,leave,load,view:setView,audit,customize,",
        "window.world120Residence={enter,leave,load,view:setView,audit,startCoastalStreaming159,customize,"
    ),
    (
        "loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/garden_shrubs141_mobile51.glb':'assets/garden_shrubs141.glb').then(g=>{g.scene.name='WORLD138 garden shrubs';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});root.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/garden_canopy142_mobile51.glb':'assets/garden_canopy142.glb').then(g=>{g.scene.name='WORLD138 garden canopy';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});root.add(g.scene);residenceAssetReady145();}).catch(residenceAssetFailed145);",
        ""
    ),
    (
        "loadAsset159(touchDevice40?'assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb':'assets/CLIFF_HOUSE_V84_WORLD.glb')",
        "loadAsset159((touchDevice40||['low','mobile'].includes($('quality').value))?'assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb':'assets/CLIFF_HOUSE_V84_WORLD.glb',100)"
    ),
    (
        "async function load(){if(state.loaded)return;",
        """let residenceExtrasPromise159=null;
function loadResidenceExtras159(){
 if(residenceExtrasPromise159)return residenceExtrasPromise159;
 const mobile=touchDevice40||['low','mobile'].includes($('quality').value);
 const shrubs=loadAsset159(mobile?'assets/garden_shrubs141_mobile51.glb':'assets/garden_shrubs141.glb',-5).then(async g=>{
  g.scene.name='WORLD138 garden shrubs';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});root.add(g.scene);
  if(window.world143Done)await partitionForest145(g.scene,touchDevice40?75:95);residenceAssetReady145();
 }).catch(residenceAssetFailed145);
 const canopy=loadAsset159(mobile?'assets/garden_canopy142_mobile51.glb':'assets/garden_canopy142.glb',-5).then(async g=>{
  g.scene.name='WORLD138 garden canopy';g.scene.traverse(o=>{if(o.isMesh)o.material.side=THREE.DoubleSide;});root.add(g.scene);
  if(window.world143Done)await partitionForest145(g.scene,touchDevice40?75:95);residenceAssetReady145();
 }).catch(residenceAssetFailed145);
 residenceExtrasPromise159=Promise.allSettled([shrubs,canopy,dragonDisplay()]);
 return residenceExtrasPromise159;
}
async function load(){if(state.loaded)return;"""
    ),
    (
        "await dragonDisplay();state.loaded=true;status.textContent='車両 '+state.models.length+' / 8 · DRAGON '+(state.dragon?'収録':'未読込')+(state.errors.length?' · 一部エラー':'');",
        "state.loaded=true;status.textContent='車両 '+state.models.length+' / 8 · DRAGON・庭園は訪問時に読み込み';"
    ),
    (
        "await load();populate();setView(0);return true;",
        "await load();populate();loadResidenceExtras159();setView(0);if(touchDevice40&&!warm52.done)setTimeout(()=>warmResidence52().catch(console.error),1200);return true;"
    )
])


qa_page('function animate(manual63){', r"""
window.world137QA=()=>{
 const inter=performance.getEntriesByName('world118:interactive')[0]||null;
 const before=performance.getEntriesByType('resource').filter(r=>inter&&r.startTime<=inter.startTime);
 const bytes=a=>a.reduce((n,r)=>n+(r.transferSize||r.encodedBodySize||0),0);
 const glb=before.filter(r=>/\.glb\.gz(?:$|\?)/i.test(r.name));
 const human=before.filter(r=>/human_(male|female)\.json\.gz(?:$|\?)/i.test(r.name));
 const oldHuman=before.filter(r=>/human_0[1-5]\.js(?:$|\?)/i.test(r.name));
 let coast=0;scene.traverse(o=>{if(o.userData.coast143)coast++;});
 const perf=window.world159Performance?.();
 const doc=performance.getEntriesByType('navigation')[0];
 return {
  ready:!!window.boot47?.state?.done,failed:!!window.boot47?.state?.failed,
  bootMs:inter?.startTime??null,quality:$('quality').value,touch:touchDevice40,
  houseLoaded:!!window.world120Residence?.audit().loaded,world143Done:!!window.world143Done,
  bootGlbRequests:glb.length,bootGlbBytes:bytes(glb),
  bootHumanRequests:human.length,bootHumanBytes:bytes(human),oldHumanChunks:oldHuman.length,
  coastLoaded:coast,assetsDone:residenceAssetCount145,assetsTotal:residenceAssetTotal145,
  frame:renderer.info.render.frame,triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,
  contextLost:renderer.getContext().isContextLost(),geometries:renderer.info.memory.geometries,
  textures:renderer.info.memory.textures,pixelRatio:renderer.getPixelRatio(),
  fps:perf?.last?.fps??null,assetManager:window.WORLD159_ASSETS?.stats(),
  documentTransfer:doc?.transferSize??null,documentEncoded:doc?.encodedBodySize??null,documentDecoded:doc?.decodedBodySize??null
 };
};
""")

write_qa("""import {withGame} from './world159-qa-shortcuts.mjs';
import assert from 'node:assert/strict';

async function checkStartup(mobile){
 await withGame({hook:'world137QA',bootMs:420000,commandMs:180000,width:mobile?390:1000,height:mobile?844:650,mobile},async q=>{
  const ready=await q.wait(s=>s.ready||s.failed,(mobile?'mobile':'desktop')+' first interactive frame',420000);
  assert.equal(ready.failed,false);
  assert.equal(ready.ready,true);
  assert.equal(ready.world143Done,true);
  assert.equal(ready.houseLoaded,true);
  assert.ok(ready.calls>0);
  assert.equal(ready.touch,mobile);
  assert.equal(ready.bootHumanRequests,1,'Only the selected gender pack should load before play');
  assert.equal(ready.oldHumanChunks,0,'Legacy five-part human pack must not load at startup');
  assert.ok(ready.bootGlbRequests>=1&&ready.bootGlbRequests<=2,'Only core GLBs should load before play: '+ready.bootGlbRequests);
  assert.ok(ready.bootGlbBytes<35000000,'Compressed core GLB transfer too large: '+ready.bootGlbBytes);
  assert.ok(ready.bootHumanBytes<33000000,'Selected human pack transfer too large: '+ready.bootHumanBytes);
  assert.ok(ready.bootGlbBytes+ready.bootHumanBytes<65000000,'Combined startup asset transfer too large');
  assert.equal(ready.contextLost,false);
  await q.shot(mobile?'stage137_mobile_interactive':'stage137_desktop_interactive');
  await q.frames(ready.frame,20,120000);
  const background=await q.wait(s=>s.ready&&s.coastLoaded>=1,'background scenery begins after interactive',180000);
  assert.equal(background.contextLost,false);
  assert.equal(background.ready,true,'Background streaming must not block or reset gameplay');
  await q.shot(mobile?'stage137_mobile_streaming':'stage137_desktop_streaming');
  console.log('WORLD159 Stage137 startup QA',JSON.stringify({
   device:mobile?'mobile emulation':'desktop headless',
   bootMs:ready.bootMs,bootGlbRequests:ready.bootGlbRequests,bootGlbBytes:ready.bootGlbBytes,
   bootHumanRequests:ready.bootHumanRequests,bootHumanBytes:ready.bootHumanBytes,
   oldHumanChunks:ready.oldHumanChunks,documentTransfer:ready.documentTransfer,
   documentEncoded:ready.documentEncoded,documentDecoded:ready.documentDecoded,
   backgroundCoastLoaded:background.coastLoaded,triangles:ready.triangles,calls:ready.calls,
   contextLost:background.contextLost,assetManager:background.assetManager
  }));
 });
}
await checkStartup(false);
await checkStartup(true);
""")


# Stage138: move the large inline game module into same-origin external files.
# The QA page gets its own instrumented copy; the published game never receives QA hooks.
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

externalize_module("_site/world159-preview.html", "world159-game.js")
externalize_module("_site/world159-qa.html", "world159-game-qa.js")
