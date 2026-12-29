lite=False
stage('tailoring')
stage('forms')
def getarr(vs,key,n,dt='f'):
    values=np.empty(len(vs)*n,dt);vs.foreach_get(key,values)
    return values.reshape(-1,n)
def putarr(vs,key,a):vs.foreach_set(key,np.ascontiguousarray(a,dtype='f').ravel())
tags=sorted(set(regions))
def build_surface():
    me=bpy.data.meshes.new('Control net')
    me.from_pydata([world(p) for p in verts],[],polys)
    uv=me.uv_layers.new(name='Cut')
    putarr(uv.data,'uv',np.asarray([xy for t in tex for xy in t])/np.array([1024,-1024])+[0,1])
    me.attributes.new(name='part',type='INT',domain='FACE').data.foreach_set('value',np.asarray([tags.index(r) for r in regions],'i'))
    for j in range(4):putarr(me.attributes.new(name='coord'+str(j),type='FLOAT',domain='POINT').data,'value',np.array(meta)[:,j])
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    # Retain the thickness at the rolled terminal edges of the shield
    layer=bm.edges.layers.float.new('crease_edge')
    group=bm.faces.layers.int.get('part')
    for edge in bm.edges:
        parts={tags[f[group]] for f in edge.link_faces}
        if len(parts)==2 and 'rim' in parts:edge[layer]=.64
        if len(parts)==2 and 'sole' in parts:edge[layer]=.52
    print('base open edges',sum(not e.is_manifold for e in bm.edges))
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new('body',me);sc.collection.objects.link(ob)
    return ob
body=build_surface()
stage('rig')
cage=body
def fit(ob):
    me=ob.data
    uv=getarr(me.uv_layers.active.data,'uv',2)*[1024,-1024]+[0,1024]
    ids=getarr(me.attributes['part'].data,'value',1,'i').ravel()
    labs=np.repeat(ids,getarr(me.polygons,'loop_total',1,'i').ravel())
    ix=getarr(me.loops,'vertex_index',1,'i').ravel()
    co=getarr(me.vertices,'co',3)
    q=co/S*[1,1,-1]+[0,770,1004]
    no=getarr(me.vertices,'normal',3)
    st=np.column_stack([getarr(me.attributes['coord'+str(j)].data,'value',1) for j in range(4)])
    fields=np.column_stack([q,st,no])
    # average only the displacement at seams
    delta=np.zeros((len(ix),3),'f')
    for k,r in enumerate(tags):
        loc=np.flatnonzero(labs==k)
        z,shift=sculpt(r,*fields[ix[loc]].T,*uv[loc].T)
        delta[loc]=z[:,None]*no[ix[loc]]+shift
    change=np.column_stack([np.bincount(ix,w) for w in delta.T])/np.bincount(ix)[:,None]
    co+=S*change
    # ground and crown registration
    co[:,2]-=co[:,2].min()*cubic((.027-co[:,2])/.012)
    # Fit the radio clip against the harness at each tessellation level
    take=np.unique(ix[np.isin(labs,[tags.index(tag) for tag in ('mic','lead','case','aerial')])])
    off=-3.7 if len(co)>100000 else (1.36 if lite else .32)
    co[take,1]+=S*off*cubic((co[take,2]-1.332)/.064)
    for ind,h in [('hat',1.78),('glass0',1.78+22*S)]:
        choose=np.unique(ix[labs==tags.index(ind)])
        top=co[choose,2]
        co[choose,2]+=(h-top.max())*cubic((top.max()-top)/-.028+1)
    putarr(me.vertices,'co',co)
    me.update()
def tessellate(level,name):
    ob=cage.copy();ob.data=cage.data.copy();sc.collection.objects.link(ob)
    ob.name=name;ob.modifiers.clear()
    active(ob)
    if level:
        sub=ob.modifiers.new('Limit','SUBSURF')
        sub.uv_smooth='NONE'
        sub.levels=level;sub.quality=5;sub.use_limit_surface=True
        bpy.ops.object.modifier_apply(modifier=sub.name)
    if not level:
        smooth=ob.modifiers.new("Relax","SMOOTH");smooth.factor=.26;smooth.iterations=1
        bpy.ops.object.modifier_apply(modifier=smooth.name)
    fit(ob)
    tri=ob.modifiers.new('Diagonal','TRIANGULATE')
    tri.quad_method='BEAUTY'
    bpy.ops.object.modifier_apply(modifier=tri.name)
    log(name,len(ob.data.vertices),len(ob.data.polygons))
    return ob
def check_mesh(ob):
    me=ob.data
    bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    pairs=[]
    def co(v):return tuple(round(x,2) for x in (v.co.x/S,v.co.y/S+770,1004-v.co.z/S))
    for a,b in tree.overlap(tree):
        if a>=b:continue
        f=bm.faces[a];g=bm.faces[b]
        if set(f.verts).intersection(g.verts):continue
        pairs.append(str([co(v) for v in f.verts])+' '+str([co(v) for v in g.verts]))
    log('intersections',len(pairs),'area issues',sum(f.calc_area()<1e-11 for f in bm.faces),'open',sum(not e.is_manifold for e in bm.edges))
    Path('tmp/'+ob.name+'.txt').write_text('\n'.join(pairs))
    bm.free()
def game(ob,target):
    active(ob)
    if len(ob.data.polygons)>target:
        mod=ob.modifiers.new('Simplify','DECIMATE')
        mod.ratio=target/len(ob.data.polygons)
        mod.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=mod.name)
    me=ob.data
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.update()
    # Enforce the rigid zones after subdivision. Leave the joints soft.
    vecs=getarr(me.vertices,'co',3)
    zones=getarr(me.attributes['part'].data,'value',1,'i').ravel()
    for region,driver,lower,upper in [('hat','head',0,2),('body','chest2',1.13,1.375),('leg.L','leg2.L',.439,.596),('leg.R','leg2.R',.439,.596)]:
        sel=np.unique(getarr(me.loops,'vertex_index',1,'i').reshape(-1,3)[zones==tags.index(region)])
        sel=sel[(vecs[sel,2]>lower)&(vecs[sel,2]<upper)].tolist()
        for other in ob.vertex_groups:other.remove(sel)
        ob.vertex_groups[driver].add(sel,1.0,'REPLACE')
    check_mesh(ob)
    bind(ob)
    return ob
if 'draft' not in args and 'cache' not in args:
    high=tessellate(3,'high')
    high.hide_render=True
    check_mesh(high)
cage.name='Pattern';cage.hide_render=True
body=game(tessellate(1,'body'),39960)
oldcage=cage
lite=True
stage('surface');stage('uniform');stage('portrait');stage('equipment');stage('tailoring');stage('forms')
cage=build_surface();cage.name='Distance net';cage.hide_render=True
for bone in rig.data.bones:cage.vertex_groups.new(name=bone.name)
for i,w in enumerate(weights):
    for key,value in w.items():
        if value>0:cage.vertex_groups[key].add([i],value,'REPLACE')
far=game(tessellate(0,'far'),8950)
stage('charts')
if 'depth' in args:stage('probe')
if 'study' not in args:
    stage('atlas')
    stage('finish')
