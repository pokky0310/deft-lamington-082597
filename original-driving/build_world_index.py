"""Derive original road UUIDs/asset AABBs and independently sample exact source triangles.
Input is the pinned owner U03 manifest and staged U04 GLB binding files."""
import hashlib,json,pathlib,sys,collections,math
import numpy as np
P=pathlib.Path
capture,assets,out=map(P,sys.argv[1:4])
manifest=json.loads((capture/'scene-manifest.json').read_text())
ns=manifest['nodes'];gs=manifest['geometries'];root=manifest['scenes'][0]['root']
assert len(ns)==29298 and manifest['baseline']=='WORLD159 Stage207 mobile'
idx=json.loads((assets.parent.parent.parent/'Resources/World159/U04/native-scene-index.json').read_text())
buffers={}; bounds_cache={};geom_cache={}
def arr(a):
 d=a['data'];p=capture/d['file']
 if p not in buffers:buffers[p]=np.memmap(p,mode='r',dtype=np.uint8)
 dtype={'Float32Array':'<f4','Uint32Array':'<u4','Uint16Array':'<u2','Uint8Array':'u1','Int32Array':'<i4'}[d['type']]
 b=np.frombuffer(buffers[p],dtype=dtype,count=d['length'],offset=d['offset'])
 if 'itemSize' not in a:return b
 stride=a.get('stride',a['itemSize']);off=a.get('offsetElements',0);n=a['count'];k=a['itemSize']
 return np.lib.stride_tricks.as_strided(b[off:],shape=(n,k),strides=(stride*b.itemsize,b.itemsize))
def geom(g):
 if g not in geom_cache:
  d=gs[g];p=arr(d['attributes']['position']).astype(np.float64)
  geom_cache[g]=p
 return geom_cache[g]
def mat(a):return np.asarray(a,dtype=np.float64).reshape(4,4,order='F')
def box(n):
 g=n['geometry']
 if g not in bounds_cache:
  v=geom(g);lo=v.min(0);hi=v.max(0)
  bounds_cache[g]=np.array([[x,y,z,1] for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])])
 v=bounds_cache[g];m=mat(n['matrixWorld'])
 if 'instanceMatrix' in n and n['instanceCount']>0:
  raw=arr(n['instanceMatrix']).reshape(-1,16)[:n['instanceCount']]
  mats=raw.reshape(-1,4,4).transpose(0,2,1);a=(m[None,:,:]@mats@v.T[None,:,:]).transpose(0,2,1).reshape(-1,4)[:,:3]
 else:a=(m@v.T).T[:,:3]
 return a.min(0),a.max(0)
def vec(a):return dict(zip(('x','y','z'),map(float,a)))
def visible(uid):
 while uid:
  n=ns[uid]
  if not n['visible']:return False
  uid=n['parent']
 return True
def in_main(uid):
 while uid and uid!=root:uid=ns[uid]['parent']
 return uid==root
roads=[];chunks=[];triangles=[]
files=[]
for f in idx['scenes'][0]['assets']:
 if f=='007_World29_GroupedCompactMountains.glb' and (assets/'OriginalSouthCliffTerrain.glb').exists():files.extend(['OriginalSouthCliffTerrain.glb','OriginalDeferredMountains.glb'])
 else:files.append(f)
