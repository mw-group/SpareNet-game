import bpy,bmesh,os
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
def examine(objects):
    c=Counter()
    with open('tmp/geometry.txt','w') as fp:
        def log(*a):print(*a,file=fp)
        for ob in objects:
            bm=bmesh.new();bm.from_mesh(ob.data)
            bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
            bm.normal_update()
            islands=[];seen=set()
            for v in bm.verts:
                if v in seen:continue
                q=[v];seen.add(v)
                for a in q:
                    for e in a.link_edges:
                        u=e.other_vert(a)
                        if u not in seen:q.append(u);seen.add(u)
                islands.append(len(q))
            c[ob.name]=len(islands)
            bvh=BVHTree.FromBMesh(bm)
            near=[]
            for v in bm.verts:
                for _,n,i,d in bvh.find_nearest_range(v.co,.006):
                    f=bm.faces[i]
                    if v not in f.verts and n.dot(v.normal)>.64 and not any(e.other_vert(v) in f.verts for e in v.link_edges):
                        near.append((v.index,i,round(d,4)))
            def disjoint(i,j):return i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)
            hits=[(i,j) for i,j in bvh.overlap(bvh) if disjoint(i,j)]
            uv=bm.loops.layers.uv.active
            xyz=[(*l[uv].uv,0) for f in bm.faces for l in f.loops]
            tree=BVHTree.FromPolygons(xyz,[(3*i,3*i+1,3*i+2) for i in range(len(bm.faces))],all_triangles=True)
            overlaps=[(i,j) for i,j in tree.overlap(tree) if disjoint(i,j)]
            count=sum(not e.is_manifold for e in bm.edges)
            print(ob.name,'shells',islands,'open edges',count,'close',len(near),'cross',len(hits),'uv',len(overlaps),'small',sum(e.calc_length()<.012 for e in bm.edges))
            log(ob.name,near,overlaps)
            for i,j in hits:
                log([v.index for v in bm.faces[i].verts], [v.index for v in bm.faces[j].verts],tuple(round(x,3) for x in bm.faces[i].calc_center_median()))
            bm.free()
        print('shell total',sum(c.values()))
def pairs(objects):
    trees={}
    for ob in objects:
        if ob.name.startswith('stub'):continue
        me=ob.data
        tree=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons],all_triangles=True)
        for n,t in trees.items():
            hit=tree.overlap(t)
            if hit:print('between',ob.name,n,len(hit),Counter(tuple(round(a,1) for a in me.polygons[i].center) for i,j in hit).most_common(4))
        trees[ob.name]=tree
def ground():
    from conducting import pose,feet,bones,Form
    import numpy as np
    names=list(bones)
    test=[]
    for name in ('count','walk','idle','rear','stamp','front','left','down','fallen'):
        for t in range({'walk':48,'count':180,'idle':120}.get(name,1)):
            f=pose(name,t)
            test.append((name,t,[np.column_stack((r,x-r@bones[n][1])) for n,(x,r) in ((n,f.d[n]) for n in names)]))
    p=np.stack([x[2] for x in test]);names2=np.array([x[0] for x in test])
    for k,m in Form.all.items():
        if k.startswith('stub'):continue
        wt=np.array([[d.get(n,0) for n in names] for d in m.w])
        X=np.column_stack((m.p,np.ones(len(m.p))))
        z=np.einsum('tja,vj,va->tv',p[:,:,2,:],wt,X,optimize=True)
        def txt(s):
            a=z[names2==s]
            f,v=np.unravel_index(a.argmin(),a.shape);return (round(float(a.min()),3),int(f),int(v))
        print('ground',k,*[txt(n) for n in dict.fromkeys(names2)])
def impact():
    import numpy as np
    from conducting import bones,pose,Form
    m=Form.all['hands']
    for t in [0,11,15,16,121,152]:
        f=pose('count',t)
        landing=[]
        for p,w in zip(m.p,m.w):
            if w.get('hand2',0)<.99:continue
            pt=f.d['hand2'][0]+f.d['hand2'][1]@(p-bones['hand2'][1])
            local=f.d['house'][1].T@(pt-f.d['house'][0])+bones['house'][1]
            landing.append(local)
        v=min(landing,key=lambda p:p[2])
        print('strike',t,v,'table distance',v[2]-2.139)
