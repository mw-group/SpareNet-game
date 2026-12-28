src,rb=glb('refs/sp-moves.glb')
dst,db=glb('out/sp-pig.glb')
def durations(g,b):
    return {a['name']:max(float(readacc(g,b,s['input']).max()) for s in a['samplers']) for a in g['animations']}
runs=durations(src,rb);result=durations(dst,db)
assert runs==result and joints(src)==joints(dst)
for i,n in enumerate(src['nodes']):
    if 'mesh' not in n:assert n==dst['nodes'][i]
assert np.array_equal(readacc(src,rb,src['skins'][0]['inverseBindMatrices']),readacc(dst,db,dst['skins'][0]['inverseBindMatrices']))
for a,c in zip(src['animations'],dst['animations']):
    assert a['channels']==c['channels']
    for v,w in zip(a['samplers'],c['samplers']):
        assert v.get('interpolation','LINEAR')==w.get('interpolation','LINEAR')
        for key in ['input','output']:
            assert np.array_equal(readacc(src,rb,v[key]),readacc(dst,db,w[key]))
        t=readacc(dst,db,w['input']).ravel()
        assert len(t)<3 or np.max(np.diff(t))<.03334
def shells(faces):
    parent={}
    def find(x):
        if x not in parent:parent[x]=x
        while parent[x]!=x:x=parent[x]
        return x
    for a,b,c in faces:
        for i in (b,c):parent[find(i)]=find(a)
    return len(set(find(i) for i in parent))
counts={};weld={};faces=[];sk={}
for m in dst['meshes']:
    for pr in m['primitives']:
        attr=pr['attributes']
        assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        v,j,w=[readacc(dst,db,attr[k]) for k in ('POSITION','JOINTS_0','WEIGHTS_0')]
        assert np.max(abs(w.sum(1)-1))<.00001 and j.max()<len(joints(dst))
        ind=readacc(dst,db,pr['indices']).reshape(-1,3)
        local=np.array([weld.setdefault(tuple(x),len(weld)) for x in v])
        for i,jj,ww in zip(local,j,w):
            d={a:round(float(b),5) for a,b in zip(jj,ww) if b>0}
            assert sk.setdefault(i,d)==d
        faces.extend(local[ind])
        counts[m['name']]=(len(ind),shells(local[ind]))
edges=Counter(tuple(sorted([a,b])) for f in faces for a,b in zip(f,np.roll(f,1)))
assert set(edges.values())=={2} and shells(faces)==1 and len(faces)<=5500
print('verification',counts,len(faces),joints(dst),result)
