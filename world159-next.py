from pathlib import Path
import gzip
BASE_RUN=49105111870
LABEL="WORLD159 Stage181B — exact baked districts and tower plans with live collision audits"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Baseline only captures live plan references; export happens after the timed
# boot and movement. Candidate fingerprints the same survey before use.
src=once(src,'const world174Capture={road:null,plan45:null,plan46:null,land45:null};',"""const world174Capture={road:null,plan45:null,plan46:null,land45:null};
const world181Fixture=/*WORLD181_FIXTURE*/null/*END_WORLD181_FIXTURE*/;
const world181Captures={};
const world181Stats={ws:false,towers:false};window.world181Stats=world181Stats;
window.world181Export=()=>({ws:world181Captures.ws?.(),towers:world181Captures.towers?.()});
function world181Find(key,hash){return world181Fixture?.find(f=>f[key]?.hash===hash)?.[key]}
""")
# WORLD47: baked lot choices and exact transforms, retaining the original
# current-world parcel/part audits and instanced mesh construction.
src=once(src,'const x=world168Blocks(P,lP);function G(){hs.status="placing west industrial parcels";',"""const x=world168Blocks(P,lP);
const world181WsHash=()=>world174Hash([g],[lP,fg,jg.buildings,Aw,hs.culture,rs.placements]);
function world181ReplayWs(){
 const baked=world181Fixture&&world181Find("ws",world181WsHash());
 if(baked){
  // A changed dynamic obstacle can invalidate an otherwise matching static plan.
  const check=new P.Grid;let valid=true;
  for(const item of baked.U){const lot=item.lot;if(!L(lot.poly)||D.collides(lot.poly)||g.collides(lot.poly)||v.collides(lot.poly)||check.collides(lot.poly)||item.records.some(r=>!P.contains(lot.poly,r.poly))){valid=false;break}check.add({poly:lot.poly})}
  if(valid){
  for(const item of baked.U){const rec={lot:item.lot,records:item.records.map(r=>({part:r.part,matrix:new A.Matrix4().fromArray(r.matrix),poly:r.poly}))};U.push(rec);v.add({poly:rec.lot.poly})}
  hs.industry=structuredClone(baked.industry);hs.industryRegion=structuredClone(baked.industryRegion);
  hs.towerCounts=structuredClone(baked.towerCounts);hs.towerBlocks=structuredClone(baked.towerBlocks);hs.attachedExistingCrowns=baked.attachedExistingCrowns;
  hs.progress.done=4;world181Stats.ws=true;performance.mark("world181:district-plan-reused");Fs(d);return true
  }
 }return false
}
function G(){hs.status="placing west industrial parcels";if(world181ReplayWs())return;
""")
src=once(src,'function d(){hs.status="auditing additions";const v=new P.Grid;',"""function d(){hs.status="auditing additions";
if(!world181Fixture)world181Captures.ws=()=>({hash:world181WsHash(),
 U:U.map(item=>({lot:item.lot,records:item.records.map(r=>({part:r.part,matrix:r.matrix.toArray(),poly:r.poly}))})),industry:hs.industry,industryRegion:hs.industryRegion,towerCounts:hs.towerCounts,towerBlocks:hs.towerBlocks,attachedExistingCrowns:hs.attachedExistingCrowns});
const v=new P.Grid;""")
# WORLD48: existing geometry owners and surrounding volumes are hashed. All
# original replacement body audits and exact matrix creation still run.
src=once(src,'let T=0;!function r(){const C=performance.now();for(;T<g.length&&performance.now()-C<24;)',"""const world181TowerHash=()=>world174Hash([],[jg.buildings,hs.placements,rs.placements,g.map(([owner,members])=>[owner,members.length])]);
let T=0;!function r(){
 if(T===0&&world181Fixture){
  const baked=world181Find("towers",world181TowerHash());
  if(baked){
   const prepared=baked.w.map(item=>({...item,members:v.get(item.owner),records:item.records.map(r=>({part:r.part,matrix:new A.Matrix4().fromArray(r.matrix),poly:r.poly,box:new A.Box3(new A.Vector3().fromArray(r.box[0]),new A.Vector3().fromArray(r.box[1]))}))}));
   let valid=true;const check=new D.Grid;
   for(const item of prepared){if(!item.members){valid=false;break}for(const rec of item.records){
     if(P.grid.query(D.bounds(rec.poly)).some(q=>q.owner!==item.owner&&IQ(rec.box,q.box)&&D.hit(rec.poly,q.poly))||check.query(D.bounds(rec.poly)).some(q=>IQ(rec.box,q.box)&&D.hit(rec.poly,q.poly))){valid=false;break}
   }if(!valid)break;for(const rec of item.records)check.add({poly:rec.poly,box:rec.box})}
   if(valid){
   for(const rebuilt of prepared){w.push(rebuilt);for(const record of rebuilt.records)z.add({poly:record.poly,box:record.box})}
   gQ.unchanged=structuredClone(baked.unchanged);T=g.length;world181Stats.towers=true;performance.mark("world181:tower-plan-reused")
   }
  }
 }
 const C=performance.now();for(;T<g.length&&performance.now()-C<24;)""")
