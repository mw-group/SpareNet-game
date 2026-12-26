"""Run with node blender.mjs make.py. Work entirely inside this folder."""
import bpy, os, sys, struct, json, hashlib, time, shutil, subprocess
from pathlib import Path
start=time.monotonic()
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
# bake.jpg is also kept alongside the sources so builds can run on a render host without Node on its PATH.
inputs=[Path(x+'.png') for x in ('timber','earth','joinery','wear')]+[Path('atlas.mjs')]
if not all(Path(f).exists() and Path(f).stat().st_mtime>=max(p.stat().st_mtime for p in inputs) for f in ('bake.jpg','layout.json')):
    binary=shutil.which('node') or next(Path.home().glob('.nvm/versions/node/*/bin/node'))
    subprocess.run([str(binary),'atlas.mjs'],check=True)
import models
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.render.image_settings.file_format='JPEG'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=92
bake=bpy.data.images.load(str(ROOT/'bake.jpg'))
bake.save_render(str(ROOT/'atlas.jpg'),scene=scene)
jpeg=Path('atlas.jpg').read_bytes()
digest=hashlib.sha256(jpeg).hexdigest()
assert jpeg[:2]==b'\xff\xd8'
print('atlas.jpg',len(jpeg),digest)
image=bpy.data.images.load(str(ROOT/'atlas.jpg'))
assert tuple(image.size)==(1024,1024)
mat=bpy.data.materials.new('set');mat.use_nodes=True
nodes=mat.node_tree.nodes;nodes.clear()
out=nodes.new('ShaderNodeOutputMaterial');flat=nodes.new('ShaderNodeEmission')
pix=nodes.new('ShaderNodeTexImage');pix.image=image
mat.node_tree.links.new(pix.outputs[0],flat.inputs[0])
mat.node_tree.links.new(flat.outputs[0],out.inputs[0])
def to_blender(model):
    geo=bpy.data.meshes.new('hard')
    geo.from_pydata(model.v,[],[[item[0] for item in face] for face in model.tris])
    layer=geo.uv_layers.new(name='UVMap')
    for f,t in zip(geo.polygons,model.tris):
        for li,(vi,st) in zip(f.loop_indices,t):layer.data[li].uv=st
    geo.materials.append(mat)
    geo.update()
    assert not geo.validate(verbose=True)
    obj=bpy.data.objects.new('hard',geo)
    scene.collection.objects.link(obj)
    return obj
def gl(v):return (v.x,v.z,-v.y)
def export(obj,name):
    # Write the evaluated loops to one primitive. Split vertices only on UV or normal seams.
    mesh=obj.data
    lut={};idx=[];channels=[[],[],[]]
    for face in mesh.polygons:
        for li in face.loop_indices:
            vert=mesh.vertices[mesh.loops[li].vertex_index]
            uv=mesh.uv_layers.active.data[li].uv
            attrs=(gl(vert.co),gl(face.normal),(uv.x,1-uv.y))
            if attrs not in lut:
                lut[attrs]=len(lut)
                for i,values in enumerate(attrs):channels[i].append(values)
            idx.append(lut[attrs])
    b=bytearray();views=[];acc=[]
    def store(data,target=None):
        while len(b)%4:b.append(0)
        views.append(dict(buffer=0,byteOffset=len(b),byteLength=len(data)))
        if target:views[-1]['target']=target
        b.extend(data)
    for i,values in enumerate(channels):
        n=len(values[0])
        store(b''.join(struct.pack('<'+'f'*n,*v) for v in values),34962)
        acc.append(dict(bufferView=i,componentType=5126,count=len(values),type='VEC'+str(n)))
        if i==0:acc[0].update(min=list(map(min,zip(*values))),max=list(map(max,zip(*values))))
    store(struct.pack('<'+'H'*len(idx),*idx),34963)
    acc.append(dict(bufferView=3,componentType=5123,count=len(idx),type='SCALAR'))
    store(jpeg)
    data=dict(asset=dict(version='2.0',generator='Traces / Blender '+bpy.app.version_string),
      scenes=[dict(nodes=[0])],scene=0,nodes=[dict(name='hard',mesh=0)],
      meshes=[dict(name='hard',primitives=[dict(attributes={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},indices=3,material=0)])],
      materials=[dict(name='set',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
      textures=[dict(source=0)],images=[dict(bufferView=4,mimeType='image/jpeg')],extensionsUsed=['KHR_materials_unlit'],
      accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(b))])
    header=json.dumps(data,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    b+=bytes(-len(b)%4)
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(b),len(header),b'JSON')+header+struct.pack('<I4s',len(b),b'BIN\0')+b)
def read_back(name):
    data=Path('out/'+name+'.glb').read_bytes()
    magic,version,total,n=struct.unpack_from('<4sIII',data)
    assert magic==b'glTF' and version==2 and len(data)==total
    g=json.loads(data[20:20+n])
    def view(idx):
        v=g['bufferViews'][idx];offset=28+n+v.get('byteOffset',0)
        return data[offset:offset+v['byteLength']]
    pic=view(g['images'][0]['bufferView'])
    assert hashlib.sha256(pic).hexdigest()==digest and pic==jpeg
    prim=g['meshes'][0]['primitives'][0]
    def values(i):
        a=g['accessors'][i]
        f={'VEC3':'fff','VEC2':'ff','SCALAR':'H'}[a['type']]
        return list(struct.iter_unpack('<'+f,view(a['bufferView'])))
    attr=prim['attributes']
    pos=[(x,-z,y) for x,y,z in values(attr['POSITION'])]
    uv=[(s,1-t) for s,t in values(attr['TEXCOORD_0'])]
    for norm in values(attr['NORMAL']):assert abs(Vector(norm).length-1)<1e-4
    idx=[a[0] for a in values(prim['indices'])]
    faces=[]
    for i in range(0,len(idx),3):faces.append([(pos[j],uv[j]) for j in idx[i:i+3]])
    return faces,pic

assets=models.make_set()
for a in assets:
    obj=to_blender(a)
    export(obj,a.name)
    geo=obj.data
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(geo)
verified={}
for a in assets:
    faces,pic=read_back(a.name)
    assert len(faces)==len(a.tris)
    verified[a.name]=faces
Path('tmp/proof.jpg').write_bytes(pic)
import audit
rows,checked=audit.run()
assert checked==digest
audit.notes(rows,checked)
print('All 14 embedded JPEGs verified. Building proof from the decoded primitives.',flush=True)
import proof
proof.make(assets,verified,ROOT)
print('Completed in %.2fs'%(time.monotonic()-start),flush=True)
