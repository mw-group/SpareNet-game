# All views below use the GLBs read back into Blender. No lights, shadows or
# retouching on the model. Neutral paper backdrop and foot shadows only on the sheet.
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
def sheet():
    sc.render.film_transparent=True
    h=800;w=1600
    Y,X=np.mgrid[:h,:w].astype('f')
    falloff=G((X-620)/980)*G((Y-450)/682)
    light=130+52*falloff+8*G((Y-730)/132)
    field=light[:,:,None]*np.array([1.016,1.,.976])
    rng=np.random.default_rng(416)
    field+=rng.normal(0,1.0,(h,w,1))
    def lay(frame,x):
        crop=field[:,x:x+frame.shape[1]]
        a=frame[:,:,3:]
        crop[:]=crop*(1-a)+frame[:,:,:3]*255*a
    scale=1.997
    for tag,x,width,a in [('front',4,344,0),('side',347,184,90),('back',532,344,180),('turn',877,312,-37)]:
        pic=render_array('sheet-'+tag,a,h,width,scale,.91,samples=32,offset=-.022 if a==90 else (-.070 if a==-37 else 0))
        assert pic[:,[0,-1],3].max()<.01
        center=x+width*.5
        ground=h*(.5+.91/scale)
        shadow=.12*G((X-center)/105)*G((Y-ground)/14)
        for d in (-1,1):
            xc=center+d*71*cos(rad(a))-15*sin(rad(a))+(9 if a==90 else (-17 if a==-37 else 0))
            shadow+=.44*G((X-xc)/(31+24*abs(sin(rad(a)))))*G((Y-ground)/3.7)
        field*=1-shadow[:,:,None]
        lay(pic,x)
    xp=1194
    bg=95+57*G((X-1505)/285)*G((Y-341)/470)
    field[:,xp:]=bg[:,xp:,None]*np.array([.93,.97,1.])
    field[:,xp:]+=rng.normal(0,.92,(h,w-xp,1))
    pic=render_array('sheet-portrait',17,h,w-xp,.585,1.563,0,64,-.035)
    lay(pic,xp)
    group=resize(pixels('out/lineup.png'),582,w)
    save_pixels('out/sheet.png',np.concatenate([field,group]).clip(0,255))
proof()
sheet()
