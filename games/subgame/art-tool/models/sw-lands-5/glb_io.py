"""Binary glTF I/O for the unlit, single-mesh Dropfields props."""
import struct
import json
from pathlib import Path
import numpy as np

def read(path):
    data = Path(path).read_bytes()
    magic, version, size, n, kind = struct.unpack_from("<4sIII4s", data)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    doc = json.loads(data[20:20+n])
    chunk = memoryview(data)[28+n:]
    def view(i):
        v = doc['bufferViews'][i]
        start = v.get('byteOffset',0)
        return chunk[start:start+v['byteLength']]
    def get(i):
        a = doc['accessors'][i]
        dim = {'SCALAR':1,'VEC3':3,'VEC2':2}[a['type']]
        dt = {5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]
        return np.frombuffer(view(a['bufferView']), dt, a['count']*dim, a.get('byteOffset',0)).reshape(-1,dim)
    p = doc['meshes'][0]['primitives'][0]
    idx = get(p['indices']).reshape(-1,3)
    arrays = [get(p['attributes'][k])[idx].astype(float) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    jpg = bytes(view(doc['images'][0]['bufferView'])) if doc.get('images') else None
    return *arrays, jpg, doc

def write(path, name, material, pos, norm, tex, indices, jpeg):
    binary = bytearray()
    views, access = [], []
    def put(data, target=0):
        binary.extend(bytes(-len(binary)%4))
        v = dict(buffer=0,byteOffset=len(binary),byteLength=len(data))
        if target: v['target'] = target
        binary.extend(data)
        views.append(v)
        return len(views)-1
    for arr, kind in zip((pos,norm,tex,indices), ('VEC3','VEC3','VEC2','SCALAR')):
        index = kind=='SCALAR'
        arr = np.asarray(arr, dtype='<u2' if index else '<f4')
        view_id = put(arr.tobytes(), 34963 if index else 34962)
        a = dict(bufferView=view_id,componentType=5123 if index else 5126,count=len(arr),type=kind)
        if not access:
            a.update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        access.append(a)
    jpg_id = put(jpeg)
    mat = dict(name=material, extensions={'KHR_materials_unlit':{}},
               pbrMetallicRoughness=dict(metallicFactor=0.,baseColorTexture=dict(index=0)))
    prim = dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)
    doc = dict(asset=dict(version='2.0', generator='Dropfields / hand-cut distance meshes'),
               extensionsUsed=['KHR_materials_unlit'], scene=0,scenes=[dict(nodes=[0])],
               nodes=[dict(name=name,mesh=0)],meshes=[dict(name=name,primitives=[prim])],
               materials=[mat],textures=[dict(sampler=0,source=0)],
               samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],
               images=[dict(bufferView=jpg_id,mimeType='image/jpeg')],
               accessors=access,bufferViews=views,buffers=[dict(byteLength=len(binary))])
    js = json.dumps(doc,separators=(',',':')).encode()
    js += b' '*(-len(js)%4)
    binary.extend(bytes(-len(binary)%4))
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON')+
                     js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)

limits = {'heap':14, 'heap-b':18, 'heap-top':16, 'gable':44, 'mirror':34, 'wardrobe-shut':14}
