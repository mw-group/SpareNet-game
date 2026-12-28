import bpy,bmesh,numpy as np,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict,Counter
from form import F,V,W,charts
def build(obj):
    used=sorted({i for tag,loop in F for i,u,t in loop})
    remap={i:k for k,i in enumerate(used)}
    pos=np.array([V[i] for i in used])
    pos[:,2]-=pos[:,2].min()
    pos[:,2]*=1674.21606183/pos[:,2].max()
    print('bounds',pos.min(0),pos.max(0),'used',len(used))
    triangles=[]; data=[]
    for tag,loop in F:
        ids=[remap[o[0]] for o in loop]
        if len(ids)==4:
            p=pos[ids]
            def quality(i,j,k):
                a,b,c=p[i],p[j],p[k]
                n=np.cross(b-a,c-a)
                return n,np.linalg.norm(n)/(np.linalg.norm(b-a)**2+np.linalg.norm(c-a)**2+np.linalg.norm(c-b)**2)
            def score(pattern):
                (a,qa),(b,qb)=[quality(*f) for f in pattern]
                return min(qa,qb)*(.7+.3*a.dot(b)/max(1.e-6,np.linalg.norm(a)*np.linalg.norm(b)))
            pat=max([[(0,1,2),(0,2,3)],[(0,1,3),(1,2,3)]],key=score)
            if tag in ('armR','armL') and max(pt[2] for pt in loop)<.16:
                # Consistent diagonal winding across the twisting shoulder.
                pat=[(0,1,3),(1,2,3)]
        else:pat=[(0,1,2)]
        for pat3 in pat:
            triangles.append([ids[i] for i in pat3])
            data.append((tag,{ids[i]:loop[i][1:] for i in pat3}))
    mesh=bpy.data.meshes.new('Baker')
    mesh.from_pydata(pos*.001,[],triangles)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.normal_update()
    assert all(v.is_manifold for v in bm.verts)
    print('nonmanifold',[(used[e.verts[0].index],used[e.verts[1].index]) for e in bm.edges if not e.is_manifold][:30])
    print('bad verts',[used[e.index] for e in bm.verts if not e.is_manifold][:10])
    short=[(used[e.verts[0].index],used[e.verts[1].index],round(e.calc_length()*1000,1)) for e in bm.edges if e.calc_length()<.008]
    print('short edges',len(short),short[:20])
    for a,b,d in short: print(V[a],V[b])
    print('low area',[(f.index,[used[e.index] for e in f.verts]) for f in bm.faces if f.calc_area()<.000010][:20])
    tree=BVHTree.FromBMesh(bm)
    hits=[(i,j) for i,j in tree.overlap(tree) if j>i and not set(triangles[i])&set(triangles[j])]
    print('collisions',Counter((data[i][0],data[j][0]) for i,j in hits),[(data[i][0],data[j][0],[used[m] for m in triangles[i]],[used[m] for m in triangles[j]]) for i,j in hits ][:15])
    bm.to_mesh(mesh);bm.free()
    mesh.update()
    for p in mesh.polygons:p.use_smooth=True
    obj.data=mesh
    obj.vertex_groups.clear()
    for idx,src in enumerate(used):
        for name,weight in W[src].items():
            group=obj.vertex_groups.get(name) or obj.vertex_groups.new(name=name)
            group.add([idx],float(weight),'REPLACE')
    mesh.uv_layers.new(name='UVMap')
    uv=mesh.uv_layers.active.data
    packs=defaultdict(list)
    for p,(tag,coords) in zip(mesh.polygons,data):
        ox,oy,w,h=charts[tag]
        for idx,li in zip(p.vertices,p.loop_indices):
            u,t=coords[idx]
            uv[li].uv=((ox+u*w)/1024,1-(oy+t*h)/1024)
        packs[tag].append([(i,*coords[i]) for i in p.vertices])
    print('faces',len(mesh.polygons),'vertices',len(used))
    norms=np.array([q.normal[:] for q in mesh.vertices])
    return pos,norms,packs
def diagnostic(obj,base):
    pos,norms,packs=base
    color=obj.data.color_attributes.new('Preview','FLOAT_COLOR','CORNER')
    for p,(tag,_) in zip(obj.data.polygons,[f for f in F for i in range(len(f[1])-2)]):
        for li in p.loop_indices:
            i=obj.data.loops[li].vertex_index
            x,y,z=pos[i];a,b,c=norms[i]
            co=(.69,.34,.2)
            if tag=='body':co=(.99,.59,.12) if z<1045 else (.73,.12,.1)
            if tag=='crown':co=(1,.95,.83) if z>1468 else (.21,.13,.15)
            if tag.startswith('arm') and z>800:co=(1,.61,.1)
            if tag.startswith('leg'):co=(.4,.21,.14) if z>275 else (.85,.55,.2) if z>200 else (.63,.2,.16)
            if tag.startswith('sole'):co=(.13,.09,.12)
            if tag in ('apron','hem','lining'):co=(1,.96,.88)
            if tag=='knot':co=(.98,.18,.12)
            if 'curl' in tag:co=(.19,.1,.13)
            rgb=np.array(co)*(.72+.29*(.73*c-.56*b-.4*a))
            color.data[li].color_srgb=(*rgb,1)
def clearance(base):
    v,n,packs=base
    tags=np.array([tag for tag,faces in packs.items() for _ in faces])
    tris=np.array([[k[0] for k in tri] for faces in packs.values() for tri in faces])
    xyz=v[tris]
    norm=np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]);norm/=np.linalg.norm(norm,axis=1)[:,None]
    tree=BVHTree.FromPolygons(v.tolist(),tris.tolist(),all_triangles=True,epsilon=2.2)
    hits=[]
    for i,j in tree.overlap(tree):
        if i>=j or set(tris[i])&set(tris[j]) or norm[i]@norm[j]<.6:continue
        A,B=xyz[i],xyz[j]
        from mathutils.geometry import closest_point_on_tri
        dist=min((Vector(p)-closest_point_on_tri(Vector(p),*map(Vector,xyz[t]))).length for f,t in [(i,j),(j,i)] for p in xyz[f])
        if dist<4:hits.append((round(dist,2),tags[i],tags[j],list(map(int,tris[i])),list(map(int,tris[j]))))
    print('clearance',len(hits), sorted(hits)[:12])
    assert not hits
    # shell volumes and dimensions
    left=set(range(len(v)));nei=defaultdict(set)
    for tri in tris:
        for i in tri:nei[i].update(tri)
    while left:
        idx=[left.pop()]
        for i in idx:
            idx.extend(left&nei[i])
            left-=nei[i]
        a,b,c=xyz[np.isin(tris[:,0],idx)].transpose(1,0,2)
        print('component',len(idx),len(a),np.sum(a*np.cross(b,c))/6e9)
