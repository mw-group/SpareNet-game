"""Rebuild with node blender.mjs make.py
Optional stages after -- are refs, build, verify, proof, distance or sheet.
All exports and the report refer to the same atlas, generated once per build.
"""
import sys,os,math,json,struct
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector, Matrix
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
names=['boat0','boat1','buoy','sail','shell','kite','kiteBig']
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('running',args,base)
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def scene(w,h):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.filter_size=1.1
    cam=bpy.data.cameras.new('Review')
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)
    cam.clip_end=20000
    ob=bpy.data.objects.new('Review',cam)
    sc.collection.objects.link(ob)
    sc.camera=ob
    ob.location=(w/2,h/2,6000)
    return sc
def render(sc,p):
    sc.render.filepath=str(base/p)
    bpy.ops.render.render(write_still=True)
def emission(ob,ref):
    m=ob.data.materials[0]
    nt=m.node_tree
    if not ref:
        c=next(n for n in nt.nodes if n.type=='TEX_IMAGE').outputs[0]
    else:
        v=nt.nodes.new('ShaderNodeVertexColor')
        v.layer_name=ob.data.color_attributes[0].name
        c=v.outputs[0]
    n=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(c,n.inputs[0])
    nt.links.new(n.outputs[0], next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def load(name,ref=False):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.import_scene.gltf(filepath=str(base/('refs' if ref else 'out')/(name+'.glb')))
    obs=bpy.context.selected_objects[:]
    for o in obs:
        emission(o,ref)
        for cl in o.users_collection:cl.objects.unlink(o)
    return obs
def place(obs,cx,cy,w,h,az,el,scale=1):
    rot=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))).to_track_quat('Z','Y').inverted().to_matrix().to_4x4()
    pts=np.array([tuple(rot @ o.matrix_world @ v.co) for o in obs for v in o.data.vertices])
    c=(pts.max(0)+pts.min(0))/2
    s=scale*min(w/max(np.ptp(pts[:,0]),.01),h/max(np.ptp(pts[:,1]),.01))
    for o in obs:
        no=o.copy()
        bpy.context.scene.collection.objects.link(no)
        no.matrix_world=Matrix.Translation((cx,cy,0)) @ Matrix.Scale(s,4) @ Matrix.Translation(-Vector(c)) @ rot @ o.matrix_world
def proof(ref=False):
    clear()
    W,H=(360,295) if ref else (394,332)
    sc=scene(W*5,H*7)
    for j,name in enumerate(names):
        obs=load(name,ref)
        views=[(0,0),(90,0),(180,15),(-65,40),(22,56)] if j<4 else [(0,0),(80,6),(180,0),(-35,30),(25,10)]
        for i,(a,b) in enumerate(views):
            place(obs,W*(i+.5),H*(6.5-j),W-22,H-18,a,b)
    render(sc,'refs-view.png' if ref else 'proof.png')
def produce(which):
    clear()
    import paint,mesh,hull
    hull.painting()
    builders={}
    builders['boat0']=lambda:[hull.boat()]
    builders['boat1']=lambda:[hull.boat(True)]
    for module in ['beacon','treasure','wind','canvas']:
        mod=__import__(module)
        mod.painting()
        for name in names[2:]:
            if hasattr(mod,name):builders[name]=getattr(mod,name)
    paint.export_image()
    for name in which:
        mesh.glb(name,builders[name]())
def review(which):
    clear()
    sc=scene(1800,len(which)*450)
    sc.cycles.samples=4
    for i,name in enumerate(which):
        o=load(name)
        for j,(a,b) in enumerate([(0,0),(180,3),(68,14),(-138,28)]):
            if name=='sail':a=[82,245,28,-114][j]
            place(o,225+j*450,(len(which)-i-.5)*450,426,410,a,b)
    render(sc,'study.png')
def paper(sc,dark=False):
    import paint
    W=sc.render.resolution_x;H=sc.render.resolution_y
    q=np.arange(H).reshape(-1,1)
    if dark:
        A=paint.ramp(q,0,'419595',H,'234760')
    else:
        A=paint.ramp(q,0,'749da6',475,'2c4f66',476,'faf2df',930,'f1eadf',H,'d9e4e5')
    A=np.repeat(A,W,axis=1)
    return A
def shadow(A,cx,cy,rx,ry,strength=.20):
    H,W,_=A.shape
    x0=max(0,int(cx-2.5*rx));x1=min(W,int(cx+rx*2.5))
    y0=max(0,int(cy-ry*2.5));y1=min(H,int(cy+ry*2.5))
    X=np.arange(x0,x1)-cx
    Y=np.arange(y0,y1)-cy
    t=np.exp(-(X[None,:]/rx)**2-(Y[:,None]/ry)**2)
    A[y0:y1,x0:x1]*=1-strength*t[:,:,None]
