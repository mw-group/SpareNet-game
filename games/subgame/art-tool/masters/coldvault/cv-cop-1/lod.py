# Thin, translucent returns need a deliberate silhouette reduction. Reconnect
# eight shield arcs directly, then reduce only the opaque surface.
def shield_lod(bm,far):
    uv=bm.loops.layers.uv.active
    w=bm.verts.layers.deform.active
    points={}
    for k,i in glass.items():
        if k[0]%2 or k[1]==1:continue
        p=bm.verts.new(world(verts[i]))
        p[w][far.vertex_groups['head'].index]=1
        points[k]=p
    def add(keys,st):
        f=bm.faces.new([points[k] for k in keys])
        f.material_index=1
        f.smooth=True
        for l,(x,y) in zip(f.loops,st):
            l[uv].uv=(x/1024,1-y/1024)
    for layer in (0,1):
        rec=(548,777) if not layer else (789,965)
        for i in range(0,16,2):
            ij=[(i,0),(i+2,0),(i+2,2),(i,2)]
            add([(k,l,layer) for k,l in ij],[(lerp(*rec,k/16),1018-137*l/2) for k,l in ij])
    border=edge[::2]
    for i,a in enumerate(border):
        b=border[(i+1)%len(border)]
        add([(*a,0),(*a,1),(*b,1),(*b,0)],[(976,881+i*7.6),(1018,881+i*7.6),(1018,888.6+i*7.6),(976,888.6+i*7.6)])
    faces=[f for f in bm.faces if f.material_index==1]
    bmesh.ops.recalc_face_normals(bm,faces=faces)
    bmesh.ops.triangulate(bm,faces=faces,quad_method='BEAUTY')
def get_far():
    far=body.copy();far.data=body.data.copy()
    sc.collection.objects.link(far)
    active(far)
    far.modifiers.clear()
    mask=far.vertex_groups.new(name='reduce')
    mask.add(list(range(len(verts))),1,'REPLACE')
    mask.add([i for i,(x,y,v) in enumerate(verts) if abs(x)>149 and v>=534],.975,'REPLACE')
    bm=bmesh.new();bm.from_mesh(far.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in glass.values()],context='VERTS')
    bm.to_mesh(far.data);bm.free()
    dec=far.modifiers.new('Distance','DECIMATE')
    dec.ratio=1728/len(far.data.polygons)
    dec.vertex_group=mask.name
    dec.vertex_group_factor=.13
    dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=dec.name)
    far.vertex_groups.remove(far.vertex_groups['reduce'])
    bind(far)
    me=far.data
    bm=bmesh.new();bm.from_mesh(me)
    shield_lod(bm,far)
    for p in bm.verts:
        if p.co.z<.002:p.co.z=0
    print('reduced',len(bm.verts),len(bm.faces),sum(not e.is_manifold for e in bm.edges), 'zero',sum(f.calc_area()<1e-11 for f in bm.faces))
    bm.to_mesh(me);bm.free();me.update()
    inspect(me,'distant')
    body.hide_render=True
    return far
far=get_far()
