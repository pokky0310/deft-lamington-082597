from pathlib import Path
import gzip
BASE_RUN=49088785423
LABEL="WORLD159 Stage175 — full load before play, compact baked plans, single-pass forest indexing"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Bake deterministic road graph and audited city plans from the real game.
# Runtime never trusts a fixture if its survey fingerprint differs.
src=once(src,'let world168RoadCache=null,world168MaskCache=null;',"""let world168RoadCache=null,world168MaskCache=null;
const world174Fixture=/*WORLD174_FIXTURE*/null/*END_WORLD174_FIXTURE*/;
const world174Capture={road:null,plan45:null,plan46:null,land45:null};
const world174Stats={road:false,plan45:false,plan46:false,land45:false};
function world174Hash(grids,extra){
 let h=2166136261;
 const add=s=>{for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619)};
 for(const grid of grids){const seen=new Set;for(const entries of grid.map.values())for(const item of entries){
 if(seen.has(item))continue;seen.add(item);
 add(JSON.stringify([item.kind??null,item.poly,item.box?[item.box.min.toArray(),item.box.max.toArray()]:null]));
 }add(String(seen.size))}
 add(JSON.stringify(extra));return (h>>>0).toString(16)
}
const world174Find=(key,hash)=>world174Fixture?.find(x=>x[key]?.hash===hash||x[key]?.hashes?.includes(hash))?.[key];
""")
src=once(src,'const result=geometry.blocks(roads);world168RoadCache={key,value:structuredClone(result)};world168Stats.roadBuilds++;return result;',"""const baked=world174Fixture?.find(x=>x.road?.key===key)?.road;
 const result=baked?structuredClone(baked.value):geometry.blocks(roads);
 world174Stats.road=!!baked;world168RoadCache={key,value:structuredClone(result)};
 world174Capture.road=world168RoadCache;world168Stats.roadBuilds++;return result;""")
