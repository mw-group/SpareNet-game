"""Run with node blender.mjs make.py for the finished set.
Optional tasks after -- include refs, build, review, turn, barlook,
details, distance, sheet and verify. Build alone updates all GLBs.
The render tasks reload the exported bytes before applying emission.
"""
import bpy, sys, os
from pathlib import Path
from math import radians
from mathutils import Vector, Matrix
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
for d in ['out','tmp']:(ROOT/d).mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
print('Tasks',args,flush=True)
names=['ball0','ball1','ball2','ball3','pin','bar']
def blank():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=3
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.filter_size=1.3
    sc.render.threads_mode='AUTO'
    sc.render.use_persistent_data=False
    cam=bpy.data.objects.new('stage',bpy.data.cameras.new('stage'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.location=(0,-15,0)
    cam.rotation_euler=(radians(90),0,0)
    cam.data.type='ORTHO'
    return sc

def read_models(folder,files=names):
    instances={}
    for nm in files:
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(ROOT/folder/(nm+'.glb')))
        parts=list(bpy.context.selected_objects)
        instances[nm]=parts
        for ob in parts:
            for mat in ob.data.materials:
                nt=mat.node_tree
                if folder=='refs':
                    vertex=nt.nodes.new('ShaderNodeVertexColor')
                    vertex.layer_name=ob.data.color_attributes[0].name
                    color=vertex.outputs[0]
                else:
                    color=next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs[0]
                em=nt.nodes.new('ShaderNodeEmission')
                nt.links.new(color,em.inputs[0])
                nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
            ob.hide_render=True
    return instances

def place(parts,center,x,y,size,angle,el,roll=0):
    transf=Matrix.Translation((x,0,-y)) @ Matrix.Rotation(radians(roll),4,'Y') @ Matrix.Rotation(radians(el),4,'X') @ Matrix.Rotation(radians(-angle),4,'Z') @ Matrix.Scale(size,4) @ Matrix.Translation(-Vector(center))
    for ob in parts:
        c=ob.copy()
        bpy.context.scene.collection.objects.link(c)
        c.hide_render=False
        c.matrix_world=transf @ ob.matrix_world

def render(sc,w,h,path):
    sc.camera.location=(w/2,-4000,-h/2)
    sc.camera.data.clip_end=10000
    sc.camera.data.ortho_scale=max(w,h)
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)

def reference():
    sc=blank()
    inst=read_models('refs')
    for j,name in enumerate(names[:4]):
        for k,(a,e) in enumerate([(0,50),(150,15)]):
            place(inst[name],(0,0,0),145+j*290,145+k*290,1220,a,e)
    for k in range(2):
        place(inst['pin'],(0,0,.0435),1270+k*210,290,1350,180*k,5)
        place(inst['bar'],(0,0,.57),450+k*825,900,530,165*k,10)
    render(sc,1700,1230,'tmp/refs.png')
if 'refs' in args or not args:
    reference()

if 'check' in args:
    import shapes
    for make in [shapes.ball,shapes.pin,shapes.bar]:
        blank()
        mats={n:bpy.data.materials.new(n) for n in ('all_shine','all_shine.001','solid')}
        for p in make():
            ob=p.object(mats)
            print('box',ob.dimensions[:])


def texture(tasks,ss):
    import paint,numpy as np
    rgb=paint.bake(tasks,ss)
    img=bpy.data.images.new('alley',width=1024,height=1024,alpha=False,float_buffer=False)
    pixels=np.ones((1024,1024,4),'f')
    pixels[:,:,:3]=rgb[::-1]/255
    img.pixels.foreach_set(pixels.ravel())
    img.update()
    sc=bpy.context.scene
    settings=sc.render.image_settings
    settings.file_format='JPEG'
    settings.quality=100
    settings.color_mode='RGB'
    img.save_render(str(ROOT/'tmp/alley.jpg'),scene=sc)

