import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import form,rig
def allposes(ob,arm):
    d=bpy.context.evaluated_depsgraph_get()
    tag=[list(form.charts)[v.value] for v in ob.data.attributes['cloth'].data]
    tri=[tuple(f.vertices) for f in ob.data.polygons];triset=list(map(set,tri))
    bad={}
    rig.action(arm,None,1)
    mesh=ob.data
    rest=BVHTree.FromPolygons([v.co for v in mesh.vertices],tri,all_triangles=True)
    assert not any(i<j and triset[i].isdisjoint(triset[j]) for i,j in rest.overlap(rest))
    for action in bpy.data.actions:
        key=action.name
        for fr in range(1,round(action.frame_range[1])+1):
            rig.action(arm,key,fr)
            me=ob.evaluated_get(d).data
            pts=np.empty(len(me.vertices)*3,'f')
            me.vertices.foreach_get('co',pts)
            tree=BVHTree.FromPolygons(pts.reshape(-1,3).tolist(),tri,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and triset[i].isdisjoint(triset[j])]
            if hits:bad[key,fr]=hits
    print('Crossings over all frames',len(bad),Counter((k,tag[i],tag[j]) for (k,_),hits in bad.items() for i,j in hits))
    for k in sorted(bad,key=lambda k:-len(bad[k]))[:3]:
        print(k,len(bad[k]),bad[k][:5])
    rig.action(arm,None,1)
    return bad

def spacing(ob):
    """Measure the closest chart boundaries in pixels, including nested charts."""
    from packing import sets
    uv,small,groups=sets(ob)
    assert not small
    boundaries=[]
    for group,parts in groups.items():
        ids=parts[0].reshape(-1,3)
        edges=Counter()
        winding=[]
        for tri in uv[ids]:
            a,b,c=tri
            winding.append(np.linalg.det(np.stack([a-b,c-b])))
            for k in range(3):
                edges[tuple(sorted((tuple(tri[k]),tuple(tri[k-1]))))]+=1
        if min(winding)*max(winding)<=0:print('UV fold',list(form.charts)[group],min(winding),max(winding))
        assert min(winding)*max(winding)>0
        boundaries.append(np.array([e for e,n in edges.items() if n==1]))
    gap=1e5
    for a in boundaries:
        for b in boundaries:
            if a is b:continue
            p=a.reshape(-1,1,2)
            base=b[None,:,0,:];d=b[None,:,1,:]-base
            f=np.clip(np.sum((p-base)*d,axis=-1)/np.sum(d*d,axis=-1),0,1)
            gap=min(gap,np.linalg.norm(p-base-f[:,:,None]*d,axis=-1).min())
    print('UV clearance',round(float(gap),4),'px between',len(groups),'islands')
    assert gap>=7.999
    return gap
