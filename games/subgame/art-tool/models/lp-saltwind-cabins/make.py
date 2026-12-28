import bpy,os,sys
from mathutils import Vector
from pathlib import Path
path=Path(__file__).resolve().parent
os.chdir(path)
for folder in ('out','tmp'):(path/folder).mkdir(exist_ok=True)
sys.path.insert(0,str(path))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('args',args,os.getcwd())
names=['in-clover','in-pepper','in-walnut']
scene=bpy.context.scene
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global scene
    scene=bpy.context.scene
def workbench(mode):
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.light='FLAT'
    sh.color_type=mode
    sh.show_shadows=sh.show_cavity=sh.show_specular_highlight=False
    scene.display.render_aa='16'
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
    cam=bpy.data.cameras.new('view')
    scene.camera=bpy.data.objects.new('view',cam)
    scene.collection.objects.link(scene.camera)
    cam.clip_start=0.01
def render(loc,at,scale,dim,dest,perspective=False):
    cam=scene.camera
    cam.location=loc
    cam.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if perspective else 'ORTHO'
    if perspective:cam.data.lens=scale
    else:cam.data.ortho_scale=scale
    scene.render.resolution_x,scene.render.resolution_y=dim
    scene.render.filepath=str(path/(dest+'.png'))
    bpy.ops.render.render(write_still=True)
def refs():
    clear()
    for i,n in enumerate(names):
        bpy.ops.import_scene.gltf(filepath=str(path/'refs'/(n+'.glb')))
        ob=bpy.context.selected_objects[0]
        print(ob.name,ob.data.color_attributes.active_color,ob.dimensions[:])
        ob.location.z= -i*4
    workbench("VERTEX")
    for i,n in enumerate(names):
        render((0,.14,-i*4),(0,-1,-i*4-.12),17,(980,520),"tmp/"+n+"-pilot",True)
        render((2.6,3.5,-i*4+.72),(0,-.45,-i*4-.15),3.6,(880,530),"tmp/"+n+"-3q")
    render((9,24,10),(0,0,-4),20,(1400,1000),'tmp/refs')
    render((-8,-24,3),(0,0,-4),20,(1400,1000),'tmp/refsB')
    render((0,-.01,35),(0,0,-4),20,(1400,520),'tmp/refsT')
if 'refs' in args:refs()
import bmesh,subprocess,shutil
import numpy as np
from body import Builder
def build(i):
    clear()
    verts,polys=Builder(i).build()
    mesh=bpy.data.meshes.new("hull")
    mesh.from_pydata(verts,[],[q for q,t in polys])
    mesh.update()
    texcoord=mesh.uv_layers.new(name="UVMap")
    for face,(_,tex) in zip(mesh.polygons,polys):
        for j,co in zip(face.loop_indices,tex):texcoord.data[j].uv=co
    bm=bmesh.new()
    bm.from_mesh(mesh)
    print('nonmanifold:',[e.index for e in bm.edges if not e.is_manifold])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update()
    # Each detachable component has its own outward winding.
    pool=set(bm.faces)
    while pool:
        group=set()
        stack=[pool.pop()]
        while stack:
            f=stack.pop()
            group.add(f)
            for e in f.edges:
                for nbr in e.link_faces:
                    if nbr in pool:
                        pool.remove(nbr)
                        stack.append(nbr)
        if sum(f.normal.dot(f.verts[0].co)*f.calc_area() for f in group)<0:
            bmesh.ops.reverse_faces(bm,faces=list(group))
    bm.normal_update()
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    ob=bpy.data.objects.new("hull",mesh)
    scene.collection.objects.link(ob)
    mat=bpy.data.materials.new('solid')
    mat.use_backface_culling=False
    tree=mat.node_tree
    nodes=tree.nodes
    tex=nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(str(path/'tmp/atlas.jpg'))
    tree.links.new(tex.outputs[0],nodes.get('Principled BSDF').inputs[0])
    nodes.active=tex
    mesh.materials.append(mat)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.context.view_layer.update()
    print('Box',np.asarray(ob.bound_box).min(0),np.asarray(ob.bound_box).max(0))
    return ob
def views(i,show=False):
    n='tmp/'+names[i]
    workbench("TEXTURE")
    r=[10.4,8.4,18][i]
    z=[0,-.31,.12][i]
    render((.32*r,-1.22*r,.64*r),(0,-.34,z),r*1.06,(1280,540),n+'-all')
    render((0,.24,.028),(0,-1,-.195),16,(1260,800),n+'-fly',True)
    render((-.39,1.7,.41),(0,-.45,-.16),[37,42,32][i],(1152,800),n+'-dash',True)
    render((1.6,-2.6,.95),(0,-.53,-.14),3.72,(1072,630),n+'-outer')
    loc=[(-.47, -1.0,.66),(.54,-1.0,.63),(-.54,-1,.52)][i]
    focus=[(0,-.39,-.04),(0,-.62,-.37),(0,.12,.12)][i]
    # framings for the printed sheet
    render(Vector(focus)+Vector(loc)*r,focus,r*1.08,(2160,1216),n+'-span')
    loc=[(0,.834,.104),(.37,.897,.292),(-.41,1.075,.288)][i]
    focus=[(0,-.66,-.203),(-.042,-.48,-.244),(.091,-.615,-.198)][i]
    render(loc,focus,[34,37,30][i],(1472,1040),n+'-interior',True)
    if i==2:
        render((4.1,-3.3,-.34),(2.6,.14,.02),3.3,(950,650),n+'-engine')
        render((4.1,2.9,-.4),(2.6,.45,.02),3.8,(950,650),n+'-engineback')
    if show:
        for suffix,p in [('front',(0,-10,0)),('back',(0,10,0)),('left',(-10,0,0)),('right',(10,0,0)),('below',(-5,20,-10))]:
            scale=r*1.06 if p[1] else [3.4,3.6,4.3][i]
            render(p,(0,-.4,z) if not p[1] else (0,0,z),scale,(1100,575 if not p[1] or suffix=='below' else 275),n+'-'+suffix)
def local(script):
    python=shutil.which('python3')
    print('texture bake and typesetting interpreter',python)
    subprocess.run([python,script],cwd=path,check=True)
import deliver
if 'refs' not in args:
    if 'fast' not in args or not Path('tmp/atlas.jpg').exists():local('paint.py')
    for i in range(3):
        ob=build(i)
        deliver.check(ob.data)
        out=path/'out'/(names[i]+'.glb')
        deliver.export(out,ob)
        clear()
        bpy.ops.import_scene.gltf(filepath=str(out))
        ob=bpy.context.selected_objects[0]
        nodes=ob.data.materials[0].node_tree.nodes
        nodes.active=next(node for node in nodes if node.type=='TEX_IMAGE')
        views(i,'review' in args)
    deliver.write_report(names)
    if 'review' in args:local('survey.py')
    local("layout_sheet.py")
