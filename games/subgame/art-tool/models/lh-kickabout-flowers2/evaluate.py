# Second pass on the finished file, independent of the authoring armature.
# Use the actual sampled glTF transforms, avoiding resampling of STEP curves.
def playback(document,buffer):
    nodes=document['nodes']
    skin=document['skins'][0]
    joints=skin['joints']
    rest=acc(document,buffer,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    pos=acc(document,buffer,0)
    unique,ids,mapping=np.unique(pos,axis=0,return_index=True,return_inverse=True)
    weights=acc(document,buffer,4)
    group=acc(document,buffer,3)
    assert np.array_equal(weights[ids][mapping],weights)
    assert np.array_equal(group[ids][mapping],group)
    weights=weights[ids]
    group=group[ids]
    faces=mapping[acc(document,buffer,5)].reshape(-1,3)
    ff=faces.tolist()
    def areas(p):
        a,b,c=p[faces].transpose(1,0,2)
        return np.linalg.norm(np.cross(a-b,c-b),axis=1)
    area=areas(unique)
    assert area.min()>1e-6
    parent={i:k for k,n in enumerate(nodes) for i in n.get('children',[])}
    points=np.column_stack((unique,np.ones(len(unique))))
    frames=0;collisions=0;small=1
    for clip in document['animations']:
        keys=[]
        samples=set()
        for ch in clip['channels']:
            sam=clip['samplers'][ch['sampler']]
            assert sam['interpolation'] in ('STEP','LINEAR')
            times=acc(document,buffer,sam['input'])[:,0]
            values=acc(document,buffer,sam['output'])
            samples.update(times)
            keys.append((ch['target']['node'],ch['target']['path'],times,values,sam['interpolation']))
        times=sorted(samples)
        for l,h in zip(times,times[1:]):
            samples.update(np.linspace(l,h,5)[1:-1])
        for t in sorted(samples):
            state=[dict(n) for n in nodes]
            for i,f,times,values,mode in keys:
                k=max(0,np.searchsorted(times,t,side='right')-1)
                value=values[k]
                if mode=='LINEAR' and k+1<len(times):
                    r=float((t-times[k])/(times[k+1]-times[k]))
                    v1=values[k+1]
                    if f=='rotation':
                        q0=Quaternion(np.roll(value,1)).normalized()
                        q1=Quaternion(np.roll(v1,1)).normalized()
                        value=np.roll(q0.slerp(q1,r),-1)
                    else:value=(1-r)*value+r*v1
                state[i][f]=value
            transforms={}
            def transform(i):
                if i not in transforms:
                    n=state[i]
                    x,y,z,w=n.get('rotation',[0,0,0,1])
                    mat=Matrix.LocRotScale(Vector(n.get('translation',(0,0,0))),Quaternion((w,x,y,z)).normalized(),Vector(n.get('scale',(1,1,1))))
                    transforms[i]=transform(parent[i])@mat if i in parent else mat
                return transforms[i]
            bind=np.array([transform(i) for i in joints])@rest
            p=np.einsum('ijk,ik->ij',np.sum(bind[group]*weights[:,:,None,None],axis=1)[:,:3,:],points)
            ratio=areas(p)/area
            if ratio.min()<small:
                small=ratio.min();which=(clip['name'],round(t*24),C[ratio.argmin()],int(ratio.argmin()))
            tree=BVHTree.FromPolygons(p,ff,all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(ff[i])&set(ff[j])]
            if pairs:print('intersect',clip['name'],t,[(i,j,C[i],C[j]) for i,j in pairs[:4]])
            collisions+=len(pairs);frames+=1
    print('Decoded playback',frames,'samples,',collisions,'intersections. Minimum area ratio',small,which)
    return frames,collisions
