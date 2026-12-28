import pose,numpy as np,os,math,mathutils
from collections import Counter,defaultdict
def components(f):
    q={}
    def root(x):
        while q[x]!=x:
            q[x]=q[q[x]];x=q[x]
        return x
    for a,b,c in f:
        for x in [a,b,c]:q.setdefault(x,x)
        q[root(b)]=root(a);q[root(c)]=root(a)
    return {i:root(i) for i in q}
def uv_check(f,uv):
    # charts share edges where both position index and texture coordinate match
    links=components([tuple((i,tuple(uv[i])) for i in l) for l in f])
    byisland=defaultdict(list)
    for l in f:byisland[links[(l[0],tuple(uv[l[0]]))]].append(l)
    edges=[];area=0
    for tris in byisland.values():
        t=uv[tris];ab=t[:,1]-t[:,0];ac=t[:,2]-t[:,0]
        A=(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])*.5
        if A.min()*A.max()<=0:print('inverted uv!',t.min((0,1)),t.max((0,1)),A.min(),A.max())
        assert A.min()*A.max()>0
        area+=abs(A.sum())
        e=Counter(tuple(sorted((i,j))) for l in tris for i,j in zip(l,l[1:]+l[:1]))
        pairs=np.array([k for k,v in e.items() if v==1])
        edges.append(uv[pairs])
    least=1e8
    for i,a in enumerate(edges):
        for b in edges[:i]:
            if np.any(np.maximum(b.min((0,1))-a.max((0,1)),a.min((0,1))-b.max((0,1)))>least):continue
            for p,seg in [(a[:,0],b),(b[:,0],a)]:
                ap=p[:,None]-seg[None,:,0];ab=seg[None,:,1]-seg[None,:,0]
                s=np.clip((ap*ab).sum(-1)/(ab*ab).sum(-1),0,1)
                if np.linalg.norm(ap-ab*s[:,:,None],axis=-1).min()<8.1:print('short margin',a.min((0,1)),a.max((0,1)),b.min((0,1)),b.max((0,1)))
                least=min(least,np.linalg.norm(ap-ab*s[:,:,None],axis=-1).min())
    print('UV charts',len(edges),'margin',least,'coverage',area/1024**2)
    assert least>=7.9999
    return len(edges),least,area/1024**2
def compare(path):
    ref,src=pose.readfile(path('refs/kid.glb'))
    d,b=pose.readfile(path('out/lh-tidelight.glb'))
    def joints(d):return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
    assert joints(d)==joints(ref) and d['nodes']==ref['nodes']
    def ibm(d,b):return pose.acc(d,b,d['skins'][0]['inverseBindMatrices'])
    assert np.array_equal(ibm(d,b),ibm(ref,src))
    assert not {'cameras','extensions','extensionsUsed'}&d.keys()
    assert len(d['images'])==len(d['textures'])==1
    jpeg=d['bufferViews'][d['images'][0]['bufferView']]
    data=b[jpeg['byteOffset']:][:jpeg['byteLength']]
    assert data.startswith(b'\xff\xd8')
    pos=data.index(b'\xff\xc0')+5
    assert data[pos:pos+4]==b'\x04\x00\x04\x00'
    def names(d,k):return [m['name'] for m in d[k]]
    for key in ['materials','meshes','animations']:assert names(d,key)==names(ref,key)
    def duration(d,b,a):
        t=[pose.acc(d,b,s['input']) for s in a['samplers']]
        return min(float(x.min()) for x in t),max(float(x.max()) for x in t)
    times=[]
    for a,c in zip(ref['animations'],d['animations']):
        assert a['channels']==c['channels'] and len(a['samplers'])==len(c['samplers'])
        for z,w in zip(a['samplers'],c['samplers']):
            assert z.get('interpolation','LINEAR')==w.get('interpolation','LINEAR')
            for k in ['input','output']:assert np.array_equal(pose.acc(ref,src,z[k]),pose.acc(d,b,w[k]))
        i,j=duration(ref,src,a);k,l=duration(d,b,c)
        times.append((c['name'],i,j,l,j-i,l-k))
    pos=[];tris=[];tuv=[];summary=[];bind={};maxweights=0
    for m,orig in zip(d['meshes'],ref['meshes']):
        assert len(m['primitives'])==1
        prim=m['primitives'][0];assert prim['material']==orig['primitives'][0]['material']
        assert 'targets' not in prim
        A={k:pose.acc(d,b,i) for k,i in prim['attributes'].items()}
        assert set(A)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        assert all(np.isfinite(v).all() for v in A.values())
        assert np.allclose(np.linalg.norm(A['NORMAL'],axis=-1),1,atol=.0001)
        assert A['WEIGHTS_0'].shape[1]==4 and np.allclose(A['WEIGHTS_0'].sum(-1),1,atol=.0001)
        maxweights=max(maxweights,int((A['WEIGHTS_0']>0).sum(-1).max()))
        for p,j,w in zip(A['POSITION'],A['JOINTS_0'],A['WEIGHTS_0']):
            weights=sorted((k,t) for k,t in zip(j,w) if t>0)
            if tuple(p) in bind:assert np.allclose(bind[tuple(p)],weights,atol=.0001)
            bind[tuple(p)]=weights
        ids=pose.acc(d,b,prim['indices']).reshape(-1,3)
        assert len(set(ids.flatten()))==len(A['POSITION'])
        weld=lambda P,F:[tuple(tuple(P[k]) for k in f) for f in F]
        count=len(set(components(weld(A['POSITION'],ids)).values()))
        assert count==1
        summary.append((m['name'],d['materials'][prim['material']]['name'],len(ids)))
        tris.extend((ids+len(pos)).tolist());pos.extend(A['POSITION']);tuv.extend(A['TEXCOORD_0'])
    pos=np.array(pos);tuv=np.array(tuv,dtype=np.float64)*1024
    assert tuv.min()>=0 and tuv.max()<=1024 and len(tris)<=6000
    shells=len(set(components(weld(pos,tris)).values()))
    assert shells==2
    edges=Counter((tuple(pos[i]),tuple(pos[j])) for f in tris for i,j in zip(f,f[1:]+f[:1]))
    assert all(k==1 and edges[(b,a)]==1 for (a,b),k in edges.items())
    print('Min edge',min(np.linalg.norm(np.subtract(a,b)) for a,b in edges))
    uvn,margin,area=uv_check(tris,tuv)
    def stature(d):
        a=[d['accessors'][p['attributes']['POSITION']] for m in d['meshes'] for p in m['primitives']]
        return max(x['max'][1] for x in a)-min(x['min'][1] for x in a)
    assert abs(stature(d)-stature(ref))<1e-6 and pos[:,1].min()==0
    print('Rig and samples identical.',summary,times,shells)
    return summary,times,shells,margin,area,stature(d),joints(d),maxweights
