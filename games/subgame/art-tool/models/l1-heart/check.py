import numpy as np
from collections import Counter
from forms import *
def diagnose(ms):
    p=[]; f=[];uv=[]
    for m in ms:
        print(m.name,len(m.f),np.min(m.p,axis=0),np.max(m.p,axis=0))
        f.extend(np.array(m.f)+len(p))
        p.extend(m.p);uv.extend(m.uv)
    p=np.asarray(p);f=np.asarray(f);uv=np.asarray(uv)
    ee=Counter((a,b) for t in f for a,b in zip(t,np.roll(t,-1)))
    print('Nonmanifold directed edges',sum(i>1 for i in ee.values()),'Open edges',sum((b,a) not in ee for a,b in ee))
    a,b,c=p[f].transpose(1,0,2)
    d,e,g=uv.transpose(1,0,2)
    cp=np.cross(b-a,c-a); area=np.linalg.norm(cp,axis=1)*.5
    du=e-d; dv=g-d
    uva=abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])*.5
    print('min area',area.min(),'min uv',uva.min(),'deg',np.where(uva<.005)[0][:35],'min edge',min(np.linalg.norm(p[i]-p[j]) for i,j in ee))
    es=np.array([(i,j) for i,j in ee if i<j or (j,i) not in ee])
    v,w=p[es].transpose(1,0,2)
    lo=np.min(p[f],axis=1)
    hi=np.max(p[f],axis=1)
    i,j=np.where(np.all((lo[:,None,:]<np.maximum(v,w)[None,:,:])&(hi[:,None,:]>np.minimum(v,w)[None,:,:]),axis=2))
    d=w[j]-v[j];u=b[i]-a[i];q=c[i]-a[i];orig=v[j]-a[i]
    perp=np.cross(d,q); h=np.cross(orig,u)
    dot=lambda a,b:np.einsum('ij,ij->i',a,b)
    k=dot(u,perp)
    valid=abs(k)>1e-10;k[~valid]=1
    au=dot(orig,perp)/k;av=dot(d,h)/k;at=dot(q,h)/k
    hit=valid&(au>1e-7)&(av>1e-7)&(au+av<.9999999)&(at>1e-7)&(at<.9999999)
    print('intersecting',len(i[hit]),'pairs')
    assert not hit.any() and area.min()>1e-10 and uva.min()>1e-6
if __name__=='__main__':
    diagnose([ribs(),post()])
    diagnose([distant(ribs())]);diagnose([bird()]);diagnose([wing()])
