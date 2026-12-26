"""Presentation only. The only asset inputs to this file are the GLBs on disk."""
from pathlib import Path
from math import radians,pi
from mathutils import Vector
import bpy, numpy as np, sys
from forms import Surface
def linear(x):
    return ((x/255+.055)/1.055)**2.4
def rgb(t):
    return tuple(linear(x) for x in t)+(1.,)

def start(models,root):
    global scene,cam,assets,tex,ink,atlas,lead
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=1
    scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False
    scene.cycles.filter_width=1.
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.color_depth='8'
    scene.render.dither_intensity=0
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new('Ground')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=rgb((226,220,206))
    assets=[]
    for name in models:
        bpy.ops.import_scene.gltf(filepath=str(root/'out'/(name+'.glb')), import_pack_images=True)
        ob=bpy.context.selected_objects[0]
        im=next(n.image for n in ob.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(im.size)==(1024,1024) and im.packed_file
        atlas=im
        me=ob.data
        me.materials.clear()
        assets.append(me)
        bpy.data.objects.remove(ob,do_unlink=True)
    tex=emission('paper and ink')
    for me in assets: me.materials.append(tex)
    ink=emission('letterpress',(58,51,44))
    lead=emission('lead',(164,152,135))
    cam=obj('view',bpy.data.cameras.new('lens'))
    scene.camera=cam

def obj(n,data,loc=(0,0,0)):
    ob=bpy.data.objects.new(n,data)
    scene.collection.objects.link(ob)
    ob.location=loc
    return ob

def emission(n,col=None):
    mat=bpy.data.materials.new(n); mat.use_nodes=True
    tree=mat.node_tree; nd=tree.nodes; nd.clear()
    out=nd.new('ShaderNodeOutputMaterial')
    emit=nd.new('ShaderNodeEmission')
    if col is None:
        t=nd.new('ShaderNodeTexImage')
        t.image=atlas
        tree.links.new(t.outputs[0],emit.inputs[0])
    else: emit.inputs[0].default_value=rgb(col)
    tree.links.new(emit.outputs[0],out.inputs[0])
    return mat

def render(path,w,h,samples=1):
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.cycles.samples=samples
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)

def flat_view(w,h):
    cam.data.type='ORTHO'; cam.data.ortho_scale=max(w,h)
    cam.location=(w*.5,-2000,h*.5)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.clip_end=5000

def show(i,x,y,size,turn=0,el=0,center=None):
    a=obj('proof',assets[i])
    a.rotation_mode='ZXY'
    a.rotation_euler=(-radians(el),0,radians(turn))
    a.scale=(size,)*3
    a.location=Vector((x,0,y))-a.rotation_euler.to_matrix()@Vector((0,0,size*([1.80,1.80,1.10,1.10][i] if center==None else center)))
    return a

def proof(tmp):
    flat_view(2000,1330)
    for i in [0,1]:
        for j,(th,el) in enumerate([(0,0),(180,0),(72,7),(-34,19),(136,-16),(-90,-2)]):
            show(i,[182,550,853,1135,1549,1850][j],1112-i*440,110,th,el)
    for i in [2,3]:
        for j,(th,el) in enumerate([(0,0),(90,0),(185,14),(245,-30),(40,65)]):
            a=show(i,115+j*222,336-(i-2)*216,320,th,el,.28)
            a.data=a.data.copy()
            for v in a.data.vertices:
                if v.co.z>.61: v.co.z=.64
        show(i,1300+(i-2)*156,210,178,0,0)
        show(i,1690+(i-2)*80,83,28,-33,0)
        show(i-2,1730,307-(i-2)*113,28,-8,0)
    render(tmp/'proof.png',2000,1330,5)

def compose(root,models,args):
    start(models,root)
    if '--distance' in args:
        # Simulate a forty-five metre switch with a 60 degree horizontal field
        # of view on a 1920-pixel screen. Compare opposites at the same range.
        cam.data.type='PERSP';cam.data.lens=31.177
        cam.location=(0,-45,1.3)
        cam.rotation_euler=(pi/2,0,0)
        for i in range(4):
            for j in range(2):
                x=-16.8+i*9.6+j*4.0
                z=(0 if i<2 else .32)
                n=(0 if i<2 else 2)+j
                ob=obj('45m',assets[n],(x,0,z))
                ob.rotation_euler.z=radians((0,153,0,138)[i])
        render(root/'tmp'/'switch.png',1920,240,20)
        return
    if '--proof' in args:
        proof(root/'tmp')
        return
    if '--stage' in args:
        theatre(root,1600,920,4)
        return
    finish(root,models)

def theatre(root,w,h,samples=5):
    import stage
    stage.hall(sys.modules[__name__])
    render(root/'tmp'/'hall.png',w,h,samples)

def label(title,x,y,x1,x2):
    cu=bpy.data.curves.new('caption','FONT')
    cu.body=title; cu.size=27;cu.space_character=1.12
    cu.align_x='CENTER';cu.align_y='CENTER'
    text=obj('caption',cu,(x,-10,y))
    text.rotation_euler.x=pi/2
    cu.materials.append(ink)
    bpy.context.view_layer.update()
    pad=text.dimensions.x*.5+22
    for a,b in ((x1,x-pad),(x+pad,x2)):
        plane(a,b,y-.52,y+.52,lead,-20)

def plane(x1,x2,y1,y2,mat,depth):
    me=bpy.data.meshes.new('rule')
    me.from_pydata([(x1,depth,y1),(x2,depth,y1),(x2,depth,y2),(x1,depth,y2)],[],[(0,1,2,3)])
    me.materials.append(mat)
    return obj('rule',me)

def contact(root,models):
    bg=emission('natural paper',(226,220,206))
    names=list(models)
    flat_view(1600,1136)
    for i in range(2):
        y=568*(1-i)
        show(i,257,y+306,127,6,1)
        show(i,715,y+306,127,149,-12)
        label(names[i],484,y+40,49,919)
        show(i+2,1036,y+306,208,-4,0)
        show(i+2,1202,y+306,208,198,0)
        # A tighter crop beneath the fold shows the ironwork from below.
        detail=show(i+2,1410,y+255,498,55,16,.30)
        detail.location.y+=900*i
        plane(1255,1599,y+535,1800,bg,-473+900*i)
        label(names[i+2],1269,y+40,987,1550)
    render(root/'tmp'/'contact.png',1600,1136,12)

def join(root,panels):
    # Pass through the exact sRGB bytes from the two Cycles renders.
    import zlib,struct
    def block(tag,b):
        return struct.pack('>I',len(b))+tag+b+struct.pack('>I',zlib.crc32(tag+b))
    rows=[]
    for name,h in panels:
        im=bpy.data.images.load(str(root/'tmp'/name))
        assert tuple(im.size)==(1600,h)
        ar=np.empty(1600*h*4,np.float32)
        im.pixels.foreach_get(ar)
        raw=np.rint(ar.reshape(h,1600,4)[::-1,:,:3]*255).astype('uint8')
        rows.append(b''.join(b'\0'+row.tobytes() for row in raw))
    head=struct.pack('>IIBBBBB',1600,sum(h for _,h in panels),8,2,0,0,0)
    (root/'out'/'sheet.png').write_bytes(b'\x89PNG\r\n\x1a\n'+block(b'IHDR',head)+
            block(b'IDAT',zlib.compress(b''.join(rows),6))+block(b'IEND',b''))

def finish(root,models):
    theatre(root,1600,920,12)
    start(models,root)
    contact(root,models)
    join(root,[('hall.png',920),('contact.png',1136)])
