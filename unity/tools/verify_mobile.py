#!/usr/bin/env python3
"""Independently read U02 binary, compare near/far geometry and unchanged collision payload."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from verify_migration import Reader
from pack_mobile_unity import batches,tail

near,far,original,out=map(Path,sys.argv[1:5])
base=original/'house.w159house';nc,nx,col=tail(base)
n,f=batches(near),batches(far)
r=Reader(out/'house.w159house');assert r.take(8)==b'W159H002';nb,nc2,nx2=r.vals('III');assert (nb,nc2,nx2)==(len(n),nc,nx)
tris=0
for name,(mat,o,p,c,ix) in n.items():
    assert r.name()==name;mat2,v,k=r.vals('BII');assert (mat2,v,k)==(mat,len(p),ix.size)
    assert np.array_equal(r.array('<f4',3),o) and np.array_equal(r.array('<f4',v*3,(-1,3)),p)
    assert np.array_equal(r.array('u1',v*4,(-1,4)),c) and np.array_equal(r.array('<u4',k),ix)
    tris+=k//3
assert r.take(len(col))==col
nv=r.vals('I')[0];far_tris=tris;ids=set();names=list(n)
for _ in range(nv):
    i,v,k=r.vals('III');assert i not in ids and i<nb;ids.add(i);name=names[i]
    m,o,p,c,ix=n[name];m2,o2,p2,c2,ix2=f[name];assert m==m2==0 and k<ix.size and (v,k)==(len(p2),ix2.size)
    assert np.array_equal(r.array('<f4',v*3,(-1,3)),p2+(o2-o))
    assert np.array_equal(r.array('u1',v*4,(-1,4)),c2) and np.array_equal(r.array('<u4',k),ix2)
    far_tris+=(k-ix.size)//3
r.done()
for name in ['avatar_male.bytes','avatar_female.bytes','avatar_male_tex.jpg','avatar_female_tex.jpg']:
    assert (out/name).read_bytes()==(original/name).read_bytes()
for name in ['walk_faces.bin','wall_faces.bin','collision_boxes.json']:
    assert (near/name).read_bytes()==(far/name).read_bytes()
assert tris==1410409 and far_tris==858775 and nv==40
report={'near_triangles':tris,'all_far_triangles':far_tris,'far_variants':nv,'near_far_binary_exact':True,'original_collision_payload_exact':True,'original_avatar_data_exact':True,'collision_payload_sha256':hashlib.sha256(col).hexdigest(),'unity_runtime_verified':False}
Path(sys.argv[5]).write_text(json.dumps(report,indent=2))
print('U02_DATA_QA_PASS',json.dumps(report))
