from meshwork import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
def count_shells(m):
    adj={}
    for tri in m.T:
        for i in tri:adj.setdefault(i,set()).update(tri)
    comp=[]
    while adj:
        shell=[next(iter(adj))];visited=set(shell)
        for a in shell:
            for i in adj.pop(a):
                if i not in visited:shell.append(i);visited.add(i)
        comp.append(len(shell))
    return comp
def prune(m):
    # Check samples of each rigid detail against all its neighbours over a sphere of incident rays.
    V=np.array(m.V);T=np.array(m.T);js=np.arange(66)
    z=2*(js+.5)/len(js)-1
    dr=np.sqrt(1-z*z)
    dirs=[Vector(q) for q in np.c_[dr*np.cos(js*2.39996),dr*np.sin(js*2.39996),z]]
    tags=np.array(m.tag)
    subset=np.where(np.array([k.startswith(('bun','pin','hair','lock','ear','shell','top','face','thumb','palm','digit','jaw','inkstone','cord')) for k in tags]))[0]
    tree=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True)
    def see(p):
        p=Vector(p)
        for d in dirs:
            if tree.ray_cast(p+d*.012,d,440)[0] is None:return True
        return False
    hidden=[]
    for j in subset:
        vs=V[T[j]];c=vs.mean(0)
        if not any(see(p) for p in [c,*list(c*.04+vs*.96),*list((vs+np.roll(vs,1,axis=0))*.48+.04*c)]):hidden.append(j)
    keep=np.ones(len(T),bool);keep[hidden]=False
    print('remove occluded',len(hidden),Counter(map(str,tags[hidden])))
    m.T=T[keep];m.uv=np.array(m.uv)[keep];m.tag=list(tags[keep])
    m.chart={k:v for k,v in m.chart.items() if k in m.tag}
def separate(m,steps=40,protect=()):
    # Relax contacts while preserving the averages of the neighbouring edge vectors.
    T=m.T
    adj=[set() for p in m.V]
    tags=[set() for p in m.V]
    for tag,t in zip(m.tag,T):
        for j in t:adj[j].update(t);tags[j].add(str(tag))
    fixed=np.array([not any(s.startswith(('thumb','page')) for s in ss) for ss in tags])
    movable=fixed.copy()
    if protect:
        movable&=np.array([not any(s.startswith(protect) for s in ss) for ss in tags])
    strength=np.array([.52 if any(s.startswith(('face','hair','ear','robe','sleeve')) for s in ss) else 1 for ss in tags])
    m.V=np.array(m.V);orig=m.V.copy()
    for it in range(steps):
        is_rest=(it%3==1)
        if is_rest:
            m.finish();V=m.bind[:,:3]
        else:V=m.V
        N=normals(m,V)
        tree=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True)
        stepsize=np.zeros_like(V);w=np.zeros(len(V))
        for j in np.where(fixed)[0]:
            for p,n,i,d in tree.find_nearest_range(V[j],6.62):
                if adj[j]&set(T[i]) or n.dot(N[j])<.55:continue
                a=unit(V[j]-p)
                offset=a*(6.65-d)
                stepsize[j]+=offset;w[j]+=1
                for k in T[i]:
                    stepsize[k]-=offset*.31;w[k]+=.31
        move=stepsize/np.maximum(1,w[:,None])
        move[~movable]=0
        if is_rest:move=np.einsum('vn,nij,vj->vi',m.weights,[base[n][:3,:3] for n in names],move,optimize=True)
        V=m.V;V+=move*.51*strength[:,None]
        shift=V-orig
        delta=np.linalg.norm(shift,axis=1)
        V[:]=orig+shift/np.maximum(1,delta/8)[:,None]
    # Reconstruct the inverse-skinned positions with the relaxed vertices.
    m.finish()
