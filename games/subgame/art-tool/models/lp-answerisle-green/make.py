"""Build and inspect the island orchard. Run with node blender.mjs make.py"""
import bpy, sys, os, math, json, struct
import numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
if not args:args='refs paint build sheet game turn check'.split()
print('Args',args)
names='leaf0 leaf1 leaf2 leaf3 bush0 bush1 bush2 bush3 pine0 pine3 fruit'.split()

def readglb(path):
    buf=Path(path).read_bytes()
    end=20+int.from_bytes(buf[12:16],'little')
    doc=json.loads(buf[20:end])
    bin=buf[end+8:]
    def acc(i):
        a=doc['accessors'][i]; b=doc['bufferViews'][a['bufferView']]
        ar=np.frombuffer(bin,{5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']],a['count']*int(a['type'][-1] if a['type']!='SCALAR' else 1),a.get('byteOffset',0)+b.get('byteOffset',0)).reshape(a['count'],-1)
        return ar/np.iinfo(ar.dtype).max if a.get('normalized') else ar
    p=doc['meshes'][0]['primitives'][0]
    data={k:acc(i) for k,i in p['attributes'].items()}
    data['pos']=data['POSITION'][:,[0,2,1]]*[1,-1,1]
    data['tri']=acc(p['indices']).reshape(-1,3)
    return doc,data,bin

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=4
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.film_transparent=False
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.node_tree.nodes.get("Background").inputs[0].default_value=(.92,.885,.8,1.)
    return sc

def material(tex=None):
    m=bpy.data.materials.new('wax')
    nodes=m.node_tree.nodes; nodes.clear(); link=m.node_tree.links.new
    emit=nodes.new('ShaderNodeEmission')
    if tex:
        sh=nodes.new('ShaderNodeTexImage');sh.image=tex
    else:
        sh=nodes.new('ShaderNodeVertexColor');sh.layer_name='Ink'
    link(sh.outputs[0],emit.inputs[0])
    link(emit.outputs[0],nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m

def addmodel(data,mat):
    mesh=bpy.data.meshes.new('soft'); mesh.from_pydata(data['pos'].tolist(),[],data['tri'].tolist())
    mesh.materials.append(mat)
    if 'COLOR_0' in data:
        cs=mesh.color_attributes.new(name='Ink',type='FLOAT_COLOR',domain='POINT')
        cs.data.foreach_set('color',np.column_stack((data['COLOR_0'][:,:3],np.ones(len(data['pos'])))).astype('f').ravel())
    else:
        uv=mesh.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',(data['TEXCOORD_0'][data['tri'].ravel()]*[1,-1]+[0,1]).astype('f').ravel())
    mesh.update()
    return mesh

def place(mesh,az,el,x,y,size,aspect=1):
    obj=bpy.data.objects.new('specimen',mesh)
    bpy.context.collection.objects.link(obj)
    R=Matrix.Rotation(math.radians(el)-math.pi/2,3,'X') @ Matrix.Rotation(math.radians(-az),3,'Z')
    vv=np.array([R@v.co for v in mesh.vertices])
    scale=size/max(np.ptp(vv[:,:2],axis=0)/[aspect,1.])
    center=(vv.min(0)+vv.max(0))/2
    obj.matrix_world=Matrix.Translation(Vector((x,y,0))-Vector(center)*scale) @ (R*scale).to_4x4()
    return obj

def render(sc,path,w,h,unit=320):
    cam=bpy.data.cameras.new('Orthographic')
    cam.type='ORTHO'; cam.ortho_scale=max(w,h)/unit
    ob=bpy.data.objects.new('view',cam)
    sc.collection.objects.link(ob)
    ob.location=(0,0,30)
    sc.camera=ob
    sc.render.resolution_x=w; sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)

def originals():
    sc=reset(); mat=material()
    for i,n in enumerate(names):
        d=readglb('refs/'+n+'.glb')[1]
        mesh=addmodel(d,mat)
        cols=d['COLOR_0']
        print(n, 'colors',np.round(np.quantile(cols,[.05,.5,.95],axis=0)**(1/2.2)*255).astype(int))
        for a,(az,el) in enumerate([(0,5),(132,33)]):
            place(mesh,az,el,(i%4-1.5)*1.6+(a-.5)*.78,1.1*(1-i//4),.98,.745)
    render(sc,'tmp/originals.png',1920,990,300)

def preview(group):
    from grove import form
    sc=reset()
    world=sc.world
    world.node_tree.nodes.get("Background").inputs[0].default_value=(.9,.854,.722,1.)
    tex=bpy.data.images.load(str(ROOT/'tmp/orchard.jpg'))
    mat=material(tex)
    for i,n in enumerate(group):
        obj=form(n,readglb('refs/'+n+'.glb')[1]['pos'])
        obj.data.materials.append(mat)
        mesh=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        for j,(az,el) in enumerate([(0,5),(90,10),(207,22),(33,38)]):
            place(mesh,az,el,(j-1.5)*1.08,(len(group)/2-.5-i)*1.12,1.04)
    render(sc,'tmp/'+group[0]+'.png',1814,470*len(group),420)

def build(group):
    from grove import form
    from packing import export
    reset();jpg=Path('tmp/orchard.jpg').read_bytes()
    for n in group:
        obj=form(n,readglb('refs/'+n+'.glb')[1]['pos'])
        path='out/'+n+'.glb'
        export(obj,path,jpg)
        bpy.data.objects.remove(obj,do_unlink=True)
def proof(mode):
    import display
    sc=reset()
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.79,.884,.83,1.)
    tex=bpy.data.images.load(str(ROOT/'tmp/orchard.jpg'))
    mat=material(tex)
    meshes={}
    for n in names:
        mesh=addmodel(readglb('out/'+n+'.glb')[1],mat)
        display.ground_level(mesh)
        meshes[n]=mesh
    if mode=='sheet':display.sheet(sc,meshes,material,render)
    elif mode=='game':display.game(sc,meshes)
    elif mode=='turn':
        for i,n in enumerate(names):
            for j,(az,el) in enumerate([(0,0),(-90,4),(180,4),(90,5),(54,34),(-131,48)]):
                place(meshes[n],az,el,(j-2.5)*1.08,(5-i)*1.12,1.04)
        sc.cycles.samples=6
        render(sc,'tmp/turn.png',1296,2464,200)

if __name__=='__main__':
    if 'refs' in args:originals()
    if 'paint' in args:
        reset()
        from paint import atlas
        atlas()
    if 'see' in args:preview(args[args.index('see')+1:])
    if 'build' in args:build(names)
    for mode in ('sheet','game','turn'):
        if mode in args:proof(mode)
    if 'check' in args:
        from packing import comparison, test_import
        test_import(names)
        comparison(names,readglb)
