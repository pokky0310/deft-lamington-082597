"""Generate separate mobile-only vegetation GLBs from original indexed colored mesh geometry."""
import json, struct, sys
from pathlib import Path
import numpy as np

def reduce_asset(src, dst, cell):
    raw=src.read_bytes()
    magic,version,total,jlen,jtype=struct.unpack_from('<5I',raw)
    assert magic==0x46546c67 and version==2 and jtype==0x4e4f534a
    d=json.loads(raw[20:20+jlen]); body=memoryview(raw)[28+jlen:]
    assert len(d['meshes'])==1 and len(d['meshes'][0]['primitives'])==1
    primitive=d['meshes'][0]['primitives'][0]
    assert set(primitive['attributes'])=={'POSITION','COLOR_0'} and primitive.get('mode',4)==4
    def array(i,shape):
        a=d['accessors'][i];v=d['bufferViews'][a['bufferView']]
        dt={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        assert 'byteStride' not in v and not a.get('sparse')
        return np.frombuffer(body,dtype=dt,count=a['count']*shape,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,shape)
    pos=array(primitive['attributes']['POSITION'],3);col=array(primitive['attributes']['COLOR_0'],4);ix=array(primitive['indices'],1).reshape(-1,3)
    q=np.floor((pos-pos.min(0))/cell).astype(np.uint64);assert q.max()<8192
    k=q[:,0]|(q[:,1]<<13)|(q[:,2]<<26)|((col[:,0].astype(np.uint64)//32)<<39)|((col[:,1].astype(np.uint64)//32)<<42)|((col[:,2].astype(np.uint64)//32)<<45)
    _,first,inv=np.unique(k,return_index=True,return_inverse=True)
    f=inv[ix].astype(np.uint32)
    good=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])
    f=f[good];p=pos[first];c=col[first]
    assert 0<len(f)<len(ix) and f.max()<len(p)
    # Keep the original GLB scene, node transforms and material, rebuild only the mesh buffers.
    chunks=[];views=[];accessors=[]
    def add(a,kind,comp,normalized=False,target=34962):
        offset=sum(len(x) for x in chunks);bb=a.tobytes();pad=(-len(bb))%4
        chunks.append(bb+b'\0'*pad);i=len(views);views.append({'buffer':0,'byteOffset':offset,'byteLength':len(bb),'target':target})
        ac={'bufferView':i,'componentType':comp,'count':len(a),'type':kind}
        if normalized:ac['normalized']=True
        if kind=='VEC3':ac['min']=a.min(0).tolist();ac['max']=a.max(0).tolist()
        accessors.append(ac);return i
    primitive['indices']=add(f.reshape(-1), 'SCALAR',5125,target=34963)
    primitive['attributes']['POSITION']=add(p,'VEC3',5126)
    primitive['attributes']['COLOR_0']=add(c,'VEC4',5121,True)
    binary=b''.join(chunks);d['bufferViews']=views;d['accessors']=accessors;d['buffers']=[{'byteLength':len(binary)}]
    j=json.dumps(d,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
    result=struct.pack('<5I',magic,2,28+len(j)+len(binary),len(j),jtype)+j+struct.pack('<2I',len(binary),0x004e4942)+binary
    dst.write_bytes(result)
    return {'asset':src.name,'triangles_before':len(ix),'triangles_after':len(f),'vertices_before':len(pos),'vertices_after':len(p),'bytes_before':len(raw),'bytes_after':len(result),'grid_m':cell}

if __name__=='__main__':
    assets=Path(sys.argv[1]);report=[]
    for name,cell in [('coastal_woodland142',.35),('garden_canopy142',.18)]:
        report.append(reduce_asset(assets/(name+'.glb'),assets/(name+'_mobile49.glb'),cell))
    (assets.parent/'world159-lod49.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report))