def materials():
    image=bpy.data.images.load(str(ROOT/'tmp/alley.jpg'))
    mats={}
    for name in ['all_shine','all_shine.001','solid']:
        mat=bpy.data.materials.new(name)
        mats[name]=mat
        mat.use_nodes=True
        mat.use_backface_culling=True
        nt=mat.node_tree
        ts=nt.nodes.new('ShaderNodeTexImage')
        ts.image=image
        nt.links.new(ts.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    return mats

def build(tasks):
    import shapes
    for group,func,variants in [('balls',shapes.ball,names[:4]),('pin',shapes.pin,['pin']),('bar',shapes.bar,['bar'])]:
        if group not in tasks:continue
        blank()
        mats=materials()
        parts=func()
        for i,nm in enumerate(variants):
            for part in parts:
                if group=='balls' and i:
                    part.coords=[(u+512*(1 if i%2 else -1), v+(300 if i==2 else 0)) for u,v in part.coords]
                part.object(mats)
            bpy.ops.export_scene.gltf(filepath=str(ROOT/'out'/(nm+'.glb')),export_format='GLB',
               export_texcoords=True,export_normals=True,export_cameras=False,export_lights=False,
               export_yup=True,export_apply=True,export_image_format='AUTO',
               export_jpeg_quality=100,export_draco_mesh_compression_enable=False)
            from glb import single_image
            single_image(ROOT/'out'/(nm+'.glb'))
            for ob in list(bpy.data.objects):
                if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
            for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
def balls_review():
    sc=blank()
    sc.cycles.samples=5
    inst=read_models('out',names[:4])
    for j,(a,e) in enumerate([(0,37),(0,0),(90,4),(180,22),(-90,5),(16,86),(136,-32),(-24,29)]):
        place(inst[names[j%4]],(0,0,0),216+(j%4)*432,216+(j//4)*432,1870,a,e)
    render(sc,1728,864,'tmp/pour.png')

if 'build' in args or not args:
    blank()
    tasks=['balls','pin','bar']
    if 'dry' not in args:texture(tasks,1 if 'draft' in args else 2)
    build(tasks)
if 'review' in args or not args: balls_review()

def pin_review():
    sc=blank();sc.cycles.samples=5
    items=read_models('out',['pin'])
    for k,(a,e) in enumerate([(0,4),(40,16),(90,0),(180,8),(-90,-9)]):
        place(items['pin'],(0,0,.0435),162+324*k,461,2260,a,e)
    render(sc,1620,922,'tmp/turn.png')

if 'turn' in args or not args:pin_review()

def sweep_review():
    sc=blank();sc.cycles.samples=6
    inst=read_models('out',['bar'])
    for k,(a,e) in enumerate([(0,0),(160,9),(60,12)]):
        place(inst['bar'],(0,0,.57),321+k*630,273,410,a,e)
    render(sc,1890,550,'tmp/sweep.png')
    sc=blank();sc.cycles.samples=8
    inst=read_models('out',['bar'])
    place(inst['bar'],(0,0,.12),932,245,1165,6,12)
    render(sc,1890,465,'tmp/trim.png')
if 'barlook' in args or not args:sweep_review()

def plate(sc,data=None,color=None):
    import numpy as np
    mat=bpy.data.materials.new('print')
    mat.use_nodes=True
    nt=mat.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
    if color is not None:
        em.inputs[0].default_value=(*[((t/255+.055)/1.055)**2.4 for t in color],1)
        return mat
    h,w=data.shape[:2]
    pixels=np.ones((h,w,4),'f')
    pixels[:,:,:3]=np.clip(data[::-1]/255,0,1)
    img=bpy.data.images.new('paper',width=w,height=h,alpha=False,float_buffer=False)
    img.pixels.foreach_set(pixels.ravel())
    img.update()
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=img
    nt.links.new(tex.outputs[0],em.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(w/2,1800,-h/2),rotation=(radians(90),0,0))
    plane=bpy.context.object
    plane.scale=(w+2,h+2,1)
    plane.data.materials.append(mat)
def label(sc,name,x,y,size,mat):
    font=bpy.data.curves.new(name,'FONT')
    font.body=name
    font.align_x='CENTER'
    font.align_y='CENTER'
    font.size=size
    font.offset=.49
    font.space_character=1.06
    txt=bpy.data.objects.new(name,font)
    sc.collection.objects.link(txt)
    txt.location=(x,0,-y)
    txt.rotation_euler.x=radians(90)
    txt.data.materials.append(mat)
    if name=='ball1':
        # The built-in font uses a single upright for 1, next to two lower-case Ls.
        # Put a flag and foot on that numeral so the file name reads at phone size.
        data=bpy.data.meshes.new('numeral')
        data.from_pydata([(x+dx,-1,-y-dy) for dx,dy in [
            (17,-8),(21.6,-11.8),(23.65,-11.8),(23.65,-8.6),(17,-4.4),
            (17,6.4),(28,6.4),(28,9.38),(17,9.38)]],[],[(4,3,2,1,0),(8,7,6,5)])
        data.materials.append(mat)
        sc.collection.objects.link(bpy.data.objects.new('numeral',data))
def shadow(p,x,y,wx,wy,strength=.9):
    import numpy as np
    sy=slice(int(max(0,y-wy*4)),int(min(len(p),y+wy*4)))
    sx=slice(int(max(0,x-wx*3)),int(min(p.shape[1],x+wx*3)))
    u,v=np.ogrid[sy,sx]
    d=((v-x)/wx)**2+((u-y)/wy)**2
    w=.138*np.exp(-d*.79)+.35*np.exp(-d*4.7)+.32*np.exp(-d*19)
    p[sy,sx]*=1-strength*w[:,:,None]*np.array([.73,.82,.85])

def sheet():
    import numpy as np
    from paint import mix,star,sm
    sc=blank()
    sc.cycles.samples=48
    sc.render.filter_size=1.25
    inst=read_models('out')
    W,H=1600,1344
    y,x=np.indices((H,W),dtype='f')
    r=((x-800)/1040)**2
    field=mix((245,246,242),(218,225,223),r*.6+((y-437)/685)**2)
    field[778:]=mix((244,235,218),(196,179,159),(.36*r+((y-1104)/463)**2)[778:])
    mat=plate(sc,color=(91,56,45))
    def caption(n,cx,cy):
        label(sc,n,cx,cy,31,mat)
        dist=np.abs(x-cx)-(63 if len(n)>3 else 48)
        yy=y-cy-1
        mask=sm(.14,-.035,star(dist/6.5,yy/7.5))
        mask=np.maximum(mask,sm(1.55,.33,abs(yy))*sm(9,11,dist)*sm(44,42,dist))
        field[:]=mix(field,(188,134,64),mask)
    for i,n in enumerate(names[:4]):
        cx=215+i*390
        for a,e,k,cy,d in [([0,11,-8,6][i],[42,39,44,41][i],[0,5,-5,0][i],213,340),
                           ([172,211,150,190][i],[8,18,13,24][i],[-6,2,6,0][i],553,258)]:
            place(inst[n],(0,0,0),cx,cy,d/.217,a,e,k)
            shadow(field,cx,cy+d/2,d*.343,d*.054)
        caption(n,cx,728)
    for cx,a in [(133,0),(341,161)]:
        place(inst['pin'],(0,0,.0435),cx,1034,1158,a,4)
        shadow(field,cx,1254,85,11)
    caption('pin',237,1300)
    for cx,a,e in [(752,0,3),(1305,165,5)]:
        place(inst['bar'],(0,0,.57),cx,1064,345,a,e)
        shadow(field,cx,1256,266,13,.76)
    caption('bar',1028,1300)
    plate(sc,field)
    sc.render.image_settings.color_mode='RGB'
    render(sc,W,H,'out/sheet.png')

def distance():
    import numpy as np
    sc=blank();sc.cycles.samples=12
    inst=read_models('out')
    W,H=1660,976
    field=np.full((H,W,3),(230,221,204),dtype='f')
    for row,dist in enumerate([2,6,20]):
        scl=1080/(2*.57735*dist)
        cy=[542,793,927][row]
        x=130
        for i,nm in enumerate(names[:4]):
            place(inst[nm],(0,0,0),x,cy-.1085*scl,scl,-26+15*i,23)
            shadow(field,x,cy,.086*scl,.018*scl)
            x+=.26*scl
        for a in [0,-40,180]:
            place(inst['pin'],(0,0,-.147),x,cy,scl,a,4)
            shadow(field,x,cy,.058*scl,.008*scl)
            x+=.17*scl
        place(inst['bar'],(0,0,.02),x+.811*scl,cy,scl,3,4)
        label(sc,str(dist)+' m',45,cy-12,24,plate(sc,color=(92,63,43)))
    plate(sc,field)
    render(sc,W,H,'tmp/distance.png')
if 'sheet' in args or not args:sheet()
if 'distance' in args or not args:distance()
if 'verify' in args or not args:
    from inspect_set import verify
    verify(names)

def details():
    import numpy as np
    sc=blank();sc.cycles.samples=8
    inst=read_models('out')
    place(inst['ball0'],(0,0,0),355,381,3100,-8,54)
    place(inst['ball1'],(0,0,0),1055,381,3100,92,-35)
    place(inst['pin'],(0,0,.0435),1600,627,3025,30,8)
    for i,nm in enumerate(names[:4]):
        place(inst[nm],(0,0,0),180+350*i,912,1470,-10,23)
    plate(sc,np.full((1240,1840,3),(196,190,182),dtype='f'))
    render(sc,1840,1240,'tmp/details.png')
if 'details' in args or not args:details()
