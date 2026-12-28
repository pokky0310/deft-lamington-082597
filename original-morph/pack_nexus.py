"""Pack only the full original NEXUS subtree, including hidden convertible components."""
import sys,pathlib,json,hashlib
P=pathlib.Path;here=P(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'original-capture'))
if not (P(sys.path[0])/'pack_runtime_subtree.py').exists():sys.path.insert(0,str(here.parent.parent/'U03-native-work/original-capture'))
from pack_runtime_subtree import Packer
capture,out=map(P,sys.argv[1:3]);out.mkdir(parents=True,exist_ok=True)
p=Packer(capture);n=p.src['nodes']
def walk(uid,path=()):
 yield uid,path
 for i,child in enumerate(n[uid]['children']):yield from walk(child,path+(i,))
root=p.src['carRoot']
matches=[uid for uid,path in walk(root) if n[uid]['name']=='NEXUS-01' and n[uid]['visible']]
assert len(matches)==1,matches
uid=matches[0];rows=list(walk(uid));target=out/'OriginalNexusMorph.glb'
p.finish(uid,target,True)
side=target.with_suffix('.binding.json')
binding=json.loads(side.read_text())
assert {r['uuid'] for r in binding['nodes']}=={x for x,path in rows}
def sha(path):return hashlib.file_digest(path.open('rb'),'sha256').hexdigest()
report={'root':uid,'nodes':len(rows),'bytes':target.stat().st_size,'sha256':sha(target),'bindingSha256':sha(side),'triangles':p.primitive_triangles,'warnings':p.warn}
print(json.dumps(report,ensure_ascii=False))
(out/'nexus-pack-report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(out/'nexus-paths.json').write_text(json.dumps([{'uuid':u,'path':list(path),'name':n[u]['name'],'type':n[u]['type'],'p':n[u]['position'],'q':n[u]['rotation'],'s':n[u]['scale'],'v':n[u]['visible']} for u,path in rows],separators=(',',':')))
