"""Triangle clearances on the GLB after welding UV duplicates, in metres."""
import numpy as np

def dot(a,b):return np.sum(a*b,axis=-1)
def length2(a):return dot(a,a)
def offset_to_triangle(points,tri):
    """Distances to the face interior. Edges are included in the segment test."""
    a,b,c=tri.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    r=points-a[:,None,:]
    rr=dot(n[:,None,:],r)**2/length2(n)[:,None]
    for i in range(3):
        t=tri[:,i]
        delta=tri[:,(i+1)%3]-t
        to=points-t[:,None,:]
        rr=np.where(dot(np.cross(n,delta)[:,None,:],to)>=0,rr,np.inf)
    return rr.min(axis=1)
def segments(a,u,b,v):
    w=a-b
    A,B,C,D,E=dot(u,u),dot(u,v),dot(v,v),dot(u,w),dot(v,w)
    den=A*C-B*B
    s=np.clip((B*E-C*D)/np.maximum(den,1e-30),0,1)
    t=np.clip((B*s+E)/C,0,1)
    s=np.clip((B*t-D)/A,0,1)
    return length2(w+s[:,None]*u-t[:,None]*v)
def check_distance(xyz,tri):
    p=xyz[tri].astype('d')
    lo,hi=p.min(1),p.max(1)
    near=np.zeros((len(p),len(p)),dtype=bool)
    for j in range(3):near|=lo[:,j,None]>(hi[:,j]+.015)
    i,j=np.where(np.triu(~(near|near.T),1))
    mask=~(tri[i,:,None]==tri[j,None,:]).any(axis=(1,2))
    i,j=i[mask],j[mask]
    a,b=p[i],p[j]
    shortest=np.minimum(offset_to_triangle(a,b),offset_to_triangle(b,a))
    for u in range(3):
        for v in range(3):
            d=segments(a[:,u],a[:,(u+1)%3]-a[:,u],b[:,v],b[:,(v+1)%3]-b[:,v])
            shortest=np.minimum(shortest,d)
    distance=np.sqrt(shortest)
    m=np.argmin(distance)
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    bad=(distance<.005)&(dot(normal[i],normal[j])>0)
    print('clearance',distance[m],np.count_nonzero(bad),'too near')
    if np.any(bad):print('closest faces',a[m],b[m])
    assert not np.any(bad)
    return float(distance[m])
