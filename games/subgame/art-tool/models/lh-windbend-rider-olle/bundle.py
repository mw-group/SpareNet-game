"""Write Blender mesh data onto the original GLB's node tree.
Retain the sampled animation and bind matrix accessors exactly, including fractional key times.
"""
import json,struct,copy,os
from pathlib import Path
import numpy as np
ref='refs/rider-olle.glb'
dst='out/lh-windbend-rider-olle.glb'
def read(path):
    b=Path(path).read_bytes()
    assert b[:4]==b'glTF'
    n=struct.unpack_from('<I',b,12)[0]+20
    return json.loads(b[20:n]),b[n+8:]
def chunk(b,kind):
    b=bytes(b)+(b' ' if kind==b'JSON' else b'\0')*(-len(b)%4)
    return struct.pack('<I',len(b))+kind+b
def write(obs):
    src,raw=read(ref)
    data={k:copy.deepcopy(src[k]) for k in ['asset','scene','scenes','nodes','skins','animations']}
    data['asset']['generator']='Olle / Blender 5.1'
    data['meshes']=[]
    data['accessors']=[]
    data['bufferViews']=[]
    stream=bytearray()
    def view(buf):
        stream.extend(b'\0'*(-len(stream)%4))
        i=len(data['bufferViews'])
        data['bufferViews'].append(dict(buffer=0,byteOffset=len(stream),byteLength=len(buf)))
        stream.extend(buf)
        return i
    def acc(obj):
        data['accessors'].append(obj)
        return len(data['accessors'])-1
    keep={}
    def import_acc(i):
        if i not in keep:
            a=src['accessors'][i].copy()
            v=src['bufferViews'][a['bufferView']]
            o=v.get('byteOffset',0)
            a['bufferView']=view(raw[o:o+v['byteLength']])
            keep[i]=acc(a)
        return keep[i]
    skin=data['skins'][0]
    skin['inverseBindMatrices']=import_acc(skin['inverseBindMatrices'])
    for anim in data['animations']:
        for item in anim['samplers']:
            for k in ('input','output'):item[k]=import_acc(item[k])
    bone=[data['nodes'][i]['name'] for i in skin['joints']]
    def attr(arr,kind,ctype=5126,extent=False):
        x=np.array(arr,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[ctype])
        assert np.isfinite(x).all()
        a=dict(type=kind,count=len(x),bufferView=view(x.tobytes()),componentType=ctype)
        if extent:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
        return acc(a)
    data['materials']=[]
    for idx,ob in enumerate(obs):
        mesh=ob.data
        indices=[];verts={};p=[];n=[];uv=[];joints=[];weights=[]
        layer=mesh.uv_layers.active
        for poly in mesh.polygons:
            assert len(poly.vertices)==3
            for k in poly.loop_indices:
                vi=mesh.loops[k].vertex_index
                v=mesh.vertices[vi]
                s,t=layer.data[k].uv
                key=(vi,s,t)
                if key not in verts:
                    verts[key]=len(p)
                    x,y,z=v.co;p.append((x,z,-y))
                    x,y,z=v.normal;n.append((x,z,-y))
                    uv.append((s,1-t))
                    pairs=sorted([(g.weight,bone.index(ob.vertex_groups[g.group].name)) for g in v.groups if g.weight>0],reverse=True)
                    assert 0<len(pairs)<=4
                    pairs+=[(0,0)]*(4-len(pairs))
                    joints.append([j for w,j in pairs])
                    w=np.array([w for w,j in pairs]);weights.append(w/w.sum())
                indices.append(verts[key])
        assert np.min(np.linalg.norm(n,axis=1))>.99
        attrs=dict(POSITION=attr(p,'VEC3',extent=True),NORMAL=attr(n,'VEC3'),TEXCOORD_0=attr(uv,'VEC2'),JOINTS_0=attr(joints,'VEC4',5121),WEIGHTS_0=attr(weights,'VEC4'))
        data['meshes'].append(dict(name=ob.name,primitives=[dict(attributes=attrs,indices=attr(indices,'SCALAR',5123),material=idx)]))
        data['materials'].append(dict(name=ob.data.materials[0].name,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=.75)))
    data['images']=[dict(name='Olle',bufferView=view(Path('tmp/olle.jpg').read_bytes()),mimeType='image/jpeg')]
    data['textures']=[dict(source=0)]
    data['buffers']=[dict(byteLength=len(stream))]
    blob=chunk(json.dumps(data,separators=(',',':')).encode(),b'JSON')+chunk(stream,b'BIN\0')
    Path(dst).write_bytes(struct.pack('<4sII',b'glTF',2,len(blob)+12)+blob)
