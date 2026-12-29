"""Rebuild a self-contained Unity development project from pinned original artifacts.
No Unity editor, rendered verification or release is claimed by this data stage."""
from pathlib import Path
import argparse, hashlib, json, os, shutil, stat, subprocess, sys, zipfile, urllib.request, importlib.util
P=Path
REPO=P(__file__).resolve().parent.parent
SOURCE='https://pokky0310.github.io/deft-lamington-082597/'
ARTIFACTS={
 'runtime':(18012663418,'9f0b20516876b207112271991f375256501e395357cd5b979bdbae161e4cfdbb'),
 'mechanics':(18035996612,'38fe6cf7c2418178559068ecfa2b34cd7dd393261deddb35646405e32def23f1'),
 'mode-fleet':(18070563951,'937f1eaddefbe38f0fac5169d17f96d304a3655d405e8929c10590cf19de5e72')}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def require(v,msg):
 if not v:raise RuntimeError(msg)
def load(p):return json.loads(p.read_text())
def run(*args):
 print('U17_RUN',*[str(a) for a in args],flush=True)
 subprocess.run([sys.executable,*map(str,args)],cwd=REPO,check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
def unpack(archive,target):
 target.mkdir()
 with zipfile.ZipFile(archive) as z:
  entries=z.infolist();total=sum(x.file_size for x in entries)
  require(total<=3*1024**3 and len(entries)<10000,'Archive size limit')
  names=set()
  for x in entries:
   path=target/x.filename
   require(not x.filename.startswith(('/','\\')) and not P(x.filename).is_absolute() and '..' not in P(x.filename).parts and '\\' not in x.filename and ':' not in x.filename and x.filename not in names and not stat.S_ISLNK(x.external_attr>>16),'Unsafe archive member '+x.filename)
   names.add(x.filename)
  z.extractall(target)
def unique(folder,name):
 found=list(folder.rglob(name));require(len(found)==1,f'Expected one {name}, got {found}');return found[0]
def same_report(generated,expected,field=None):
 a=load(generated);b=load(expected)
 if field:b=b[field]
 require(a==b,'Exact committed report differs: '+str(expected))
def compare_asset_rows(generated,expected):
 a={r['filename']:r for r in generated};b={r['filename']:r for r in expected}
 require(a.keys()==b.keys(),'Source asset set differs')
 for name,row in a.items():
  for k in ('sha256','bindingSha256','nodes','bytes'):
   require(row[k]==b[name][k],f'Source asset {name} {k} differs')
def verify_pair(directory,row,filename='filename',gsha='sha256',bsha='bindingSha256'):
 file=directory/row[filename];binding=file.with_suffix('.binding.json')
 require(file.is_file() and binding.is_file() and sha(file)==row[gsha] and sha(binding)==row[bsha],f'Asset hash mismatch {file}')
 return file.stat().st_size+binding.stat().st_size
def main():
 p=argparse.ArgumentParser();p.add_argument('inputs',type=P);p.add_argument('work',type=P);args=p.parse_args()
 work=args.work.resolve();work.mkdir(parents=True,exist_ok=False)
 inputs=args.inputs.resolve();roots={}
 for name,(id,digest) in ARTIFACTS.items():
  archive=inputs/(name+'.zip');require(archive.is_file() and sha(archive)==digest,f'Pinned artifact {id} hash mismatch')
  roots[name]=work/name;unpack(archive,roots[name]);print('U17_CHECKPOINT_OK',name,digest,flush=True)
 capture=unique(roots['runtime'],'scene-manifest.json').parent;mechanics=unique(roots['mechanics'],'mechanics.json');mode=unique(roots['mode-fleet'],'catalog.json').parent
 out=REPO/'unity';assets=out/'Assets/Models/World159/Captured';resource=out/'Assets/Resources/World159'
 run('original-capture/verify_capture.py',capture)
 u03=work/'u03';extra=work/'u04';u05=work/'u05'
 run('original-capture/pack_native_batch.py',capture,u03)
 compare_asset_rows(load(u03/'native-export-report.json'),load(REPO/'original-capture/native-export-report.json')['assets'])
 run('original-mechanics/pack_remaining_capture.py',capture,u03,extra)
 run('original-mechanics/pack_startup_assets.py',capture,extra,u03)
 generated=load(extra/'native-scene-index.json');expected=load(REPO/'original-mechanics/native-scene-index.json')
 for k in ('additionalAssets','startupAssets','deferredDeckAssets'):compare_asset_rows(generated[k],expected[k])
 require(generated==expected,'Original scene index data differs')
 run('original-mechanics/verify_mechanics.py',mechanics)
 run('original-mechanics/stage_unity.py',u03,extra,mechanics,out)
 run('original-driving/split_terrain.py',capture,assets)
 same_report(assets/'u05-terrain-split.json',REPO/'original-driving/u05-terrain-split.json')
 run('original-driving/build_world_index.py',capture,assets,u05)
 same_report(u05/'world-index.json',resource/'U05/world-index.json')
 fleet=out/'Assets/Models/World159/U10/Fleet';fc=work/'fleet.json'
 run('original-parking/pack_land_fleet.py',capture,REPO/'original-parking/land-variants.json.gz',fleet,fc)
 run('original-parking/dedupe_fleet_textures.py',fleet,fc)
 same_report(fc,resource/'U10/fleet.json')
 run('original-fleet-modes/stage_mode_assets.py',mode,'--unity',out)
 # U04 uses original avatars; this avoids generating unused U02 house variants.
 spec=importlib.util.spec_from_file_location('avatar_source',REPO/'unity/tools/prepare_unity.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 avatars={}
 for gender in ('male','female'):
  src=work/('human_'+gender+'.json.gz');urllib.request.urlretrieve(SOURCE+src.name,src);avatars[gender]=m.avatar_data(src,resource,gender)
 # Verify exact files in the staged project before packaging.
 srcrows=load(u03/'native-export-report.json')+generated['additionalAssets']+generated['startupAssets']+generated['deferredDeckAssets']
 terrain=load(assets/'u05-terrain-split.json')
 srcrows+=[terrain['core'],terrain['deferred']]
 total=sum(verify_pair(assets,r) for r in srcrows)
 f=load(fc)
 fleet_bytes=0
 for r in f['cars']:
  fleet_bytes+=verify_pair(fleet,{'filename':r['id']+'.glb','sha256':r['glbSha'],'bindingSha256':r['bindingSha']})
 for r in f['sharedTextures']:
  q=fleet/r['file'];require(sha(q)==r['sha256'],'Fleet shared PNG digest mismatch');fleet_bytes+=q.stat().st_size
 for r in load(resource/'U15/History/history.json')['boot']+load(resource/'U15/History/history.json')['slides']:
  require(sha(resource/'U15/History'/(r['id']+'.bytes'))==r['pngSha'],'History asset mismatch')
 coast=load(resource/'U16/coast-info.json');require(sha(resource/'U16/coast-water.bytes')==coast['sha256'],'Coast source texture mismatch')
 report={'schema':'W159_U17_STAGED_PROJECT_1','sourceCommit':os.environ.get('GITHUB_SHA','local'),
  'sourceArtifacts':{k:{'id':x[0],'sha256':x[1]} for k,x in ARTIFACTS.items()},
  'sourceWorldAssets':len(srcrows),'sourceWorldBytes':total,'worldChunks':len(load(resource/'U05/world-index.json')['chunks']),
  'landVehicleCount':len(f['cars']),'landVehicleBytes':fleet_bytes,'modeFleetCount':27,'avatars':avatars,
  'unityEditorCompiled':False,'sceneAssemblyVerified':False,'nativeRuntimeVerified':False,'devicePerformanceMeasured':False,'fullGameVerified':False}
 qa=out/'qa';qa.mkdir(exist_ok=True);(qa/'u17-staged-project.json').write_text(json.dumps(report,indent=2)+'\n')
 print('WORLD159_U17_SOURCE_PACKAGE_PASS',json.dumps(report,separators=(',',':')),flush=True)
if __name__=='__main__':main()
