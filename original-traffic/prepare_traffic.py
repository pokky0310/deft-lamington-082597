"""Convert pinned original Stage207 traffic registry into Unity serializable data.
Signal geometry IDs are from the separately captured *original* mesh inventory,
matched by name and exact world position (runtime UUIDs are random).
"""
import json,math,sys,pathlib
source,manifest,binding,out=map(pathlib.Path,sys.argv[1:5])
d=json.loads(source.read_text()); nodes=json.loads(manifest.read_text())['nodes']; included={n['uuid'] for n in json.loads(binding.read_text())['nodes']}
d['sourceSha']='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4'
roots=[n for n in nodes.values() if n.get('name','').startswith('Signal 西地区') or n.get('name')=='WORLD104 東街区信号']
for a in d['approaches']:
    matches=[n for n in roots if math.hypot(n['position'][0]-a['x'],n['position'][2]-a['z'])<1e-6]
    assert len(matches)==1,(a['id'],len(matches))
    n=matches[0];a['root']=n['uuid'];a['lamps']=n['children'][-3:]
    assert all(uid in included for uid in [a['root'],*a['lamps']]),a['id']
    assert all(nodes[uid]['type']=='Mesh' for uid in a['lamps'])
d['sourceStops']=sum(len(r['stops']) for r in d['routes'])
# Original 12 west loops contain no stop binding. Derive the missing binding from
# the original approach stop-line plane, left-hand lane and same source direction.
added=0
for r in d['routes'][:12]:
    assert not r['stops']
    for a in d['approaches'][:24]:
        for p,q in zip(r['points'],r['points'][1:]):
            dx=q['x']-p['x'];dz=q['z']-p['z'];dist=q['s']-p['s']
            if (dx*a['dx']+dz*a['dz'])/dist<.97: continue
            vp=(p['x']-a['x'])*a['dx']+(p['z']-a['z'])*a['dz']
            vq=(q['x']-a['x'])*a['dx']+(q['z']-a['z'])*a['dz']
            if not (vp<=0<vq):continue
            t=-vp/(vq-vp);x=p['x']+dx*t;z=p['z']+dz*t
            lateral=(x-a['x'])*a['dz']-(z-a['z'])*a['dx']
            if abs(lateral-.21*a['width'])>.5: continue
            r['stops'].append(dict(s=p['s']+t*dist,clear=2*a['setback']+2.4,key='west:'+str(a['signal']),approach=a['id']))
            added+=1;break
    r['stops'].sort(key=lambda s:s['s'])
d['addedWestStops']=added
d['map']['shore']=[dict(x=p[0],z=p[1]) for p in d['map']['shore']]
# Only fields needed by native map. Avoid unsupported nested heterogeneous source metadata.
d['map']['plots']=[{k:p[k] for k in ['x','z','w','d','kind'] if k in p} for p in d['map']['plots'] if all(isinstance(p.get(k),(float,int)) and math.isfinite(p[k]) for k in ['x','z','w','d'])]
d['map']['markers']=[{k:p[k] for k in ['id','name','x','z','label','color'] if k in p} for p in d['map']['markers'] if all(isinstance(p.get(k),(float,int)) and math.isfinite(p[k]) for k in ['x','z'])]
def tidy(x):
    if isinstance(x,float):return round(x,8)
    if isinstance(x,list):return [tidy(v) for v in x]
    if isinstance(x,dict):return {k:tidy(v) for k,v in x.items()}
    return x
d=tidy(d)
out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')))
print('source signals',len(d['signals']),'signal mesh binding',len(d['approaches'])*3,'route count',len(d['routes']),'source stop count',d['sourceStops'],'new stop count',added,'map', {k:len(v) for k,v in d['map'].items()},'size',out.stat().st_size)
print('per route stops',[(r['id'],len(r['stops'])) for r in d['routes']])
