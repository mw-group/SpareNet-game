"""Run with node blender.mjs make.py to recreate the three files in out/.
Add -- ref to render just the reference. Add -- proof for smaller QA renders.
Blender builds all meshes, exports, reimports and renders. The two-dimensional
painting and inspection helpers run with the host Python and its Pillow and NumPy.
"""
import bpy,os,sys
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
for path in ['out','tmp']:(ROOT/path).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[a for a in args if a!='--']
print('Running',args,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def view_init(source):
    if source:
        bpy.ops.import_scene.gltf(filepath=str(ROOT/source))
    for ob in sc.objects:
        if ob.type!='MESH':continue
        for mat in ob.data.materials:
            nt=mat.node_tree
            if ob.data.color_attributes:
                col=nt.nodes.new('ShaderNodeVertexColor')
                col.layer_name=ob.data.color_attributes[0].name
            else:
                col=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
            em=nt.nodes.new('ShaderNodeEmission')
            nt.links.new(col.outputs[0],em.inputs[0])
            nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    sc.camera=bpy.data.objects.new('camera',bpy.data.cameras.new('camera'))
    sc.collection.objects.link(sc.camera)
    sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
def render(name,eye,target,lens=21,w=1000,h=560):
    cam=sc.camera
    cam.location=eye
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=lens
    cam.data.clip_start=.015
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(ROOT/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
def views(p):
    for name,eye,target,lens in [('front',(0,-4.6,1.55),(0,2,1.34),20),('back',(1.3,5,1.8),(-.42,-1,1.25),21),('left',(-3.8,-.2,1.5),(4,0,1.4),18),('right',(3.8,.2,1.5),(-4,0,1.4),18),('corner',(-3.9,-6.8,2.8),(0,.2,1.1),19),('up',(0,-2,1.1),(0,2,3.6),18)]:
        render(p+name,eye,target,lens)
if 'ref' in args:
    view_init('refs/room0.glb')
    views('ref')
else:
    import subprocess
    python='/opt/homebrew/bin/python3'
    if 'reuse' not in args:
        subprocess.run([python,'paint.py'],check=True)
    import room
    room.build()
    bpy.ops.export_scene.gltf(filepath=str(ROOT/'out/room0.glb'),export_format='GLB',export_image_format='AUTO',export_yup=True,export_normals=True,export_texcoords=True,export_materials='EXPORT',export_animations=False,export_apply=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    view_init('out/room0.glb')
    views('new')
    render('game',(0,-5.,1.55),(0,1.,1.23),21,1200,680)
    sc.cycles.samples=6
    render('counter',(1.04,4.6,1.55),(1.95,6.30,.67),30,1000,720)
    render('stool',(-1.33,5.1,1.01),(-1.93,6.2,.395),25,960,640)
    render('alcove',(-1.82,.42,1.37),(-3.55,2.42,.66),23,960,640)
    render('paper',(-1.77,-4.35,2.29),(-2.41,-5.6,2.53),32,900,660)
    from mathutils.bvhtree import BVHTree
    import json
    def intersections():
        V=[];F=[]
        for ob in sc.objects:
            if ob.type!='MESH':continue
            off=len(V)
            V.extend([v.co.copy() for v in ob.data.vertices])
            F.extend([[v+off for v in f.vertices] for f in ob.data.polygons])
        tree=BVHTree.FromPolygons(V,F,all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not any((V[a]-V[b]).length<1.e-5 for a in F[i] for b in F[j])]
        print('non-neighbour intersections:',len(hits))
        for i,j in hits[:3]:print([V[k][:] for k in F[i]],[V[k][:] for k in F[j]])
        return len(hits)
    hits=intersections()
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    cam=sc.camera
    fast='proof' in args
    sc.cycles.samples=4 if fast else 12
    cam.data.type='ORTHO'
    cam.data.ortho_scale=18.55
    scale=1 if fast else 2
    render('full',(-15,-9.5,11.8),(0,0,1.24),45,1600*scale,1050*scale)
    from bpy_extras.object_utils import world_to_camera_view
    def project(p):
        x,y,z=world_to_camera_view(sc,cam,Vector((*p,-.1)))
        return [x,1-y]
    outline=[project(p) for p in [(-4.48,-7.596),(4.48,-7.596),(4.55,-4.5),(4.55,4.5),(4.48,7.596),(-4.48,7.596),(-4.55,4.5),(-4.55,-4.5)]]
    with open('tmp/render.json','w') as f:json.dump(dict(outline=outline,hits=hits),f)
    cam.data.type='PERSP'
    render('reverse',(.16,5.1,1.74),(0,-.2,1.27),18.8,1512*scale,612*scale)
    render('milk',(1.205,4.84,1.51),(1.95,6.3,.687),28,980,648)
    render('chaya',(-1.92,.39,1.17),(-3.51,2.22,.66),28,980,648)
    render('bucket',(-1.33,5.1,1.01),(-1.93,6.2,.395),25,980,648)
    subprocess.run([python,'sheet.py'],check=True)
    subprocess.run([python,'verify.py'],check=True)
