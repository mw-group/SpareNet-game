import bpy,bmesh,numpy as np
from mathutils.bvhtree import BVHTree
from collections import Counter
import sprig as m

def build():
    mesh=bpy.data.meshes.new('seed')
    mesh.from_pydata(m.P/1000,[],m.faces.tolist())
    mesh.update()
    obj=bpy.data.objects.new('seed',mesh)
    bpy.context.collection.objects.link(obj)
    for i,weights in enumerate(m.weights):
        for key,w in weights.items():
            if w>.0001:
                group=obj.vertex_groups.get(key) or obj.vertex_groups.new(name=key)
                group.add([i],w,'REPLACE')
    uv=mesh.uv_layers.new(name='Gouache')
    data=mesh.attributes.new('param','FLOAT2','CORNER')
    names=list(m.boxes)
    cloth=mesh.attributes.new('cloth','INT','FACE')
    t=[];d=[]
    for i,(name,q,vals,shine) in enumerate(m.attr):
        x,y,w,h=m.boxes[name]
        t.extend((q*[w-x,h-y]+[x,y])/[512,-512]+[0,1])
        d.extend(vals)
        cloth.data[i].value=names.index(name)
        mesh.polygons[i].material_index=shine
        mesh.polygons[i].use_smooth=True
    mesh.uv_layers.active.data.foreach_set('uv',np.array(t,dtype='f').ravel())
    mesh.attributes['param'].data.foreach_set('vector',np.array(d,dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    print('nonmanifold edges',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
    assert all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh);bm.free();mesh.update()
    return obj

def audit(obj,verbose=False):
    me=obj.data
    points=np.array([v.co[:] for v in me.vertices])*1000
    faces=np.array([p.vertices[:] for p in me.polygons])
    uv=np.array([u.uv[:] for u in me.uv_layers.active.data]).reshape(-1,3,2)*512
    a,b,c=uv.transpose(1,0,2)
    area=((c-a)[:,0]*(b-a)[:,1]-(c-a)[:,1]*(b-a)[:,0])*.5
    names=list(m.boxes)
    tags=[names[x.value] for x in me.attributes['cloth'].data]
    print('area',sum(abs(area))/512**2,'UV flips')
    for name in names:
        ids=np.flatnonzero(np.array(tags)==name)
        flips=ids[area[ids]*np.sign(np.median(area[ids]))<=0]
        if len(flips):print(name,len(flips),flips[:24],area[flips[:10]].round(2))
        assert not len(flips)
    def tag(i):return tags[i]
    def detail(lst):
        for i,j in lst[:40]:
            print(tag(i),i,faces[i],points[faces[i]].mean(0).round(1),tag(j),j,points[faces[j]].mean(0).round(1))
    tree=BVHTree.FromPolygons(points,faces,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i])&set(faces[j])]
    print('physical hits',len(hits),Counter((tag(i),tag(j)) for i,j in hits))
    if verbose:detail(hits)
    assert not hits
    tree=BVHTree.FromPolygons(np.column_stack((uv.reshape(-1,2),np.zeros(len(faces)*3))),np.arange(3*len(uv)).reshape(-1,3),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i])&set(faces[j])]
    print('uv hits',len(hits),Counter((tag(i),tag(j)) for i,j in hits))
    if verbose:detail(hits[:15])
    assert not hits
    edges=np.array([e.vertices[:] for e in me.edges])
    length=np.linalg.norm(points[edges[:,0]]-points[edges[:,1]],axis=1)
    print('short edges',Counter(m.parts[i] for i,j in edges[length<14]),'min',length.min())
    assert length.min()>=14
    if verbose:
        for i,j in edges[length<14][:30]:print(m.parts[i],i,j,np.round(points[i],1),np.round(points[j],1))
    print('bounds',points.min(0).round(2),points.max(0).round(2),np.ptp(points,axis=0).round(2))
    return sum(abs(area))/512**2

