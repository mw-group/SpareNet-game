"""Contact sheet. Cycles emission on the exported GLBs, with separate paper and contact shadows."""
import bpy,os
import numpy as np
from mathutils import Matrix,Vector
from math import radians

W,H=1600,1840
row=328
stripe=1662
def text(sc,x,y,t,sz,ink,spacing=1.18):
 f=bpy.data.curves.new('Caption','FONT')
 f.align_x='CENTER';f.align_y='CENTER'
 f.body=t;f.size=sz/300;f.space_character=spacing
 f.resolution_u=12
 f.offset=.00045
 o=bpy.data.objects.new('Caption',f)
 sc.collection.objects.link(o)
 f.materials.append(ink)
 o.rotation_euler.x=radians(90)
 o.location=((x-W/2)/300,-1,(H/2-y)/300)
def backdrop():
 y,x=np.mgrid[0:H,0:W].astype('f')
 t=.48-.48*np.cos((y%row)*np.pi*2/row)
 paper=np.array([251.,248.,242.],np.float32)[None,None,:]-t[...,None]*np.array([3,3,3],np.float32)
 paper[stripe:,:,:]=[231,241,246]
 dy=y-stripe
 pos=(x-.64*dy)%64
 for k,c in [(0,[211,66,57]),(32,[48,83,139])]:
  m=(dy>=0)&(dy<9)
  paper[m]=[255,255,250] if k==0 else paper[m]
  paper[m&(pos>k)&(pos<k+16)]=c
 for i in range(5):
  p=16+i*row
  for x0 in [400,1200]:
   for s in [-1,1]:
    q=x0+s*115
    paper[p+297:p+298,q-25:q+25,:]=[207,187,149]
 return paper
def shadow(paper,n,xc,yc,scale,rot,pivot,ground,w,z):
 # Footprints are projected on the illustration background. No shadows are baked into the scene.
 rect=int(min(W,scale*.9+9))
 x0=max(0,int(xc-rect));x1=min(W,int(xc+rect))
 y0=max(0,int(yc-rect));y1=min(H,int(yc+rect))
 Y,X=np.mgrid[y0:y1,x0:x1].astype('f')
 size={'button':.292,'buttonOn':.292,'pad':.395,'water':.46,'bridge':.436,'crate':.328,'ice':.465}
 from model import places
 bits=[(0,0,size.get(n,.28))]
 if n=='posts':bits=[(.408*a,.408*b,.061) for a in [1,-1] for b in [1,-1]]
 if n in ('gateOpen','gate'):bits=[(x,y,.039) for x,y in places]
 alpha=X*0
 for x,y,r in bits:
  a=rot@Vector((x,y,ground))
  u=(X-xc-(a.x-pivot[0])*scale)/scale-.004
  v=(Y-yc+(a.z-pivot[1])*scale)/scale-.008
  sine=rot[2][1]/rot[0][0]
  dx=u*rot[0][0]+v/sine*rot[0][1]
  dy=u*rot[0][1]-v/sine*rot[0][0]
  if n in ('crate','ice','water','bridge'):
   dist=np.hypot(np.maximum(np.abs(dx)-r+.055,0),np.maximum(np.abs(dy)-r+.055,0))-.055
  else:dist=np.hypot(dx,dy)-r
  alpha+=.115*np.exp(-np.maximum(0,dist/.027)**2)+.078*np.exp(-np.maximum(0,dist/.068)**2)
 if n=='gate':
  alpha+=.085*np.exp(-(((X-xc)/(.29*scale))**2+((Y-yc-scale*.18)/(.152*scale))**2))
 paper[y0:y1,x0:x1]*=1-np.minimum(alpha,.306)[...,None]*np.array([.73,.81,.84])
