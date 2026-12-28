import bpy, os, mathutils, numpy as np
from math import *
from mathutils import Vector,Matrix
def create(sc,rig,soft,shot):
 sc.render.film_transparent=True
 sc.render.image_settings.color_mode='RGBA'
 sc.display.shading.color_type='TEXTURE'
 sc.display.render_aa='16'
 tex=next(n for n in soft.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
 soft.data.materials[0].node_tree.nodes.active=tex
 print('imported texture',tex.image.size[:],len(soft.data.polygons))
 assert list(tex.image.size)==[1024,1024]
 rig.animation_data.use_nla=False
 def pose(act,num):
  for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
  a=bpy.data.actions[act]
  rig.animation_data.action=a
  rig.animation_data.action_slot=a.slots[0]
  sc.frame_set(num)
 def look(angle,tilt):
  rot=mathutils.Euler((radians(90-tilt),0,radians(angle))).to_matrix()
  bpy.context.view_layer.update()
  obj=soft.evaluated_get(bpy.context.evaluated_depsgraph_get())
  pts=np.array([v.co[:] for v in obj.data.vertices])@np.array(rot)
  lo=pts.min(0);hi=pts.max(0)
  return rot@Vector((hi+lo)*.5),hi-lo
 def rgb(v):
  v=np.array(v)/255
  return np.where(v<.04045,v/12.92,((v+.055)/1.055)**2.4)
 w,h=1600,1340
 y,x=np.mgrid[0:h,0:w]
 y=h-1-y
 base=np.where((y<910)[:,:,None],rgb([240,244,239])+(rgb([250,249,239])-rgb([240,244,239]))*(y/910)[:,:,None],rgb([209,233,229])+(rgb([226,242,237])-rgb([209,233,229]))*((y-910)/430)[:,:,None])
 def shade(cx,cy,width,height,strength):
  alpha=np.exp(-((x-cx)/width)**2-((y-cy)/height)**2)*strength
  base[:]=base*(1-alpha[:,:,None])+rgb([72,101,106])*alpha[:,:,None]
 def panel(num,cx,bottom,angle,tilt,density,maxwidth,maxheight,ground):
  center,size=look(angle,tilt)
  scale=min(density,maxwidth/size[0],maxheight/size[1])
  dx=int(ceil(size[0]*scale/2))+5
  dy=int(ceil(size[1]*scale/2))+5
  cy=round(bottom-size[1]*scale/2)
  cy=max(cy,(910 if bottom>910 else 0)+dy+12)
  name='view'+str(num)
  mult=2 if num<4 else 3
  shot(name,angle,tilt,2*dx*mult,2*dy*mult,2*dy/scale,center[:])
  print(name,'pos',cx,cy,'ext',dx,dy,'scale',scale)
  pic=bpy.data.images.load(os.path.abspath('tmp/'+name+'.png'),check_existing=False)
  px=np.empty(4*pic.size[0]*pic.size[1],dtype='f')
  pic.pixels.foreach_get(px)
  px=px.reshape(pic.size[1],pic.size[0],4)
  px[:,:,:3]=rgb(px[:,:,:3]*255)*px[:,:,3,None]
  layer=px.reshape(2*dy,mult,2*dx,mult,4).mean((1,3))
  bpy.data.images.remove(pic)
  if num<4:
   shade(cx,ground-1,117,11,.22)
   for d in (-58,58):
    shade(cx+d*cos(radians(angle))+7,ground-1,33+15*abs(sin(radians(angle))),5,.22)
  else:
   shade(cx,ground,93 if num!=5 else 152,9,.16)
  dx0=cx-dx
  dy0=h-cy-dy
  assert dx0>=0 and dy0>=0 and cx+dx<=w and cy-dy>=0
  patch=base[dy0:dy0+dy*2,dx0:dx0+dx*2]
  patch[:]=patch*(1-layer[:,:,3,None])+layer[:,:,:3]
 rig.data.pose_position='REST'
 for i,(cx,angle) in enumerate([(215,0),(595,90),(974,180),(1372,-37)]):
  panel(i,cx,853,angle,2,466,369,809,854)
 rig.data.pose_position='POSE'
 poses=[('ready',9,29,188,121,1289),
        ('dive',10,77,392,417,1246),
        ('run',5,53,221,735,1286),
        ('block',9,34,191,944,1286),
        ('spike',6,237,241,1184,1252),
        ('cheer',8,-24,203,1461,1286)]
 for i,(action,frame,angle,limit,cx,baseline) in enumerate(poses):
  pose(action,frame)
  panel(i+4,cx,baseline,angle,4,167,limit,331 if baseline==1252 else 356,1290)
 image=bpy.data.images.new('Turnaround',width=w,height=h,float_buffer=True,alpha=False)
 image.pixels.foreach_set(np.dstack([base,np.ones((h,w))]).astype('f').ravel())
 image.update()
 sc.render.image_settings.color_mode='RGB'
 image.save_render(os.path.abspath('out/sheet.png'),scene=sc)
def distance(sc,rig,soft):
 # Camera comparisons with a 52 degree vertical field of view.
 rig.animation_data.use_nla=False
 rig.data.pose_position='POSE'
 sc.display.shading.color_type='TEXTURE'
 tex=next(n for n in soft.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
 soft.data.materials[0].node_tree.nodes.active=tex
 cam=sc.camera
 cam.data.type='PERSP'
 cam.data.sensor_fit='VERTICAL'
 cam.data.angle=radians(52)
 sc.render.resolution_x=320;sc.render.resolution_y=610
 for act,frame,d,yaw,pitch in [('ready',16,8,180,19),('run',4,5,171,12),('idle',12,3,0,4)]:
  for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
  a=bpy.data.actions[act]
  rig.animation_data.action=a
  rig.animation_data.action_slot=a.slots[0]
  sc.frame_set(frame)
  cam.rotation_euler=(radians(90-pitch),0,radians(yaw))
  cam.location=Vector((0,0,.89))+cam.rotation_euler.to_matrix()@Vector((0,0,d))
  sc.render.filepath=os.path.abspath('tmp/game'+str(d)+'.png')
  bpy.ops.render.render(write_still=True)
