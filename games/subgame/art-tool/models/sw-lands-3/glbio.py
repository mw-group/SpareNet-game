import struct,json,hashlib
from pathlib import Path
import numpy as np

def unpack_glb(path):
    raw = Path(path).read_bytes()
    jslen, = struct.unpack_from('<I',raw,12)
    doc = json.loads(raw[20:20+jslen])
    data = memoryview(raw)[28+jslen:]
    def view(i):
        v = doc['bufferViews'][i]
        a = v.get('byteOffset',0)
        return data[a:a+v['byteLength']]
    def acc(i):
        a = doc['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']]).reshape(a['count'],-1)
    prim = doc['meshes'][0]['primitives'][0]
    pos,nor,uv = [acc(prim['attributes'][key]).astype(float) for key in ['POSITION','NORMAL','TEXCOORD_0']]
    def blender(v): return v[:,(0,2,1)]*[1,-1,1]
    return blender(pos),blender(nor),uv*1024,acc(prim['indices']).reshape(-1,3).astype(int),bytes(view(doc['images'][0]['bufferView'])),doc

if __name__=='__main__':
    import sys
    for path in sys.argv[1:]:
        p,n,t,f,img,j = unpack_glb(path)
        e = {}
        for i,face in enumerate(f):
            for a,b in zip(face,np.roll(face,-1)):
                e.setdefault(tuple(sorted((tuple(p[a]),tuple(p[b])))),[]).append(i)
        print(path,hashlib.sha256(img).hexdigest())
        print('Boundary')
        def coord(x):return ','.join('%g'%c for c in np.round(x,4))
        for edge,shared in e.items():
            if len(shared)!=2: print(' / '.join(map(coord,edge)),shared)
        print('Triangles')
        for i,face in enumerate(f):
            print(i, '  '.join(coord(p[a]) for a in face),'   ', ' '.join(coord(t[a].round(1)) for a in face))

def write_glb(path,mesh,source,twosided=False):
    """Encode the final Blender triangle loops directly to avoid re-saving the JPEG."""
    uv=mesh.uv_layers.active.data
    verts={}
    inds=[]
    def y_up(v):return (v[0],v[2],-v[1])
    for tri in mesh.loop_triangles:
        n=y_up(tri.normal)
        for loop,vertex in zip(tri.loops,tri.vertices):
            u,v=uv[loop].uv
            key=y_up(mesh.vertices[vertex].co)+n+(u,1-v)
            inds.append(verts.setdefault(key,len(verts)))
    values=np.array(list(verts),dtype='<f4')
    buf=bytearray()
    views=[]
    access=[]
    def put(raw,target=None):
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(raw)))
        if target: views[-1]['target']=target
        buf.extend(raw)
        buf.extend(b'\0'*(-len(buf)%4))
    for j,a in enumerate([values[:,:3],values[:,3:6],values[:,6:],np.array(inds,dtype='<u2')]):
        put(a.tobytes(),34962 if j<3 else 34963)
        access.append(dict(bufferView=j,componentType=5126 if j<3 else 5123,count=len(a),type=['VEC3','VEC3','VEC2','SCALAR'][j]))
        if j==0: access[0].update(min=a.min(0).tolist(),max=a.max(0).tolist())
    put(source.read_bytes())
    mat=dict(name='set',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))
    if twosided: mat['doubleSided']=True
    import bpy
    doc=dict(asset=dict(version='2.0',generator='Dropfields & Pillar / Blender '+bpy.app.version_string),
        scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],
        meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),indices=3,material=0)])],
        extensionsUsed=['KHR_materials_unlit'],materials=[mat],textures=[dict(source=0)],images=[dict(bufferView=4,mimeType='image/jpeg')],
        accessors=access,bufferViews=views,buffers=[dict(byteLength=len(buf))])
    j=json.dumps(doc,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    path.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(j)+len(buf))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    assert unpack_glb(path)[4]==source.read_bytes()
