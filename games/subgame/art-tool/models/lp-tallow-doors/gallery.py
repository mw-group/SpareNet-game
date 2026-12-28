"""Reimport the delivered files to make an emission-only catalogue and distance test."""
import bpy,math,os
import numpy as np
from mathutils import Vector,Matrix
from __main__ import keys,scene,base
def camera(w,h,samples):
 cam=bpy.data.cameras.new('Sheet')
 eye=bpy.data.objects.new('Camera',cam)
 scene.collection.objects.link(eye)
 scene.camera=eye
 cam.type='ORTHO';cam.ortho_scale=max(w,h)/100
 cam.clip_end=200.
 eye.rotation_euler=(math.pi/2,0,0);eye.location=(w/200,-35,-h/200)
 scene.render.engine='CYCLES';scene.cycles.samples=samples
 scene.cycles.use_denoising=False
 scene.render.resolution_x=w;scene.render.resolution_y=h
 scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
 scene.render.image_settings.color_mode='RGB'
 scene.view_settings.view_transform='Standard'
 scene.render.filter_size=1.43
def load(key):
 bpy.ops.import_scene.gltf(filepath=base+'/out/p-'+key+'.glb')
 obs=list(bpy.context.selected_objects)
 for ob in obs:
  ob.select_set(False);ob.hide_render=True
  mat=ob.data.materials[0]
  n=mat.node_tree.nodes
  out=next(k for k in n if k.type=='OUTPUT_MATERIAL')
  tex=next(k for k in n if k.type=='TEX_IMAGE')
  emit=n.new('ShaderNodeEmission')
  mat.node_tree.links.new(tex.outputs[0],emit.inputs[0]);mat.node_tree.links.new(emit.outputs[0],out.inputs[0])
 return obs
def show(obs,x,y,az,el,h,width):
 R=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
 xyz=np.array([tuple(R@ob.matrix_world@v.co) for ob in obs for v in ob.data.vertices])
 left,_,bottom=xyz.min(0);right,_,top=xyz.max(0)
 scale=min(h/(top-bottom),width/(right-left))
 tr=Matrix.Translation((x/100,0,-y/100))@Matrix.Diagonal((scale/100,)*3+(1,))@Matrix.Translation((-(left+right)/2,0,-bottom))
 for ob in obs:
  o=ob.copy();scene.collection.objects.link(o);o.hide_render=False
  o.matrix_world=tr@R@ob.matrix_world
 return (right-left)*scale,(top-bottom)*scale
def emission(c):
 mat=bpy.data.materials.new('Ink');mat.use_nodes=True
 n=mat.node_tree.nodes;links=mat.node_tree.links
 emit=n.new('ShaderNodeEmission');links.new(emit.outputs[0],n.get('Material Output').inputs[0])
 if type(c)==tuple:emit.inputs[0].default_value=c+(1,)
 else:
  tex=n.new('ShaderNodeTexImage');tex.image=c;links.new(tex.outputs[0],emit.inputs[0])
 return mat
def label(txt,x,y,size,color,tracking=1.1,align='CENTER'):
 font=bpy.data.curves.new('Lettering','FONT');font.body=txt;font.align_x=align;font.align_y='CENTER'
 font.space_character=tracking;font.size=size/100;font.resolution_u=16
 ob=bpy.data.objects.new('Type',font);scene.collection.objects.link(ob)
 ob.rotation_euler=(math.pi/2,0,0);ob.location=(x/100,-10,-y/100)
 ob.data.materials.append(emission(color))
def ground(bg):
 h,w,_=bg.shape
 im=bpy.data.images.new('Backdrop',width=w,height=h,alpha=False,float_buffer=True)
 im.colorspace_settings.name='Non-Color'
 rgba=np.ones((h,w,4),np.float32);rgba[:,:,:3]=bg[::-1]
 im.pixels.foreach_set(rgba.ravel());im.update()
 bpy.ops.mesh.primitive_plane_add(size=2,location=(w/200,10,-h/200),rotation=(math.pi/2,0,0))
 o=bpy.context.object;o.scale.x=w/200;o.scale.y=h/200
 o.data.materials.append(emission(im))
