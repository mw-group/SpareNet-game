def chart(o):
    me=o.data
    P=np.array([tuple(v.co) for v in me.vertices])
    F=np.array([tuple(t.vertices) for t in me.loop_triangles])
    uv=np.array([tuple(v.uv) for v in me.uv_layers.active.data])*4096
    T=uv[np.array([tuple(t.loops) for t in me.loop_triangles])]
    xyz=P[F]
    area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)*.5
    a=T[:,1]-T[:,0];b=T[:,2]-T[:,0]
    px=np.abs(a[:,0]*b[:,1]-b[:,0]*a[:,1])*.5
    density=np.sqrt(px/area)/100
    under=density<11.998
    cent=T.mean(axis=1)
    problem={}
    for t,(x,y,w,h) in enamel.tiles.items():
        q=under&(cent[:,0]>x)&(cent[:,0]<x+w)&(4096-cent[:,1]>y)&(4096-cent[:,1]<y+h)
        if area[q].sum()>.008:problem[t]=[round(float(v),2) for v in (area[q].sum(),np.average(density[q],weights=area[q]),area[q].max())]
    if sum(under):print('under',np.round(xyz[under][:7],3))
    print('DENSITY',o.name,round(area.sum(),2),round(area[under].sum(),2),problem)
for group in assets.values():
    for o in group:chart(o)
