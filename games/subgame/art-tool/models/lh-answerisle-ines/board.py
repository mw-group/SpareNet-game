"""Studio turntable. Build an orthographic sheet directly from the evaluated GLB."""
import bpy,math,numpy as np
from mathutils import Matrix,Vector
from fit import pose
def board(root,scene,obj,rig,view):
 rig.data.pose_position='REST'
 # Filmstrip studies of the raised-arm gestures
 for name,num in [('wave',18),('cheer',14)]:
  pose(rig,name,num)
  for i,theta in enumerate((0,43,115,165)):
   view(name+'study'+str(i),theta,5,500,580,1.78,(0,0,.88))
 pose(rig,'walk',5)
 cam=scene.camera
 cam.data.type='PERSP';cam.data.lens=42
 cam.data.clip_end=100
 a=math.radians(32)
 target=Vector((0,0,.85))
 pose(rig,'talk',19)
 cam.location=(.42,-2.45,1.21)
 cam.rotation_euler=(Vector((0,0,1.14))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.lens=58
 scene.render.resolution_x=1080;scene.render.resolution_y=740
 scene.render.filepath=root+'/tmp/talk_camera.png'
 bpy.ops.render.render(write_still=True)
 pose(rig,'walk',5)
 cam.data.lens=42
 for d in [6,9]:
  cam.location=target+Vector((0,math.cos(a),math.sin(a)))*d
  cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
  scene.render.resolution_x=1024;scene.render.resolution_y=600
  scene.render.filepath=root+'/tmp/game%d.png'%d
  bpy.ops.render.render(write_still=True)
 # Two rows of evaluated surfaces in a common camera space. Units here are final pixels.
 width=1600;height=1110
 shadows=[]
 def add(name,frame,x,baseline,az,el,maxw,maxh,drop):
  if name:pose(rig,name,frame)
  else:rig.data.pose_position='REST'
  bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get()
  m=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
  a,b=math.radians(az),math.radians(el)
  viewmat=Vector((-math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),-math.sin(b))).to_track_quat('-Z','Y').inverted().to_matrix().to_4x4()
  m.transform(viewmat)
  points=np.array([v.co[:] for v in m.vertices])
  lo=points.min(0);hi=points.max(0)
  k=min(maxh/(hi[1]-lo[1]),maxw/(hi[0]-lo[0]))
  m.transform(Matrix.Translation((x-k*(hi[0]+lo[0])*.5,baseline-k*lo[1]+drop,0))@Matrix.Scale(k,4))
  o=bpy.data.objects.new(name or 'turn',m);scene.collection.objects.link(o)
  shadows.append((x,baseline,maxw*(.22 if name else .29),12 if name else 16,.15 if drop else .24))
  if name:
   font=bpy.data.curves.new(name,'FONT')
   font.body=name.upper();font.size=28;font.space_character=1.28
   font.align_x='CENTER';font.align_y='CENTER'
   title=bpy.data.objects.new('caption',font)
   scene.collection.objects.link(title);title.location=(x,37,1)
   title.data.materials.append(ink)
 def material(name,img=None):
  m=bpy.data.materials.new(name)
  if img:
   m.use_nodes=True;t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img
   m.node_tree.nodes.active=t
  return m
 ink=material('Kelp Ink');ink.diffuse_color=(.037,.106,.088,1)
 for x,theta,pitch in [(200,0,0),(593,90,0),(992,180,0),(1392,39,4)]:add('',0,x,463,theta,pitch,370,596,0)
 poses=[('walk',5,155,32,0),('wave',14,0,1,0),('fish',18,58,4,0),('pick',10,24,17,0),('sit',9,20,7,0),('cheer',13,-6,3,23)]
 for i,(name,f,theta,pitch,drop) in enumerate(poses):
  add(name,f,(i+.5)*width/6,74,theta,pitch,247,296 if name!='sit' else 264,drop)
 obj.hide_render=True
 # paper and painted contact shadows
 y,x=np.mgrid[:height,:width].astype('f')
 rgb=np.where((y>423)[...,None],np.array([253,248,237]),np.array([223,239,228])).astype('f')
 rgb+=np.random.default_rng(527).normal(0,1.22,x.shape)[...,None]
 rgb+=np.where(y>423,5*np.cos((y-889)/281)-2,2*np.cos((x-850)/731))[...,None]
 for xx,yy,w,h,opacity in shadows:
  rgb-=np.exp(-((x-xx)/w)**2-((y-yy)/h)**2)[...,None]*np.array([171,183,170])*opacity
 rgba=np.ones((height,width,4),dtype='f');rgba[:,:,:3]=np.clip(rgb/255,0,1)
 img=bpy.data.images.new('Backdrop',width,height,alpha=False)
 img.pixels.foreach_set(rgba.ravel());img.update()
 bpy.ops.mesh.primitive_plane_add(size=1,location=(width/2,height/2,-460))
 plane=bpy.context.object;plane.scale=(width,height,1);plane.data.materials.append(material('Backdrop',img))
 cam.data.type='ORTHO';cam.data.ortho_scale=width;cam.data.clip_end=5000;cam.data.clip_start=.5
 cam.location=(width/2,height/2,1240);cam.rotation_euler=(0,0,0)
 scene.render.film_transparent=False;scene.display.render_aa='32'
 scene.render.resolution_x=width;scene.render.resolution_y=height
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGB'
 scene.render.filepath=root+'/out/sheet.png'
 bpy.ops.render.render(write_still=True)
