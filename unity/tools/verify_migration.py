#!/usr/bin/env python3
"""Independent data verification against pinned source inputs. Does not exercise Unity APIs."""
from pathlib import Path
import base64,gzip,hashlib,json,struct,sys
import numpy as np
from prepare_unity import read_glb,EXPECTED,CLIPS
class Reader:
 def __init__(self,p):self.b=p.read_bytes();self.pos=0
 def take(self,n):assert n>=0 and self.pos+n<=len(self.b),'truncated';b=self.b[self.pos:self.pos+n];self.pos+=n;return b
 def vals(self,fmt):return struct.unpack('<'+fmt,self.take(struct.calcsize('<'+fmt)))
 def name(self):return self.take(self.vals('H')[0]).decode()
 def array(self,dtype,n,shape=None):a=np.frombuffer(self.take(np.dtype(dtype).itemsize*n),dtype);return a.reshape(shape) if shape else a
 def done(self):assert self.pos==len(self.b)
def check_house(src,out):
 d,acc=read_glb(src/'house_batched.glb');r=Reader(out/'house.w159house');assert r.take(8)==b'W159H001';nb,nc,nx=r.vals('III');assert nb==len(d['nodes'])==260 and nc==2 and nx==122;tri=0
 for node in d['nodes']:
  p=d['meshes'][node['mesh']]['primitives'][0];assert r.name()==node['name'];m,n,k=r.vals('BII');assert m==p['material'];origin=r.array('<f4',3);verts=r.array('<f4',3*n,(-1,3));color=r.array('u1',4*n,(-1,4));ind=r.array('<u4',k,(-1,3));
  assert np.array_equal(origin,np.array(node['translation'],dtype='<f4')*[1,1,-1]);assert np.array_equal(verts,acc(p['attributes']['POSITION'])*[1,1,-1]);assert np.array_equal(color,acc(p['attributes']['COLOR_0']));assert np.array_equal(ind,acc(p['indices']).reshape(-1,3)[:,[0,2,1]]);tri+=len(ind)
 col=[]
 for name in ['walk_faces','wall_faces']:
  assert r.name()==name; n,k=r.vals('II');verts=r.array('<f4',3*n,(-1,3));idx=r.array('<u4',k,(-1,3));assert idx.max()<len(verts);original=np.fromfile(src/(name+'.bin'),'<f4').reshape(-1,3,3);original=original[:,[0,2,1],:]*[1,1,-1];cross=np.cross(original[:,1]-original[:,0],original[:,2]-original[:,0]);valid=np.einsum('ij,ij->i',cross,cross)>1e-14
  assert np.array_equal(verts[idx],original[valid]);col.append({'name':name,'triangles':len(idx)})
 for box in json.loads((src/'collision_boxes.json').read_text()):
  assert r.name()==box['name'];lo=r.array('<f4',3);hi=r.array('<f4',3);expected_lo=np.array([box['min'][0],box['min'][1],-box['max'][2]],dtype='<f4');expected_hi=np.array([box['max'][0],box['max'][1],-box['min'][2]],dtype='<f4');assert np.array_equal(lo,expected_lo) and np.array_equal(hi,expected_hi)
 r.done();assert tri==2825291;return {'batches':nb,'triangles':tri,'collision':col,'boxes':nx,'house_exact_coordinates_colors_indices':True}
def check_avatar(src,out,g):
 b=(src/f'human_{g}.json.gz').read_bytes();assert hashlib.sha256(b).hexdigest()==EXPECTED[g];m=json.loads(gzip.decompress(b));r=Reader(out/f'avatar_{g}.bytes');assert r.take(8)==b'W159A001';nv,n,k,nc=r.vals('IIII');assert nv==m['nv'] and nc==len(CLIPS);mapping=r.array('<u4',n);uv=r.array('<f4',n*2,(-1,2));idx=r.array('<u4',k,(-1,3));assert idx.max()<n and mapping.max()<nv;source=np.array(m['faces'],'<u4')[:,[0,2,1]];assert np.array_equal(mapping[idx],source);source_uv=np.frombuffer(base64.b64decode(m['uv']),'<f4').reshape(-1,3,2)[:,[0,2,1],:];assert np.array_equal(uv[idx],source_uv)
 errors={};frames=0
 for clip in CLIPS:
  assert r.name()==clip; count,rate=r.vals('If');assert count==m['counts'][clip] and rate==(30 if clip=='jump' else 15);lo=r.array('<f4',3);step=r.array('<f4',3);q=r.array('<u2',count*nv*3,(count,nv,3));decoded=q.astype('f4')*step+lo;orig=np.frombuffer(base64.b64decode(m['frames'][clip]),'<f4').reshape(count,nv,3)*[-2,2,2];err=float(np.max(np.abs(decoded-orig)));assert err<.0001;errors[clip]=err;frames+=count
  if count>1:assert np.max(np.abs(decoded[1]-decoded[0]))>1e-6,clip
 assert (out/f'avatar_{g}_tex.jpg').read_bytes()==base64.b64decode(m['texture']);r.done();return {'topology_uv_texture_exact':True,'faces':len(idx),'source_vertices':nv,'seam_vertices':n,'retained_frames':frames,'clip_count':nc,'max_error_m':max(errors.values()),'motion_errors':errors}
def main():
 n01,src,out=map(Path,sys.argv[1:4]);report={'house':check_house(n01,out),'avatar':{g:check_avatar(src,out,g) for g in EXPECTED},'unity_runtime_verified':False};print(json.dumps(report,indent=2));reportpath=Path(sys.argv[4]);reportpath.parent.mkdir(parents=True,exist_ok=True);reportpath.write_text(json.dumps(report,indent=2));print('U01_DATA_QA_PASS')
if __name__=='__main__':main()
