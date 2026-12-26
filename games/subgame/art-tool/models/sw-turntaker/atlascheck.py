"""Measure patch separation and inked area on the actual GLB."""
from review import *
from collections import defaultdict
def uvcheck(g):
    T=np.concatenate([ob[2] for ob in g.chars.values()]).astype(float)
    tri={};groups=list(range(len(T)))
    def source(a):
        while a!=groups[a]:a=groups[a]
        return a
    for i,t in enumerate(T):
        for j in range(3):
            k=tuple(sorted((tuple(t[j]),tuple(t[j-1]))))
            if k in tri:groups[source(i)]=source(tri[k])
            else:tri[k]=i
    groups=np.array([source(i) for i in groups])
    a,b,c=T.transpose(1,0,2)
    def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
    area=abs(cross(b-a,c-a))*.5
    print(len(np.unique(groups)),'UV charts, area',round(area.sum()/1024**2,4))
    mi=T.min(1);ma=T.max(1)
    pairs=[]
    for i in range(0,len(T),256):
        u=mi[i:i+256];v=ma[i:i+256]
        q=np.where((mi[None,:,0]<v[:,None,0]+15)&(mi[None,:,1]<v[:,None,1]+15)&(ma[None,:,0]>u[:,None,0]-15)&(ma[None,:,1]>u[:,None,1]-15))
        pairs.extend(zip(q[0]+i,q[1]))
    i,j=np.array(pairs).T
    p=T[i];q=T[j];a=q[:,None,:,:];u=np.roll(a,-1,2)-a;v=p[:,:,None,:]-a
    d=(u*v).sum(3)/(u*u).sum(3)
    distance=np.linalg.norm(v-np.clip(d,0,1)[:,:,:,None]*u,axis=3).min((1,2))
    # SAT including shared edges and touching corners
    n=np.concatenate([p-np.roll(p,1,1),q-np.roll(q,1,1)],axis=1)
    l=cross(n[:,:,None,:],p[:,None,:,:]);r=cross(n[:,:,None,:],q[:,None,:,:])
    gap=np.maximum(l.min(2)-r.max(2),r.min(2)-l.max(2)).max(1)
    hits=(gap<-.00001)&(i<j)
    print('overlaps',hits.sum(),list(zip(i[hits],j[hits]))[:3])
    dif=groups[i]!=groups[j]
    print('island margin',distance[dif].min())
    if (dif&(distance<7.999)).any():
        select=np.where(dif&(distance<7.999))[0][0]
        print('near',p[select],q[select])
    return hits.sum(),distance[dif].min()
if __name__=="__main__":uvcheck(File())
