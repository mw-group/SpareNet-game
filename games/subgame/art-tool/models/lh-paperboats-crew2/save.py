# Write the evaluated Blender triangles while retaining the source glTF node
# frames, animation sample buffers and inverse bind matrices byte for byte.
path='out/lh-paperboats-crew2.glb'
def packglb():
    dest=copy.deepcopy(ref)
    dest['asset']={'version':'2.0','generator':'Blender 5.1 / Paperboats'}
    blob=bytearray()
    dest['bufferViews']=[]
    dest['accessors']=[]
    def view(raw):
        blob.extend(b'\x00'*(-len(blob)%4))
        v=len(dest['bufferViews'])
        dest['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(raw)))
        blob.extend(raw)
        return v
    def add(data,dtype='f',kind=None,bounds=False):
        ar=np.array(data,dtype=dtype)
        if kind is None:kind='VEC'+str(ar.shape[1])
        a=dict(bufferView=view(ar.tobytes()),componentType={'f':5126,'H':5123,'B':5121}[dtype],count=len(ar),type=kind)
        if bounds:a.update(min=ar.min(axis=0).tolist(),max=ar.max(axis=0).tolist())
        dest['accessors'].append(a)
        return len(dest['accessors'])-1
    # UV seams only split the indexed vertices in the final stream.
    idx={};ids=[];uv=[];elements=[]
    for verts,loops in zip(tri,triloop):
        for i,k in zip(verts,loops):
            u,v=mesh.uv_layers.active.data[k].uv
            key=(i,u,v)
            if key not in idx:
                idx[key]=len(idx)
                ids.append(i);uv.append([u,1-v])
            elements.append(idx[key])
    def swizzle(x):
        return np.array(x)[ids][:,[0,2,1]]*[1.,1.,-1.]
    pos=swizzle([v.co[:] for v in mesh.vertices])
    norm=swizzle([v.normal[:] for v in mesh.vertices])
    joints=np.argsort(-W[ids],axis=1)[:,:4]
    w=np.take_along_axis(W[ids],joints,axis=1)
    joints[w==0]=0
    attrs=dict(POSITION=add(pos,bounds=True),NORMAL=add(norm),JOINTS_0=add(joints,'B'),WEIGHTS_0=add(w))
    elementid=add(elements,'H','SCALAR')
    for i in range(5,len(ref['accessors'])):
        a=ref['accessors'][i]
        ar=acc(i)
        assert add(ar,kind=a['type'],bounds=a['type']=='SCALAR')==i
    attrs['TEXCOORD_0']=add(uv)
    dest['meshes']=[dict(name=obj.name,primitives=[dict(attributes=attrs,indices=elementid,material=0)])]
    dest['images']=[dict(name='Honey',mimeType='image/jpeg',bufferView=view(open('tmp/honey.jpg','rb').read()))]
    dest['textures']=[dict(source=0)]
    dest['materials']=[dict(name=oldmat.name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0.,roughnessFactor=.75),extensions={'KHR_materials_unlit':{}})]
    dest['extensionsUsed']=['KHR_materials_unlit']
    dest['buffers']=[dict(byteLength=len(blob))]
    blob.extend(b'\x00'*(-len(blob)%4))
    js=json.dumps(dest,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(blob),b'BIN\x00'))
        f.write(blob)
def compare():
    def summary(file):
        g,b=glb_read(file)
        def ar(i):return acc(i,g,b)
        skin=g['skins'][0]
        mesh=g['meshes'][0]
        p=mesh['primitives'][0]
        pos=ar(p['attributes']['POSITION'])
        times={}
        for a in g['animations']:
            vs=np.concatenate([ar(s['input']) for s in a['samplers']])
            times[a['name']]=(float(vs.min()),float(vs.max()),float(np.ptp(vs)))
        return dict(bones=[g['nodes'][k]['name'] for k in skin['joints']],meshes=[m['name'] for m in g['meshes']],materials=[m['name'] for m in g['materials']],times=times,ys=pos[:,1].min().item(),ye=pos[:,1].max().item(),tri=len(ar(p['indices']))//3),g,b
    r,a,x=summary('refs/crew2.glb')
    s,b,y=summary(path)
    print('reference',r,'export',s)
    for k in ['bones','meshes','materials','times']:assert r[k]==s[k]
    for k in ['skins','nodes','animations']:assert a[k]==b[k]
    for i in range(5,len(a['accessors'])):assert np.array_equal(acc(i,a,x),acc(i,b,y))
    assert abs(r['ye']-s['ye'])<.00001 and abs(r['ys']-s['ys'])<.00001
    assert s['tri']<=2200
    m=b['meshes'][0]['primitives'][0]
    attrs=m['attributes']
    def read(k):return acc(attrs[k],b,y)
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
    assert np.abs(read('WEIGHTS_0').sum(axis=1)-1).max()<1.e-6
    assert np.abs(np.linalg.norm(read('NORMAL'),axis=1)-1).max()<1.e-5
    assert np.min(read('TEXCOORD_0'))>=0 and np.max(read('TEXCOORD_0'))<=1
    points,rev=np.unique(read('POSITION'),axis=0,return_inverse=True)
    ids=rev.ravel()[acc(m['indices'],b,y).ravel()].reshape(-1,3)
    edges=np.concatenate([ids[:,[i,(i+1)%3]] for i in range(3)])
    links,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(counts==2)
    assert len(np.unique(edges,axis=0))==len(edges)
    graph=[set() for _ in points]
    for i,j in links:graph[i].add(j);graph[j].add(i)
    todo=set(range(len(points)));islands=0
    while todo:
        stack=[todo.pop()];islands+=1
        while stack:
            seen=graph[stack.pop()]&todo
            todo-=seen;stack.extend(seen)
    print('validated',len(points),islands,'shells',s['tri'],'triangles',read('POSITION').shape[0],'corners split by uv')
    assert islands==1
    return r,s,islands
packglb()
original,final,shells=compare()
exec(open('validate.py').read())
exec(open('sheet.py').read())
exec(open('notes.py').read())
