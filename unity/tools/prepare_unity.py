#!/usr/bin/env python3
"""Port verified native N01 geometry and original Stage207 character data to Unity.
No external avatar generation, no glTF runtime package. Unity data has explicit little-endian schemas.
"""
from pathlib import Path
import base64, gzip, json, hashlib, math, struct, sys, collections
import numpy as np
EXPECTED={"male":"5d9ddf6b178138162e2a3e21b1bd42626be4d735f1d08b1a80f5e93873224e6f", "female":"3d6a2c68484e60aeab4bda863594f3ef2e9faa5c185fe84d7de632580218a681"}
MARKER="0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d"
CLIPS=('idle','start','walk','run','bike','mount','jump')

def write_string(f,s):
 b=s.encode('utf-8');f.write(struct.pack('<H',len(b)));f.write(b)

def read_glb(path):
 b=path.read_bytes(); assert b[:4]==b'glTF'; size,kind=struct.unpack_from('<II',b,12); assert kind==0x4e4f534a
 d=json.loads(b[20:20+size]); n,typ=struct.unpack_from('<II',b,20+size); assert typ==0x004e4942
 bb=memoryview(b)[28+size:28+size+n]
 def acc(i):
  a=d['accessors'][i];v=d['bufferViews'][a['bufferView']];assert 'byteStride' not in v
  dtype={5126:'<f4',5125:'<u4',5121:'u1',5123:'<u2'}[a['componentType']]; dim={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']];res=np.frombuffer(bb,dtype=dtype,count=a['count']*dim,offset=v.get('byteOffset',0)+a.get('byteOffset',0));return res.reshape((-1,dim)) if dim>1 else res
 return d,acc

def house_data(n01,out):
 d,acc=read_glb(n01/'house_batched.glb'); inv=json.loads((n01/'inventory.json').read_text());assert inv['source_gzip_sha256']=='3ece61cc7a1546cb1bcfd8663fe15dd167bbcb202aea454ce9fa8c2864461828'
 assert len(d['meshes'])==260 and inv['render_triangles']==2825291
 groups=[];all_tri=0; wide=0
 for node in d['nodes']:
  p=d['meshes'][node['mesh']]['primitives'][0]; pos=acc(p['attributes']['POSITION']).copy();color=acc(p['attributes']['COLOR_0']);ix=acc(p['indices']).reshape(-1,3).copy();origin=np.array(node['translation'],dtype='<f4')
  # Godot RH +Y -> Unity LH +Y, horizontal Z reflected. Flip winding to maintain normal direction.
  pos[:,2]*=-1;origin[2]*=-1;ix=ix[:,[0,2,1]].astype('<u4');assert len(color)==len(pos) and ix.max()<len(pos) and np.isfinite(pos).all();all_tri+=len(ix)
  wide+=len(pos)>65535;groups.append((node['name'],int(p['material']),origin,pos,color,ix))
 assert all_tri==inv['render_triangles']
 # Exact converted source collision triangles; remove only zero-area/near-degenerate ones, then index unique positions.
 colliders=[];removed=0
 for name in ('walk_faces','wall_faces'):
  pp=np.fromfile(n01/(name+'.bin'),dtype='<f4').reshape(-1,3,3); pp[:,:,2]*=-1; pp=pp[:,[0,2,1],:]; cross=np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]);valid=np.einsum('ij,ij->i',cross,cross)>1e-14;removed+=int((~valid).sum()); pp=pp[valid]
  uv,inds=np.unique(pp.reshape(-1,3),axis=0,return_inverse=True);inds=inds.astype('<u4').reshape(-1,3);assert len(inds)>0;colliders.append((name,uv.astype('<f4'),inds))
 boxes=json.loads((n01/'collision_boxes.json').read_text());
 with (out/'house.w159house').open('wb') as f:
  f.write(b'W159H001');f.write(struct.pack('<III',len(groups),len(colliders),len(boxes)))
  for name,mat,origin,pos,color,ix in groups:
   write_string(f,name);f.write(struct.pack('<BII',mat,len(pos),ix.size));f.write(origin.astype('<f4').tobytes());f.write(pos.astype('<f4').tobytes());f.write(color.astype('u1').tobytes());f.write(ix.tobytes())
  for name,verts,idx in colliders:
   write_string(f,name);f.write(struct.pack('<II',len(verts),idx.size));f.write(verts.tobytes());f.write(idx.tobytes())
  for b in boxes:
   lo=np.array(b['min'],dtype='<f4');hi=np.array(b['max'],dtype='<f4');lo[2],hi[2]=-hi[2],-lo[2];write_string(f,b['name']);f.write(lo.tobytes());f.write(hi.tobytes())
 return {'source_native_inventory':inv,'batches':len(groups),'triangles':all_tri,'32_bit_index_batches':wide,'collision_meshes':[{ 'name':x[0], 'vertices':len(x[1]), 'triangles':len(x[2]) } for x in colliders],'degenerate_collision_triangles_removed':removed,'collision_boxes':len(boxes),'sha256':hashlib.sha256((out/'house.w159house').read_bytes()).hexdigest(),'bytes':(out/'house.w159house').stat().st_size}