for file in files:
 if file=='OriginalResidenceRuntime.glb':continue
 b=json.loads((assets/P(file).with_suffix('.binding.json')).read_text())
 lo=np.full(3,np.inf);hi=np.full(3,-np.inf);count=0;drives=[];terrain=[];obstacles=[]
 buildings=any(key in file for key in ("World32_DetailedColoredHousing","World24_MegaMall","WaterfrontGlassTransition","CBDRearOffice","WORLD44_SurveyedInfill","WORLD45_RoadsideBlocks","WORLD46_ContextualAdditions","WORLD50_ProportionedBuildings","WORLD59_Supermarket","WORLD52_RoadsideInfill","WORLD56_Harbour_Opera","OriginalIndustrialCampus"))
 for row in b['nodes']:
  uid=row['uuid'];n=ns[uid]
  if not in_main(uid):raise ValueError(uid)
  if 'geometry' in n and n['type'] in ('Mesh','InstancedMesh') and visible(uid):
   try:l,h=box(n)
   except (KeyError,ValueError):continue
   if not np.isfinite(l).all() or not np.isfinite(h).all():continue
   lo=np.minimum(lo,l);hi=np.maximum(hi,h);count+=1
   if buildings and not any(n["userData"].get(key) for key in ("noCollision62","driveSurface11","tree47","tree48","roadMark116")) and all(manifest["materials"].get(mid,{}).get("properties",{}).get("opacity",1)>=.42 for mid in n.get("materials",[])):
    if (h-l)[1]>=.52 and (h-l)[0]>=.075 and (h-l)[2]>=.075:obstacles.append(uid)
  if n['type']=='Mesh' and visible(uid) and (n['name']=='WORLD143_SouthCliffTerrain' or n['name']=='WORLD36E_SingleJoinedMountainTerrain_Tile42'):
   terrain.append(uid)
  if n['userData'].get('driveSurface11') and n['type']=='Mesh':
   drives.append(uid);roads.append(uid)
   g=gs[n['geometry']];p=geom(n['geometry']);p=(mat(n['matrixWorld'])@np.column_stack([p,np.ones(len(p))]).T).T[:,:3]
   indices=arr(g['index']).reshape(-1).astype(int) if g.get('index') else np.arange(len(p))
   start=g['drawRange']['start'];end=g['drawRange']['count'];indices=indices[start:None if end is None else start+end]
   if len(indices)%3:raise ValueError(uid)
   triangles.append(p[indices].reshape(-1,3,3))
 if count:
  # Mirror Z between source and Unity; bounds are conservative source hulls.
  chunks.append(dict(filename=file,scene='U05_'+P(file).stem,minimum=vec([lo[0],lo[1],-hi[2]]),maximum=vec([hi[0],hi[1],-lo[2]]),roadUuids=drives,terrainUuids=terrain,obstacleUuids=obstacles,meshes=count,bytes=(assets/file).stat().st_size,always=file in ('OriginalRoadInfrastructure.glb','OriginalMainRemainder.glb','OriginalSouthCliffTerrain.glb','007_World29_GroupedCompactMountains.glb')))
 elif drives:raise ValueError('No visible bounds for drive surfaces')
assert len(roads)==155 and len(set(roads))==155
tri=np.concatenate(triangles)
# Source-compatible height probe projected in XZ. No fake plane.
a,b,c=tri[:,0],tri[:,1],tri[:,2];u=b-a;v=c-a
den=u[:,0]*v[:,2]-u[:,2]*v[:,0];valid=np.abs(den)>1e-10
def probe(x,y,z):
 with np.errstate(divide='ignore',invalid='ignore'):
  s=((x-a[:,0])*v[:,2]-(z-a[:,2])*v[:,0])/den
  t=(u[:,0]*(z-a[:,2])-u[:,2]*(x-a[:,0]))/den
 with np.errstate(invalid="ignore"):
  h=a[:,1]+s*u[:,1]+t*v[:,1]
  ok=valid&(s>=-1e-7)&(t>=-1e-7)&(s+t<=1+1e-7)&(h<=y+1.4)&(h>=y-2.8)
 return float(np.max(h[ok])) if np.any(ok) else None
# Evaluate the original residence entrance surfaces and lift top, not just the separate road asset.
extra=[]
for n in ns.values():
 if n['name'] in ('V71_road','V71_entry_walk','V71_garden_walk','V75_exterior_terrace','V68_lift_split_deck','WORLD143_SouthCliffTerrain'):
  g=gs[n['geometry']];p=geom(n['geometry']);p=(mat(n['matrixWorld'])@np.column_stack([p,np.ones(len(p))]).T).T[:,:3]
  if n['name']=='V68_lift_split_deck':p[:,1]+=6.106
  ix=arr(g['index']).reshape(-1).astype(int) if g.get('index') else np.arange(len(p))
  extra.append(p[ix].reshape(-1,3,3))
