from mathutils.bvhtree import BVHTree
import bpy,geom as g,numpy as np
from collections import Counter
def audit(arm,ob,labels,index,action):
    faces=[tuple(f.vertices) for f in ob.data.polygons]
    deps=bpy.context.evaluated_depsgraph_get()
    for a in bpy.data.actions:
        report=Counter()
        for i in range(1,int(a.frame_range[1])+1):
            action(arm,a.name,i)
            obj=ob.evaluated_get(deps)
            P=[p.co for p in obj.data.vertices]
            tree=BVHTree.FromPolygons(P,faces,all_triangles=True)
            clashes=[(j,k) for j,k in tree.overlap(tree) if j<k and not set(faces[j])&set(faces[k])]
            cc=Counter(tuple(sorted([labels[j],labels[k]])) for j,k in clashes)
            if i in (11,13,15,17) and a.name=='attack':
                print(a.name,i,cc)
                for j,k in clashes[:7]:print(index[list(faces[j])].tolist(),index[list(faces[k])].tolist())
            for k,n in cc.items():
                report[k]=max(report[k],n)
        print('peak',a.name,report)
