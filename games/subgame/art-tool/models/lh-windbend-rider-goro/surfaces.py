from form import *
import bpy
from mathutils.bvhtree import BVHTree
def probe():
    # Inspect connections and fully interior faces of rigid, stationary parts.
    polys=A([f for t,f,u in F]);pts=A(V)[polys]
    names=[charts[F[l[0]][0]][0]+str(i) for i,l in enumerate(shell)]
    trees=[BVHTree.FromPolygons(V,polys[l],all_triangles=True) for l in shell]
    for i,l in enumerate(shell):
        c=[]
        for j in range(len(shell)):
            if i==j:continue
            ints=trees[i].overlap(trees[j])
            if ints:
                c.append((names[j],len(ints)))
        print(names[i],c)
    return prune(trees)
def prune(trees=None):
    polys=A([f for t,f,u in F]);pts=A(V)[polys]
    if not trees:trees=[BVHTree.FromPolygons(V,polys[l],all_triangles=True) for l in shell]
    names=[charts[F[l[0]][0]][0]+str(i) for i,l in enumerate(shell)]
    buried=set()
    for i,l in enumerate(shell):
        if i<=1:continue
        for j,tree in enumerate(trees):
            if j<=1 or j==i or W[polys[l[0],0]]!=W[polys[shell[j][0],0]]:continue
            if not trees[i].overlap(tree):continue
            def inside(p):
                r,n,m,d=tree.ray_cast(p,(.753,-.297,.315))
                return r!=None and n.dot((.753,-.297,.315))>0
            hits=[k for k in l if all(inside(p) for p in pts[k]) and inside(pts[k].mean(0))]
            if hits:print('interior',names[i],names[j],len(hits),Counter(charts[F[k][0]][0] for k in hits))
            buried.update(hits)
    print('buried',len(buried))
    return buried

def concealed(arm,sc):
    # Check trim under the moving helmet and behind the steering head at all frame times.
    from motion import setact
    polys=A([f for t,f,u in F])
    names=[charts[F[l[0]][0]][0] for l in shell]
    pairs=[]
    for i,j in [(0,1),(1,0),(2,8),(8,2),(9,11),(11,9),(17,19),(19,17)]:
        if max(i,j)>=len(shell):continue
        h=[k for k in shell[i] if i or charts[F[k][0]][0] in ('jacket','collar')]
        pairs.append([h,j])
    pts=np.column_stack((V,np.ones(len(V))))
    weights={b.name:A([d.get(b.name,0) for d in W]) for b in arm.data.bones}
    mats={b.name:b.matrix_local.inverted() for b in arm.data.bones}
    def sample(p):
        for entry in pairs:
            faces,j=entry
            if not faces:continue
            tree=BVHTree.FromPolygons(p,polys[shell[j]],all_triangles=True)
            def inside(x):
                r,n,m,d=tree.ray_cast(x,(.753,-.297,.315))
                return r!=None and n.dot((.753,-.297,.315))>0 and tree.find_nearest(x)[-1]>.004
            entry[0]=[k for k in faces if all(inside(x) for x in p[polys[k]]) and inside(p[polys[k]].mean(0))]
    sample(A(V))
    for act in bpy.data.actions:
        for frame in range(1,int(act.frame_range.y)+1):
            setact(sc,arm,act.name,frame)
            p=sum((pts@A(b.matrix@mats[b.name])[:3].T)*weights[b.name][:,None] for b in arm.pose.bones)
            sample(p)
    setact(sc,arm,None,0)
    result={k for h,j in pairs for k in h}
    print('moving trim',Counter(charts[F[k][0]][0] for k in result))
    return result
