"""Replace the render geometry only. Keep the original armature, inverse binds
and the exact sampled glTF action channels without any rate conversion."""
import json,struct,numpy as np,os
def read(path):
    b=open(path,'rb').read()
    assert b[:4]==b'glTF' and len(b)==struct.unpack_from('<I',b,8)[0]
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),b[28+n:]
def array(g,buf,key):
    a=g['accessors'][key]
    v=g['bufferViews'][a['bufferView']]
    dtype={5121:'B',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    step=v.get('byteStride',np.dtype(dtype).itemsize*size)
    return np.ndarray((a['count'],size),dtype,buf,v.get('byteOffset',0)+a.get('byteOffset',0),strides=(step,np.dtype(dtype).itemsize))
def export(objects,ref,dest):
    src,buffer=read(ref)
    g={k:src[k] for k in ('nodes','skins','animations','scenes','scene') if k in src}
    jointnames=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
    g.update(asset={'version':'2.0','generator':'Blender 5.1 / Haru'},accessors=[],bufferViews=[],meshes=[],materials=[],textures=[{'source':0}])
    b=bytearray()
    def view(data,target=None):
        b.extend(b'\0'*(-len(b)%4))
        v=dict(buffer=0,byteLength=len(data),byteOffset=len(b))
        if target:v['target']=target
        b.extend(data);g['bufferViews'].append(v)
        return len(g['bufferViews'])-1
    def acc(data,dtype,kind,target=None,ranges=False):
        a=np.array(data,dtype={5121:'B',5123:'<u2',5126:'<f4'}[dtype])
        x=dict(bufferView=view(a.tobytes(),target),componentType=dtype,type=kind,count=len(a))
        if ranges:x.update(min=a.min(axis=0).reshape(-1).tolist(),max=a.max(axis=0).reshape(-1).tolist())
        g['accessors'].append(x)
        return len(g['accessors'])-1
    for i,o in enumerate(objects):
        attrs={};m=o.data
        arrays=[[],[],[],[],[]]
        indices=[];mapping={}
        for loop in m.loops:
            v=m.vertices[loop.vertex_index]
            uv=m.uv_layers.active.data[loop.index].uv
            key=(v.index,*uv)
            if key not in mapping:
                mapping[key]=len(mapping)
                weights=sorted(((g.weight,jointnames.index(o.vertex_groups[g.group].name)) for g in v.groups),reverse=True)
                assert 1<=len(weights)<=4 and abs(sum(a for a,j in weights)-1)<.00002
                weights+=[(0.,0)]*(4-len(weights))
                x,y,z=v.co
                u,t=uv
                a,c,d=v.normal
                assert v.normal.length>.98
                for lst,xs in zip(arrays,[(x,z,-y),(a,d,-c),(u,1-t),[j for a,j in weights],[a for a,j in weights]]):
                    lst.append(xs)
            indices.append(mapping[key])
        for name,vals,dt,shape in zip(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'],arrays,[5126,5126,5126,5121,5126],['VEC3','VEC3','VEC2','VEC4','VEC4']):
            attrs[name]=acc(vals,dt,shape,34962,name=='POSITION')
        g['meshes'].append(dict(name=o.name,primitives=[dict(attributes=attrs,indices=acc(indices,5123,'SCALAR',34963),material=i)]))
        g['materials'].append(dict(name=o.data.materials[0].name,pbrMetallicRoughness={'baseColorTexture':{'index':0},'metallicFactor':0.,'roughnessFactor':1.},extensions={'KHR_materials_unlit':{}}))
    g['extensionsUsed']=['KHR_materials_unlit']
    g['images']=[dict(name='Windbend',bufferView=view(open('tmp/livery.jpg','rb').read()),mimeType='image/jpeg')]
    remap={}
    def preserve(i):
        if i not in remap:
            a=src['accessors'][i]
            remap[i]=acc(array(src,buffer,i),a['componentType'],a['type'],ranges=a['type']=='SCALAR')
        return remap[i]
    for skin in g['skins']:
        skin['inverseBindMatrices']=preserve(skin['inverseBindMatrices'])
    for action in g['animations']:
        for samp in action['samplers']:
            for k in ('input','output'):samp[k]=preserve(samp[k])
    g['buffers']=[dict(byteLength=len(b))]
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);b.extend(b'\0'*(-len(b)%4))
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(b),len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\x00')+b)
def verify(ref,dest,shells):
    a,b=read(ref);g,d=read(dest)
    assert a['nodes']==g['nodes']
    assert a['skins'][0]['joints']==g['skins'][0]['joints']
    def equal(i,j):assert np.array_equal(array(a,b,i),array(g,d,j))
    equal(a['skins'][0]['inverseBindMatrices'],g['skins'][0]['inverseBindMatrices'])
    bones=[g['nodes'][j]['name'] for j in g['skins'][0]['joints']]
    mesh=[x['name'] for x in g['meshes']]
    assert mesh==[x['name'] for x in a['meshes']]
    assert len(g['animations'])==len(a['animations'])
    lines=[]
    for orig,final in zip(a['animations'],g['animations']):
        assert orig['name']==final['name'] and orig['channels']==final['channels']
        def timing(gl,blob,ac):
            ts=[array(gl,blob,s['input']) for s in ac['samplers']]
            return float(min(t.min() for t in ts)),float(max(t.max() for t in ts))
        t0,t1=timing(a,b,orig)
        u0,u1=timing(g,d,final)
        for i,j in zip(orig['samplers'],final['samplers']):
            equal(i['input'],j['input']);equal(i['output'],j['output'])
            assert i.get('interpolation','LINEAR')==j.get('interpolation','LINEAR')
        lines.append(f"| {orig['name']} | {t0:.6f}–{t1:.6f} | {u0:.6f}–{u1:.6f} | {u1-u0:.6f} |")
    cnt=sum(g['accessors'][m['primitives'][0]['indices']]['count']//3 for m in g['meshes'])
    assert cnt<=4000
    assert g['accessors'][0]['max'][1]==a['accessors'][0]['max'][1]
    for k in ('min','max'):
        assert np.allclose(a['accessors'][0][k],g['accessors'][0][k],atol=.000001)
    assert len(g['images'])==len(g['textures'])==1
    assert g['images'][0]['mimeType']=='image/jpeg'
    t=g['bufferViews'][g['images'][0]['bufferView']]
    assert d[t['byteOffset']:t['byteOffset']+2]==b'\xff\xd8'
    edges={};parent={}
    def find(x):
        if x not in parent:parent[x]=x
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    for i,m in enumerate(g['meshes']):
        p=m['primitives'][0]
        assert g['materials'][p['material']]['name']==a['materials'][a['meshes'][i]['primitives'][0]['material']]['name']
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        pos,n,uv,j,w=[array(g,d,p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
        assert np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-5)
        assert uv.min()>=0 and uv.max()<=1
        assert j.max()<len(bones) and w.shape[1]==4 and w.min()>=0 and np.allclose(w.sum(1),1.)
        for face in array(g,d,p['indices']).reshape(-1,3):
            for f in range(3):
                u,v=tuple(pos[face[f-1]]),tuple(pos[face[f]])
                assert np.linalg.norm(np.subtract(u,v))>=.008
                assert (u,v) not in edges
                edges[u,v]=i
                parent[find(u)]=find(v)
    assert all((v,u) in edges for u,v in edges)
    assert len(set(find(v) for v in parent))==len(shells)
    print("Closed welded shells",len(shells),"extents",g['accessors'][0]['min'],g['accessors'][0]['max'])
    return cnt,bones,mesh,lines