def render():
 W,H=1600,1840;camera(W,H,22)
 y,x=np.mgrid[:H,:W].astype('f')
 bg=np.zeros((H,W,3),'f')+np.array([.019,.028,.046],'f')
 def pool(x0,y0,w,h,k):
  bg[:]+=np.exp(-((x-x0)/w)**2-((y-y0)/h)**2)[:,:,None]*np.array(k)
 pool(780,870,1030,1400,(.012,.018,.024))
 gold=(1.,.575,.193);gray=(.47,.55,.62)
 bg[72:74,42:1558]=[.123,.123,.117]
 label('TALLOW',43,37,36,gold,1.43,'LEFT')
 label('CHANDLERS’  GUILD',262,39,18,gray,1.18,'LEFT')
 label('7   PROPS       /       1024²   ATLAS       /       UNLIT',1554,39,17,gray,1.14,'RIGHT')
 # label anchor, ground, height, per-side widths, orientations
 data=[
  (412,631,520,353,[(231,0,0),(603,-142,9)]),
  (1191,631,520,355,[(999,0,0),(1380,-134,9)]),
  (412,1253,520,351,[(231,0,0),(603,-134,9)]),
  (1191,1253,520,351,[(999,0,0),(1380,-137,9)]),
  (275,1751,394,230,[(158,5,3),(375,-143,12)]),
  (802,1751,337,234,[(666,18,5),(935,-136,20)]),
  (1326,1751,368,205,[(1206,37,16),(1444,-138,29)])]
 for i,key in enumerate(keys):
  cx,base_y,h,w,poses=data[i]
  obs=load(key)
  for idx,(xx,az,el) in enumerate(poses):
   mw,mh=show(obs,xx,base_y,az,el,h,w)
   pool(xx,base_y-mh*.47,mw*.94,mh*.58,(.022,.033,.044))
   yy=base_y-(5 if idx else 1)
   fall=np.exp(-((x-xx)/(mw*.53))**2-((y-yy)/(6+idx*5))**2)
   bg*=1-(.80*fall)[:,:,None]
  label('p-'+key,cx,base_y+39,24,gold,1.135)
 for a in (700,1322):
  bg[a:a+1,42:1558]=[.128,.135,.147]
 ground(bg)
 scene.render.filepath=os.path.abspath('out/sheet.png')
 bpy.ops.render.render(write_still=True)
def far():
 w,h=1600,730;camera(w,h,10)
 bg=np.full((h,w,3),[.035,.05,.08],dtype='f')
 for i,key in enumerate(keys):
  obs=load(key)
  for j,(height,dist) in enumerate([(383,5),(192,10),(96,20)]):
   X=[3.14,3.06,3.06,3.204,3.4,1.313,1.257][i]
   show(obs,138+223*i,[393,600,711][j],16,3,height*X/3.4,215)
 ground(bg);scene.render.filepath=base+'/range.png';bpy.ops.render.render(write_still=True)
def close():
 w=1500;h=1250;camera(w,h,10)
 bg=np.full((h,w,3),[.036,.05,.08],dtype='f')
 # crop using camera frame and custom film mask per tile
 for key,z,x,az,el,mag,i,j in [
   ('door-gate',1.359,0,9,3,470,0,0),
   ('door-iron',1.433,.61,42,5,950,1,0),
   ('door-wood',1.441,.62,60,16,950,2,0),
   ('door-wood',2.46,-.58,-59,8,830,0,1),
   ('door-wax',1.316,.24,54,5,490,1,1),
   ('valve',1.07,0,19,38,579,2,1),
   ('pillar',2.92,.21,23,8,440,0,2),
   ('seal',.929,0,21,6,640,1,2),
   ('valve',.42,0,60,14,658,2,2)]:
  obs=load(key)
  sc=mag/100
  trans=Matrix.Translation(((250+500*i)/100,0,-(207+417*j)/100)) @ Matrix.Diagonal((sc,sc,sc,1)) @ Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Translation((-x,0,-z))
  for o in obs:
   me=o.data;o.hide_render=False;o.matrix_world=trans@o.matrix_world
   import bmesh
   bm=bmesh.new();bm.from_mesh(me);bm.transform(o.matrix_world)
   bmesh.ops.triangulate(bm,faces=bm.faces[:])
   for plane,normal in [((5*i+.02,0,0),(-1,0,0)),((5*i+4.98,0,0),(1,0,0)),((0,0,-j*4.17-.02),(0,0,1)),((0,0,-j*4.17-4.15),(0,0,-1))]:
    bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=plane,plane_no=normal,clear_outer=True)
   bm.to_mesh(me);bm.free();o.matrix_world=Matrix.Identity(4)
 ground(bg);scene.render.filepath=base+'/detail.png';bpy.ops.render.render(write_still=True)
