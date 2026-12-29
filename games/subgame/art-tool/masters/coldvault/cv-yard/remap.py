import layouts
papers=json.load(open('tmp/pages.json'))
def grid_seams(bm):
    # Split long triangles on dark sheet returns in place. bisect_plane also
    # inserts the vertex into the neighbouring edge, preserving adjacency.
    layer=bm.loops.layers.uv.active
    x,y,w,h,_=tiles['tar']
    def underside(f):
        u,v=f.loops[0][layer].uv
        return x<u*4096<x+w and y<(1-v)*4096<y+h
    if asset not in layouts.PAGES:return
    W,H=next(papers[g]['tar'][2:] for g in layouts.pages(asset) if 'tar' in papers[g])
    for axis,span in enumerate(([W,H] if asset.startswith('rock') else [min(W,H)]*3)):
        pitch=(span-4)/1320
        limit=spec[asset][axis];a=0 if axis==2 else -limit/2
        count=ceil(limit/pitch)
        if count<2:continue
        for j in range(1,count):
            at=a+j*limit/count+.00191
            group=[f for f in bm.faces if underside(f) and f.calc_area()>.035 and min(v.co[axis] for v in f.verts)<at-.0001 and max(v.co[axis] for v in f.verts)>at+.0001]
            if not group:continue
            geom=group+list({e for f in group for e in f.edges})+list({v for f in group for v in f.verts})
            d=Vector((0,0,0));d[axis]=1.
            bmesh.ops.bisect_plane(bm,geom=geom,dist=.000002,plane_co=d*at,plane_no=d)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.normal_update()
def remap(me):
    xyz=np.array([[me.vertices[i].co[:] for i in f.vertices] for f in me.polygons])
    uv=me.uv_layers.active.data
    old=np.array([l.uv[:] for l in uv]).reshape(-1,3,2)
    old=(old*[1,-1]+[0,1])*4096
    p,second,labels=layouts.unwrap(asset,xyz,old,tiles,papers)
    uv.foreach_set('uv',np.ascontiguousarray(p/4096*[1,-1]+[0,1],dtype='f').ravel())
    for f,sec in zip(me.polygons,second):
        if sec:f.material_index=3
    me.update()
    return labels
