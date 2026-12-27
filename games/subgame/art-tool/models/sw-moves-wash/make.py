"""Run from project root with node blender.mjs make.py.
Add -- ref to inspect the six supplied clips, -- review for the three-angle
strips plus contact close-ups, or -- bake for the GLB and numeric audit.
"""
import os,sys,struct,json,types
import bpy
from mathutils import Matrix,Quaternion,Vector
sys.path[:0]=[os.getcwd(),os.path.abspath("refs")]
from rig import *
import rig
from math import pi
args = [x for x in sys.argv[sys.argv.index('--')+1:] if x!='--'] if '--' in sys.argv else []
stage = args[0] if args else 'final'
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
def read(fn):
    global source
    b=open(source if fn=='out/sw-body.glb' else fn,'rb').read()
    L=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+L]), b[28+L:]
# Supply omitted modules used by the studio's GLB reader/writer.
def points(mesh,f):
    p=mesh['P']
    skin=np.einsum('ij,jkl->ikl',mesh['W'],f.palette(bones))
    return (skin[:,:,:3]@p[:,:,None])[:,:,0]+skin[:,:,3]
for module in ('metrics','sample','refs.inspectglb','inspectglb'):
    m=sys.modules[module]=types.ModuleType(module)
    m.__dict__.update(vars(rig))
    m.points=points
    m.read=read
import validate as check
from publish import pack
from validate import C
source='refs/sw-body.glb'
def srcfile():
    g,b=read(source)
    view=g['bufferViews'][g['images'][0]['bufferView']]
    off=view['byteOffset']
    open('tmp/field.jpg','wb').write(b[off:off+view['byteLength']])
    return check.File()
orig=srcfile()
im=bpy.data.images.load(os.path.abspath('tmp/field.jpg'))
def material(name,c,texture=False):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=(*[a/255 for a in c],1)
    if texture:
        if not mat.node_tree:mat.use_nodes=True
        nodes=mat.node_tree.nodes
        node=nodes.new('ShaderNodeTexImage')
        node.image=im
        nodes.active=node
        mat.node_tree.links.new(node.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    return mat
skinmat=material('Porcelain',(160,150,143),True)
def meshgeo(name,pts,faces,mat,uv=None,mi=None,extras=[]):
    me=bpy.data.meshes.new(name)
    me.from_pydata(pts.tolist(),[],faces.tolist() if hasattr(faces,'tolist') else faces)
    if uv is not None:
        me.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
    for m in [mat,*extras]:me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index',np.array(mi,'i'))
    ob=bpy.data.objects.new(name,me)
    sc.collection.objects.link(ob)
    return ob
def render(name,w,h,aa='8',bg=(.83,.84,.83)):
    cam=bpy.data.cameras.new('ortho')
    ob=bpy.data.objects.new('ortho',cam)
    sc.collection.objects.link(ob)
    cam.type='ORTHO';cam.ortho_scale=max(w,h)/500
    ob.location=(0,0,12);sc.camera=ob
    sc.world=bpy.data.worlds.new('world')
    sc.world.color=bg
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.film_transparent=False
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.display.render_aa=aa
    s=sc.display.shading
    s.light='FLAT';s.color_type='TEXTURE';s.show_shadows=False;s.show_cavity=False
    s.show_specular_highlight=False;s.show_object_outline=False
    s.background_type='WORLD'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath=os.path.abspath(name+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
def view(az,elev,w,h,x,y,scale,target):
    eye=yaw(az)@pitch(-elev)@Y
    right=yaw(az)@-X
    up=np.cross(eye,right)
    M=np.stack((right,up,eye)).T
    return lambda P: ((P-target)@M*scale+v(x-w/2,h/2-y,0))/500
if stage=='ref':
    w,h=1800,1332
    for j,n in enumerate(lengths):
        for i,t in enumerate(np.linspace(0,lengths[n],10,endpoint=False)):
            f=orig.pose(n,t)
            project=view(-27,9,w,h,90+i*180,112+j*222,95,v(0,0,1.0))
            for m in orig.meshes:meshgeo(n,project(points(m,f)),m['F'],skinmat,m['U'])
    render('tmp/accepted',w,h)
else:
    from motion import *
    exec(open('build.py').read())
