"""Conservative per-loop fit within padded swatches on fixed-budget geometry."""
from palette import tiles
import numpy as np
def finish(me):
    verts=np.array([v.co[:] for v in me.vertices])
    faces=np.array([p.vertices[:] for p in me.polygons])
    pos=verts[faces]
    a=np.linalg.norm(np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0]),axis=1)
    tex=np.empty(len(me.loops)*2,dtype='f')
    me.uv_layers.active.data.foreach_get('uv',tex)
    p=tex.astype('d').reshape(-1,3,2)*1024
    p[:,:,1]=1024-p[:,:,1]
    det=np.abs(np.linalg.det(p[:,1:]-p[:,:1]))
    for i in np.flatnonzero(det<70.05**2*a):
        q=p[i];mid=q.mean(0)
        art=next(key for key,(X,Y,W,H,*_) in tiles.items() if X<mid[0]<X+W and Y<mid[1]<Y+H)
        X,Y,W,H=tiles[art][:4]
        low=np.array([X,Y])+5.37;high=np.array([X+W,Y+H])-5.37
        # scale inside the existing trim, preserving its orientation and center
        target=70.6**2*a[i]/det[i]
        limits=(high-low)/np.maximum(.001,np.ptp(q,0))
        s=np.minimum(limits,np.sqrt(target))
        if art in ['ink','gold','ridge','bar']:s=np.array([1.,min(limits[1],target)])
        for j in [0,1]:
            s[j]=min(limits[j],target/s[1-j])
        out=(q-mid)*s+mid
        out+=np.maximum(low-out.min(0),0)
        out-=np.maximum(out.max(0)-high,0)
        p[i]=out
    p[:,:,1]=1024-p[:,:,1]
    me.uv_layers.active.data.foreach_set('uv',(p/1024).astype('f').ravel())
