def measure(ob):
    me=ob.data
    tri=getarr(me.loops,'vertex_index',1,'i').reshape(-1,3)
    ids=getarr(me.attributes['part'].data,'value',1,'i').ravel()
    co=getarr(me.vertices,'co',3)
    q=co/S*[1,1,-1]+[0,770,1004]
    print(ob.name)
    for surface,other,part in [('body','mic',0),('body','lead',1),('mic','lead',-1),('hat','glass1',0),('glass0','glass1',0)]:
        tree=BVHTree.FromPolygons(co.tolist(),tri[ids==tags.index(surface)].tolist(),all_triangles=True)
        cols=[]
        for k in np.unique(tri[ids==tags.index(other)]):
            x,y,z=q[k]
            if part and part*(z-300)<0:continue
            hit,normal,idx,dist=tree.find_nearest(co[k])
            cols.append((round(dist*1000,3),k,tuple(round(float(a),2) for a in q[k])))
        print(surface,other,'gap',sorted(cols)[:3])
    print('heel',np.sort(co[:,2])[:8])
measure(body);measure(far)
