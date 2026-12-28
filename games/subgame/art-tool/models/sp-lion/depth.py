from mathutils.bvhtree import BVHTree
def lump(t):
    for a in ('thumb','digits','ends'):
        if t.startswith(a):return t.replace(a,'arm')
    return {'back':'mane','inside':'face','keeper':'scarf','puff1':'mane','puff-1':'mane'}.get(t,str(t))
labels=[lump(t) for t in C]
idxs={t:np.nonzero(np.array(labels)==t)[0] for t in set(labels)}
vs={t:np.unique(F[f]).tolist() for t,f in idxs.items()}
FS=F.tolist()
def depth(p,eps=20,fit=False):
    p=p.tolist()
    tree=BVHTree.FromPolygons(p,FS,all_triangles=True)
    hit={tuple(sorted((labels[i],labels[j]))) for i,j in tree.overlap(tree) if i<j and labels[i]!=labels[j] and not set(FS[i]).intersection(FS[j])}
    grids={t:BVHTree.FromPolygons(p,[FS[i] for i in idxs[t]],all_triangles=True) for t in set(sum(hit,()))}
    results=[]
    v=Vector((.4474,.281,.849)); cache={}
    for a,b in sorted(hit):
        pairs=[]
        for u,t in [(a,b),(b,a)]:
            for i in vs[u]:
                q=Vector(p[i]);h,n,j,d=grids[t].find_nearest(q,135)
                if d==None or d<eps or n.dot(q-h)>-.4*d:continue
                if i not in cache:
                    pos=q+v*.06;covered=set();counts=collections.Counter()
                    for _ in range(24):
                        pt,nrm,idf,_=tree.ray_cast(pos,v)
                        if pt is None:break
                        counts[labels[idf]]+=1 if nrm.dot(v)>0 else -1
                        pos=pt+v*.06
                    first=sum(counts.values())
                    pos=q-v*.06;other=collections.Counter()
                    for _ in range(24):
                        pt,nrm,idf,_=tree.ray_cast(pos,-v)
                        if pt is None:break
                        other[labels[idf]]+=1 if nrm.dot(v)<0 else -1
                        pos=pt-v*.06
                    cache[i]=counts+other if first>0 and sum(other.values())>0 else {}
                if cache[i].get(t,0)<2:continue
                if fit:results.append((d,i,idxs[t][j],np.array((h-q).normalized())))
                else:pairs.append((round(d),u,i,t))
        if pairs:results.append(max(pairs))
    return results
if 'depth' in args and 'pose' in globals():
    for n,a in acts.items():
        r={}
        for fr in range(0,int(a.frame_range.y)+1,1 if "all" in args else 3):
            for d,u,i,t in depth(pose(n,fr)*1000):
                key='|'.join(sorted([u,t]));r[key]=max(r.get(key,(0,)),(d,fr,i))
        print('DEEP',n,r)
