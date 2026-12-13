from pathlib import Path
import gzip
BASE_RUN=49083008067
LABEL="WORLD159 Stage171 — adaptive gameplay resolution with paired load/FPS measurement"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Keep initial game boot, all assets, and simulation unchanged.
# In low mode only, select a bounded renderer scale after sustained slow frames.
# Never change size on every frame; restoration requires sustained headroom.
helper171=r"""
const world171Stats={changes:0,windows:0,median:0,p95:0,floor:0,base:0,ratio:0,reason:"waiting for full world"};
const world171Intervals=[];let world171LastFrame=-1,world171LastChange=-Infinity,world171Good=0,world171LastSize="";
function world171Tick(dt){
 if(!world166Full||!window.boot47.state.done||!Dz||kI.active||Kr.previous||Pc.active||document.hidden||E("quality").value!=="low"||window.world159InteriorCapture81){world171Intervals.length=0;world171Good=0;return}
 const frame=n.info.render.frame;if(frame===world171LastFrame)return;world171LastFrame=frame;
 const base=nT("low",innerWidth,innerHeight,devicePixelRatio,M),floor=Math.min(base,Math.max(.32,base*.68)),size=innerWidth+"x"+innerHeight;
 const current=n.getPixelRatio();
 world171Stats.base=base;world171Stats.floor=floor;world171Stats.ratio=current;
 if(size!==world171LastSize){world171LastSize=size;world171Intervals.length=0;world171Good=0;}
 if(!(dt>0&&dt<2.5)){world171Intervals.length=0;return}
 world171Intervals.push(dt*1000);
 if(world171Intervals.length<12)return;
 const ordered=world171Intervals.slice().sort((a,b)=>a-b);world171Intervals.length=0;
 const median=(ordered[5]+ordered[6])/2,p95=ordered[11];
 world171Stats.windows++;world171Stats.median=median;world171Stats.p95=p95;
 const now=performance.now();if(now-world171LastChange<3500)return;
 let next=current;
 if(median>42&&current>floor+.005){next=Math.max(floor,current-.08);world171Good=0;world171Stats.reason="sustained slow frames"}
 else if(median<22&&p95<34&&current<base-.005){world171Good++;if(world171Good>=3){next=Math.min(base,current+.04);world171Good=0;world171Stats.reason="sustained headroom"}}
 else world171Good=0;
 if(Math.abs(next-current)<.005)return;
 n.setPixelRatio(next);world171LastChange=now;world171Stats.ratio=next;world171Stats.changes++;
 const label=E("resolution38");if(label)label.textContent="描画解像度 "+Math.round(innerWidth*next)+" × "+Math.round(innerHeight*next)+" / "+next.toFixed(2)+"倍 (自動)";
}
"""
src=once(src,'let world166Full=false;window.world166Early=false;','let world166Full=false;window.world166Early=false;'+helper171)
src=once(src,'const g=v?1/60:Mj.getDelta(),w=Math.min(g,.05);','const g=v?1/60:Mj.getDelta(),w=Math.min(g,.05);if(!v)world171Tick(g);')

# Prototype: do not publish until repeated load/FPS tests justify it.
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
window.world166QA=(cmd)=>{if(cmd==="profile"){profile171.active=true;profile171.last=null;}if(cmd==="perf-start"){perf171.active=true;perf171.frames=[];perf171.cpu=[];perf171.prior=0;}if(cmd==="perf-stop")perf171.active=false;return ({perf:{gaps:perf171.frames.slice(),cpu:perf171.cpu.slice()},adaptive:typeof world171Stats==="undefined"?null:{...world171Stats,ratio:n.getPixelRatio()},ratio:n.getPixelRatio(),profile:profile171.last,ready:!!window.boot47?.state?.done,garage:!!window.boot47?.state?.garageReady,failed:!!window.boot47?.state?.failed,frame:n.info.render.frame,calls:n.info.render.calls,triangles:n.info.render.triangles,contextLost:n.getContext().isContextLost(),actor:PB.actor()?.position.toArray(),human:PB.state,camera:a.position.toArray(),house:window.world120Residence?.audit()?.worldPosition,city:hs.status,phase:window.world120Residence?.liftPhase145(),gameMs:performance.getEntriesByName("world118:interactive")[0]?.startTime??null,fullMs:performance.getEntriesByName("world166:full-world")[0]?.startTime??(window.boot47?.state?.done?performance.getEntriesByName("world118:interactive")[0]?.startTime:null),signature:window.boot47?.state?.done&&!perf171.active?world168Signature():null,optimization:typeof world168Stats==="undefined"?null:{...world168Stats},scheduler:typeof world167Stats==="undefined"?null:{...world167Stats},assets:window.WORLD159_ASSETS?.stats?.(),marks:Object.fromEntries(performance.getEntriesByType("mark").map(x=>[x.name,Math.round(x.startTime)]))});};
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
 await q.frames(full.frame,38,120000);
 if(candidate)await q.wait(s=>s.adaptive?.windows>=2&&s.adaptive?.ratio<=s.adaptive?.floor+.005||s.adaptive?.median>0&&s.adaptive?.median<42,'adaptive controller reaches tested band',30000).catch(e=>console.log('adaptive pending',String(e).slice(0,200)));
 await q.call('profile');const prof=await q.wait(s=>s.profile?.length>0,'real single-frame draw attribution',30000);
 await q.frames(prof.frame,3,90000);await q.shot('01_idle');
 const before=await q.call('perf-start');
 await q.withKey('KeyS',()=>q.wait(s=>s.perf?.gaps?.length>=20,'twenty actual moving frame gaps',120000));
 const after=await q.call('perf-stop');assert.ok(Math.hypot(...after.actor.map((x,i)=>x-before.actor[i]))>.12);
 await q.shot('02_movement');
 const gaps=after.perf.gaps,cpu=after.perf.cpu;
 const stats={device,variant,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance171.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage171 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const device of ['desktop','mobile-landscape']){const a=rows.find(r=>r.device===device&&r.variant==='baseline'),b=rows.find(r=>r.device===device&&r.variant==='candidate');assert.deepEqual(a.signature,b.signature);}
throw Error('STAGE171_PROTOTYPE_ONLY_NO_PUBLICATION');
""")
print('Stage171 prototype applied; current public Stage168 retained pending QA')
