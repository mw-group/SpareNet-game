import numpy as np
def close(pos,tris,mm=4.):
    t=np.asarray(tris);P=np.asarray(pos)*1000
    a,b,c=P[t].transpose(1,0,2)
    N=np.cross(b-a,c-a)
    N/=np.linalg.norm(N,axis=1)[:,None]
    vin=np.zeros_like(P)
    for u in t.T:np.add.at(vin,u,N)
    vin/=np.linalg.norm(vin,axis=1)[:,None]
    sel=True
    for x,lo,hi in zip(P.T,P[t].min(axis=1).T,P[t].max(axis=1).T):
        sel=sel&((x[:,None]>lo-mm)&(x[:,None]<hi+mm))
    i,j=np.where(sel)
    sel=~(t[j]==i[:,None]).any(axis=1)
    i=i[sel];j=j[sel]
    def dot(a,b):return (a*b).sum(axis=1)
    inside=True;d=1.e6
    for k in range(3):
        A=P[t[j,k]];D=P[t[j,k-1]]-A
        R=P[i]-A
        pt=(dot(R,D)/dot(D,D)).clip(0,1)
        d=np.minimum(d,np.linalg.norm(R-pt[:,None]*D,axis=-1))
        inside=inside & (dot(N[j],np.cross(D,R))<0)
    d=np.where(inside,abs(dot(R,N[j])),d)
    hits=np.where(d<mm)[0]
    for k in sorted(hits,key=lambda a:d[a])[:60]:
        print('%4d [%4d,%4d,%4d]  %4.1f   %4.2f %s'%(i[k],*t[j[k]],d[k],vin[i[k]]@N[j[k]],P[i[k]].astype(int)))
    print('close',len(hits))
if __name__=='__main__':
    import form as f
    close(f.P,[(face[0],face[i],face[i+1]) for face in f.F for i in range(1,len(face)-1)])
