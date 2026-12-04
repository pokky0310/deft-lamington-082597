"""Mobile interior LOD. Only named flat decorative surfaces, never structural glazing or walk surfaces."""
import sys, json, struct, re, collections
from pathlib import Path
import numpy as np

TARGET=re.compile(r'^V78_refined_(?:V75_(?:living_oak|bedroom_oak|kitchen_stone)\d+|V78_island_stone_opening|dine41|table40|V76_study_desk_top)$')

def optimize(src,dst):
    raw=src.read_bytes()
    magic,version,total,jlen,jtype=struct.unpack_from('<5I',raw)
    assert magic==0x46546c67 and version==2 and jtype==0x4e4f534a
    doc=json.loads(raw[20:20+jlen]);body=memoryview(raw)[28+jlen:]
    assert len(doc['buffers'])==1
    views=doc['bufferViews'];acc=doc['accessors'];refs=collections.Counter(a['bufferView'] for a in acc)
    uses=collections.Counter(i for m in doc['meshes'] for p in m['primitives'] for i in [p.get('indices'),*p['attributes'].values()])
    changes={};report=[]
    def arr(i,n):
        a=acc[i];v=views[a['bufferView']];assert refs[a['bufferView']]==1 and uses[i]==1 and 'byteStride' not in v and not a.get('sparse')
        dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(body,dtype=dt,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
    def put(i,a):
        ac=acc[i];vi=ac['bufferView'];changes[vi]=a.tobytes();ac['byteOffset']=0;ac['count']=len(a);ac['min']=a.min(0).tolist();ac['max']=a.max(0).tolist()
    for mesh in doc['meshes']:
        name=mesh.get('name','')
        if not TARGET.fullmatch(name):continue
        assert len(mesh['primitives'])==1
        p=mesh['primitives'][0];assert set(p['attributes'])=={'POSITION','COLOR_0'} and p.get('mode',4)==4
        pi=p['attributes']['POSITION'];ci=p['attributes']['COLOR_0'];ii=p['indices']
        pos=arr(pi,3);col=arr(ci,4);idx=arr(ii,1).reshape(-1,3)
        if len(idx)<5000:continue
        # Preserve open boundaries and exact original AABB extrema. Color grouping keeps wood/stone variation.
        edges=np.concatenate([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]);edges.sort(axis=1)
        edgekey=edges[:,0].astype(np.uint64)*np.uint64(len(pos))+edges[:,1]
        u,c=np.unique(edgekey,return_counts=True);boundary=u[c==1]
        pinned=np.unique(np.r_[boundary//len(pos),boundary%len(pos),pos.argmin(0),pos.argmax(0)]).astype(np.int64)
        step=.055 if re.search(r'_(living_oak|bedroom_oak|kitchen_stone)',name) else .035
        cell=np.array([step,step,.004],dtype=np.float32)
        q=np.floor((pos-pos.min(0))/cell).astype(np.int64)
        colors=col.astype(np.int64)//12
        key=np.column_stack([q,colors,np.zeros(len(pos),dtype=np.int64)])
        key[pinned,-1]=pinned+1
        _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True)
        f=inv[idx].astype(idx.dtype)
        f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]
        if len(f)>=len(idx)*.97 or len(f)==0:continue
        # Keep only representative vertices, maintaining exact min/max bounds for furniture collision boxes.
        newpos=pos[first];newcol=col[first]
        assert np.array_equal(newpos.min(0),pos.min(0)) and np.array_equal(newpos.max(0),pos.max(0))
        assert f.max()<len(newpos)
        put(pi,newpos);put(ci,newcol);put(ii,f.reshape(-1,1))
        report.append({'name':name,'before':len(idx),'after':len(f),'pinned':len(pinned),'step_m':step})
    assert report,'No interior simplification'
    # Repack all original untouched views verbatim plus replacements, keeping their indices and metadata.
    binary=bytearray()
    for i,v in enumerate(views):
        oldoff=v.get('byteOffset',0);oldlen=v['byteLength']
        payload=changes.get(i)
        if payload is None:payload=body[oldoff:oldoff+oldlen]
        v['byteOffset']=len(binary);v['byteLength']=len(payload);binary.extend(payload);binary.extend(b'\0'*((-len(binary))%4))
    doc['buffers'][0]['byteLength']=len(binary)
    j=json.dumps(doc,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
    dst.write_bytes(struct.pack('<5I',magic,2,28+len(j)+len(binary),len(j),jtype)+j+struct.pack('<2I',len(binary),0x004e4942)+binary)
    stats={'asset':src.name,'meshes':len(report),'before':sum(r['before'] for r in report),'after':sum(r['after'] for r in report),'bytes_before':len(raw),'bytes_after':dst.stat().st_size,'details':report}
    print(json.dumps(stats));return stats

if __name__=='__main__':
    assets=Path(sys.argv[1]);stats=optimize(assets/'CLIFF_HOUSE_V84_WORLD.glb',assets/'CLIFF_HOUSE_V84_WORLD_mobile50.glb')
    (assets.parent/'world159-lod50.json').write_text(json.dumps(stats,indent=2))
