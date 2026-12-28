"""Ebbcourt scenery. Run with node blender.mjs make.py [mode]"""
import bpy, math, os, sys, struct, json, numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
(root/"tmp").mkdir(exist_ok=True)
(root/"out").mkdir(exist_ok=True)
sys.path.insert(0,str(root))
names=['rock','rock2','rock3','isle','isle2','isle3','dune']
mode=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
def parse(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:20+n]); payload=b[28+n:]
    def read(i):
        a=g['accessors'][i]; t=a['componentType']; v=g['bufferViews'][a['bufferView']]
        dtype={5126:'<f',5123:'<H',5125:'<I',5121:'u1'}[t]
        return np.frombuffer(payload,dtype=dtype,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]).reshape(a['count'],-1)
    p=g['meshes'][0]['primitives'][0]; att={k:read(i) for k,i in p['attributes'].items()}
    pos=att['POSITION'][:,[0,2,1]]*[1,-1,1]
    return g,pos,read(p['indices']).reshape(-1,3),att,payload
ref={name:parse('refs/'+name+'.glb') for name in names}
def mesh(name,verts,faces):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts.tolist(),[],faces.tolist())
    data.update()
    return data
def emit(name):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nt=m.node_tree
    nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m,nt,e
def render(file,w,h,bg=(.78,.87,.89),samples=3):
    sc=bpy.context.scene
    cam=bpy.data.objects.new("Stage",bpy.data.cameras.new("Stage"))
    cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h);cam.data.clip_end=10000
    cam.location=(w/2,-h/2,3000)
    sc.camera=cam;sc.collection.objects.link(cam)
    sc.world=bpy.data.worlds.new('staging')
    sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples; sc.cycles.use_denoising=False; sc.cycles.max_bounces=0
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard';sc.render.filepath=str(root/file)
    bpy.ops.render.render(write_still=True)
def view(data,x,y,w,h,az,el,zoom=1,dx=0,dy=0):
    ob=bpy.data.objects.new(data.name,data)
    bpy.context.scene.collection.objects.link(ob)
    rot=Matrix.Rotation(math.radians(el-90),3,'X')@Matrix.Rotation(math.radians(-az),3,'Z')
    pts=np.array([rot@v.co for v in data.vertices])
    cen=(pts.max(0)+pts.min(0))/2
    size=pts.max(0)-pts.min(0)
    scale=min(w/size[0],h/size[1])*zoom
    ob.matrix_world=Matrix.Translation(Vector((x+dx,-y+dy,0))-Vector(cen*scale))@rot.to_4x4()@Matrix.Scale(scale,4)
    return ob
def show_refs():
    for i,(name,(g,pos,faces,a,_)) in enumerate(ref.items()):
        d=mesh(name,pos,faces)
        attr=d.color_attributes.new('paint','FLOAT_COLOR','POINT')
        c=a['COLOR_0'];print(name,'colour:', (np.percentile(c,[2,50,95],axis=0)**(1/2.2)*255).astype(int),flush=True)
        attr.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel())
        m,nt,e=emit('ref')
        node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='paint'
        nt.links.new(node.outputs[0],e.inputs[0])
        d.materials.append(m)
        for j,(az,el) in enumerate([(0,7),(90,9),(201,22),(0,90)]):
            view(d,200+400*j,120+240*i,375,219,az,el)
    render('tmp/references.png',1600,1680,samples=3)
if 'refs' in mode:
    show_refs()
else:
    import coast
    coast.make(sys.modules[__name__])
