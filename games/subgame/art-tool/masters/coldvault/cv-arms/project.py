def arrayprop(a,key,n,dtype='f'):
    ar=np.empty(len(a)*n,dtype)
    a.foreach_get(key,ar)
    return ar.reshape(len(a),n)
def dumpmesh(s,high,organic):
    m=s.me
    if high and not organic:
        ob=bpy.data.objects.new('Tooling',m);sc.collection.objects.link(ob)
        bevel=ob.modifiers.new('Break edges','BEVEL')
        bevel.segments=4;bevel.width=.27;bevel.angle_limit=.52;bevel.use_clamp_overlap=True
        bevel.harden_normals=True
        weighted=ob.modifiers.new('Planar fields','WEIGHTED_NORMAL');weighted.keep_sharp=True
        m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(ob,do_unlink=True)
    if high and organic:
        for f in m.polygons:f.use_smooth=True
    if not high:m.calc_tangents()
    idx=arrayprop(m.loops,'vertex_index',1,'i').reshape(-1)
    a=[arrayprop(m.vertices,'co',3)[idx],arrayprop(m.corner_normals,'vector',3)]
    if high and organic:
        uv=arrayprop(m.uv_layers.active.data,'uv',2)*4096
        uv[:,1]=4096-uv[:,1];a.append(uv)
    if not high:
        uv=arrayprop(m.uv_layers.active.data,'uv',2)*4096
        uv[:,1]=4096-uv[:,1]
        a.extend([arrayprop(m.loops,'tangent',3),arrayprop(m.loops,'bitangent_sign',1),uv])
    m.calc_loop_triangles()
    loops=arrayprop(m.loop_triangles,'loops',3,'i')
    return np.column_stack(a)[loops]
def project(name,high,low,organic=False):
    with open('tmp/'+name+'.bin','wb') as f:
        H=np.concatenate([dumpmesh(s,True,organic) for s in high])
        L=np.concatenate([dumpmesh(s,False,organic) for s in low])
        print('Source',name,len(H),'target',len(L),flush=True)
        f.write(struct.pack('iiiff',len(H),len(L),12,2.2 if organic else .58,46 if organic else 24))
        H[:,:,:6].tofile(f);L.tofile(f)
        if organic:H[:,:,6:].tofile(f)
