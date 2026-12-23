"""Minimum clearance for nonincident triangles on the same side of the mesh."""
import numpy as np
def clearance(meshes):
    positions=[];faces=[]
    for m in meshes:
        faces.extend(np.array(m.f)+len(positions));positions.extend(m.p)
    f=np.array(faces);p=np.array(positions,dtype=float)[f]
    dot=lambda x,y:np.sum(x*y,axis=-1)
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    low=p.min(axis=1);high=p.max(axis=1)
    a,b=np.where(np.triu(np.all((high[:,None]+.01>low)&(low[:,None]-.01<high),axis=-1),k=1))
    keep=(dot(n[a],n[b])>.0)&~np.any(f[a,:,None]==f[b,None,:],axis=(1,2))
    a,b=a[keep],b[keep]
    if not len(a):return
    dist=np.full(len(a),1.)
    for x,y in ((a,b),(b,a)):
        t=p[y];u=t[:,1]-t[:,0];v=t[:,2]-t[:,0];w=n[y]
        for j in range(3):
            r=p[x,j]-t[:,0]
            h=dot(np.cross(r,v),w)/dot(np.cross(u,v),w)
            k=dot(np.cross(u,r),w)/dot(np.cross(u,v),w)
            ok=(h>=0)&(k>=0)&(h+k<=1)
            dist=np.minimum(dist,np.where(ok,abs(dot(r,w)),1.))
    for i in range(3):
        for j in range(3):
            u=p[a,i]-p[a,i-1];v=p[b,j]-p[b,j-1];r=p[a,i-1]-p[b,j-1]
            d,e,g,t,h=dot(u,u),dot(u,v),dot(v,v),dot(u,r),dot(v,r)
            lo=lambda z:np.clip(z,0.,1.)
            la=lo((e*h-g*t)/np.maximum(d*g-e*e,1e-18))
            lb=lo((la*e+h)/g);la=lo((lb*e-t)/d)
            dist=np.minimum(dist,np.linalg.norm(r+la[:,None]*u-lb[:,None]*v,axis=1))
    print('Nonadjacent triangle pairs within 1 cm with normals in the same hemisphere',sum(dist<.009999))
    for k in np.flatnonzero(dist<.009999)[:6]:
        print(a[k],b[k],dist[k],dot(n[a[k]],n[b[k]]),p[a[k]].mean(0),p[b[k]].mean(0))
    assert dist.min()>=.009999
if __name__=='__main__':
    from forms import ribs,post,bird,wing,distant
    for ms in [[ribs(),post()],[distant(ribs())],[bird()],[wing()]]:clearance(ms)
