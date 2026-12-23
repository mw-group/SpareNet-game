# Weld short residual cuts at the nape, remove duplicate facets and relax
# any folded triangles at the boundaries of swept sections.
from mathutils.bvhtree import BVHTree
def cleanup():
    global V,W,F,UV,tag,lights
    for _ in range(6):
        prev=len(V)
        edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
        remap={}
        adj=defaultdict(set)
        for a,b in edges:adj[a].add(b);adj[b].add(a)
        locked=set()
        for (a,b),d in edges.items():
            if min(a,b)<3000:continue
            diff=Vector(V[a])-Vector(V[b])
            if a in locked or b in locked:continue
            if (diff.length<2.9 and len(adj[a]&adj[b])==2 and len(adj[a]|adj[b])>4) or d>2:
                locked.update(adj[a]|adj[b])
                i,j=a,b
                while i in remap:i=remap[i]
                while j in remap:j=remap[j]
                if i!=j:remap[max(i,j)]=min(i,j)
        def root(k):
            while k in remap:k=remap[k]
            return k
        ff=[tuple(root(i) for i in f) for f in F]
        dup=Counter(tuple(sorted(f)) for f in ff)
        good=[j for j,f in enumerate(ff) if len(f)==len(set(f)) and dup[tuple(sorted(f))]==1]
        live=sorted(set(i for j in good for i in ff[j]))
        mp={k:i for i,k in enumerate(live)}
        F=[tuple(mp[i] for i in ff[j]) for j in good]; V=[V[i] for i in live];W=[W[i] for i in live]
        UV=[UV[j] for j in good];tag=[tag[j] for j in good];lights=[lights[j] for j in good]
        if len(V)==prev:break
    # Keep the guide continuous across collapsed edges.
    samples=defaultdict(list)
    for ids,coords,key in zip(F,UV,tag):
        if key.startswith(('lock','moon','face','ear','crown','part')):
            for i,u in zip(ids,coords):
                samples[(key,i,u[0]>.5)].append(u)
    for k in samples:samples[k]=np.mean(samples[k],axis=0)
    for j,(ids,coords,key) in enumerate(zip(F,UV,tag)):
        if key.startswith(('lock','moon','face','ear','crown','part')):
            UV[j]=[samples[key,i,u[0]>.5] for i,u in zip(ids,coords)]
    near=defaultdict(set)
    for f in F:
        for i in f:near[i].update(f)
    for _ in range(9):
        tree=BVHTree.FromPolygons(V,F)
        affected=set()
        for i,j in tree.overlap(tree):
            if i>=j or not set(F[i]).isdisjoint(F[j]):continue
            if min(F[i]+F[j])>=3000:affected.update(F[i]+F[j])
        if not affected:break
        changes={i:np.mean([V[q] for q in near[i]],0)*.36+np.asarray(V[i])*.64 for i in affected}
        for i,q in changes.items():V[i]=tuple(q)
    me.clear_geometry()
    me.from_pydata(np.array(V)*.001,[],F);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('clean',len(V),sum(len(f)-2 for f in F),'nonmanifold',sum(not e.is_manifold for e in bm.edges),sum(not v.is_manifold for v in bm.verts))
    bm.to_mesh(me);bm.free();me.update()
    print('validate',me.validate(verbose=True))
cleanup()
