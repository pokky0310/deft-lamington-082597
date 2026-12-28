"""Losslessly move identical PNG payloads out of per-car GLBs into a shared
relative URI pool. The GLB stays a valid glTF2 binary with exact geometry.
"""
import hashlib,json,pathlib,struct,sys
P=pathlib.Path
folder=P(sys.argv[1]);catalog=P(sys.argv[2]);pool=folder/'Textures';pool.mkdir(exist_ok=True)
manifest=json.loads(catalog.read_text());rows={x['id']:x for x in manifest['cars']}
before=0;after=0;total_texture=0;pool_hash={}
for path in sorted(folder.glob('*.glb')):
 raw=path.read_bytes();before+=len(raw);size=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+size]);payload=raw[28+size:]
 if not doc.get('images'):
  after+=len(raw);continue
 # Packer creates independent bufferViews for each PNG. No accessor shares them.
 used=set()
 for img in doc['images']:
  if 'bufferView' not in img:continue
  view=img.pop('bufferView');used.add(view);v=doc['bufferViews'][view];begin=v.get('byteOffset',0)
  data=payload[begin:begin+v['byteLength']];assert data[:8]==b'\x89PNG\r\n\x1a\n'
  digest=hashlib.sha256(data).hexdigest();target=pool/(digest+'.png')
  if target.exists():assert target.read_bytes()==data
  else:target.write_bytes(data)
  img['uri']='Textures/'+target.name
  pool_hash[digest]=len(data);total_texture+=len(data)
 assert not any(a.get('bufferView') in used or any(a.get('sparse',{}).get(k,{}).get('bufferView') in used for k in ['indices','values']) for a in doc.get('accessors',[]))
 original_views=doc['bufferViews'];new=bytearray();views=[];mapping={}
 for i,v in enumerate(doc['bufferViews']):
  if i in used:continue
  while len(new)%4:new.append(0)
  start=v.get('byteOffset',0);data=payload[start:start+v['byteLength']]
  mapping[i]=len(views);views.append(dict(v,byteOffset=len(new)));new.extend(data)
 doc['bufferViews']=views
 for a in doc.get('accessors',[]):
  if 'bufferView' in a:a['bufferView']=mapping[a['bufferView']]
  for key in ['indices','values']:
   if key in a.get('sparse',{}):a['sparse'][key]['bufferView']=mapping[a['sparse'][key]['bufferView']]
 doc['buffers'][0]['byteLength']=len(new)
 b=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode();b+=b' '*((-len(b))%4);new.extend(b'\0'*((-len(new))%4))
 result=struct.pack('<4sII',b'glTF',2,12+8+len(b)+8+len(new))+struct.pack('<I4s',len(b),b'JSON')+b+struct.pack('<I4s',len(new),b'BIN\0')+new
 # Exact per-view bytes of every original geometry buffer remain identical.
 for i,j in mapping.items():
  m=views[j];orig=original_views[i];a=orig.get('byteOffset',0);b=m['byteOffset'];assert bytes(new[b:b+m['byteLength']])==payload[a:a+orig['byteLength']]
 path.write_bytes(result);after+=len(result)
 row=rows[path.stem];row['bytes']=len(result);row['glbSha']=hashlib.sha256(result).hexdigest()
manifest['sharedTextures']=[{'file':'Textures/'+x+'.png','sha256':x,'bytes':v} for x,v in sorted(pool_hash.items())]
manifest['fleetEmbeddedBytes']=before;manifest['fleetSharedBytes']=after+sum(pool_hash.values())
catalog.write_text(json.dumps(manifest,ensure_ascii=False,separators=(',',':'))+'\n')
print('U10_LOSSLESS_TEXTURE_POOL',len(pool_hash),'unique textures',total_texture,'original embedded PNG bytes',sum(pool_hash.values()),'unique PNG bytes','fleet bytes',before,'->',manifest['fleetSharedBytes'])
