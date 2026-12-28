"""Keep the original large terrain asset intact. Export only its SouthCliffTerrain
for departure, plus the original remaining terrain subtree as a deferred asset."""
import pathlib,json,sys,hashlib
P=pathlib.Path
p=P(__file__).resolve();sys.path.insert(0,str(p.parent.parent/'original-capture'))
if not (P(sys.path[0])/'pack_runtime_subtree.py').exists():sys.path.insert(0,str(p.parent.parent.parent/'U03-native-work/original-capture'))
from pack_runtime_subtree import Packer
capture,assets=map(P,sys.argv[1:]);target=assets/'OriginalSouthCliffTerrain.glb'
src=json.loads((capture/'scene-manifest.json').read_text());ns=src['nodes'];uid=next(x for x,n in ns.items() if n['name']=='WORLD143_SouthCliffTerrain');root=ns[uid]['parent']
assert ns[root]['name']=='World29_GroupedCompactMountains' and ns[uid]['matrix']==ns[uid]['matrixWorld']
p=Packer(capture);p.finish(uid,target,False)
rest=assets/'OriginalDeferredMountains.glb';p=Packer(capture);p.src['nodes'][root]['children'].remove(uid);p.finish(root,rest,False)
orig=assets/'007_World29_GroupedCompactMountains.glb'
def ids(path):return {r['uuid'] for r in json.loads(path.with_suffix('.binding.json').read_text())['nodes']}
assert ids(target).isdisjoint(ids(rest)) and ids(target)|ids(rest)==ids(orig)
def record(p):
 return {'filename':p.name,'bytes':p.stat().st_size,'nodes':len(ids(p)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bindingSha256':hashlib.sha256(p.with_suffix('.binding.json').read_bytes()).hexdigest()}
report={'source':record(orig),'core':record(target),'deferred':record(rest),'scope':'Exact disjoint source UUID coverage; no mesh decimation.'}
(assets/'u05-terrain-split.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
