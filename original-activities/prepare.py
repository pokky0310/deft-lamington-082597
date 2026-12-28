"""Package captured source catalog, source geometry, and independent runtime oracle."""
import json,hashlib,struct,pathlib,gzip
from collections import Counter
root=pathlib.Path(__file__).resolve().parents[1]; dest=root/'unity/Assets/Resources/World159/U08'
cap=root/'captured/activities.json'; d=json.loads(cap.read_bytes())
assert d['sourceHash']=='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4'
assert len(d['catalog'])==9 and Counter(x['kind'] for x in d['catalog'])=={'race':4,'mission':5} and len(d['routes'])==6
assert len(d['planes'])==252 and len(d['ships'])==966 and all(x['pose'] for x in d['ships'])
def write(p,data):p.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
# The exact source sampled sea height is constant across all six offshore routes.
surfaces={round(s['pose']['y']-.28,8) for s in d['ships']}
assert len(surfaces)==1
data={k:d[k] for k in ['airport','routes','catalog','counts','sourceHash']}
data['schema']='W159_U08_ACTIVITY_1';data['shipSurface']=surfaces.pop()
write(dest/'activities.json',data)
source=root.parent/'U03-native-work/captured/data'
manifest=json.loads((source/'scene-manifest.json').read_bytes())
n=next(x for x in manifest['nodes'].values() if x['name']=='WORLD58 Dynamic')
meshes=[]
def read(a):
 b=a['data']; f=source/b['file'];size={'Float32Array':4,'Uint16Array':2,'Uint32Array':4}[b['type']];fmt={'Float32Array':'f','Uint16Array':'H','Uint32Array':'I'}[b['type']]
 with f.open('rb') as h:h.seek(b['offset']);x=h.read(b['bytes'])
 assert len(x)==b['length']*size
 return list(struct.unpack('<'+str(b['length'])+fmt,x))
for role,key in zip(['airbody','airwing','airtail','shiphull','shipdeck','shipbridge'],n['children'],strict=True):
 node=manifest['nodes'][key]; g=manifest['geometries'][node['geometry']]; m=manifest['materials'][node['materials'][0]]['properties']
 meshes.append(dict(role=role,sourceGeometry=g['uuid'],sourceNode=key,positions=read(g['attributes']['position']),normals=read(g['attributes']['normal']),uv=read(g['attributes']['uv']),indices=read(g['index']),color=m['color']['colorLinear'],roughness=m['roughness'],metalness=m['metalness']))
write(dest/'vehicle-meshes.json',dict(schema='W159_U08_SOURCE_MESH_1',meshes=meshes))
print('Mesh inventory',[(m['role'],len(m['positions'])//3,len(m['indices'])//3) for m in meshes])
# Arrays hold the independently executed pinned JS outputs; wrap angles verified in C#.
oracle=dict(planes=[[x['id'],x['time']]+[x['pose'][k] for k in ['x','y','z','yaw','bank']]+[x['pose'].get('phase','')] for x in d['planes']],
ships=[[x['id'],x['time']]+[x['pose'][k] for k in ['x','y','z','yaw']] for x in d['ships']])
(root/'original-activities/tests/source-oracle.json.gz').write_bytes(gzip.compress(json.dumps(oracle,separators=(',',':')).encode(),mtime=0))
write(dest/'capture-proof.json',dict(sourceHash=d['sourceHash'],artifactSha256=hashlib.sha256((root/'capture.zip').read_bytes()).hexdigest(),dataSha256=hashlib.sha256(cap.read_bytes()).hexdigest(),race=4,missions=5,planes=252,ships=966,meshVertices=sum(len(m['positions'])//3 for m in meshes),meshTriangles=sum(len(m['indices'])//3 for m in meshes)))
