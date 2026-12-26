"""Review print from a fresh import. All figures come from flat textured Workbench."""
import numpy as np
import bpy, blf, imbuf, os
from movement import lengths
from mathutils import Vector
from math import cos,sin,radians
def frame_png():
 path=os.path.abspath('tmp/frame.png')
 scene=bpy.context.scene;scene.render.filepath=path
 bpy.ops.render.render(write_still=True)
 return pixels(path)
def pixels(path):
 img=bpy.data.images.load(path)
 buf=np.empty(img.size[0]*img.size[1]*4,'f');img.pixels.foreach_get(buf)
 a=buf.reshape(img.size[1],img.size[0],4)[::-1].copy()
 bpy.data.images.remove(img)
 return a
def save(img,path):
 h,w=img.shape
 out=bpy.data.images.new('Press',width=w,height=h,alpha=False)
 a=np.ones((h,w,4),'f');a[:,:,:3]=np.clip(img[::-1,:,None]/255,0,1)
 out.pixels.foreach_set(a.ravel());out.filepath_raw=os.path.abspath(path);out.file_format='PNG';out.save()
 bpy.data.images.remove(out)
def sheet(total):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 scene=bpy.context.scene;scene.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/sw-grinder.glb'))
 arm=bpy.data.objects['sw-human']
 for track in arm.animation_data.nla_tracks:track.mute=True
 for o in bpy.data.objects:
  if o.name not in ['body','knife','blades','box','stone','sw-human']:o.hide_render=True
 for mat in bpy.data.materials:
  if mat.node_tree:
   for node in mat.node_tree.nodes:
    if node.type=='TEX_IMAGE':mat.node_tree.nodes.active=node
 scene.render.engine='BLENDER_WORKBENCH';scene.display.render_aa='16'
 scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
 scene.display.shading.light='FLAT';scene.display.shading.color_type='TEXTURE'
 scene.display.shading.show_specular_highlight=False
 scene.display.shading.show_object_outline=False;scene.display.shading.show_shadows=False
 scene.render.film_transparent=True
 scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
 camera=bpy.data.cameras.new('Proof')
 cam=bpy.data.objects.new('Proof',camera);scene.collection.objects.link(cam);scene.camera=cam
 def pose(n,t):
  arm.animation_data.action=bpy.data.actions[n]
  scene.frame_set(t)
  bpy.data.objects['box'].hide_render=not(n=='gives' and 15<=t<=67)
 def shot(w,h,angle,elev,size,target=(0,.216,.672),distance=0):
  theta=radians(angle);phi=radians(elev)
  direction=Vector((sin(theta)*cos(phi),-cos(theta)*cos(phi),sin(phi)))
  cam.location=Vector((target[0],-target[1],target[2]))+direction*(distance or 7)
  cam.rotation_euler=(-direction).to_track_quat('-Z','Y').to_euler()
  camera.type='ORTHO' if not distance else 'PERSP'
  if distance:camera.lens=36*distance/size
  else:camera.ortho_scale=size
  scene.render.resolution_x=w*2;scene.render.resolution_y=h*2
  a=frame_png()
  aa=a[:,:,3]
  if size>1:
   occupied=np.array(np.where(aa>.25))
   print('proof edges',occupied.min(axis=1),np.array(aa.shape)-occupied.max(axis=1),flush=True)
  def half(m):return m.reshape(h,2,w,2).mean(axis=(1,3))
  return half(a[:,:,0]*aa*255),half(aa)
 W=1600;H=80+458+396+6*251
 paper=np.zeros((H,W),'f')+205
 legends=imbuf.new((W,H))
 # use Blender's own UI face; track capitals and align the timings to the stills
 def label(x,y,txt,size,c,tracking=0,align='left'):
  blf.size(0,size);blf.color(0,c/255,c/255,c/255,1.)
  widths=[blf.dimensions(0,a)[0]+tracking for a in txt]
  if align=='right':x-=sum(widths)
  if align=='center':x-=sum(widths)*.5
  for l,d in zip(txt,widths):
   blf.position(0,round(x),H-y,0);blf.draw_buffer(0,l);x+=d
 def printshot(sh,x,y):
  g,a=sh
  h,w=a.shape
  area=paper[y:y+h,x:x+w]
  area[:]=g+area*(1-a)
 def shadow(cx,y,w):
  x0=max(0,cx-w);x1=min(W,cx+w)
  Y,X=np.mgrid[-11:12,x0:x1]
  paper[y-11:y+12,x0:x1]-=27*np.exp(-((X-cx)/(.65*w))**2-(Y/4.5)**2)
 with blf.bind_imbuf(0,legends):
  paper[0:80]=28
  label(37,53,'THE GRINDER',34,232,4.4)
  label(1564,48,'SW   /   '+format(total,',')+' TRIANGLES     1024 × 1024     30 FPS',15,204,1.6,'right')
  pose('talk',0)
  turns=[(0,6,(.063,.235,.665),'FRONT'),(-90,5,(0,.235,.665),'PROFILE'),(180,5,(.063,.235,.677),'BACK'),(30,12,(.192,.224,.673),'THREE QUARTERS')]
  for k,(a,e,c,caption) in enumerate(turns):
   x=k*400
   sh=shot(400,408,a,e,1.60 if k!=3 else 1.69,c)
   y=84;bottom=int(np.where(sh[1]>.45)[0].max())
   shadow(x+200,y+bottom-3,163)
   printshot(sh,x,y)
   label(x+200,511,caption,15,51,2,'center')
  # Driver camera 2.5m from the axis of the work, eye at 1.65 m
  y=538
  sh=shot(360,360,0,24.43,2.25,(.037,.19,.616),2.5)
  for k,val in enumerate([0,127,237]):
   x=k*360
   paper[y:y+396,x:x+360]=val
   printshot(sh,x,y+2)
   label(x+180,y+369,'2.5 M    /    '+['BLACK','MID GREY','PAPER'][k],14,[211,235,49][k],1.45,'center')
  paper[y:y+396,1080:]=116
  pose('talk',36)
  printshot(shot(520,396,-17,3,.53,(-.02,.322,1.076)),1080,y)
  # keys are intentionally clustered around the characteristic action in each take
  timing={
   'stay':([0,21,41,68,94,115,151,168],-36,22),
   'talk':([0,16,33,48,64,75,92,111],13,12),
   'flinch':([0,3,6,10,16,23,28,34],-18,24),
   'gives':([0,10,18,26,36,59,67,78],-44,15),
   'stay2':([2,22,45,67,90,112,135,157],32,27),
   'talk2':([1,18,36,49,63,74,92,111],-8,12)}
  for j,(name,N) in enumerate(lengths.items()):
   y=934+j*251;paper[y:y+251]=183 if j%2==0 else 202
   paper[y:y+1]=82
   label(24,y+25,name.upper(),17,33,2)
   label(1575,y+25,f'{N/30:.1f} S    /    '+('LOOP' if N in (180,120) else 'ONCE'),13,48,1.3,'right')
   paper[y+20,150:1390]=151 if not j%2 else 168
   frames,a,e=timing[name]
   for i,t in enumerate(frames):
    pose(name,t)
    sh=shot(198,197,a,e,1.96,(.041,.22,.691))
    printshot(sh,200*i+1,y+31)
    label(100+i*200,y+237,f'{t:03d}',12,58,1.3,'center')
 path=os.path.abspath('tmp/labels.png')
 imbuf.write(legends,filepath=path)
 text=pixels(path)
 paper=paper*(1-text[:,:,3])+text[:,:,0]*text[:,:,3]*255
 save(paper,'out/sheet.png')
 save(paper.reshape(H//2,2,W//2,2).mean(axis=(1,3)),'tmp/proof.png')
