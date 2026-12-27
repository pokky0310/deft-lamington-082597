#!/usr/bin/env python3
"""Deterministic, render-only batching of the verified WORLD159 residence GLB.
Source coordinates x,y,z (z up) -> native x,z,-y. All triangle indices retained.
Static vertex lighting is an approximate preview, not a visual parity claim.
Physics comes from separate original walk surfaces/structural geometry.
"""
from pathlib import Path
import sys, gzip, json, struct, hashlib, re, math, collections
import numpy as np
from mobile_mesh import simplify
SRC_SHA='3ece61cc7a1546cb1bcfd8663fe15dd167bbcb202aea454ce9fa8c2864461828'
SRC_URL='https://pokky0310.github.io/deft-lamington-082597/assets/CLIFF_HOUSE_V84_WORLD_mobile50.glb.gz'
SRC_MARKER='WORLD159 Stage207 — tight camera-space occlusion bounds and finer first-floor depth atlas'
# Same walkable surface name rules, and representative structural/furniture rules, as Stage207.
WALK=re.compile(r'^(?:CLIFF_HOUSE_V24[._]?glb_(?:47[6-9]|48[0-9]|49[0-7])|V83_spiral_(?:tread\d+|top_landing)|B1_floor|V68_stair_walkfloor|V68_B1_lift_landing|V69_(?:lab_floor|gallery_floor|gallery_wing_[LR]|display_pod_[LR]\d+|custom_platform)|CLIFF_HOUSE_V24[._]?glb(?:_1)?|V83_(?:ground_stair_oak|upper_floor_infill)|V75_exterior_terrace|V71_garden_walk|V71_entry_walk|V71_road|V72_pavilion_base|V72_pavilion_path|entry_floor|entry_join_wood59|entry_threshold82|terrace_threshold82|step58_\d+)$')
FURN=re.compile(r'^(?:V78_refined_(?:seat40|dineseat41|table40|bed47mattress|V76_study_chair_seat|V76_theater_seat|V75_bed_bench)|V72_sofa_(?:base|back|arm|cushion)|V72_table$|reading42_(?:seat|table)|tablebase40$|bed47base$|V78_island_cabinet_|cabinetIsland49|V77_bedroom_wardrobe$|fridge41_[01]$|V77_entry_cabinet$|V80_media_end_cab|V75_side_table_top$|V76_study_desk_support|V75_shower_glass$|V83_basement_guard_|V83_landing_glass|entry_glass[12]$|media42_wall$)')
STRUCT=re.compile(r'^(?:B1_(?:east|north|south)|V68_service_(?:partition|header)|V69_display_backplate|V83_basement_guard_(?:north|south|east|west)|V83_landing_glass|V84_fluted_spiral_core|V83_spiral_spine|V68_B1_stair_(?:rail|stringer))')
SKIP_WALL=re.compile(r'door|header|light|trim|louver|curtain|baluster|post|arm|nosing|dark_edge',re.I)
EXACT_FURN=re.compile(r'^(?:V78_sculpted_bath|V75_vanity_body|V78_refined_V76_theater_(?:back|arm|footrest)|V80_dresser$|nightstand47)')
DOOR_IDS={30,34,35,38,39,42,43}