def sample_check(path):
    d,b=pose.readfile(path('out/lh-tidelight.glb'))
    x=[];tri=[];W=[]
    for m in d['meshes']:
        p=m['primitives'][0]
        A={k:pose.acc(d,b,i) for k,i in p['attributes'].items()}
        tri.extend((pose.acc(d,b,p['indices']).reshape(-1,3)+len(x)).tolist())
        x.extend(A['POSITION']@pose.Q[:3,:3].T)
        weights=np.zeros((len(A['POSITION']),len(d['skins'][0]['joints'])))
        np.add.at(weights,(np.arange(len(weights))[:,None],A['JOINTS_0']),A['WEIGHTS_0'])
        W.extend(weights)
    x=np.array(x);W=np.array(W);f=np.array(tri)
    def area(p):
        a,b,c=p[f].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    rest=area(x)
    # Validate the entire decoded animation, including the UV and neck splits
    _,ix,rev=np.unique(x,axis=0,return_index=True,return_inverse=True)
    samples=0
    for action in d['animations']:
        start,end=min(pose.acc(d,b,s['input']).min() for s in action['samplers']),max(pose.acc(d,b,s['input']).max() for s in action['samplers'])
        ts=np.linspace(start,end,round((end-start)*24)+1)
        metrics=[];samples+=len(ts)
        for t in ts:
            M=np.array(list(pose.pose(d,b,action,float(t)).values()))
            p=np.einsum('ijk,ik->ij',(W@M.reshape(len(M),16)).reshape(-1,4,4),np.c_[x,np.ones(len(x))])[:,:3]
            assert np.all(np.isfinite(p)) and abs(p-p[ix[rev]]).max()<1e-6
            ratio=area(p)/rest
            assert np.min(ratio)>0
            metrics.append([np.min(ratio),np.sum(ratio<.1),np.max(ratio),np.min(p[:,2])])
        print(action['name'],'samples',len(ts),'min area%, #<10%, max, z',np.round([np.min(metrics,0)[0]*100,*np.max(metrics,0)[1:3],np.min(metrics,0)[-1]],4))
    return samples

def report(path):
    summary,times,shells,margin,area,height,bones,limit=compare(path)
    samples=sample_check(path)
    faces=sum(n for ob,mat,n in summary)
    parts=', '.join(f'`{ob}` ({n:,}, `{mat}`)' for ob,mat,n in summary)
    clips='\n'.join(f'| {name} | {a:.6f} | {b:.6f} | {end:.6f} |' for name,start,end,end2,a,b in times)
    result=f"""# Tidelight

{faces:,} triangles at {height:.6f} m, matching the reference height. The soles sit at zero. One embedded 1024 × 1024 base-color JPEG, quality 98. UV coverage is {area:.1%} with {margin:.1f} px minimum island spacing.

**{shells} connected shells** after welding equal positions. The child has one continuous skin across the body and face objects, with identical weights at the neck. The open lantern is the second shell. Each of the three mesh objects has one connected component. I painted the harness onto the coat and joined the frame to it with two leather tabs.

## File comparison

Read both `refs/kid.glb` and `out/lh-tidelight.glb`. Mesh names and material assignments match for {parts}.

All {len(bones)} bone names, parents, rest transforms and inverse bind matrices match. Both files use {', '.join(bones)}.

All eight clip names, channels, key times and sampled values match exactly. Durations below run from first to last key. The first key is at {times[0][1]:.6f} s in both files.

| Clip | Reference span (s) | Export span (s) | Last key in both (s) |
| --- | ---: | ---: | ---: |
{clips}

The skin uses up to {limit} influences. I checked {samples} poses at 24 fps. Split vertices stayed together and no triangle reached zero area.

## Remaining issues

The shoulders narrow in flight. Raised sleeves can clip the hair and scarf, and the frame can clip the coat hem in the slide. Some motion poses extend below the ground plane.

Rebuild with `node blender.mjs make.py` from the project directory.
"""
    with open(path('out/notes.md'),'w') as f:f.write(result)
