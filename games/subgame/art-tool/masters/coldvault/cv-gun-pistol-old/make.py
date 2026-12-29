"""Run node blender.mjs make.py for a full rebuild.
Individual stages after -- are geometry, bake, paint, pack, preview, flat, final, sheet.
The local sources are the only image inputs besides the reference arms.
"""
import os,sys,bpy,bmesh,math,json,numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt
root=os.getcwd()
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,root)
args=[s for s in sys.argv[sys.argv.index('--')+1:] if s!='--']
mode=args[0] if args else 'all'
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name,v,f):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],f)
    m.update()
    o=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(o)
    clean(o)
    return o
def clean(o,diss=False):
    b=bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=.0003)
    if diss:bmesh.ops.dissolve_limit(b,angle_limit=.001,verts=b.verts[:],edges=b.edges[:],use_dissolve_boundaries=False)
    bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
    b.to_mesh(o.data);b.free();o.data.update()
def apply(o,m):
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=m.name)
    return o
def boolean(o,cutter,op='DIFFERENCE'):
    m=o.modifiers.new('mill','BOOLEAN');m.object=cutter;m.operation=op;m.solver='EXACT'
    apply(o,m)
    if not len(o.data.vertices):raise RuntimeError(o.name)
    bpy.data.objects.remove(cutter,do_unlink=True);clean(o,True)
    return o
