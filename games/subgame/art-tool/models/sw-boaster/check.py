from mathutils.bvhtree import BVHTree
from carve import *
def quality(skins):
    faces=[];tags=[];N=0
    for skin in skins:
        faces.extend((np.array(skin.F)+N).tolist());tags+=skin.tags;N+=len(skin.V)
    idx=[set(f) for f in faces]
    def check(verts,extra=False):
        tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
        counts=Counter()
        for i,j in tree.overlap(tree):
            if i<j and not idx[i]&idx[j]:
                k=tuple(sorted((tags[i],tags[j])))
                counts[k]+=1
        return counts
    print('rest',check([p for s in skins for p in s.V]))
    for name,time in clips.items():
        allhits=Counter()
        pairs={}
        for t in range(0,time+1):
            f=pose(name,t)
            vv=np.concatenate([np.einsum('ij,jkl,il->ik',m.weights,f.palette(bones),m.pos) for m in skins])
            hits=check(vv.tolist())
            if t==0 and name=='stay':print('base',hits)
            for k,num in hits.items():
                if not t and name=='stay':continue
                allhits[k]+=1
                pairs.setdefault(k,[]).append(t)
        print(name,[(k,v,pairs[k][0],pairs[k][-1]) for k,v in allhits.items() if v<len(range(0,time+1))-2])
