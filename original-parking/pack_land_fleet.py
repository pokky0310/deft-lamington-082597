"""Build each source car land-state asset from the pinned U03 raw CPU capture and U10
source runtime visibility/matrices. No invented cars; no source asset substitution.
Run from repo root, supplying the original U03 data folder and the U10 captured zip directory.
"""
import argparse,copy,gzip,hashlib,json,pathlib,sys
import numpy as np
P=pathlib.Path
p=P(__file__).resolve()
sys.path.insert(0,str(p.parent.parent/'original-capture'))
if not (P(sys.path[0])/'pack_runtime_subtree.py').exists():sys.path.insert(0,str(p.parent.parent.parent/'U03-native-work/original-capture'))
from pack_runtime_subtree import Packer
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
a=argparse.ArgumentParser();a.add_argument('capture',type=P);a.add_argument('land',type=P);a.add_argument('output',type=P);a.add_argument('catalog',type=P);args=a.parse_args()
raw=json.loads(gzip.decompress(args.land.read_bytes()) if args.land.suffix=='.gz' else args.land.read_bytes())
assert raw['schema']=='W159_U10_LAND_SOURCE_1' and raw['sourceHash']=='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4'
assert len(raw['catalog'])==27 and len(raw['rows'])==27
original=json.loads((args.capture/'scene-manifest.json').read_text());assert original['baseline']=='WORLD159 Stage207 mobile'
nodes=original['nodes'];root=original['carRoot']
def path_node(path):
 u=root
 for i in path:u=nodes[u]['children'][i]
 return u
rows=[]
for car,snapshot in zip(raw['catalog'],raw['rows']):
 assert car['id']==snapshot['id'] and snapshot['available']==car['available'] and car['available']
 pack=Packer(args.capture);n=pack.src['nodes'];kept={root};paint=set();meshCount=0;materials={}
 for record in snapshot['nodes']:
  uid=path_node(record['path']);a=n[uid];g=original['geometries'].get(a.get('geometry'))
  assert (a['name'],a['type'],g['attributes']['position']['count'] if g else 0,g['index']['count'] if g and g['index'] else 0)==(record['name'],record['type'],record['positionCount'],record['indexCount']), (car['id'],record['path'])
  a['matrix']=record['matrix'];a['visible']=True;kept.add(uid)
  if g:
   meshCount+=1
   assert len(record['materials'])==len(a.get('materials',[])), (car['id'],uid)
   for mid,m in zip(a['materials'],record['materials']):
    if m['paint'] and (car['id']=='concept' or m['name']!='Paint 1 Carmine'):paint.add(mid)
    if m['rgb'] is not None:
     if mid in materials:assert materials[mid]==m['rgb'], (car['id'],mid)
     materials[mid]=m['rgb']
   if record['instanceCount'] and 'instanceCount' in a:assert record['instanceCount']==a['instanceCount']
 for mid,rgb in materials.items():pack.src['materials'][mid]['properties']['color']={'colorLinear':rgb}
 for uid in kept:n[uid]['children']=[c for c in n[uid]['children'] if c in kept]
 n[root]['visible']=True
 # The source snapshot root was intentionally at identity. Parent transforms are retained.
 dest=args.output/(car['id']+'.glb');pack.finish(root,dest,True)
 binding=dest.with_suffix('.binding.json');check=json.loads(binding.read_text());assert len(check['nodes'])==len(kept) and {x['uuid'] for x in check['nodes']}==kept
 # Record source material UUID, used in an editor-generated paint target map.
 dims=car['dimensions']
 rows.append({'id':car['id'],'label':car['name'],'available':car['available'],'parking':car['id']!='arc','groundMin':snapshot['min'],'nodeCount':len(kept),'meshCount':meshCount,'paintMaterialNames':[pack.src['materials'][mid]['name'] or mid for mid in sorted(paint)],'glbSha':sha(dest),'bindingSha':sha(binding),'bytes':dest.stat().st_size,'triangles':pack.primitive_triangles,'warnings':len(pack.warn),'length':dims[0] if dims else 4.55,'width':dims[1] if dims else 1.88})
args.catalog.parent.mkdir(parents=True,exist_ok=True)
args.catalog.write_text(json.dumps({'schema':'W159_U10_FLEET_1','sourceSha':raw['sourceHash'],'cars':rows,'palette':['#f0f3f8','#2f66af','#ad3243','#303947','#e0b359','#359481','#9154a0']},ensure_ascii=False,separators=(',',':'))+'\n')
print('U10_FLEET_PACK_PASS',len(rows),'cars',sum(x['nodeCount'] for x in rows),'nodes',sum(x['bytes'] for x in rows),'bytes')
