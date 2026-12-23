"""Export only the Blender meshes, with a byte-exact copy of the shared compressed colour map."""
import struct,json
import numpy as np
from pathlib import Path
def export(m):
    mesh=m.mesh
    mat='set'
    data=bytearray();views=[];acc=[]
    def buf(b,how=None):
        while len(data)%4:data.append(0)
        views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
        if how:views[-1]['target']=how
        data.extend(b)
        return len(views)-1
    def attr(values,kind):
        ix=kind=='SCALAR'
        a=np.array(values,dtype='<u2' if ix else '<f4')
        n=buf(a.tobytes(),34963 if ix else 34962)
        acc.append(dict(bufferView=n,componentType=5123 if ix else 5126,count=len(values),type=kind))
        if len(acc)==1:acc[0].update(min=a.min(0).tolist(),max=a.max(0).tolist())
        return len(acc)-1
    def yup(p):return (p.x,p.z,-p.y)
    pos=[];normal=[];st=[];ids=[];lut={}
    for f in mesh.polygons:
        for l in f.loop_indices:
            v=mesh.vertices[mesh.loops[l].vertex_index]
            u,w=mesh.uv_layers.active.data[l].uv
            key=v.index,u,w
            if key not in lut:
                lut[key]=len(pos)
                pos.append(yup(v.co));normal.append(yup(v.normal));st.append((u,1-w))
            ids.append(lut[key])
    prim=dict(attributes=dict(POSITION=attr(pos,'VEC3'),NORMAL=attr(normal,'VEC3'),TEXCOORD_0=attr(st,'VEC2')),indices=attr(ids,'SCALAR'),material=0,mode=4)
    im=buf(Path('tmp/set.jpg').read_bytes())
    while len(data)%4:data.append(0)
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Drowned Coast'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[prim])],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(data))],
           materials=[dict(name=mat,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions={'KHR_materials_unlit':{}})],extensionsUsed=['KHR_materials_unlit'],
           textures=[dict(source=0,sampler=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)],images=[dict(name='set',bufferView=im,mimeType='image/jpeg')])
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4)
    out=struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(data),len(j),b'JSON')+j+struct.pack('<I4s',len(data),b'BIN\x00')+data
    Path('out',m.name+'.glb').write_bytes(out)
def notes(items):
    rows=['# The Drowned Coast','','One shared 1024 × 1024 JPEG in every GLB. The sheet uses an unlit 512 × 512 copy. Counts are connected mesh shells after welding the UV seams.','','| Asset | Triangles | Loose shells |','|---|---:|---:|']
    for m in items:
        rows.append(f'| {m.name} | {len(m.F)} | {m.components} |')
    rows+=['','The near rocks and walls are open below grade. The far meshes are closed. The tall end has a filled arch to keep the solid wall footprint.','',
    'The cockle and turret still look angular up close. At the simulated 60 m switch the grass disappears and the stack shoulders change shape, especially from above.']
    Path('out/notes.md').write_text('\n'.join(rows)+'\n')
