import mathutils, numpy as np,itertools
from surface import V,F,st
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
def inspect(shells,layout):
    trees=[BVHTree.FromPolygons(V,[F[i][1] for i in q],all_triangles=True) for q in shells]
    for i,q in enumerate(shells):
        pts=set(p for j in q for p in F[j][1])
        closest=[]
        for j,tree in enumerate(trees):
            if i==j:continue
            for p in pts:
                w,n,k,d=tree.find_nearest(V[p],.07)
                if k is not None:closest.append((d,j,p,k,w))
        if closest:
            for d,j,p,k,w in sorted(closest,key=lambda e:e[0]):
                print('nearest',F[q[0]][0],F[shells[j][k]][0],round(d*1000,2),np.round(V[p],3),np.round(w,3));break
    pts=[];neg=[]
    for i,(k,idx,uv,l) in enumerate(F):
        x,y,z=st(k,uv,layout)
        area=((y-x)[0]*(z-x)[1]-(y-x)[1]*(z-x)[0])*.5
        if abs(area)<.01:neg.append((k,i))
        pts.extend([(a,b,0) for a,b in [x,y,z]])
    print('tiny uv',neg[:10])
    tree=BVHTree.FromPolygons(pts,[(3*i,3*i+1,3*i+2) for i in range(len(F))],all_triangles=True)
    # check UV overlap via separating axis test
    coll=Counter()
    by=np.array(pts).reshape(-1,3,3)[:,:,:2]
    for i,j in tree.overlap(tree):
        if j>=i:continue
        a,b=by[i],by[j]
        dirs=np.vstack([t-np.roll(t,1,axis=0) for t in (a,b)])
        axes=np.array([-dirs[:,1],dirs[:,0]])
        p,q=a@axes,b@axes
        if min(np.min(p.max(0)-q.min(0)),np.min(q.max(0)-p.min(0)))>1.e-6:
            coll[(F[i][0],F[j][0])]+=1
    print('overlap',coll)
    tree=BVHTree.FromPolygons(V,[f[1] for f in F],all_triangles=True)
    coll=Counter()
    for p,v in enumerate(V):
        near=tree.find_nearest_range(v,.004)
        n=sum((h[1] for h in near if p in F[h[2]][1]),Vector()).normalized()
        for w,m,i,d in near:
            if p not in F[i][1] and m.dot(n)>0:
                print("close",p,np.round(v,3),F[i][0],F[i][2],np.round(w,3),round(n.dot(m),2))
                coll[(F[i][0],round(d*1000,1))]+=1
    print('near same dir',coll.most_common(15))
def animation_check(sc,rig,bounds,pose,bpy,shells):
    import surface as g
    # poses at all source keyframe times
    mesh=sc.objects['frame']
    tris=[list(f.vertices) for f in mesh.data.polygons]
    groups=[f[0] for f in g.F if not f[-1]]
    assert len(groups)==len(tris)
    info={}
    for a in bpy.data.actions:
        ad=rig.animation_data
        pose(a.name,0)
        n=max(2,round((a.frame_range[1]-a.frame_range[0])/2.5)+1)
        peak=Counter();numbers=[]
        for t in np.linspace(0,1,n):
            pose(a.name,t)
            dg=bpy.context.evaluated_depsgraph_get()
            pos=[v.co.copy() for v in mesh.evaluated_get(dg).data.vertices]
            tree=BVHTree.FromPolygons(pos,tris,all_triangles=True)
            count=Counter()
            for i,j in tree.overlap(tree):
                if j>=i or set(tris[i])&set(tris[j]):continue
                count[groups[j],groups[i]]+=1
            for pair,num in count.items():peak[pair]=max(peak[pair],num)
            numbers.append(sum(count.values()))
        print('motion',a.name,peak.most_common(16),numbers)
def detail(sc,rig,pose,bpy):
    import surface as g
    mesh=sc.objects['frame']
    tris=[list(f.vertices) for f in mesh.data.polygons]
    faces=[f for f in g.F if not f[-1]]
    for name,t in [('lean',.5),('stunt',.51),('fall',.6)]:
        pose(name,t)
        dg=bpy.context.evaluated_depsgraph_get()
        pos=[v.co.copy() for v in mesh.evaluated_get(dg).data.vertices]
        tree=BVHTree.FromPolygons(pos,tris,all_triangles=True)
        hits=defaultdict(set)
        for i,j in tree.overlap(tree):
            if i>j or set(tris[i])&set(tris[j]):continue
            for p,q in [(i,j),(j,i)]:
                if faces[p][0] in ('jacket','legR','sleeveR','helm','rim'):
                    hits[faces[p][0],faces[q][0]].update(faces[p][2])
        for key in ("head","spine","hips","thighR","shinR","armR","foreR"):
            bb=rig.pose.bones[key];transform=bb.matrix @ bb.bone.matrix_local.inverted()
            print("DEFORM",name,key,np.array(transform).round(3).tolist())
        print('hits',name,{k:sorted(v) for k,v in hits.items() if k[1] not in ('bikeBody','swingR','gloveR')})
        for part,U in [('jacket',[6,12]),('legR',[3,8])]:
            coords={q:pos[i] for (_,idx,uv,l),ids in zip(faces,tris) if _==part for q,i in zip(uv,ids)}
            for u in U:
                print('points',name,part,u,' '.join(str(tuple(int(f*1000) for f in coords[u,v])) for v in range(13 if part=='jacket' else 11)))

def charts(layout):
    from collections import defaultdict
    faceedges=defaultdict(set)
    neighbors=defaultdict(set)
    for i,(k,idx,uv,_) in enumerate(F):
        for j in range(3):
            edge=(k,tuple(sorted((uv[j-1],uv[j]))))
            for other in faceedges[edge]:
                neighbors[other].add(i)
                neighbors[i].add(other)
            faceedges[edge].add(i)
    seen=set()
    islands=defaultdict(list)
    for i in range(len(F)):
        if i in seen:continue
        q=[i];seen.add(i)
        for j in q:
            for z in neighbors[j]:
                if z not in seen:q.append(z);seen.add(z)
        islands[F[i][0]].append(len(q))
    print('disconnected UV',[(k,l) for k,l in islands.items() if len(l)>1])
    clearance=1024
    for k1,k2 in itertools.combinations(islands,2):
        def rect(k):
            x,y,w,h,swap=layout[k]
            if swap:w,h=h,w
            return x,y,x+w,y+h
        a,b,c,d=rect(k1);e,f,g,h=rect(k2)
        clearance=min(clearance,np.hypot(max(a-g,e-c,0),max(b-h,f-d,0)))
    print('UV charts',len(islands),'min spacing',clearance)
