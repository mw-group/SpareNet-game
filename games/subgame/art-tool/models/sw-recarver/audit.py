from controls import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter

def checks(ms,meshes,tests,near=False):
    parts=[];faces=[];alltags=[]
    for m,me in zip(ms,meshes):
        tags=[]
        for i,p in enumerate(m.V):
            lbs=max(m.W[i],key=m.W[i].get)
            if m.name=='body' and i>max([max(k) for k,n in zip(m.F,m.labels) if n=='fistL']):
                lbs='extras'
            labels=[tag for tag,row in zip(m.labels,m.F) if i in row]
            if not labels:print('loose',i)
            if any(a.startswith(('lens','tab','tie')) for a in labels):lbs=labels[-1]
            tags.append(lbs)
        F=np.array([p.vertices[:] for p in me.polygons])
        faces.append(F);parts.append(tags)
        alltags.append([Counter([tags[j] for j in f]).most_common(1)[0][0] for f in F])
    for n,p in tests:
        P=[m.pose(p) for m in ms]
        trees=[BVHTree.FromPolygons(t.tolist(),f.tolist(),all_triangles=True) for t,f in zip(P,faces)]
        hits=trees[0].overlap(trees[0]);tags=alltags[0];F=faces[0]
        ha=[(i,j) for i,j in hits if i<j and not set(F[i])&set(F[j])]
        print('crossings',n,Counter(tuple(sorted((tags[i],tags[j]))) for i,j in ha))
        for j in range(1,5):
            hits=trees[0].overlap(trees[j])
            if hits:print(ms[j].name,Counter(tags[i] for i,k in hits))
        if near:
            nearpairs=[]
            for i,pt in enumerate(P[0]):
                for x,normal,k,r in trees[0].find_nearest_range(Vector(pt),.006):
                    if i in F[k]:continue
                    if normal.dot(meshes[0].vertices[i].normal)<.58:continue
                    nearpairs.append((i,k))
            print('tight',n,Counter((parts[0][i],tags[j]) for i,j in nearpairs))
            print('pairs',[(i,F[j].tolist()) for i,j in nearpairs][:18])
