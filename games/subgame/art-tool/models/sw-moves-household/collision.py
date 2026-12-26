"""Surface intersections on the unmodified skinned triangles, at every exported key."""
from ledger import *
from mathutils.bvhtree import BVHTree
def tests():
    p=Player()
    def tree(x,f):return BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)
    result={}
    for act,(ts,v) in p.act.items():
        m,h=p.evaluate(act)
        cabin=p.skin(m,'house');cf=p.ob['house'][1]
        body=[tree(x,cf) for x in cabin]
        hits=set();extra=set()
        for ob in ['legF1','legF2','legM1','legM2','legsB','stubF1','stubF2','hands']:
            if not visible(ob,act):continue
            verts=p.skin(m,ob);faces=p.ob[ob][1]
            for i,x in enumerate(verts):
                limb=tree(x,faces)
                if not limb.overlap(body[i]):continue
                (hits if ts[i]%1==0 else extra).add(float(ts[i]))
        result[act]=[sorted(hits),sorted(extra)]
        if hits or extra:print('Limb overlap',act,sorted(hits),sorted(extra))
    json.dump(result,open('tmp/overlap.json','w'))
