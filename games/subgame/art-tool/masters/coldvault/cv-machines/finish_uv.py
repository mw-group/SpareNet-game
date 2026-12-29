def reserve_texels(me):
    """Give narrow marginal faces the necessary room within their stock.
    Increase the U coverage before moving in V, which carries foot shading.
    """
    uv=me.uv_layers.active.data
    coords=np.empty(len(uv)*2,'f')
    uv.foreach_get('uv',coords)
    vec=coords.reshape(-1,3,2).astype('d')
    vec[:,:,0]*=4096;vec[:,:,1]=4096-vec[:,:,1]*4096
    tri=vec.copy()
    areas=np.empty(len(me.polygons),'f')
    areas[:]=[p.area for p in me.polygons]
    a=vec[:,1]-vec[:,0];b=vec[:,2]-vec[:,0]
    ratio=areas*2*1206**2/np.maximum(1.e-6,abs(a[:,0]*b[:,1]-b[:,0]*a[:,1]))
    for i in np.where(ratio>1)[0]:
        pts=vec[i];center=pts.mean(0)
        tile=next(k for k,(x,y,w,h) in enamel.tiles.items() if x<center[0]<x+w and y<center[1]<y+h)
        if tile in ('board','gauge','dial','reel','door','breaker','warning','vent','panel','ochre','bed','wire'):continue
        x,y,w,h=enamel.tiles[tile];p=enamel.pad
        size=np.array([w-2*p,h-2*p])
        lo=pts.min(0);span=pts.max(0)-lo
        growth=ratio[i]
        if growth>np.prod(size/span) and tile in ('iron','bolt','lip','steel','shadow'):
            x,y,w,h=enamel.tiles['steel']
            size=np.array([w-2*p,h-2*p])
            center=np.array([x+w/2,y+h*.8])
        scale1=min(growth,size[0]/span[0])
        scale2=min(growth/scale1,size[1]/span[1])
        pts=(pts-lo)*np.array([scale1,scale2])
        l=np.array([x+p,y+p])
        tri[i]=np.clip(center-pts.mean(0),l,l+size-pts.max(0))+pts
    tri[:,:,0]/=4096;tri[:,:,1]=1-tri[:,:,1]/4096
    uv.foreach_set('uv',tri.astype('f').ravel())
    me.update()
