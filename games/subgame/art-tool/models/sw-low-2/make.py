"""Rebuild with node blender.mjs make.py. Run python3 sheet.py for delivery renders."""
import sys, os, json, struct, time, hashlib
from pathlib import Path
import bpy
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import sculpt,layout
t0=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
jpg=Path("refs/low.jpg").read_bytes()
expected=hashlib.sha256(jpg).hexdigest()
img=bpy.data.images.load(str(root/'refs/low.jpg'))
mat=bpy.data.materials.new('set')
mat.use_nodes=True
tree=mat.node_tree
tree.nodes.clear()
out=tree.nodes.new('ShaderNodeOutputMaterial')
emit=tree.nodes.new('ShaderNodeEmission')
tex=tree.nodes.new('ShaderNodeTexImage')
tex.image=img
tree.links.new(tex.outputs['Color'],emit.inputs['Color'])
tree.links.new(emit.outputs[0],out.inputs['Surface'])
def build(s):
    me=bpy.data.meshes.new('hard')
    me.from_pydata(s.v,[],[[i for i,uv in f] for f in s.faces])
    uvmap=me.uv_layers.new(name="UVMap")
    for l,(u,v) in zip(uvmap.data,[uv for f in s.faces for i,uv in f]):
        l.uv=(u/1024,1-v/1024)
    if hasattr(s,'soft'):
        for i in s.soft:me.polygons[i].use_smooth=True
    me.materials.append(mat)
    assert not me.validate(verbose=True)
    me.update()
    ob=bpy.data.objects.new('hard',me)
    bpy.context.collection.objects.link(ob)
    return ob

def pad(b,c=b'\0'):return b+c*((-len(b))%4)
def write(s,ob):
    # Serialize the evaluated Blender buffers directly. Avoid image transcoding,
    # transforms, or extras that vary with versions of the glTF add-on.
    data=bytearray()
    views=[]; access=[]
    def view(blob,target=None):
        d=dict(buffer=0,byteOffset=len(data),byteLength=len(blob))
        if target:d['target']=target
        views.append(d)
        data.extend(pad(blob))
        return len(views)-1
    def acc(buf,kind):
        ix=kind=='SCALAR'
        a=np.asarray(buf,dtype='<u2' if ix else '<f4')
        d=dict(bufferView=view(a.tobytes(),34963 if ix else 34962),componentType=5123 if ix else 5126,count=len(a),type=kind)
        if not access:d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        access.append(d)
        return len(access)-1
    def y_up(v):return (v.x,v.z,-v.y)
    me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    keys={}; p=[]; n=[]; uv=[]; ids=[]
    for loop in me.loops:
        pt=y_up(me.vertices[loop.vertex_index].co)
        normal=y_up(me.corner_normals[loop.index].vector)
        u,v=me.uv_layers.active.data[loop.index].uv
        key=pt,normal,(u,1-v)
        if key not in keys:
            keys[key]=len(p)
            p.append(pt);n.append(normal);uv.append((u,1-v))
        ids.append(keys[key])
    attrs=dict(POSITION=acc(p,'VEC3'),NORMAL=acc(n,'VEC3'),TEXCOORD_0=acc(uv,'VEC2'))
    prim=dict(attributes=attrs,indices=acc(ids,'SCALAR'),material=0)
    picture=dict(mimeType='image/jpeg',bufferView=view(jpg))
    material=dict(name=mat.name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0),extensions={'KHR_materials_unlit':{}})
    g=dict(asset=dict(version="2.0",generator="Low Pan | Blender "+bpy.app.version_string),
           extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0])],
           nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[prim])],
           accessors=access,buffers=[dict(byteLength=len(data))],bufferViews=views,
           materials=[material],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
           textures=[dict(source=0,sampler=0)],images=[picture])
    j=pad(json.dumps(g,separators=(',',':')).encode(),b' ')
    file=Path('out')/(s.name+'.glb')
    file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\0')+data)
    print(s.name,len(ids)//3,"triangles,",s.shells,"shells")
for func in sculpt.kit:
    if func!=sculpt.firstcasts and ('--casts' in sys.argv or
        ('--all' not in sys.argv and all(Path('out/sw-'+func.__name__+suffix+'.glb').exists()
                                        for suffix in ('','-far')))):continue
    for far in (False,True):
        if far and "--near" in sys.argv:continue
        s=layout.fit(func(far).finish())
        if func==sculpt.firstcasts:
            import patina
            patina.match(s,img)
        ob=build(s)
        write(s,ob)
        me=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(me)
print("Source SHA256",expected)
print("Build seconds", round(time.monotonic()-t0,2))

def validate_imports():
    """Round-trip through Blender's stock importer, then make an emission proof."""
    from mathutils import Vector
    bpy.ops.wm.read_factory_settings(use_empty=True)
    focus=[]
    for name in sorted(Path("out").glob('sw-*.glb')):
        bpy.ops.object.select_all(action='DESELECT')
        assert 'FINISHED' in bpy.ops.import_scene.gltf(filepath=str(name.resolve()))
        ob,=bpy.context.selected_objects
        assert ob.type=='MESH' and len(ob.data.uv_layers)==1
        assert len(ob.material_slots)==1 and ob.data.name.split('.')[0]=='hard'
        assert ob.material_slots[0].name.split('.')[0]=='set'
        assert ob.data.polygons and not ob.data.validate()
        if name.stem=="sw-firstcasts":
            focus.append((name.stem,ob))
        else:ob.hide_render=True
        print("Read back",name.stem,len(ob.data.polygons),tuple(round(x,3) for x in ob.dimensions))
    sc=bpy.context.scene
    sc.world=bpy.data.worlds.new('Studio')
    sc.world.color=(.78,.73,.65)
    camera=bpy.data.cameras.new('Proof camera')
    co=bpy.data.objects.new('Proof camera',camera)
    sc.collection.objects.link(co)
    sc.camera=co
    camera.type='ORTHO'
    camera.ortho_scale=3.6
    co.location=(4,-9,5.77)
    co.rotation_euler=(-co.location).to_track_quat('-Z','Y').to_euler()
    for _,ob in focus:
        ob.location=co.rotation_euler.to_matrix()@Vector((0,-.18,0))
    sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=1050
    sc.render.resolution_y=665
    sc.render.resolution_percentage=100
    sc.render.threads_mode='FIXED'
    sc.render.threads=4
    sc.view_settings.view_transform='Standard'
    sc.render.filepath=str(root/'tmp/imported.png')
    bpy.ops.render.render(write_still=True)

if '--proof' in sys.argv:
    validate_imports()
    print("Including proof",round(time.monotonic()-t0,2),"seconds")
