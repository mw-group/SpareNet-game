def clashes(Q,show=True):
    tree=mu.bvhtree.BVHTree.FromPolygons(Q,F,all_triangles=True)
    hits=sorted([(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a])&set(F[b])])
    bins=collections.defaultdict(list)
    for a,b in hits:bins[(tag[a],tag[b])].append((a,b))
    if show:
        for k,L in bins.items():
            def pr(f):return (UV[f].mean(0)*[100,1]).round(1).tolist()
            print('clash',*k,len(L),[(pr(a),pr(b)) for a,b in L[::max(1,len(L)//4)]])
    return len(hits)
clashes(P)
print('min edge',min(np.linalg.norm(P[a]-P[b]) for tri in F for a,b in zip(tri,np.roll(tri,1))))
def tiny():
    sh=set()
    for tri,k in zip(F,tag):
        for a,b in zip(tri,np.roll(tri,1)):
            if np.linalg.norm(P[a]-P[b])<4 and a<b:
                sh.add((k,str(P[a].round(1)),str(P[b].round(1))))
    print('tiny',len(sh),*sorted(sh)[:9])
tiny()
edges=np.unique(np.sort(np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1),axis=0)
short=edges[np.linalg.norm(P[edges[:,0]]-P[edges[:,1]],axis=1)<8]
print('edges <8',len(short),collections.Counter(int(round(p/20)*20) for p in P[short[:,0],2]))
