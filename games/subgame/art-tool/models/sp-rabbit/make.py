"""Build and preview Saffron with node blender.mjs make.py.
Optional 'face' renders expression and angle studies. 'all' renders five proof angles per action, 'sheet' builds the
presentation, 'check' checks non-neighbour triangle intersections at 30 fps.
The default is to export, check the complete set of clips and make the sheet.
"""
import os, sys, bpy
home=os.path.abspath(os.path.dirname(__file__))
os.chdir(home);sys.path.insert(0,home)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/sp-moves.glb'),bone_heuristic='BLENDER')
arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
for o in list(bpy.context.scene.objects):
 if o!=arm:bpy.data.objects.remove(o,do_unlink=True)
import numpy as np, sculpt as m, paint, mathutils
from mathutils import Vector
from anim import A,names
scene=bpy.context.scene
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
scene.view_settings.view_transform='Standard'
def jpeg(T,file):
 img=bpy.data.images.new('Honey',1024,1024,alpha=False)
 buf=np.ones((1024,1024,4),'f');buf[:,:,:3]=T[::-1]/255
 img.pixels.foreach_set(buf.ravel());img.update()
 img.filepath_raw=os.path.abspath(file)
 img.file_format='JPEG';img.save(quality=97)
if 'reuse' not in args:
 paint.ambient(m.original_surface)
 after,before=paint.atlas(1 if 'quick' in args else 2)
 jpeg(after,'tmp/paint.jpg')
 jpeg(before,'tmp/before.jpg')
img=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'))
arm.animation_data_clear()
objects=[]
for isteam in (False,True):
 name='team' if isteam else 'body'
 if name in bpy.data.materials:bpy.data.materials[name].name='retired'
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 ns=mat.node_tree.nodes;bs=ns.get('Principled BSDF')
 tex=ns.new('ShaderNodeTexImage');tex.image=img;ns.active=tex
 mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
 sel=[(k,q,uv) for k,q,uv in m.F if (k in m.team)==isteam]
 ind=np.unique([q for k,q,uv in sel]);idm={i:j for j,i in enumerate(ind)}
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(m.P[ind]*.001,[],[[idm[i] for i in q] for k,q,uv in sel])
 mesh.update();mesh.materials.append(mat)
 uvmap=mesh.uv_layers.new(name='UVMap')
 for poly,(k,q,uv) in zip(mesh.polygons,sel):
  x,y,w,h=m.charts[k]
  for li,(u,v) in zip(poly.loop_indices,uv):
   uvmap.data[li].uv=((x+u*w)/1024,1-(y+v*h)/1024)
  poly.use_smooth=True
 ob=bpy.data.objects.new(name,mesh);scene.collection.objects.link(ob)
 groups={b.name:ob.vertex_groups.new(name=b.name) for b in arm.data.bones}
 for j,i in enumerate(ind):
  for bone,w in m.W[i].items():groups[bone].add([j],w,'REPLACE')
 mod=ob.modifiers.new('Skeleton','ARMATURE');mod.object=arm;ob.parent=arm
 objects.append((ob,ind))
print('model',len(m.F))
import deliver
deliver.write(objects,"tmp/paint.jpg")
# Read the deliverable back into a clean scene. All proof renders use these
# reimported meshes, with the texture node made active for flat Workbench.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30
scene.view_settings.view_transform='Standard'
bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sp-rabbit.glb'),bone_heuristic='BLENDER')
arm=next(o for o in scene.objects if o.type=='ARMATURE')
assert len(arm.data.bones)==42 and len(bpy.data.actions)==21
# Blender may generate a hidden Icosphere as a bone display helper.
for ob in list(scene.objects):
 if ob.type=="MESH" and any(pb.custom_shape==ob for pb in arm.pose.bones):bpy.data.objects.remove(ob,do_unlink=True)
assert {ob.name for ob in scene.objects if ob.type=='MESH'}=={'team','body'}
for name in ('body','team'):
 ob=scene.objects[name]
 ns=ob.data.materials[0].node_tree.nodes
 tex=next(n for n in ns if n.type=='TEX_IMAGE')
 ns.active=tex
 img=tex.image
 assert tuple(img.size)==(1024,1024)
 assert len(ob.data.color_attributes)==0 and ob.data.shape_keys is None
