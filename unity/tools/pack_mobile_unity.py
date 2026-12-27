#!/usr/bin/env python3
"""Pack U02 native near/far geometry into one house asset; preserve U01 collision payload byte-for-byte."""
from pathlib import Path
import sys,struct,hashlib,json
import numpy as np
from prepare_unity import read_glb,write_string

def batches(root):
    d,acc=read_glb(root/'house_batched.glb')
    result={}
    for n in d['nodes']:
        p=d['meshes'][n['mesh']]['primitives'][0]
        pos=acc(p['attributes']['POSITION']).copy();pos[:,2]*=-1
        ori=np.array(n['translation'],dtype='<f4');ori[2]*=-1
        ix=acc(p['indices']).reshape(-1,3)[:,[0,2,1]].flatten().astype('<u4')
        color=acc(p['attributes']['COLOR_0']).copy()
        result[n['name']]=(int(p['material']),ori,pos,color,ix)
    return result

def tail(path):
    raw=path.read_bytes();assert raw[:8]==b'W159H001'
    n,nc,nx=struct.unpack_from('<III',raw,8);ptr=20
    for _ in range(n):
        size=struct.unpack_from('<H',raw,ptr)[0];ptr+=2+size
        m,v,ni=struct.unpack_from('<BII',raw,ptr);ptr+=9+12+v*16+ni*4
    return nc,nx,raw[ptr:]

def main():
    near,far,base,out=(Path(x) for x in sys.argv[1:5]);out.mkdir(parents=True,exist_ok=True)
    nb,fb=batches(near),batches(far)
    assert nb.keys()==fb.keys()
    ni=json.loads((near/'inventory.json').read_text());fi=json.loads((far/'inventory.json').read_text())
    assert ni['render_triangles']<ni['source_triangles'] and fi['render_triangles']<ni['render_triangles']
    assert ni['glass_original_triangles']==ni['glass_output_triangles']==fi['glass_output_triangles']
    assert ni['max_sampled_surface_distance_m']<=.008 and fi['max_sampled_surface_distance_m']<=.035
    for name in ['walk_faces.bin','wall_faces.bin','collision_boxes.json']:
        assert (near/name).read_bytes()==(far/name).read_bytes()
    nc,nx,original_tail=tail(base)
    total=verts=far_total=far_verts=near_32=far_32=0
    variants=[]
    for i,(name,(mat,ori,p,c,ix)) in enumerate(nb.items()):
        m2,o2,p2,c2,ix2=fb[name];assert mat==m2
        total+=ix.size//3;verts+=len(p);near_32+=len(p)>65535
        if mat==0 and ix.size-ix2.size>=384 and ix2.size<=.9*ix.size:
            # Same node transform for both meshes; convert alternative's local origin.
            p2=p2+(o2-ori)
            variants.append((i,p2,c2,ix2));far_total+=ix2.size//3;far_verts+=len(p2);far_32+=len(p2)>65535
        else:far_total+=ix.size//3
    file=out/'house.w159house'
    with file.open('wb') as f:
        f.write(b'W159H002');f.write(struct.pack('<III',len(nb),nc,nx))
        for name,(mat,ori,p,c,ix) in nb.items():
            write_string(f,name);f.write(struct.pack('<BII',mat,len(p),ix.size));f.write(ori.astype('<f4').tobytes());f.write(p.astype('<f4').tobytes());f.write(c.tobytes());f.write(ix.tobytes())
        f.write(original_tail);f.write(struct.pack('<I',len(variants)))
        for i,p,c,ix in variants:
            f.write(struct.pack('<III',i,len(p),ix.size));f.write(p.astype('<f4').tobytes());f.write(c.tobytes());f.write(ix.tobytes())
    report={'project':'WORLD159 Unity U02','source_triangles':ni['source_triangles'],'near_triangles':total,'all_far_triangles':far_total,'near_vertices':verts,'additional_far_vertices':far_verts,'near_32bit_batches':near_32,'far_32bit_batches':far_32,'near_batches':len(nb),'far_variants':len(variants),'original_binary_bytes':base.stat().st_size,'mobile_binary_bytes':file.stat().st_size,'collision_meshes':nc,'collision_boxes':nx,'collision_payload_sha256':hashlib.sha256(original_tail).hexdigest(),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'near_conversion':ni,'far_conversion':fi,'limitations':'Sampled surface error only, not continuous Hausdorff bound. Colors at retained vertices exact; rendered interpolation can differ. Camera distance LOD policy is not Unity runtime verified.'}
    (out/'mobile_inventory.json').write_text(json.dumps(report,indent=2,ensure_ascii=False))
    print(json.dumps({k:v for k,v in report.items() if not k.endswith('conversion')},indent=2))
if __name__=='__main__':main()
