def render_array(name,a,h,w,size,zc,tilt=0,samples=12,offset=0):
    view(name,a,h,w,size,zc,tilt,samples,0,offset)
    im=bpy.data.images.load(str(DIR/('tmp/'+name+'.png')),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    im.alpha_mode='STRAIGHT'
    buf=np.empty(w*h*4,'f')
    im.pixels.foreach_get(buf);bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1].copy()
def resize(a,h,w):
    # pixel area resampling of the lineup plate
    def across(ar,n):
        scale=ar.shape[0]/n
        marks=np.arange(n+1)*scale
        sums=np.concatenate([np.zeros_like(ar[:1]),np.cumsum(ar,axis=0,dtype=np.float64)])
        loc=marks.astype(int)
        edge=sums[loc]+ar[loc.clip(0,len(ar)-1)]*(marks-loc)[:,None,None]
        return (np.diff(edge,axis=0)/scale).astype('f')
    return across(across(a,h).transpose(1,0,2),w).transpose(1,0,2)
def proof():
    # 1080 high game display, sixty degree vertical field of view
    views=[]
    for ob in (near,low):
        near.hide_render=ob!=near
        low.hide_render=ob!=low
        for d in (5,15,40):
            h=392
            image=render_array(('close' if ob==near else 'far')+str(d),24,h,200,h*d*2*math.tan(rad(30))/1080,.91,samples=24)
            views.append(image[:,:,:3])
    save_pixels('tmp/distance.png',np.concatenate(views,1)*255)
    near.hide_render=False;low.hide_render=True
def flat_mode():
    for ob in [near,low]:
        for idx in range(len(ob.data.materials)):
            ob.data.materials[idx]=mat('Colour only','far' if ob==low else ('body' if idx==0 else 'head'),idx==2)
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
    for light in lights:light.hide_render=True
def softbox(pos,aim,power,w,h,tint):
    light=bpy.data.lights.new('Diffuser','AREA')
    light.energy=power;light.color=tint
    light.shape='RECTANGLE';light.size=w;light.size_y=h
    ob=bpy.data.objects.new('Diffuser',light)
    sc.collection.objects.link(ob)
    ob.location=pos
    ob.rotation_euler=(Vector(aim)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    return ob
def studio():
    # Imported glTF occlusion textures are carried by the export group.
    # Connect the red channel to the preview shader as well.
    for k,material in enumerate(near.data.materials):
        tree=material.node_tree
        nodes=tree.nodes;link=tree.links.new
        for node in list(nodes):
            if node.type=='BSDF_PRINCIPLED':
                bsdf=node
                inp=bsdf.inputs['Base Color']
                tex=inp.links[0].from_socket
                ormNode=nodes.new('ShaderNodeTexImage')
                ormNode.image=bpy.data.images.load(str(DIR/('tmp/'+('body' if k==0 else 'head')+'-orm.jpg')),check_existing=True)
                ormNode.image.colorspace_settings.name='Non-Color'
                separate=nodes.new('ShaderNodeSeparateColor');link(ormNode.outputs[0],separate.inputs[0])
                blend=nodes.new('ShaderNodeMixRGB')
                blend.blend_type='MULTIPLY';blend.inputs[0].default_value=.65
                link(tex,blend.inputs[1]);link(separate.outputs[0],blend.inputs[2]);link(blend.outputs[0],inp)
                assert bsdf.inputs['Normal'].links and bsdf.inputs['Roughness'].links
    sc.cycles.max_bounces=1
    sc.cycles.use_denoising=True
    sc.cycles.denoiser='OPENIMAGEDENOISE'
    sc.cycles.diffuse_bounces=1
    sc.cycles.glossy_bounces=1
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.adaptive_threshold=.013
    sc.cycles.adaptive_min_samples=8
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.186,.211,.266,1)
    aim=(0,0,1.13)
    return [softbox((-1.85,-2.5,3.3),aim,118,1.9,2.5,(1.,.84,.69)),
       softbox((2.0,-1.6,1.92),aim,61,1.45,2.7,(.68,.84,1)),
       softbox((1.2,2.4,2.7),aim,102,1.65,2.2,(1,.82,.65)),
       softbox((-1.55,1.55,1.55),aim,42,1.36,2.4,(.68,.8,1.))]
def plate(lit,tag,a,h,w,size,zc,samples,offset):
    # Let the reconstruction filter work above display resolution so that it
    # does not suppress the weave, knuckle pads or features of the face.
    scale=2 if lit else 1
    result=render_array(tag,a,h*scale,w*scale,size,zc,samples=samples,offset=offset)
    if scale==1:return result
    result[:,:,:3]*=result[:,:,3:]
    frame=result.reshape(h,scale,w,scale,4).mean((1,3))
    frame[:,:,:3]/=np.maximum(frame[:,:,3:],1e-6)
    return frame
def row(lit):
    sc.render.film_transparent=True
    h=800;w=1600
    Y,X=np.mgrid[:h,:w].astype('f')
    rng=np.random.default_rng(416)
    if lit:
        sky=G((Y-480)/436)
        light=92+66*sky+17*G((Y-730)/94)+11*G((X-220)/465)
        field=light[:,:,None]*np.array([.955,.989,1.])
    else:
        light=145+38*G((X-706)/913)*G((Y-450)/682)+8*G((Y-730)/132)
        field=light[:,:,None]*np.array([1.016,1.,.976])
    field+=rng.normal(0,.95,(h,w,1))
    def lay(frame,x):
        crop=field[:,x:x+frame.shape[1]]
        a=frame[:,:,3:]
        crop[:]=crop*(1-a)+frame[:,:,:3]*255*a
    scale=1.997
    prefix='lit-' if lit else 'flat-'
    for tag,x,width,a in [('front',4,344,0),('side',347,184,90),('back',532,344,180),('turn',877,312,-37)]:
        pic=plate(lit,prefix+tag,a,h,width,scale,.91,samples=48 if lit else 26,offset=-.022 if a==90 else (-.070 if a==-37 else 0))
        assert pic[:,[0,-1],3].max()<.01
        center=x+width*.5
        ground=h*(.5+.91/scale)
        shadow=.16*G((X-center)/105)*G((Y-ground)/14)
        for d in (-1,1):
            xc=center+d*71*cos(rad(a))-15*sin(rad(a))+(9 if a==90 else (-17 if a==-37 else 0))
            shadow+=.45*G((X-xc)/(31+24*abs(sin(rad(a)))))*G((Y-ground)/3.7)
        field*=1-shadow[:,:,None]
        lay(pic,x)
    xp=1194
    bg=72+86*G((X-1505)/285)*G((Y-341)/470)
    field[:,xp:]=bg[:,xp:,None]*np.array([1.04,.96,.89] if lit else [.92,.97,1.])
    field[:,xp:]+=rng.normal(0,.84,(h,w-xp,1))
    pic=plate(lit,prefix+'portrait',20 if lit else 0,h,w-xp,.576,1.563,80 if lit else 44,-.045 if lit else -.026)
    lay(pic,xp)
    return field
lights=studio()
if 'look' in args:
    view('portrait_light',22,820,540,.508,1.586,0,18,0,-.035)
    view('full_light',-34,1320,620,1.96,.91,0,14)
    view('profile_light',83,730,520,.54,1.57,0,18,0,-.036)
    view('back_light',146,1080,505,1.96,.91,0,12)
else:
    lit=row(True)
    flat_mode()
    unlit=row(False)
    group=resize(pixels('out/lineup.png'),582,1600)
    save_pixels('out/sheet.png',np.concatenate([lit,unlit,group]).clip(0,255))
    sc.render.film_transparent=False
    proof()
