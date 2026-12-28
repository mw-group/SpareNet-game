from mathutils.bvhtree import BVHTree
import numpy as np
def check(name,ob):
    mesh=ob.data
    pts=[v.co.copy()*1000 for v in mesh.vertices]
    idx=[list(t.vertices) for t in mesh.loop_triangles]
    tree=BVHTree.FromPolygons(pts,idx,all_triangles=True)
    overlaps=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(idx[i])&set(idx[j])]
    short=[]; zero=[]; edges={}
    for i,t in enumerate(idx):
        a,b,c=[pts[k] for k in t]
        if (b-a).cross(c-a).length<.05:zero.append(i)
        for j,k in zip(t,t[1:]+t[:1]):
            if (pts[j]-pts[k]).length<9.98:short.append([j,k])
            edges.setdefault(tuple(sorted([j,k])),[]).append(i)
    def tri(i):return (idx[i],list(map(round,np.mean([pts[j] for j in idx[i]],axis=0))))
    shells=[]
    for t in idx:
        a=set(t)
        for sub in shells[:]:
            if a&sub:
                a.update(sub)
                shells.remove(sub)
        shells.append(a)
    volumes=[]
    for sub in shells:
        conn=[t for t in idx if t[0] in sub]
        v=sum(pts[i].cross(pts[j]).dot(pts[k]) for i,j,k in conn)/6e6
        volumes.append((min(sub),round(v,2)))
    print(name,'bad edges',len([d for d in edges.values() if len(d)!=2]),'short',len(short),short[:3],'zero',len(zero),zero[:5],'vol',volumes,'overlaps',len(overlaps),[(tri(i),tri(j)) for i,j in overlaps[:3]])
    assert not (overlaps or short or zero) and all(v>0 for _,v in volumes)
    assert all(len(ts)==2 for ts in edges.values()) and len(shells)==1

def vdot(a,b):return (a*b).sum(-1)
def nearest(a,b):
    # point-triangle and edge-edge region tests for triangles without a common vertex
    d=np.full((len(a),),1.e9)
    for p,tri in [(a,b),(b,a)]:
        t=tri[:,0]
        x=tri[:,1]-t;y=tri[:,2]-t
        n=np.cross(x,y)
        k=vdot(n,n)
        for i in range(3):
            s=p[:,i]-t
            u=vdot(np.cross(s,y),n)/k
            v=vdot(np.cross(x,s),n)/k
            mask=(u>=0)&(v>=0)&(u+v<=1)
            d=np.minimum(d,np.where(mask,vdot(s,n)**2/k,1.e9))
            for j in range(3):
                e=tri[:,j-1]-tri[:,j]
                q=p[:,i]-tri[:,j]
                h=q-e*np.clip(vdot(q,e)/vdot(e,e),0,1)[:,None]
                d=np.minimum(d,vdot(h,h))
    for i in range(3):
        for j in range(3):
            u=a[:,i-1]-a[:,i];v=b[:,j-1]-b[:,j];q=b[:,j]-a[:,i]
            n=np.cross(u,v);k=vdot(n,n)
            m=vdot(np.cross(q,v),n);h=vdot(np.cross(q,u),n)
            ok=(m>0)&(h>0)&(m<k)&(h<k)
            d=np.minimum(d,np.where(ok,vdot(q,n)**2/np.maximum(k,1e-20),1.e9))
    return d**.5

def clearance(vp,idx):
    # spatially disjoint triangle pairs with no shared vertex
    tri=1000*vp[idx].astype('d')
    lo=tri.min(1)
    hi=tri.max(1)
    hit=np.all(lo[:,None]-hi<5,axis=2)
    i,j=np.where(np.triu(hit&hit.T,1))
    ok=~np.any(idx[i,:,None]==idx[j,None,:],axis=(1,2))
    d=nearest(tri[i[ok]],tri[j[ok]])
    assert not np.any(d<5),d.min()
