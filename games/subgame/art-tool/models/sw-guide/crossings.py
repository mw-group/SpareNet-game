"""Fast local broad-phase diagnostic while adjusting the sleeve patterns."""
from guide import *
from collections import Counter
def intersect(P,Q):
    def edges(A,B):
        orig=A.reshape(-1,3)
        d=(np.roll(A,1,axis=1)-A).reshape(-1,3)
        a,b,c=np.repeat(B,3,axis=0).transpose(1,0,2)
        e=b-a;f=c-a
        h=np.cross(d,f)
        dot=lambda a,b:np.einsum('ij,ij->i',a,b)
        det=dot(e,h)
        good=np.abs(det)>1e-9
        det[~good]=1.
        u=dot(orig-a,h)/det
        q=np.cross(orig-a,e)
        v=dot(d,q)/det
        t=dot(f,q)/det
        return (good&(u>=0)&(v>=0)&(u+v<=1)&(t>=0)&(t<=1)).reshape(-1,3).any(1)
    return edges(P,Q)|edges(Q,P)
def collisions(m,p,sub=None):
    F=np.asarray(m.f)
    tr=p[F]
    low,hi=tr.min(1),tr.max(1)
    out=[]
    if sub is None:sub=np.arange(len(F))
    for i in sub:
        q=np.where((low[:,0]<hi[i,0])&(hi[:,0]>low[i,0])&(low[:,1]<hi[i,1])&(hi[:,1]>low[i,1])&(low[:,2]<hi[i,2])&(hi[:,2]>low[i,2]))[0]
        if len(q):out.extend((min(i,j),max(i,j)) for j in q if i!=j)
    a,b=np.unique(np.asarray(out),axis=0).T
    cond=~(F[a,:,None]==F[b,None,:]).any((1,2))
    a,b=a[cond],b[cond]
    hit=intersect(tr[a],tr[b])
    return list(zip(a[hit],b[hit]))
def report(ms):
    m=ms[0]
    tags=np.array(m.tags)
    def lab(i):
        if i in index:return index[i]
        return i
    index={}
    for k in sides:
        for j,r in enumerate(m.sleeves[k]+[m.wrist[k]]):
            for ix,a in enumerate(r):index[a[0]]=f'{k}.{j}.{ix}'
    for name in ['rest','lamp','give','stand','closed']:
        p=pose(name).skin(m)
        sel=np.where((tags=='sleeve')|(tags=='sash')|((tags=='face')&(name=='closed')))[0]
        hits=collisions(m,p,sel)
        print(name,Counter((tags[i],tags[j]) for i,j in hits))
        with open('tmp/tag'+name,'w') as fp:
            for i,j in hits:print(m.tags[i],m.tags[j],*[list(map(lab,m.f[t])) for t in (i,j)],p[m.f[i]].mean(0).astype(int),file=fp)
if __name__=='__main__':report(sculpt())
