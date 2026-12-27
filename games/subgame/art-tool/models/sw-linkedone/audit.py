from garment import *
from review import *
def uvcheck(m):
    T=m.uv
    area=np.linalg.det(T[:,1:]-T[:,:1])
    print('uv size',abs(area).sum()/2/512**2,'minimum',abs(area).min())
    lo=T.min(1);hi=T.max(1)
    i,j=np.where(np.triu(((lo[:,None]<hi-1e-6)&(lo<hi[:,None]-1e-6)).all(2),1))
    tri=np.concatenate([T[i],T[j]],axis=1)
    v1=np.concatenate([T[i]-np.roll(T[i],1,axis=1),T[j]-np.roll(T[j],1,axis=1)],axis=1)
    pro=tri@(v1[:,:,::-1]*[1,-1]).transpose(0,2,1)
    a,b=pro[:,:3],pro[:,3:]
    hit=~((a.max(1)<b.min(1)+1e-5)|(b.max(1)<a.min(1)+1e-5)).any(1)
    print('uv collisions',hit.sum())
    assert not hit.any()
def check(m):
    for n in ['curl','crawls','roll','lies','brace','reach']:
        last=0
        for t in np.arange(0,dur.get(n,1),.5):
            P=m.deform(pose(n,t));hit=contacts(P,m.F)
            if hit and len(hit)!=last:print(n,t,len(hit),*(m.F[i] for i in hit[0]))
            last=len(hit)
    A,B=np.unique(np.sort(np.stack([m.F,m.F[:,[1,2,0]]],axis=-1).reshape(-1,2)),axis=0).T
    d=np.linalg.norm(m.V[A]-m.V[B],axis=1)
    print('edges shorter than 12mm',[(int(a),int(b),round(float(x),2)) for a,b,x in zip(A,B,d) if x<12])
if __name__=='__main__':
    m=create()
    uvcheck(m);check(m)