# WORLD45: retain survey, geometry reconstruction, all collision audits.
src=once(src,'let b=0;qe.status="planning",setTimeout(function w(){try{const z=performance.now();','''let b=0;const world174Key45=world174Hash([D],[lP,Ee,ie]);
const world174Plan45=world174Find("plan45",world174Key45);
qe.status="planning",setTimeout(function w(){try{const z=performance.now();
if(world174Plan45&&b===0){
 for(const lot of world174Plan45.n)n.push(structuredClone(lot));
 for(const green of world174Plan45.M)M.push(structuredClone(green));
 for(const access of world174Plan45.Y)Y.push(structuredClone(access));
 qe.blocks=structuredClone(world174Plan45.blocks);
 b=r.faces.length;qe.processedBlocks=b;world174Stats.plan45=true;
}''')
src=once(src,'if(b<r.faces.length)return void setTimeout(w,0);!function(){qe.status="auditing";','''if(b<r.faces.length)return void setTimeout(w,0);
world174Capture.plan45={hash:world174Key45,n,M,Y,blocks:qe.blocks};
!function(){qe.status="auditing";''')
# Preserve exact land-use statistics rather than recompute identical lattice.
src=once(src,'qe.status="measuring land use",setTimeout(function A(){','''qe.status="measuring land use";
const world174Land=world174Find("land45",world174Key45);
if(world174Land&&world174Stats.plan45){qe.landUse=structuredClone(world174Land.value);qe.measurementSamples=world174Land.samples;
world174Capture.land45=world174Land;world174Stats.land45=true;qe.status="ready";return}
setTimeout(function A(){''')
src=once(src,'qe.status="ready",console.info("WORLD45 audited additions",qe)', 'world174Capture.land45={hash:world174Key45,value:qe.landUse,samples:qe.measurementSamples},qe.status="ready",console.info("WORLD45 audited additions",qe)')
# Preserve the instrumented reference for the same-run comparison.
basecapture=src
# Keep the rendered world identical; reuse the first-pass bucket assignment
# instead of computing each forest triangle centroid and map lookup twice.
src=once(src,'for(let Y=0;Y<j;Y+=3){Y%12288==0&&performance.now()-r>=8&&(await i(),r=performance.now());const b=C(Y);let L=s.get(b);L||(L={count:0,at:0,box:new A.Box3},s.set(b,L)),L.count+=3}for(const h of s.values())',
'''const world175Slots=new Uint32Array(Math.ceil(j/3)),world175Buckets=[];
for(let Y=0;Y<j;Y+=3){Y%12288==0&&performance.now()-r>=8&&(await i(),r=performance.now());const b=C(Y);let L=s.get(b);
if(!L){L={count:0,at:0,box:new A.Box3,slot:world175Buckets.length};s.set(b,L);world175Buckets.push(L)}
world175Slots[Y/3]=L.slot;L.count+=3}for(const h of s.values())''')
src=once(src,'const k=s.get(C(U));Q&&(k.indices[k.at++]=U);','const k=world175Buckets[world175Slots[U/3]];Q&&(k.indices[k.at++]=U);')
# Avoid clamped nested timers for cooperative asset-processing yields. Maintain
# original operation order and post-load timer behavior.
src=once(src,'const i=()=>new Promise(A=>setTimeout(A,0)),c=new A.Scene',
'''const world175Jobs=[],world175Channel=new MessageChannel;
world175Channel.port1.onmessage=()=>{const task=world175Jobs.shift();if(task)task()};
const i=()=>new Promise(A=>{if(window.boot47.state.done)setTimeout(A,0);else{world175Jobs.push(A);world175Channel.port2.postMessage(0)}}),c=new A.Scene''')
# Internal actor/garage setup still occurs at the original stage, but no frame
# or gameplay is exposed until the actual complete world has been initialized.
src=once(src,'if(v||requestAnimationFrame(Oo),tj||!v&&bo)return;',
'if(v||requestAnimationFrame(Oo),tj||!v&&bo)return;if(!v&&!world166Full)return;')
src=once(src,'window.world166Early&&!DQ&&(DQ=!0,requestAnimationFrame(()=>world166Finalize(P,n.getContext())))',
'!DQ&&(DQ=!0,requestAnimationFrame(()=>world166Finalize(P,n.getContext())))')
# All chosen-quality coastal assets finish before opening gameplay. Render
# one verified garage frame directly instead of allowing early game frames.
src=once(src,'performance.mark("world118:finalization-start"),await async function()',
'''performance.mark("world118:finalization-start");
if(!window.world166Early){
 window.world120Residence.moveSouth143();window.world166Early=true;Dz=true;
 if(!window.world120Residence.spawn145()||PB.state!=="walk")throw Error("Garage spawn failed");
 qt.started=true;
}
const world175Coast=await window.world120Residence.startCoastalStreaming159();
if(world175Coast?.some(x=>x.status==="rejected"))throw Error("Coastal load failed");
performance.mark("world175:coastal-complete");
await async function()''')
src=once(src,'performance.mark("world145:residence-warmup-ready"),window.boot47.progress("final",1,1,"初期描画の確認")',
'''performance.mark("world145:residence-warmup-ready");
if(!window.world120Residence.liftTick145(0)||n.info.render.calls===0)throw Error("Garage first frame failed");
window.boot47.progress("final",1,1,"初期描画の確認")''')
src=once(src,'window.world166Early||performance.mark("world118:interactive")','performance.mark("world118:interactive")')
src=once(src,',setTimeout(()=>window.world120Residence?.startCoastalStreaming159(),2500))',')')
# Match user preference: the existing boot overlay stays closed to gameplay
# until finish(), as no call to openGarage() can occur before full.

