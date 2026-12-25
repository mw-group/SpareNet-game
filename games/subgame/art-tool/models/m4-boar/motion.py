from mathutils.bvhtree import BVHTree
import bpy,numpy as np,rig
from collections import Counter
def analyze(obs,arm):
    deps=bpy.context.evaluated_depsgraph_get()
    ob,tags,ids=obs[0]
    me=ob.data
    faces=[tuple(p.vertices) for p in me.polygons]
    shield,st,_=obs[1]
    ice=[tuple(p.vertices) for p in shield.data.polygons]
    edges=np.array([e.vertices[:] for e in me.edges])
    pts=np.array([v.co[:] for v in me.vertices])
    def length(p):return np.linalg.norm(p[edges[:,1]]-p[edges[:,0]],axis=1)
    L=length(pts)
    def vert(o):
        v=np.empty((len(o.data.vertices),3),'f')
        o.evaluated_get(deps).data.vertices.foreach_get('co',v.ravel())
        return v
    issues=open('tmp/motion.log','w')
    # Test intersections between triangles except for intentional common rim vertices.
    rev={v:i for i,v in enumerate(ids)}
    touching=[{rev[st_ids] for j in poly if (st_ids:=obs[1][2][j]) in rev} for poly in ice]
    ntests=0;total=0
    rig.action(arm,None,1)
    base=vert(ob)
    tree=BVHTree.FromPolygons(base,faces,all_triangles=True)
    crest=BVHTree.FromPolygons(vert(shield),ice,all_triangles=True)
    conflicts=[(a,b) for a,b in tree.overlap(crest) if not touching[b].intersection(faces[a])]
    print('shield / coat',len(conflicts),conflicts[:8])

    for act in bpy.data.actions:
        peak=0;low=1;n=0;ground=1
        allhits=Counter();contact=Counter()
        for i in range(1,round(act.frame_range[1])+1):
            rig.action(arm,act.name,i)
            p=vert(ob);q=vert(shield)
            assert np.isfinite(p).all()
            tree=BVHTree.FromPolygons(p,faces,all_triangles=True)
            hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(faces[a])&set(faces[b])]
            if hits:
                n+=1
                for a,b in hits:
                    allhits[tags[a],tags[b]]+=1
                    print(act.name,i,tags[a],tags[b],[ids[v] for v in faces[a]],[ids[v] for v in faces[b]],file=issues)
            crest=BVHTree.FromPolygons(q,ice,all_triangles=True)
            for a,b in tree.overlap(crest):
                if not touching[b].intersection(faces[a]):contact[tags[a],st[b]]+=1
            ntests+=1
            total+=len(hits)
            ratio=length(p)/L
            if ratio.max()>peak:
                peak=ratio.max();high=(i,pts[edges[ratio.argmax()]].mean(0).round(3).tolist())
            if ratio.min()<low:
                low=ratio.min();small=(i,pts[edges[ratio.argmin()]].mean(0).round(3).tolist())
            if p[:,2].min()<ground:
                ground=p[:,2].min()
                where=pts[p[:,2].argmin()].round(2)

        print(act.name,where,'ground %.3f range %.2f'% (ground,low),small,'%.2f'%peak,high,'hits',n,allhits,contact)
    rig.action(arm,None,1)
    print('Tested',ntests,'frames. Body self intersections',total)
