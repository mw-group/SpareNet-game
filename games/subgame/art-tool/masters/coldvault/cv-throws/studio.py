from forms import *
from mathutils import Euler
import os
def camlight(x,y,w,h,focus=(0,0,0),dist=1,angle=0):
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=5;sc.cycles.max_bounces=2;sc.cycles.use_denoising=True
 sc.render.resolution_percentage=100;sc.render.resolution_x=x;sc.render.resolution_y=y
 sc.render.film_transparent=True
 sc.world=bpy.data.worlds.new('indirect')
 sc.world.color=(.46,.49,.54)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 bpy.ops.object.camera_add(location=V(focus)+dist*V((0,-cos(angle),sin(angle))))
 c=bpy.context.object;c.rotation_euler=(pi/2-angle,0,0);c.data.clip_start=.001;c.data.clip_end=10000
 sc.camera=c;c.data.type='ORTHO';c.data.ortho_scale=w
 for v,power,size,col in [((-.48,-.41,.46),9,.38,(1,.88,.70)),((.44,-.21,.2),5,.35,(.65,.79,1)),((.15,.42,.38),12,.29,(1,.89,.7))]:
  bpy.ops.object.light_add(type='AREA',location=V(focus)+V(v)*dist)
  ob=bpy.context.object;ob.rotation_euler=(-V(v)).to_track_quat('-Z','Y').to_euler()
  ob.data.energy=power*dist*dist;ob.data.shape='DISK';ob.data.size=size*dist;ob.data.color=col
 return sc
def render(name):
 sc=bpy.context.scene;sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
def show(ff):
 for i,ob in enumerate(ff):
  m=bpy.data.meshes.new(names[i]);m.from_pydata(ob.v,[],ob.f);m.update()
  m.shade_smooth()
  for j in range(2):
   obj=bpy.data.objects.new(names[i],m);bpy.context.collection.objects.link(obj)
   obj.rotation_euler[2]=-.46+j*2.95
   sc=[1.33,1.18,1.22,.79][i]
   obj.scale=(sc,)*3;obj.location=((i-1.5)*122,0,7-178*j)
 camlight(1400,1060,490,0,(0,0,-5),500,.16)
 render('clay')