assert len(extra)==6
roadOnlyAtExit=probe(-883.5,36.82,303)
roadTriCount=len(tri)
# Restrict independent local QA to triangles overlapping the exit/road seam area.
allTri=np.concatenate([tri,*extra]);xlo=allTri[:,:,0].min(1);xhi=allTri[:,:,0].max(1);zlo=allTri[:,:,2].min(1);zhi=allTri[:,:,2].max(1)
tri=allTri[(xhi>=-930)&(xlo<=-800)&(zhi>=215)&(zlo<=335)]
a,b,c=tri[:,0],tri[:,1],tri[:,2];u=b-a;v=c-a;den=u[:,0]*v[:,2]-u[:,2]*v[:,0];valid=np.abs(den)>1e-10
samples=[]
for x in np.arange(-910,-815.1,1.):
 for z in np.arange(220,330.1,1.):
  q=probe(x,36.82,z)
  if q is not None:samples.append([float(x),q,float(z)])
data={'schema':'W159_U05_WORLD_1','baseline':manifest['baseline'],'sourceRoadNodes':len(roads),'roadTriangles':roadTriCount,'chunks':chunks,'scope':'Visible captured main-scene geometry bounds; 155 source driveSurface11 road meshes. No external deferred content or exact building collision inventory. Original road mesh itself, not approximated road plane.'}
out.mkdir(parents=True,exist_ok=True)
(out/'world-index.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
(out/'road-probe-report.json').write_text(json.dumps({'sourceRoadNodes':len(roads),'roadTriangles':roadTriCount,'chunks':len(chunks),'exitPlateauSamples':len(samples),'roadOnlyExitProbe':roadOnlyAtExit,'exitDeckCenterProbe':probe(-883.5,36.82,303),'samples':samples,'scope':'Source triangles ray-height calculation; ignores animated vehicle lift, which is separate source geometry.'},separators=(',',':'))+'\n')
print('U05_ROAD_SOURCE_PASS',len(roads),'road nodes',roadTriCount,'triangles',len(chunks),'visible asset chunks',len(samples),'exit-area source road grid hits')
print('exit top road query',probe(-883.5,36.82,303))
print('nearby assets:',[(x['scene'],round(x['bytes']/1e6,1)) for x in chunks if x['always'] or x['minimum']['x']<=-883.5+130 and x['maximum']['x']>=-883.5-130 and x['minimum']['z']<=-303+130 and x['maximum']['z']>=-303-130])
# Independent point-height connectivity, not a vehicle clearance/physics claim.
grid={(round(x),round(z)):y for x,y,z in samples}
start=min(grid,key=lambda p:math.hypot(p[0]+883.5,p[1]-303))
goal=min(grid,key=lambda p:math.hypot(p[0]+880.9,p[1]-235))
queue=collections.deque([start]);prev={start:None}
while queue:
 a=queue.popleft()
 if a==goal:break
 for dx,dz in ((1,0),(-1,0),(0,1),(0,-1)):
  b=(a[0]+dx,a[1]+dz)
  if b in grid and b not in prev and abs(grid[b]-grid[a])<=.65:prev[b]=a;queue.append(b)
path=[];b=goal if goal in prev else None
while b is not None:path.append([b[0],grid[b],b[1]]);b=prev[b]
path.reverse()
report=json.loads((out/'road-probe-report.json').read_text());report.pop('samples')
report.update(scope='Independent projected source triangle queries: original roads, exact residence road/terrace, source cliff terrain, original lift mesh shifted to upper level. No Unity runtime, wheel clearance or collision path assertion.',reachableGridPoints=len(prev),sourceDeckToCoastalRoadGridPath=bool(path),gridPathMeters=len(path)-1 if path else None,gridPath=path)
(out/'road-probe-summary.json').write_text(json.dumps(report,indent=2)+'\n')
print('EXIT_GRID_QA',len(grid),len(prev),len(path)-1 if path else 'NO PATH')
