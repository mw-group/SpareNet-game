import bpy,os,sys,math
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
def render_set(path,prefix,views,width=960,height=540,ref=False):
 clear()
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=3 if ref else 8
 sc.cycles.use_denoising=False
 sc.cycles.device='CPU'
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('world')
 sc.world.use_nodes=True
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.947,.869,.728,1)
 if prefix=='s':
  # A studio background only. All object shaders are pure emission.
  w=sc.world.node_tree
  g=w.nodes.new('ShaderNodeTexCoord')
  split=w.nodes.new('ShaderNodeSeparateXYZ')
  w.links.new(g.outputs['Generated'],split.inputs[0])
  m=w.nodes.new('ShaderNodeMapRange')
  m.inputs[1].default_value=-.4
  m.inputs[2].default_value=.12
  w.links.new(split.outputs[2],m.inputs[0])
  r=w.nodes.new('ShaderNodeValToRGB')
  r.color_ramp.elements[1].color=(.97,.891,.75,1)
  r.color_ramp.elements[0].color=(.53,.748,.79,1)
  r.color_ramp.interpolation='EASE'
  w.links.new(m.outputs[0],r.inputs[0])
  w.links.new(r.outputs[0],w.nodes.get('Background').inputs[0])
 for ob in list(sc.objects):
  for m in ob.data.materials:
   print('mat',m.name)
   m.use_nodes=True
   nodes=m.node_tree.nodes
   if ref:
    inputnode=nodes.new('ShaderNodeVertexColor')
    inputnode.layer_name=ob.data.color_attributes[0].name
   else:
    inputnode=next(n for n in nodes if n.type=='TEX_IMAGE')
   out=nodes.new('ShaderNodeEmission')
   m.node_tree.links.new(inputnode.outputs[0],out.inputs[0])
   m.node_tree.links.new(out.outputs[0],next(n for n in nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
 bpy.ops.object.camera_add()
 sc.camera=cam=bpy.context.object
 sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
 for name,eye,look,angle in views:
  cam.location=eye;cam.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
  cam.data.angle=math.radians(angle)
  if prefix=='s' and name in ['valve','pendant','cedar']:
   sc.render.resolution_x=round(width*528/1600)
   sc.render.resolution_y=round(width*336/1600)
  sc.render.filepath=os.path.abspath('tmp/'+prefix+name+'.png')
  bpy.ops.render.render(write_still=True)
views=[('front',(0,-4.5,1.55),(0,3,1.22),85),('back',(0,4.5,1.55),(0,-3,1.22),85),('east',(-2,0,1.55),(4,0,1.55),100),('west',(2,0,1.55),(-4,0,1.55),100),('quarter',(-3.6,-5.2,2.4),(.65,2.8,1.1),78)]
if 'ref' in args:
 render_set('refs/room2.glb','ref',views,ref=True)
if 'probe' in args:
 import check
 check.geo()
def export():
 import json,struct
 path=os.path.abspath('out/room2.glb')
 bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_normals=True,export_texcoords=True,export_image_format='AUTO',export_image_quality=97,export_keep_originals=False,export_cameras=False,export_lights=False,export_animations=False,export_morph=False,export_extras=False)
 f=open(path,'rb').read()
 n=struct.unpack_from('<I',f,12)[0]
 g=json.loads(f[20:20+n])
 # Keep the Foundry image and sampler shared by the shade and the lit glass.
 unique=[]
 for m in g['materials']:
  ref=m['pbrMetallicRoughness']['baseColorTexture']
  tex=g['textures'][ref['index']]
  if tex not in unique:unique.append(tex)
  ref['index']=unique.index(tex)
  m['name']='lit_shine' if m['name'].startswith('lit_shine') else 'solid'
  m['doubleSided']=True
  m['pbrMetallicRoughness']['roughnessFactor']=.75
 g['textures']=unique
 data=json.dumps(g,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4)
 open(path,'wb').write(struct.pack('<4sIII4s',b'glTF',2,len(f)-n+len(data),len(data),b'JSON')+data+f[20+n:])
def plate(test=False):
 shots=[('serve',(0,4.52,1.68),(0,-2,1.37),91),
  ('return',(-2.47,-3.78,1.60),(2.25,2.74,1.35),86),
  ('valve',(-2.315,-2.68,1.3),(-3.75,-1.72,1.06),57),
  ('pendant',(2.24,2.47,2.45),(2.30,3.40,2.704),55),
  ('cedar',(1.315,4.14,.83),(2.08,5.98,.381),72)]
 render_set('out/room2.glb','s',shots,1600 if test else 3200,636 if test else 1272)
 import subprocess
 subprocess.run(['python3','sheet.py'],check=True)
if 'plate' in args:plate()
if not any(x in args for x in ['ref','probe','plate']):
 import subprocess
 if 'fast' not in args:subprocess.run(['python3','-c','import paint;paint.generate()'],check=True)
 clear()
 import model
 model.build()
 export()
 import check
 check.geo()
 views[-1]=('quarter',(-2.88,-4.87,1.92),(1.75,2.37,1.23),83)
 views+=[('detail',(-1.74,-2.68,1.44),(-3.83,-1.27,1.1),62)]
 views.extend([('props',(0,3.48,.95),(-1.44,6,.42),82),('bulb',(1.57,2.5,2.39),(2.3,3.4,2.71),47),('reverse',(2.89,4.98,1.81),(-1.1,-1.9,1.16),84)])
 if 'mesh' not in args:
  if 'test' in args:plate(True)
  else:
   render_set('out/room2.glb','v',views,1120,630)
   plate()
   subprocess.run(['python3','check.py'],check=True)
