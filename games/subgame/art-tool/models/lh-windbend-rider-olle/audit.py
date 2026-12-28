import numpy as np
from form import *
from collections import defaultdict, Counter
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def trim():
    # Occlusion by other surfaces that always move together. Test near corners and centre
    C=np.array(V)
    rigid=defaultdict(list)
    for i,(k,f,us) in enumerate(F):
        bones={b for j in f for b in W[j]}
        if len(bones)==1:rigid[next(iter(bones))].append(i)
    kill=[]
    for bone,ids in rigid.items():
        if bone not in ('fork','head','frame'):continue
        tree=BVHTree.FromPolygons(C,[F[i][1] for i in ids],all_triangles=True)
        t=np.arange(86);z=(t+.5)/43-1;r=np.sqrt(1-z*z)
        probes=np.stack((r*np.cos(2.39996*t),r*np.sin(2.39996*t),z),axis=1)
        def hidden(i):
            p=C[F[i][1]]
            n=np.cross(p[1]-p[0],p[2]-p[0]);n/=np.linalg.norm(n)
            for l in (p.mean(axis=0),*p,*((p+np.roll(p,1,0))*.5)):
                q=Vector(.98*l+.02*p.mean(axis=0))
                for d in probes:
                    if abs(d@n)<.035:continue
                    if tree.ray_cast(q+Vector(d*.05),Vector(d),1800)[0] is None:return False
            return True
        kill.extend(i for i in ids if hidden(i))
    print('hidden',Counter(F[i][0] for i in kill))
    for i in sorted(kill,reverse=True):F.pop(i)
    used={k for k,_,_ in F}
    for key in list(S):
        if key not in used:del S[key]
def small():
    for k,f,u in F:
        for i,j in zip(f,f[1:]+f[:1]):
            if i<j and np.linalg.norm(V[j]-V[i])<8:print('shortedge',k,i,j,V[i].round(),V[j].round())
def parallel(tr):
    c=np.array(V)
    close=Counter()
    for i,(key,f,uv) in enumerate(F):
        a,b,d=c[f];n=Vector(np.cross(b-a,d-a)).normalized();m=Vector((a+b+d)/3)
        for corner in ((a+b+d)/3,a,b,d,(a+b)/2,(b+d)/2,(d+a)/2):
            m=Vector(corner*.8+(a+b+d)*(.2/3))
            for s in [-1,1]:
                pt,no,j,dis=tr.ray_cast(m+n*(s*.003),s*n,4)
                if j is not None and j!=i and n.dot(no)>.9:
                    print('parallel',i,key[0],j,F[j][0][0],round(dis,2),round(n.dot(no),2))
                    close[(key[0],F[j][0][0])]+=1
    print('close',close)
