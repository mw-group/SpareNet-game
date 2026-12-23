"""Build via node blender.mjs make.py. -- inspect renders additional turnarounds."""
import sys,os,time
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for folder in ["tmp","out"]:Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
import bpy
import numpy as np
from math import *
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
def loadpixels(p):
    im=bpy.data.images.load(str(root/p))
    w,h=im.size
    a=np.empty((h,w,4),np.float32)
    im.pixels.foreach_get(a.ravel())
    bpy.data.images.remove(im)
    rgb=a[::-1,:,:3]
    return rgb*255
def savepixels(p,a,fmt='PNG'):
    h,w=a.shape[:2]
    im=bpy.data.images.new(p,width=w,height=h,alpha=False,float_buffer=False)
    arr=np.ones((h,w,4),np.float32)
    arr[:,:,:3]=np.clip(a[::-1]/255,0,1)
    im.pixels.foreach_set(arr.ravel());im.update()
    im.file_format=fmt
    im.filepath_raw=str(root/p)
    scene.render.image_settings.quality=96
    if fmt=='JPEG':
        scene.render.image_settings.file_format=fmt
        im.save_render(str(root/p),scene=scene)
        scene.render.image_settings.file_format='PNG'
    else: im.save()
    bpy.data.images.remove(im)
print('Working in',root,bpy.app.version)
from atlas import paint
from sculpt import allmodels
from distance import far
items=allmodels()
for m in items:
    m.measure()
    assert min(m.density)>=70 and max(abs(m.delta))<=.05
sheet=paint(loadpixels,items[8])
distant=far(sheet,items)
for m in distant:
    m.measure()
    assert min(m.density)>0 and max(abs(m.delta))<=.05
items.extend(distant)
# Carry edge colours out through all unused texels for the smaller mip levels.
for step in range(22):
    iy,ix=np.where(sheet[:,:,0]==0)
    if not len(ix):break
    yy=np.clip(iy[:,None]+[0,0,-1,1],0,1023)
    xx=np.clip(ix[:,None]+[-1,1,0,0],0,1023)
    neighbours=sheet[yy,xx]
    weight=np.maximum((neighbours[:,:,0]>0).sum(1),1)
    sheet[iy,ix]=neighbours.sum(1)/weight[:,None]

savepixels('tmp/set.jpg',sheet,'JPEG')
a=loadpixels('tmp/set.jpg')
savepixels('tmp/play.png',a.reshape(512,2,512,2,3).mean((1,3)))
print('atlas time',time.time()-start)
mat=bpy.data.materials.new('set')
mat.use_nodes=True
nt=mat.node_tree
image=nt.nodes.new('ShaderNodeTexImage')
image.image=bpy.data.images.load(str(root/'tmp/play.png'))
emit=nt.nodes.new('ShaderNodeEmission')
nt.links.new(image.outputs[0],emit.inputs[0])
nt.links.new(emit.outputs[0],nt.nodes.get('Material Output').inputs[0])
nt.nodes.active=image
for m in items:
    me=bpy.data.meshes.new('hard')
    me.from_pydata(m.P,[],m.F)
    me.materials.append(mat)
    me.update()
    attr=me.uv_layers.new(name='UVMap')
    xy=np.array(m.T,np.float32).reshape(-1,2)/1024;xy[:,1]=1-xy[:,1]
    attr.data.foreach_set('uv',xy.ravel())
    for f in me.polygons:f.use_smooth=True
    m.mesh=me
from delivery import export,notes
for m in items:export(m)
notes(items)
from views import inspect,pairs,proof
if "inspect" in sys.argv:
    inspect(items)
    pairs(items)
proof(items,savepixels)
print('finished',time.time()-start)
