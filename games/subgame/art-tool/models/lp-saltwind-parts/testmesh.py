import numpy as np
from mathutils.bvhtree import BVHTree
def check(m):
    p=np.array([v.co for v in m.vertices])
    f=np.array([a.vertices for a in m.polygons])
    edges=np.linalg.norm(p[f]-p[np.roll(f,1,axis=1)],axis=-1)
    z=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
    bad=[(i,j) for i,j in z.overlap(z) if i<j and not set(f[i]).intersection(f[j])]
    uv=np.array([x.uv for x in m.uv_layers.active.data]).reshape(-1,3,2)*1024
    uvarea=np.abs(np.linalg.det(uv[:,1:]-uv[:,0:1]))*.5
    print('gap mm',round(clearance(p,f)*1000,3),'Edge min',edges.min().round(5),'uvArea min',uvarea.min().round(3),'intersections',bad[:5])
    if bad:print(p[f[bad[0][0]]],p[f[bad[0][1]]])

def clearance(pts,faces):
    # Minimum distance of disjoint triangles. Candidate closest points are
    # edge endpoints, perpendiculars to a face, and interior edge pairs.
    x=pts[faces].astype('d')
    lo=x.min(1);hi=x.max(1)
    ok=np.all(hi[:,None]+.010>=lo,axis=2)
    i,j=np.where(np.triu(ok&ok.T,1))
    split=~np.any(faces[i][:,:,None]==faces[j][:,None,:],axis=(1,2))
    i=i[split];j=j[split]
    if not len(i):return .010
    a=x[i];b=x[j]
    def dot(u,v):return (u*v).sum(-1)
    def size(u):return np.linalg.norm(u,axis=-1)
    def heights(a,b):
        ab=b[:,1]-b[:,0];ac=b[:,2]-b[:,0]
        n=np.cross(ab,ac)
        n/=size(n)[:,None]
        p=a-b[:,0:1]
        t=np.roll(b,-1,axis=1)-b
        left=np.cross(n[:,None],t)
        inside=np.all(dot(a[:,:,None]-b[:,None],left[:,None])>=0,axis=-1)
        return np.where(inside,abs(dot(p,n[:,None])),np.inf).min()
    def edge_to_edge(a,b):
        av=(np.roll(a,-1,axis=1)-a)[:,:,None]
        bv=(np.roll(b,-1,axis=1)-b)[:,None]
        w=b[:,None]-a[:,:,None]
        def to_line(e,d):return size(d-e*np.clip(dot(e,d)/dot(e,e),0,1)[...,None]).min()
        n=np.cross(av,bv);denom=dot(n,n)
        s=dot(np.cross(w,bv),n);t=dot(np.cross(w,av),n)
        good=(denom>1e-24)&(s>0)&(s<denom)&(t>0)&(t<denom)
        middle=np.where(good,abs(dot(w,n))/np.sqrt(np.maximum(denom,1e-24)),np.inf).min()
        return min(to_line(av,w),to_line(bv,-w),middle)
    return min(.010,heights(a,b),heights(b,a),edge_to_edge(a,b))

def inspect_glb():
    import bpy
    from pathlib import Path
    from studio import names
    from package import details
    for name in names:
        path=Path('out',name+'.glb').resolve()
        j,access,data,labels,origin,prim,pos=details(path)
        p,idx=np.unique(pos,axis=0,return_inverse=True)
        f=idx.ravel()[access(prim['indices']).reshape(-1,3)]
        gap=clearance(p,f)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        assert bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=True)=={'FINISHED'}
        ob,=bpy.context.scene.objects
        m=ob.data
        assert ob.name==m.name=='hull' and m.materials[0].name=='solid'
        assert len(m.polygons)==len(f) and len(m.uv_layers)==1
        assert any(n.type=='TEX_IMAGE' and n.image.size[:]==(1024,1024) for n in m.materials[0].node_tree.nodes)
        print('Reimport',name,'clearance (up to 10mm)',round(gap*1000,4))
