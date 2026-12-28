import struct,json,numpy as np
class GLB:
 def __init__(self,fn='refs/bibi.glb'):
    f=open(fn,'rb').read()
    k=20+struct.unpack_from('<I',f,12)[0]
    self.g=json.loads(f[20:k])
    self.data=f[k+8:]
 def read(self,a):
    ac=self.g['accessors'][a]; bv=self.g['bufferViews'][ac['bufferView']]
    dt=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[ac['componentType']])
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[ac['type']]
    return np.ndarray((ac['count'],n),dtype=dt,buffer=self.data,offset=ac.get('byteOffset',0)+bv.get('byteOffset',0),strides=(bv.get('byteStride',n*dt.itemsize),dt.itemsize))

def pack(body,path):
    # Keep the complete sampled rig as imported. Only replace mesh streams.
    source=GLB()
    g=source.g
    skin=g['skins'][0]
    names=[g['nodes'][i]['name'] for i in skin['joints']]
    mesh=body.data
    joint=[];weights=[]
    for v in mesh.vertices:
        w=[(grp.weight,names.index(body.vertex_groups[grp.group].name)) for grp in v.groups if grp.weight>1e-7]
        assert 0<len(w)<=4
        w=sorted(w,reverse=True)+[(0.,0)]*(4-len(w))
        total=sum(e[0] for e in w)
        joint.append([e[1] for e in w])
        weights.append([e[0]/total for e in w])
    data=bytearray()
    bv=[];ac=[]
    def append(raw,target=None):
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(raw)}
        if target:view['target']=target
        bv.append(view);data.extend(raw)
        data.extend(bytes((-len(data))%4))
        return len(bv)-1
    def arr(d,ty='f',bounds=False,index=False):
        t=np.asarray(d,dtype=ty)
        a={'bufferView':append(t.tobytes(),34963 if index else 34962),'componentType':{'f':5126,'B':5121,'H':5123}[ty],
           'count':len(t),'type':'SCALAR' if index else 'VEC%d'%t.shape[1]}
        if bounds:
            a.update(min=t.min(axis=0).tolist(),max=t.max(axis=0).tolist())
        ac.append(a)
        return len(ac)-1
    # The inverse binds and each sampler keep their exact float representation.
    for i,a in enumerate(g['accessors'][5:],5):
        assert i==a['bufferView']
        source_array=source.read(i)
        descriptor=dict(a,bufferView=append(source_array.tobytes()))
        if a['type']=='SCALAR':
            descriptor.update(min=source_array.min(axis=0).tolist(),max=source_array.max(axis=0).tolist())
        ac.append(descriptor)
    skin['inverseBindMatrices']-=5
    for act in g['animations']:
        for item in act['samplers']:
            for channel in ['input','output']:item[channel]-=5
    pool={};ix=[]
    for p in mesh.polygons:
        assert len(p.vertices)==3
        for j in p.loop_indices:
            x,y=mesh.uv_layers.active.data[j].uv
            v=mesh.loops[j].vertex_index
            ix.append(pool.setdefault((v,x,1-y),len(pool)))
    aa,bb,cc,dd,ee=[],[],[],[],[]
    for i,u,v in pool:
        t=mesh.vertices[i]; x,y,z=t.co; a,b,c=t.normal
        aa.append([x,z,-y]);bb.append([a,c,-b]);cc.append([u,v])
        dd.append(joint[i]);ee.append(weights[i])
    attr=dict(POSITION=arr(aa,bounds=True),NORMAL=arr(bb),TEXCOORD_0=arr(cc),JOINTS_0=arr(dd,'B'),WEIGHTS_0=arr(ee))
    g['meshes'][0]['primitives']=[dict(attributes=attr,indices=arr(ix,'H',index=True),material=0)]
    g['accessors']=ac; g['bufferViews']=bv
    g['images']=[{'name':'Bibi','mimeType':'image/jpeg','bufferView':append(open('tmp/paint.jpg','rb').read())}]
    g['textures']=[{'source':0,'sampler':0}];g['samplers']=[{'magFilter':9729,'minFilter':9987}]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    g['buffers']=[{'byteLength':len(data)}]
    g['asset']={'version':'2.0','generator':'Blender 5.1 / Bibi'}
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*((-len(js))%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
    print('Export',len(pool),'corners after seam splitting',len(ix)//3,'triangles')

def verify(path,checks):
    src=GLB();dst=GLB(path)
    def desc(g):
        return ([g['nodes'][i]['name'] for i in g['skins'][0]['joints']],[m['name'] for m in g['meshes']],[m['name'] for m in g['materials']])
    def motions(r):
        out={}
        for clip in r.g['animations']:
            times=np.vstack([r.read(s['input']) for s in clip['samplers']])
            out[clip['name']]=(float(times.min()),float(times.max()))
        return out
    a,b=src.g,dst.g
    assert a['nodes']==b['nodes'] and desc(a)==desc(b)
    assert np.array_equal(src.read(a['skins'][0]['inverseBindMatrices']),dst.read(b['skins'][0]['inverseBindMatrices']))
    sa,sb=motions(src),motions(dst)
    assert sa==sb and len(a['animations'])==len(b['animations'])
    for ref,new in zip(a['animations'],b['animations']):
        assert ref['channels']==new['channels'] and ref['name']==new['name']
        for r,t in zip(ref['samplers'],new['samplers']):
            for k in ['input','output']:assert np.array_equal(src.read(r[k]),dst.read(t[k]))
    pr=b['meshes'][0]['primitives'][0]
    pos=dst.read(pr['attributes']['POSITION'])
    weights=dst.read(pr['attributes']['WEIGHTS_0'])
    norm=dst.read(pr['attributes']['NORMAL'])
    tri=dst.read(pr['indices']).reshape(-1,3)
    uv=dst.read(pr['attributes']['TEXCOORD_0'])
    assert len(tri)<=5500
    assert np.allclose(np.linalg.norm(norm,axis=1),1,atol=1e-5)
    assert np.allclose(weights.sum(axis=1),1) and np.all(weights>=0)
    assert uv.min()>0 and uv.max()<1
    margin=chart_padding(uv,tri)
    assert margin>=8
    refp=src.read(a['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    assert pos[:,1].min()==refp[:,1].min()==0 and pos[:,1].max()==refp[:,1].max()
    # Count components after welding identical UV seam positions.
    xyz,remap=np.unique(pos,axis=0,return_inverse=True)
    tri3=remap[tri]
    comp=list(range(len(xyz))); edges={}
    def get(i):
        while comp[i]!=i:
            comp[i]=comp[comp[i]]
            i=comp[i]
        return i
    for u,v,w in tri3:
        for i,j in [(u,v),(v,w),(w,u)]:
            assert (i,j) not in edges
            edges[i,j]=1;comp[get(i)]=get(j)
    assert all((j,i) in edges for i,j in edges)
    shells=len({get(i) for i in range(len(comp))})
    assert shells==1
    print('Welded topology',len(xyz),len(edges)//2,len(tri),shells)
    U=uv[tri]*1024
    f=U[:,1]-U[:,0];g=U[:,2]-U[:,0]
    areas=(f[:,0]*g[:,1]-f[:,1]*g[:,0])*.5
    print('Texture coverage',abs(areas).sum()/1024**2,'min area',abs(areas).min(),'zero',tri3[abs(areas)<.0001][:12])
    def listing(t):return ', '.join('`'+v+'`' for v in t)
    descs='\n'.join('| '+lab+' | '+listing(r)+' | '+listing(t)+' |' for lab,r,t in zip(['Bones','Meshes','Materials'],desc(a),desc(b)))
    clips='\n'.join(f'| `{k}` | {sa[k][1]-sa[k][0]:.6f} | {sb[k][1]-sb[k][0]:.6f} | {sb[k][0]:.6f} – {sb[k][1]:.6f} |' for k in sa)
    body=f"""# Bibi

{len(tri):,} triangles · {shells} connected shell · {pos[:,1].max():.8f} m tall · one 1024 × 1024 base colour JPEG, quality 99. The UV islands cover {abs(areas).sum()/1024**2:.1%} of the image with a minimum gap of {margin:.1f} pixels. The mesh uses up to {np.count_nonzero(weights,axis=1).max()} weights per vertex.

## File comparison

Read back `refs/bibi.glb` and `out/lh-answerisle-bibi.glb`. All names, rest transforms, inverse bind matrices, channel targets, sample times and values match exactly.

| Item | Reference | Delivery |
| --- | --- | --- |
{descs}

Lengths use the first and last keyed times in each clip. The last column also gives the original time range for players that measure from zero.

| Action | Reference (s) | Delivery (s) | First to last key (s) |
| --- | ---: | ---: | ---: |
{clips}

{checks}

## Art note

The seven-bone rig leaves each arm straight through the elbow. The upper sleeves still narrow a little at the top of a wave. I would like more independent movement in the ends of the hair.
"""
    open('out/notes.md','w').write(body)

def chart_padding(uv,tri):
    # Each connected chart is checked against the actual boundary edges of the others.
    parent=list(range(len(uv)))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    es=set()
    for a,b,c in tri:
        for i,j in ((a,b),(b,c),(c,a)):
            parent[root(i)]=root(j)
            if (j,i) in es:es.remove((j,i))
            else:es.add((i,j))
    a,b=np.asarray(list(es)).T
    which=np.asarray([root(i) for i in a])
    A=uv[a]*1024.; B=uv[b]*1024.
    m=1024.
    for k in set(which):
        P=A[which==k]
        o=A[which!=k]
        d=B[which!=k]-o
        delta=P[:,None,:]-o
        t=np.clip(np.sum(delta*d,axis=-1)/np.sum(d*d,axis=-1),0,1)
        if np.linalg.norm(delta-t[...,None]*d,axis=-1).min()<8:
            idx=np.unravel_index(np.linalg.norm(delta-t[...,None]*d,axis=-1).argmin(),t.shape)
            print("tight",P[idx[0]],o[idx[1]],d[idx[1]])
        m=min(m,np.linalg.norm(delta-t[...,None]*d,axis=-1).min())
    print('UV charts',len(set(which)),'gap',m)
    return m