def avatar_data(src,out,gender):
 gz=src.read_bytes(); assert hashlib.sha256(gz).hexdigest()==EXPECTED[gender],f'{gender} source hash mismatch'
 m=json.loads(gzip.decompress(gz)); faces=np.array(m['faces'],dtype='<u4');nv=int(m['nv']);assert faces.ndim==2 and faces.shape[1]==3 and faces.max()<nv
 uv=np.frombuffer(base64.b64decode(m['uv']),'<f4').reshape(-1,2);ix=faces.flatten();assert len(uv)==len(ix)
 # UV seams remain distinct. Deduplicate exact (original vertex ID, U, V) tuple.
 keys=np.zeros(len(ix),dtype=[('i','<u4'),('u','<f4'),('v','<f4')]);keys['i']=ix;keys['u']=uv[:,0];keys['v']=uv[:,1];uniq,indices=np.unique(keys,return_inverse=True)
 mapped=indices.reshape(-1,3)[:,[0,2,1]].astype('<u4');mapid=uniq['i'].astype('<u4');uv_out=np.stack([uniq['u'],uniq['v']],axis=1).astype('<f4')
 # glTF/Three texture coordinates use conventional bottom-left in this original mesh; keep exact UV.
 errors={};fbytes=out/f'avatar_{gender}.bytes'
 with fbytes.open('wb') as f:
  f.write(b'W159A001');f.write(struct.pack('<IIII',nv,len(mapid),mapped.size,len(CLIPS)));f.write(mapid.tobytes());f.write(uv_out.tobytes());f.write(mapped.tobytes())
  for clip in CLIPS:
   count=m['counts'][clip]; a=np.frombuffer(base64.b64decode(m['frames'][clip]),'<f4').reshape(count,nv,3).copy();assert np.isfinite(a).all();
   # Reflect X instead of Z so original forward +Z remains character forward. Original size x2 retained.
   a[:,:,0]*=-1;a*=2;lo=a.min((0,1));hi=a.max((0,1));step=np.maximum((hi-lo)/65535,1e-12).astype('<f4'); q=np.rint((a-lo)/step).clip(0,65535).astype('<u2'); err=float(np.max(np.abs(q.astype('f4')*step+lo-a)));assert err<.0001,err
   errors[clip]=err;write_string(f,clip);f.write(struct.pack('<If',count,30.0 if clip=='jump' else 15.0));f.write(lo.astype('<f4').tobytes());f.write(step.tobytes());f.write(q.tobytes())
 tex=base64.b64decode(m['texture']); assert tex[:2]==b'\xff\xd8';(out/f'avatar_{gender}_tex.jpg').write_bytes(tex)
 return {'source_sha256':EXPECTED[gender],'source_vertices':nv,'triangles':len(faces),'source_corners':len(ix),'unity_seam_vertices':len(mapid),'clips':{k:m['counts'][k] for k in CLIPS},'max_coordinate_quantization_error_m':max(errors.values()),'clip_errors_m':errors,'animation_bytes':fbytes.stat().st_size,'animation_sha256':hashlib.sha256(fbytes.read_bytes()).hexdigest(),'texture_sha256':hashlib.sha256(tex).hexdigest()}

def main():
 n01=Path(sys.argv[1]);src=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(parents=True,exist_ok=True)
 info={'project':'WORLD159 Unity U01','stage207_html_sha256':MARKER,'house':house_data(n01,out),'avatars':{g:avatar_data(src/f'human_{g}.json.gz',out,g) for g in EXPECTED},'limitations':'Unity Editor runtime unverified. Static original N01 proxy, not full Stage207 runtime changes; lighting approximate; no cars or interactive doors yet.'}
 (out/'migration_inventory.json').write_text(json.dumps(info,indent=2,ensure_ascii=False));print(json.dumps(info,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
