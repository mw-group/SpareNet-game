"""Small deterministic GLB writer. The exact same JPEG is embedded twice."""
import numpy as np,struct,json
from pathlib import Path
def export(obj):
    data=obj.data
    vs=[];uv=[];normal=[];index={};faces=[]
    for p in data.polygons:
        for l in p.loop_indices:
            i=data.loops[l].vertex_index
            u,t=data.uv_layers[0].data[l].uv
            key=(i,u,t)
            if key not in index:
                index[key]=len(index)
                v=data.vertices[i]
                x,y,z=v.co; a,b,c=v.normal
                vs.append([x,z,-y]);normal.append([a,c,-b]);uv.append([u,1-t])
            faces.append(index[key])
    b=bytearray()
    def align():
        while len(b)%4:b.append(0)
    acc=[];views=[]
    for arr,typ,ct in [(vs,'VEC3',5126),(normal,'VEC3',5126),(uv,'VEC2',5126),(faces,'SCALAR',5123)]:
        align()
        arr=np.array(arr,dtype='<f4' if ct==5126 else '<u2')
        views.append(dict(buffer=0,byteOffset=len(b),byteLength=arr.nbytes,target=34962 if ct==5126 else 34963))
        acc.append(dict(bufferView=len(acc),componentType=ct,count=len(arr),type=typ))
        if len(acc)==1:acc[-1].update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
        b+=arr.tobytes()
    jpeg=Path('tmp/ink.jpg').read_bytes()
    align()
    views.append(dict(buffer=0,byteOffset=len(b),byteLength=len(jpeg)))
    b+=jpeg
    name=obj.name
    mat=dict(name='Washi_Gate',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))
    prim=dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),material=0,indices=3)
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Weighing Gate'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name=name,mesh=0)],
           meshes=[dict(name=name,primitives=[prim])],materials=[mat],extensionsUsed=['KHR_materials_unlit'],
           textures=[dict(source=0)],images=[dict(bufferView=4,mimeType='image/jpeg',name='Washi_Gate')],buffers=[dict(byteLength=len(b))],bufferViews=views,accessors=acc)
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    align()
    Path('out/'+name+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(b),len(js),b'JSON')+js+struct.pack('<I4s',len(b),b'BIN\0')+b)
