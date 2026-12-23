"""Build Slatemoor's plants. Run with node blender.mjs make.py"""
import sys, os, time
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix,Vector
from math import pi,cos,sin,radians
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
os.chdir(ROOT)
for directory in ("tmp","out"): (ROOT/directory).mkdir(exist_ok=True)
import forms
t0=time.time()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Plant studio',ROOT,args,bpy.app.version)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=2
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.render.resolution_percentage=100
scene.view_settings.view_transform='Standard'
scene.world=bpy.data.worlds.new('Paper')
scene.world.use_nodes=True
def rgb(c):
    x=np.array(c)/255
    return tuple(np.where(x>.04045,((x+.055)/1.055)**2.4,x/12.92))+(1.,)
def background(c):
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=rgb(c)
background((253,244,226))
def emission(color=(1.,1.,1.,1.),im=None):
    mat=bpy.data.materials.new('ink')
    mat.use_nodes=True
    nt=mat.node_tree
    sh=nt.nodes.new('ShaderNodeEmission')
    sh.inputs[0].default_value=color
    if im:
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=im
        nt.links.new(tex.outputs[0],sh.inputs[0])
    nt.links.new(sh.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return mat
def mesh(m,mat):
    data=bpy.data.meshes.new('hard')
    data.from_pydata(m.v.tolist(),[],m.f.tolist())
    data.materials.append(mat)
    data.polygons.foreach_set('use_smooth',np.ones(len(m.f),bool))
    uv=data.uv_layers.new(name='Paint')
    a=m.uv.copy()/512
    a[:,:,1]=1-a[:,:,1]
    uv.data.foreach_set('uv',a.astype('f').ravel())
    data.update()
    return data
def render(file,w,h,samples=2):
    camera=bpy.data.cameras.new('proof')
    ob=bpy.data.objects.new('proof',camera)
    camera.type='ORTHO';camera.ortho_scale=max(w,h)
    camera.clip_end=12000
    ob.location=(w/2,h/2,5000)
    scene.collection.objects.link(ob)
    scene.camera=ob
    scene.cycles.samples=samples
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB'
    scene.render.filepath=str(ROOT/file)
    bpy.ops.render.render(write_still=True)
    for obj in list(scene.objects):bpy.data.objects.remove(obj,do_unlink=True)
    print(file,round(time.time()-t0,2),'seconds since start')
def rotation(angle,elev):
    return Matrix.Rotation(radians(-90+elev),4,'X') @ Matrix.Rotation(radians(-angle),4,'Z')
def place(data,name,x,y,s,angle,elev,z=0):
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    ob.matrix_world=Matrix.Translation((x,y,z)) @ rotation(angle,elev) @ Matrix.Scale(s,4)
    return ob
def proof(models,materials,tag,views=None,cell=324):
    views=views or [(0,6),(90,6),(180,6),(-90,6),(38,26),(-135,-17)]
    h=cell*len(models)
    for i,m in enumerate(models):
        data=mesh(m,materials[0])
        if len(materials)>1:
            for mat in materials[1:]:data.materials.append(mat)
            data.polygons.foreach_set('material_index',m.matidx.astype('i'))
        for j,(a,e) in enumerate(views):
            v=m.v@np.array(rotation(a,e))[:3,:3].T
            center=(v.max(axis=0)+v.min(axis=0))*.5
            s=cell*.91/np.ptp(v,axis=0)[:2].max()
            place(data,m.name,cell*(j+.5)-center[0]*s,h-cell*(i+.5)-center[1]*s,s,a,e)
    render('tmp/'+tag+'.png',cell*len(views),h)
def maquette(models):
    colors=[np.array(col) for col in [(146,155,78),(112,154,79),(175,118,165),(216,122,98),(226,205,179),(165,96,63)]]
    mats=[emission(rgb(np.clip(c*(.5+.065*k),0,255))) for c in colors for k in range(12)]
    for i,m in enumerate(models):
        m.matidx=np.round((m.fn@[-.42,-.37,.82]+1)*5.5)+12*np.where(np.isin(m.region,['bark','spur','limb']),5,i%5)
    proof(models,mats,'block')
models=[forms.thorn()]+[forms.bush(i) for i in range(3)]+[forms.cotton(),forms.distant()]
import checks
import stretch
for plant in models:stretch.relax(plant)
for plant in models:checks.geometry(plant)
if 'block' in args:maquette(models)
else:
    import pigments
    image=pigments.bake(models)
    mat=emission(im=image)
    proof(models,[mat],"paint")
    proof(models[:1],[mat],"tree",[(0,3),(131,4),(-145,-18)],cell=615)
    proof(models[1:4],[mat],"turf",[(0,8),(66,25),(155,57)],cell=418)
    proof(models[4:5],[mat],"wool",[(0,3),(90,2),(-143,10)],cell=466)
    def distance_proof():
        background((186,195,189))
        V=[(0,4),(45,2),(90,2),(135,3),(180,4),(-88,6)]
        rows=[0,5,0,5,0,5,1,2,3,4]
        for i,k in enumerate(rows):
            m=models[k]
            data=mesh(m,mat)
            d=[30,30,60,60,60,60,12,8,6,6][i]
            s=970/d
            for j,(a,e) in enumerate(V):
                if i in (4,5):a+=24
                center=rotation(a,e)@Vector((1.74,-.07,0) if k in (0,5) else (0,0,0))
                y=[1110,910,791,687,583,479,367,270,184,17][i]
                place(data,m.name,(j+.5)*180-center.x*s,y,s,a,e)
        render('tmp/distance.png',1080,1290,8)
        background((253,244,226))
    distance_proof()
    import plate
    plate.sheet(models,mat,mesh,place,rotation,render,emission,rgb,background)
    import deliver
    deliver.send(models,image,mesh)
    deliver.notes(models,deliver.audit(models))
