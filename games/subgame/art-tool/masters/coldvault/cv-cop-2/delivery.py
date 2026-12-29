import json,struct,os,bpy,bmesh,math
import numpy as np
from pathlib import Path
def load(path):
    b=Path(path).read_bytes()
    end=20+struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:end]),b[end+8:]
def read(g,b,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    return np.frombuffer(b,np.float32,count=v['byteLength']//4,offset=v.get('byteOffset',0))
def save(obj,far=False):
    # Serialize the evaluated Blender surface and keep original glTF joint space and curves losslessly.
    g,src=load('refs/cv-moves.glb')
    m=obj.data
    j=g['skins'][0]['joints']
    names=[g['nodes'][i]['name'] for i in j]
    bone=[names.index(gr.name) if gr.name in names else 0 for gr in obj.vertex_groups]
    m.calc_tangents()
    P=[];N=[];U=[];J=[];W=[];T=[];I=[[] for _ in m.materials];used={}
    layer=m.uv_layers.active.data
    maxima=max(v.co.z for v in m.vertices)
    factor=1.88/1.78
    g['nodes'][0]['scale']=[factor]*3
    yfix=1.78/maxima
    print('height',maxima,'yfix',yfix)
    for f in m.polygons:
        assert len(f.vertices)==3
        for i in f.loop_indices:
            v=m.vertices[m.loops[i].vertex_index]
            uv=layer[i].uv
            t=m.loops[i].tangent
            sign=m.loops[i].bitangent_sign
            key=(v.index,round(uv.x,6),round(uv.y,6),sign,f.material_index)
            if key not in used:
                used[key]=len(P)
                P.append(tuple(x*factor for x in (v.co.x,v.co.z*yfix,-v.co.y)))
                N.append((v.normal.x,v.normal.z,-v.normal.y))
                U.append((uv.x,1-uv.y))
                T.append((t.x,t.z,-t.y,-sign))
                pairs=sorted([(a.weight,bone[a.group]) for a in v.groups if a.weight>1e-7],reverse=True)[:4]
                assert pairs
                norm=sum(t for t,k in pairs)
                W.append([t/norm for t,k in pairs]+[0.]*(4-len(pairs)))
                J.append([k for t,k in pairs]+[0]*(4-len(pairs)))
            I[f.material_index].append(used[key])
    print('exporting',len(P),sum(map(len,I))//3,'uv extents',np.array(U).min(0),np.array(U).max(0),'joint influences',len(set(k for t in J for k in t)))
    buf=bytearray()
    access=[];views=[]
    def view(data,target=None):
        idx=len(views)
        item=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:item['target']=target
        views.append(item)
        buf.extend(data);buf.extend(bytes((-len(buf))%4))
        return idx
    def attr(data,cat='VEC3',dtype='f4',bounds=False,target=34962):
        a=np.array(data,dtype=dtype)
        item=dict(bufferView=view(a.tobytes(),target),type=cat,count=len(a),componentType={'u1':5121,'u2':5123,'f4':5126}[dtype])
        if bounds:item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        access.append(item)
        return len(access)-1
    inv=read(g,src,0).copy().reshape(-1,4,4)
    inv[:,:3]/=factor
    attr(inv,'MAT4',target=None)
    primitives=[]
    g['images']=[];g['textures']=[];g['materials']=[]
    g['samplers']=[dict(magFilter=9729,minFilter=9987)]
    for idx,triangles in enumerate(I):
        ids,ind=np.unique(triangles,return_inverse=True)
        def run(lst):return np.array(lst)[ids]
        attrs=dict(POSITION=attr(run(P),bounds=True),NORMAL=attr(run(N)),TANGENT=attr(run(T),'VEC4'),TEXCOORD_0=attr(run(U),'VEC2'),JOINTS_0=attr(run(J),'VEC4','u1'),WEIGHTS_0=attr(run(W),'VEC4'))
        primitives.append(dict(attributes=attrs,material=idx,indices=attr(ind,'SCALAR','u2',target=34963)))
        name=['Watch','head'][idx]
        for k in ['color','normal','orm']:
            path=Path('hd/%d-%s.jpg'%(2 if far else idx,k))
            g['textures'].append(dict(sampler=0,source=len(g['images'])))
            g['images'].append(dict(name=name+'-'+k,mimeType='image/jpeg',bufferView=view(path.read_bytes())))
        start=idx*3
        g['materials'].append(dict(name=name,
            pbrMetallicRoughness=dict(baseColorTexture=dict(index=start),metallicRoughnessTexture=dict(index=start+2)),
            normalTexture=dict(index=start+1),occlusionTexture=dict(index=start+2,strength=.65)))
    g['meshes']=[dict(name='body',primitives=primitives)]
    if far:del g['animations']
    else:
        kept={}
        for clip in g['animations']:
            for s in clip['samplers']:
                for k in ('input','output'):
                    n=s[k]
                    if n not in kept:
                        a=g['accessors'][n].copy()
                        v=g['bufferViews'][a['bufferView']];start=v.get('byteOffset',0)
                        a['bufferView']=view(src[start:start+v['byteLength']])
                        kept[n]=len(access);access.append(a)
                    s[k]=kept[n]
    g.update(accessors=access,bufferViews=views,buffers=[dict(byteLength=len(buf))],asset=dict(version='2.0',generator='Blender 5.1 | Breacher'))
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*((-len(header))%4)
    Path('out/cv-cop-2'+('-far' if far else '')+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
