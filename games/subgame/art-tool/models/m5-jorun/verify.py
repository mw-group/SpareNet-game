import numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import model as m
def hits(pts,verbose=False):
    tree=BVHTree.FromPolygons(pts,m.F,all_triangles=True)
    cross=[]
    for i,j in tree.overlap(tree):
        if i>=j or set(m.F[i])&set(m.F[j]):continue
        cross.append((i,j))
    if verbose:
        print('cross',len(cross),Counter((m.T[i],m.T[j]) for i,j in cross))
        print([(m.F[i],m.F[j]) for i,j in sorted(cross)[:25]])
    return cross
def movement(o,arm):
    import bpy,rig
    deps=bpy.context.evaluated_depsgraph_get()
    for a in bpy.data.actions:
        worst=Counter();examples={}
        for i in range(1,int(a.frame_range[1])+1):
            rig.action(arm,a.name,i)
            vals=np.empty(len(m.V)*3,'f')
            o.evaluated_get(deps).data.vertices.foreach_get('co',vals)
            for j,k in hits(vals.reshape(-1,3)*1000):
                pair=(m.T[j],m.T[k])
                worst[pair]+=1
                examples.setdefault(pair,(i,m.F[j],m.F[k]))
        print(a.name,'overlaps',worst,examples)
    rig.action(arm,None,1)
def charts(o):
    from packing import sets
    uv,small,groups=sets(o)
    rects=[(uv[ix].min(0),uv[ix].max(0),tag) for tag,charts in groups.items() for ix in charts]
    gap=min((np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)),i,j) for i,(a,b,_) in enumerate(rects) for j,(c,d,_) in enumerate(rects[:i]))
    print('atlas margin',gap[0], 'between',rects[gap[1]],rects[gap[2]])
    assert gap[0]>=8 and not small
    faces=uv.reshape(-1,3,2)
    det=np.linalg.det(faces[:,1:,:]-faces[:,:1,:])
    print('min UV area',abs(det).min()*.5)
    assert abs(det).min()>.01
    for key,charts in groups.items():
        ix=charts[0][::3]//3
        if det[ix].min()*det[ix].max()<0:print('uv flip',key,Counter(np.sign(det[ix])))
    edges=np.array([e.vertices[:] for e in o.data.edges])
    size=np.linalg.norm(np.diff(np.array(m.V)[edges],axis=1),axis=2)
    print('minimum edge in mm',size.min())
    assert size.min()>=10
def close_test(o,arm):
    import bpy,rig
    deps=bpy.context.evaluated_depsgraph_get()
    adj=[set() for v in m.V];inc=[[] for v in m.V]
    for j,f in enumerate(m.F):
        for i in f:adj[i].update(f);inc[i].append(m.T[j])
    for a in bpy.data.actions:
        tight=Counter();worst={}
        for frame in range(1,int(a.frame_range[1])+1):
            rig.action(arm,a.name,frame)
            me=o.evaluated_get(deps).data
            vals=np.empty(len(m.V)*3,'f');me.vertices.foreach_get('co',vals)
            tree=BVHTree.FromPolygons(vals.reshape(-1,3),m.F,all_triangles=True)
            for i,v in enumerate(me.vertices):
                for _,n,j,d in tree.find_nearest_range(v.co,.004):
                    if not adj[i].isdisjoint(m.F[j]):continue
                    n=me.polygons[j].normal
                    if v.normal.dot(n)>.65:
                        pair=inc[i][0],m.T[j]
                        tight[pair]+=1
                        worst[pair]=min(worst.get(pair,(100,)),(round(d*1000,2),i,m.F[j],frame))
        print('4mm',a.name,tight,worst)
    rig.action(arm,None,1)
