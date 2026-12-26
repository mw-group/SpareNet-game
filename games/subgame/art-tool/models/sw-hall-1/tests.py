import numpy as np
def inspect(m):
    from mathutils.bvhtree import BVHTree
    vs=[];fs=[];d={}
    for ps,st,key in m.fs:
        f=[]
        for p in ps:
            if p not in d:d[p]=len(vs);vs.append(p)
            f.append(d[p])
        fs.append(f)
    bv=BVHTree.FromPolygons(vs,fs,all_triangles=True)
    for i,j in bv.overlap(bv):
        if i>=j or set(fs[i]) & set(fs[j]):continue
        raise ValueError(('self overlap',m.name,i,j,m.fs[i][0],m.fs[j][0]))
def measure(m):
    p=np.array([f[0] for f in m.fs])
    delta=np.roll(p,-1,axis=1)-p
    maxlen=np.linalg.norm(delta,axis=2).max(axis=1)
    ar=np.cross(delta[:,0],delta[:,1])
    alt=np.linalg.norm(ar,axis=1)/maxlen
    for i in np.where((alt<.048)|(alt/maxlen<.032))[0]:
        print('thin %3d    %4.3f 1:%3.0f'%(i,alt[i],maxlen[i]/alt[i]),m.fs[i][0])
    inds={}
    normals=ar/np.linalg.norm(ar,axis=1)[:,None]
    for i,(ps,uv,key) in enumerate(m.fs):
        for a,b in zip(ps,ps[1:]+ps[:1]):
            j=inds.get((b,a))
            if j is not None and np.dot(normals[i],normals[j])<-.4:
                print('fold',i,j,'%.2f'%np.dot(normals[i],normals[j]),a,b)
            inds[a,b]=i
if __name__=='__main__':
    import stone
    for f in (stone.buttress,stone.breach):
        for b in [False,True]:measure(f(b))
