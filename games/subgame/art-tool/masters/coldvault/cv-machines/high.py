"""High-detail build. Dense gridded reliefs in enamel.py and bevelled 
Blender masters share the same UV trim definitions. Project the high 
assemblies into the contact layer of the representative panel instances.
"""
from mathutils.bvhtree import BVHTree
def master(ob,collection):
    ob.name=ob.name+' • high'
    ob.data.name=ob.name
    bevel=ob.modifiers.new('Foundry fillets','BEVEL')
    bevel.width=.0035 if 'turbine' in ob.name or 'crane' in ob.name else .00165
    bevel.segments=4
    bevel.limit_method='ANGLE'
    bevel.angle_limit=radians(29)
    bevel.use_clamp_overlap=True
    sm=ob.modifiers.new('Casting surface','SUBSURF')
    sm.subdivision_type='SIMPLE'
    sm.levels=1;sm.render_levels=2
    dsp=ob.modifiers.new('Peened surface and rolled edges','DISPLACE')
    dsp.texture=relief_tex
    dsp.texture_coords='UV'
    dsp.mid_level=.5
    dsp.strength=.003
    sc.collection.objects.unlink(ob)
    collection.objects.link(ob)
    return ob

def project(ob,tile,step=6):
    # Use the positions of the actual UV seams of the representative piece to
    # generate a tangent frame. No object-specific light direction is stored.
    x,y,w,h=enamel.tiles[tile];q=enamel.pad
    W=w-2*q;H=h-2*q
    uvs=ob.data.uv_layers.active.data;me=ob.data
    points=[];coords=[]
    for f in me.polygons:
        for idx in f.loop_indices:
            uv=uvs[idx].uv
            a,b=uv.x*4096-x-q,(1-uv.y)*4096-y-q
            if 0<=a<=W and 0<=b<=H:
                p=me.vertices[me.loops[idx].vertex_index].co
                if tile=='door' and p.x>-.6:continue
                if tile=='board' and p.x>-.60:continue
                if tile=='breaker' and p.x>0:continue
                if tile=='reel' and p.y>-.37:continue
                points.append(p);coords.append((a,b,1))
    U,D,O=map(V,np.linalg.lstsq(coords,points,rcond=None)[0])
    A=U.normalized();B=-D.normalized();N=A.cross(B).normalized()
    if N.y>0:N=-N
    print('Project',tile,'axes',list(A),list(B),list(N),flush=True)
    tree=BVHTree.FromObject(ob,bpy.context.evaluated_depsgraph_get())
    dirs=[(A*cos(a*2.39996)+B*sin(a*2.39996))*sqrt(1-s)+N*sqrt(s) for a in range(18) for s in [(a+.42)/18]]
    def sample(p):
        # AO in metres, close to the material surface. The self-shadow of
        # mounted components remains on the sheet after trim reuse.
        src=p+N*.002
        tot=0.
        for d in dirs:
            hit=tree.ray_cast(src,d,.15)[3]
            if hit!=None:tot+=max(0,1-hit/.15)
        return 1-.92*tot/len(dirs)
    # Independent stratified sky probes, interpolated at texel centres.
    hmap=np.empty((H//step+2,W//step+2),dtype='f')
    for j,row in enumerate(hmap):
        pt=O+D*(j*step+.5)+U*.5
        for i in range(len(row)):
            row[i]=sample(pt+U*(i*step))
    a,b=np.indices((H,W))
    i,j=a//step,b//step
    t=(a%step)/step;u=(b%step)/step
    occ=(1-t)*((1-u)*hmap[i,j]+u*hmap[i,j+1])+t*((1-u)*hmap[i+1,j]+u*hmap[i+1,j+1])
    ao[y:y+h,x:x+w]=np.pad(occ,q,mode='edge')
def bake_masters():
    global relief_tex,ao
    rel=np.load(root/'hd/relief.npy')
    field=bpy.data.images.new('Station • relief',4096,4096,alpha=False,float_buffer=False)
    field.colorspace_settings.name='Non-Color'
    val=np.ones((4096,4096,4),'f')
    val[:,:,:3]=np.clip(.5+rel[::-1,:,None]/18,0,1)
    field.pixels.foreach_set(val.ravel());field.update()
    del val,rel
    field.pack()
    relief_tex=bpy.data.textures.new('Cut steel & cast iron',type='IMAGE')
    relief_tex.image=field
    ao=np.ones((4096,4096),'f')
    for name,group in assets.items():
        collection=bpy.data.collections.new(name+' • master')
        sc.collection.children.link(collection)
        objects=[master(o,collection) for o in group]
        deps=bpy.context.evaluated_depsgraph_get()
        for ob in objects:
            hi=ob.evaluated_get(deps).data
            print(ob.name,len(hi.loop_triangles),'high triangles',flush=True)
        for tile in {'switchgear':['door','breaker'],'desk-control':['board'],'cable-drum':['reel']}.get(name,[]):project(objects[0],tile)
        collection.hide_viewport=True
        collection.hide_render=True
    np.save(root/'hd/contact.npy',ao)
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'hd/masters.blend'),copy=True,compress=True)
    for col in list(sc.collection.children):
        for obj in list(col.objects):bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.collections.remove(col)
    assets.clear()
    # Work from the original native samples, with one JPEG encode only.
    for i in (0,2):
        data=np.load(root/('hd/raw%d.npy'%i))
        if i==0:data[:]=np.clip(data*ao[:,:,None]**.94,0,255)
        else:data[:,:,0]=np.clip(data[:,:,0]*ao,0,255)
        save_image(maps[i],data)
    img.reload();orm.reload()