def main():
 src=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
 packed=src.read_bytes(); assert hashlib.sha256(packed).hexdigest()==SRC_SHA,'Source hash differs from verified Stage207 snapshot'
 raw=gzip.decompress(packed); assert raw[:4]==b'glTF'; size,kind=struct.unpack_from('<II',raw,12); assert kind==0x4e4f534a
 d=json.loads(raw[20:20+size]); pos=20+size; bsize,btype=struct.unpack_from('<II',raw,pos); assert btype==0x004e4942; binbuf=memoryview(raw)[pos+8:pos+8+bsize]
 def accessor(i):
  a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; assert 'byteStride' not in v and 'sparse' not in a
  dtype={5126:'<f4',5125:'<u4',5121:'u1',5123:'<u2'}[a['componentType']]; dim={'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']]; arr=np.frombuffer(binbuf,dtype=dtype,count=a['count']*dim,offset=v.get('byteOffset',0)+a.get('byteOffset',0)); return arr.reshape((-1,dim)) if dim>1 else arr
 cell_size=float(sys.argv[3]); stats=[]; groups=collections.defaultdict(list); floors=[]; walls=[]; boxes=[]; names=[]; tris=0; source_meshes=0; removed=[]
 light=np.array([-0.42,0.83,-0.36],dtype=np.float32);light/=np.linalg.norm(light)
 def visit(idx,parent):
  nonlocal tris,source_meshes
  n=d['nodes'][idx]; mat=parent@np.array(n.get('matrix',np.eye(4).flatten(order='F')),dtype='f4').reshape((4,4),order='F'); name=n.get('name',f'node{idx}')
  if 'mesh' in n:
   for p in d['meshes'][n['mesh']]['primitives']:
    assert p.get('mode',4)==4
    srcp=accessor(p['attributes']['POSITION']); pp=srcp@mat[:3,:3].T+mat[:3,3]; pp=pp[:,[0,2,1]].copy();pp[:,2]*=-1; lo=pp.min(0);hi=pp.max(0);center=(lo+hi)/2; extent=hi-lo
    ix=accessor(p['indices']).astype(np.uint32) if 'indices' in p else np.arange(len(pp),dtype=np.uint32); assert len(ix)%3==0 and ix.max()<len(pp)
    tt=ix.reshape((-1,3)); tris+=len(tt);source_meshes+=1
    # Compute source geometric normals once, then bake matte illumination into vertex colors.
    normals=np.zeros_like(pp); t=pp[tt]; face=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);
    for k in range(3):np.add.at(normals,tt[:,k],face)
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-9)
    m=d['materials'][p['material']] if 'material' in p else {}; base=np.array(m.get('pbrMetallicRoughness',{}).get('baseColorFactor',[1,1,1,1]),dtype='f4'); alpha=m.get('alphaMode','OPAQUE')=='BLEND'
    vc=accessor(p['attributes']['COLOR_0']).astype('f4')/255 if 'COLOR_0' in p['attributes'] else np.ones((len(pp),4),dtype='f4'); vc*=base
    # Broad, soft directional light + ambient; preserve source RGB and alpha as inputs.
    intensity=(.76+.24*np.abs(normals@light))[:,None]; vc[:,:3]=vc[:,:3]*intensity+np.array(m.get('emissiveFactor',[0,0,0]),'f4')*.35
    vc=np.rint(np.clip(vc,0,1)*255).astype('u1')
    # Large meshes keep independent bounds. Blend meshes stay smaller to reduce sorting error.
    cell=5 if alpha else 8
    key=(int(alpha), math.floor(float(center[0])/cell),math.floor(float(center[1])/3.7),math.floor(float(center[2])/cell),idx if max(extent)>19 else -1)
    mp,mi,mc,err,color_err=simplify(pp,ix,vc,normals,alpha,cell_size)
    stats.append((len(ix)//3,len(mi)//3,err,color_err,bool(alpha)))
    groups[key].append((mp,mi,mc)); names.append({'name':name,'triangles':len(tt),'cell':list(key)})
    # Original surface and wall rule approximation; independent of rendering batches.
    xspan,zspan,hspan=float(extent[0]),float(extent[2]),float(extent[1]); src_lx,src_ly,src_lz=float(lo[0]),float(-hi[2]),float(lo[1]); src_hx,src_hy,src_hz=float(hi[0]),float(-lo[2]),float(hi[1]);
    if src_hz>=-6.3 and src_lz<=7.9:
     if WALK.match(name): floors.append(pp[tt].reshape((-1,3)).astype('<f4'))
     else:
      found=re.match(r'^CLIFF_HOUSE_V24[._]?glb_(\d+)$',name);num=int(found[1]) if found else -1
      thin=hspan>1.5 and min(xspan,zspan)<.48 and max(xspan,zspan)>1.2 and src_lx>=-6.5 and src_hx<=47.5 and src_ly>=-4.5 and src_hy<=42.5
      struct=bool(STRUCT.match(name)); block=395<=num<=433; furn=bool(FURN.match(name)) or 444<=num<=451 or 454<=num<=472 or bool(EXACT_FURN.match(name)); door=name=='entry_door' or num in DOOR_IDS or re.match(r'^V78_refined_V77_fridge_door[01]$',name)
      if furn or door or name=='entry_side2':
       if name=='entry_side2':
        for x0,x1 in [(float(lo[0]),33.03),(34.37,float(hi[0]))]:
         if x1>x0:boxes.append({'name':name,'min':[x0,float(lo[1]),float(lo[2])],'max':[x1,float(hi[1]),float(hi[2])]})
       else: boxes.append({'name':name,'min':lo.tolist(),'max':hi.tolist()})
      elif block or ((thin or struct) and not SKIP_WALL.search(name)): walls.append(pp[tt].reshape((-1,3)).astype('<f4'))
  for c in n.get('children',[]):visit(c,mat)
 for root in d['scenes'][d.get('scene',0)]['nodes']:visit(root,np.eye(4,dtype='f4'))
 print('source triangles',tris,'source mesh primitives',source_meshes,'render groups',len(groups),'walk surfaces',len(floors),'structural parts',len(walls),'boxes',len(boxes),flush=True)
 assert tris==2825291 and source_meshes==4038 # scene-reachable primitives; file inventory includes unused nodes
 # Pack grouped geometry into a fresh GLB with only two shared unlit materials.
 data=bytearray(); doc={'asset':{'version':'2.0','generator':'WORLD159 Native N01 batching'},'extensionsUsed':['KHR_materials_unlit'],'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[{'name':'Baked opaque','pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':1},'extensions':{'KHR_materials_unlit':{}},'doubleSided':True},{'name':'Baked glass','alphaMode':'BLEND','pbrMetallicRoughness':{'baseColorFactor':[1,1,1,1],'metallicFactor':0,'roughnessFactor':1},'extensions':{'KHR_materials_unlit':{}},'doubleSided':True}],'buffers':[],'bufferViews':[],'accessors':[]}
 def pack(arr,ctype,typ,target,normalized=False):
  while len(data)%4:data.append(0)
  start=len(data);raw=arr.tobytes();data.extend(raw); vi=len(doc['bufferViews']);doc['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':len(raw),'target':target}); ai=len(doc['accessors']);a={'bufferView':vi,'componentType':ctype,'count':len(arr),'type':typ};
  if normalized:a['normalized']=True
  if typ=='VEC3':a['min']=arr.min(0).tolist();a['max']=arr.max(0).tolist()
  doc['accessors'].append(a);return ai
 out_tris=0
 for key,parts in sorted(groups.items()):
  pp=np.concatenate([p[0] for p in parts]).astype('<f4');vc=np.concatenate([p[2] for p in parts]);ix=[];start=0
  for p,i,v in parts:ix.append(i+start);start+=len(p)
  ix=np.concatenate(ix).astype('<u4');out_tris+=len(ix)//3
  # Recenter each batch for stable local bounds and transform culling.
  origin=(pp.min(0)+pp.max(0))/2;pp-=origin
  attrs={'POSITION':pack(pp,5126,'VEC3',34962),'COLOR_0':pack(vc,5121,'VEC4',34962,True)}; ii=pack(ix,5125,'SCALAR',34963); mi=len(doc['meshes']); node=len(doc['nodes']);label='batch_'+'_'.join(map(str,key));doc['meshes'].append({'name':label,'primitives':[{'attributes':attrs,'indices':ii,'material':key[0],'mode':4}]});doc['nodes'].append({'name':label,'mesh':mi,'translation':origin.tolist()});doc['scenes'][0]['nodes'].append(node)
 assert out_tris<=tris
 while len(data)%4:data.append(0)
 doc['buffers']=[{'byteLength':len(data)}]; jb=json.dumps(doc,separators=(',',':')).encode();jb+=b' '*(-len(jb)%4)
 glb=struct.pack('<4sII',b'glTF',2,12+8+len(jb)+8+len(data))+struct.pack('<II',len(jb),0x4e4f534a)+jb+struct.pack('<II',len(data),0x004e4942)+data
 (out/'house_batched.glb').write_bytes(glb)
 fs=np.concatenate(floors);ws=np.concatenate(walls); (out/'walk_faces.bin').write_bytes(fs.tobytes()); (out/'wall_faces.bin').write_bytes(ws.tobytes());(out/'collision_boxes.json').write_text(json.dumps(boxes,separators=(',',':')))
 report={'source':SRC_URL,'source_gzip_sha256':SRC_SHA,'verified_web_marker':SRC_MARKER,'file_meshes_total':len(d['meshes']),'file_triangles_total':3437556,'source_mesh_primitives':source_meshes,'source_triangles':tris,'render_batches':len(groups),'render_triangles':out_tris,'render_materials':2,'baked_vertex_lighting':'approximate, no runtime direct lights','walk_surface_meshes':len(floors),'walk_triangles':len(fs)//3,'wall_meshes':len(walls),'wall_triangles':len(ws)//3,'box_colliders':len(boxes),'glb_bytes':len(glb),'cell_m':cell_size,'optimized_primitives':sum(a>b for a,b,*_ in stats),'max_sampled_surface_distance_m':max(x[2] for x in stats),'max_color_delta_8bit':max(x[3] for x in stats),'glass_original_triangles':sum(x[0] for x in stats if x[4]),'glass_output_triangles':sum(x[1] for x in stats if x[4]),'limitations':'Original asset, not all later browser runtime layout changes; static doors; native collisions are a subset and approximations.'}
 (out/'inventory.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)); print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
