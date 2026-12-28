import bpy,bmesh,shape as geo
import numpy as np
from mathutils.bvhtree import BVHTree
def create(body):
    # omit unused internal grid points under extrusion openings
    remap=sorted(set(i for f in geo.F for i in f))
    keys={j:i for i,j in enumerate(remap)}
    mesh=bpy.data.meshes.new('player')
    mesh.from_pydata([np.array(geo.V[i])*.001 for i in remap],[],[[keys[i] for i in f] for f in geo.F])
    body.data=mesh
    for i in range(len(mesh.vertices)):
        for name,val in geo.W[remap[i]].items():
            g=body.vertex_groups.get(name) or body.vertex_groups.new(name=name)
            g.add([i],val,'REPLACE')
    bm=bmesh.new();bm.from_mesh(mesh)
    bm.verts.ensure_lookup_table()
    for e in bm.edges:
        if not e.is_manifold: print('nonmanifold',e.index, [tuple(round(c*1000) for c in v.co) for v in e.verts])
        e.seam=len(set(geo.I[p.index] for p in e.link_faces))>1 or tuple(sorted(remap[v.index] for v in e.verts)) in geo.cuts
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    # test self-intersections, measure edges and volume
    print('vol',bm.calc_volume(signed=True),'edges',len(bm.edges),'verts',len(bm.verts),'tris',sum(len(f.verts)-2 for f in bm.faces))
    print('small edges',[(e.index,round(e.calc_length()*1000,1),tuple(round(t*1000) for t in e.verts[0].co)) for e in bm.edges if e.calc_length()<.00799][:45])
    tree=BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
    print('hits',len(hits))
    for i,j in hits[:60]:
        print(' ',i,geo.T[i],j,geo.T[j],*[tuple(round(c*1000) for c in bm.faces[k].calc_center_median()) for k in (i,j)])
    bm.to_mesh(mesh);bm.free();mesh.update()
    mesh.shade_smooth()
    return np.array([geo.A[i] for i in remap])
def unwrap(body,method='ANGLE_BASED'):
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True);bpy.context.view_layer.objects.active=body
    me=body.data
    me.uv_layers.new(name='Paint')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method=method,margin=.001)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=me.uv_layers.active.data
    for p in me.polygons:
        factor={'face':1.45,'nose':1.5,'ear':1.1,'band':1.05,'tail':1,'crown':1.05,'bib':1.12,'sole':.65,'pants':.86,'boot':.9,'flap':.87,'glove':1.13,'digit':1}.get(geo.T[p.index],1)
        if geo.I[p.index].startswith('body'):factor=1.07
        for k in p.loop_indices: uv[k].uv*=factor
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(shape_method='CONCAVE',rotate=True,rotate_method='ANY',margin_method='ADD',margin=.0046)
    bpy.ops.object.mode_set(mode='OBJECT')
    me.calc_loop_triangles()
def audit(ob,sc,arm,allframes=False):
    from collections import Counter
    dg=bpy.context.evaluated_depsgraph_get()
    me=ob.data; me.calc_loop_triangles()
    tris=np.array([t.vertices[:] for t in me.loop_triangles])
    tags=[geo.T[t.polygon_index] for t in me.loop_triangles]
    faces=[t.polygon_index for t in me.loop_triangles]
    tri=tris.tolist()
    vsets=[set(t) for t in tri]
    def measure():
        dg.update()
        ev=ob.evaluated_get(dg)
        co=[v.co[:] for v in ev.data.vertices]
        tree=BVHTree.FromPolygons(co,tri,all_triangles=True)
        hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not vsets[i]&vsets[j]]
        return Counter('+'.join(sorted((tags[i],tags[j]))) for i,j in hits), [(faces[i],faces[j]) for i,j in hits]
    print('rest',measure())
    if not allframes:return
    arm.data.pose_position='POSE'
    for t in arm.animation_data.nla_tracks:t.mute=True
    for name in sorted(x.name for x in bpy.data.actions):
        arm.animation_data.action=bpy.data.actions[name]
        mx=Counter();worst=0
        for f in range(1,int(arm.animation_data.action.frame_range[1])+1):
            sc.frame_set(f)
            c,hits=measure()
            mx=mx|c
            if len(hits)>=worst:
                worst=len(hits);frame=f;wh=hits
        print(name,frame,worst,dict(mx),wh[:5])
    arm.data.pose_position='REST'
def gutters(me):
    # Euclidean distance between island boundaries
    uv=np.array([l.uv[:] for l in me.uv_layers.active.data])*1024
    edges={}
    for p in me.polygons:
        for k in p.loop_indices:
            j=(k+1-p.loop_start)%p.loop_total+p.loop_start
            a=tuple(uv[k]);b=tuple(uv[j])
            edges[(a,b)]=p.index
    seg=[(a,b) for (a,b) in edges if (b,a) not in edges]
    ref={}
    def parent(x):
        if x not in ref:ref[x]=x
        if ref[x]!=x:ref[x]=parent(ref[x])
        return ref[x]
    for a,b in edges:ref[parent(b)]=parent(a)
    islands={k:i for i,k in enumerate(set(parent(a) for a,b in edges))}
    ids=np.array([islands[parent(a)] for a,b in seg])
    a,b=np.transpose(np.array(seg),(1,0,2))
    d=10000
    for j in range(0,len(a),90):
        q=a[j:j+90,None]-a[None];v=b-a
        t=np.clip((q*v).sum(2)/(v*v).sum(1),0.,1.)
        dist=np.linalg.norm(q-t[...,None]*v,axis=2)
        dist[ids[j:j+90,None]==ids[None]]=1e6
        d=min(d,dist.min())
    print('gutter',d,'islands',len(islands))
    return float(d),len(islands)
