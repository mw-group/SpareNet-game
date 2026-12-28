import numpy as np, collections
def overlaps(m,uv,M):
    # detect multiple coverage to a quarter texel
    arr=np.zeros((2048,2048),'i')
    pairs=collections.Counter();D=2048
    uv=np.array([d.uv[:] for d in uv])*D-.5
    for t in m.loop_triangles:
        a,b,c=uv[list(t.loops)]
        l,h=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int),np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
        y,x=np.mgrid[max(0,l[1]):min(D,h[1]+1),max(0,l[0]):min(D,h[0]+1)]
        u=b-a;v=c-a;d=u[0]*v[1]-v[0]*u[1]
        if abs(d)<1.e-6:continue
        i=((x-a[0])*v[1]-(y-a[1])*v[0])/d
        j=((y-a[1])*u[0]-(x-a[0])*u[1])/d
        ok=(i>0)&(j>0)&(i+j<1)
        x=x[ok];y=y[ok]
        o=arr[y,x]
        for v in o[o>0]:
            pairs[(M.T[t.polygon_index],M.T[v-1],t.polygon_index,v-1)]+=1
        arr[y,x]=t.polygon_index+1
    print('Overlap sums',sum(pairs.values()),collections.Counter({k:sum(n for v,n in pairs.items() if v[:2]==k) for k in set(v[:2] for v in pairs)}),pairs.most_common(12))
def margins(m,uv,islands):
    # Boundary vertex to opposite line segment gives the exact 2D distance
    contours=[]
    for faces in islands:
        edges=collections.Counter()
        for i in faces:
            p=m.polygons[i];v=[tuple(uv[l].uv) for l in p.loop_indices]
            for j,x in enumerate(v):edges[tuple(sorted((v[j-1],x)))]+=1
        segs=np.array([e for e,k in edges.items() if k==1])*1024
        contours.append((segs,np.unique(segs.reshape(-1,2),axis=0)))
    best=1e6
    for i,(lines,points) in enumerate(contours):
        for j,(other,bps) in enumerate(contours):
            if i==j:continue
            if (points.min(axis=0)-bps.max(axis=0)>best).any() or (bps.min(axis=0)-points.max(axis=0)>best).any():continue
            d=other[:,1]-other[:,0];r=points[:,None,:]-other[None,:,0,:]
            f=np.clip((d*r).sum(axis=2)/(d*d).sum(axis=1).clip(.0001),0,1)
            dist=np.linalg.norm(r-d*f[:,:,None],axis=2).min()
            best=min(best,dist)
    return best
