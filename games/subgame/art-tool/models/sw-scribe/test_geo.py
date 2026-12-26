from mathutils.bvhtree import BVHTree
from collections import Counter
from meshwork import *
def examine(ms,kind,frame):
    points=[m.posed(frame) if frame else m.bind[:,:3] for m in ms]
    bvh=[BVHTree.FromPolygons(V.tolist(),m.T.tolist(),all_triangles=True) for V,m in zip(points,ms)]
    for u,tree in enumerate(bvh):
        for v in range(u,len(bvh)):
            m,n=ms[u],ms[v]
            hits=[(i,j) for i,j in tree.overlap(bvh[v]) if v!=u or i<j and not set(m.T[i])&set(m.T[j])]
            if hits:
                print(kind,u,v,len(hits),Counter(tuple(sorted((str(m.tag[i]),str(n.tag[j])))) for i,j in hits).most_common(50 if kind=="read" else 4))
def sweep(ms):
    m,d,b=ms
    for name,count in dur.items():
        errors={}
        for t in range(0,count+1,1):
            f=pose(name,t);ps=[x.posed(f) for x in ms]
            trees=[BVHTree.FromPolygons(v.tolist(),x.T.tolist(),all_triangles=True) for x,v in zip(ms,ps)]
            def record(key):errors.setdefault(key,set()).add(t)
            for a in range(2):
                for z in range(a+1,3):
                    for i,j in trees[a].overlap(trees[z]):
                        record(ms[a].tag[i]+' '+ms[z].tag[j])
            for i,j in trees[0].overlap(trees[0]):
                if i>=j or len(set(m.T[i])&set(m.T[j])):continue
                k,q=sorted([str(m.tag[i]),str(m.tag[j])])
                if 'page' in (k,q):record(k+' '+q)
        print('CONTACTS',name,[(k,min(t),max(t),len(t)) for k,t in errors.items()])
def tight(ms,talk=True):
    for m in ms:
        V=m.V if talk else m.bind[:,:3]
        b=BVHTree.FromPolygons(V.tolist(),m.T.tolist(),all_triangles=True)
        adj=[set() for _ in V];tag=['']*len(V)
        N=normals(m,V)
        for k,t in zip(m.tag,m.T):
            for j in t:adj[j].update(t);tag[j]=str(k)
        pairs=[]
        for j,v in enumerate(V):
            for p,n,i,d in b.find_nearest_range(v,6):
                if n.dot(N[j])<.65 or adj[j]&set(m.T[i]):continue
                pairs.append((tag[j],str(m.tag[i]),round(d,2)))
        print('tight',m.name,len(pairs),Counter(p[:2] for p in pairs).most_common(18))
def contact_detail(ms):
    m,d,b=ms
    for n,t in [('talk',0),('talk',57),('stay',66),('read',35),('read',42),('read',51)]:
        f=pose(n,t);v=m.posed(f)
        page=BVHTree.FromPolygons(v.tolist(),m.T[np.array(m.tag)=='page'].tolist(),all_triangles=True)
        reed=BVHTree.FromPolygons(b.posed(f).tolist(),b.T.tolist(),all_triangles=True)
        print(n,t,'page,reed gap',[(k,*[round(min(p.find_nearest(v[j])[3] for j in np.unique(m.T[np.array(m.tag)==k])),2) for p in [page,reed]]) for k in ['digitR0','digitR1','thumbR','digitL0','thumbL']])
