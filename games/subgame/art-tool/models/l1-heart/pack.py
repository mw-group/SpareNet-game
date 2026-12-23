"""Pack evaluated Blender triangles with a byte-identical JPEG across the family."""
import json,struct,numpy as np
from pathlib import Path
def pack(name,meshes,jpg):
    blob=bytearray()
    views=[];acc=[];nodes=[];materials=[];output=[]
    def append(raw,target=None):
        index=len(views)
        info=dict(buffer=0,byteOffset=len(blob),byteLength=len(raw))
        if target:info['target']=target
        views.append(info)
        blob.extend(raw)
        blob.extend(b'\0'*(-len(blob)%4))
        return index
    def accessor(data,kind,extent=False):
        idx=kind=='SCALAR'
        a=np.array(data,dtype='<u2' if idx else '<f4')
        info=dict(bufferView=append(a.tobytes(),34963 if idx else 34962),componentType=5123 if idx else 5126,type=kind,count=len(a))
        if extent:
            info['min']=a.min(0).tolist();info['max']=a.max(0).tolist()
        acc.append(info)
        return len(acc)-1
    for j,m in enumerate(meshes):
        label='hard-light' if j else 'hard'
        pos=[];norm=[];uv=[];ind=[];idx={}
        m.calc_loop_triangles()
        coords=m.uv_layers.active.data
        for face in m.loop_triangles:
            for loop in face.loops:
                v=m.vertices[m.loops[loop].vertex_index]
                u,t=coords[loop].uv
                nx,ny,nz=v.normal if name.startswith('heart') else face.normal
                key=(v.index,u,t,nx,ny,nz)
                if key not in idx:
                    idx[key]=len(idx)
                    x,y,z=v.co
                    pos.append((x,z,-y));norm.append((nx,nz,-ny));uv.append((u,1-t))
                ind.append(idx[key])
        attr=dict(POSITION=accessor(pos,'VEC3',True),NORMAL=accessor(norm,'VEC3'),TEXCOORD_0=accessor(uv,'VEC2'))
        output.append(dict(name=label,primitives=[dict(attributes=attr,indices=accessor(ind,'SCALAR'),material=j)]))
        nodes.append(dict(mesh=j,name=label))
        materials.append(dict(name='lit_shine' if j else 'set',doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=1.)))
    im=append(Path(jpg).read_bytes())
    doc=dict(asset=dict(version='2.0',generator='Blender 5.1 | Bramble post'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],
             nodes=nodes,meshes=output,materials=materials,textures=[dict(source=0)],images=[dict(name='set',bufferView=im,mimeType='image/jpeg')],
             accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(blob))])
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    glb=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\0')+blob
    Path('out/'+name+'.glb').write_bytes(glb)
