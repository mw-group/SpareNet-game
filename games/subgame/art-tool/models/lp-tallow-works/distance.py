"""Find closely spaced co-facing triangles on disjoint surface patches."""
from inspectset import *
def dot(a,b):return (a*b).sum(-1)
def norm2(a):return dot(a,a)
def proximity(p,limit=.005):
    # reject on axis bounds, then closest vertex to face and edge to edge
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    n/=np.linalg.norm(n,axis=1)[:,None]
    mins,maxs=p.min(1),p.max(1)
    ids=[]
    for offset in range(0,len(p),128):
        a=mins[offset:offset+128];b=maxs[offset:offset+128]
        mask=np.ones((len(a),len(p)),bool)
        for j in range(3):
            mask&=(a[:,None,j]-limit<maxs[None,:,j]) & (b[:,None,j]+limit>mins[None,:,j])
        i,j=np.where(mask);i+=offset
        msk=(i<j)&(dot(n[i],n[j])>.85)
        ids.extend(zip(i[msk],j[msk]))
    I,J=np.asarray(ids).T
    a,b=p[I],p[J]
    ok=~np.any(np.all(a[:,:,None]==b[:,None,:],axis=-1),axis=(1,2))
    I,J=I[ok],J[ok]
    a,b=p[I],p[J]
    d=np.full(len(a),np.inf)
    for u,v,k in [(a,b,n[J]),(b,a,n[I])]:
        for x in u.transpose(1,0,2):
            plane=dot(k,x-v[:,0]);inside=np.ones(len(v),bool)
            for i in range(3):
                C=v[:,i-1];V=v[:,i]-C
                inside &= dot(np.cross(V,x-C),k)>=0
                t=(dot(x-C,V)/norm2(V)).clip(0,1)
                d=np.minimum(d,norm2(x-C-t[:,None]*V))
            d=np.minimum(d,np.where(inside,plane*plane,np.inf))
    for i in range(3):
        for j in range(3):
            w=a[:,i]-b[:,j]
            u=a[:,i-1]-a[:,i];v=b[:,j-1]-b[:,j]
            A=dot(u,u);B=dot(v,v);C=dot(u,v);D=dot(u,w);E=dot(v,w)
            F=A*B-C*C; valid=F>1e-16
            s=(C*E-B*D)/np.where(valid,F,1)
            t=(A*E-C*D)/np.where(valid,F,1)
            valid&=(s>0)&(s<1)&(t>0)&(t<1)
            d=np.minimum(d,np.where(valid,norm2(w+s[:,None]*u-t[:,None]*v),np.inf))
    bad=np.where(d<limit**2)[0]
    return [(math.sqrt(d[i]),a[i],b[i]) for i in bad]
if __name__=='__main__':
 for tag in names:
    items,_,_=load('out/p-'+tag+'.glb')
    p=np.concatenate([v[f] for *_,v,f,uv in items]).astype(float)
    bad=proximity(p)
    print(tag,len(bad))
    for z,a,b in bad[:3]:print(round(z*1000,3),a.round(4),b.round(4))
