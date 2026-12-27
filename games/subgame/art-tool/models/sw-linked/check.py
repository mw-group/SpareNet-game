import numpy as np
from figure import *
from collections import Counter,defaultdict
def tris(m):
    f=[];tags=[]
    def score(a,b,c):
        v,w=m.v[b]-m.v[a],m.v[c]-m.v[a]
        return np.linalg.norm(np.cross(v,w))/(v@v+w@w+(v-w)@(v-w))
    for poly,tag in zip(m.f,m.tags):
        a=list(poly)
        while len(a)>3:
            if len(a)==4:
                i=int(min(score(a[0],a[1],a[2]),score(a[0],a[2],a[3]))>min(score(a[1],a[2],a[3]),score(a[1],a[3],a[0])))
            else:
                i=max(range(len(a)),key=lambda i:score(a[i-2],a[i-1],a[i]))-1
            f.append((a[i-1],a[i],a[(i+1)%len(a)]));tags.append(tag)
            del a[i]
        f.append(tuple(a));tags.append(tag)
    f=np.array(f)
    edge=defaultdict(list)
    for i,p in enumerate(f):
        for x,y in zip(p,np.roll(p,1)):edge[min(x,y),max(x,y)].append((i,x<y))
    print('nonmanifold',sum(len(a)!=2 for a in edge.values()))
    fixed={0};q=[0]
    for i in q:
        p=f[i]
        for x,y in zip(p,np.roll(p,1)):
            for k,o in edge[min(x,y),max(x,y)]:
                if k not in fixed:
                    if o==(x<y):f[k]=f[k,::-1]
                    fixed.add(k);q.append(k)
    assert len(fixed)==len(f)
    if np.linalg.det(m.v[f]).sum()<0:f=f[:,::-1]
    return f,np.array(tags)
def cross(v,f,t,brief=0):
    T=v[f];mi=T.min(1);ma=T.max(1)
    P=[]
    for i in range(0,len(f),120):
        a,b=np.nonzero(((mi[i:i+120,None]<=ma[None])&(ma[i:i+120,None]>=mi[None])).all(-1))
        a+=i;P.extend(zip(a[a<b],b[a<b]))
    a,b=np.array(P).T;separate=~(f[a,:,None]==f[b,None,:]).any((1,2));a=a[separate];b=b[separate]
    def hits(A,B):
        hit=np.zeros(len(A),bool)
        def dot(x,y):return (x*y).sum(-1)
        e1=B[:,1]-B[:,0];e2=B[:,2]-B[:,0]
        for k in range(3):
            D=A[:,k]-A[:,k-1];s=A[:,k-1]-B[:,0]
            p=np.cross(D,e2);q=np.cross(s,e1)
            den=dot(p,e1);den[abs(den)<1e-12]=1e6
            u=dot(s,p)/den;w=dot(D,q)/den;r=dot(e2,q)/den
            hit|=(u>=0)&(w>=0)&(u+w<=1)&(r>1e-9)&(r<1-1e-9)
        return hit
    h=hits(T[a],T[b])|hits(T[b],T[a])
    print('hits',sum(h),Counter((t[x].item(),t[y].item()) for x,y in zip(a[h],b[h])))
    if not brief:
        for x,y in list(zip(a[h],b[h]))[:30]:
            print(t[x],t[y],f[x],f[y],T[x].mean(0).round(3),T[y].mean(0).round(3))
    return h.sum()
def inspect():
    U,L=build()
    f,a=tris(U);g,b=tris(L)
    v=np.vstack((U.v,L.v));f=np.vstack((f,g+len(U.v)));tags=np.r_[a,b]
    print(v.min(0),v.max(0))
    cross(v,f,tags)
    edges=np.linalg.norm(v[f[:,[1,2,0]]]-v[f],axis=-1);print('edges',edges.min(),(edges<.012).sum())
    return v,f,tags
if __name__=='__main__':inspect()
