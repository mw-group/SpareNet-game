"""Run with node blender.mjs make.py or add 'review' for the working turntable."""
import bpy,sys,os,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from forms import *
from mathutils import Vector
OPTS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
clear()
S=bpy.context.scene
def viewsetup():
    S.render.engine='CYCLES'
    S.cycles.device='CPU'
    S.cycles.samples=3
    S.cycles.max_bounces=0
    S.cycles.use_denoising=False
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGB'
    S.render.resolution_percentage=100
    S.view_settings.view_transform='Standard'
    S.view_settings.look='None'
    S.world=bpy.data.worlds.new('Paper')
    S.world.use_nodes=True;S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.786,.755,.689,1)
    cam=bpy.data.cameras.new('Study')
    obj=bpy.data.objects.new('Study',cam)
    S.collection.objects.link(obj);S.camera=obj
    cam.type='ORTHO'
def mesh(skin):
    # Weld in position space. Atlas seams and sharp normals stay per loop.
    v={};faces=[];uv=[]
    for p,u,_,_ in skin.f:
        faces.append([v.setdefault(tuple(round(float(x),6) for x in a),len(v)) for a in p])
        uv.extend(u)
    me=bpy.data.meshes.new('hard')
    me.from_pydata(list(v),[],faces)
    me.update()
    layer=me.uv_layers.new()
    for l,(x,y) in zip(layer.data,uv):l.uv=(x/1024,1-y/1024)
    assert not me.validate()
    me.materials.append(paint)
    return me
def paintmat():
    m=bpy.data.materials.new('set');m.use_nodes=True
    nodes=m.node_tree.nodes;links=m.node_tree.links
    nodes.clear()
    def add(name,x):
        a=nodes.new('ShaderNode'+name);a.location.x=x;return a
    t=add('TexImage',-360);t.image=bpy.data.images.load(str(ROOT/'refs'/'things.jpg'))
    e=add('Emission',0);o=add('OutputMaterial',250)
    links.new(t.outputs[0],e.inputs[0]);links.new(e.outputs[0],o.inputs[0])
    return m
def obj(me):
    ob=bpy.data.objects.new(me.name,me);S.collection.objects.link(ob);return ob
def clearobs():
    for ob in list(S.objects):
        if ob!=S.camera:bpy.data.objects.remove(ob,do_unlink=True)
def render(file,w,h):
    S.render.resolution_x=w;S.render.resolution_y=h
    S.render.filepath=str(ROOT/file)
    bpy.ops.render.render(write_still=True)
def review(items):
    clearobs()
    cell=7.7
    for i,(sk,me) in enumerate(items):
        loc=sk.bbox().mean(0)
        for j,(az,el) in enumerate([(0,0),(-28,17),(90,0),(154,14),(180,0)]):
            ob=obj(me)
            ob.rotation_euler=(radians(el),0,radians(az))
            ob.rotation_mode='ZXY'
            ob.location=Vector(((j-2)*cell,0,(2.5-i)*6.92))-ob.rotation_euler.to_matrix()@Vector(loc)
    S.camera.location=(0,-70,0);S.camera.rotation_euler=(pi*.5,0,0)
    S.camera.data.ortho_scale=6*6.92
    render('tmp/review.png',2500,2696)
viewsetup()
paint=paintmat()
items=[(sk,mesh(sk)) for fn in (net,stack,weights) for sk in (fn(False),fn(True))]
from display import *
from package import deliver
def title(x,z,msg,size,mat,align='LEFT',tracking=1.0):
    f=bpy.data.curves.new('Label',type='FONT');f.body=msg
    f.align_x=align;f.align_y='CENTER';f.size=size/100;f.space_character=tracking
    f.materials.append(mat)
    ob=obj(f);ob.location=(x/100,-14,z/100);ob.rotation_euler=(pi/2,0,0)
