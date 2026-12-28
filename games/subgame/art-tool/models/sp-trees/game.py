"""Small glTF 2 writer for Blender's final triangulated meshes.
Store the source JPEG verbatim rather than re-encoding it per export."""
import bpy, json,struct,math
import numpy as np
from pathlib import Path

budgets=dict(zip(['fir-tall','fir-round','fir-lights','fir-far','birch','berries','stump','rock'],[700,500,900,60,700,400,350,350]))
bounds=[(2.8,6),(1.8,2.6),(2.51,4.5),(2.8,6),(4.13,5),(1.3,1),(.8,.5),(1.6,1)]
def pad4(b,pad=b'\0'):
    return b+pad*((-len(b))%4)
def chunk(b,tag):
    return struct.pack('<I4s',len(b),tag)+b
def xyz(v):
    return v.x,v.z,-v.y
def save(obj,jpg,folder):
    buf=bytearray()
    doc=dict(asset=dict(generator='Honeydrift / Blender 5.1',version='2.0'),
        extensionsUsed=['KHR_materials_unlit'],scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(mesh=0,name=obj.name)],
        meshes=[dict(name=obj.name,primitives=[])],
        materials=[],images=[],textures=[dict(sampler=0,source=0)],
        samplers=[dict(wrapS=33071,wrapT=33071,magFilter=9729,minFilter=9987)],
        accessors=[],bufferViews=[])
    def write(data,target=None):
        d=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:d['target']=target
        doc['bufferViews'].append(d)
        buf.extend(pad4(data))
        return len(doc['bufferViews'])-1
    def attribute(values,kind):
        index=kind=='SCALAR'
        a=np.array(values,dtype='<u2' if index else '<f4')
        assert np.isfinite(a).all()
        view=write(a.tobytes(),34963 if index else 34962)
        code=dict(bufferView=view,type=kind,componentType=5123 if index else 5126,count=len(values))
        if kind=='VEC3':
            code.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        doc['accessors'].append(code)
        return len(doc['accessors'])-1
    mesh=obj.data
    for slot,material in enumerate(mesh.materials):
        doc['materials'].append(dict(name=material.name,
            pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),
            extensions=dict(KHR_materials_unlit={})))
        table={}
        pos,norm,uv,indices=[],[],[],[]
        for poly in mesh.polygons:
            if poly.material_index!=slot:continue
            assert len(poly.vertices)==3 and poly.area>1e-7
            for loop in poly.loop_indices:
                idx=mesh.loops[loop].vertex_index
                u,v=mesh.uv_layers.active.data[loop].uv
                key=(idx,u,v)
                if key not in table:
                    table[key]=len(pos)
                    vertex=mesh.vertices[idx]
                    pos.append(xyz(vertex.co))
                    norm.append(xyz(vertex.normal))
                    uv.append((u,1.-v))
                indices.append(table[key])
        attrs=dict(POSITION=attribute(pos,'VEC3'),NORMAL=attribute(norm,'VEC3'),TEXCOORD_0=attribute(uv,'VEC2'))
        doc['meshes'][0]['primitives'].append(dict(attributes=attrs,indices=attribute(indices,'SCALAR'),material=slot))
    doc['images'].append(dict(name='Taffy',bufferView=write(jpg),mimeType='image/jpeg'))
    doc['buffers']=[dict(byteLength=len(buf))]
    header=pad4(json.dumps(doc,separators=(',',':')).encode(),b' ')
    data=chunk(header,b'JSON')+chunk(buf,b'BIN\0')
    (folder/(obj.name+'.glb')).write_bytes(struct.pack('<4sII',b'glTF',2,len(data)+12)+data)

def check(path,expected,size):
    data=path.read_bytes()
    magic,version,length,sz=struct.unpack_from('<4sIII',data)
    assert magic==b'glTF' and version==2 and length==len(data)
    tree=json.loads(data[20:20+sz])
    def view(i):
        b=tree['bufferViews'][i]
        base=28+sz+b['byteOffset']
        return data[base:base+b['byteLength']]
    def array(i):
        a=tree['accessors'][i]
        return np.frombuffer(view(a['bufferView']),dtype='<u2' if a['componentType']==5123 else '<f4').reshape(a['count'],-1)
    assert len(tree['images'])==1 and view(tree['images'][0]['bufferView'])==expected
    assert len(tree['nodes'])==1 and len(tree['meshes'])==1
    total=0
    verts=[]
    for prim in tree['meshes'][0]['primitives']:
        attrs=prim['attributes']
        assert sorted(attrs)==['NORMAL','POSITION','TEXCOORD_0']
        p,n,t=[array(attrs[name]) for name in ('POSITION','NORMAL','TEXCOORD_0')]
        assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4)
        assert (t>0).all() and (t<1).all()
        verts.append(p)
        triangles=array(prim['indices']).reshape(-1,3)
        total+=len(triangles)
        a,b,c=t[triangles].transpose(1,0,2)
        d=b-a
        e=c-a
        areas=np.abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])
        assert min(areas)>1e-10,(path,'UVs',np.where(areas<1e-10))
    vv=np.vstack(verts)
    assert total<=budgets[path.stem]
    assert abs(vv[:,1].min()+.10)<1e-6
    width=float(np.ptp(vv[:,0]))
    height=float(vv[:,1].max())
    assert np.allclose((width,height),size,atol=1e-5)
    print(path.stem,total,'tri. bounds',vv.min(0),vv.max(0))
    return total

def reopen(folder):
    obs=[]
    for name in budgets:
        bpy.ops.import_scene.gltf(filepath=str(folder/(name+'.glb')))
        ob=bpy.context.selected_objects[0]
        assert len(ob.data.uv_layers)==1
        assert len(ob.data.polygons)<=budgets[name]
        obs.append(ob)
        for mat in ob.data.materials:
            assert any(node.type=='TEX_IMAGE' and node.image.size[0]==1024 for node in mat.node_tree.nodes)
    return obs
