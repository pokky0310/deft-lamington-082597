from pathlib import Path
import gzip
BASE_RUN=49096862832
LABEL="WORLD159 Stage177B — lossless packed terrain and low-latency startup scheduler"
QA="movement"
site=Path("_site")
src=(site/"world159-game.js").read_text()
html=(site/"world159-preview.html").read_text()
base=src
basehtml=html
def once(s,old,new):
    assert s.count(old)==1, (old[:120],s.count(old))
    return s.replace(old,new,1)

# Encode large exact numeric arrays, preserving JS Number values and ordinary
# mutable Array semantics. No geometry approximation, quantization, or loss.
import re, math, base64
pattern=re.compile(r'\[(?:(?:-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?),){2047,}-?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?\]')
matches=list(pattern.finditer(src))
assert len(matches)==12, len(matches)
pieces=[]; pos=0; packed_count=0; json_count=0; original_chars=0
for m in matches:
    raw=m.group()
    assert src[m.start()-2:m.start()] in ('v:','f:','c:','c='),src[m.start()-20:m.start()]
    tokens=raw[1:-1].split(',')
    vals=[float(t) for t in tokens]
    precision=max(len(t.split('.')[1]) if '.' in t and 'e' not in t.lower() else 0 for t in tokens)
    scale=10**precision
    integers=[round(x*scale) for x in vals]
    exact=all(-2147483648<=i<=2147483647 and v==i/scale and not(v==0 and math.copysign(1,v)<0) for i,v in zip(integers,vals))
    # JSON requires a leading zero; normalize lexical notation, not values.
    normalized='['+','.join(('0'+t if t.startswith('.') else '-0'+t[1:] if t.startswith('-.') else t+'0' if t.endswith('.') else t) for t in tokens)+']'
    candidate='JSON.parse("'+normalized+'")'
    if exact:
        enc=[]
        for stride in (0,1,3):
            data=bytearray()
            prev=[0]*max(1,stride)
            valid=True
            for i,v in enumerate(integers):
                if stride:
                    k=i%stride
                    d=v-prev[k]
                    prev[k]=v
                else:d=v
                if not -2147483648<=d<=2147483647:
                    valid=False;break
                z=(d<<1)^(d>>31)
                while z>127:
                    data.append((z&127)|128);z>>=7
                data.append(z)
            if valid:
                b64=base64.b64encode(data).decode()
                encoded=f'world177Decode("{b64}",{scale},{stride},{len(integers)})'
                enc.append((len(gzip.compress(encoded.encode(),compresslevel=6,mtime=0)),encoded))
        if enc:
            _,best=min(enc,key=lambda x:x[0])
            if len(gzip.compress(best.encode(),compresslevel=6,mtime=0)) < len(gzip.compress(candidate.encode(),compresslevel=6,mtime=0)):
                candidate=best
                packed_count+=1
            else:json_count+=1
        else:json_count+=1
    else:json_count+=1
    pieces.extend((src[pos:m.start()],candidate))
    pos=m.end();original_chars+=len(raw)
pieces.append(src[pos:])
src=''.join(pieces)
assert packed_count>=8,(packed_count,json_count)
decoder=r'''
// Lossless decimal integer + zigzag varint decoder; returns mutable JS arrays.
function world177Decode(encoded,scale,stride,count){
 const bytes=atob(encoded),out=[],prior=new Int32Array(Math.max(1,stride));let p=0,k=0;
 for(let i=0;i<count;i++){
  let v=0,shift=0,b;
  do{b=bytes.charCodeAt(p++);v|=(b&127)<<shift;shift+=7}while(b&128);
  const delta=(v>>>1)^-(v&1);
  const value=stride?prior[k]+delta:delta;
  if(stride){prior[k]=value;if(++k===stride)k=0}
  out.push(value/scale);
 }
 if(p!==bytes.length)throw Error("WORLD177 terrain data length mismatch");
 return out;
}
'''
src=decoder+src
# Parse precomputed world fixture as JSON data, not millions of JS AST nodes.
fst='/*WORLD174_FIXTURE*/';fnd='/*END_WORLD174_FIXTURE*/'
a=src.index(fst)+len(fst);b=src.index(fnd,a)
fixture=src[a:b]
assert fixture.startswith('[') and fixture.endswith(']') and '`' not in fixture and '${' not in fixture
src=src[:a]+'JSON.parse(String.raw`'+fixture+'`)'+src[b:]
print(f'Stage177 static arrays {packed_count} packed, {json_count} JSON, literal chars {original_chars}, code bytes {len(base.encode())}->{len(src.encode())}')
assert len(gzip.compress(src.encode(),compresslevel=6,mtime=0)) < len(gzip.compress(base.encode(),compresslevel=6,mtime=0))

