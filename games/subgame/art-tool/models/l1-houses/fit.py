# Expand the returns of mouldings in their own trim, preserving the coordinate
# along the arris. Find the least change that preserves area density.
def fit_trims(me,distant=False):
    layer=me.uv_layers.active.data
    uv=np.array([tuple(l.uv) for l in layer]).reshape(-1,3,2)*[1024,-1024]+[0,1024]
    vs=np.asarray([tuple(v.co) for v in me.vertices])
    faces=np.array([list(f.vertices) for f in me.polygons])
    points3=vs[faces]
    a,b=(points3[:,1:]-points3[:,:1]).transpose(1,0,2)
    goal=np.linalg.norm(np.cross(a,b),axis=1)*(1.5 if distant else 71.1)**2
    a,b=(uv[:,1:]-uv[:,:1]).transpose(1,0,2)
    det=np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])
    def limit(u):
        x,y=u.mean(0)
        if distant:
            return np.array([5+87*int(x//87),5+71*int(y//71)]),np.array([77,61])
        for n,(s,t,w,h) in rect.items():
            if s-.01<=x<=s+w+.01 and t-.01<=y<=t+h+.01:return np.array([s,t]),np.array([w,h])
        raise ValueError(u)
    for i in np.where(det<goal)[0]:
        u=uv[i]
        lo,size=limit(u)
        p=u.mean(0)
        # Stretch across the longest edge of the trim, keeping its direction
        # so grain still runs parallel to the frame.
        def adjust(d,factor):
            unit=d/max(1e-8,np.linalg.norm(d))
            return u-p+(factor-1)*np.outer((u-p)@unit,unit)
        def fits(q):return (np.ptp(q,axis=0)<=size+.00001).all()
        def flatten():
            r=points3[i]
            m=np.linalg.norm(r-np.roll(r,-1,axis=0),axis=1).argmax()
            e=r[(m+1)%3]-r[m]
            dist=np.linalg.norm(e)
            y=(r-r[m])@e/dist
            w=np.linalg.norm(np.cross(r-r[m],e/dist),axis=1)
            q=np.stack([y,w],axis=1)
            if size[0]<size[1]:q=q[:,::-1]
            dims=np.ptp(q,axis=0)
            x=min(size[0]/dims[0],max(2 if distant else 73,goal[i]*dims[0]/size.prod()))
            q=q*np.array([x,goal[i]/(x*max(1.e-10,dims.prod()))])
            if not fits(q):
                q=q/dims.clip(1.e-7)*.1
                q=q/np.ptp(q,axis=0)*size
            return q-q.mean(0)
        if det[i]>.00001:
            factor=goal[i]/det[i]
            eig=np.linalg.eigh((u-p).T@(u-p))[1][:,0]
            d=adjust(eig,factor)
            if not fits(d):
                for axis in [[1,0],[0,1]]:
                    d=adjust(axis,factor)
                    if fits(d):break
                else:d=flatten()
        else:d=flatten()
        offset=np.clip(p,lo-d.min(0),lo+size-d.max(0))
        for l,q in zip(me.polygons[i].loop_indices,d+offset):
            layer[l].uv=(q[0]/1024,1-q[1]/1024)
    me.update()
