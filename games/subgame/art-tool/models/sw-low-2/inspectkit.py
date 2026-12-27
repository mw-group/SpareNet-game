from sheet import *
from collections import defaultdict

def intersections(p):
    # All mesh edge/triangle interior crossings, ignoring endpoint hits
    a,b,c=p.transpose(1,0,2)
    U,V=b-a,c-a
    N=np.cross(U,V)
    ro=np.concatenate((a,b,c))[:,None,:]
    rd=np.concatenate((b,c,a))[:,None,:]-ro
    h=np.cross(rd,V)
    den=(h*U).sum(-1)
    dt=ro-a
    q=np.cross(dt,U)
    with np.errstate(divide='ignore',invalid='ignore'):
        u=(dt*h).sum(-1)/den
        v=(rd*q).sum(-1)/den
        t=(V*q).sum(-1)/den
    eps=2.e-5
    with np.errstate(invalid="ignore"):good=(abs(den)>1e-10)&(u>eps)&(v>eps)&(u+v<1-eps)&(t>eps)&(t<1-eps)
    return [(i%len(p),j) for i,j in zip(*np.where(good))]
def general(name):
    pos,tex=load(name)
    edges=defaultdict(list)
    for i,face in enumerate(pos):
        p=list(map(tuple,face))
        for a,b in zip(p,p[1:]+p[:1]):edges[tuple(sorted([a,b]))].append((i,a<b))
    assert all(len(x)==1 or (len(x)==2 and x[0][1]!=x[1][1]) for x in edges.values())
    groups=list(range(len(pos)))
    for use in edges.values():
        if len(use)==2:
            j,k=[groups[i] for i,sign in use]
            groups=[k if h==j else h for h in groups]
    cross=intersections(pos)
    u=tex[:,1]-tex[:,0];v=tex[:,2]-tex[:,0]
    ar=np.abs(u[:,0]*v[:,1]-v[:,0]*u[:,1])
    print(name,len(pos),len(set(groups)),np.round(pos.min((0,1)),3),np.round(pos.max((0,1)),3),'cross',len(cross), 'uv0',np.where(ar<.01)[0])
    if cross:
        for a,b in cross[:5]:print(a,b,*(np.round(pos[i],3) for i in [a,b]))
    return len(pos),len(set(groups))
def angles(name):
    for view in [(0,0),(90,0),(180,0),(0,90),(25,25),(70,30),(35,-25)]:
        p=load(name)[0]
        v=p@camera(-np.array(direction(view)))
        size=np.ptp(v,axis=(0,1))[:2]
        if min(size)<1e-4:continue
        scale=255/max(size)
        w,h=(size*scale+20).astype(int)
        # use the same world-space centre for both LODs
        def img(p,uv):
            u=p@camera(-np.array(direction(view)))
            u[:,:,:2]=(u[:,:,:2]-(v.min((0,1))+v.max((0,1)))[:2]*.5)*scale+[w*.5,h*.5]
            out=np.zeros((h,w,3));d=np.full((h,w),1.e5)
            for a,b in zip(u,uv):tri(out,d,a,b,cull=False)
            return d<1.e4,np.mean(out[d<1.e4])
        x,a=img(*load(name));y,b=img(*load(name+'-far'))
        print('%3d/%2d %3d%% %3d %3d'%(*view,round(100*(x&y).sum()/(x|y).sum()),a,b),end='  ')
    print()
if __name__=='__main__':
    for p in parts:
        for name in (p,p+'-far'):general(name)
        if 'fast' not in sys.argv:angles(p)
