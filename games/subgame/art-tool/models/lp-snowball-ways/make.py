"""Build the complete Snowball Ways set with node blender.mjs make.py.
Blender 5.1 supplies numpy, the mesh tessellator, the glTF reader and Cycles.
The art is procedural and does not require the concept or any intermediate files.
"""
import bpy, os, sys, numpy as np
from mathutils import Vector,Matrix
from math import radians
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for directory in ("out","tmp"):
    os.makedirs(directory,exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'build'
from sculpt import export, lamp, post, ground, powder, warm
import palette
names=['ground0','ground1','ground2','powder','warm','lampGo','lampNo','post']
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.samples=2
    s.cycles.use_denoising=False
    s.cycles.max_bounces=0
    s.render.film_transparent=True
    s.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('camera', bpy.data.cameras.new('camera'))
    s.collection.objects.link(cam)
    cam.data.type='ORTHO'
    cam.location=(0,0,100)
    s.camera=cam
    return s
def draw(s,w,h,path,samples=3):
    s.cycles.samples=samples
    s.camera.data.ortho_scale=max(w,h)
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.resolution_percentage=100
    s.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def readmodel(folder,name):
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(folder+'/'+name+'.glb'))
    result=list(bpy.context.selected_objects)
    for ob in result:
        mat=ob.data.materials[0]
        nt=mat.node_tree
        em=nt.nodes.new('ShaderNodeEmission')
        if folder=='refs':
            col=nt.nodes.new('ShaderNodeVertexColor')
            col.layer_name=ob.data.color_attributes[0].name
            nt.links.new(col.outputs[0],em.inputs[0])
        else:
            col=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
            nt.links.new(col.outputs[0],em.inputs[0])
        nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
        ob.hide_render=True
    return result