def fillet(p,steps=5):
    # Distance measured along each of the two meeting edges
    v=[]
    for i,q in enumerate(p):
        a,b=Vector(p[i-1][:2]),Vector(p[(i+1)%len(p)][:2]);c=Vector(q[:2])
        if len(q)<3:v.append(tuple(c));continue
        r=min(q[2],.48*(a-c).length,.48*(b-c).length)
        a=c+(a-c).normalized()*r;b=c+(b-c).normalized()*r
        n=steps if r>=2.5 else max(2,steps//2)
        for t in np.linspace(0,1,n+1):v.append(tuple((1-t)**2*a+2*t*(1-t)*c+t*t*b))
    return v
def loft(name,rings,close=False):
    n=len(rings[0]);v=sum(rings,[]);L=len(v)
    f=[(i,i//n*n+(i+1)%n,(i//n*n+(i+1)%n+n)%L,(i+n)%L) for i in range(L if close else L-n)]
    if not close:f+=[tuple(range(n)),tuple(range(L-n,L))]
    return obj(name,v,f)
def extr(name,p,a,b,axis=0,steps=5):
    p=fillet(p,steps)
    return loft(name,[[[(t,x,y),(x,t,y),(x,y,t)][axis] for x,y in p] for t in (a,b)])
def bevel(o,w,seg=2,angle=32,clamp=False):
    m=o.modifiers.new('roll','BEVEL');m.width=w;m.segments=seg*(3 if hi else 1);m.limit_method='ANGLE';m.angle_limit=math.radians(angle);m.use_clamp_overlap=clamp
    apply(o,m);return o
def lathe(name,rings,y,z,axis=0,segments=36,closed=False):
    return loft(name,[[[(t,y+r*cos(u),z+r*sin(u)),(y+r*cos(u),t,z+r*sin(u)),(y+r*cos(u),z+r*sin(u),t)][axis] for u in np.arange(segments*(2 if hi else 1))*2*pi/(segments*(2 if hi else 1))] for t,r in rings],closed)
def box(name,x,y,z,a,b,c,r=0):
    return extr(name,[(x,y,r),(a,y,r),(a,b,r),(x,b,r)] if r else [(x,y),(a,y),(a,b),(x,b)],z,c,2)
def deform(o,fn):
    for v in o.data.vertices:v.co=fn(*v.co)
    o.data.update();return o
def finish(o,j='gun',mat='frame'):
    o['joint']=j;o['mat']=mat
    clean(o)
    b=bmesh.new();b.from_mesh(o.data)
    print(o.name,sum(len(f.verts)-2 for f in b.faces),'bad',sum(not e.is_manifold for e in b.edges),flush=True)
    for f in b.faces:f.smooth=True
    for e in b.edges:e.smooth=e.calc_face_angle(0)<.92
    b.to_mesh(o.data);b.free()
    m=o.modifiers.new('polish','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=35;m.thresh=.005
    if mat!='wood':apply(o,m)
    else:o.modifiers.remove(m)
    pieces.append(o)
def roll(o,w,n):
    b=bmesh.new();b.from_mesh(o.data)
    edges=[e for e in b.edges if abs(e.verts[0].co.x-e.verts[1].co.x)<.001]
    bmesh.ops.bevel(b,geom=edges,offset=w,segments=n* (3 if hi else 1),profile=.52,affect='EDGES',loop_slide=False,clamp_overlap=False)
    b.to_mesh(o.data);b.free();o.data.update()
    return o
def build(high):
    global hi,pieces
    clear();hi=high;pieces=[]
    # Frame profiled down the back of the receiver and into the backstrap.
    o=extr("receiver",[(-108,39.45),(28,39.45),(35,37.4,2),(43,37.6,2.35),(43,31.9,2.35),(31,30.3,4),(20,24,4),(15.8,15,4),(16.5,7,3),(35,-47,6),(38,-56,1.35),(36,-58,1),(-5.8,-58,1.4),(-21,1,4),(-26,19,4),(-33,26.6,4),(-70,26.6,3),(-78,29.7,3),(-108,29.7,2.5)],-10.5,10.5,steps=6)
    roll(o,1.03,4)
    g=extr('guard',[(-79,32),(-65,28),(-65.3,15,3.4),(-60,9,2.8),(-54,6.8,3),(-32,6.3,4),(-26,8,2),(-23,17),(-16,-7),(-26,1.6,5),(-54,2.3,6),(-65,5.7,4),(-71,13.5,4),(-72.2,24,3)],-6.4,6.4)
    roll(g,1.56,4)
    boolean(o,g,'UNION')
    # deep tapered opening for magazine and slot for the ring hammer
    shear=lambda x,y,z:(x,y-.273*z,z)
    boolean(o,deform(box('well',-6.6,-15.5,-69,6.6,15.5,30,2.6),shear))
    boolean(o,box('slot',-4.25,9,32,4.25,47,43,1.2))
    boolean(o,box('trigger slot',-4.1,-47,23,4.1,-31,30,1.9))
    boolean(o,lathe('inlet',[(-111,3.35),(-102,3.35)],0,34.8,1,28))
    # Long weight relief in the dust cover
    for side in [-1,1]:
        cut=extr('scallop',[(-104,32.55,2),(-79,32.55,1.9),(-70,37.15,1.4),(-104,37.15,2)],side*9.15,side*13)
        boolean(o,roll(cut,.2,3))
    finish(o)
    rod=lathe('plug',[(-103,3),(-108.15,3),(-108.72,2.72)],0,34.8,1,28)
    finish(rod,mat='control')
    # Walnut slabs lofted over the steel grip. Round shoulders and belly.
    for side in [-1,1]:
        profile=[(-16,12,4),(-8,22,4),(12.8,22,3),(16.1,17,3),(17.3,-45,4),(17,-53.2,2),(-16.6,-53.2,2),(-17,-4,3)]
        v=fillet(profile,6)
        rings=[]
        for scale,h in [(1,10.53),(1,11.85),(.988,12.9),(.955,13.7),(.88,14.55),(.69,15.3),(.40,15.62),(.17,15.7)]:
            rings.append([(side*(h+max(0,h-12)*.16*max(0,1-((z+16)*scale/40)**2)),y*scale-.273*((z+15)*scale-15),(z+15)*scale-15) for y,z in v])
        w=loft('stock'+str(side),rings)
        finish(w,mat='wood')
    # Slide crown. Slightly reduced front section and broad milled facets on the sides
    rings=[]
    for y,w,h in [(-144,10.3,62.4),(-143,11.25,63.4),(-100,11.25,63.4),(-96,11.7,63.9),(-92,12.35,64.75),(-89,12.5,65),(18,12.5,65),(22,12.35,64.4),(26,11.8,62),(27,11,60.7)]:
        half=[(0,h),(3.6,h),(5.5,h-.45),(7.55,h-1.3),(9.45,h-3.15),(w,55.6),(w,42),(w-1.5,40)]
        rings.append([(x,y,z) for x,z in half+ [(-x,z) for x,z in half[:0:-1]]])
    o=loft('slide',rings)
    boolean(o,lathe('tunnel',[(-150,8.1),(5,8.1)],0,52.5,1,48))
    boolean(o,box('port',-2.9,-62,49,16,-27,72,3.8))
    boolean(o,box('cut',-4.4,18,36,4.4,36,58,1))
    # narrow relief, squared at the step and radiused at the nose
    for side in [-1,1]:
        cut=extr('nose',[(-139,44,3),(-102,44,2),(-98,50.7,2),(-139,50.7,3)],side*10.18,side*15,steps=6)
        boolean(o,roll(cut,.41,3))
    # full length recoil surface, sculpted countersunk cocking serrations on both sides
    for side in (-1,1):
        for i in range(9):
            y=-12.8+i*3.55
            cutter=extr('flute',[(y,42.5,.82),(y+2.05,42.5,.82),(y+2.05,56.5,.82),(y,56.5,.82)],side*11.42,side*14,steps=4)
            deform(cutter,lambda x,y,z:(x,y+(z-42.5)*.235,z))
            boolean(o,cutter)
    bevel(o,.135,2,32)
    finish(o,'slide','slide')
    # barrel lands and stepped recessed muzzle
    barrel=lathe('barrel',[(4,7.5),(-139,7.5),(-140,7.82),(-145.1,7.82),(-145.8,7.35),(-145.8,6.1),(-145.2,5.45),(-145.2,4.85),(-144.7,4.55),(-99,4.55)],0,52.5,1,48)
    ear=box('chamber',-3,-60,49.4,10.95,-28.45,62.65,2)
    bevel(ear,1.75,4,32,True)
    boolean(barrel,ear,'UNION')
    finish(barrel,'part1','barrel')
    # Rear blade with true U notch
    r=extr('rear-sight',[(-10.5,63),(-10.5,67,1),(-8.3,71,1),(-2.6,71),(-2.6,67,.7),(2.6,67,.7),(2.6,71),(8.3,71,1),(10.5,67,1),(10.5,63)],6,17.8,1)
    deform(r,lambda x,y,z:(x,y+max(0,z-65)*.92*(17.8-y)/11.8,z))
    finish(bevel(r,.32,2),'slide','sights')
    f=extr('front-sight',[(-141,62.7),(-136,69.8,.8),(-131.6,69.8,.5),(-131.6,62.7)],-1.6,1.6)
    finish(bevel(f,.33,2),'slide','sights')
    # Closed hammer, through ring
    p=[(12,35),(16.5,32),(25,33,2),(28,38.8,1.3)]
    p+=[(35+9*cos(t),50+9*sin(t)) for t in np.linspace(-1.97,3.63,34)]
    p+=[(19,42,1),(13,40)]
    o=extr('hammer',p,-3.8,3.8)
    boolean(o,lathe('opening',[(-7,4.8),(7,4.8)],35,50,0,32))
    finish(bevel(o,.25,3),'hammer','hammer')
    t=extr('trigger',[(-46,29),(-37.5,29),(-34,25,2),(-33,19,2.5),(-35.5,13,2.8),(-41,9.3,2),(-44.5,9.5,1.2),(-39.5,15.5,3),(-39.2,21.5,2),(-41,24.5,2)],-3.45,3.45)
    finish(roll(t,.42,4),'trigger','barrel')
    # Control paddles
    l=extr('catch',[(-44,36,1),(-40,37,1),(-17,36.6,2),(-14,32,2),(-16,30.9,1),(-35,31.6,2),(-42,30.8,1),(-45,33,1)],-13,-10.51)
    finish(roll(l,.52,3),'lever','control')
    l=extr('safety',[(7,37,2),(12,38,2),(26,34,2),(29,30,1),(26,28.5,1),(11,31,2),(7,33,1)],-14,-10.54)
    finish(roll(l,.6,3),'gun','control')
    l=lathe('release',[(-10.54,3.85),(-13.3,3.85),(-13.85,3.38)],-22.4,15,0,28)
    finish(l,mat='control')
    # magazine, integral flared floor
    def section(a,b,r):return fillet([(-a,-b,r),(a,-b,r),(a,b,r),(-a,b,r)],5)
    rings=[]
    for z,a,b,r in [(-63,9.5,20,2.5),(-62,10.5,21,3),(-59.35,10.5,21,3),(-58.4,9.6,20,2.6),(-58.4,6,14.85,2.4),(16,6,14.85,2.4),(22,5.25,14,2),(24,4.4,13,2)]:
        rings.append([shear(x,y,z) for x,y in section(a,b,r if r>=2.5 else 2.55)])
    o=loft('magazine',rings);finish(o,'mag','mag')
    if high:
        for side in [-1,1]:
            for z in [-41,10]:
                y=-.273*z+(.7 if z>0 else 2)
                o=lathe('rosette',[(side*15,4.6),(side*16.2,4.6),(side*16.48,4.35),(side*16.48,3.4),(side*16.18,3.21),(side*16.34,3),(side*16.64,2.76)],y,z,0,32)
                cut=box('driver',-19,-2.98,-.47,19,2.98,.47)
                a=(.62 if z<0 else -.88)*side
                deform(cut,lambda x,b,c:(x,y+b*cos(a)-c*sin(a),z+b*sin(a)+c*cos(a)))
                for v in cut.data.vertices:
                    if v.co.x*side<0:v.co.x=side*16.02
                boolean(o,cut);finish(o,mat='wood')
    print('TOTAL',sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in pieces))
    bpy.ops.wm.save_as_mainfile(filepath=root+'/tmp/'+('high' if hi else 'game')+'.blend')
if mode in ('all','geometry'):
    build(True)
    build(False)
def clay():
    s=bpy.context.scene
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.3;sh.curvature_valley_factor=1.6
    s.display.render_aa='8'
    s.render.resolution_x=850;s.render.resolution_y=612;s.render.resolution_percentage=100
    c=bpy.data.cameras.new('eye');c.type='ORTHO';c.ortho_scale=250;c.clip_end=2000;c.clip_start=1
    cam=bpy.data.objects.new('eye',c);s.collection.objects.link(cam);s.camera=cam
    for i,axis in enumerate([(-1,0,0),(.8,-.6,.36),(-.43,1,.36),(0,-1,0),(0,1,0)]):
        cam.location=Vector((0,-50 if i<3 else 0,3))+Vector(axis)*500
        cam.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
        if i>=3:s.render.resolution_x=230;c.ortho_scale=145
        s.render.filepath=root+'/tmp/clay%d.png'%i
        bpy.ops.render.render(write_still=True)
if mode=='geometry':clay()
if mode in ('all','geometry','unwrap'):
    import uv
    for name in ('high','game'):
        bpy.ops.wm.open_mainfile(filepath=root+'/tmp/'+name+'.blend')
        obs=sorted([o for o in bpy.context.scene.objects if o.type=='MESH'],key=lambda o:['receiver','plug','stock-1','stock1','slide','barrel','rear-sight','front-sight','hammer','trigger','catch','safety','release','magazine','rosette'].index(o.name.split('.')[0]))
        if name=='high':uv.highdata(obs)
        else:uv.game(obs)
import subprocess,shutil
def run(*args):
    print('Build step',*args,flush=True)
    subprocess.run(args,check=True,env={**os.environ,'PATH':'/opt/homebrew/bin:/usr/bin:/bin:'+os.environ.get('PATH',''),'TMPDIR':root+'/tmp','PYTHONDONTWRITEBYTECODE':'1'})
def python(*args):
    run('/opt/homebrew/bin/python3',*args)
if mode in ('all','bake'):
    run('/bin/sh','compile.sh')
if mode in ('all','paint','package'):
    python('tex.py','input')
    run('/bin/sh','compile.sh','-DPAINT')
    python('tex.py')
if mode in ('all','pack','package'):
    python('reduce.py')
    python('export.py')
    python('verify.py')
if mode in ('all','preview','studio','final','flat','hands','review'):
    import look
    if mode=='all':
        look.run('flat')
        look.run('final')
    elif mode=='review':
        look.review()
    else:
        look.run(mode)
if mode in ('all','sheet'):
    python('sheet.py')
    shutil.copyfile('notes.src','out/notes.md')
if mode=='import-test':
    for prefix in ('w','vm'):
        clear()
        bpy.context.scene.render.fps=30
        bpy.ops.import_scene.gltf(filepath=root+'/out/'+prefix+'-pistol-old.glb')
        objs=bpy.context.scene.objects
        shapes=[o for o in objs if o.type=='MESH' and o.name.startswith(('w-','gun-'))]
        print(prefix,'triangles',sum(len(o.data.loop_triangles) for o in shapes))
        print('mesh bounds',[(o.name,tuple(round(c,4) for c in o.dimensions)) for o in shapes])
        print('actions',[(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
        print('bones',[(o.name,len(o.data.bones)) for o in objs if o.type=='ARMATURE'])
