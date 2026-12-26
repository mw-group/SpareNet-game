from actions import *
from mathutils.bvhtree import BVHTree
import collections
m1,m2=meshes
tris=np.vstack([m1.F,len(m1.V)+m2.F])
labels=np.hstack((m1.main,m2.main))
positions=np.vstack([m1.V,m2.V])
tag=[names[collections.Counter(labels[face]).most_common(1)[0][0]] for face in tris]
idp=np.unique(positions,axis=0,return_inverse=True)[1].ravel()
groups=[set(idp[tri]) for tri in tris]
def collisions(f,detail=False):
    p=np.vstack([m.skin(f) for m in meshes])
    tree=BVHTree.FromPolygons(p,tris,all_triangles=True)
    hits=collections.Counter()
    for i,j in tree.overlap(tree):
        if i>=j or not groups[i].isdisjoint(groups[j]):continue
        key=tuple(sorted((tag[i],tag[j])))
        hits[key]+=1
        if detail and hits[key]<4:
            print(key,p[tris[i]].mean(0).round(3),p[tris[j]].mean(0).round(3))
    return hits
def spans(times):
    l=[]
    for t in times:
        if l and t<=l[-1][1]+1:l[-1][1]=t
        else:l.append([t,t])
    return ' '.join(str(a) if b==a else '%s-%s'%(a,b) for a,b in l)
def scan(fn,step=1):
    for n,d in DUR.items():
        coll=collections.defaultdict(list)
        for t in np.arange(0,d+.01,step):
            for key,w in collisions(fn(n,t)).items():coll[key].append((t,w))
        print(n)
        for k,ts in sorted(coll.items()):
            print(' ',*k,spans([t for t,w in ts]),'max',max(w for t,w in ts))

# Label torso facets by the dominant skin influence. Proximal bones start
# inside the seamless body, so omit the socket where the surfaces join.
torso_tris=[tri for tri,b in zip(tris,tag) if b in ('spine','chest','neck','head')]
def trunk_rays(f):
    trunk=BVHTree.FromPolygons(meshes[0].skin(f),torso_tris,all_triangles=True)
    hits=[]
    for side in S:
        for p,q in [('arm','fore'),('fore','hand'),('leg','shin'),('shin','foot')]:
            a=f.d[p+side][0];b=f.d[q+side][0]
            if p in ('arm','leg'):a=mix(a,b,.27)
            if trunk.ray_cast(a,unit(b-a),np.linalg.norm(b-a))[0] is not None:hits.append(p+side)
    return hits
