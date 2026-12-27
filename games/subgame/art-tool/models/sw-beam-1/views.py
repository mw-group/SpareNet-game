"""Unlit proof scenes, loaded exclusively from the shipping GLBs."""
from pathlib import Path
import bpy, numpy as np, math
from math import *
from mathutils import Matrix,Vector,Euler
from forge import read
from atlas import save,load,sample

def new_scene(w,h,paper=(235,229,218),aa=3):
    global scene,width,height
    width=w;height=h
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=aa
    scene.cycles.max_bounces=1
    scene.cycles.use_denoising=False
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('paper')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(*linear(paper),1)
    scene.render.film_transparent=False
    scene.render.filter_size=1.25
    cam=bpy.data.cameras.new('proof')
    scene.camera=link(cam)
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)
    cam.clip_end=40000
    scene.camera.location=(0,0,10000)
    objects.clear()
    materials.clear()
def link(data):
    o=bpy.data.objects.new('proof',data)
    scene.collection.objects.link(o)
    return o
def linear(rgb):return tuple(((c/255+.055)/1.055)**2.4 for c in rgb)
objects={};materials={}
def emission(rgb=None,tex=None,cull=False):
    key=(rgb,tex,cull)
    if key in materials:return materials[key]
    mat=materials[key]=bpy.data.materials.new('colour')
    mat.use_nodes=True
    tree=mat.node_tree;tree.nodes.clear()
    node=tree.nodes.new;connect=tree.links.new
    out=node('ShaderNodeOutputMaterial')
    em=node('ShaderNodeEmission')
    if tex:
        t=node('ShaderNodeTexImage')
        t.image=bpy.data.images.load(str(Path(tex).resolve()),check_existing=True)
        connect(t.outputs[0],em.inputs[0])
    else:em.inputs[0].default_value=(*linear(rgb),1)
    output=em.outputs[0]
    if cull:
        mix=node('ShaderNodeMixShader')
        connect(node('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
        connect(output,mix.inputs[1]);connect(node('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[2])
        output=mix.outputs[0]
    connect(output,out.inputs[0])
    return mat
def make_geo(verts,tri,mat,uv=None):
    me=bpy.data.meshes.new('readback')
    me.from_pydata(verts,[],tri)
    me.materials.append(mat)
    if uv is not None:
        lay=me.uv_layers.new()
        for dest,(u,v) in zip(lay.data,uv):dest.uv=(float(u),float(1-v))
    return me
def model(n):
    if n not in objects:
        pos,no,uv,f,jpg=read('sw-'+n)
        if not objects:Path('tmp/readback.jpg').write_bytes(jpg)
        assert jpg==Path('tmp/readback.jpg').read_bytes()
        objects[n]=make_geo(pos.tolist(),f.tolist(),emission(tex='tmp/readback.jpg',cull=True),uv[f.ravel()])
    return link(objects[n])
def words(s,x,y,size,col=(63,54,46),align='CENTER'):
    font=bpy.data.curves.new('type','FONT')
    font.body=s;font.size=size;font.align_x=align;font.align_y='CENTER'
    font.space_character=1.1; font.resolution_u=9
    font.materials.append(emission(col))
    obj=link(font);obj.location=(x-width/2,height/2-y,3000)
def line(x,y,w,h=1,c=(170,159,144)):
    link(make_geo([(a-width/2,height/2-b,2900) for a,b in [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]],[(0,1,2,3)],emission(c)))
def render(dest):
    scene.render.filepath=str(Path(dest).resolve())
    bpy.ops.render.render(write_still=True)
    return load(dest)
def rot(az,el):
    return Euler((radians(90-el),0,radians(az)),'XYZ').to_matrix().transposed()
def sample_obj(name,box,az,el,maxscale=1e5):
    o=model(name)
    r=rot(az,el)
    q=np.array([r@p.co for p in o.data.vertices])
    lo=q.min(0);hi=q.max(0)
    w,h=hi[:2]-lo[:2]
    x,y,W,H=box
    scale=min(W/w,H/h,maxscale)
    loc=Vector((x+W/2-width/2,height/2-y-H/2,0))-Vector((hi+lo)*.5)*scale
    o.matrix_world=Matrix.Translation(loc)@r.to_4x4()@Matrix.Scale(scale,4)
def compare(arr,name):
    a=sample(arr,1000,round(len(arr)*1000/arr.shape[1]))
    ref=[]
    for n in ('beam-2','beam','ink-a','style-ink','planks'):
        r=load('refs/'+n+'.jpg')
        if n=='style-ink':r=r[:1080]
        if n=='planks':r=r[:168]
        ref.append(sample(r,520,round(len(r)*520/r.shape[1])))
    b=np.vstack(ref)
    proof=np.full((max(len(a),len(b)),1530,3),242,'f')
    proof[:len(a),:1000]=a;proof[:len(b),1010:]=b
    save('tmp/'+name+'-ref.jpg',proof)
def review(names):
    for i in range(0,len(names),5):
        subs=names[i:i+5]
        new_scene(1900,len(subs)*310,(231,226,216),4)
        for j,n in enumerate(subs):
            y=j*310
            words('sw-'+n,950,y+287,19)
            for k,(a,b) in enumerate([(0,0),(180,0),(90,0),(-90,0),(29,27),(-31,27),(20,65)]):
                sample_obj(n,(k*270+12,y+10,250,253),a,b)
        arr=render('tmp/turn%d.png'%i)
        compare(arr,'turn%d'%i)
def run(test):
    names=[n for n in ('beampiece','panrim','pointer','doorpaper','kneelstone','paperwall','axle','beamend','panpin') if Path('out/sw-'+n+'.glb').exists()]
    if test:review(names);distant()
    else:sheet()

def place(name,pos=(0,0,0),angle=0):
    o=model(name);o.location=pos;o.rotation_euler.z=radians(angle)
    return o
def camera(p,look,lens=30,ortho=None):
    c=scene.camera;c.location=p
    c.rotation_euler=Vector(np.subtract(look,p)).to_track_quat('-Z','Y').to_euler()
    c.data.clip_start=.012
    if ortho:c.data.ortho_scale=ortho
    else:c.data.type='PERSP';c.data.lens=lens
def panel(pts,uv=None,rgb=None,tex='tmp/readback.jpg'):
    if rgb:mat=emission(rgb)
    else:mat=emission(tex=tex)
    return link(make_geo(pts,[tuple(range(len(pts)))],mat,np.array(uv)/1024 if uv is not None else None))
def rectuv(x,y,u,v):return [(x,v),(u,v),(u,y),(x,y)]
def actor(x,y,z,side=False):
    # 1.80 metre black cut-paper scale figure. Coordinates in centimetres.
    ink=(28,26,24)
    def cut(points):
        p=[(x+u/100,y,z+v/100) if side else (x+u/100,y,z+v/100) for u,v in points]
        panel(p,rgb=ink)
    if not side:
        cut([(-6,153),(-9,158),(-11,164),(-11,160),(-12,166),(-14,165),(-12,172),(-9,174),(-12,174),(-6,178),(-3,178),(-5,180),(0,179),(6,180),(5,178),(11,175),(10,174),(14,168),(11,169),(11,161),(9,163),(8,158),(6,154),(7,149),(16,145),(-14,145),(-7,149)])
        cut([(-22,138),(-19,143),(-14,144),(-16,147),(-13,151),(-9,152),(13,151),(16,147),(15,145),(20,143),(25,136),(20,126),(17,110),(15,100),(20,86),(22,78),(18,79),(18,76),(12,78),(7,76),(-2,78),(-14,74),(-13,77),(-22,75),(-16,99),(-18,116)])
        cut([(-21,141),(-25,137),(-27,126),(-28,111),(-27,101),(-25,94),(-23,86),(-22,82),(-19,80),(-18,95),(-19,100),(-19,117),(-16,131)])
        cut([(22,141),(26,133),(26,125),(29,112),(27,102),(26,94),(27,88),(24,80),(20,81),(19,86),(21,98),(21,106),(19,119),(16,128)])
        cut([(-16,90),(-17,70),(-14,55),(-15,47),(-13,42),(-15,38),(-12,16),(-13,11),(-18,7),(-18,3),(-16,1),(-13,0),(-3,0),(-3,4),(-4,6),(-3,8),(-5,16),(-3,36),(-4,46),(-2,58),(3,82),(3,90)])
        cut([(-2,84),(4,62),(10,45),(9,36),(12,19),(11,12),(12,5),(20,4),(23,6),(21,13),(18,18),(20,38),(18,53),(18,64),(14,83)])
    else:
        cut([(-7,150),(-10,162),(-9,171),(-4,178),(3,180),(12,177),(15,171),(14,168),(17,163),(14,162),(13,155),(7,154),(6,148),(12,143),(17,137),(14,128),(10,103),(14,83),(-20,78),(-14,104),(-17,134),(-14,145)])
        cut([(-10,138),(-19,115),(-29,96),(-32,87),(-28,83),(-22,91),(-12,105),(0,126)])
        cut([(13,137),(19,116),(32,105),(40,98),(39,93),(31,94),(20,102),(9,111),(6,128)])
        cut([(-17,84),(-21,60),(-26,44),(-46,18),(-43,10),(-32,3),(-26,5),(-33,15),(-17,31),(-9,41),(7,75),(7,89)])
        cut([(-12,88),(-5,68),(12,43),(25,12),(26,0),(49,0),(47,5),(36,10),(27,45),(22,55),(10,83)])
def floor_shadow(x,y,z,w,d,rgb):
    panel([(x+w*(1+.06*sin(i*13))*cos(i*pi/20),y+d*(1+.12*cos(i*5))*sin(i*pi/20),z) for i in range(40)],rgb=rgb)
def passage():
    new_scene(1600,912,(245,240,230),8)
    camera((.17,-2.375,2.13),(-.025,4.6,1.09),36)
    door=5.91
    for s in (-1,1):
        for y in [-4.16,-.16,3.84]:
            place('paperwall',(s*.9,y,0),-90*s)
        # thin wall backing
        panel([(s*.91,-1,0),(s*.91,6,0),(s*.91,6,3.16),(s*.91,-1,3.16)],rgb=(151,144,133))
    # room context, hand-painted paving and the respondent's door
    panel([(-1,0,-.014),(1,0,-.014),(1,6,-.014),(-1,6,-.014)],rgb=(94,87,78))
    for i in range(13):
        y0=door-i*.53;y1=y0-.519
        for j in (-1,0,1):
            l=(j-.5)*.73+.01+(i%2)*.28;r=l+.718
            panel([(l,y1,0),(r,y1,0),(r,y0,0),(l,y0,0)],
                  rectuv(19,12,1008,994)[(i+j)%4:]+rectuv(19,12,1008,994)[:(i+j)%4],tex='paint/stone.png')
    panel([(-1,door+.03,0),(1,door+.03,0),(1,door+.03,4),(-1,door+.03,4)],rgb=(111,102,93))
    def doorquad(left,right,b,t,dist,uv=None,rgb=None):
        panel([(left,dist,b),(right,dist,b),(right,dist,t),(left,dist,t)],uv,rgb)
    doorquad(-.60,.60,0,2.5,door+.02,rgb=(44,40,36))
    panel([(-1,door,2.72),(1,door,2.72),(1,door,4),(-1,door,4)],rectuv(22,42,1000,619),tex='paint/stone.png')
    doorquad(-.56,.56,.193,2.40,door,[(12,63),(12,372),(305,372),(305,63)])
    for z in (.53,1.99):
        doorquad(-.554,.554,z,z+.136,door-.006,rectuv(470,977,704,1016))
    doorquad(-.73,.73,2.50,2.72,door-.02,rectuv(32,79,290,122))
    for x in [-.67,.67]:
        doorquad(x-.10,x+.10,0,2.5,door-.02,[(12,80),(12,116),(297,116),(297,80)])
    place('doorpaper',(0,door,0))
    place('kneelstone',(0,door-1.335,0))
    floor_shadow(-.312,3.22,.002,.301,.12,(133,124,117))
    floor_shadow(-.312,3.22,.004,.213,.058,(94,86,81))
    actor(-.312,3.22,.005)
    return render('tmp/passage.png')
def horizon():
    new_scene(1600,242,(248,245,239),12)
    camera((0,-90,6.3),(0,0,-.33),ortho=64)
    for i in range(-2,3):place('beampiece',(i*12,0,0))
    place('beamend',(29.57,0,0))
    actor(-7.3,0,0,True)
    return render('tmp/horizon.png')
def vista():
    new_scene(945,513,(248,245,239),10)
    camera((-20,0,2.1),(0,-.08,-2.9),33)
    # The length walk. The frame is aligned with the deck, stopping at the end pin.
    for i in range(-2,3):place('beampiece',(i*12,0,0))
    place('beamend',(29.57,0,0))
    return render('tmp/vista.png')
def bearing():
    new_scene(655,513,(248,245,239),8)
    camera((4.2,-8,4.5),(0,0,1.46),ortho=7.55)
    place('axle')
    for s in (-1,1):
        x=2.5*s;w=3.14*s
        p=[(x,-1.62,0),(w,-1.62,0),(w,1.62,0),(x,1.62,0)]
        q=[(u,v,3.2) for u,v,z in p]
        for i in range(4):
            panel([p[i-1],p[i],q[i],q[i-1]],rectuv(4,17,1014,998) if i in (0,2) else rectuv(692,800,755,845),tex='paint/stone.png' if i in (0,2) else 'tmp/readback.jpg')
        panel(q,rectuv(47,45,1001,986),tex='paint/stone.png')
    return render('tmp/bearing.png')
def gallery(far):
    rows=[
    [('paperwall',726,(-23,13),(46,25)),('doorpaper',420,(21,26),(-43,38)),('kneelstone',454,(25,38),(-149,42))],
    [('beampiece',938,(-17,33),(166,11)),('axle',662,(-18,11),(135,20))],
    [('beamend',395,(-14,7),(64,12)),('panpin',422,(20,10),(95,6)),('panrim',581,(24,22),(157,13)),('pointer',202,(15,11),(142,9))]]
    sizes=[355,315,434] if not far else [283,249,318]
    new_scene(1600,sum(sizes)+19,(230,224,213) if not far else (218,212,201),8)
    y=11
    for row,h in zip(rows,sizes):
        x=0
        for n,w,a,b in row:
            name=n+('-far' if far else '')
            for i,p in enumerate([a,b]):
                sample_obj(name,(x+17+i*(w/2-6),y+16,w/2-28,h-78),*p)
            words('sw-'+name,x+w/2,y+h-32,19 if w>210 else 15)
            run=w/2-min(len(name)*5.9+28,w/2-30)-23
            if run>6:
                line(x+20,y+h-32,run)
                line(x+w-20-run,y+h-32,run)
            x+=w
        y+=h
    return render('tmp/gallery%d.png'%far)
def sheet():
    panels=[passage(),horizon(),np.hstack([vista(),bearing()]),gallery(False),gallery(True)]
    arr=[]
    for i,p in enumerate(panels):
        if i>0:arr.append(np.full((2,1600,3),(121,111,100),'f'))
        arr.append(p)
    a=np.vstack(arr)
    save('out/sheet.png',a)
    compare(a,'sheet')

def distant():
    # At 1,600px horizontal resolution and 53 degrees horizontal FOV, 45 m.
    new_scene(1600,470,(246,241,233),16)
    for x,name in zip((112,265,377,562,925,1220,1335,1434,1524),
             ('paperwall','doorpaper','kneelstone','axle','beampiece','beamend','panrim','panpin','pointer')):
        for line_no in [0,1]:
            sample_obj(name+('-far' if line_no else ''),(x-300,line_no*186+4,600,182),19,14,1600/45)
        words(name,x,423,16)
    arr=render('tmp/45m.png')
    compare(arr,'distance')
