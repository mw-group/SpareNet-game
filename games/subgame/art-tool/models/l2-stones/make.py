"""Run from this directory with node blender.mjs make.py
The authored inputs are masonry.jpg, trim.jpg, moor.jpg and slate.jpg.
Add review for a separate five-angle survey, or check to check near geometry only.
"""
import bpy,os,sys,time
from mathutils import Matrix,Vector
from math import radians
start=time.monotonic()
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,root)
import stone,paint
from stone import *
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
    sc.render.resolution_percentage=100;sc.render.filter_size=1.25
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    d=bpy.data.cameras.new('Plate');d.type='ORTHO'
    ob=bpy.data.objects.new('Plate',d);sc.collection.objects.link(ob);sc.camera=ob
    ob.location=(0,0,90);d.clip_end=180
    return sc
def material(path):
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
    T=nt.nodes.new('ShaderNodeTexImage');T.image=bpy.data.images.load(os.path.abspath(path))
    E=nt.nodes.new('ShaderNodeEmission');M=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(T.outputs[0],E.inputs[0]);nt.links.new(E.outputs[0],M.inputs[0])
    return mat
def build(S,mat):
    me=bpy.data.meshes.new('hard')
    me.from_pydata(S.v.tolist(),[],S.f.tolist())
    layer=me.uv_layers.new(name='Trims')
    tex=S.t.reshape(-1,2)/1024;tex[:,1]=1-tex[:,1]
    layer.data.foreach_set('uv',tex.astype('f').ravel())
    me.update();me.materials.append(mat)
    return me
def render(sc,models,views,path,w,h,margin=.90,cut=False):
    for o in list(sc.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    for i,(name,az,el) in enumerate(views):
        mesh=models[name]
        if cut:
            import bmesh
            bm=bmesh.new();bm.from_mesh(mesh)
            bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,0,-.002),plane_no=(0,0,1),clear_inner=True)
            mesh=mesh.copy();bm.to_mesh(mesh);bm.free()
        ob=bpy.data.objects.new(name,mesh);sc.collection.objects.link(ob)
        R=Matrix.Rotation(radians(el-90),4,'X')@Matrix.Rotation(radians(-az),4,'Z')
        V=np.array([R@v.co for v in mesh.vertices]);size=np.ptp(V,axis=0)
        f=min(w/size[0],h/size[1])*margin
        x=(V[:,0].max()+V[:,0].min())*.5;y=(V[:,1].max()+V[:,1].min())*.5
        ob.matrix_world=Matrix.Translation(((i%cols+.5-cols/2)*w/100-f*x/100,(rows/2-i//cols-.5)*h/100-f*y/100,0))@Matrix.Scale(f/100,4)@R
    sc.render.resolution_x=w*cols;sc.render.resolution_y=h*rows
    sc.camera.data.ortho_scale=max(w*cols,h*rows)/100
    sc.render.filepath=os.path.abspath(path)
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    bpy.ops.render.render(write_still=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('Folder',root,'arguments',args,flush=True)
sc=init()
group=[slabs(k) for k in 'abc']+[wall(k) for k in ('long','low','end')]+[bridge(),pier(),heap(),peat()]
from check import test
for s in group:test(s)
if 'check' in args: sys.exit(0)
a=paint.atlas()
from distant import lods
fars=lods(group,a)
for s in fars:test(s)
group+=fars
paint.save(a,'tmp/colour.jpg',True)
paint.save(paint.down(paint.read('tmp/colour.jpg')),'tmp/half.png')
mat=material('tmp/half.png')
models={s.name:build(s,mat) for s in group}
import deliver,plate
deliver.write(group,models)
if 'review' in args:
    cols=5;rows=len(group)
    render(sc,models,[(s.name,a,e) for s in group for a,e in [(0,8),(90,14),(180,15),(-90,20),(-44,39)]],'tmp/look.png',296,228,cut=False)
plate.plate(sc,models,material,True)
plate.plate(sc,models,material)
print('time',time.monotonic()-start)
