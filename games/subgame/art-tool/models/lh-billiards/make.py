"""Rebuild the delivery with node blender.mjs make.py
Optional arguments: ref renders and measures the reference set, clay renders
the new geometry alone, fast reuses the last JPEG for framing checks.
"""
import bpy, sys, os, math, numpy as np, bmesh
from mathutils import Vector
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
for folder in ('tmp','out'): (ROOT/folder).mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def readmodel(name):
    bpy.ops.import_scene.gltf(filepath=str(ROOT/(name+'.glb')),merge_vertices=True)
    return bpy.context.selected_objects[0]
def examine(obj):
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=0.000005)
    todo=set(bm.verts)
    items=[]
    while todo:
        new={todo.pop()}
        group=set()
        while new:
            group.update(new)
            new={e.other_vert(v) for v in new for e in v.link_edges}-group
            todo-=new
        coords=np.array([v.co for v in group])
        items.append((len(group),coords.min(axis=0),coords.max(axis=0),coords))
    items.sort(key=lambda item: -item[0])
    print(obj.name,len(items))
    for i,(n,a,b,c) in enumerate(items):
        if i<100: print(i,n,a.round(6),b.round(6))
    np.savez('tmp/'+obj.name+'.npz',*[it[-1] for it in items])
    bm.free()
def setup():
    sc=scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_object_outline=False
    sc.display.shading.show_specular_highlight=False
    sc.display.shading.show_shadows=False
    sc.display.shading.show_cavity=False
    sc.display.render_aa='16'
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.render.resolution_percentage=100
    cd=bpy.data.cameras.new('View')
    sc.camera=bpy.data.objects.new('View',cd)
    sc.collection.objects.link(sc.camera)
def view(name,pos,scale=3.2,res=(950,390),aim=(0,0,-.37),lens=0):
    sc=scene
    cam=sc.camera
    cam.data.type='PERSP' if lens else 'ORTHO'
    if lens: cam.data.lens=lens
    cam.data.ortho_scale=scale
    cam.location=Vector(pos)+Vector(aim)
    cam.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=res
    sc.render.filepath=str(ROOT/('tmp/'+name+'.png'))
    bpy.ops.render.render(write_still=True)
def allviews(prefix):
    view(prefix+'front',(0,-6,0))
    view(prefix+'back',(0,6,0))
    view(prefix+'left',(-6,0,0),2,(610,350))
    view(prefix+'right',(6,0,0),2,(610,350))
    view(prefix+'top',(0,0,6),3.1,(1050,600))
    view(prefix+'under',(0,0,-6),3.1,(940,540))
    view(prefix+'3q',(3,-5,3.2),3.65,(1250,780))
if 'ref' in args:
    table=readmodel('refs/table')
    setup()
    allviews('ref')
    examine(table)
    felt=readmodel('refs/felt-green')
    examine(felt)
    view('reffit',(-2.2,-3.7,3.2),3.6,(1220,895))
    view('refcorner',(-1.4,-1.7,2),.62,(810,670),(-1.27,-.61,-.05))
    readmodel('refs/lamp')
    view('refhall',(2,-4,1.7),4.6,(880,880),(0,0,.78))
else:
    exec(Path('build.py').read_text())
