"""Fit accessories at the cage level and remove covered interiors."""
from collections import Counter
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from design import F,V,charts
def fit():
    # Establish priority between base layers and their fittings.
    main={'sole','sneaker','rubber','waist','trousers','face','jaw','crown','neck','hand','arm','finger','shirt','cuff','tuck','belt','watchband','yoke','vest'}
    high={'lace':4,'knot':3,'blued':4,'collar':3,'lock':4,'brass':3,'flap':2,'bun':1,'dial':2,'pouch':1}
    ids=[];tags=[];fs=[]
    for i,(p,uv,c) in enumerate(F):
        for j in range(1,len(p)-1):
            ids.append((p[0],p[j],p[j+1]));tags.append(charts[c][0]);fs.append(i)
    n=len(V);parent=list(range(n))
    def root(i):
        while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in ids:parent[root(i)]=parent[root(j)]=root(k)
    shells=[root(p[0]) for p in ids]
    mainroot=Counter(shells).most_common(1)[0][0]
    rank=[0 if sh==mainroot else high.get(tag,2) for tag,sh in zip(tags,shells)]
    tri=np.array(ids)
    v=np.array(V)
    original=v.copy()
    edges=np.array(list(set((i,j) for a,b,c in ids for i,j in [(a,b),(b,c),(c,a),(b,a),(c,b),(a,c)])))
    l,r=edges.T
    count=np.maximum(1,np.bincount(l,minlength=n))[:,None]
    def avg(diff):
        return np.array([np.bincount(l,weights=y,minlength=n) for y in diff[r].T]).T/count
    # Resolve parallel contact over a few adjacent loops instead of pushing a single vertex.
    for sweep in range(13):
        smooth=v*.78+avg(v)*.22
        a,b,c=smooth[tri].transpose(1,0,2)
        norm=np.cross(b-a,c-a)
        norm/=np.maximum(1.e-7,np.linalg.norm(norm,axis=1)[:,None])
        tree=BVHTree.FromPolygons(smooth.tolist(),ids,all_triangles=True)
        pts=((a+b+c)/3).tolist();norms=norm.tolist()
        moves=[];ix=[]
        for i in range(len(ids)):
            if not rank[i] and tags[i] not in ('face','crown','belt','sneaker','vest','waist','shirt','yoke'):continue
            pt=Vector(pts[i]);nr=Vector(norms[i])
            nearest=4.54;mate=-1
            for h,d,j,dist in tree.find_nearest_range(pt,4.54):
                if shells[i]==shells[j] or dist>=nearest or d.dot(nr)<.87:continue
                nearest=dist;mate=j;other=d;delta=pt-h
            if mate<0:continue
            outer,inner=(i,mate) if rank[i]>=rank[mate] else (mate,i)
            shift=other if outer==i else nr
            if rank[i]==rank[mate] or tags[outer]=='lace' and tags[inner]=='trousers':
                shift=delta.normalized()
            strength=min(2.6,4.54-nearest)
            if rank[inner]==0 and tags[inner] in ('face','crown','sneaker','waist','belt'):
                moves.extend([tuple(shift*(-strength*.52))]*3);ix.extend(ids[inner]);strength*=.69
            moves.extend([tuple(shift*strength)]*3);ix.extend(ids[outer])
        if not ix:break
        dv=np.zeros_like(v);np.add.at(dv,ix,moves)
        dv/=np.maximum(1,np.bincount(ix,minlength=n))[:,None]
        dv=.46*dv+.34*avg(dv)+.2*avg(avg(dv))
        deform=v-original+.71*dv
        deform=.91*deform+.09*avg(deform)
        v=original+deform/np.maximum(1,np.linalg.norm(deform,axis=1)[:,None]/5)
    # Omit buried base faces only where a surrounding attached piece encloses them.
    # Probe around the normal as well as along it, including near each corner.
    tree=BVHTree.FromPolygons(v.tolist(),ids,all_triangles=True)
    from math import cos,sin
    dead=set()
    for i,(x,y,z) in enumerate(ids):
        if tags[i] not in ('face','crown','bun','ear','belt','waist','vest','watchband','pouch','shirt','sneaker','trousers','brass','lock'):continue
        pt=Vector((v[x]+v[y]+v[z])/3);normal=Vector(norms[i])
        hit=tree.ray_cast(pt+normal*.12,normal,32)
        if hit[0]==None or shells[i]==shells[hit[2]]:continue
        if rank[i]==0 and tags[i] not in ('face','crown','belt','sneaker','vest','watchband'):continue
        side=normal.orthogonal().normalized()
        across=normal.cross(side)
        directions=[normal]+[normal*.17+side*(.985*cos(j*1.0472))+across*(.985*sin(j*1.0472)) for j in range(6)]
        def buried():
            for q in [pt]+[pt.lerp(Vector(v[k]),.86) for k in ids[i]]:
                for d in directions:
                    h=tree.ray_cast(q+normal*.08,d,42)
                    if h[0]==None or shells[h[2]]==shells[i]:return False
            return True
        if buried():dead.add(i)
    cover=Counter(fs[i] for i in dead)
    remove=[i for i,cnt in cover.items() if cnt==len(F[i][0])-2]
    print('Removed fully covered faces',len(remove),Counter(charts[F[i][2]][0] for i in remove))
    for i in sorted(remove,reverse=True):F.pop(i)
    V[:]=[tuple(p) for p in v]
