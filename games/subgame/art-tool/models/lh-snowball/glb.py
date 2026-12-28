import struct, json, numpy as np
from pathlib import Path
def read(fn):
    buf=Path(fn).read_bytes()
    n=struct.unpack_from('<I',buf,12)[0]
    g=json.loads(buf[20:20+n])
    return g,buf[28+n:]
def access(g,bin,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    x=np.frombuffer(bin,dtype,offset=v.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]).reshape(a['count'],-1)
    return x if not a.get('normalized') else x/np.iinfo(dtype).max
def export(filename,objects,tex):
    # Retain the rig and the sampled glTF curves directly. This avoids the frame zero,
    # end frame, bone roll and quaternion drift of a second animation conversion.
    g,original=read('refs/rider.glb')
    olda=g['accessors']
    views=g['bufferViews']
    buf=bytearray()
    g['bufferViews']=[];g['accessors']=[]
    def append(block,target=None):
        while len(buf)%4:buf.append(0)
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(block))
        if target:view['target']=target
        g['bufferViews'].append(view)
        buf.extend(block)
        return len(g['bufferViews'])-1
    mapping={}
    def keep(i):
        if i not in mapping:
            a=olda[i].copy()
            v=views[a['bufferView']]
            start=v.get('byteOffset',0)
            a['bufferView']=append(original[start:start+v['byteLength']])
            mapping[i]=len(g['accessors'])
            g['accessors'].append(a)
        return mapping[i]
    skin=g['skins'][0]
    skin['inverseBindMatrices']=keep(skin['inverseBindMatrices'])
    joint={g['nodes'][j]['name']:i for i,j in enumerate(skin['joints'])}
    for act in g['animations']:
        for sam in act['samplers']:
            for k in ['input','output']:sam[k]=keep(sam[k])
    def put(a,t,dtype='<f4',bounds=False):
        x=np.array(a,dtype=dtype)
        ac=dict(bufferView=append(x.tobytes(),34963 if t=='SCALAR' else 34962),type=t,
                count=len(x),componentType={'<u2':5123,'u1':5121,'<f4':5126}[dtype])
        if bounds:
            ac.update(min=x.min(axis=0).tolist(),max=x.max(axis=0).tolist())
        g['accessors'].append(ac)
        return len(g['accessors'])-1
    for j,obj in enumerate(objects):
        assert g['meshes'][j]['name']==obj.name
        m=obj.data
        idx=[];lookup={};pos=[];normal=[];st=[];joints=[];weights=[]
        uv=m.uv_layers.active
        for l in m.loops:
            i=l.vertex_index
            u,v=uv.data[l.index].uv
            key=(i,u,v)
            if key not in lookup:
                lookup[key]=len(pos)
                p=m.vertices[i]
                x,y,z=p.co
                pos.append((x,z,-y))
                x,y,z=p.normal
                normal.append((x,z,-y))
                st.append((u,1-v))
                w=sorted([(gr.weight,joint[obj.vertex_groups[gr.group].name]) for gr in p.groups if gr.weight>0],reverse=True)
                assert 0<len(w)<=4
                den=sum(a for a,b in w)
                w.extend([(0,0)]*(4-len(w)))
                weights.append([a/den for a,b in w])
                joints.append([b for a,b in w])
            idx.append(lookup[key])
        attrs=dict(POSITION=put(pos,'VEC3',bounds=True),NORMAL=put(normal,'VEC3'),TEXCOORD_0=put(st,'VEC2'),
                   JOINTS_0=put(joints,'VEC4','u1'),WEIGHTS_0=put(weights,'VEC4'))
        g['meshes'][j]['primitives']=[dict(attributes=attrs,indices=put(idx,'SCALAR','<u2'),material=j)]
        mat=g['materials'][j]
        mat['doubleSided']=False
        mat['pbrMetallicRoughness']['baseColorTexture']=dict(index=0)
    g['images']=[dict(name='Alpine',bufferView=append(tex),mimeType='image/jpeg')]
    g['textures']=[dict(sampler=0,source=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=33071,wrapT=33071)]
    g['buffers']=[dict(byteLength=len(buf))]
    g['asset']['generator']='Blender 5.1 / Alpine colour bake'
    js=json.dumps(g,separators=(',',':')).encode('utf8')
    js+=b' '*(-len(js)%4)
    buf.extend(b'\0'*(-len(buf)%4))
    header=struct.pack('<4s4I',b'glTF',2,28+len(js)+len(buf),len(js),0x4e4f534a)
    Path(filename).write_bytes(header+js+struct.pack('<II',len(buf),0x004e4942)+buf)

def summary(path):
    g,b=read(path)
    skin=g['skins'][0]
    bones=[g['nodes'][i]['name'] for i in skin['joints']]
    meshes=[m['name'] for m in g['meshes']]
    materials=[m['name'] for m in g['materials']]
    lengths={}
    for act in g['animations']:
        times=np.concatenate([access(g,b,sam['input']) for sam in act['samplers']])
        lengths[act['name']]=(float(times.min()),float(times.max()))
    return bones,meshes,materials,lengths
def compare(filename):
    rf='refs/rider.glb'
    g,b=read(filename);r,old=read(rf)
    left,right=summary(rf),summary(filename)
    print('reference',left)
    print('new',right)
    assert left==right
    assert r['nodes']==g['nodes'] and r['skins'][0]['joints']==g['skins'][0]['joints']
    assert np.array_equal(access(r,old,r['skins'][0]['inverseBindMatrices']),access(g,b,g['skins'][0]['inverseBindMatrices']))
    for a,ar in zip(g['animations'],r['animations']):
        assert a['channels']==ar['channels']
        for sam,orig in zip(a['samplers'],ar['samplers']):
            assert sam.get('interpolation')==orig.get('interpolation')
            for k in ['input','output']:
                assert np.array_equal(access(g,b,sam[k]),access(r,old,orig[k]))
    def height(doc,blob):
        coords=np.concatenate([access(doc,blob,p['attributes']['POSITION']) for m in doc['meshes'] for p in m['primitives']])
        return np.ptp(coords[:,1])
    assert abs(height(g,b)-height(r,old))<1e-5
    n=0
    shells=[]
    for mesh in g['meshes']:
        part=mesh['primitives'][0]
        attrs={k:access(g,b,v) for k,v in part['attributes'].items()}
        ix=access(g,b,part['indices']).reshape(-1,3)
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=.0001)
        assert np.allclose(attrs['WEIGHTS_0'].sum(axis=1),1) and attrs['WEIGHTS_0'].shape[1]==4
        n+=len(ix)
        # Weld only the position copies produced by splitting UV seams.
        points,weld=np.unique(attrs['POSITION'],axis=0,return_inverse=True)
        tri=weld.reshape(-1)[ix]
        edges=np.concatenate([tri[:,[i,(i+1)%3]] for i in range(3)])
        assert len(set(map(tuple,edges)))==len(edges)
        assert set(map(tuple,edges))==set(map(tuple,edges[:,::-1]))
        par=np.arange(len(points))
        def root(i):
            while i!=par[i]:
                par[i]=par[par[i]];i=par[i]
            return i
        for i,j in edges:par[root(j)]=root(i)
        groups=np.array([root(i) for i in range(len(points))])
        shells.append(len(np.unique(groups)))
        for comp in np.unique(groups):
            a,c,d=points[tri[groups[tri[:,0]]==comp]].transpose(1,0,2)
            assert (a*np.cross(c,d)).sum()>0
        print(mesh['name'],len(ix),shells[-1],points.min(0),points.max(0))
    assert n<=4500
    return n,shells,right
