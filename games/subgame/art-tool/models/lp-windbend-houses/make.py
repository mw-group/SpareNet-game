import bpy,os,sys,math
from mathutils import Vector, Matrix
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(root,args)
names='house farm cabin hut shed shrine lighthouse pump'.split()
def show(folder='refs',views=((32,16),(215,14)),file='references',cols=4,size=390,h=328,samples=3):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=samples
 sc.cycles.use_denoising=False
 sc.cycles.max_bounces=0
 sc.view_settings.view_transform='Standard'
 sheet=file=='out/sheet'
 sc.render.film_transparent=not sheet
 sc.render.resolution_x=cols*size; sc.render.resolution_y=rowsH=h*len(names)*len(views)//cols
 sc.render.resolution_percentage=100
 if sheet:
  import book
  sc.render.resolution_y=rowsH=book.H
  book.stationery()
 sc.render.filepath=root+'/'+file+'.png'
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGBA'
 sc.render.filter_size=1.15
 bpy.ops.object.camera_add(location=(cols*size/2,-5000,rowsH/2),rotation=(math.pi/2,0,0))
 cam=sc.camera=bpy.context.object
 cam.data.type='ORTHO'; cam.data.ortho_scale=max(cols*size,rowsH); cam.data.clip_end=10000
 for i,name in enumerate(names):
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=root+'/'+folder+'/'+name+'.glb')
  objs=list(bpy.context.selected_objects)
  for ob in objs:
   m=ob.data.materials[0]
   t=m.node_tree
   v=t.nodes.new('ShaderNodeEmission')
   if folder=='refs':
    c=t.nodes.new('ShaderNodeVertexColor')
    c.layer_name=ob.data.color_attributes[0].name
   else:
    c=next(n for n in t.nodes if n.type=='TEX_IMAGE')
   if file=='night' and '-light' not in ob.name:
    tint=t.nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1;tint.inputs[2].default_value=(.045,.073,.21,1)
    t.links.new(c.outputs[0],tint.inputs[1]);c=tint
   t.links.new(c.outputs[0],v.inputs[0])
   t.links.new(v.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
  for k,(az,el) in enumerate(views):
   idx=i*len(views)+k
   if sheet:
    az,el={'house':[(205,12),(38,20)],'farm':[(29,10),(213,19)],'cabin':[(14,10),(211,16)],'hut':[(29,11),(214,14)],'shed':[(25,12),(212,19)],'shrine':[(24,9),(218,20)],'lighthouse':[(13,8),(217,13)],'pump':[(12,6),(226,11)]}[name][k]
   rot=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(-az),4,'Z')
   pts=[rot@v.co for ob in objs for v in ob.data.vertices]
   mn=Vector(map(min,zip(*pts))); mx=Vector(map(max,zip(*pts)))
   scale=min(size*.915/(mx.x-mn.x),h*.93/(mx.z-mn.z))
   cent=Vector((size*(idx%cols+.5),0,rowsH-(idx//cols+.5)*h))
   if sheet:cent,scale=book.place(i,k,name,pts,mx.x-mn.x,mx.z-mn.z)
   if file=='drive':
    scale=1280/(2*math.tan(math.radians(32.5))*[50,150][k])
   transform=Matrix.Translation(cent-(mx+mn)*.5*scale)@Matrix.Scale(scale,4)@rot
   if sheet:
    import ground
    ground.shadow(objs,transform,i)
   for ob in objs:
    clone=ob.copy(); sc.collection.objects.link(clone)
    clone.matrix_world=transform
  for ob in objs: bpy.data.objects.remove(ob,do_unlink=True)
 bpy.ops.render.render(write_still=True)
if 'refs' in args: show()
elif 'bake' in args:
 import atlas
 atlas.bake()
else:
 import lands,loom,atlas
 models=names
 if 'partial' in args:models=[n for n in names if n in args]
 if 'look' not in args:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  if not args or not os.path.isfile('atlas.jpg') or 'refresh' in args:atlas.bake()
  for model in models:
   loom.start();getattr(lands,model)();loom.build(model)
 if 'skip' not in args:
  names=models
  show('out',((31,14),(212,15)),'review',2 if len(names)<=3 else 4,530 if len(names)<=3 else 425,355)
if not args or 'audit' in args:
 import audit
 audit.report()
if 'angles' in args:
 show('out',[(0,1),(90,1),(180,1),(270,1)],'angles',4,347,196,5)
 show('out',[(37,3),(119,4),(221,1),(286,5)],'small',8,122,75,7)

 show('out',[(8,1)],'night',4,345,227,5)
 show('out',[(20,2),(20,1)],'drive',4,508,460,6)
if not args or 'sheet' in args:
 show('out',[(0,0)]*2,'out/sheet',4,400,418,24)
