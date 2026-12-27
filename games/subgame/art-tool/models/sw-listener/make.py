"""From the two local paint studies to out/sw-listener.glb.
    node blender.mjs make.py
Optional 'reuse' skips rasterizing the atlas during rig revisions.
The sheet reader can also be run directly with python3 sheet.py.
"""
import os,sys,json,struct,subprocess,shutil
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import bpy,bmesh,numpy as np
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from atlas import P,F,UV,W,tags,names
from gesture import roles,pose,skin
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=120
sc.unit_settings.system='METRIC'
D=np.diag([1.,-1.,1.])
idname='sw-listener'
python=shutil.which('python3') or '/opt/homebrew/bin/python3'
def plain(path):subprocess.run([python,path],check=True,timeout=145)
if 'reuse' not in sys.argv or not os.path.isfile('tmp/paper.jpg'):
 try:plain('paint.py')
 except Exception as e:
  print('using built-in baker',e)
  from paint import write,bake
  write('tmp/paper.jpg',bake())
def link(name,data):
 obj=bpy.data.objects.new(name,data)
 sc.collection.objects.link(obj)
 return obj
me=bpy.data.meshes.new('body')
me.from_pydata((P@D*.001).tolist(),[],F[:,::-1].tolist());me.update()
uv=me.uv_layers.new(name='Paper')
for i,p in enumerate(me.polygons):
 p.use_smooth=True
 for j,(x,y) in zip(p.loop_indices,UV[i,::-1]/1024):uv.data[j].uv=(x,1-y)
ob=link('body',me)
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
assert len(me.polygons)<=2600 and bm.calc_volume(signed=True)>0
tree=BVHTree.FromBMesh(bm)
pairs=[]
for a in bm.verts:
 for co,n,i,d in tree.find_nearest_range(a.co,.006):
  f=bm.faces[i]
  if a in f.verts or n.dot(a.normal)<.65:continue
  if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
  pairs.append((a.index,i,d,names[a.index],[names[k.index] for k in f.verts]))
def hits(tree):
 return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
print('Body',len(P),'verts',len(F),'triangles',len(hits(tree)),'crossings',len(pairs),'close',pairs[:6])
uvtree=BVHTree.FromPolygons([(x,y,0.) for x,y in UV.reshape(-1,2)],np.arange(3*len(F)).reshape(-1,3).tolist(),all_triangles=True)
print('UV overlaps',hits(uvtree)[:12])
bm.free()
mat=bpy.data.materials.new('Hammered ink');mat.use_nodes=True;mat.use_backface_culling=True
nt=mat.node_tree
tex=nt.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(os.path.abspath('tmp/paper.jpg'))
tex.image.name='Listener • ink';tex.location=(-400,290)
nt.nodes.active=tex
pbr=next(a for a in nt.nodes if a.type=='BSDF_PRINCIPLED')
pbr.inputs['Roughness'].default_value=1.
nt.links.new(tex.outputs['Color'],pbr.inputs['Base Color'])
me.materials.append(mat)
arm=link(idname,bpy.data.armatures.new(idname))
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(par,a,b) in roles.items():
 bone=arm.data.edit_bones.new(n);bone.head=D@a*.001;bone.tail=D@b*.001
 if par:bone.parent=arm.data.edit_bones[par]
bpy.ops.object.mode_set(mode='OBJECT')
ob.parent=arm
mod=ob.modifiers.new('Listener','ARMATURE');mod.object=arm
vg={n:ob.vertex_groups.new(name=n) for n in roles}
for j,weights in enumerate(W):
 assert len(weights)<=4 and abs(sum(weights.values())-1)<1e-6
 for n,w in weights.items():vg[n].add([j],float(w),'REPLACE')
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/body.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=97,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True,export_cameras=False,export_lights=False)
def read(path):
 with open(path,'rb') as fp:
  fp.seek(12);n,k=struct.unpack('<II',fp.read(8));g=json.loads(fp.read(n))
  length,k=struct.unpack('<II',fp.read(8));buf=bytearray(fp.read(length))
  return g,buf
