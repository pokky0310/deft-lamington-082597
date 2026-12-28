"""Extract original WORLD107 mesh data/instance matrices from the existing U03 capture."""
import pathlib,json,struct,gzip,hashlib
root=pathlib.Path(__file__).resolve().parents[1]
src=root.parent/'U03-native-work/captured/data';d=json.loads((src/'scene-manifest.json').read_bytes())
target=root/'unity/Assets/Resources/World159/U09'
n=next(n for n in d['nodes'].values() if n['name']=='WORLD107 marine ecology')
models=[];batches=[];roles={}
def read(a):
 if a is None:return []
 b=a['data']; fmt={'Float32Array':'f','Uint16Array':'H','Uint32Array':'I','Uint8Array':'B'}[b['type']]
 with (src/b['file']).open('rb') as h:h.seek(b['offset']);x=h.read(b['bytes'])
 assert len(x)==b['bytes'];return list(struct.unpack('<'+str(b['length'])+fmt,x))
def mesh(uid,role):
 obj=d['nodes'][uid];geo=d['geometries'][obj['geometry']];mat=d['materials'][obj['materials'][0]]['properties']
 pos=read(geo['attributes']['position']);normal=read(geo['attributes']['normal']);col=read(geo['attributes'].get('color'))
 indices=read(geo['index']) or list(range(len(pos)//3))
 assert len(pos)==len(normal) and len(pos)%3==0 and len(indices)%3==0 and (not col or len(col)==len(pos))
 return dict(role=role,sourceGeometry=geo['uuid'],sourceNode=uid,positions=pos,normals=normal,colors=col,indices=indices,tint=mat['color']['colorLinear'],emissive=mat.get('emissive',{}).get('colorLinear',[0,0,0]),emissiveIntensity=mat.get('emissiveIntensity',0),roughness=mat['roughness'])
for uid in n['children'][:12]:
 obj=d['nodes'][uid];models.append(mesh(uid,obj['name']))
for uid in n['children'][12:]:
 grp=d['nodes'][uid];assert grp['matrixWorld']==[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
 for cid in grp['children']:
  obj=d['nodes'][cid];role=obj['name']
  if role not in roles:
   roles[role]=len(models);models.append(mesh(cid,role))
  else:
   orig=models[roles[role]];check=mesh(cid,role)
   assert all(orig[k]==check[k] for k in ('positions','normals','indices','tint','colors','emissive','emissiveIntensity')),(role,'geometry mismatch')
  mat=read(obj['instanceMatrix']);assert len(mat)==obj['instanceCount']*16
  batches.append(dict(area=grp['name'].removesuffix(' reef'),model=roles[role],count=obj['instanceCount'],sourceNode=cid,matrices=mat))
result=dict(schema='W159_MARINE_MESH_1',models=models,batches=batches)
data=json.dumps(result,ensure_ascii=False,separators=(',',':')).encode();target.mkdir(parents=True,exist_ok=True)
(target/'marine-meshes.bytes').write_bytes(gzip.compress(data,mtime=0))
(root/'source/mesh-data.json').write_bytes(data)
print('mesh models',len(models),'fish models',12,'decor batches',len(batches),'decor instances',sum(x['count'] for x in batches),'verts',sum(len(x['positions'])//3 for x in models),'tris',sum(len(x['indices'])//3 for x in models))
print('source mesh compressed', (target/'marine-meshes.bytes').stat().st_size)
