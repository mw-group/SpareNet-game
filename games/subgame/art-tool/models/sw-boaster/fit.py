from mathutils import Vector
from mathutils.bvhtree import BVHTree
from carve import *
def solve(skins):
    m=skins[0]
    f=pose('stay',92)
    p=np.einsum('ij,jkl,il->ik',m.weights,f.palette(bones),m.pos)
    def shell(tags):
        fs=np.array([a for a,b in zip(m.F,m.tags) if b in tags])
        vs,inds=np.unique(fs,return_inverse=True)
        verts=p[vs].tolist()
        faces=inds.reshape(-1,3).tolist()
        return [Vector(q) for q in verts],faces,BVHTree.FromPolygons(verts,faces,all_triangles=True)
    left=shell(['indexR','tipR'])
    right=shell(['thumbR','nailR'])
    obj=shell(['bell','bellInside'])
    r=f.rot('handR')@rest['handR'][1]
    def cost(x):
        shift=Vector(r@x*.001)
        points=[pt+shift for pt in obj[0]]
        ob=BVHTree.FromPolygons(points,obj[1],all_triangles=True)
        def gap(outer):
            tree=outer[2]
            if tree.overlap(ob):return -1.3
            a=min(tree.find_nearest(q)[3] for q in points)
            b=min(ob.find_nearest(q)[3] for q in outer[0])
            return min(a,b)*1000
        ni=gap(left);nt=gap(right)
        errors=np.array([ni,nt])-.32
        return max(abs(errors))+.012*norm(x),ni,nt
    best=np.zeros(3)
    c=cost(best)
    print('base',c)
    for step in [1,.4,.1,.025]:
        for round0 in range(5):
            for u in np.ndindex(3,3,3):
                pos=best+(np.array(u)-1)*step;score=cost(pos)
                if score<c:best=pos;c=score
    print('pinch offset mm',best,c)
