"""Bind independent original runtime traces to the prior original mesh inventory.
Water grid is an exact sample of ZQ, not a new ocean or a reconstructed level.
"""
import json, pathlib, struct, gzip,sys
P=pathlib.Path; capture,packed,resources,tests=map(P,sys.argv[1:5]);resources.mkdir(parents=True,exist_ok=True);tests.mkdir(parents=True,exist_ok=True)
d=json.loads((capture/'morph.json').read_text())
paths=json.loads((packed/'nexus-paths.json').read_text());origin=d['paths']
assert [(r['path'],r['type'],r['name']) for r in paths]==[(r['path'],r['type'],r['name']) for r in origin]
by={tuple(r['path']):i for i,r in enumerate(paths)}
roles={ (0,):'assembly',(0,3):'nose',(0,28,54):'aero',(0,28,79,0):'noseLeft',(0,28,79,1):'noseRight',(0,28,79,2):'lance',(0,28,79,3):'intake',(0,28,79,4):'keel'}
for side,base in [('L',4),('R',16)]:
 for j,name in enumerate(['shoulder','wing','foil','fin','jet','hatch']):roles[(0,base+j)]=name+side
for i in range(7):roles[(0,29+i)]='spine'+str(i)
for i in range(2):
 roles[(0,37+i)]='pivot'+str(i);roles[(0,37+i,0)]='spin'+str(i);roles[(0,37+i,0,0)]='band'+str(i);roles[(0,37+i,0,1)]='rail'+str(i)
dyn={i for i in range(len(paths)) if any(any(f['nodes'][i][k]!=d['frames'][0]['nodes'][i][k] for k in ['p','q','s','v']) for f in d['frames'])}
assert dyn=={by[p] for p,r in roles.items() if not r.startswith('band')},(dyn,len(roles))
def flat(n):return [*n['p'],*n['q'],*n['s'],n['v']]
def roundf(v):
 if isinstance(v,float):return round(v,10)
 if isinstance(v,list):return [roundf(x) for x in v]
 if isinstance(v,dict):return {k:roundf(x) for k,x in v.items()}
 return v
nodes=[dict(role=role,uuid=paths[by[path]]['uuid'],path='/'.join(map(str,path)),rest=flat(origin[by[path]]),capturePosition=paths[by[path]]['p']) for path,role in roles.items()]
# JsonUtility needs a flat numeric array and a separate bool; no mixed-type arrays.
for row in nodes:
 row['visible']=row['rest'].pop()
config={'schema':'W159_NEXUS_MORPH_1','duration':d['duration'],'radius':d['radius'],'sourceRoot':paths[0]['uuid'],'nodeCount':len(paths),'nodes':nodes}
(resources/'nexus-rig.json').write_text(json.dumps(roundf(config),ensure_ascii=False,separators=(',',':')))
oracle={'frames':[dict(target=f['target'],park=f['park'],dt=f['dt'],state=f['state'],poses=[flat(f['nodes'][by[p]]) for p in roles]) for f in d['frames']]}
(tests/'morph-oracle.json').write_text(json.dumps(roundf(oracle),separators=(',',':')))
w=d['water']
raw=bytearray(struct.pack('<4siiidd',b'W07W',w['cols'],w['rows'],w['step'],w['x0'],w['z0']))
for cell in w['cells']:
 if cell is None:raw+=struct.pack('<HH',65535,65535)
 else:
  surface,depth=cell;assert 0<=surface<65535 and 0<=depth<65535
  raw+=struct.pack('<HH',surface,depth)
(resources/'water-grid.bytes').write_bytes(gzip.compress(raw,mtime=0))
proof={'coordinates':'original source X/Z, meters; surface and depth quantized millimeters; 65535=dry','sampling':'8m grid; require all four neighboring samples to be wet; hull checks center + original four corners','waterCols':w['cols'],'waterRows':w['rows'],'x0':w['x0'],'z0':w['z0'],'step':w['step'],'wetSamples':sum(c is not None for c in w['cells']),'animatedTransforms':len(dyn),'meshProfiles':2,'frames':len(d['frames']),'sourceNodes':len(paths),'waterScope':'main coastal/river/lake area, not all distant or underground zones'}
(resources/'morph-proof.json').write_text(json.dumps(proof,indent=2))
print(proof)
