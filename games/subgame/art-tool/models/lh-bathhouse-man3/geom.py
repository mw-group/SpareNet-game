import numpy as np
from collections import defaultdict,Counter
def check(m,tags,V,show=False):
    import mathutils
    tr=[list(t.vertices) for t in m.loop_triangles]
    name=[tags[t.polygon_index] for t in m.loop_triangles]
    p=np.asarray(V)
    xyz=p[tr]
    no=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0])
    norm=np.linalg.norm(no,axis=1)
    no/=norm[:,None]
    a=defaultdict(list)
    for i,f in enumerate(tr):
        for u,v in zip(f,f[1:]+f[:1]):a[min(u,v),max(u,v)].append(i)
    folds=sorted([(round(no[i]@no[j],2),name[i],name[j],k) for k,(i,j) in a.items() if no[i]@no[j]<-.18])
    print('severe folds',len(folds),folds[:15],'min area',norm.min()/2)
    print('minimum edge', min(np.linalg.norm(p[u]-p[v]) for u,v in a))
    # minimum separation of nonadjacent triangles
    tree=mathutils.bvhtree.BVHTree.FromPolygons(V,tr,all_triangles=True)
    collisions=[(i,j)for i,j in tree.overlap(tree)if i<j and not set(tr[i])&set(tr[j])]
    print('triangle intersections',len(collisions))
    for i,j in collisions[:8]:print(i,j,name[i],name[j],xyz[i].mean(0),xyz[j].mean(0))
    close=set()
    for i,f in enumerate(tr):
        for point in list(xyz[i])+[xyz[i].mean(0)]:
            for _,_,j,d in tree.find_nearest_range(point,4.):
                if not set(tr[i])&set(tr[j]) and no[i]@no[j]>.50:
                    close.add((min(i,j),max(i,j)))
                    if len(close) in [7,14] and show:print("CLOSE",i,j,d,point,xyz[j])
    print('close (<4mm) same-facing disjoint triangles',len(close),Counter((name[i],name[j])for i,j in close))
    if show:
        for i,j in sorted(close)[:25]:print(name[i],name[j],xyz[i].mean(0).round(),xyz[j].mean(0).round())
def check_export_motions(rig,obj,tags):
    import bpy,mathutils
    from shots import setup,act
    from glb import read,output
    # Rejoin split UV and normal corners by their bind positions.
    m=obj.data;g,get=read(output)
    xyz=np.asarray([v.co[:] for v in m.vertices],dtype='f')
    P,index,vid=np.unique(xyz,axis=0,return_index=True,return_inverse=True)
    vid=vid.ravel()
    prim=g['meshes'][0]['primitives'][0]
    glpos=get(prim['attributes']['POSITION'])[:,[0,2,1]]*np.array([1,-1,1],np.float32)
    kd=mathutils.kdtree.KDTree(len(P))
    for i,p in enumerate(P):kd.insert(p,i)
    kd.balance()
    match=[kd.find(p)for p in glpos]
    assert max(t[2]for t in match)<.00001
    tf=np.array([i for co,i,d in match])
    tr=tf[get(prim['indices']).reshape(-1,3)].tolist()
    setup(rig)
    result={}
    for a in list(bpy.data.actions):
        bad=defaultdict(list)
        for frame in range(1,round(a.frame_range.y)+1):
            act(rig,a,frame)
            ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
            ps=np.empty(len(m.vertices)*3,np.float32)
            ob.data.vertices.foreach_get('co',ps)
            ps=ps.reshape(-1,3);p=ps[index]
            assert np.isfinite(ps).all()
            assert np.max(np.abs(p[vid]-ps))<.00001,'split seam'
            tree=mathutils.bvhtree.BVHTree.FromPolygons(p,tr,all_triangles=True)
            hit={(tags[i],tags[j]) for i,j in tree.overlap(tree) if i<j and not set(tr[i])&set(tr[j])}
            for k in hit:bad[k].append(frame)
        result[a.name]=dict(bad)
        print('Contact',a.name,' '.join('%s/%s %d–%d'%(*k,min(v),max(v)) for k,v in bad.items()))
    return result
def grip(m,V):
    import mathutils,math
    from mathutils import Vector
    tree=mathutils.bvhtree.BVHTree.FromPolygons(V,[list(t.vertices) for t in m.loop_triangles],all_triangles=True)
    origin=Vector((-328,-166,439))
    d=Vector((0,1,0))
    for i in range(90):
        t=i*math.pi/45
        p=origin+Vector((math.sin(t),0,math.cos(t)))*13
        assert tree.ray_cast(p,d,322)[0]==None
    print('26 mm grip check passed')
