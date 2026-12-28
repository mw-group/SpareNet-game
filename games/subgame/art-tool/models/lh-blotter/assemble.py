import bmesh,bpy,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from form import *
def cage():
    # Triangulate once, sharing the exact same surface for baking and in game.
    shape()
    bm=bmesh.new()
    key=bm.faces.layers.int.new('index')
    ixs=bm.verts.layers.int.new('index')
    vert=[bm.verts.new(p/1000) for p in V]
    for i,v in enumerate(vert): v[ixs]=i
    for fi,(_,m,a,u) in enumerate(F):
        if len(a)<3:print('bad face',fi,a)
        f=bm.faces.new([vert[k] for k in a])
        f[key]=fi
    for v in vert:
        if not v.link_edges:bm.verts.remove(v)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
    bm.normal_update()
    normals=np.zeros((len(V),3))
    for v in bm.verts:
        ns=sum((l.face.normal*l.calc_angle() for l in v.link_loops),Vector())
        normals[v[ixs]]=ns.normalized()
    tris=[]; chartsign=defaultdict(list)
    for f in bm.faces:
        ch,m,a,u=F[f[key]]
        idx=[v[ixs] for v in f.verts]
        uv=u[[a.index(k) for k in idx]]
        area=np.linalg.det(uv[1:]-uv[0])
        chartsign[ch].append((area,idx))
        tris.append((ch,m,idx,uv))
    for ch,ls in chartsign.items():
        sign=np.sign(sum(q[0] for q in ls))
        bad=[ix for ar,ix in ls if ar*sign<1e-8]
        if bad:print('UV flip',ch,len(bad),bad[:5])
    print('Volume',bm.calc_volume(signed=True),'topology',len(bm.verts),len(bm.edges),len(bm.faces))
    for f in bm.faces:
        ht=2*f.calc_area()/max(e.calc_length() for e in f.edges)
        if ht<.008:print('altitude',F[f[key]][0],round(ht*1000,2),[v[ixs] for v in f.verts])
    bm.free()
    return tris,normals
def intersections(tris,verts,verbose=True):
    idx=[t[2] for t in tris]
    tree=BVHTree.FromPolygons(verts,idx,all_triangles=True)
    bad=defaultdict(list)
    for a,b in tree.overlap(tree):
        if a>=b or set(idx[a]).intersection(idx[b]):continue
        bad[tris[a][0],tris[b][0]].append((idx[a],idx[b]))
    if verbose:
        for (a,b),l in bad.items():print('intersect',a,b,len(l),l[0])
    return bad
def proxy(arm,tris,normals):
    palette={'screen':'172942','gasket':'3b4f61','rearhead':'f1f0e3','chrome':'99afc0','ruby':'ff5354','neck':'61657a','ear':'ffaa0e','gold':'fabb12','arm':'97b1c6','glove':'ffb41a','gauntlet':'bf712e','hood':'09b8a7','well':'0db2a5','side':'14b4a6','seat':'30444d','stern':'15a89d','brass':'ffb427','pad':'353849','under':'373543','column':'2a3341','wheel':'2a3145','lamp':'fff1ac'}
    me=bpy.data.meshes.new('Draft')
    me.from_pydata(np.array(V)*.001,[],[t[2] for t in tris])
    ob=bpy.data.objects.new('Draft',me)
    bpy.context.scene.collection.objects.link(ob)
    ca=me.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='CORNER')
    for i,(n,m,ix,u) in enumerate(tris):
        c=np.array(list(bytes.fromhex(palette.get(m,'f3f7ff'))))/255
        for j,k in enumerate(ix):
            a,b,d=normals[k]
            ca.data[3*i+j].color=(*(c**2.2*(.65+.38*d-.19*a-.15*b)),1)
    return ob
def animate(arm,act,frame):
    arm.animation_data_create()
    arm.animation_data.action=None
    for pb in arm.pose.bones:pb.matrix_basis.identity()
    arm.animation_data.action=bpy.data.actions[act]
    arm.animation_data.action_slot=bpy.data.actions[act].slots[0]
    bpy.context.scene.frame_set(int(frame),subframe=float(frame%1))
def testanim(arm,tris):
    vs=np.column_stack((np.array(V)*.001,np.ones(len(V))))
    from collections import Counter
    for act in bpy.data.actions:
        count=Counter()
        for f in np.arange(act.frame_range[0],act.frame_range[1]+.25,.5):
            animate(arm,act.name,f)
            p=np.zeros((len(V),3))
            for b in arm.pose.bones:
                t=np.array(b.matrix @ b.bone.matrix_local.inverted())
                w=np.array([a.get(b.name,0) for a in W])
                p+=(vs@t.T)[:,:3]*w[:,None]
            bad=intersections(tris,p*1000,False)
            for k,l in bad.items():
                count[tuple(sorted(k))]+=len(l)
        print(act.name, "overlaps",sum(count.values()))
        assert not count, count
