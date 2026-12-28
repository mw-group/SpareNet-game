from mathutils.bvhtree import BVHTree
def inspect(mesh):
    tris=[tuple(t.vertices) for t in mesh.loop_triangles]
    bv=BVHTree.FromPolygons([v.co for v in mesh.vertices],tris,all_triangles=True)
    overlap=[]
    for u,v in bv.overlap(bv):
        if u<v and not set(tris[u])&set(tris[v]):overlap.append((u,v))
    if overlap:
        print('intersections',len(overlap))
        errors=Counter()
        for u,v in overlap:
            a=mesh.loop_triangles[u].polygon_index;b=mesh.loop_triangles[v].polygon_index
            errors[tuple(sorted([labels[a],labels[b]]))]+=1
        print(errors)
        if 'debug' in args:
            for u,v in overlap[:200]:
                def info(p):
                    return '%s %s'%(labels[mesh.loop_triangles[p].polygon_index],tuple(round(float(i),1) for i in np.mean([verts[old[i]] for i in tris[p]],axis=0)))
                print(info(u),info(v))
    else:print('No intersections')
top=min(v[2] for v in verts)
unit=1.7292718473/(838-top)
print('scale',unit,'top',top)
old=sorted(set(i for f in faces for i in f))
rev={v:k for k,v in enumerate(old)}
me=bpy.data.meshes.new('Bakery')
me.from_pydata([(x*unit,y*unit,(838-v)*unit) for x,y,v in [verts[i] for i in old]],[],[[rev[j] for j in f] for f in faces])
me.update()
original=body.data
body.data=me
bpy.data.meshes.remove(original)
me.name='body'
body.vertex_groups.clear()
for b in arm.data.bones:
    group=body.vertex_groups.new(name=b.name)
    for k,i in enumerate(old):
        if b.name in weights[i]:group.add([k],weights[i][b.name],'REPLACE')
bm=bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bad=[e for e in bm.edges if not e.is_manifold]
print('verts',len(old),'triangles',sum(len(f)-2 for f in faces),'bad',len(bad),'bad vertices',sum(not v.is_manifold for v in bm.verts))
for e in bad[:12]:print('bad',[(old[v.index],verts[old[v.index]]) for v in e.verts])
for e in bm.edges:
    e.seam=(edge(*(old[v.index] for v in e.verts)) in cuts or len(set(charts[f.index] for f in e.link_faces))>1)
bm.to_mesh(me)
bm.free()
for p in me.polygons:p.use_smooth=True
me.update()
bpy.context.view_layer.update()
inspect(me)
print('dimensions',body.dimensions[:])
if 'clay' in args:
    col=me.color_attributes.new(name='M',domain='CORNER',type='BYTE_COLOR')
    for j,p in enumerate(me.polygons):
        rgb={'skin':'df8151','nose':'c05431','neck':'ae6437','ear':'ce6645','hand':'bb6238','forearm':'cd673b','hair':'392126','scarf':'c52e17','knot':'ed4624','shirt':'ec8c11','sleeve':'ed9111','trouser':'562f24','boot':'91241c','sole':'2c1720','tread':'311720','cuff':'ffb21a','gaiter':'dc8426'}.get(labels[j],'fff0da')
        for i in p.loop_indices:col.data[i].color_srgb=tuple(t/255 for t in bytes.fromhex(rgb))+(1.,)
    c=viewsetup()
    sh=scene.display.shading
    sh.light='STUDIO';sh.show_cavity=True;sh.cavity_type='BOTH'
    for i,a in enumerate([0,90,180,-38,20]):view(c,a,0 if i<4 else 30,(0,0,.864),1.85,550,900,'clay%d'%i)
def proximity():
    from mathutils.geometry import closest_point_on_tri
    tris=[tuple(t.vertices) for t in me.loop_triangles]
    coords=[v.co.copy() for v in me.vertices]
    normals=[t.normal.copy() for t in me.loop_triangles]
    bv=BVHTree.FromPolygons(coords,tris,all_triangles=True,epsilon=.00405)
    short=[]
    for a,b in bv.overlap(bv):
        if b<=a or set(tris[a]) & set(tris[b]):continue
        na=normals[a];nb=normals[b]
        if na.dot(nb)<.45:continue
        A=[coords[i] for i in tris[a]]
        B=[coords[i] for i in tris[b]]
        for p,tri3 in [(p,B) for p in A]+[(p,A) for p in B]:
            n=closest_point_on_tri(p,*tri3)
            diff=n-p
            if diff.length<.004 and min(abs(diff.normalized().dot(N)) for N in (na,nb))>.45:
                short.append((a,b,round(diff.length*1000,2),round(na.dot(nb),3)))
                break
    print('Nearby faces',len(short))
    for a,b,d,n in short[:20]:print([old[j] for j in tris[a]],[old[j] for j in tris[b]],d,n)
if 'near' in args:proximity()
