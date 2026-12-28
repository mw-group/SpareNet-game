# Each mark between panels is an unwrap cut. Give the face more pixels than the lining and soles.
bpy.context.view_layer.objects.active=body
bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
def unwrap():
    me.uv_layers.new(name='Paint')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=0.001)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    layer=me.uv_layers.active
    for f in me.polygons:
        name=charts[f.index]
        fac={'head':2.18,'hair':1.13,'under':.7,'lining':.61,'skirt':1.37,'tunic':1.23,'curl':1.3,'roll':1.08,'crown':1.04,'visor':.8,'band':1.13,'scarf':1.23}.get(name,1.)
        if name.startswith(('bottom','digit','thumb')):fac=.69
        if name.startswith('ear'):fac=1.36
        for i in f.loop_indices:layer.data[i].uv*=fac
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0052,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    arr=np.array([d.uv[:] for d in me.uv_layers.active.data])
    return arr
if 'cache' in args:
    uv=np.load('tmp/unwrapped.npy')
    if len(uv)!=len(me.loops):raise ValueError()
    me.uv_layers.new(name='Paint')
    me.uv_layers.active.data.foreach_set('uv',uv.astype(np.float32).ravel())
else:
    uv=unwrap()
    np.save('tmp/unwrapped.npy',uv)
me.calc_loop_triangles()
tri=np.array([t.loops[:] for t in me.loop_triangles])
poly=np.array([t.polygon_index for t in me.loop_triangles])
co=np.array([t.vertices[:] for t in me.loop_triangles])
cname=np.array(charts)[poly]
lname=np.array(labels)[poly]
def validate_uv():
    tt=uv[tri]*1024
    a,b,c=tt.transpose(1,0,2)
    det=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
    print('usage',np.abs(det).sum()/2097152,'bound',uv.min(),uv.max(),'min area',np.abs(det).min()/2)
    print('flips',Counter(cname[det<=0]))
    if 'debug' in args:
        for i in np.where(det<=0)[0][:42]:print(cname[i],*[old[k] for k in co[i]],np.round(det[i],2))
    return det
det=validate_uv()
def raster(size):
    tt=uv[tri]*size-.5
    ids=np.full((size,size),-1,'i')
    bary=np.zeros((size,size,3),'f')
    overlap=Counter()
    for i,(a,b,c) in enumerate(tt):
        left,bottom=np.maximum(0,np.ceil(tt[i].min(0))).astype(int)
        right,top=np.minimum(size-1,np.floor(tt[i].max(0))).astype(int)
        if top<bottom or right<left:continue
        yy,xx=np.ogrid[bottom:top+1,left:right+1]
        x=xx-a[0];y=yy-a[1]
        e=b-a;f=c-a
        D=e[0]*f[1]-e[1]*f[0]
        if abs(D)<1.e-10:continue
        u=(f[1]*x-f[0]*y)/D;v=(e[0]*y-e[1]*x)/D
        inside=(u>=0)&(v>=0)&(u+v<=1)
        ix,iy=np.nonzero(inside)
        r=ix+bottom;s=iy+left
        here=ids[r,s]
        if (here>=0).any() and "pairs" in args:print(cname[i],*[old[k] for k in co[i]],"vs",*[old[k] for k in co[here.max()]])
        if (here>=0).any():overlap[cname[i]]+=int((here>=0).sum())
        ids[r,s]=i
        bary[r,s]=np.stack([1-u-v,u,v],axis=2)[ix,iy]
    print('uv overlap by pixel',overlap)
    return ids,bary
if 'test' in args:ids,bary=raster(1024)
if 'check' in args:
    pos=np.array([v.co for v in me.vertices])*1000
    A=pos[co]
    a,b,c=A.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    pairs=set(tuple(sorted((i,j))) for t in co for i,j in zip(t,np.roll(t,-1)))
    lengths=sorted([(np.linalg.norm(pos[i]-pos[j]),old[i],old[j]) for i,j in pairs])
    print('short',sum(d<8 for d,*_ in lengths),sum(d<4 for d,*_ in lengths),[(round(float(d),1),i,j) for d,i,j in lengths[:30]])
    print('tiny areas')
    for i in np.argsort(area)[:14]:
        print(lname[i],round(float(area[i]),2),[old[p] for p in co[i]],round(float(det[i]/2),4))
    print('low UV areas')
    for i in np.argsort(det)[:11]:print(lname[i],round(float(det[i]/2),4),[old[p] for p in co[i]],round(float(area[i]),2))
