import numpy as np
def relax(mesh,tiles):
    # Minimise changes to the painted anchor points at a trim seam. Limit
    # anisotropy to 1.49 and keep both principal densities above 100 texels/m.
    uv=mesh.uv_layers.active.data
    for face in mesh.polygons:
        p=np.array([list(mesh.vertices[i].co) for i in face.vertices])
        tex=np.array([list(uv[i].uv) for i in face.loop_indices])*[1024,-1024]+[0,1024]
        span=p[1:]-p[0]
        e=span[0]/np.linalg.norm(span[0])
        n=np.cross(*span);n=n/np.linalg.norm(n)
        f=np.cross(n,e)
        local=span@np.array([e,f]).T
        A=np.linalg.solve(local,tex[1:]-tex[0])
        u,d,vt=np.linalg.svd(A)
        if d[1]>100.2 and d[0]<1.493*d[1]:continue
        mid=tex.mean(axis=0)
        tile=next(name for name,(x,y,w,h) in tiles.items() if x-.001<=mid[0]<=x+w+.001 and y-.001<=mid[1]<=y+h+.001)
        x,y,w,h=tiles[tile]
        size=np.array([w,h])
        lo=max(101,min(d[0]/1.475,(d[1]+d[0]/1.475)/2))
        hi=max(lo,min(d[0],lo*1.475))
        xy=(p-p.mean(0))@np.array([e,f]).T
        res=xy@(u*[hi,lo])@vt
        limit=np.min(size/np.maximum(np.ptp(res,axis=0),1e-8))
        if limit*lo<100.9:
            # Align long, diagonal offcuts to the length of a trim.
            edges=np.roll(res,-1,axis=0)-res
            long=edges[np.linalg.norm(edges,axis=1).argmax()]
            long/=np.linalg.norm(long)
            if long[0]<0:long=-long
            res=res@np.array([long,[-long[1],long[0]]]).T
            limit=np.min(size/np.maximum(np.ptp(res,axis=0),1e-8))
        if limit<1:res*=limit
        place=np.clip(mid,[x,y]-res.min(0),[x+w,y+h]-res.max(0))
        for i,(s,t) in zip(face.loop_indices,res+place):
            uv[i].uv=(s/1024,1-t/1024)

