import bpy,sys,os,math,json,struct
from pathlib import Path
from math import pi,sin,cos,radians as rad
from mathutils import Vector as V, Matrix as M
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root)
Path("out").mkdir(exist_ok=True);Path("tmp").mkdir(exist_ok=True)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args)
order=['barrel','crate','cart','bench','table','bed','well','tree','lamppost']
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
def loadset(folder):
 models=[]
 for nm in order:
  if not (root/folder/("p-"+nm+".glb")).exists():models.append([]);continue
  bpy.ops.import_scene.gltf(filepath=str(root/folder/('p-'+nm+'.glb')))
  parts=list(bpy.context.selected_objects)
  for ob in parts:
   for mat in ob.data.materials:
    mat.use_nodes=True
    t=mat.node_tree
    out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
    em=t.nodes.new('ShaderNodeEmission')
    t.links.new(em.outputs[0],out.inputs['Surface'])
    if folder=='refs':
     col=t.nodes.new('ShaderNodeVertexColor')
     col.layer_name=ob.data.color_attributes[0].name
    else:
     col=next(n for n in t.nodes if n.type=='TEX_IMAGE')
    t.links.new(col.outputs[0],em.inputs[0])
  models.append(parts)
 return models
def view(folder,filename,angles,cols=3,w=360,h=340,sel=None,samples=2):
 clear()
 models=loadset(folder)
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=samples
 sc.cycles.max_bounces=0
 sc.cycles.use_denoising=False
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 camera=bpy.data.cameras.new('lens')
 cam=bpy.data.objects.new('eye',camera)
 sc.collection.objects.link(cam)
 sc.camera=cam
 cam.location=(0,0,20)
 camera.type='ORTHO'
 if sel==None:sel=range(9)
 cells=cols*len(angles)
 rows=math.ceil(len(sel)/cols)
 W,H=cells*w,rows*h
 camera.ortho_scale=max(W,H)/w
 sc.render.resolution_x=W
 sc.render.resolution_y=H
 sc.render.resolution_percentage=100
 for i,obs in enumerate(models):
  for ob in obs:ob.hide_render=True
  if i not in sel: continue
  j=list(sel).index(i)
  for k,(az,el) in enumerate(angles):
   R=M.Rotation(rad(el-90),4,'X') @ M.Rotation(rad(-az),4,'Z')
   pts=np.array([R@ob.matrix_world@v.co for ob in obs for v in ob.data.vertices])
   center=(pts.max(0)+pts.min(0))*.5
   ss=.91/max(np.ptp(pts,axis=0)[:2]*[1,w/h])
   shift=((j%cols)*len(angles)+k-(cells-1)/2,((rows-1)/2-j//cols)*h/w,0)
   for ob in obs:
    new=ob.copy()
    sc.collection.objects.link(new)
    new.hide_render=False
    new.matrix_world=M.Translation(shift)@M.Scale(ss,4)@M.Translation(-V(center))@R@ob.matrix_world
 sc.render.filepath=str(root/'tmp'/(filename+'.png'))
 bpy.ops.render.render(write_still=True)
if "ref" in args or not args: view('refs','original',[(33,23),(-143,16)],w=300,h=320)
if 'ref' not in args:
 import subprocess
 if 'quick' not in args: subprocess.run(['python3','atlas.py'],check=True)
 import street
 for nm in order:
  if hasattr(street,nm):
   clear()
   street.write(nm,getattr(street,nm)())
   if not args or "geo" in args: import checkgeo;checkgeo.geo(nm);checkgeo.cross();checkgeo.clearance(nm)
 if 'look' in args:
  ids=[order.index(n) for n in args if n in order]
  view('out','look',[(33,26),(-134,14)],cols=1,w=610,h=510,sel=ids,samples=4)
 if 'turn' in args:
  ids=[order.index(n) for n in args if n in order] or list(range(9))
  view('out','turn',[(0,5),(90,4),(180,5),(270,4),(38,39)],cols=1,w=335,h=236,sel=ids,samples=3)
def closeups():
 clear()
 models=loadset('out')
 sc=bpy.context.scene
 sc.render.engine='CYCLES'
 sc.cycles.samples=6
 sc.cycles.max_bounces=0
 sc.cycles.use_denoising=False
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 camera=bpy.data.cameras.new('lens')
 cam=bpy.data.objects.new('eye',camera)
 sc.collection.objects.link(cam)
 sc.camera=cam
 camera.type='PERSP';camera.angle=rad(64)
 sc.render.resolution_x=480;sc.render.resolution_y=440;sc.render.resolution_percentage=100
 for name,eye,at in [('lamppost',(1.18,-1.55,3.05),(.8,-.8,3.04)),('table',(-.158,-.29,1.258),(-.42,.05,1.04)),('tree',(.025,-1.34,1.38),(-.03,0,1.41)),('cart',(.75,-1.19,1.27),(.41,-.81,1.01))]:
  for ob in sc.objects:ob.hide_render=ob not in models[order.index(name)] and ob!=cam
  cam.location=eye;cam.rotation_euler=(V(at)-V(eye)).to_track_quat('-Z','Y').to_euler()
  sc.render.filepath=str(root/'tmp'/(name+'close.png'))
  bpy.ops.render.render(write_still=True)
 for i,obs in enumerate(models):
  for ob in obs:
   ob.hide_render=False
   ob.location=((i-4)*2.48,0,0)
 cam.location=(0,-20,1.6);cam.rotation_euler=(rad(90),0,0)
 sc.render.resolution_x=1480;sc.render.resolution_y=420
 sc.render.filepath=str(root/'tmp/distance.png')
 bpy.ops.render.render(write_still=True)
if 'detail' in args:closeups()
if 'ref' not in args:
 json.dump(street.limits,open('tmp/limits.json','w'))
 subprocess.run(['python3','verify.py'],check=True)
def sheet():
 clear()
 models=loadset('out')
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
 sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
 camera=bpy.data.cameras.new('lens');cam=bpy.data.objects.new('eye',camera)
 sc.collection.objects.link(cam);sc.camera=cam
 cam.location=(0,0,30);camera.type='ORTHO'
 for ob in sc.objects:
  if ob.type=='MESH':ob.hide_render=True
 W,H=1600,2210
 camera.ortho_scale=H/100.
 slots=[];shadows=[]
 def place(nm,x,y,w,h,angles):
  slots.append((nm,x,y,w,h))
  obs=models[order.index(nm)];configs=[]
  for k,(az,el) in enumerate(angles):
   R=M.Rotation(rad(el-90),4,'X') @ M.Rotation(rad(-az),4,'Z')
   points=[ob.matrix_world@v.co for ob in obs for v in ob.data.vertices]
   xyz=np.array(points)
   pts=np.array([R@p for p in points])
   lo=pts.min(0);hi=pts.max(0)
   scale=min((w*.5-46)/(hi-lo)[0],(h-87)/(hi-lo)[1])
   configs.append((scale,lo,hi,R,pts,xyz))
  for k,(scale,lo,hi,R,pts,xyz) in enumerate(configs):
   scale=min(scale,1.13*min(conf[0] for conf in configs))
   cx=x+w*(.25+.5*k)
   cy=y+(h-37)*.5
   center=(lo+hi)*.5
   shift=((cx-W*.5)/100,(H*.5-cy)/100,0)
   for ob in obs:
    new=ob.copy()
    sc.collection.objects.link(new);new.hide_render=False
    new.matrix_world=M.Translation(shift)@M.Scale(scale/100,4)@M.Translation(-V(center))@R@ob.matrix_world
   base=pts[xyz[:,2]<xyz[:,2].min()+.09]
   xx,yy=(base[:,:2]-center[:2]).T*scale
   sw=max((hi[0]-lo[0])*scale*.27,(xx.max()-xx.min())*.44)
   sh=max(5,np.ptp(yy)*.43)
   shadows.append([cx+(xx.max()+xx.min())*.5,cy-yy.mean(),sw,sh,.53])
   for j in range(len(base)):
    shadows.append([cx+xx[j],cy-yy[j],max(6,.061*scale),max(2,.019*scale),.26 if len(base)<85 else .068])
 place('cart',28,98,1544,509,[(32,21),(-123,15)])
 place('barrel',28,607,742,364,[(21,23),(-114,12)])
 place('crate',770,607,802,364,[(28,21),(-122,14)])
 place('bench',28,971,772,327,[(27,21),(-150,13)])
 place('table',800,971,772,327,[(31,27),(-144,16)])
 place('bed',28,1298,772,370,[(-128,26),(41,15)])
 place('well',800,1298,772,370,[(33,32),(-136,16)])
 place('tree',28,1668,913,515,[(5,7),(-156,10)])
 place('lamppost',941,1668,631,515,[(19,3),(-149,12)])
 sc.render.resolution_x=W*2;sc.render.resolution_y=H*2;sc.render.resolution_percentage=100
 sc.render.filepath=str(root/'tmp/models.png')
 bpy.ops.render.render(write_still=True)
 json.dump([W,H,slots,shadows],open('tmp/layout.json','w'),default=float)
 subprocess.run(['python3','sheet.py'],check=True)
if 'sheet' in args or not args:sheet()