# Publish exact verified Stage175 only after a repeat movement verification.
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
function world168Signature(){const data=[qe.counts,qe.lots,rs.industrialCounts,rs.urbanCounts,rs.homes,rs.placements,hs.towerCounts,hs.placements,gQ.bodyCounts,gQ.replaced,iQ.industry.placed,gQ.lake?.terrainChunks,gQ.lake?.changedVertexOccurrences,gQ.lake?.cutTriangleCandidates,hs.trees?.counts,window.world163Shore?.cells];const text=JSON.stringify(data);let hash=2166136261;for(let i=0;i<text.length;i++)hash=Math.imul(hash^text.charCodeAt(i),16777619);return{hash:(hash>>>0).toString(16),bytes:text.length,overlaps:[qe.overlaps.length,rs.overlaps.length,hs.overlaps.length,gQ.overlaps.length]}}
const profile171={active:false,last:null,groups:new Map()};
const draw171=n.renderBufferDirect.bind(n);
n.renderBufferDirect=function(camera,scene,geometry,material,object,group){
 if(profile171.active&&scene===c&&camera===a&&object.isMesh){
  let key=(eQ(object)?.name||"unnamed scene root");
  for(let o=object;o;o=o.parent){if(o===PB.actor()){key="player avatar";break}if(o===Az){key="active vehicle";break}if(o.name.startsWith("B1 static ")){key=o.name;break}}
  const total=geometry.index?.count??geometry.attributes.position?.count??0,start=Math.max(geometry.drawRange.start,group?.start??0),end=Math.min(total,geometry.drawRange.start+geometry.drawRange.count,group?group.start+group.count:Infinity);
  const triangles=Math.max(0,(end-start)/3)*(object.isInstancedMesh?object.count:1);
  const data=profile171.groups.get(key)||{calls:0,triangles:0};data.calls++;data.triangles+=triangles;profile171.groups.set(key,data)
 }
 return draw171(camera,scene,geometry,material,object,group)
};
const perf171={active:false,frames:[],cpu:[],prior:0};const render171=n.render.bind(n);
n.render=function(scene,camera){if(profile171.active&&scene===c&&camera===a){profile171.groups.clear();try{return render171(scene,camera)}finally{profile171.active=false;profile171.last=[...profile171.groups].map(([name,d])=>({name,...d})).sort((a,b)=>b.triangles-a.triangles).slice(0,15)}}if(!perf171.active||scene!==c||camera!==a)return render171(scene,camera);const now=performance.now();if(perf171.prior)perf171.frames.push(now-perf171.prior);perf171.prior=now;try{return render171(scene,camera)}finally{perf171.cpu.push(performance.now()-now)}};
window.world174Get=()=>world174Capture;window.world166QA=(cmd)=>{if(cmd==="profile"){profile171.active=true;profile171.last=null;}if(cmd==="perf-start"){perf171.active=true;perf171.frames=[];perf171.cpu=[];perf171.prior=0;}if(cmd==="perf-stop")perf171.active=false;return ({baked:{...world174Stats},perf:{gaps:perf171.frames.slice(),cpu:perf171.cpu.slice()},adaptive:typeof world171Stats==="undefined"?null:{...world171Stats,ratio:n.getPixelRatio()},ratio:n.getPixelRatio(),profile:profile171.last,closed:oQ?.closed??false,skippedRoots:oQ?.skippedRoots??0,ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf171.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
'''

for variant,code,doc in [('baseline',basecapture,basehtml),('qa',src,html)]:
    name='world159-'+variant
    out=code+'\n'+hook
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import zlib from 'node:zlib';import assert from 'node:assert/strict';
const rows=[],fixtures=[];
const percentile=(xs,p)=>{const a=[...xs].sort((x,y)=>x-y);return a[Math.max(0,Math.ceil(a.length*p)-1)]??null};
async function run(mobile,candidate){
 const device=mobile?'mobile-landscape':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?844:1000,height:mobile?390:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false);assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 if(!candidate){const fixture=await q.evaluate("JSON.stringify(window.world174Get())");const data=JSON.parse(fixture);assert.ok(data.road&&data.plan45&&data.land45);fixtures.push(data)}
 console.log("STAGE175 FULL",device,variant,full.fullMs,JSON.stringify(full.baked));
 if(candidate){
 assert.equal(full.baked.road,true);
 assert.equal(start.ready,true,"game must not start before full load");
 assert.ok(Math.abs(full.gameMs-full.fullMs)<30,"interactive mark must match full load");
 assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.assets.failed,0);
}
 // Equal settling period; initial load measurements above are not influenced.
 await q.frames(full.frame,6,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=12,'twelve actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const stats={device,variant,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,baked:full.baked,marks:full.marks,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance175.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage175 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(false,false);
const unique=[];
for(const f of fixtures){
 const content=JSON.stringify([f.road,f.plan45.n,f.plan45.M,f.plan45.Y,f.plan45.blocks,f.land45.value,f.land45.samples]);
 const existing=unique.find(x=>x.content===content);
 if(existing){existing.fixture.plan45.hashes.push(f.plan45.hash);existing.fixture.land45.hashes.push(f.land45.hash)}
 else{f.plan45.hashes=[f.plan45.hash];f.land45.hashes=[f.land45.hash];unique.push({content,fixture:f})}
}
const data=JSON.stringify(unique.map(x=>x.fixture));
fs.writeFileSync('qa-results/world174-baked.json.gz',zlib.gzipSync(data,{level:6}));
for(const name of ['world159-game','world159-qa']){
 const file='_site/'+name+'.js',src=fs.readFileSync(file,'utf8');
 assert.equal(src.split('/*WORLD174_FIXTURE*/null/*END_WORLD174_FIXTURE*/').length,2);
 const baked=src.replace('/*WORLD174_FIXTURE*/null/*END_WORLD174_FIXTURE*/',()=> '/*WORLD174_FIXTURE*/'+data+'/*END_WORLD174_FIXTURE*/');
 fs.writeFileSync(file,baked);fs.writeFileSync(file+'.gz',zlib.gzipSync(baked,{level:6}));
}
await run(true,true);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [reference,candidate] of [[rows[0],rows[2]],[rows[1],rows[3]]]){
 assert.ok(candidate.fullMs<reference.fullMs*.95,"baked load must improve by at least 5%");
 assert.ok(candidate.fps>=reference.fps*.90,"movement throughput regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE175_RELEASE_QA_PASSED');
""")
print('Stage175 release candidate applied; deploy only after actual movement verification')