def pinches(obj):
    me=obj.data
    faces=np.array([p.vertices[:] for p in me.polygons])
    n=np.array([p.normal[:] for p in me.polygons])
    sides={}
    for k,f in enumerate(faces):
        for u,v in zip(f,np.roll(f,1)):sides[u,v]=k
    bad=sorted((np.dot(n[k],n[sides[v,u]]),k,u,v) for (u,v),k in sides.items() if u<v and np.dot(n[k],n[sides[v,u]])<-.2)
    print('sharp folds',len(bad),Counter(m.parts[u] for _,k,u,v in bad))
    for d,k,u,v in bad[:24]: print(k,round(float(d),2),m.parts[u],u,v,np.round((m.P[u]+m.P[v])/2))

def collisions(obj,arm):
    import rig
    worst=0
    deps=bpy.context.evaluated_depsgraph_get()
    faces=np.array([p.vertices[:] for p in obj.data.polygons])
    names=list(m.boxes)
    labels=[names[t.value] for t in obj.data.attributes['cloth'].data]
    sets=[set(f) for f in faces]
    near=[set() for i in m.P]
    for f in faces:
        for i in f:near[i].update(f)
    tight=[]
    edges=np.array([e.vertices[:] for e in obj.data.edges])
    total=0
    for a in bpy.data.actions:
        ct=Counter();peak=[]
        ground=[]
        for frame in range(1,int(a.frame_range[1])+1):
            rig.action(arm,a.name,frame)
            eo=obj.evaluated_get(deps)
            pts=np.empty(len(obj.data.vertices)*3,'f')
            eo.data.vertices.foreach_get('co',pts)
            p=pts.reshape(-1,3)
            ground.append((float(p[:,2].min()),frame,int(p[:,2].argmin())))
            total+=1
            tree=BVHTree.FromPolygons(p,faces,all_triangles=True)
            if tree:
                for u,q in enumerate(p):
                    for _,normal,i,d in tree.find_nearest_range(q,.006):
                        if sets[i]&near[u]:continue
                        if normal.dot(eo.data.vertices[u].normal)>.6:
                            tight.append((round(d,5),a.name,frame,u,i))
                gap=np.linalg.norm(p[edges[:,0]]-p[edges[:,1]],axis=1)
                if gap.min()<.006:
                    pair=edges[gap.argmin()]
                    print('compression',a.name,frame,gap.min(),pair,m.P[pair].round(2),p[pair].round(4))
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not sets[i]&sets[j]]
            for i,j in pairs:ct[labels[i],labels[j]]+=1
            peak.append((len(pairs),frame,[(i,j) for i,j in pairs]))
        n,fr,issues=max(peak)
        worst=max(worst,n)
        z,f,i=min(ground)
        print('lowest',a.name,f,round(z*1000,2),i,m.parts[i],m.P[i].round())
        if n:
            print('touches',a.name,n,fr,ct,issues[:6])
    rig.action(arm,None,1)
    print(total,'frames tested. Max intersecting pairs',worst)
    print('clearance through motion',len(tight),sorted(tight)[:10])
    assert not tight
    return worst
def clear(obj):
    # Different charts have disjoint padded bounds, even at the ends of the whips.
    import packing
    uv,small,groups=packing.sets(obj)
    bounds=[(uv[ix].min(0)*.5,uv[ix].max(0)*.5) for sections in groups.values() for ix in sections]
    gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('charts',len(bounds),'gap',round(gap,3))
    assert gap>=8 and len(bounds)==len(m.boxes)
    me=obj.data
    bm=bmesh.new();bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    close=[]
    for v in bm.verts:
        for p,n,i,d in tree.find_nearest_range(v.co,.00601):
            f=bm.faces[i]
            if v in f.verts:continue
            if n.dot(v.normal)>.6:
                close.append((v.index,i,round(d,6)))
    print('6mm clearance',len(close),close[:12])
    for k,i,d in close:
        bm.verts.ensure_lookup_table()
        print(k, m.P[k].round(), i,[(v.index, m.P[v.index].round()) for v in bm.faces[i].verts],[(f.index) for f in bm.verts[k].link_faces])
    bm.free()
    assert not close
    return len(bounds),gap
