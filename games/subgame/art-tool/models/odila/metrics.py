from mathutils.bvhtree import BVHTree
import numpy as np,sculpt,bpy,rig
from collections import Counter
def intersect(o,arm,rest=False):
    f=[tuple(p.vertices) for p in o.data.polygons]
    groups=[list(sculpt.boxes)[v.value] for v in o.data.attributes['cloth'].data]
    fs=list(map(set,f))
    for a in ([None] if rest else bpy.data.actions):
        hit=Counter();ex={}
        d=bpy.context.evaluated_depsgraph_get()
        for i in ([1] if rest else range(1,int(a.frame_range[1])+1)):
            rig.action(arm,None if rest else a.name,i)
            pts=[v.co.copy() for v in o.evaluated_get(d).data.vertices]
            tree=BVHTree.FromPolygons(pts,f,all_triangles=True)
            for j,k in tree.overlap(tree):
                if k<=j or fs[j]&fs[k]:continue
                pair=(groups[j],groups[k])
                hit[pair]+=1
                if pair not in ex:ex[pair]=(i,j,k, f[j],f[k])
                if rest and hit[pair]<7:print('cross',pair, f[j],f[k])
        print(a,'intersections',hit,ex)
        assert not hit
    rig.action(arm,None,1)
def strain(o,arm):
    E=np.array([e.vertices[:] for e in o.data.edges])
    pts=np.array([v.co[:] for v in o.data.vertices])
    d=np.linalg.norm(pts[E[:,0]]-pts[E[:,1]],axis=1)
    deps=bpy.context.evaluated_depsgraph_get()
    for a,i in [('idle',63),('wave',13),('talk',10),('talk',43)]:
        rig.action(arm,a,i)
        p=np.array([v.co[:] for v in o.evaluated_get(deps).data.vertices])
        ds=np.linalg.norm(p[E[:,0]]-p[E[:,1]],axis=1)
        ratio=ds/d
        print(a,i,[(E[j].tolist(),round(float(ratio[j]),2),round(float(ds[j]*1000),1)) for j in np.argsort(ratio)[:6]])
    rig.action(arm,None,1)

def frame_distance(o):
    f=[tuple(p.vertices) for p in o.data.polygons]
    labels=[list(sculpt.boxes)[v.value] for v in o.data.attributes['cloth'].data]
    pts=[v.co.copy() for v in o.data.vertices]
    head=[p for p,g in zip(f,labels) if g=='portrait']
    front=BVHTree.FromPolygons(pts,head,all_triangles=True)
    def vertices(faces):return sorted(set(i for p in faces for i in p))
    def edges(faces):
        ids=sorted(set(tuple(sorted((i,j))) for a,b,c in faces for i,j in ((a,b),(b,c),(c,a))))
        return np.array([tuple(p) for p in pts])[ids]
    for group in ['rim1','rim-1','bridge','arm1','arm-1']:
        ff=[p for p,g in zip(f,labels) if g==group]
        frame=BVHTree.FromPolygons(pts,ff,all_triangles=True)
        # Test vertex-to-face distances in both directions, then all
        # interior edge pairs. Intersection tests run separately.
        d=min(min(front.find_nearest(pts[i])[-1] for i in vertices(ff)),
              min(frame.find_nearest(pts[i])[-1] for i in vertices(head)))
        a=edges(ff);b=edges(head)
        U=(a[:,1]-a[:,0])[:,None,:];V=(b[:,1]-b[:,0])[None,:,:]
        D=a[:,None,0,:]-b[None,:,0,:]
        def dot(u,v):return (u*v).sum(-1)
        uu,uv,vv,du,dv=dot(U,U),dot(U,V),dot(V,V),dot(D,U),dot(D,V)
        det=uu*vv-uv**2
        s=(uv*dv-vv*du)/(det+1e-30)
        t=(uu*dv-uv*du)/(det+1e-30)
        ok=(det>1e-22)&(s>0)&(s<1)&(t>0)&(t<1)
        if ok.any():
            delta=D+s[:,:,None]*U-t[:,:,None]*V
            d=min(d,np.linalg.norm(delta[ok],axis=1).min())
        print('minimum separation',group,'%.3f mm'%(d*1000))
        if group.startswith('rim'):
            # Third vertex in each rolled section follows the back edge.
            gap=[1000*front.find_nearest(pts[i])[-1] for i in vertices(ff)[2::3]]
            print('inside of rim range %.2f - %.2f mm'%(min(gap),max(gap)))
        # At the ends the arm turns into the coiffure. Inspect nearby
        # face pairs in both directions, using flat geometric normals.
        if group.startswith('arm'):
            normals=np.array([tuple(p.normal) for p in o.data.polygons])
            part=[k for k,g in enumerate(labels) if g==group]
            other=[k for k,g in enumerate(labels) if g=='portrait']
            scores=[]
            for src,dst in [(part,other),(other,part)]:
                tree=BVHTree.FromPolygons(pts,[f[i] for i in dst],all_triangles=True)
                for fi in src:
                    for j in f[fi]:
                        for _,_,k,sep in tree.find_nearest_range(pts[j],.004):
                            scores.append(round(float(normals[fi]@normals[dst[k]]),4))
            print('normal dot products within 4mm',sorted(set(scores)))
            assert not scores or max(scores)<0