print('Reopened exported GLB. Meshes and 1024px base color OK.')
arm.animation_data_clear()
D=bpy.data.cameras.new('Proof');cam=bpy.data.objects.new('Proof',D);scene.collection.objects.link(cam);scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_specular_highlight=False;sh.show_cavity=False;sh.show_shadows=False;sh.show_object_outline=False
scene.display.render_aa='16'
def frame(name,action=None,f=0,angle=0,tilt=0,w=480,h=800,scale=1.81,ctr=(0,0,.82),track=False):
 if action:
  if not arm.animation_data:arm.animation_data_create()
  arm.animation_data.action=None
  for bone in arm.pose.bones:bone.matrix_basis=mathutils.Matrix.Identity(4)
  arm.animation_data.action=bpy.data.actions[action]
  scene.frame_set(f)
 else:
  arm.animation_data_clear()
  for bone in arm.pose.bones:bone.matrix_basis=mathutils.Matrix.Identity(4)
  bpy.context.view_layer.update()
 a,b=np.radians([angle,tilt])
 cam.location=Vector(ctr)+Vector((np.sin(a)*np.cos(b),-np.cos(a)*np.cos(b),np.sin(b)))*5
 cam.rotation_euler=(Vector(ctr)-cam.location).to_track_quat('-Z','Y').to_euler()
 if track and action:
  head=arm.pose.bones['head']
  delta=arm.matrix_world@head.matrix@head.bone.matrix_local.inverted()@arm.matrix_world.inverted()
  cam.location=delta@cam.location
  cam.rotation_euler=(delta.to_quaternion()@cam.rotation_euler.to_quaternion()).to_euler()
 D.type='ORTHO';D.ortho_scale=scale
 scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
 scene.render.filepath=os.path.abspath('tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
if 'face' in args or 'sheet' in args or not args:
 # The old face has exactly the same topology. Swap positions and the
 # atlas on the reimported, unposed mesh for a matched baseline.
 ob=scene.objects['body']
 surface=ob.data
 oldpos={tuple(p.astype('f')):o for p,o in zip(m.P*.001,m.original_surface*.001)}
 coords=np.empty((len(surface.vertices),3),'f')
 surface.vertices.foreach_get('co',coords.ravel())
 tnode=next(n for n in surface.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
 new_image=tnode.image
 def previous_point(x):
  p=oldpos.get(tuple(x))
  if p is not None:return p
  dist=np.linalg.norm(m.P-1000*x,axis=1)
  assert dist.min()<.001
  return m.original_surface[dist.argmin()]*.001
 old=np.asarray([previous_point(x) for x in coords],dtype='f')
 layer=surface.uv_layers.active
 coords_uv=np.empty((len(layer.data),2),'f')
 layer.data.foreach_get('uv',coords_uv.ravel())
 old_uv=coords_uv.copy()
 for key in ('lips','teeth','tongue'):
  x,y,w,h=m.charts[key]
  u=old_uv[:,0]*1024
  v=(1-old_uv[:,1])*1024
  ids=(u>=x)&(u<=x+w)&(v>=y)&(v<=y+h)
  _,old_y,_,old_h=m.original_charts[key]
  old_uv[ids,1]=1-(old_y+old_h*(v[ids]-y)/h)/1024
 layer.data.foreach_set('uv',old_uv.ravel())
 tnode.image=bpy.data.images.load(os.path.abspath('tmp/before.jpg'))
 surface.vertices.foreach_set('co',old.ravel());surface.update()
 frame('face-before',w=1080,h=840,scale=.855,ctr=(0,0,.947))
 layer.data.foreach_set('uv',coords_uv.ravel())
 surface.vertices.foreach_set('co',coords.ravel());surface.update()
 tnode.image=new_image
 from poses import portraits
 for key,act,t in portraits:
  frame('face-'+key,act,t,w=1080,h=840,scale=.855,ctr=(0,0,.947),track=True)
 if 'face' in args:
  for key,act,t in [('aim','aim',10),('blink','idle',36),('squint','glad',20),('walk','walk',8),('carry','carry',0),('knead','knead',29),('rest2','idle',30),('sad2','sad',24)]:
   frame('face-'+key,act,t,w=640,h=500,scale=.855,ctr=(0,0,.947),track=True)
  for k,angle in enumerate([-90,32,-38,66]):
   frame('angle%d'%k,angle=angle,tilt=(8 if k==1 else 0),w=700,h=560,scale=.855,ctr=(0,0,.947))
frame('a',w=610)
frame('b',angle=90)
frame('c',angle=180,w=610)
frame('d','idle',6,angle=-25,w=600)
frame('e','glad',22,angle=13,w=600)
if 'check' in args or not args:
 import checks
 checks.report()
if 'all' in args:
 for j,(a,ts) in enumerate(A.items()):
  for k in range(5):
   f=round((k+.4)*len(ts)/5)
   frame('p%02d%d'%(j,k),a,f,angle=[0,28,-65,148,-15][k],tilt=10,w=320,h=360,scale=2.12)
def tint(rgb):
 if rgb==None:
  tex.image=img;return
 t=bpy.data.images.new('Team preview',1024,1024,alpha=False)
 rgba=np.empty((1024,1024,4),'f')
 img.pixels.foreach_get(rgba.ravel())
 rgba[:,:,:3]*=np.array(rgb)/255
 t.pixels.foreach_set(rgba.ravel());t.update()
 tex.image=t
from poses import moments
import checks
def fit(n,a,fr,angle,tilt,w=818,h=900):
 p=checks.pose(A[a][fr])*.001
 az,b=np.radians([angle,tilt])
 mat=np.array([[np.cos(az),np.sin(az),0],[-np.sin(az)*np.sin(b),np.cos(az)*np.sin(b),np.cos(b)],[np.sin(az)*np.cos(b),-np.cos(az)*np.cos(b),np.sin(b)]])
 screen=p@mat.T
 c=(screen.max(0)+screen.min(0))*.5@mat
 dx,dy,dz=np.ptp(screen,axis=0)
 scale=max(dx/w,dy/h)*max(w,h)*1.09
 frame(n,a,fr,angle,tilt,w,h,scale,c)
if 'select' in args:
 tint([228,39,47])
 for j,(a,fr,angle,tilt) in enumerate(moments):
  for l in range(8):
   f=round((l+.4)*len(A[a])/8)
   fit('s%d%d'%(j,l),a,f,angle,tilt,286,300)
if 'sheet' in args or not args:
 tint(None)
 for j,deg in enumerate([0,90,180,-39]):
  frame('hero%d'%j,angle=deg,w=940,h=1450,scale=1.772,tilt=0 if j!=3 else 7)
 tint([234,40,49])
 for j,(a,f,angle,tilt) in enumerate(moments):
  fit('act%d'%j,a,f,angle,tilt,910,940)
 frame('game','run',7,angle=151,tilt=32,w=730,h=580,scale=4.2)
if 'clear' in args or not args: checks.clearance()
if 'sheet' in args or not args:
 import subprocess
 subprocess.run(['python3','layout.py'],check=True)
