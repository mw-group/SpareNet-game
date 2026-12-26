"""Register all views from the deformed GLB in one orthographic film gate."""
from views import *
W,H=1600,3336
START,ROW=504,211
SIL=START+ROW*11
def expose(gl):
    T,U=setup(gl)
    Path('tmp/source.jpg').write_bytes(gl.view(gl.g['images'][0]['bufferView']))
    atlas=[]
    def place(p,x,y,w,h,scale=None,center=None):
        q=p.copy()
        lo,hi=q[:,:2].min(0),q[:,:2].max(0)
        mid=(lo+hi)/2
        if center is not None:mid[1]=center
        k=scale if scale else min(v(w-6,h-6)/(hi-lo))
        q[:,:2]=(q[:,:2]-mid)*k+v(x+w/2,y+h/2)
        assert q[:,0].min()>=x and q[:,0].max()<=x+w and q[:,1].min()>=y and q[:,1].max()<=y+h
        atlas.append(q)
    def pose(n,t,a,e):
        return project(arr(gl,n,t,True),a,e)
    for n,a,e,x,w in [('notice',0,7,28,246),('notice',90,6,301,530),('notice',180,6,850,242),('fill',-43,12,1110,345)]:
        place(pose(n,0,a,e),x,116,w,325)
    place(pose('notice',0,9,18),1460,253,119,151,52)
    for r,(n,d) in enumerate(lengths.items()):
        a,e=[(14,14),(-30,15),(28,7),(-18,9),(31,9),(21,10),(32,10),
            (-23,12),(-26,12),(25,13),(49,7)][r]
        frames=[pose(n,t,a,e) for t in np.linspace(0,d,12)]
        q=np.vstack(frames)
        lo,hi=q[:,1].min(),q[:,1].max()
        k=min(153/(hi-lo),123/max(np.ptp(p[:,0]) for p in frames))
        for j,p in enumerate(frames):
            place(p,20+130*j,START+r*ROW+44,130,161,k,(lo+hi)/2)
    frames=[project(arr(gl,n,t,True),6,20,True) for n,t in [('notice',0),('pour',21),('scoop',13),('scoop-empty',13)]]
    q=np.vstack(frames)
    lo,hi=q[:,1].min(),q[:,1].max()
    k=min(353/(hi-lo),361/max(np.ptp(p[:,0]) for p in frames))
    for j,p in enumerate(frames):
        place(p,12+394*j,SIL+63,394,360,k,(lo+hi)/2)
    np.savez('tmp/atlas.npz',xyz=np.array(atlas),width=W,height=H,tri=T,uv=U)
