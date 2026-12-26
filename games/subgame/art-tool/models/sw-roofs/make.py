"""node blender.mjs make.py
Then run python3 sheet.py to inspect the exported GLBs and rebuild the sheet.
"""
import bpy,sys,os,struct,json,hashlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
import roofs
from check import check
out=Path('out')
out.mkdir(exist_ok=True)
jpg=Path('refs/gate.jpg').read_bytes()
sha=hashlib.sha256(jpg).hexdigest()
assert sha=='0e32193997fe21b382f0e7b2c615ef5570dd50a695a4e665d09f26182616df03'
bpy.ops.wm.read_factory_settings(use_empty=True)
atlas=bpy.data.images.load(str(root/'refs/gate.jpg'))
assert tuple(atlas.size)==(1024,1024)
mat=bpy.data.materials.new('set')
if not mat.use_nodes:mat.use_nodes=True
nodes=mat.node_tree.nodes
tex=nodes.new('ShaderNodeTexImage')
tex.image=atlas
mat.node_tree.links.new(tex.outputs[0],nodes.get("Principled BSDF").inputs['Base Color'])
def model(c):
    # Build one welded Blender mesh, with UV and normal discontinuities
    # only on the face corners. No modifiers or object scale.
    verts={}; faces=[]; st=[]
    for tri,uv,_ in c.tris:
        faces.append([verts.setdefault(point,len(verts)) for point in tri])
        st.extend((u/1024,1-v/1024) for u,v in uv)
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(list(verts),[],faces)
    mesh.update()
    assert not mesh.validate()
    ob=bpy.data.objects.new("hard",mesh)
    bpy.context.collection.objects.link(ob)
    mesh.materials.append(mat)
    layer=mesh.uv_layers.new(name='UVMap')
    for loop,pair in zip(layer.data,st):loop.uv=pair
    mesh.update()
    mesh.calc_loop_triangles()
    return ob

def pack(ob,path):
    # Write Blender loop triangles directly to guarantee a byte-for-byte
    # embedded atlas even if the bundled glTF exporter changes codecs.
    mesh=ob.data
    data=bytearray()
    views=[]; acc=[]
    def view(raw,target=0):
        data.extend(b'\0'*(-len(data)%4))
        v={'buffer':0,'byteOffset':len(data),'byteLength':len(raw)}
        if target:v['target']=target
        views.append(v); data.extend(raw)
        return len(views)-1
    def field(arr,typ):
        indices=typ=='SCALAR'
        a=np.ascontiguousarray(arr,dtype='<u2' if indices else '<f4')
        obj={'bufferView':view(a.tobytes(),34963 if indices else 34962),'componentType':5123 if indices else 5126,
             'count':len(a),'type':typ}
        if not acc:obj.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        acc.append(obj)
        return len(acc)-1
    def xyz(v):return (v.x,v.z,-v.y)
    table={}; ids=[]
    for tri in mesh.loop_triangles:
        for j in tri.loops:
            uv=mesh.uv_layers.active.data[j].uv
            key=xyz(mesh.vertices[mesh.loops[j].vertex_index].co)+xyz(tri.normal)+(uv.x,1-uv.y)
            ids.append(table.setdefault(key,len(table)))
    a=np.array(list(table))
    assert np.isfinite(a).all() and a[:,6:].min()>=0 and a[:,6:].max()<=1
    attrs={k:field(a[:,i:j],t) for k,i,j,t in [('POSITION',0,3,'VEC3'),('NORMAL',3,6,'VEC3'),('TEXCOORD_0',6,8,'VEC2')]}
    prim={'attributes':attrs,'material':0,'indices':field(ids,'SCALAR'),'mode':4}
    gl={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Slate Works'},
        'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0,'name':'hard'}],
        'meshes':[{'name':'hard','primitives':[prim]}],
        'materials':[{'name':'set','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}}],
        'textures':[{'source':0,'sampler':0}],'samplers':[{'magFilter':9729,'minFilter':9987}],
        'images':[{'bufferView':view(jpg),'mimeType':'image/jpeg','name':'gate'}],
        'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(data)}]}
    meta=json.dumps(gl,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4);data.extend(b'\0'*(-len(data)%4))
    path.write_bytes(struct.pack('<4s4I',b'glTF',2,len(meta)+len(data)+28,len(meta),0x4e4f534a)+meta+
                     struct.pack('<I4s',len(data),b'BIN\0')+data)
for key in roofs.limits:
    for far in [False,True]:
        name='sw-roof-'+key+('-far' if far else '')
        c=roofs.design(key,far)
        check(name,c)
        ob=model(c)
        pack(ob,out/(name+'.glb'))
        mesh=ob.data
        bpy.data.objects.remove(ob,do_unlink=True)
        bpy.data.meshes.remove(mesh)
print('gate.jpg',sha,flush=True)
