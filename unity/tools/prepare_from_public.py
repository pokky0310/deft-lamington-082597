#!/usr/bin/env python3
"""Reconstruct Unity assets from the pinned Stage207 Pages source, not any unverified later version."""
from pathlib import Path
from urllib.request import urlretrieve
import hashlib, subprocess, sys, tempfile, os
ROOT=Path(__file__).resolve().parent.parent
BASE='https://pokky0310.github.io/deft-lamington-082597'
EXPECTED='0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d'
with tempfile.TemporaryDirectory() as td:
 d=Path(td); n=d/'n01'; n.mkdir()
 for remote,local in [('world159-build.txt','marker'),('world159-preview.html','html'),('assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz','house.gz'),('human_male.json.gz','human_male.json.gz'),('human_female.json.gz','human_female.json.gz')]: urlretrieve(BASE+'/'+remote,d/local)
 marker=(d/'marker').read_text().splitlines();assert marker[0].startswith('WORLD159 Stage207 — ') and marker[-1]==EXPECTED and hashlib.sha256((d/'html').read_bytes()).hexdigest()==EXPECTED,'Public source no longer Stage207; use pinned verified artifact'
 house_tool=ROOT/'tools'/'prepare_house_n01.py';assert house_tool.exists()
 subprocess.run([sys.executable,str(house_tool),str(d/'house.gz'),str(n)],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
 subprocess.run([sys.executable,str(ROOT/'tools/prepare_unity.py'),str(n),str(d),str(ROOT/'Assets/Resources/World159')],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})

 subprocess.run([sys.executable,str(ROOT/'tools/verify_migration.py'),str(n),str(d),str(ROOT/'Assets/Resources/World159'),str(ROOT/'qa/data_qa.json')],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
 original=d/'original';original.mkdir()
 import shutil
 resources=ROOT/'Assets/Resources/World159'
 for name in ['house.w159house','avatar_male.bytes','avatar_female.bytes','avatar_male_tex.jpg','avatar_female_tex.jpg']:
    shutil.copyfile(resources/name,original/name)
 for variant,error in [('near','.008'),('far','.035')]:
    subprocess.run([sys.executable,str(ROOT/'tools/prepare_house_mobile.py'),str(d/'house.gz'),str(d/variant),error],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','VTK_SMP_MAX_THREADS':'2'})
 subprocess.run([sys.executable,str(ROOT/'tools/pack_mobile_unity.py'),str(d/'near'),str(d/'far'),str(original/'house.w159house'),str(resources)],check=True)
 subprocess.run([sys.executable,str(ROOT/'tools/verify_mobile.py'),str(d/'near'),str(d/'far'),str(original),str(resources),str(ROOT/'qa/mobile_qa.json')],check=True)
 if os.environ.get('WORLD159_RENDER_PROXY')=='1':
    subprocess.run([sys.executable,str(ROOT/'tools/render_proxy.py'),str(n),str(d/'near'),str(d/'far'),str(ROOT/'qa/render_proxy')],check=True,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
