"""Run node blender.mjs make.py for the full build.
Optional passes after -- are bake, check, scan, warn, films and sheet.
Use films followed by clip names to re-render a subset.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from asset import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for directory in ['out','tmp']:os.makedirs(directory,exist_ok=True)
if not args or 'all' in args:args=['bake','check','sheet','films']
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_specular_highlight=False
    sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
    sh.show_backface_culling=True
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.display.render_aa='8'
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
    sc.collection.objects.link(cam);cam.data.type='ORTHO';cam.location=(0,0,20)
    sc.camera=cam
    m=bpy.data.materials.new('Ash');m.use_nodes=True
    v=G['bufferViews'][6];i=v['byteOffset']
    open('tmp/ash.jpg','wb').write(B[i:i+v['byteLength']])
    node=m.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=bpy.data.images.load(os.path.abspath('tmp/ash.jpg'))
    m.node_tree.nodes.active=node
    return sc,m

def render(file,rows,size,aa='8'):
    sc=bpy.context.scene
    sc.display.render_aa=aa
    nx=max(map(len,rows));ny=len(rows)
    width=nx*size;height=ny*size
    pos=[]
    for i,row in enumerate(rows):
        for j,(p,a,b,span,ctr) in enumerate(row):
            q=(p-ctr)@(rx(b-90)@rz(-a)).T/span
            q[:,0]+=j-(nx-1)*.5
            q[:,1]+=(ny-1)*.5-i
            pos.append(q)
    mesh=bpy.data.meshes.new('proof')
    ob=bpy.data.objects.new('proof',mesh);sc.collection.objects.link(ob)
    points=np.vstack(pos)
    face=(tris[None,:,:]+(np.arange(len(pos))*N)[:,None,None]).reshape(-1,3)
    mesh.vertices.add(len(points));mesh.vertices.foreach_set('co',points.astype('f').ravel())
    mesh.loops.add(face.size);mesh.loops.foreach_set('vertex_index',face.astype('i').ravel())
    mesh.polygons.add(len(face));mesh.polygons.foreach_set('loop_start',np.arange(0,face.size,3,dtype='i'))
    mesh.update()
    tex=mesh.uv_layers.new()
    tex.data.foreach_set('uv',uv[face%N].astype('f').ravel())
    mesh.materials.append(bpy.data.materials['Ash'])
    sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
    sc.camera.data.ortho_scale=max(nx,ny)
    sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(mesh)
if 'study' in args:
    start()
    poses=[idle(0)]+[study(n) for n in ['raise','bow','knee','belly','back']]
    render('study',[[(skin(f),a,8,3.6,[0,0,1.15]) for a in [0,70,150]] for f in poses],390)
if 'scan' in args:
    import collision
    collision.scan()
if 'bake' in args:
    from bake import *
    bake()
    runtime=Runtime(path)
    for n in D:
        diff=max(np.abs(skin(runtime.eval(n,t))-skin(pose(n,t))).max() for t in times(n)[::5])
        assert diff<1.e-5
        print('max skin error',n,diff)
if 'check' in args:
    from check import *
    check(Runtime(path))
if 'films' in args or 'warn' in args:
    import boards
    start()
    r=boards.Runtime(boards.path)
    boards.warnings(r,render)
    if 'films' in args:boards.films(r,render,args[args.index('films')+1:] or boards.D)

if 'sheet' in args:
    import subprocess
    from motions import D,hits,steps,warn
    with open('tmp/cuts.json','w') as fp:
        json.dump(dict(clips=D,hits=hits,steps=steps,warn=warn),fp)
    subprocess.run(['python3','sheet.py'],check=True)
