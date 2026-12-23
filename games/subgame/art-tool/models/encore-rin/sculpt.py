# Cut away the internal sides of the hair sheets. Perform exact union on the
# head only and re-tessellate the new curves where they meet.
def head_union():
    cut=tag.index('jaw')
    src=bpy.data.meshes.new('carve')
    tip=[list(p.vertices) for p in list(me.polygons)[cut:]]
    cap=list(throat)
    src.from_pydata(V,[],tip+[cap])
    src.update()
    temp=bpy.data.objects.new('carve',src);sc.collection.objects.link(temp)
    bpy.context.view_layer.objects.active=temp;temp.select_set(True)
    atlas=src.uv_layers.new(name='Guide')
    keys=list(tiles)
    for j,p in enumerate(src.polygons[:-1]):
        ii=j+cut
        p.material_index=keys.index(tag[ii])
        for l in p.loop_indices:
            atlas.data[l].uv=UV[ii][F[ii].index(src.loops[l].vertex_index)]
        p.select=tag[ii].startswith(('lock','ear','moon'))
    src.polygons[-1].material_index=200
    temp.select_set(True)
    bm=bmesh.new();bm.from_mesh(src)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.select_mode={'FACE'}
    for f in bm.faces:f.select_set(False)
    for f in bm.faces:
        if f.material_index<200 and keys[f.material_index].startswith(('lock','ear','moon')):f.select_set(True)
    bm.select_flush_mode()
    bm.to_mesh(src);bm.free()
    bpy.context.tool_settings.mesh_select_mode=(False,False,True)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.intersect_boolean(operation='UNION',solver='EXACT',use_self=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    bm=bmesh.new();bm.from_mesh(src)
    print("union",len(bm.verts),len(bm.faces),sum(not e.is_manifold for e in bm.edges),Counter(f.material_index for f in bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.to_mesh(src);bm.free()
    # link-constrained edge collapses through the boolean seam.
    # keep UV cuts and the landmarks across the face.
    points={v.index:np.array(v.co) for v in src.vertices}
    records={}
    for p in src.polygons:
        if p.material_index==200:continue
        key=keys[p.material_index]
        records[p.index]=(list(p.vertices),[np.array(src.uv_layers[0].data[l].uv) for l in p.loop_indices],key)
    bpy.data.objects.remove(temp,do_unlink=True)
    bpy.data.meshes.remove(src)
    offset=min(set(i for f in F[cut:] for i in f)-set(throat))
    orig={tuple(np.round(np.float32(V[i]),3)):i for i in list(throat)+list(range(offset,len(V)))}
    old={k:orig.get(tuple(np.round(p.astype(np.float32),3))) for k,p in points.items()}
    def fixed(k):
        x,y,z=points[k]
        return old[k]!=None and (old[k]<offset or (y<-58 and abs(x)<64 and z<1640) or z>1719.6 or z<1520 and abs(x)<57 or ('moon' in incident[k]))
    def dot(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
    def normal(a,b,c):
        x,y,z=b-a;r,s,t=c-a
        return np.array([y*t-s*z,z*r-t*x,x*s-r*y])
    def project(pts):
        a,b,c=pts
        x,y=b-a;r,s=c-a
        return x*s-r*y
    for iteration in range(35):
        adj=defaultdict(set);refs=defaultdict(set);incident=defaultdict(set)
        for h,(ids,uvs,key) in records.items():
            for i in ids:
                adj[i].update(ids);refs[i].add(h);incident[i].add(key)
        fixedset={i for i in adj if fixed(i)}
        edges=[]
        for i,nbs in adj.items():
            for j in nbs:
                if i>=j or i in fixedset and j in fixedset:continue
                di=points[i]-points[j];ds=dot(di,di)
                if ds>169:continue
                score=ds*(2 if old[i]!=None and old[j]!=None else 1)
                edges.append((score,i,j,ds))
        seen=set();num=0
        for score,i,j,ds in sorted(edges):
            if i in seen or j in seen:continue
            if ds>36 and offset+len(adj)-num-24<=4725:continue
            if min(len(adj[i]),len(adj[j]))<4 or len(adj[i]|adj[j])<=4 or len(adj[i]&adj[j])!=4 or len(refs[i]&refs[j])!=2:continue
            if j in fixedset or (old[i]==None and old[j]!=None and i not in fixedset):i,j=j,i
            # retain crisp junctions between panels
            uvpairs=defaultdict(list)
            for h in refs[i]&refs[j]:
                ids,uvs,key=records[h]
                uvpairs[key].append((uvs[ids.index(i)],uvs[ids.index(j)]))
            for fraction in ([0.] if i in fixedset else [.5,0.,1.]):
                point=points[i]*(1-fraction)+points[j]*fraction
                changes={};good=True
                for h in refs[i]^refs[j]:
                    ids,uvs,key=records[h];k=ids.index(i if i in ids else j)
                    vs=[points[l] for l in ids];n=normal(*vs)
                    vs[k]=point;nn=normal(*vs)
                    if dot(n,nn)<=.05*sqrt(dot(n,n)*dot(nn,nn)) or dot(nn,nn)<.1:
                        good=False;break
                    nu=uvs.copy()
                    for ai,aj in uvpairs[key]:
                        delta=uvs[k]-(ai if i in ids else aj)
                        if np.sum(delta*delta)<1e-7:
                            nu[k]=ai*(1-fraction)+aj*fraction
                            break
                    if project(nu)*project(uvs)<=0:good=False;break
                    inds=ids.copy();inds[k]=i
                    changes[h]=(inds,nu,key)
                if not good:continue
                records.update(changes)
                for h in refs[i]&refs[j]:del records[h]
                points[i]=point;seen.update(adj[i]|adj[j]);num+=1
                break
        if not num:break
    # reattach the boundary and weight the swinging tips by length
    live=sorted(set(k for f,u,key in records.values() for k in f))
    print("reduced",len(live),len(records),'base',offset)
    new={}
    del V[offset:];del W[offset:]
    for k in live:
        p=points[k];x,y,z=p
        if old[k] in throat:
            new[k]=old[k];continue
        a=smooth((1625-z)/127) if any(n.startswith('lock') for n in incident[k]) else 0
        if abs(x)<59 and z<1528:a=0
        wt=mix('head','hair'+side(x),a)
        if 'jaw' in incident[k]:wt=mix('neck','head',sat(.45+(z-1492)*.023))
        new[k]=vtx(x,y,z,wt)
    for ar in [F,UV,tag,lights]:del ar[cut:]
    for ids,uvs,key in records.values():
        F.append(tuple(new[i] for i in ids));UV.append(uvs);tag.append(key);lights.append(int(key=='moon'))
    me.clear_geometry()
    me.from_pydata(np.array(V)*.001,[],F);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('final surface',len(V),sum(len(f)-2 for f in F),sum(not e.is_manifold for e in bm.edges))
    for e in bm.edges:
        if not e.is_manifold:print("EDGE",len(e.link_faces),[tuple(v.co) for v in e.verts])
    bm.to_mesh(me);bm.free();me.update()
head_union()
