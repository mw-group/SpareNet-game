from mathutils.bvhtree import BVHTree
def master(bm,me):
    # High-only finish pass. Small radii on folded steel and the abraded
    # ends of the bluff. The driver adds dense details to the control cage.
    bm.normal_update()
    edges=[e for e in bm.edges if e.is_manifold and e.calc_length()>.025 and e.calc_face_angle(0)>.43 and all(f.material_index==0 for f in e.link_faces)]
    if edges:bmesh.ops.bevel(bm,geom=edges,offset=.006 if asset.startswith('rock') else .0025,segments=3,profile=.57,affect='EDGES',clamp_overlap=False)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bm.normal_update()
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new(asset+'.master',me);scene.collection.objects.link(ob);ob.hide_render=True
    high[asset]=ob
    print('high',asset,len(me.polygons),flush=True)
def transfer(me,labels):
    # Project the close-range ambient field of the high to each game's UVs.
    # Sample on a barycentric lattice. Use the sharpest edge at a shared trim
    # only once, and average repeated impressions during resolve.
    hi=high[asset].data
    tree=BVHTree.FromPolygons([v.co for v in hi.vertices],[p.vertices[:] for p in hi.polygons],all_triangles=True)
    uv=me.uv_layers.active.data
    keep=set('vs vf vb ty ts boards tf tb tt cloth cs cf cb cr bo fl op corrugation hazard lit grip mesh bush rock'.split())
    tau0=2.399963
    dirs=[Vector((cos(i*tau0)*sqrt(1-z*z),sin(i*tau0)*sqrt(1-z*z),z)) for i in range(24) for z in [(i+.5)/12-1]]
    bypage={g:[] for g in layouts.pages(asset)}
    for f in me.polygons:
        if f.area<.00015:continue
        a,b,c=[Vector((uv[l].uv.x*4096,4096-uv[l].uv.y*4096)) for l in f.loop_indices]
        if layouts.rootkey(labels[f.index]) not in keep:continue
        data=bypage[layouts.pages(asset)[int(f.material_index==3)]]
        A,B,C=[me.vertices[i].co for i in f.vertices];n=f.normal
        # Choose the longest UV edge for the first axis
        if (b-c).length>max((a-b).length,(c-a).length):a,b,c,A,B,C=b,c,a,B,C,A
        if (c-a).length>max((a-b).length,(c-b).length):a,b,c,A,B,C=c,a,b,C,A,B
        L=(b-a).length
        if L<1:continue
        du=b-a;dv=c-a;det=du.cross(dv)
        if abs(det)<.8:continue
        dx=((B-A)*dv.y-(C-A)*du.y).normalized()*(1 if det>0 else -1)
        dy=n.cross(dx)*(-1 if det>0 else 1)
        rays=[d for d in dirs if d.dot(n)>.03]
        stride=12 if asset in ("fence","gate","scrub") else (7 if asset.startswith("rock") else 5.8)
        steps=min(460,ceil(abs(det)/L/stride))
        for j in range(steps):
            v=(j+.35)/steps;cols=min(620,ceil(L*(1-v)/stride))
            for i in range(cols):
                u=(i+.5)/cols*(1-v);X=A+(B-A)*u+(C-A)*v;xy=a+du*u+dv*v
                hit,N,idx,r=tree.find_nearest(X,.019)
                if hit is None or N.dot(n)<.32:continue
                ao=0.;curv=0.;pos=hit+N*.0008
                for d in rays:
                    point,m,fi,t=tree.ray_cast(pos,d,.22)
                    if m is not None:
                        ao+=1/(1+(t/.086)**2)
                        if t<.023:curv-=max(.0,1-m.dot(N))
                data.append((xy.x,xy.y,ao/len(rays)*(.19 if f.material_index==1 else 1),N.dot(dx),N.dot(dy),curv/len(rays)+.54*(1-N.dot(n)),max(0,1-X.z/.18)))
    for page,data in bypage.items():
        if data:bakes.setdefault(page,[]).append(np.array(data,'f'))
        print('bake',asset,page,len(data),flush=True)
