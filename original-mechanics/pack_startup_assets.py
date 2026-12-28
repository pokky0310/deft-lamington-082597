#!/usr/bin/env python3
"""Startup variants of the exact captured visual assets. Keep original visible nodes
and the B2/B3/B4 storage/elevator elements required in the first native play slice.
All hidden source variants remain in the complete U03/U04 archive.
"""
import argparse,json,pathlib,hashlib,sys
P=pathlib.Path
p=P(__file__).resolve();sys.path.insert(0,str(p.parent.parent/'original-capture'))
if not (P(sys.path[0])/'pack_runtime_subtree.py').exists():sys.path.insert(0,str(p.parent.parent.parent/'U03-native-work/original-capture'))
from pack_runtime_subtree import Packer
a=argparse.ArgumentParser();a.add_argument('capture',type=P);a.add_argument('extra',type=P);a.add_argument('u03',type=P);q=a.parse_args()
source=json.loads((q.capture/'scene-manifest.json').read_text());n=source['nodes']
index=json.loads((q.extra/'native-scene-index.json').read_text());assets=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def actual_visible(uid,on=True):
 row=n[uid];on=on and row['visible']
 if not on:return set()
 return {uid}|set().union(*(actual_visible(x,on) for x in row['children']))
def create(root,name,reset,keep_hidden,original):
 p=Packer(q.capture);nodes=p.src['nodes'];kept=set()
 def prune(x,force=False):
  row=nodes[x];force=force or row['name'] in keep_hidden
  kept.add(x);row['children']=[c for c in row['children'] if force or nodes[c]['visible'] or nodes[c]['name'] in keep_hidden]
  for c in row['children']:prune(c,force)
 prune(root)
 assert actual_visible(root)<=kept
 target=q.extra/(name+'.glb');p.finish(root,target,reset)
 b=target.with_suffix('.binding.json');assert {v['uuid'] for v in json.loads(b.read_text())['nodes']}==kept
 return {'filename':target.name,'nodes':len(kept),'sourceVisibleNodes':len(actual_visible(root)),'originalNodes':len(json.loads(original.with_suffix('.binding.json').read_text())['nodes']),'originalBytes':original.stat().st_size,'bytes':target.stat().st_size,'sha256':sha(target),'bindingSha256':sha(b),'instances':p.instance_count,'warnings':len(p.warn),'scope':'Exact source startup visibility; hidden alternatives remain in full archive.'}
assets.append(create(source['carRoot'],'OriginalStartupCar',True,set(),q.u03/'OriginalRuntimeVehicles.glb'))
assets.append(create(source['scenes'][4]['root'],'OriginalStartupGarage',False,{'Passenger lift / 1F B1 B2 B3','Suspended elevator cradle / stays in shaft','Grating lift and shuttle'},q.extra/'OriginalGarageScene.glb'))
deferred=[]
garage_root=source['scenes'][4]['root']
for floor,level in (('B2',-12),('B3',-20),('B4',-28)):
    ids=[x for x in n[garage_root]['children'] if n[x]['name']==floor+' storage deck']
    assert len(ids)==1
    d=create(ids[0],'OriginalGarage'+floor,False,{floor+' storage deck'},q.extra/'OriginalGarageScene.glb')
    d['level']=level;d['sourceRoot']=ids[0];d['originalNodes']=d['nodes'];d.pop('originalBytes',None);d['scope']='Original hidden storage-deck source subtree; load and activate only for the selected floor.';deferred.append(d)
index['deferredDeckAssets']=deferred
index['startupAssets']=assets;index['startupCarAsset']=assets[0]['filename'];index['startupGarageAsset']=assets[1]['filename'];index['startupCarNodes']=assets[0]['nodes'];index['startupGarageNodes']=assets[1]['nodes']
(q.extra/'native-scene-index.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({"startup":assets,"deferred":deferred},indent=2))
