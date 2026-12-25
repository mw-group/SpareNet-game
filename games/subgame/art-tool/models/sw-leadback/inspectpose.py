from mathutils import Vector
from moves import *
from sculpt import data
from mathutils.bvhtree import BVHTree
from collections import Counter
def apply(p,frame):
    P,N,F,A,G,uv,W=p
    matrices=(W@frame.palette().reshape(len(bones),12)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',matrices,np.column_stack((P,np.ones(len(P)))))
def collision(p,frame):
    P,N,F,A,G,uv,W=p
    xyz=apply(p,frame)
    tree=BVHTree.FromPolygons(xyz.tolist(),F.tolist(),all_triangles=True)
    hits=[tuple(sorted((int(G[i]),int(G[j])))) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    return tree,Counter(hits),xyz[:,2].min()
def validate(objects):
    a,b=map(data,objects)
    for n,seq in [('idle',[idle(i) for i in range(91)]),('walk',[walk(i) for i in np.arange(0,45.5,.5)])]+[(s,[study(s)]) for s in ('raise','bow','knee','belly','back')]:
        contact=Counter();h=Counter();err=Counter();low=0
        for i,f in enumerate(seq):
            u,coll,z=collision(a,f);v2,pairs,z2=collision(b,f)
            h|=coll;h|=pairs;low=min(low,z,z2)
            if n in ('raise','belly') and coll and i==0:
                for ii,jj in u.overlap(u):
                    if ii<jj and not set(a[2][ii])&set(a[2][jj]):
                        print(n,'collision',int(a[4][ii]),int(a[4][jj]),a[0][a[2][ii]].mean(0).round(3),a[0][a[2][jj]].mean(0).round(3))
            contact|=Counter((int(a[4][j]),int(b[4][k])) for j,k in u.overlap(v2)
                              if not any(np.array_equal(p,q) for p in a[0][a[2][j]] for q in b[0][b[2][k]]))
            for k,d in f.error.items():
                if d>.0001:err[k]=max(err[k],round(float(d),4))
        print(n,'cross',h,'load',contact,'low',round(float(low),4),'IK',err)
def tight(objects):
    P=[];F=[];N=[];G=[]
    for ob in objects:
        p,n,f,a,g,*_=data(ob)
        F.extend((f+len(P)).tolist());P.extend(p.tolist());N.extend(n.tolist());G.extend(g.tolist())
    tree=BVHTree.FromPolygons(P,F,all_triangles=True)
    adj=[set() for _ in P]
    for f in F:
        for i in f:adj[i].update(f)
    pairs=[]
    for i,p in enumerate(P):
        for co,n,j,d in tree.find_nearest_range(p,.006):
            if not adj[i].intersection(F[j]) and n@Vector(N[i])>.65:
                pairs.append((i,G[j],round(d,4),np.round(p,3)))
    print('near',len(pairs),pairs[:8])
def floor_test(objects):
    for name in ('raise','bow','belly','back','knee'):
        frame=study(name);print(name)
        for ob in objects:
            a=data(ob);p=apply(a,frame);F,G=a[2],a[4]
            print('bottom',ob.name,round(float(p[:,2].min()),4))
