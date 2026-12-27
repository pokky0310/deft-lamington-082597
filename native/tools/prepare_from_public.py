#!/usr/bin/env python3
from pathlib import Path
from urllib.request import urlretrieve
import hashlib, subprocess, sys, tempfile
ROOT=Path(__file__).resolve().parent.parent
BASE='https://pokky0310.github.io/deft-lamington-082597'
EXPECTED='0486d478bb8c1bb72651fd2d7c1e74ac0be26cdf7cf2dadb8900c663ec60e86d'
with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    for remote,local in [('world159-build.txt','marker'),('world159-preview.html','html'),('assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz','house.gz')]:
        urlretrieve(BASE+'/'+remote,d/local)
    marker=(d/'marker').read_text().splitlines()
    assert marker[0].startswith('WORLD159 Stage207 — '), 'Public build changed: retrieve pinned Stage207 artifact instead'
    assert marker[-1]==EXPECTED and hashlib.sha256((d/'html').read_bytes()).hexdigest()==EXPECTED, 'Live HTML mismatch'
    subprocess.run([sys.executable,str(ROOT/'tools/prepare_house.py'),str(d/'house.gz'),str(ROOT/'assets')],check=True)
