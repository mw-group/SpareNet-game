"""Rebuild with node blender.mjs make.py then python3 make.py sheet
The first pass is Blender. The second pass is an independent software
render of the six binaries, without a connection to Blender's scene.
"""
import sys, os, struct, json, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
from craft import *
from glbread import read
OUT=ROOT/'out'
OUT.mkdir(exist_ok=True)
source=Path('refs/gate.jpg').read_bytes()
sha=hashlib.sha256(source).hexdigest()
def export(mesh,path):
    """Write the actual Blender loop data. Preserve JPEG payload verbatim."""
    def gl(v):return (v.x,v.z,-v.y)
    points={};idx=[]
    layer=mesh.uv_layers.active.data
    for face in mesh.polygons:
        assert len(face.loop_indices)==3
        for corner in face.loop_indices:
            t=layer[corner].uv
            v=gl(mesh.vertices[mesh.loops[corner].vertex_index].co)+gl(face.normal)+(t.x,1-t.y)
            idx.append(points.setdefault(v,len(points)))
    arrays=V(list(points),'<f4')
    blob=bytearray()
    views=[]; access=[]
    def add(data,target=None):
        offset=len(blob)
        blob.extend(data)
        v=dict(buffer=0,byteLength=len(data),byteOffset=offset)
        if target:v['target']=target
        views.append(v)
        blob.extend(b'\0'*(-len(blob)%4))
    for i,arr in enumerate([arrays[:,:3],arrays[:,3:6],arrays[:,6:],V(idx,'<u2')]):
        add(arr.tobytes(),34963 if i==3 else 34962)
        ac=dict(bufferView=i,count=len(arr),componentType=5123 if i==3 else 5126,type=['VEC3','VEC3','VEC2','SCALAR'][i])
        if i==0:ac.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        access.append(ac)
    add(source)
    data=dict(asset=dict(version="2.0",generator="Blender "+bpy.app.version_string+" / Gate roof workshop"),scene=0,
              scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],
              meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0,mode=4)])],
              materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))],
              textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987)],
              images=[dict(name="gate",bufferView=4,mimeType='image/jpeg')],accessors=access,
              bufferViews=views,buffers=[dict(byteLength=len(blob))])
    header=json.dumps(data,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(blob),len(header),b'JSON')+header+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)

def build():
    import bmesh
    bpy.ops.wm.read_factory_settings(use_empty=True)
    img=bpy.data.images.load(str(ROOT/'refs/gate.jpg'))
    mat=bpy.data.materials.new('set')
    mat.use_nodes=True
    nt=mat.node_tree
    atlas=nt.nodes.new('ShaderNodeTexImage');atlas.image=img
    nt.links.new(atlas.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    print('gate.jpg',sha,flush=True)
    for name,s in models().items():
        vert={}
        polys=[tuple(vert.setdefault(tuple(x),len(vert)) for x in tri) for tri,_,_ in s.tri]
        mesh=bpy.data.meshes.new('hard')
        mesh.from_pydata(list(vert),[],polys)
        mesh.update()
        mesh.materials.append(mat)
        layer=mesh.uv_layers.new(name='UVMap')
        for f,(_,uv,_) in zip(mesh.polygons,s.tri):
            for corner,t in zip(f.loop_indices,uv):
                layer.data[corner].uv=(t[0]/1024,1-t[1]/1024)
        assert not mesh.validate(verbose=True)
        bm=bmesh.new()
        bm.from_mesh(mesh)
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        assert all(v.is_manifold for v in bm.verts)
        assert bm.calc_volume(signed=True)>0
        bm.normal_update()
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        o=bpy.data.objects.new('hard',mesh)
        bpy.context.collection.objects.link(o)
        bpy.context.view_layer.update()
        path=OUT/(name+'.glb')
        export(o.data,path)
        p,n,uv,f,j,d=read(path)
        assert len(f)==len(polys) and j==source
        print(name,len(f),'triangles',len(mesh.vertices),'vertices',hashlib.sha256(j).hexdigest(),flush=True)
        bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.meshes.remove(mesh)
if __name__=='__main__':
    if sys.argv[-1]=='sheet':
        from plate import sheet
        sheet()
    else:
        import bpy
        build()