# Faster startup-only scheduling, with unchanged deterministic ordering.
# No gameplay frames are rendered during this phase (Stage175 full barrier).
src=once(src,'const i=()=>new Promise(A=>{if(window.boot47.state.done)setTimeout(A,0);else{world175Jobs.push(A);world175Channel.port2.postMessage(0)}}),c=new A.Scene',
"""const world177Post=fn=>{world175Jobs.push(fn);world175Channel.port2.postMessage(0)};
const i=()=>new Promise(A=>{if(window.boot47.state.done)setTimeout(A,0);else world177Post(A)}),c=new A.Scene""")
start=src.index('function Ds(){');end=src.index('window.world47Debug=',start)
section=src[start:end]
for old,new in [
 ('setTimeout(w,0)','world177Post(w)'),
 ('setTimeout(A,0)','world177Post(A)'),
 ('setTimeout(function w(){','world177Post(function w(){'),
 ('setTimeout(function A(){const P=performance.now();let D=!1;','world177Post(function A(){const P=performance.now();let D=!1;'),
 ('world177Post(A)},0)}()}','world177Post(A)})}()}'),
 ('console.error("WORLD45",A)}},0)}','console.error("WORLD45",A)}})}'),
 ('a=A=>setTimeout(()=>{try{A()}catch(A){rs.status="failed",rs.error=String(A),console.error("WORLD46",A)}},0)','a=A=>world177Post(()=>{try{A()}catch(A){rs.status="failed",rs.error=String(A),console.error("WORLD46",A)}})'),
 ('function Fs(A){setTimeout(()=>{try{A()}catch(A){ds(A)}},0)}','function Fs(A){world177Post(()=>{try{A()}catch(A){ds(A)}})}'),
 ('performance.now()-z<14','performance.now()-z<24'),
 ('performance.now()-P<12','performance.now()-P<24'),
 ('performance.now()-T<12','performance.now()-T<24'),
 ('performance.now()-v<12','performance.now()-v<24'),
 ('performance.now()-C<12','performance.now()-C<24'),
 ('performance.now()-z<10','performance.now()-z<24')]:
    assert section.count(old)==1,(old,section.count(old))
    section=section.replace(old,new,1)
src=src[:start]+section+src[end:]
# Shorten idle checks only, never the actual work or its validation.
src=once(src,'if("ready"!==qe.status)return void setTimeout(P,500);','if("ready"!==qe.status)return void setTimeout(P,25);')
src=once(src,'void setTimeout(P,500);delete te.pending;','void setTimeout(P,25);delete te.pending;')
src=once(src,'window.boot47.fail(A)}))},250);let Bc=!1;','window.boot47.fail(A)}))},50);let Bc=!1;')
src=once(src,'return void ds(A)}setTimeout(D,100)}};D(),n.domElement','return void ds(A)}setTimeout(D,30)}};D(),n.domElement')

# Publish exact verified Stage177 only after a repeat movement verification.
(site/"world159-game.js").write_text(src)
(site/"world159-game.js.gz").write_bytes(gzip.compress(src.encode(),compresslevel=6,mtime=0))
(site/"world159-preview.html").write_text(html)
hook='''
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
 if(candidate){assert.equal(start.ready,true);assert.ok(Math.abs(full.gameMs-full.fullMs)<30);assert.equal(full.assets.active,0);assert.equal(full.assets.queued,0);assert.equal(full.preload.requested,mobile?8:0);assert.equal(full.preload.prepared,mobile?8:0);assert.equal(full.preload.attached,mobile?8:0);assert.equal(full.preload.failed,0)}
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
 const stats={device,variant,coastal,terrain,preload:full.preload,marks:full.marks,startMs:start.gameMs,fullMs:full.fullMs,frames:gaps.length,fps:1000/(gaps.reduce((a,b)=>a+b,0)/gaps.length),p50:percentile(gaps,.5),p95:percentile(gaps,.95),cpuP50:percentile(cpu,.5),cpuP95:percentile(cpu,.95),calls:after.calls,triangles:after.triangles,signature:full.signature,adaptive:after.adaptive,ratio:after.ratio,profile:prof.profile,closed:after.closed,skippedRoots:after.skippedRoots,actor:after.actor,camera:after.camera,contextLost:after.contextLost};
 rows.push(stats);fs.writeFileSync('qa-results/performance177.json',JSON.stringify(rows,null,2));console.log('WORLD159 Stage177 PERF',JSON.stringify(stats));assert.equal(after.contextLost,false);
 });
}
await run(true,false);await run(true,true);await run(false,false);await run(false,true);
for(const row of rows){assert.equal(row.signature.hash,'dc1aeeb6');assert.deepEqual(row.signature.overlaps,[0,0,0,0]);assert.equal(row.closed,true);assert.ok(row.skippedRoots>=100);assert.ok(row.triangles<1600000,'walk render unexpectedly expanded');assert.ok(row.calls<900,'walk draw calls unexpectedly expanded');assert.equal(row.ratio,.52);}
for(const [ref,trial] of [[rows[0],rows[1]],[rows[2],rows[3]]]){
 assert.deepEqual(trial.coastal,ref.coastal,"coastal geometry must exactly match");
 assert.deepEqual(trial.terrain,ref.terrain,"terrain geometry must exactly match");
 assert.ok(trial.fullMs<ref.fullMs*.97,"full load must improve by at least 3%");
 assert.ok(trial.fps>=ref.fps*.90,"movement FPS regression");
}
for(const variant of ['baseline','qa'])for(const suffix of ['.js','.js.gz','.html'])fs.rmSync('_site/world159-'+variant+suffix,{force:true});
console.log('STAGE177_RELEASE_QA_PASSED');
""")
print('Stage177 release candidate applied; deploy only after actual movement verification')
