"""Standalone browser trial packs the exact U02 render/collision/avatar data.
Coordinate conversion Unity LH -> GL RH. Render points quantized by batch; no triangle drops.
"""
from pathlib import Path
import struct,json,gzip,hashlib,sys
import numpy as np
base=Path(sys.argv[1]);out=Path(__file__).parent/'dist/assets';out.mkdir(parents=True,exist_ok=True)
class Read:
 def __init__(self,raw):self.b=raw;self.o=0
 def take(self,n):a=self.b[self.o:self.o+n];assert len(a)==n;self.o+=n;return a
 def val(self,fmt):return struct.unpack('<'+fmt,self.take(struct.calcsize('<'+fmt)))
 def nm(self):return self.take(self.val('H')[0]).decode()
 def arr(self,dt,n):return np.frombuffer(self.take(np.dtype(dt).itemsize*n),dt)
def compress(path,data):
 path.write_bytes(gzip.compress(data,compresslevel=6,mtime=0));return path.stat().st_size
r=Read((base/'house.w159house').read_bytes());assert r.take(8)==b'W159H002';nb,nc,nx=r.val('III');near=[];far={};coll=[];boxes=[]
for i in range(nb):
 name=r.nm();mat,n,k=r.val('BII');origin=r.arr('<f4',3).copy();p=r.arr('<f4',n*3).reshape(-1,3).copy();c=r.arr('u1',n*4);ix=r.arr('<u4',k);p[:,2]*=-1;origin[2]*=-1;near.append((mat,origin,p,c,ix))
for i in range(nc):
 name=r.nm();n,k=r.val('II');p=r.arr('<f4',3*n).reshape(-1,3).copy();p[:,2]*=-1;ix=r.arr('<u4',k).reshape(-1,3);coll.append((name,p,ix))
for i in range(nx):
 name=r.nm();lo=r.arr('<f4',3).copy();hi=r.arr('<f4',3).copy();lo[2],hi[2]=-hi[2],-lo[2];boxes.append(np.r_[lo,hi])
for j in range(r.val('I')[0]):
 i,n,k=r.val('III');p=r.arr('<f4',n*3).reshape(-1,3).copy();p[:,2]*=-1;c=r.arr('u1',n*4);ix=r.arr('<u4',k);far[i]=(near[i][0],near[i][1],p,c,ix)
assert r.o==len(r.b) and nb==260 and len(far)==40
# Aligned records allow typed arrays without per-element copies.
import io
def render_pack(entries,path):
 f=io.BytesIO();f.write(b'W159R003');f.write(struct.pack('<I',len(entries)));maxerr=0;tri=0
 for index,(mat,origin,p,c,ix) in entries:
  w=p+origin;lo=w.min(0).astype('f4');hi=w.max(0).astype('f4');scale=np.maximum((hi-lo)/65535,1e-12).astype('f4');q=np.rint((w-lo)/scale).clip(0,65535).astype('<u2');maxerr=max(maxerr,float(np.abs(q.astype('f4')*scale+lo-w).max()))
  wide=int(len(p)>65535);f.write(struct.pack('<IIIII',index,mat,len(p),len(ix),wide));f.write(lo.tobytes());f.write(scale.tobytes());f.write(hi.tobytes());f.write(q.tobytes());f.write(b'\0'*(-f.tell()%4));f.write(c.tobytes());f.write(ix.astype('<u4' if wide else '<u2').tobytes());f.write(b'\0'*(-f.tell()%4));tri+=len(ix)//3
 assert maxerr<.003
 raw=f.getvalue();size=compress(path,raw);return {'triangles':tri,'raw':len(raw),'gzip':size,'max_coordinate_error_m':maxerr}
report={'near':render_pack(list(enumerate(near)),out/'near.bin.gz'),'far':render_pack(list(far.items()),out/'far.bin.gz')}
# Physics grid. Cells of 2m; exact triangle IDs, bounds cached. Exclude near-horizontal wall triangles from horizontal obstacle set, not floor data.
def grid(p,ix,kind):
 t=p[ix];lo=t.min(1);hi=t.max(1);n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);norm=np.linalg.norm(n,axis=1)
 keep=(norm>1e-8)&((np.abs(n[:,1])>=norm*.20) if kind=='floor' else (np.abs(n[:,1])<norm*.80))
 t=t[keep];lo=lo[keep];hi=hi[keep];g={};cell=2.
 for i,(a,b) in enumerate(zip(lo,hi)):
  x0,z0=np.floor((a[[0,2]]-.3)/cell).astype(int);x1,z1=np.floor((b[[0,2]]+.3)/cell).astype(int)
  for x in range(x0,x1+1):
   for z in range(z0,z1+1):g.setdefault((x,z),[]).append(i)
 return t.astype('<f4'),g
f=io.BytesIO();f.write(b'W159P003');f.write(struct.pack('<I',len(boxes)));f.write(np.array(boxes,dtype='<f4').tobytes())
for k,(_,p,ix) in zip(['floor','wall'],coll):
 t,g=grid(p,ix,k);f.write(struct.pack('<II',len(t),len(g)));f.write(t.tobytes())
 for (x,z),ids in sorted(g.items()):
  f.write(struct.pack('<iiI',x,z,len(ids)));f.write(np.array(ids,dtype='<u4').tobytes())
 report[k]={'triangles':len(t),'cells':len(g)}
report['physics_gzip']=compress(out/'physics.bin.gz',f.getvalue())
for g in ('male','female'):
 raw=(base/f'avatar_{g}.bytes').read_bytes();report[g+'_gzip']=compress(out/f'avatar_{g}.bin.gz',raw)
 (out/f'avatar_{g}.jpg').write_bytes((base/f'avatar_{g}_tex.jpg').read_bytes())
report['source_sha256']=hashlib.sha256((base/'house.w159house').read_bytes()).hexdigest()
(out/'inventory.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
