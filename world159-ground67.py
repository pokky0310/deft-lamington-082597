"""Build a small shared ground atlas from Poly Haven CC0 photographs.
Resolve the official 1k diffuse URL via the asset API; keep downloads in the build, not gameplay.
"""
import sys, json, urllib.request, io
from pathlib import Path
from PIL import Image, ImageOps, ImageFilter
import numpy as np
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'WORLD159 asset build (CC0 ground material)'})
    with urllib.request.urlopen(req,timeout=35) as r:return r.read()
def photo(asset):
    info=json.loads(get('https://api.polyhaven.com/files/'+asset))
    url=info['diff']['1k']['jpg']['url']
    if not url.startswith('https://'):raise ValueError(url)
    return Image.open(io.BytesIO(get(url))).convert('RGB').resize((1024,1024),Image.Resampling.LANCZOS),url
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
forest,u=photo('forrest_ground_01')
dry,v=photo('withered_grass')
# Crossfade in broad, seamless organic regions; retain the real photographed blades.
x,y=np.meshgrid(np.arange(1024)*2*np.pi/1024,np.arange(1024)*2*np.pi/1024)
a=np.clip((.5+.28*np.sin(2*x+y+.8*np.sin(3*y))+.13*np.cos(x-3*y)-.28)*1.7,0,1)[...,None]*.62
f=np.asarray(forest,dtype=np.float32);d=np.asarray(dry,dtype=np.float32)
rgb=f*(1-a)+d*a
im=Image.fromarray(np.uint8(np.clip(rgb,0,255)),'RGB')
im.save(out/'ground_photo67.jpg',quality=88,optimize=True)
(out/'ground_photo67.sources.json').write_text(json.dumps({'license':'CC0','assets':[u,v],'size':[1024,1024]},indent=2))
print('Stage67 ground atlas:',(out/'ground_photo67.jpg').stat().st_size,'bytes',u,v)