g,buf=read('tmp/body.glb')
def package():
 g['buffers'][0]['byteLength']=len(buf)
 raw=json.dumps(g,separators=(',',':')).encode()
 raw+=b' '*(-len(raw)%4);buf.extend(b'\0'*(-len(buf)%4))
 with open('out/sw-listener.glb','wb') as fp:
  fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(buf),len(raw),b'JSON')+raw+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def attr(a,kind):
 v=np.asarray(a,dtype='<f4')
 buf.extend(b'\0'*(-len(buf)%4))
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
 buf.extend(v.tobytes())
 sp=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
 if kind=='SCALAR':sp.update(min=[float(v.min())],max=[float(v.max())])
 g['accessors'].append(sp)
 return len(g['accessors'])-1
assert g['images'][0]['mimeType']=='image/jpeg'
g['meshes'][0]['name']='body'
g['skins'][0]['name']=idname
idx={a['name']:i for i,a in enumerate(g['nodes'])}
print('nodes',idx)
# Bake the parent-relative transforms explicitly, retaining constant channels
# (including the root) even where the glTF exporter would remove them.
g['animations']=[]
arm.animation_data_create()
basis={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
def local(n,tr):
 par,a,_=roles[n]
 if par is None:return Quaternion(),Vector((0,0,0))
 r,t=tr[n];rp,tp=tr[par]
 rot=Matrix(basis[n].T@D@rp.T@r@D@basis[n]).to_quaternion()
 offset=Vector(basis[n].T@D@(rp.T@(r@a+t-tp)-a)*.001)
 return rot,offset
for name,length in [('listens',120),('uneasy',72)]:
 act=bpy.data.actions.new(name);act.use_fake_user=True;arm.animation_data.action=act
 times=np.arange(length+1,dtype=float)
 source=attr(times/30,'SCALAR')
 anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
 def channel(n,path,values):
  anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=idx[n],path=path)))
  anim['samplers'].append(dict(input=source,output=attr(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
 poses=[pose(name,t) for t in times]
 checks=[]
 for t,tr in enumerate(poses):
  posed=skin(P,W,tr)
  checks.append(len(hits(BVHTree.FromPolygons(posed.tolist(),F.tolist(),all_triangles=True))))
 print('baked',name,'max crossings',max(checks))
 for n in roles:
  pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
  node=g['nodes'][idx[n]]
  x,y,z,w=node.get('rotation',[0,0,0,1])
  base=Quaternion((w,x,y,z));origin=Vector(node.get('translation',[0,0,0]))
  qr=[];qt=[];last=None
  for t,tr in enumerate(poses):
   q,delta=local(n,tr)
   if last and q.dot(last)<0:q.negate()
   last=q
   pb.rotation_quaternion=q;pb.location=delta
   pb.keyframe_insert('rotation_quaternion',frame=t,group=n)
   pb.keyframe_insert('location',frame=t,group=n)
   R=base@q;R.normalize()
   qr.append((R.x,R.y,R.z,R.w));qt.append(tuple(origin+base@delta))
  channel(n,'translation',qt);channel(n,'rotation',qr)
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 arm.animation_data.action=None
 for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
package()
sc.frame_set(0);bpy.context.view_layer.update()
tex.image.pack()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/Listener.blend'))
# A single unlit Workbench contact print made in the same job.
def proof():
 arm.hide_render=True;ob.hide_render=True
 from math import radians,cos,sin
 for x,angle in zip((-3.65,-1.86,-.35,1.48,3.33),(0,-45,-90,-135,180)):
  a=radians(angle);m=link('impression',me);m.rotation_euler[2]=-a
  m.location=(x+.46*sin(a),.46*cos(a),0)
 cam=link('proof',bpy.data.cameras.new('proof'))
 cam.location=(0,-8,1.05);cam.rotation_euler[0]=radians(90);cam.data.type='ORTHO';cam.data.ortho_scale=9.35
 sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH'
 shade=sc.display.shading;shade.light='FLAT';shade.color_type='TEXTURE'
 shade.show_shadows=False;shade.show_cavity=False;shade.show_object_outline=False;shade.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_x=2244;sc.render.resolution_y=552;sc.render.resolution_percentage=100
 sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG'
 sc.render.filepath=os.path.abspath('tmp/workbench.png')
 bpy.ops.render.render(write_still=True)
try:proof()
except Exception as ex:print('Workbench',repr(ex))
if os.path.isfile('sheet.py') and 'skip-sheet' not in sys.argv:
 try:plain('sheet.py')
 except Exception as ex:print('Use python3 sheet.py to render from the export.',repr(ex))