def sheet():
    clearobs()
    S.cycles.samples=22
    ink=plain('ink',(.045,.038,.034));grey=plain('ink wash',(.191,.165,.142))
    linecol=plain('ruling',(.426,.392,.341))
    def rule(x1,x2,z,h=1):
        poly('line',[(a/100,-15,b/100) for a,b in [(x1,z),(x2,z),(x2,z+h),(x1,z+h)]],[[0,1,2,3]],linecol)
    height=1740
    for i,k in enumerate([4,0,2]):
        z=[height-12,1124,508][i];ht=[604,604,486][i]
        for j in range(2):
            sk,me=items[k+j]
            first,last=(51,1114) if j==0 else (1171,1548)
            rule(first,last,z-ht+65)
            title(first,z-ht+37,sk.name,25 if not j else 23,ink)
            title(last,z-ht+37,str(len(sk.f))+' TRI',16,grey,'RIGHT',1.077)
            for side in [0,1]:
                az=([-17,151],[-15,149],[-31,140])[i][side]
                el=([8,13],[4,9],[17,23])[i][side]
                ob=obj(me);ob.rotation_mode='ZXY';ob.rotation_euler=(radians(el),0,radians(az))
                R=ob.rotation_euler.to_matrix()
                coords=np.array([R@v.co for v in me.vertices])
                w,_,h=np.ptp(coords,axis=0)
                if j:
                    x=1361;v=z-((ht-66)*(.256+.489*side))
                    limw,limh=364,(ht-66)*.453
                else:
                    x=305+549*side;v=z-((ht-66)*.51)
                    limw,limh=510,ht-102
                scale=min(limw/w,limh/h)/100
                ob.scale=(scale,)*3
                ob.location=Vector((x/100,0,v/100))-Vector((coords.min(0)+coords.max(0))*.5)*scale
    S.camera.location=(8,-70,height/200);S.camera.rotation_euler=(pi/2,0,0)
    S.camera.data.ortho_scale=height/100
    render('tmp/plates.png',1600,height)
def yard():
    clearobs()
    S.cycles.samples=16
    S.cycles.max_bounces=1
    S.cycles.diffuse_bounces=1
    S.cycles.use_denoising=True
    S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.695,.665,.613,1)
    wall=plain('plaster',(.695,.684,.678),True);floor=plain('earth',(.702,.688,.637),True)
    poly('40m', [(-20,0,0),(20,0,0),(20,0,10),(-20,0,10)],[(0,1,2,3)],wall)
    poly('yard', [(-45,-80,0),(45,-80,0),(45,.05,0),(-45,.05,0)],[(0,1,2,3)],floor)
    # The static assets use the same emission as the single views.
    # Only the plaster, ground and figure receive the sun and contact shadows.
    for idx,where in [(4,(0,0,0)),(0,(-5.812,-2.522,8)),(0,(6.19,-.028,7.274)),(2,(5.53,-3.954,0))]:
        ob=obj(items[idx][1]);ob.location=where
        if idx==2:ob.rotation_euler.z=.252
    ob=obj(mesh(gallery()));ob.location=(-5.812,0,0)
    man()
    sun=bpy.data.lights.new('northwest','SUN');sun.energy=2.007;sun.angle=radians(5)
    so=obj(sun);so.rotation_euler=Vector((.72,.609,-1)).to_track_quat('-Z','Y').to_euler()
    S.camera.data.type='PERSP'
    for label,at,look,lens,h in [('pass',(1.38,-25.0,3.898),(.34,-1.88,4.185),35.5,805),
                             ('court',(-2.31,-9.328,2.972),(-.305,-1.584,2.899),17.0,811)]:
        S.camera.location=at
        S.camera.rotation_euler=(Vector(look)-Vector(at)).to_track_quat('-Z','Y').to_euler()
        S.camera.data.lens=lens
        render('tmp/'+label+'.png',1600,h)
def assemble():
    ims=[]
    for filename in ['plates','court','pass']:
        im=bpy.data.images.load(str(ROOT/'tmp'/(filename+'.png')),check_existing=False)
        ar=np.empty(im.size[0]*im.size[1]*4,dtype=np.float32)
        im.pixels.foreach_get(ar)
        ims.append(ar.reshape(im.size[1],im.size[0],4))
    separator=np.full((4,1600,4),(.085,.071,.059,1),dtype=np.float32)
    data=np.concatenate([ims[0],separator,ims[1],separator,ims[2]],axis=0)
    im=bpy.data.images.new('Weighing Gate',width=1600,height=data.shape[0],alpha=False,float_buffer=False)
    im.pixels.foreach_set(data.ravel())
    im.filepath_raw=str(ROOT/'out'/'sheet.png');im.file_format='PNG';im.save()
if 'review' in OPTS:
    review(items)
else:
    deliver(items)
    if 'plates' in OPTS:
        sheet();assemble()
    elif 'models' not in OPTS:
        sheet();yard();assemble()
