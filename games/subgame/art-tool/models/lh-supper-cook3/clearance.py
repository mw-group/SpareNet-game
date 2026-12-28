# Minimum separation of disjoint triangles: broad phase on overlapping
# expanded bounds, followed by point/face and segment/segment tests.
def clearance(pts,tris,texels):
    p=pts.astype('float64')[tris]*1000
    small=p.min(1);large=p.max(1)
    candidates=[]
    for i in range(len(p)):
        j=np.where(np.all((small[i+1:]<large[i]+4) & (large[i+1:]>small[i]-4),axis=1))[0]+i+1
        js=j[~np.any(tris[j,:,None]==tris[i,None,:],axis=(1,2))]
        candidates.extend((i,k) for k in js)
    i,j=np.array(candidates).T
    def dot(x,y):return (x*y).sum(-1)
    def norm(x):return np.sqrt(dot(x,x))
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    normal=normal/norm(normal)[:,None]
    good=dot(normal[i],normal[j])>0
    i,j=i[good],j[good]
    dmin=np.full(len(i),1e5)
    for m,n in [(i,j),(j,i)]:
        A,B,C=p[n].transpose((1,0,2))
        N=normal[n]
        for pt in p[m].transpose((1,0,2)):
            inside=(dot(np.cross(B-A,pt-A),N)>=0)&(dot(np.cross(C-B,pt-B),N)>=0)&(dot(np.cross(A-C,pt-C),N)>=0)
            dmin[inside]=np.minimum(dmin[inside],np.abs(dot(N,pt-A))[inside])
    for u in range(3):
        for v in range(3):
            a,b=p[i,u],p[j,v]
            r,q=p[i,u-1]-a,p[j,v-1]-b
            R,Q,S,T,H=dot(r,r),dot(q,q),dot(r,q),dot(r,b-a),dot(q,b-a)
            s=np.clip((T*Q-H*S)/np.maximum(1e-8,R*Q-S*S),0,1)
            t=np.clip((s*S-H)/Q,0,1)
            s=np.clip((T+t*S)/R,0,1)
            dmin=np.minimum(dmin,norm(a-b+s[:,None]*r-t[:,None]*q))
    print('Disjoint facing triangles closer than 4 mm',sum(dmin<4))
    for a,b,d in list(zip(i[dmin<4],j[dmin<4],dmin[dmin<4]))[:12]:
        print('near',round(d,3),np.round(p[a]).astype(int).tolist(),np.round(p[b]).astype(int).tolist(),dot(normal[a],normal[b]))
    assert np.min(dmin)>=4
    print('Min separation',np.min(dmin),'min edge',norm(np.roll(p,1,axis=1)-p).min())
    uv_area=np.linalg.det(texels[:,1:]-texels[:,:1])*.5
    print('UV',uv_area.min(),uv_area.max(),np.abs(uv_area).sum()/1024**2)
    assert np.all(np.abs(uv_area)>1.e-5)
    for a,(x,y,w,h) in atlas.items():
        uv_orig=texels.mean(1)
        where=(uv_orig[:,0]>x)&(uv_orig[:,0]<x+w)&(1024-uv_orig[:,1]>y)&(1024-uv_orig[:,1]<y+h)
        sub=uv_area[where]
        assert sub.min()*sub.max()>0
    for a,(x,y,w,h) in atlas.items():
        for b,(q,r,l,t) in atlas.items():
            if a!=b:assert max(x-q-l,q-x-w,y-r-t,r-y-h)>=10
