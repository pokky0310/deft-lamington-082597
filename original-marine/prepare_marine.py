import json,gzip,hashlib,pathlib,struct,math
root=pathlib.Path(__file__).resolve().parents[1];target=root/'unity/Assets/Resources/World159/U09'
source=root/'captured';d=json.loads((source/'marine.json').read_text());b=(source/'marine-water.bytes').read_bytes()
raw=gzip.decompress(b);magic,nx,nz,step,x0,z0=struct.unpack_from('<IIIIdd',raw)
assert (magic,nx,nz,step,x0,z0)==(0x5739334d,932,1261,2,-960,-920) and len(raw)==32+nx*nz*3
assert d['grid']['counts']==[813156,57050,74179,230867] and len(d['decor'])==120
parts=[]
for i,p in enumerate(range(0,len(b),120000)):
 name=f'Water/water-{i:02d}';(target/(name+'.bytes')).write_bytes(b[p:p+120000]);parts.append(name)
def dump(p,o):p.write_text(json.dumps(o,separators=(',',':'),ensure_ascii=False))
dump(target/'marine-config.json',dict(schema='W159_MARINE_1',sourceSha=d['sourceHash'],htmlSha='0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d',waterParts=parts,species=d['species'],counts=d['grid']['counts'],refs=d['refs'],decor=d['decor'],defaultFish=d['defaults']['fish']))
rawfish=0;same=0;maxdelta=0;sumdelta=0;rowcount=0
for case in d['tests']:
 if len(case['raw'])==len(case['items']):same+=1
 a={ (i['seed']['x'],i['seed']['z']):i for i in case['raw']};b0={(i['seed']['x'],i['seed']['z']):i for i in case['items']};assert a.keys()==b0.keys()
 for k,x in a.items():
  y=b0[k];dm=math.dist([x['p'][v] for v in 'xyz'],[y['p'][v] for v in 'xyz']);maxdelta=max(maxdelta,dm);sumdelta+=dm;rawfish+=1
 cases=case.pop('raw')
 rowcount+=len(case['items'])
assert same==48 and rawfish==1040
tests=dict(tests=d['tests'],probes=d['probes'],outside=d['outside'])
out=gzip.compress(json.dumps(tests,separators=(',',':'),ensure_ascii=False).encode(),mtime=0)
(root/'original-marine/tests/source-oracle.json.gz').write_bytes(out)
dump(target/'capture-proof.json',dict(artifactSha256=hashlib.sha256((root/'capture.zip').read_bytes()).hexdigest(),waterSha256=hashlib.sha256(raw).hexdigest(),sourceSha=d['sourceHash'],waterCells=nx*nz,wet=sum(d['grid']['counts'][1:]),sourceOracleCases=same,sourceFishMatching=rawfish,maxRawPositionDelta=maxdelta,meanRawPositionDelta=sumdelta/rawfish,sourceFishGridRows=rowcount,sourceDecor=120))
print('grid parts',len(parts),'source oracle',len(out),'wet',sum(d['grid']['counts'][1:]),'raw fish max delta',maxdelta)
