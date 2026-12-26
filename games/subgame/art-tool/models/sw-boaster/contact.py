from mathutils import Vector
from mathutils.bvhtree import BVHTree
from carve import *
def verify(skins):
    m=skins[0]
    fs={tag:[a for a,b in zip(m.F,m.tags) if b.startswith(tag)] for tag in ('indexR','thumbR','nailR','bell','lapels','palmR')}
    for t in [73,75,85,92,99,106,113,116]:
        f=pose('stay',t)
        p=np.einsum('ij,jkl,il->ik',m.weights,f.palette(bones),m.pos)
        tr=BVHTree.FromPolygons(p.tolist(),fs['indexR'],all_triangles=True)
        tt=BVHTree.FromPolygons(p.tolist(),fs['thumbR']+fs['nailR'],all_triangles=True)
        P=p[1603:1610];a=P.mean(axis=0)
        eye=f.pos('head')+f.rot('head')@v(0,.104,.119)
        print('pinch',t,'mm',round(min(tr.find_nearest(Vector(pt))[3] for pt in P)*1000,3),round(min(tt.find_nearest(Vector(pt))[3] for pt in P)*1000,3),'gaze',round(degrees(acos(unit(a-eye)@(f.rot('head')@Y))),2))