def present():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.device='CPU'
 sc.cycles.samples=10
 sc.cycles.use_denoising=False
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_percentage=100
 sc.render.resolution_x=W*2;sc.render.resolution_y=H*2
 sc.cycles.filter_width=1.43
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGBA'
 sc.render.dither_intensity=0
 bpy.ops.object.camera_add(location=(0,-10,0),rotation=(radians(90),0,0))
 sc.camera=bpy.context.object
 sc.camera.data.type='ORTHO'
 sc.camera.data.ortho_scale=max(W,H)/300
 m=bpy.data.materials.new('Navy ink');m.use_nodes=True
 tree=m.node_tree
 sh=tree.nodes.new('ShaderNodeEmission')
 sh.inputs[0].default_value=(.022,.068,.148,1.)
 tree.links.new(sh.outputs[0],tree.nodes.get("Material Output").inputs[0])
 paper=backdrop()
 order='crate bridge water ice button buttonOn gate gateOpen pad posts'.split()
 for k,n in enumerate(order):
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/'+n+'.glb'))
  objs=[ob for ob in bpy.context.selected_objects if ob.type=='MESH']
  for ob in objs:
   nt=ob.data.materials[0].node_tree
   tex=next(a for a in nt.nodes if a.type=='TEX_IMAGE')
   em=nt.nodes.new('ShaderNodeEmission')
   nt.links.new(tex.outputs[0],em.inputs[0])
   nt.links.new(em.outputs[0],next(a for a in nt.nodes if a.type=='OUTPUT_MATERIAL').inputs[0])
  y0=16+row*(k//2)
  x0=400+800*(k%2)
  text(sc,x0,y0+296,n,29,m,1.14)
  views=[(27,50),(158,24)]
  if n in ('crate','gate'):views=[(30,43),(154,24)]
  if n=='ice':views=[(24,50),(160,31)]
  if n=='posts':views=[(30,42),(162,19)]
  if n in ('button','buttonOn','pad'):views=[(27,56),(143,23)]
  if n=='gateOpen':views=[(29,49),(159,28)]
  for j,(az,el) in enumerate(views+[(29,43)]):
   rot=Matrix.Rotation(radians(el),4,'X') @ Matrix.Rotation(radians(-az),4,'Z')
   points=[v.co for ob in objs for v in ob.data.vertices]
   a=np.array([list(rot@v) for v in points])
   pivot=(a.max(0)+a.min(0))/2
   w,_,h=np.ptp(a,axis=0)
   if j==2:
    px=106.0
    x=96+156.45*k
    y=stripe+92
   else:
    x=x0+(-184 if j==0 else 184)
    y=y0+138
    px=min(337/w,257/h,468)
    if n in ['button','buttonOn']:px=457
    if n=='pad':px=393
   shadow(paper,n,x,y,px,rot,(pivot[0],pivot[2]),min(p.z for p in points),w,h)
   loc=Matrix.Translation(((x-W/2-pivot[0]*px)/300,0,(H/2-y-pivot[2]*px)/300))
   for ob in objs:
    obj=ob if j==0 else ob.copy()
    if j:sc.collection.objects.link(obj)
    obj.matrix_world=loc @ rot @ Matrix.Scale(px/300,4)
 sc.render.filepath=os.path.abspath("tmp/presentation.png")
 bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(sc.render.filepath)
 # Downsample the antialiased emission render in linear light.
 im.colorspace_settings.name='Non-Color'
 buf=np.empty(W*H*16,'f')
 im.pixels.foreach_get(buf)
 buf=buf.reshape(H*2,W*2,4)[::-1]
 a=buf[:,:,3:4]
 fg=((buf[:,:,:3]+.055)/1.055)**2.4
 bg=((paper/255+.055)/1.055)**2.4
 rgb=(fg*a).reshape(H,2,W,2,3).mean((1,3))+(1-a.reshape(H,2,W,2,1).mean((1,3)))*bg
 out=bpy.data.images.new('Sheet',W,H,alpha=False,float_buffer=True)
 rgba=np.ones((H,W,4),'f');rgba[:,:,:3]=rgb[::-1]
 out.pixels.foreach_set(rgba.ravel())
 out.file_format='PNG'
 out.filepath_raw=os.path.abspath('out/sheet.png')
 sc.render.image_settings.color_mode='RGB'
 sc.render.image_settings.color_depth='8'
 out.save_render(out.filepath_raw,scene=sc)
