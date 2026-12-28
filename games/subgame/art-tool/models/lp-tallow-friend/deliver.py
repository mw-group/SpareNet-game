"""Use the imported Blender surfaces and original sampled channels in the same skin."""
import numpy as np, json, struct
from rigdata import read,accessor
def xyz(p):
    return (p[0],p[2],-p[1])
def write(path,objects):
    original=read(path('refs/friend.glb'));j,old=original
    bv=j['bufferViews'];ac=j['accessors']
    j['bufferViews']=[];j['accessors']=[]
    data=bytearray()
    def chunk(b,target=None):
        data.extend(b'\0'*(-len(data)%4))
        d=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
        if target:d['target']=target
        j['bufferViews'].append(d);data.extend(b)
        return len(j['bufferViews'])-1
    def acc(d,typ,num=5126,idx=34962,bounds=False):
        a=np.array(d,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[num])
        record=dict(componentType=num,type=typ,count=len(a),bufferView=chunk(a.tobytes(),idx))
        if bounds:record.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        j['accessors'].append(record)
        return len(j['accessors'])-1
    translation={}
    def keep(i):
        if i not in translation:
            a=ac[i].copy();v=bv[a['bufferView']]
            b=v.get('byteOffset',0)
            a['bufferView']=chunk(old[b:b+v['byteLength']])
            translation[i]=len(j['accessors'])
            j['accessors'].append(a)
        return translation[i]
    sk=j['skins'][0]
    sk['inverseBindMatrices']=keep(sk['inverseBindMatrices'])
    bones=[j['nodes'][n]['name'] for n in sk['joints']]
    for an in j['animations']:
        for samp in an['samplers']:
            for key in ['input','output']:samp[key]=keep(samp[key])
    for ix,ob in enumerate(objects):
        mesh=ob.data; uv=mesh.uv_layers.active
        verts={};pos=[];nrm=[];tex=[];w=[];joint=[];indices=[]
        for corner in mesh.loops:
            u,v=uv.data[corner.index].uv
            key=corner.vertex_index,u,v
            if key not in verts:
                verts[key]=len(pos)
                pt=mesh.vertices[key[0]]
                pos.append(xyz(pt.co));nrm.append(xyz(pt.normal));tex.append((u,1-v))
                g=sorted([(a.weight,bones.index(ob.vertex_groups[a.group].name)) for a in pt.groups],reverse=True)
                assert 0<len(g)<=4
                g.extend([(0,0)]*(4-len(g)))
                w.append([weight for weight,bn in g]);joint.append([bn for weight,bn in g])
            indices.append(verts[key])
        attrs=dict(POSITION=acc(pos,'VEC3',bounds=True),NORMAL=acc(nrm,'VEC3'),TEXCOORD_0=acc(tex,'VEC2'),JOINTS_0=acc(joint,'VEC4',5121),WEIGHTS_0=acc(w,'VEC4'))
        j['meshes'][ix]['primitives']=[dict(attributes=attrs,indices=acc(indices,'SCALAR',5123,34963),material=ix)]
    j['images']=[dict(name='Courier',mimeType='image/jpeg',bufferView=chunk(open(path('tmp/map.jpg'),'rb').read()))]
    j['textures']=[dict(source=0)]
    j['materials']=[dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=1.),doubleSided=True) for name in ('wax','eyes_shine')]
    j['asset']=dict(version='2.0',generator='Tallow | Blender 5.1')
    data.extend(b'\0'*(-len(data)%4))
    j['buffers']=[dict(byteLength=len(data))]
    header=json.dumps(j,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    with open(path('out/lp-tallow-friend.glb'),'wb') as file:
        file.write(struct.pack('<4sIII4s',b'glTF',2,len(header)+len(data)+28,len(header),b'JSON'))
        file.write(header+struct.pack('<I4s',len(data),b'BIN\0')+data)
