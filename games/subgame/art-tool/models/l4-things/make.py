"""Run node blender.mjs make.py to rebuild, or pass -- snowman etc. for a study."""
import bpy, sys,os,subprocess,json
from mathutils import Vector,Matrix
from math import radians
sys.path.insert(0,os.getcwd())
import models,mesh
from audit import audit
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[x for x in args if x!='--']
budget={'snowman':460,'sled':420,'lever':70,'lever-base':260,'whirl':110,'whirl-sails':160,'flags':220,'fence':200,'star':120}
items=args or list(budget)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
def py(*args):subprocess.run(['/opt/homebrew/bin/python3',*args],check=True)
py('paint.py')
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
mat=bpy.data.materials.new('set')
if not mat.node_tree:mat.use_nodes=True
nodes=mat.node_tree.nodes
nodes.clear();tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/half.png'))
output=nodes.new('ShaderNodeOutputMaterial');em=nodes.new('ShaderNodeEmission')
mat.node_tree.links.new(tex.outputs[0],em.inputs[0]); mat.node_tree.links.new(em.outputs[0],output.inputs[0])
obs={};counts={}
for k in items:
 mesh.start(k);getattr(models,k.replace('-','_'))()
 ob,shells=mesh.finish(mat)
 audit(ob,k)
 obs[k]=ob;counts[k]=[len(ob.data.polygons),shells]
 assert counts[k][0]<=budget[k], (k,counts[k][0])
 ob.hide_render=True
if not args:
 # Check the files in the target orientation. The only material substitution here
 # is the unlit preview of the same atlas reduced to the game's resolution.
 for name in items:
  bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/m4-'+name+'.glb'),merge_vertices=False)
  imported=bpy.context.selected_objects
  assert len(imported)==1
  obj=imported[0]
  assert obj.type=='MESH' and len(obj.data.polygons)==counts[name][0] and len(obj.data.materials)==1
  assert obj.data.materials[0].name.startswith('set')
  assert all(abs(obj.matrix_world[i][j]-(1 if i==j else 0))<1e-5 for i in range(4) for j in range(4))
  obj.data.materials[0]=mat
  obj.hide_render=True
  obs[name]=obj
 geo=nodes.new('ShaderNodeNewGeometry')
 cull=nodes.new('ShaderNodeMixShader')
 back=nodes.new('ShaderNodeBsdfTransparent')
 mat.node_tree.links.new(geo.outputs['Backfacing'],cull.inputs[0])
 mat.node_tree.links.new(em.outputs[0],cull.inputs[1])
 mat.node_tree.links.new(back.outputs[0],cull.inputs[2])
 mat.node_tree.links.new(cull.outputs[0],output.inputs[0])
with open('tmp/stats.json','w') as f:json.dump(counts,f)
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3;scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.view_settings.view_transform='Standard'
camera=bpy.data.cameras.new('Study');camera.type='ORTHO'
cam=bpy.data.objects.new('Study',camera);scene.collection.objects.link(cam);scene.camera=cam
camera.clip_end=500
def render(filename,width,height,shots):
 things=[]
 for name,x,y,w,h,az,el in shots:
  orig=obs[name];obj=bpy.data.objects.new(name,orig.data);scene.collection.objects.link(obj);things.append(obj)
  rot=Matrix.Rotation(radians(el),4,'X') @ Matrix.Rotation(radians(-az),4,'Z')
  coords=[rot @ v.co for v in obj.data.vertices]
  x0,x1=min(v.x for v in coords),max(v.x for v in coords)
  z0,z1=min(v.z for v in coords),max(v.z for v in coords)
  scale=min(w/(x1-x0),h/(z1-z0))
  obj.matrix_world=Matrix.Translation(Vector(((x-(x1+x0)*scale*.5)/100,0,(-y-(z1+z0)*scale*.5)/100))) @ Matrix.Scale(scale/100,4) @ rot
 scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
 cam.location=(width*.005,-150,-height*.005);cam.rotation_euler=(radians(90),0,0)
 camera.ortho_scale=max(width,height)/100
 scene.render.filepath=os.path.abspath('tmp/'+filename+'.png')
 bpy.ops.render.render(write_still=True)
 for ob in things:bpy.data.objects.remove(ob,do_unlink=True)
def study(items,filename):
 shots=[]
 for row,k in enumerate(items):
  for col,(az,el) in enumerate([(0,4),(90,4),(180,6),(-90,5),(36,22),(-143,26),(-26,16)]):
   size=260 if col<6 else 75
   shots.append((k,col*276+138,row*280+140,size,size,az,el))
 render(filename,1932,280*len(items),shots)
study(items,'study')
py('review.py')

if args:
 render('detail',1440,600,[(items[0],240+480*i,300,464,560,a,b) for i,(a,b) in enumerate([(0,2),(42,13),(-138,15)])])
 py('review.py','detail')
if args and {'star','whirl-sails','fence','flags','whirl'}.issubset(items):
 render('tops',1600,1240,[
 ('star',256,247,460,450,14,61),('whirl-sails',795,247,520,450,22,60),('whirl-sails',1334,247,490,450,-116,-53),('flags',540,797,1040,546,9,2),('fence',1315,670,550,395,-9,9),('whirl',1300,1027,770,400,-47,12)])
 py('review.py','tops')

if not args:
 import board
 py('verify.py')
 shots=[(k,x*2,y*2,w*2,h*2,az,el) for k,_,_,_,pair in board.groups for x,y,w,h,az,el in pair]
 scene.cycles.samples=4
 render('models',2*board.WIDTH,2*board.HEIGHT,shots)
 py('board.py')
 with open('out/notes.md','w',encoding='utf-8') as notes:
  notes.write("""# The High Pass

All nine files embed the same 1024 × 1024 JPEG in the base colour of `set`. The sheet shows the reimported GLBs unlit with the atlas reduced to 512 × 512. Shell counts join vertices across UV seams.

| Model | Triangles | Limit | Loose shells |
| --- | ---: | ---: | ---: |
""")
  for k in ['lever','lever-base','flags','fence','whirl','whirl-sails','sled','snowman','star']:
   triangles,parts=counts[k]
   notes.write(f'| m4-{k} | {triangles} | {budget[k]} | {parts} |\n')
  notes.write("""
The wheel has four sails as requested. The star collectible keeps the three planted stars in the reference. Both moving parts retain their local pivots.

The lever grip still shows facets close up. The straw stars read best from above, and the stitching on the satchel softens at 512.

Rebuild from the project folder with `node blender.mjs make.py`.
""")