def finalize(mesh):
    # After triangulation, measure against the actual exported planes.
    mesh.calc_loop_triangles()
    points=np.array([p.co[:] for p in mesh.vertices])*1000
    ids=[tuple(p.vertices) for p in mesh.loop_triangles]
    parent=list(range(len(points)))
    def root(i):
        while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
        return i
    for i,j,k in ids:parent[root(i)]=parent[root(j)]=root(k)
    shells=[root(p[0]) for p in ids]
    main=Counter(shells).most_common(1)[0][0]
    t=np.array(ids)
    edges=np.array([(e.vertices[0],e.vertices[1]) for e in mesh.edges])
    l,r=np.vstack([edges,edges[:,::-1]]).T
    count=np.maximum(1,np.bincount(l,minlength=len(points)))[:,None]
    def avg(diff):
        return np.array([np.bincount(l,weights=y,minlength=len(points)) for y in diff[r].T]).T/count
    orig=points.copy()
    best,score=points.copy(),1e9
    scan=np.arange(len(t))
    for step in range(24):
        a,b,c=points[t].transpose(1,0,2)
        normals=np.cross(b-a,c-a)
        normals/=np.maximum(.000001,np.linalg.norm(normals,axis=1)[:,None])
        tree=BVHTree.FromPolygons(points.tolist(),ids,all_triangles=True)
        centers=((a+b+c)/3).tolist();normals=normals.tolist()
        ix=[];moves=[];total=0
        for i in scan:
            n=Vector(normals[i]);pt=Vector(centers[i])
            near=4.17;mate=-1
            for h,d,j,dist in tree.find_nearest_range(pt,4.17):
                if shells[i]==shells[j] or dist>=near or d.dot(n)<.895:continue
                near=dist;mate=j;shift=(pt-h).normalized()
            if mate<0:continue
            if near<4.:total+=1
            q=.76 if shells[mate]==main else (.24 if shells[i]==main else .5)
            offset=shift*min(1.6,4.21-near)
            moves.extend([tuple(offset*q)]*3+[tuple(offset*(q-1))]*3);ix.extend(ids[i]);ix.extend(ids[mate])
        if total<score:best=points.copy();score=total
        if total==0:break
        diff=np.zeros_like(points);np.add.at(diff,ix,moves)
        diff/=np.maximum(1,np.bincount(ix,minlength=len(points)))[:,None]
        diff=.72*diff+.28*avg(diff)
        deformation=points-orig+diff
        points=orig+deformation/np.maximum(1,np.linalg.norm(deformation,axis=1,keepdims=True)/3.7)
    print("Final fitting",step,score,flush=True)
    mesh.vertices.foreach_set('co',(best*.001).astype('f').ravel());mesh.update()
