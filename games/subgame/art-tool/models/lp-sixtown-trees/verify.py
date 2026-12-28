from mathutils.bvhtree import BVHTree
import numpy as np
from collections import defaultdict

def adjacency(f):
    edges=defaultdict(list)
    for j,face in enumerate(f):
        for i,a in enumerate(face):
            b=face[i-1]
            edges[min(a,b),max(a,b)].append((j,a<b))
    adj=defaultdict(list)
    for edge,faces in edges.items():
        if len(faces)==2:
            (j,first),(k,second)=faces
            adj[j].append((k,first==second))
            adj[k].append((j,first==second))
    orient=np.zeros(len(f),int)
    groups=[]
    for i in range(len(f)):
        if orient[i]:continue
        group=[i]
        orient[i]=1
        for j in group:
            for k,rev in adj[j]:
                sign=-orient[j] if rev else orient[j]
                if not orient[k]:
                    orient[k]=sign
                    group.append(k)
                else:assert orient[k]==sign
        groups.append(group)
    return edges,groups,orient
def orient(m):
    edges,groups,s=adjacency(m.faces)
    assert all(len(a)==2 for a in edges.values()),[e for e,l in edges.items() if len(l)!=2][:10]
    vol=np.linalg.det(m.v[m.faces])
    for g in groups:
        if vol[g]@s[g]<0:s[g]*=-1
    mask=s<0
    m.faces[mask]=m.faces[mask,::-1]
    m.uv[mask]=m.uv[mask,::-1]
    return len(groups)

def intersect(m,uv=False,epsilon=0):
    if uv:
        q=m.uv
        # Exclude mere edge and corner contacts
        q=q*.999+q.mean(1)[:,None,:]*.001
        v=np.column_stack((q.reshape(-1,2),np.zeros(q.shape[0]*3)))*1024
        f=np.arange(len(v)).reshape(-1,3)
    else:
        v=m.v;f=m.faces
    tree=BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True,epsilon=epsilon)
    pairs=[(a,b) for a,b in tree.overlap(tree) if a<b and (uv or set(f[a]).isdisjoint(f[b]))]
    return pairs
def audit(m,key):
    f=m.faces;v=m.v;p=v[f]
    q=m.uv*1024
    e=np.linalg.norm(p-np.roll(p,1,1),axis=-1)
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    a=np.linalg.norm(n,axis=1)
    n=n/a[:,None]
    uvarea=np.linalg.det(q[:,1:]-q[:,:1])
    shells=orient(m)
    if e.min()<.0102:print(key,'short', np.unique(np.round(np.stack((p,np.roll(p,1,1)),axis=2)[e<.0102],4),axis=0)[:8])
    overlaps=intersect(m);bad=intersect(m,True)
    closed=intersect(m,False,.0025)
    print(key,len(f),'shells',shells,'min edges',round(e.min(),6),'areas',round(a.min()/2,8),'thin',np.sum(e<.01),
          'uv',round(abs(uvarea).min(),3),'penetrations',len(overlaps),'uv overlaps',len(bad),'candidates',len(closed))
    for pair in overlaps[:3]:
        print('contact',pair, f[list(pair)],p[list(pair)].mean(1).round(3))
    for pair in bad[:2]:print('UV',pair,q[list(pair)].round(1))
    if closed:print('near',closed[:3])
    print('uv coverage',abs(uvarea).sum()/2/1024**2)

def clearance(m):
    # Exact minimum over nonincident triangle pairs with like-facing normals,
    # after an expanded bounding-box test. Distances are measured in metres.
    v=m.v[m.faces]
    n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    lo,hi=v.min(1),v.max(1)
    limit=.005
    pairs=[]
    for i in range(len(v)):
        j=np.nonzero(np.all((lo[i]-hi[i+1:]<limit)&(lo[i+1:]-hi[i]<limit),axis=1))[0]+i+1
        pairs.extend((i,k) for k in j if n[i]@n[k]>0 and not np.isin(m.faces[i],m.faces[k]).any())
    if not pairs:return
    a,b=np.array(pairs).T
    t,u=v[a],v[b]
    def dot(x,y):return np.sum(x*y,axis=-1)
    def close(d):return np.max(np.abs(d),axis=-1)<limit
    def check(d,valid):
        mask=valid&close(d)&(dot(d,d)<limit**2)
        if mask.any():
            j=np.nonzero(mask)[0][0]
            raise ValueError((a[j],b[j],d[j],v[[a[j],b[j]]]))
    def points(T,U):
        normal=np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0])
        for p in T.transpose(1,0,2):
            inside=np.ones(len(T),bool)
            for j in range(3):
                x,y=U[:,j-1],U[:,j]
                e=y-x
                w=np.clip(dot(p-x,e)/dot(e,e),0,1)
                check(p-x-w[:,None]*e,True)
                inside&=dot(np.cross(e,p-x),normal)>=0
            check(normal*(dot(p-U[:,0],normal)/dot(normal,normal))[:,None],inside)
    points(t,u);points(u,t)
    for i in range(3):
        for j in range(3):
            e=t[:,i]-t[:,i-1];f=u[:,j]-u[:,j-1];delta=u[:,j-1]-t[:,i-1]
            x=np.cross(e,f);den=dot(x,x)
            l=dot(np.cross(delta,f),x)
            r=dot(np.cross(delta,e),x)
            use=(den>1e-23)&(l>=0)&(l<=den)&(r>=0)&(r<=den)
            check(x*(dot(x,delta)/np.maximum(den,1e-23))[:,None],use)