def lit(col,name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nt=mat.node_tree
    n=nt.nodes.new('ShaderNodeEmission')
    n.inputs[0].default_value=(*col,1)
    nt.links.new(n.outputs[0], next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    return mat,n
def background(A):
    H,W,_=A.shape
    mat,n=lit((1,1,1),'Paper')
    im=bpy.data.images.new('Wash',width=W,height=H,alpha=False,float_buffer=True)
    c=A/255
    rgb=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
    im.pixels.foreach_set(np.dstack((rgb,np.ones((H,W)))).astype('f').ravel())
    im.update()
    ni=mat.node_tree.nodes.new('ShaderNodeTexImage');ni.image=im;ni.extension='EXTEND'
    mat.node_tree.links.new(ni.outputs[0],n.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=1,location=(W/2,H/2,-1000))
    plane=bpy.context.object
    plane.scale=(W,H,1)
    plane.data.materials.append(mat)
def label(text,x,y,color=None,size=29):
    cr=bpy.data.curves.new('Type',type='FONT')
    cr.body=text
    cr.align_x='CENTER';cr.align_y='CENTER'
    cr.size=size
    cr.space_character=1.15
    o=bpy.data.objects.new(text,cr);bpy.context.scene.collection.objects.link(o)
    o.location=(x,y,1500)
    cr.materials.append(lit(color or (.044,.101,.146),'Label')[0])
def sheet():
    clear()
    sc=scene(1600,1610)
    sc.cycles.samples=28
    sc.render.filter_size=1.25
    A=paper(sc)
    for j,name in enumerate(names):
        obs=load(name)
        if j<2:
            x=411+778*j
            place(obs,x,1416,716,315,61,28)
            place(obs,x,1149,680,224,-137,8.4)
            shadow(A,x,1050,213,15,.13)
            label(name,x,992)
        if name=='sail':
            place(obs,217,737,367,390,79,12)
            place(obs,602,737,367,390,-124,26)
            shadow(A,214,542,130,9)
            shadow(A,595,545,122,14,.16)
            label(name,411,504)
        if name=='buoy':
            place(obs,1010,734,332,364,44,6)
            place(obs,1369,734,340,355,202,34)
            shadow(A,1010,550,112,9)
            shadow(A,1370,559,103,11)
            label(name,1190,504)
        white=(1,.966,.88)
        if name=='shell':
            place(obs,184,258,289,320,13,9)
            place(obs,503,258,289,320,159,14)
            for x in [186,503]:shadow(A,x,111,74,8,.17)
            label(name,346,41,white)
        if name=='kite':
            place(obs,791,248,212,322,-13,6)
            place(obs,991,248,212,322,157,12)
            label(name,899,41,white)
        if name=='kiteBig':
            place(obs,1226,253,213,362,-8,6)
            place(obs,1458,253,211,362,157,12)
            label(name,1337,41,white)
    background(A)
    render(sc,'out/sheet.png')
def far():
    clear()
    sc=scene(1710,1320)
    sc.cycles.samples=6
    background(paper(sc,True))
    def add(obs,x,y,d,az,el):
        rot=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),-math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))).to_track_quat('Z','Y').inverted().to_matrix().to_4x4()
        pts=np.array([tuple(rot@v.co) for o in obs for v in o.data.vertices])
        c=(pts.max(0)+pts.min(0))/2
        for o in obs:
            obj=o.copy()
            sc.collection.objects.link(obj)
            obj.matrix_world=Matrix.Translation((x,y,0)) @ Matrix.Scale(442/d,4) @ Matrix.Translation(-Vector(c)) @ rot
    for i,name in enumerate(names):
        obs=load(name)
        a=[-22,142,15,122,164,25,-23][i]
        e=[34,29,32,27,18,22,18][i]
        add(obs,[227,690,1054,1459,228,480,836][i],[1070,1070,1100,974,584,578,586][i],4,a,e)
        add(obs,127+i*232,224,12,a,e)
        add(obs,127+i*232,58,30,a,e)
    render(sc,'distance.png')

args=[a for a in args if a!='--']
if not args:args=['build','verify','sheet']
if 'refs' in args:proof(True)
if 'build' in args:
    Path('out').mkdir(exist_ok=True)
    produce(names)
if 'verify' in args:
    import check
    check.report(names)
if 'proof' in args:proof()
if 'distance' in args:far()
if 'sheet' in args:sheet()
if 'study' in args:review(args[args.index('study')+1:])
