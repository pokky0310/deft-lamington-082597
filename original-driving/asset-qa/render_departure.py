"""Independent render of actual source-derived GLBs at the original upper vehicle lift.
Not a Unity runtime screenshot. QA camera and illumination deliberately distinct."""
import bpy,math,json,pathlib,sys,time
from mathutils import Vector,Quaternion,Matrix
base,out=map(pathlib.Path,sys.argv[sys.argv.index('--')+1:]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
start=time.time();conv=Matrix.Rotation(math.pi/2,4,'X')
# Work near the source exit to avoid precision loss, and present all actual source assets.
origin=Vector((-883.5,36.13,303))
def imported(filename,offset=True):
 before=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(base/filename))
 objects=list(set(bpy.data.objects)-before);binding=json.load(open(base/filename.replace('.glb','.binding.json')))
 expected={x['nativeName']:x for x in binding['nodes']};matches={o.name:o for o in objects if o.name in expected}
 assert len(matches)==len(expected),(filename,len(matches),len(expected))
 hidden=set()
 for name,r in expected.items():
  if not r['visible'] or r.get('sourceDrawDisabled'):
   o=matches[name];hidden.add(o);hidden.update(o.children_recursive)
 for o in hidden:o.hide_render=True;o.hide_viewport=True
 if offset:
  for o in objects:
   if o.parent not in objects:o.matrix_world=Matrix.Translation(conv@(-origin))@o.matrix_world
 print('IMPORTED',filename,len(matches),len(objects),flush=True)
 return objects,binding,matches
house,binding,match=imported('OriginalResidenceRuntime.glb')
for name in ('V68_lift_split_deck','V68_lift_platform_base','V72_H_inlay'):
 r=next(x for x in binding['nodes'] if x['originalName']==name);o=match[r['nativeName']];o.matrix_world=Matrix.Translation(Vector((0,0,6.106)))@o.matrix_world
terrain,_,_=imported('OriginalSouthCliffTerrain.glb')
road,_,_=imported('OriginalRoadInfrastructure.glb')
car,_,_=imported('OriginalStartupCar.glb',False)
# Source top platform (41.5, 7, .13) transformed by captured residence matrix. Original car heading.
q=Quaternion((math.sqrt(.5),0,-math.sqrt(.5),0))
m=conv@Matrix.Translation(Vector((0,.69,0)))@q.to_matrix().to_4x4()@conv.inverted()
for o in car:
 if o.parent not in car:o.matrix_world=m@o.matrix_world
camera=bpy.data.cameras.new('Departure inspection camera');cam=bpy.data.objects.new(camera.name,camera);bpy.context.collection.objects.link(cam)
cam.location=conv@Vector((10,7,12));target=conv@Vector((-4,1,-6));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camera.lens=30;camera.clip_end=600
scene=bpy.context.scene;scene.camera=cam
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=8;scene.cycles.use_denoising=False
scene.render.resolution_x=844;scene.render.resolution_y=390;scene.render.resolution_percentage=100
scene.world=bpy.data.worlds.new('QA sky');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.4,.56,.75,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.5
d=bpy.data.lights.new('QA sun','SUN');d.energy=2.3;o=bpy.data.objects.new(d.name,d);bpy.context.collection.objects.link(o);o.rotation_euler=(math.radians(28),math.radians(-27),math.radians(-18))
scene.view_settings.view_transform='AgX';scene.render.image_settings.file_format='PNG';scene.render.filepath=str(out/'departure-asset.png')
(out/'render-report.json').write_text(json.dumps({'scope':'Actual imported original house, split cliff terrain, roads and startup car at upper lift; original lift elevation +6.106; neutral QA camera/sun; not Unity.','houseSourceNodes':len(binding['nodes']),'terrainObjects':len(terrain),'roadObjects':len(road),'carObjects':len(car)},indent=2))
bpy.ops.render.render(write_still=True)
print('DEPARTURE_RENDER_PASS',time.time()-start,flush=True)