def place(obs,x,y,w,h,az,el,extra=0):
    rot=Matrix.Rotation(radians(el-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
    v=np.array([rot@p.co for o in obs for p in o.data.vertices])
    mi=v.min(0);ma=v.max(0)
    scale=extra or min(w/(ma[0]-mi[0]),h/(ma[1]-mi[1]))
    tr=Matrix.Translation((x,y,0))@Matrix.Scale(scale,4)@Matrix.Translation(Vector(-(ma+mi)/2))@rot
    for o in obs:
        ob=o.copy()
        bpy.context.scene.collection.objects.link(ob)
        ob.hide_render=False
        ob.matrix_world=tr
def overview(folder):
    s=reset()
    s.camera.location.z=1200
    s.camera.data.clip_end=3000
    for i,n in enumerate(names):
        obs=readmodel(folder,n)
        if i<3:
            place(obs,(i-1)*540,560,518,270,0,68)
            place(obs,(i-1)*540,314,518,200,17,27)
        elif i<5:
            place(obs,-675+300*(i-3),-114,280,620,0,60)
            place(obs,-675+300*(i-3),-567,280,180,79,19)
        else:
            place(obs,-45+340*(i-5),-4,308,428,3,13)
            place(obs,-45+340*(i-5),-463,308,410,137,27)
    draw(s,1620,1480,'tmp/'+folder+'.png')
if mode in ('refs','build'):
    overview('refs')
def study(tag,ls,angles,w,h):
    s=reset()
    s.camera.location.z=2500
    s.camera.data.clip_end=7000
    for j,n in enumerate(ls):
        obs=readmodel('out',n)
        for i,(az,el) in enumerate(angles):
            place(obs,w*(i-(len(angles)-1)/2),h*((len(ls)-1)/2-j),w*.93,h*.94,az,el)
    draw(s,w*len(angles),h*len(ls),'tmp/'+tag+'.png',5)
if mode in ('lamps','build'):
    reset()
    palette.bake('tmp/atlas.jpg')
    for n in names[5:7]:export(n,lamp(n.endswith('Go')))
    study('lamps',names[5:7],[(0,4),(32,20),(90,0),(167,37)],424,450)
    export('post',post())
    study('post',['post'],[(0,3),(36,20),(90,0),(167,33)],439,792)
if mode in ('tracks','build'):
    reset()
    if mode!='build':palette.bake('tmp/atlas.jpg')
    for j in range(3):export(names[j],ground(j))
    export('powder',powder())
    study('ground',names[:3],[(0,75),(7,22)],882,370)
    study('powder',['powder'],[(0,66),(12,23),(177,33)],460,1080)
if mode in ('warm','build','tracks'):
    reset()
    if mode=='warm':palette.bake('tmp/atlas.jpg')
    export('warm',warm())
    study('warm',['warm'],[(0,66),(10,22),(176,39)],484,1080)
if mode in ('check','build'):
    from verify import verify
    verify(names)
def oncourse():
    sc=reset()
    sc.camera.data.type='PERSP'
    sc.camera.data.angle=radians(68)
    def load(n,locations):
        for o in readmodel('out',n):
            for p in locations:
                a=o.copy()
                sc.collection.objects.link(a)
                a.hide_render=False
                a.location=p
    for i,n in enumerate(names[:3]):
        load(n,[(0,i*24,0)])
    load('lampGo',[(-1.45,-3.12,.42),(1.1,26,.42),(-2.38,48,.42)])
    load('lampNo',[(1.45,-3.12,.42),(-1.08,26,.42),(2.38,48,.42)])
    load('post',[(s*5.24,y,0) for s in (-1,1) for y in [1,17,33,49]])
    load('powder',[(-2.91,12.7,0)])
    load('warm',[(2.88,12.7,0)])
    for j,(loc,t) in enumerate([((0,-8,3.05),(0,0,.38)),((1.6,1.5,2.84),(1,9,.25))]):
        sc.camera.location=loc
        sc.camera.rotation_euler=(Vector(t)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
        draw(sc,1460,852,'tmp/play%d.png'%j,6)
if mode in ('course','build'):oncourse()
def unlit(name,rgb=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    if rgb:em.inputs[0].default_value=(*rgb,1)
    return mat,em
def sheet():
    sc=reset()
    W,H=1600,1500
    sc.camera.location.z=2500
    sc.camera.data.clip_end=6000
    ink,_=unlit('Night enamel',(.021,.074,.156))
    def caption(x,y,title):
        c=bpy.data.curves.new(title,'FONT')
        c.body=title
        c.align_x='CENTER';c.align_y='CENTER'
        c.size=35;c.space_character=1.045
        c.offset=.31;c.resolution_u=10
        ob=bpy.data.objects.new(title,c)
        sc.collection.objects.link(ob)
        ob.location=(x-W*.5,H*.5-y,1300)
        c.materials.append(ink)
    y,x=np.mgrid[0:H,0:W].astype('f')
    y=H-y
    canvas=np.zeros((H,W,4),dtype='f')
    def band(y0,h,top,low):
        t=np.clip((y-y0)/h,0,1)[...,None]
        t=t*t*(3-2*t)
        canvas[:,:,:3]=np.where((y<y0)[...,None],canvas[:,:,:3],(1-t)*np.array(top)+t*np.array(low))
    band(0,445,[173,212,241],[239,249,255])
    band(445,506,[196,219,240],[242,250,255])
    band(951,549,[168,204,235],[237,248,254])
    def shadow(cx,cy,sx,sy,amt=.24):
        sl=np.s_[max(int(H-cy-3*sy),0):min(H,int(H-cy+3*sy)),max(0,int(cx-3*sx)):min(W,int(cx+3*sx))]
        a=np.exp(-((x[sl]-cx)/sx)**2-((y[sl]-cy)/sy)**2)
        r=canvas[sl]
        r[:,:,:3]+=(np.array([36,62,111])-r[:,:,:3])*a[...,None]*amt
    def show(obs,x,y,w,h,az,el):
        place(obs,x-W/2,H/2-y,w,h,az,el)
    for j,n in enumerate(names[5:]):
        obs=readmodel('out',n)
        cx=280+j*520
        caption(cx,402,n)
        if j<2:
            for d in (-1,1):
                px=cx+d*122
                show(obs,px,194,226,289,0 if d==-1 else 147,7 if d==-1 else 29)
                shadow(px,322,86,17,.27)
                shadow(px,321,65,8,.17)
        else:
            for d in (-1,1):
                px=cx+d*115
                show(obs,px,194,212,339,0 if d==-1 else 150,4 if d==-1 else 24)
                shadow(px,357,64,13,.22)
    for j,n in enumerate(names[:3]):
        obs=readmodel('out',n)
        cx=280+j*520
        caption(cx,909,n)
        show(obs,cx,573,482,205,0,76)
        show(obs,cx,777,474,185,159,26)
        shadow(cx,796,190,53,.084)
    for j,n in enumerate(names[3:5]):
        obs=readmodel('out',n)
        cx=412+j*776
        caption(cx,1453,n)
        show(obs,cx,1073,721,176,90,71)
        show(obs,cx,1298,717,232,-52,19)
        shadow(cx,1310,288,59,.078)
    canvas[:,:,:3]=np.clip(canvas[:,:,:3]/255.,0,1)
    canvas[:,:,3]=1
    im=bpy.data.images.new('Ice paper',W,H,alpha=False)
    im.pixels.foreach_set(canvas.ravel());im.update()
    mat,em=unlit('Paper')
    nt=mat.node_tree
    node=nt.nodes.new('ShaderNodeTexImage')
    node.image=im
    node.extension='EXTEND'
    nt.links.new(node.outputs[0],em.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=2,location=(0,0,-1300))
    plane=bpy.context.object
    plane.scale=(W/2+2,H/2+2,1)
    plane.data.materials.append(mat)
    sc.render.image_settings.color_mode='RGB'
    sc.cycles.filter_width=1.13
    draw(sc,W,H,'out/sheet.png',36)
if mode in ('sheet','build'):sheet()
