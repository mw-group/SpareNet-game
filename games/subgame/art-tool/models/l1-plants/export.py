"""One primitive per Blender mesh, without re-encoding the shared JPEG."""
import json,struct
import numpy as np
from pathlib import Path
base=Path(__file__).resolve().parent

def write(ob,name):
    mesh=ob.data
    lookup={}
    pos=[];norm=[];uv=[];indices=[]
    for loop in mesh.loops:
        i=loop.vertex_index
        tex=tuple(mesh.uv_layers.active.data[loop.index].uv)
        key=i,tex
        if key not in lookup:
            lookup[key]=len(pos)
            vert=mesh.vertices[i]
            x,y,z=vert.co
            pos.append((x,z,-y))
            x,y,z=vert.normal
            norm.append((x,z,-y))
            uv.append((tex[0],1-tex[1]))
        indices.append(lookup[key])
    assert min(np.linalg.norm(norm,axis=1))>.999
    mat={'name':'set','doubleSided':True,'pbrMetallicRoughness':{
        'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1},
        'extensions':{'KHR_materials_unlit':{}}}
    payload=bytearray()
    views=[]
    access=[]
    def add(data,target=None):
        info=dict(buffer=0,byteOffset=len(payload),byteLength=len(data))
        if target:info['target']=target
        views.append(info)
        payload.extend(data)
        payload.extend(bytes(-len(payload)%4))
        return len(views)-1
    for data,fmt in [(pos,'VEC3'),(norm,'VEC3'),(uv,'VEC2'),(indices,'SCALAR')]:
        idx=fmt=='SCALAR'
        arr=np.array(data,dtype='<u2' if idx else '<f4')
        view=add(arr.tobytes(),34963 if idx else 34962)
        entry=dict(type=fmt,count=len(arr),bufferView=view,componentType=5123 if idx else 5126)
        if view==0:
            entry.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
        access.append(entry)
    jpeg=add((base/'tmp/atlas.jpg').read_bytes())
    prim=dict(attributes={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},indices=3,material=0)
    model=dict(asset=dict(version='2.0',generator='Blender 5.1 / Valley flora'),scene=0,
        scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
        extensionsUsed=['KHR_materials_unlit'],
        meshes=[dict(name='hard',primitives=[prim])],materials=[mat],
        textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987)],
        images=[dict(name='Valley',mimeType='image/jpeg',bufferView=jpeg)],
        accessors=access,bufferViews=views,buffers=[dict(byteLength=len(payload))])
    desc=json.dumps(model,separators=(',',':')).encode()
    desc+=b' '*(-len(desc)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(desc)+len(payload),len(desc),b'JSON')
    glb+=desc+struct.pack('<I4s',len(payload),b'BIN\0')+payload
    (base/'out'/(name+'.glb')).write_bytes(glb)
