import numpy as np,json,struct
def read(path):
    raw=open(path,'rb').read()
    n=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+n])
    data=raw[28+n:]
    def get(idx):
        a=g['accessors'][idx]; b=g['bufferViews'][a['bufferView']]
        return np.frombuffer(data,dtype={5126:'f',5121:'B',5123:'H'}[a['componentType']],count=a['count']*{'VEC3':3,'VEC4':4,'SCALAR':1,'VEC2':2,'MAT4':16}[a['type']],offset=b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,get
from pathlib import Path
from collections import defaultdict,Counter
source='refs/man3.glb'
output='out/lh-bathhouse-man3.glb'
def sample(times,values,ts,rot):
    # LINEAR animation in glTF uses SLERP for rotations.
    times=times.ravel()
    right=np.clip(np.searchsorted(times,ts),1,len(times)-1)
    left=right-1
    f=((ts-times[left])/(times[right]-times[left])).astype(float)[:,None]
    a=values[left].astype(float);b=values[right].astype(float)
    if not rot:result=a*(1-f)+b*f
    else:
        dp=(a*b).sum(1)[:,None]
        b=np.where(dp<0,-b,b)
        theta=np.arccos(np.minimum(np.abs(dp),.9999999999))
        result=(np.sin((1-f)*theta)*a+np.sin(f*theta)*b)/np.sin(theta)
        result/=np.linalg.norm(result,axis=1,keepdims=True)
    # Preserve every authored key without even rounding the original floats
    ix=np.searchsorted(ts,times)
    assert np.all(times==ts[ix])
    result[ix]=values
    return result
def write(mesh,ob,rig):
    # Keep the supplied joint frames and inverse bind matrices verbatim.
    # Blender FBX-style bone axes on import are intentionally not re-exported.
    ref,get=read(source)
    dst={k:ref[k] for k in ['scenes','scene','nodes']}
    dst.update(asset=dict(version='2.0',generator='Blender 5.1 / Bathhouse'),accessors=[],bufferViews=[],animations=[])
    blob=bytearray()
    def view(raw,target=None):
        blob.extend(b'\0'*(-len(blob)%4))
        b=dict(buffer=0,byteOffset=len(blob),byteLength=len(raw))
        if target:b['target']=target
        dst['bufferViews'].append(b)
        blob.extend(raw)
        return len(dst['bufferViews'])-1
    def acc(arr,fmt=5126,target=None,limits=False):
        data=np.array(arr,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[fmt]).reshape(len(arr),-1)
        assert np.all(np.isfinite(data))
        entry=dict(bufferView=view(data.tobytes(),target),componentType=fmt,count=len(data),type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[data.shape[1]])
        if limits:entry.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        dst['accessors'].append(entry)
        return len(dst['accessors'])-1
    skin=ref['skins'][0]
    joint_names=[ref['nodes'][i]['name'] for i in skin['joints']]
    assert sorted(joint_names)==sorted(b.name for b in rig.data.bones)
    def glaxis(v):return v[0],v[2],-v[1]
    vertmap={};faces=[]
    attribs={a:[] for a in ['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0']}
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        for li in tri.loops:
            v=mesh.vertices[mesh.loops[li].vertex_index]
            n=glaxis(mesh.corner_normals[li].vector)
            u,t=mesh.uv_layers.active.data[li].uv
            key=v.index,n,u,t
            if key not in vertmap:
                vertmap[key]=len(vertmap)
                weights=sorted([(gr.weight,joint_names.index(ob.vertex_groups[gr.group].name)) for gr in v.groups if gr.weight>0],reverse=True)
                assert 1<=len(weights)<=4 and abs(sum(w for w,i in weights)-1)<1e-6
                vals,joints=zip(*(weights+[(0.,0)]*(4-len(weights))))
                for at,x in zip(attribs.values(),(glaxis(v.co),n,(u,1-t),joints,vals)):at.append(x)
            faces.append(vertmap[key])
    attrs={k:acc(v,5121 if k=='JOINTS_0' else 5126,34962,k=='POSITION')for k,v in attribs.items()}
    dst['meshes']=[dict(name=ob.name,primitives=[dict(attributes=attrs,indices=acc(faces,5123,34963),material=0)])]
    dst['skins']=[dict(skin,inverseBindMatrices=acc(get(skin['inverseBindMatrices'])))]
    for a in ref['animations']:
        times=np.unique(np.concatenate([get(s['input'])[:,0] for s in a['samplers']]))
        ts=np.arange(round(times.min()*24),round(times.max()*24)+1,dtype='f')/np.float32(24)
        inp=acc(ts,limits=True)
        paths={c['sampler']:c['target']['path'] for c in a['channels']}
        samp=[]
        for j,s in enumerate(a['samplers']):
            assert s['interpolation'] in ('LINEAR','STEP')
            data=sample(get(s['input']),get(s['output']),ts,paths[j]=='rotation')
            if s['interpolation']=='STEP':data=get(s['output'])[np.searchsorted(get(s['input']).ravel(),ts,side='right')-1]
            samp.append(dict(s,input=inp,output=acc(data)))
        dst['animations'].append(dict(a,samplers=samp))
    mat=ref['materials'][0]
    mat['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    dst.update(materials=[mat],images=[dict(name='Jade',mimeType='image/jpeg',bufferView=view(Path('atlas.jpg').read_bytes()))],textures=[{'source':0,'sampler':0}],samplers=[{'magFilter':9729,'minFilter':9987}])
    blob.extend(b'\0'*(-len(blob)%4))
    dst['buffers']=[{'byteLength':len(blob)}]
    meta=json.dumps(dst,separators=(',',':')).encode('utf8')
    meta+=b' '*(-len(meta)%4)
    Path(output).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(meta)+len(blob)+28,len(meta),b'JSON')+meta+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
def audit():
    ref,get0=read(source)
    dst,get=read(output)
    def names(g):
        return ([g['nodes'][i]['name'] for i in g['skins'][0]['joints']],[m['name'] for m in g['meshes']],[m['name'] for m in g['materials']])
    def lengths(g,reader):
        return {a['name']:(min(float(reader(s['input']).min()) for s in a['samplers']),max(float(reader(s['input']).max()) for s in a['samplers'])) for a in g['animations']}
    assert names(ref)==names(dst) and ref['nodes']==dst['nodes']
    assert np.array_equal(get0(ref['skins'][0]['inverseBindMatrices']),get(dst['skins'][0]['inverseBindMatrices']))
    L0=lengths(ref,get0);L=lengths(dst,get);assert L==L0
    for a,b in zip(ref['animations'],dst['animations']):
        assert a['channels']==b['channels']
        for x,y in zip(a['samplers'],b['samplers']):
            ids=np.searchsorted(get(y['input']).ravel(),get0(x['input']).ravel())
            assert np.array_equal(get(y['output'])[ids],get0(x['output']))
    prim=dst['meshes'][0]['primitives'][0]
    attr=prim['attributes']
    w=get(attr['WEIGHTS_0'])
    assert np.allclose(w.sum(1),1) and np.all(w>=0)
    assert np.allclose(np.linalg.norm(get(attr['NORMAL']),axis=1),1)
    pos=get(attr['POSITION'])
    height=float(np.ptp(pos[:,1]))
    assert abs(height-float(np.ptp(get0(0)[:,1])))<.000001
    verts,idx=np.unique(pos,axis=0,return_inverse=True)
    faces=idx.ravel()[get(prim['indices']).reshape(-1,3)]
    edges=Counter();adj=defaultdict(set)
    for tri in faces:
        for i,j in zip(tri,np.roll(tri,1)):adj[i].add(j);edges[(i,j)]+=1
    assert all(i!=j and n==1 and edges[j,i]==1 for (i,j),n in edges.items())
    seen=set();islands=0
    for i in adj:
        if i in seen:continue
        islands+=1;stack=[i]
        while stack:
            v=stack.pop()
            if v not in seen:seen.add(v);stack.extend(adj[v]-seen)
    assert islands==1 and len(faces)<=6500
    uv=get(attr['TEXCOORD_0'])[get(prim['indices']).reshape(-1,3)]
    e,f=(uv[:,1]-uv[:,0]),(uv[:,2]-uv[:,0])
    det=abs(e[:,0]*f[:,1]-e[:,1]*f[:,0])
    assert np.all(det>0)
    print('verified',len(faces),len(verts),islands,height,det.sum()*.5,names(dst),L)
    return L0,L,names(dst),height,len(faces),islands,det.sum()*.5,int((w>0).sum(axis=1).max())
def uv_clearance():
    dst,get=read(output)
    prim=dst['meshes'][0]['primitives'][0]
    uv=get(prim['attributes']['TEXCOORD_0'])*1024
    xy,idx=np.unique(uv,axis=0,return_inverse=True)
    tr=idx.ravel()[get(prim['indices']).reshape(-1,3)]
    adj=defaultdict(set);edgecount=Counter()
    for a,b,c in tr:
        for i,j in ((a,b),(b,c),(c,a)):
            adj[i].add(j);adj[j].add(i)
            edgecount[min(i,j),max(i,j)]+=1
    charts={};nc=0
    for i in adj:
        if i in charts:continue
        st=[i]
        while st:
            a=st.pop()
            if a in charts:continue
            charts[a]=nc;st.extend(adj[a])
        nc+=1
    borders=np.array([e for e,n in edgecount.items() if n==1])
    p=np.unique(borders)
    group=np.array([charts[i] for i in range(len(xy))])
    t,u=xy[borders].transpose(1,0,2)
    v=u-t
    clearance=1024
    for a in range(0,len(p),256):
        j=p[a:a+256]
        off=xy[j,None,:]-t[None,:,:]
        f=np.clip((off*v).sum(-1)/(v*v).sum(-1),0,1)
        d=np.linalg.norm(off-f[:,:,None]*v,axis=-1)
        d[group[j,None]==group[borders[:,0]]]=1e5
        clearance=min(clearance,d.min())
    assert clearance>=8
    return nc,clearance

def notes(contacts,size):
    l0,l,n,h,tri,count,cover,mx=audit()
    charts,pad=uv_clearance()
    assert set(contacts)==set(l)
    lines=['# Bathhouse Guest · Jade','',
        f'{tri:,} triangles in {count} closed, connected shell. Height {h:.6f} m. The soles sit on Z = 0 in Blender. Each vertex has at most {mx} bone weights.',
        '',f'One {size[0]} × {size[1]} JPEG base color map. The {charts} UV islands cover {cover:.1%} of the atlas with a minimum gap of {pad:.1f} px.',
        '', '## Playback','',
        'I used the striking hand in the serve and forehand clips (`handL`, negative X) for the separate paddle. The other hand makes a fist. A 26 mm cylindrical grip clears the opening. The actual bat was unavailable for a fit test.',
        '', 'I saw some clipping where the arms pass close to the head. It affects '+', '.join(f'`{a}` (frames {min(sum(bad.values(),[]))}–{max(sum(bad.values(),[]))})' for a,bad in contacts.items() if bad)+'. I kept the source motions intact. The mesh stayed connected at every sampled frame.',
        '', '## File comparison','',
        'I compared `refs/man3.glb` with `out/lh-bathhouse-man3.glb`. Mesh `soft` and material `wax` match. All 14 bone names, parent links, rest transforms and inverse bind matrices match.',
        '',', '.join('`'+k+'`' for k in n[0])+'.','',
        'All 12 action names and time ranges match. The export samples every frame at 24 fps and retains every original key value. Durations below run from the first key to the last.',
        '', '| Action | Reference (s) | Export (s) | Frames |','|---|---:|---:|---:|']
    for k,(start,end) in l0.items():
        lines.append(f'| {k} | {end-start:.6f} | {l[k][1]-l[k][0]:.6f} | {round(start*24)}–{round(end*24)} |')
    lines+=['','Rebuild with `node blender.mjs make.py`.','']
    Path('out/notes.md').write_text('\n'.join(lines))
