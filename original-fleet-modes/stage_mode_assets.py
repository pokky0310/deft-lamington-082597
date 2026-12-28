"""Verify original mode-fleet deliverables, optionally stage them into the Unity project.
No source web files are changed. Run on a workspace with extracted GitHub artifact.
"""
import argparse,hashlib,json,pathlib,re,shutil,sys
P=pathlib.Path
SOURCE='e1fb33e76d75ce7ba2bf41104de4fa77877edb84bfa6a2435ef16e1356d912a4'
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify(p,sha):
 if not p.is_file() or digest(p)!=sha:raise ValueError('Original asset hash mismatch: '+str(p))
def files(folder,manifest,shared):
 if manifest['schema']!='W159_U11_MODE_UNION_1' or manifest['sourceSha']!=SOURCE:raise ValueError('Wrong original stage')
 if len(manifest['cars'])!=27 or len({x['id'] for x in manifest['cars']})!=27:raise ValueError('Incomplete fleet')
 for row in manifest['cars']:
  cid=row['id']
  if not re.fullmatch('[a-z0-9-]+',cid):raise ValueError('Invalid vehicle name')
  for suffix,key in [('.glb','glbSha'),('.binding.json','bindingSha'),('.rig.json.gz','rigSha')]:
   filename=cid+suffix;verify(folder/filename,row[key]);yield filename,cid+'.rig.bytes' if suffix=='.rig.json.gz' else filename
 if shared:
  if not manifest.get('sharedTextures'):raise ValueError('Missing shared texture pool')
  for row in manifest['sharedTextures']:
   name=row['file']
   if not re.fullmatch('Textures/[a-f0-9]{64}\\.png',name):raise ValueError('Invalid texture path')
   verify(folder/name,row['sha256']);yield name,name
def main():
 a=argparse.ArgumentParser();a.add_argument('assets',type=P);a.add_argument('--unity',type=P);a.add_argument('--allow-embedded',action='store_true');opt=a.parse_args()
 manifest=json.loads((opt.assets/'catalog.json').read_text());rows=list(files(opt.assets,manifest,not opt.allow_embedded))
 if opt.unity:
  if not (opt.unity/'ProjectSettings'/'ProjectVersion.txt').is_file():raise ValueError('Not a Unity project')
  dest=opt.unity/'Assets'/'Models'/'World159'/'U11'/'ModeFleet'
  rows.append(('catalog.json','catalog.json'))
  for a,b in rows:
   target=dest/b
   if target.exists() and digest(target)!=digest(opt.assets/a):raise ValueError('Existing differing asset; archive it before staging: '+str(target))
  for a,b in rows:
   target=dest/b;target.parent.mkdir(parents=True,exist_ok=True)
   if not target.exists():shutil.copyfile(opt.assets/a,target)
 print('U11_ASSET_HASH_PASS',len(manifest['cars']),'cars',len(rows),'files', 'staged' if opt.unity else 'verified')
if __name__=='__main__':main()
