"""Rebuild using node blender.mjs make.py.
For a partial run pass -- followed by any of refs paint build view sheet qa.
"""
import bpy,os,sys,math,json
from mathutils import Vector,Quaternion
import numpy as np
from math import sin,cos,pi
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
sys.path.insert(0,root)
names='bell goldBell ball head pine rock twig house0 house1'.split()
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def setup(w,h,scale,samples=2):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.view_settings.view_transform='Standard'
    bpy.ops.object.camera_add(location=(0,-2000,0),rotation=(pi/2,0,0))
    c=sc.camera=bpy.context.object
    c.data.type='ORTHO'
    c.data.ortho_scale=scale
    c.data.clip_end=4000
def render(path):
    bpy.context.scene.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def emit(m,socket):
    t=m.node_tree
    e=t.nodes.new('ShaderNodeEmission')
    t.links.new(socket,e.inputs[0])
    t.links.new(e.outputs[0],next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def imp(folder,name):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(folder+'/'+name+'.glb'))
    objects=list(bpy.context.selected_objects)
    for o in objects:
        m=o.data.materials[0];t=m.node_tree
        if folder=='refs':
            a=t.nodes.new('ShaderNodeVertexColor');a.layer_name=o.data.color_attributes[0].name
        else:a=next(n for n in t.nodes if n.type=='TEX_IMAGE')
        emit(m,a.outputs[0])
    return objects
def layout(objects,x,z,width,height,az,el,exact=None):
    q=Quaternion((1,0,0),el)@Quaternion((0,0,1),az)
    coords=np.array([list(q @ (o.matrix_world @ v.co)) for o in objects for v in o.data.vertices])
    lo=coords.min(0);hi=coords.max(0); d=hi-lo
    scale=exact or min(width/d[0],height/d[2])
    for ob in objects:
        o=ob.copy();bpy.context.collection.objects.link(o)
        o.rotation_mode='QUATERNION';o.rotation_quaternion=q
        o.scale=(scale,)*3
        o.location=Vector((x,0,z))-Vector((lo+hi)*.5)*scale
    return scale*d
def contact(folder,angles,file):
    clear()
    w,h=300,280
    setup(w*len(angles),h*len(names),max(w*len(angles),h*len(names)),3)
    for i,name in enumerate(names):
        objs=imp(folder,name)
        for j,(az,el) in enumerate(angles):
            layout(objs,w*(j-(len(angles)-1)/2),h*((len(names)-1)/2-i),w-22,h-22,az*pi/180,el*pi/180)
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
    render(file)

import subprocess
def studio():
    from presentation import plates,slots
    clear()
    setup(3200,2524,1600,6)
    boxes=[]
    for entry in plates:
        n=entry[0];objs=imp('out',n)
        for x,y,w,h,az,el in slots(*entry):
            d=layout(objs,x-800,631-y,w,h,math.radians(az),math.radians(el))
            boxes.append((x,y,float(d[0]),float(d[2]),n))
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
    render('tmp/studio.png')
    json.dump(boxes,open('tmp/boxes.json','w'))
    clear();setup(2060,1000,2060,6)
    # 720p, 50 degree vertical field of view, 5m, 16m, 40m
    for j,(n,x) in enumerate(zip(names,[-931,-849,-705,-516,-279,-82,37,308,762])):
        objs=imp('out',n)
        for z,dist in [(276,16),(-37,40)]:
            layout(objs,x,z,1e6,1e6,math.radians(25),math.radians(21),720/(2*dist*math.tan(math.radians(25))))
        if n in ('bell','goldBell','ball','twig'):
            layout(objs,{'bell':-635,'goldBell':-342,'ball':17,'twig':384}[n],-310,1e6,1e6,math.radians(166),math.radians(18),720/(10*math.tan(math.radians(25))))
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
    render('tmp/distance.png')
    subprocess.run(['python3','presentation.py'],check=True)

def work(args):
    if 'refs' in args:contact('refs',[(180,3),(148,20),(0,12),(-90,0)],'tmp/before.png')
    if 'paint' in args:subprocess.run(['python3','paint.py'],check=True)
    import sculpt as s
    if 'build' in args:
        clear()
        for n in names:
            f=n.rstrip('01').replace('goldBell','bell')
            s.build(n,getattr(s,f),*([int(n in ['house1','goldBell'])] if f in ('bell','house') else []))
    if 'view' in args:
        names[:]=[n for n in names if os.path.isfile('out/'+n+'.glb')]
        contact('out',[(180,5),(142,22),(0,8),(90,0),(-90,16)],'tmp/check.png')
    if 'sheet' in args:studio()
    if "qa" in args:
        from check import report
        report()
if __name__=='__main__':
    steps={'refs','paint','build','view','sheet','qa'}
    work(steps.intersection(sys.argv) or steps)
