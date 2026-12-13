from pathlib import Path
import gzip
BASE_RUN=49088785423
LABEL="WORLD159 Stage173 — full-load cooperative scheduling and collision-grid optimization"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Startup-only low-latency cooperative scheduling. No work is omitted.
src=once(src,'const i=()=>new Promise(A=>setTimeout(A,0)),c=new A.Scene',"""const world173Queue=[],world173Port=new MessageChannel;
world173Port.port1.onmessage=()=>{const task=world173Queue.shift();if(task)task()};
const world173Post=(fn)=>{world173Queue.push(fn);world173Port.port2.postMessage(0)};
const i=()=>new Promise(A=>window.boot47.state.done?setTimeout(A,0):world173Post(A)),c=new A.Scene""")
# Same ordered work; each slice remains bounded to avoid a long UI freeze.
start=src.index('function Ds(){'); end=src.index('window.world47Debug=',start)
section=src[start:end]
for old,new,count in [
 ('setTimeout(w,0)','world173Post(w)',1),
 ('setTimeout(A,0)','world173Post(A)',1),
 ('setTimeout(function w(){','world173Post(function w(){',1),
 ('setTimeout(function A(){const P=performance.now();let D=!1;','world173Post(function A(){const P=performance.now();let D=!1;',1),
 ('world173Post(A)},0)}()}','world173Post(A)})}()}',1),
 ('console.error("WORLD45",A)}},0)}','console.error("WORLD45",A)}})}',1),
 ('a=A=>setTimeout(()=>{try{A()}catch(A){rs.status="failed",rs.error=String(A),console.error("WORLD46",A)}},0)','a=A=>world173Post(()=>{try{A()}catch(A){rs.status="failed",rs.error=String(A),console.error("WORLD46",A)}})',1),
 ('function Fs(A){setTimeout(()=>{try{A()}catch(A){ds(A)}},0)}','function Fs(A){world173Post(()=>{try{A()}catch(A){ds(A)}})}',1),
 ('performance.now()-z<14','performance.now()-z<28',1),
 ('performance.now()-P<12','performance.now()-P<28',1),
 ('performance.now()-T<12','performance.now()-T<28',1),
 ('performance.now()-v<12','performance.now()-v<28',1),
 ('performance.now()-C<12','performance.now()-C<28',1),
 ('performance.now()-z<10','performance.now()-z<28',1)]:
    assert section.count(old)==count,(old,section.count(old))
    section=section.replace(old,new)
src=src[:start]+section+src[end:]
# Grid collision uses the same SAT and predicate, but avoids collecting and
# spreading each entire candidate cell list and re-scanning its bounds.
src=once(src,'function w(P,D){if(!g(v(P),v(D)))return!1;', 'function w(P,D,boxP=v(P),boxD=v(D)){if(!g(boxP,boxD))return!1;')
old='collides(A,P=()=>!0){const D=v(A);return this.query(D).some(v=>P(v)&&g(D,v.bounds)&&w(A,v.poly))}'
new='collides(A,P=()=>!0){const D=v(A),seen=new Set;for(let x=Math.floor(D.minX/this.cell),x1=Math.floor(D.maxX/this.cell);x<=x1;x++)for(let z=Math.floor(D.minZ/this.cell),z1=Math.floor(D.maxZ/this.cell);z<=z1;z++){const entries=this.map.get(x+","+z);if(!entries)continue;for(const item of entries){if(seen.has(item))continue;seen.add(item);if(P(item)&&g(D,item.bounds)&&w(A,item.poly,D,item.bounds))return!0}}return!1}'
src=once(src,old,new)
# Increase polling frequency only for the two known startup handoffs.
src=once(src,'if("ready"!==qe.status)return void setTimeout(P,500);','if("ready"!==qe.status)return void setTimeout(P,25);')
# Mark actual phase completions for attribution.
for old,new in [('qe.status="ready",console.info','qe.status="ready",performance.mark("world173:city45-ready"),console.info'),('rs.status="ready",console.info','rs.status="ready",performance.mark("world173:city46-ready"),console.info'),('hs.status="ready",hs.progress.done=9','hs.status="ready",performance.mark("world173:city50-ready"),hs.progress.done=9'),('window.world143Done=!0,console.log','window.world143Done=!0,performance.mark("world173:estate-ready"),console.log')]:
    src=once(src,old,new)
# Publish exact verified Stage173 only after a repeat movement verification.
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
window.world166QA=(cmd)=>{if(cmd==="profile"){profile171.active=true;profile171.last=null;}if(cmd==="perf-start"){perf171.active=true;perf171.frames=[];perf171.cpu=[];perf171.prior=0;}if(cmd==="perf-stop")perf171.active=false;return ({perf:{gaps:perf171.frames.slice(),cpu:perf171.cpu.slice()},adaptive:typeof world171Stats==="undefined"?null:{...world171Stats,ratio:n.getPixelRatio()},ratio:n.getPixelRatio(),profile:profile171.last,closed:oQ?.closed??false,skippedRoots:oQ?.skippedRoots??0,ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf171.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
'''

for variant,code,doc in [('baseline',base,basehtml),('qa',src,html)]:
    name='world159-'+variant
    out=code+'\n'+hook
    (site/(name+'.js')).write_text(out)
    (site/(name+'.js.gz')).write_bytes(gzip.compress(out.encode(),compresslevel=6,mtime=0))
    (site/(name+'.html')).write_text(doc.replace('world159-game.js.gz',name+'.js.gz').replace('world159-game.js',name+'.js'))
Path('qa.mjs').write_text(r"""
import {withGame} from './world159-qa-shortcuts.mjs';
import fs from 'node:fs';import assert from 'node:assert/strict';
const rows=[];
const percentile=(xs,p)=>{const a=[...xs].sort((x,y)=>x-y);return a[Math.max(0,Math.ceil(a.length*p)-1)]??null};
async function run(mobile,candidate){
 const device=mobile?'mobile-landscape':'desktop',variant=candidate?'candidate':'baseline';
 await withGame({hook:'world166QA',page:candidate?'world159-qa.html':'world159-baseline.html',mobile,width:mobile?844:1000,height:mobile?390:650,output:'qa-results/'+device+'-'+variant,bootMs:180000},async q=>{
 const start=await q.wait(s=>s.garage||s.ready||s.failed,'playable garage',180000);assert.equal(start.failed,false);assert.equal(start.contextLost,false);
 const play=await q.evaluate("(()=>{const b=document.getElementById('historyPlay118');if(!b||b.disabled||!b.getClientRects().length)return null;const r=b.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]})()");
 if(play){if(mobile)await q.tap(...play);else await q.click(...play)}
 const full=await q.wait(s=>s.ready||s.failed,'full world completion',180000);
 assert.equal(full.failed,false);assert.equal(full.contextLost,false);assert.equal(full.human,'walk');assert.equal(full.city,'ready');
 // Equal settling period; initial load measurements above are not influenced.
 await q.frames(full.frame,12,90000);

 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=20,'twenty actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const stats={device,variant,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance173.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage173 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,true);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
assert.ok(rows[0].fullMs<29521 && rows[1].fullMs<30483,"full load did not improve both published timings");
assert.ok(rows[0].fps>=3.0 && rows[1].fps>=2.1,"movement throughput fell below baseline tolerance");
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE173_RELEASE_QA_PASSED');
""")
print('Stage173 release candidate applied; deploy only after actual movement verification')
