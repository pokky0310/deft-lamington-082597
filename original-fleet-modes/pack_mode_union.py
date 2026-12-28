"""Pack UUID-bound original visual state unions. Never infer an absent source asset."""
import argparse,base64,gzip,hashlib,json,math,pathlib,re,sys
from collections import defaultdict
import numpy as np
P=pathlib.Path
sys.path.insert(0,str(P(__file__).resolve().parent.parent/'original-capture'))
from pack_runtime_subtree import Packer
SOURCE='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4'
def read(p):return json.loads(gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes())
def write(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,separators=(',',':'),ensure_ascii=False,allow_nan=False)+'\n')
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(a,msg):
 if not a:raise ValueError(msg)
def floats(a,n,label):
 check(isinstance(a,list) and len(a)==n and all(isinstance(v,(int,float)) and math.isfinite(v) for v in a),label)
 return a
def pack_car(src,dest,car):
 cid=car['id'];check(re.fullmatch('[a-z0-9-]+',cid),'bad vehicle id')
 snap=read(src/(cid+'.json.gz'));raw=src/'raw'/cid
 source=read(raw/'scene-manifest.json');nodes=source['nodes'];root=snap['root']
 check(source['baseline']=='WORLD159 Stage207 mobile' and source['carRoot']==root and root in nodes and len(nodes)==snap['unionNodes'],cid+' union mismatch')
 ids=list(nodes);index={u:i for i,u in enumerate(ids)}
 variants=defaultdict(set);parent_changes=set();weight_changes=set();appearance_changes=set();instance_changes=set();dynamic_missing=set()
 first_nodes={};tracks=defaultdict(list);first=snap['frames'][0]
 check(first['mode']=='land' and first['t']==0,cid+' missing initial land')
 first_visible={n['uuid'] for n in first['nodes']}
 check({u for u,row in nodes.items() if row['visible'] and u!=root}==first_visible,cid+' initial visibility differs')
 for frame in snap['frames']:
  t=frame['t'];check(math.isfinite(t) and t>=0,cid+' invalid time');track=tracks[frame['mode']]
  check(not track or t>track[-1]['t'],cid+' nonstrict timestamps')
  seen={root};poses=[]
  for rec in frame['nodes']:
   u=rec['uuid'];parent=rec['parent'];check(u in index and u not in seen and parent in seen,cid+' missing or duplicated hierarchy')
   seen.add(u);original=nodes[u];g=rec.get('geometry')
   check((rec['name'],rec['type'])==(original['name'],original['type']),cid+' original node identity changed')
   if g:
    check(original.get('geometry') in source['geometries'],cid+' missing source geometry')
    variants[u].add(g['key'])
    if g['key']==original['geometry']:
     original_g=source['geometries'][g['key']]
     check(g['positionCount']==original_g['attributes']['position']['count'] and g['indexCount']==(original_g['index']['count'] if original_g['index'] else 0),cid+' geometry cardinality changed')
    if g.get('dynamic') and (g['dynamic'] not in snap['dynamic'] or snap['dynamic'][g['dynamic']].get('omitted')):dynamic_missing.add(u)
   if original.get('parent')!=parent:parent_changes.add(u)
   p=floats(rec['position'],3,cid+' p');q=floats(rec['rotation'],4,cid+' q');s=floats(rec['scale'],3,cid+' s')
   check(abs(sum(x*x for x in q)-1)<1e-3,cid+' non-unit rotation')
   m=np.asarray(floats(rec['matrix'],16,cid+' matrix')).reshape(4,4,order='F')
   check(np.max(np.abs(m[:3,3]-p))<1e-4,cid+' matrix vs position mismatch')
   w=rec.get('weights');a=rec['appearance'];inst=rec['instanceCount']
   if w is not None:floats(w,len(w),cid+' weights')
   if u in first_nodes:
    old=first_nodes[u]
    if old.get('weights')!=w:weight_changes.add(u)
    if old['appearance']!=a:appearance_changes.add(u)
    if old['instanceCount']!=inst:instance_changes.add(u)
   else:first_nodes[u]=rec
   # Compact, indexed frame data retains exact local TRS; frame visibility is the set of pose indices.
   poses.append({'i':index[u],'parent':index[parent],'p':p,'q':q,'s':s,'weights':w,'appearance':a,'geometry':g['key'] if g else None,'dynamic':g.get('dynamic') if g else None,'instanceCount':inst})
  track.append({'t':t,'actual':frame['actual'],'min':frame['min'],'poses':poses})
 expected={'land','air','sea','dive','land-return-air','land-return-sea','land-return-dive'}
 if cid in {'fractal01','aconcept95','morphis01'}:expected|={'bike','land-return-bike'}
 check(set(tracks)==expected,cid+' missing modes')
 check(set(first_nodes)==set(nodes)-{root},cid+' source union has unrelated nodes')
 # Changed bytes remain a separate exact source capture. A Unity deformation application must validate vertex identity.
 dynamic_rows=[]
 for key,v in snap['dynamic'].items():
  if v.get('omitted'):continue
  b=base64.b64decode(v['base64'],validate=True);check(len(b)==v['positionCount']*3*4*(2 if v['normal'] else 1),cid+' dynamic byte count')
  dynamic_rows.append({'key':key,'positionCount':v['positionCount'],'normal':v['normal'],'base64':v['base64']})
 asset=dest/(cid+'.glb')
 pack=Packer(raw);pack.finish(root,asset,True)
 binding=asset.with_suffix('.binding.json');bind=read(binding)
 check(set(x['uuid'] for x in bind['nodes'])==set(ids),cid+' binding count mismatch')
 checks={'parentChanges':len(parent_changes),'geometryVariants':sum(len(v)>1 for v in variants.values()),'morphWeightChanges':len(weight_changes),'appearanceChanges':len(appearance_changes),'instanceCountChanges':len(instance_changes),'dynamicMissing':len(dynamic_missing),'omittedDynamic':snap['counts']['omitted'],'packerWarnings':len(pack.warn)}
 manifest={'schema':'W159_U11_MODE_RIG_1','id':cid,'sourceSha':SOURCE,'root':index[root],'nodes':[{'uuid':u,'nativeName':'W159_'+u.replace('-',''),'visible':nodes[u]['visible'],'geometry':nodes[u].get('geometry'),'parent':index.get(nodes[u].get('parent'),-1)} for u in ids],'tracks':[{'mode':mode,'frames':frames} for mode,frames in tracks.items()],'dynamic':dynamic_rows,'checks':checks,'unityFidelityVerified':False}
 out=dest/(cid+'.rig.json.gz');out.write_bytes(gzip.compress(json.dumps(manifest,separators=(',',':'),allow_nan=False).encode(),compresslevel=6,mtime=0))
 return {'id':cid,'nodes':len(nodes),'frames':sum(map(len,tracks.values())),'modes':len(tracks),'triangles':pack.primitive_triangles,'glbSha':digest(asset),'bindingSha':digest(binding),'rigSha':digest(out),'bytes':asset.stat().st_size,'checks':checks}
def main():
 a=argparse.ArgumentParser();a.add_argument('source',type=P);a.add_argument('output',type=P);opt=a.parse_args()
 catalog=read(opt.source/'catalog.json');check(catalog['schema']=='W159_U11_MODE_SOURCE_2' and catalog['sourceHash']==SOURCE,'invalid source')
 check(len(catalog['catalog'])==27 and all(c['available'] for c in catalog['catalog']),'source catalog incomplete')
 opt.output.mkdir(parents=True,exist_ok=True);rows=[]
 for car in catalog['catalog']:
  row=pack_car(opt.source,opt.output,car);rows.append(row);print('U11_UNION_PACK',json.dumps(row,separators=(',',':')),flush=True)
 write(opt.output/'catalog.json',{'schema':'W159_U11_MODE_UNION_1','sourceSha':SOURCE,'cars':rows,'unityFidelityVerified':False})
 print('U11_UNION_PACK_PASS',len(rows),'cars',sum(r['nodes'] for r in rows),'nodes',sum(r['frames'] for r in rows),'frames')
if __name__=='__main__':main()
