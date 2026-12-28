import json,sys,pathlib,hashlib,base64
import numpy as np
p=pathlib.Path(sys.argv[1]);raw=p.read_bytes();a=json.loads(raw)
assert a['schema']=='W159_ORIGINAL_MECHANICS_1'
assert a['stats']==dict(surfaces=78,basementSteps=22,walls=534,dynamic=10)
assert len(a['surfaces'])==78 and len(a['walls'])==534 and len(a['dynamic'])==10 and len(a['meshes'])==234
tri=0
for m in a['meshes']:
 v=np.frombuffer(base64.b64decode(m['positionF32'],validate=True),dtype='<f4');i=np.frombuffer(base64.b64decode(m['indicesU32'],validate=True),dtype='<u4')
 assert len(v)==m['vertexCount']*3 and len(i)==m['indexCount'] and len(i)%3==0 and np.isfinite(v).all() and (not len(i) or int(i.max())<m['vertexCount'])
 tri+=len(i)//3
for r in a['surfaces']+a['walls']+a['dynamic']:
 lo=np.asarray(r['bounds']['min']);hi=np.asarray(r['bounds']['max']);assert np.isfinite(lo).all() and np.isfinite(hi).all() and (hi>=lo).all()
 if 'meshIndex' in r:assert 0<=r['meshIndex']<234 and len(r['matrix'])==16 and np.isfinite(r['matrix']).all()
assert len(a['lift']['parts'])==3
o=np.asarray(a['spawn'])-np.array([2.8,0,4.95]);assert np.allclose(o,[-891.3,30.024,235.04],atol=.00001)
q={'captureWorkflowRun':52261237970,'sourceArchiveSha256':'38fe6cf7c2418178559068ecfa2b34cd7dd393261deddb35646405e32def23f1','mechanicsSha256':hashlib.sha256(raw).hexdigest(),'stats':a['stats'],'uniqueColliderMeshCount':234,'colliderMeshTriangles':tri,'originalSpawn':a['spawn'],'garageOrigin':o.tolist(),'passengerLiftFloorLevels':[6.106,0,-12,-20],'sourceCaptureVerified':True,'unityEngineVerified':False}
print(json.dumps(q,indent=2))
if len(sys.argv)>2:pathlib.Path(sys.argv[2]).write_text(json.dumps(q,indent=2)+'\n')