src=once(src,'gQ.status="auditing whole-body replacements";for(const A of w)',"""gQ.status="auditing whole-body replacements";
if(!world181Fixture)world181Captures.towers=()=>({hash:world181TowerHash(),unchanged:gQ.unchanged,w:w.map(({members,records,...item})=>({...item,records:records.map(r=>({part:r.part,matrix:r.matrix.toArray(),poly:r.poly,box:[r.box.min.toArray(),r.box.max.toArray()]}))}))});
for(const A of w)""")
base=src
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
window.world181Visual=()=>[Us,rQ].map(root=>{let hash=2166136261,count=0,instances=0;root.traverse(m=>{if(!m.isInstancedMesh)return;count++;instances+=m.count;const a=m.instanceMatrix.array;const bytes=new Uint8Array(a.buffer,a.byteOffset,m.count*16*4);for(let i=0;i<bytes.length;i++)hash=Math.imul(hash^bytes[i],16777619)});return {count,instances,hash:(hash>>>0).toString(16)}});
window.world177TerrainQA=()=>{
 const roots=[];kD.traverse(m=>{if(!m.isMesh||!m.geometry)return;let h=2166136261;
 for(const key of ["position","normal","color","uv"]){const a=m.geometry.attributes[key]?.array;if(a){const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}
 roots.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(h>>>0).toString(16)])});
 const json=JSON.stringify(roots.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));let h=2166136261;for(let i=0;i<json.length;i++)h=Math.imul(h^json.charCodeAt(i),16777619);return {count:roots.length,hash:(h>>>0).toString(16)};
};
window.world176GeometryQA=()=>{
 const roots=[];c.traverse(o=>{if(!o.userData.coast143)return;const records=[];
 o.traverse(m=>{if(!m.isMesh||!m.geometry)return;let h=2166136261;
 for(const key of ["position","normal","uv"]){const a=m.geometry.attributes[key]?.array;if(a){const bytes=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}}
 const ix=m.geometry.index?.array;if(ix){const bytes=new Uint8Array(ix.buffer,ix.byteOffset,ix.byteLength);for(let i=0;i<bytes.length;i++)h=Math.imul(h^bytes[i],16777619)}
 records.push([m.name,m.geometry.attributes.position?.count??0,m.geometry.index?.count??0,(h>>>0).toString(16)])});
 roots.push([o.name,records.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b)))])});
 const json=JSON.stringify(roots.sort((a,b)=>JSON.stringify(a).localeCompare(JSON.stringify(b))));
 let h=2166136261;for(let i=0;i<json.length;i++)h=Math.imul(h^json.charCodeAt(i),16777619);
 return {rootCount:roots.length,hash:(h>>>0).toString(16),byRoot:roots.map(x=>[x[0],x[1].length])}
};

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
window.world166QA=(cmd)=>{if(cmd==="profile"){profile171.active=true;profile171.last=null;}if(cmd==="perf-start"){perf171.active=true;perf171.frames=[];perf171.cpu=[];perf171.prior=0;}if(cmd==="perf-stop")perf171.active=false;return ({preload:window.world120Residence?.coastalStats176?.()??null,perf:{gaps:perf171.frames.slice(),cpu:perf171.cpu.slice()},adaptive:typeof world171Stats==="undefined"?null:{...world171Stats,ratio:n.getPixelRatio()},ratio:n.getPixelRatio(),profile:profile171.last,closed:oQ?.closed??false,skippedRoots:oQ?.skippedRoots??0,ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf171.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
'''

for variant,code,doc in [('baseline',base,basehtml),('qa',src,html)]:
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
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false,JSON.stringify(await q.evaluate("({error:window.boot47?.state?.error,stats:window.world181Stats})")));assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 if(candidate){assert.deepEqual(await q.evaluate("window.world181Stats"),{ws:true,towers:true});assert.equal(start.ready,true);assert.ok(Math.abs(full.gameMs-full.fullMs)<30);assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.preload.requested,mobile?8:0);assert.equal(full.preload.prepared,mobile?8:0);assert.equal(full.preload.attached,mobile?8:0);assert.equal(full.preload.failed,0)}
 // Equal settling period; initial load measurements above are not influenced.
 await q.frames(full.frame,6,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=8,'eight actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const coastal=await q.evaluate("window.world176GeometryQA()"),terrain=await q.evaluate("window.world177TerrainQA()");
 const visual=await q.evaluate("window.world181Visual()");
 const stats={device,variant,coastal,terrain,visual,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 if(!candidate){const data=JSON.parse(await q.evaluate('JSON.stringify(window.world181Export())'));assert.ok(data.ws?.hash&&data.towers?.hash);fixtures.push(data)}
 rows.push(stats);fs.writeFileSync('qa-results/performance181.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage181B PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(false,false);
const baked=fixtures.filter((x,i)=>fixtures.findIndex(y=>y.ws.hash===x.ws.hash&&y.towers.hash===x.towers.hash)===i);
const data=JSON.stringify(baked);fs.writeFileSync('qa-results/world181-baked.json.gz',zlib.gzipSync(data,{level:6}));
for(const name of ['world159-game','world159-qa']){
 const file='_site/'+name+'.js',source=fs.readFileSync(file,'utf8'),marker='/*WORLD181_FIXTURE*/null/*END_WORLD181_FIXTURE*/';
 assert.equal(source.split(marker).length,2);
 const result=source.replace(marker,()=> '/*WORLD181_FIXTURE*/JSON.parse('+JSON.stringify(data)+')/*END_WORLD181_FIXTURE*/');
 fs.writeFileSync(file,result);fs.writeFileSync(file+'.gz',zlib.gzipSync(result,{level:6}));
}
await run(true,true);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[2]],[rows[1],rows[3]]]){
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.deepEqual(trial.visual,ref.visual,"district and tower instance matrices must exactly match");
 assert.ok(trial.fullMs<ref.fullMs*.97,"full load must improve by at least 3%");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE181B_RELEASE_QA_PASSED');
""")
print('Stage181B release candidate applied; deploy only after actual movement verification')
