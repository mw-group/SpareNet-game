"""Build, pack, verify and render the Six Town props with Blender 5.1.
Usage: node blender.mjs make.py
Optional passes: refs, test 0 2, audit, pack, all (skip refs), reimport.
"""
import bpy, os, sys, json, struct, math
import numpy as np
from mathutils import Matrix, Vector
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for sub in ("out","tmp"): (root/sub).mkdir(exist_ok=True)
sys.path.insert(0,str(root))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
assets=['tree'+str(i) for i in range(6)]+['cloud']
def read(path):
    b=Path(path).read_bytes()
    end=20+struct.unpack_from('<I',b,12)[0]
    g=json.loads(b[20:end])
    blob=b[end+8:]
    def buf(i):
        d=g['bufferViews'][i]
        pos=d.get('byteOffset',0)
        return blob[pos:pos+d['byteLength']]
    def a(i):
        acc=g['accessors'][i]
        return np.frombuffer(buf(acc['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[acc['componentType']]).reshape(acc['count'],-1)
    parts=[]
    for obj in g['nodes']:
        mesh=g['meshes'][obj['mesh']]
        p=mesh['primitives'][0]
        att={k:a(i) for k,i in p['attributes'].items()}
        v=att['POSITION'][:,[0,2,1]]*[1,-1,1]
        parts.append((obj['name'],mesh['name'],g['materials'][p['material']]['name'],v,a(p['indices']).reshape(-1,3),att))
    return parts,g,buf
refs={name:read('refs/'+name+'.glb')[0] for name in assets}
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def material(img=None):
    m=bpy.data.materials.new('Flat')
    tree=m.node_tree
    nodes=tree.nodes
    nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    sh=nodes.new('ShaderNodeEmission')
    if img:
        col=nodes.new('ShaderNodeTexImage')
        col.image=img
    else:
        col=nodes.new('ShaderNodeAttribute')
        col.attribute_name='Painted'
    tree.links.new(col.outputs[0],sh.inputs[0])
    tree.links.new(sh.outputs[0],out.inputs[0])
    return m
def create(name,v,f,m):
    me=bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(),[],f.tolist())
    me.update()
    ob=bpy.data.objects.new(name,me)
    me.materials.append(m)
    return ob
def arrange(objs,center,x,y,scale,turn,tilt):
    for ob in objs:
        copy=ob.copy()
        bpy.context.scene.collection.objects.link(copy)
        copy.matrix_world=Matrix.Translation((x,y,0))@Matrix.Scale(scale,4)@Matrix.Rotation(math.radians(tilt-90),4,'X')@Matrix.Rotation(math.radians(-turn),4,'Z')@Matrix.Translation(-Vector(center))
def render(filename,w,h,bg=(.44,.57,.69),samples=3,alpha=False):
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=1
    scene.render.film_transparent=alpha
    scene.world=bpy.data.worlds.new('Paper')
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(*bg,1)
    c=bpy.data.cameras.new('Lens')
    c.type='ORTHO'
    c.ortho_scale=max(w,h)
    c.clip_end=9000
    ob=bpy.data.objects.new('Lens',c)
    ob.location=(0,0,3000)
    scene.collection.objects.link(ob)
    scene.camera=ob
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.render.filepath=str(root/filename)
    scene.render.image_settings.file_format='PNG'
    bpy.ops.render.render(write_still=True)
def reference():
    reset()
    m=material()
    for k,name in enumerate(assets):
        obs=[]
        for obj,mesh,mat,v,f,att in refs[name]:
            ob=create(obj,v,f,m)
            col=ob.data.color_attributes.new('Painted','FLOAT_COLOR','POINT')
            col.data.foreach_set('color',np.column_stack((att['COLOR_0'],np.ones(len(v)))).astype('f').ravel())
            print(name,mat,v.min(0),v.max(0),np.round(att['COLOR_0'].mean(0)**.45*255))
            ob.data.update()
            obs.append(ob)
        V=np.concatenate([p[3] for p in refs[name]])
        for j,(az,el) in enumerate([(0,0),(90,0),(180,0),(32,35),(-120,55)]):
            arrange(obs,(V.min(0)+V.max(0))*.5,300*(j-2),250*(3-k),208 if k<6 else 93,az,el)
    render('tmp/refs.png',1500,1750)
if 'refs' in args:
    reference()

def jpeg(atlas):
    path=str(root/'tmp'/'orchard.jpg')
    img=bpy.data.images.new('OrchardPaint',width=1024,height=1024,alpha=False,float_buffer=True)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.concatenate([atlas/255,np.ones((1024,1024,1))],axis=2).astype('f').ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    img.save_render(path,scene=sc)
    return bpy.data.images.load(path)
def place_model(m,mat,key):
    ob=create(key,m.v,m.faces,mat)
    tex=ob.data.uv_layers.new(name='UVMap')
    tex.data.foreach_set('uv',m.uv.astype('f').ravel())
    ob.data.update()
    return ob
def checks(models,mat,file='tmp/turn.png',zoom=1):
    for j,(k,m) in enumerate(models.items()):
        ob=place_model(m,mat,k)
        for i,(turn,el) in enumerate([(0,1),(90,1),(180,1),(-90,1),(33,33),(-135,48)]):
            arrange([ob],(m.v.min(0)+m.v.max(0))*.5,(i-2.5)*300,((len(models)-1)/2-j)*360,zoom*(94 if k=='cloud' else 260 if k=='tree5' else 302),turn,el)
    render(file,1800,360*len(models),samples=5)
def build(chosen):
    from forms import Model,orchard,atlas
    reset()
    models={}
    for i,k in enumerate(assets):
        if i not in chosen:continue
        m=Model()
        if i in [0,2]:orchard(m,i==2)
        else:
            import forms
            getattr(forms,k)(m)
        models[k]=m.fit(np.concatenate([p[3] for p in refs[k]]))
    return models,material(jpeg(atlas))
if 'test' in args:
    checks(*build([int(s) for s in args if s.isnumeric()]))
if 'audit' in args:
    from verify import audit
    for k,m in build(range(7))[0].items():audit(m,k)
def release():
    from package_mesh import serialize,inspect
    models,mat=build(range(7))
    jpg=Path('tmp/orchard.jpg').read_bytes()
    for k,m in models.items():serialize(k,m,refs[k],jpg)
    models=inspect(refs,read,jpg)
    return models,mat
if 'pack' in args:
    release()
if not args or 'all' in args:
    from proofs import sheet,distance
    if not args:reference()
    models,mat=release()
    checks(models,mat)
    sheet(models,mat,place_model,render,material)
    distance(models,mat,place_model)
if not args or 'reimport' in args:
    for name in assets:
        reset()
        bpy.ops.import_scene.gltf(filepath=str(root/'out'/(name+'.glb')))
        objs=sorted(bpy.context.scene.objects,key=lambda o:o.name)
        assert [o.name for o in objs]==[p[0] for p in refs[name]]
        for ob,source in zip(objs,refs[name]):
            assert ob.type=='MESH' and len(ob.data.uv_layers)==1 and not ob.data.color_attributes
            assert ob.data.name==source[1] and ob.data.materials[0].name==source[2]
            assert ob.matrix_world==Matrix.Identity(4)
            v=np.array([vert.co[:] for vert in ob.data.vertices])
            assert np.allclose(v.min(0),source[3].min(0),atol=1e-6)
            assert np.allclose(v.max(0),source[3].max(0),atol=1e-6)
            print(name,ob.name,ob.data.name,ob.data.materials[0].name,len(ob.data.polygons))
