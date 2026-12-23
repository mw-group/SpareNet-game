# Rasterize in the final UVs, reconstruct reference-space and paint-space coordinates.
def load_paint(fn):
    im=bpy.data.images.load(os.path.join(D,fn))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    raw=np.empty(4*w*h,dtype=np.float32)
    im.pixels.foreach_get(raw)
    rgb=raw.reshape(h,w,4)[::-1,:,:3]
    return 255*rgb
ref=load_paint('concept.png')
detail=load_paint('portrait.png')

cl=np.clip
def sample(src,u,v):
    u,v=np.broadcast_arrays(u,v)
    u=cl(u,0,src.shape[1]-1.01);v=cl(v,0,src.shape[0]-1.01)
    i=u.astype(int);j=v.astype(int)
    a=(u-i)[...,None];b=(v-j)[...,None]
    return (src[j,i]*(1-a)+src[j,i+1]*a)*(1-b)+(src[j+1,i]*(1-a)+src[j+1,i+1]*a)*b
def get(u,v):return sample(ref,u,v)
def portrait(u,v):return sample(detail,u,v)
def ramp(x,a,b):
    t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t)
def mix(a,b,t):
    t=np.asarray(t)[...,None]
    return np.array(a)*(1-t)+np.array(b)*t
def scale(a,t):return a*np.asarray(t)[...,None]
def gauss(x,w):return np.exp(-(x/w)**2)
def table(x,knots):
    return np.interp(x,*zip(*knots))
sn=np.sin;cs=np.cos
def skin(z,x,d,h,u,v):
    t=144+(h-17)/.279
    f=x/.28
    y=760-(d+7)/.291
    if z.startswith('ear'):
        col=portrait(cl(730+(y-727)*.95,687,778),cl(501+(t-501)*.90,444,558))
        col=mix([181,123,101],col,ramp(v,.01,.26))
        rear=portrait(1280-np.sign(x)*cl(abs(f)-5,157,195),cl(t,467,558))
        col=mix(col,rear,ramp(d,7,19)*.68)
        return mix(skin('head',x,d,h,u,v),col,ramp(v,0,.39))
    # projections meet at the temple and around the sideburn
    wide=table(t,[(146,40),(166,78),(195,127),(232,170),(266,194),(290,219),(344,219),(378,234),(430,211),(452,182),(489,155),(530,144),(575,133),(617,112),(643,85),(661,49)])
    center=table(t,[(150,259),(295,259),(405,271),(500,273),(600,272)])
    front=portrait(center+cl(f,-wide,wide),cl(t,155,658))
    upper=cl(t,174,640)
    # face and ear silhouettes from the profile
    right=table(t,[(170,918),(212,958),(258,982),(321,965),(396,970),(452,961),(490,990),(526,985),(548,993),(595,970),(660,948)])
    left=table(t,[(170,748),(200,644),(243,592),(306,552),(368,520),(428,515),(490,535),(552,572),(603,623),(640,683)])
    sx=cl(y,left,right)
    sx=np.where((sx>752)&(sx<876)&(t>443),np.maximum(sx,798),sx)
    pro=portrait(sx,upper)
    wide2=table(t,[(145,45),(171,103),(213,145),(269,182),(331,212),(366,235),(426,220),(465,195),(492,157),(551,142),(592,118),(630,84)])
    back=portrait(1280-cl(f,-wide2,wide2),cl(t,154,683))
    sideamt=ramp(abs(f),103,146)*ramp(y,949,843)
    sideamt=sideamt*(1-ramp(t,593,665))+ramp(t,593,665)*ramp(y,928,807)
    col=mix(front,pro,sideamt)
    col=mix(col,back,ramp(y,710,558))
    col=mix(col,portrait(746+cl(f,-80,80),718),ramp(t,649,695)*ramp(y,932,840))
    if z=='crown' or z=='head':
        # bend combed locks across the crown into the rear view
        topx=1282-f*.80
        top=portrait(topx,263+(y-750)*.28+np.sin(f*.013)*17)
        col=mix(col,top,ramp(t,206,158))
    col=mix(col,[185,124,101],.79*ramp(abs(f),128,157)*gauss(t-507,72)*gauss(y-728,67))
    return mix(col,neck(x,d),ramp(h,160,173))
def neck(x,d):
    tone=scale(np.tile([211.,164.,132.],(len(x),1)),.96+.04*cs(x*.075))
    return mix(tone,[165,121,98],.48*ramp(d,8,-24))
def torso_paint(x,d,h):
    # Main blouse, including edging and scarf from front, collar flap from back.
    ch=cl(h,155,550)
    w=table(ch,[(155,26),(177,25),(184,33),(198,57),(212,83),(224,90),(244,80),(276,78),(350,76),(379,85),(392,74),(401,68),(419,71),(461,84),(520,90)])
    w=np.minimum(w,81+8*ramp(h,523,480))
    fx=cl(x,-w,w)
    front=get(326+fx,ch)
    # keep the stars and parallel braids intact across both shoulder blades
    bx=x*(1.0+.21*ramp(ch,192,229)*ramp(ch,334,301))
    bw=table(ch,[(155,26),(177,26),(186,37),(200,58),(213,86),(224,98),(307,100),(329,78),(364,75),(382,85),(394,72),(415,72),(467,83),(520,89)])
    bw=np.minimum(bw,79+24*ramp(h,503,472))
    back=get(1206-cl(bx,-bw,bw),ch)
    col=mix(front,back,ramp(d,-16,15))
    # no empty centre between the shorts
    col=mix(col,get(325+fx,cl(ch,489,509)),ramp(h,517,545)*ramp(abs(x),20,4))
    col=mix(col,get(326+54*np.sign(x),cl(h,441,504)),ramp(h,483,502)*ramp(col[:,0]-col[:,2],4,18))
    return mix(col,neck(x,d),ramp(h,187,173))
def sleeve_paint(x,d,h,u,v,s):
    # ring coordinates, including the turn into the underarm
    a=(u+.7)*pi*2
    k=sn(a);c=cs(a)
    cx=table(h,[(214,93),(246,97),(310,102),(356,108),(390,115),(423,118),(453,121),(475,120),(504,118),(561,110)])
    w=table(h,[(215,7),(245,12),(300,17),(354,21),(395,29),(420,23),(446,30),(460,25),(475,16),(501,17)])
    p=cx+w*k
    front=get(326+s*p,cl(h,224,502))
    back=get(1206-s*p,cl(h,225,504))
    base=mix(back,front,ramp(c,-.36,.55))
    # broad cloth folds in the outer profile
    a1=table(h,[(217,726),(244,697),(310,685),(385,675),(434,700),(463,702),(482,728),(505,738)])
    a2=table(h,[(217,744),(244,759),(312,752),(388,748),(431,771),(462,774),(482,769),(505,774)])
    prof=get((a1+a2)*.5+(a2-a1)*.48*c,cl(h+6,225,508))
    base=mix(base,prof,ramp(k,.24,.91)*ramp(h,237,271)*ramp(h,475,454))
    # cuff stripe and wool piping
    t=(v*437-288)/33
    cuff=get(445+17*k,cl(469+31*t,471,497))
    cuff=mix(cuff,[207,198,167],.80*(gauss(t-.65,.037)+gauss(t-.77,.033)))
    base=mix(base,cuff,ramp(t,-.13,-.04))
    return mix(torso_paint(x,d,h),base,ramp(v*437,0,32))
def hand_paint(x,d,h,u,v,s,z):
    a=(u+.7)*2*pi
    if z.startswith('thumb'):
        thumb=get(326+s*(96+3*cs(a)),cl(535+v*34,539,556))
        nail=gauss((u-.57),.115)*gauss(v-.68,.114)
        thumb=mix(thumb,[233,183,161],.65*nail)
        return scale(thumb,.94+.06*sn(v*pi)-.14*ramp(v,.70,1.))
    # shape each finger in paint across both palm and knuckles
    center=table(h,[(502,118),(523,118),(545,116),(563,114),(579,109),(590,100)])
    cx=326+s*(cl(center,107,117)+sn(a)*7)
    front=get(cx,cl(h-2,508,573))
    prof=get(768+16*cs(a),cl(h,516,566))
    base=mix(front,prof,ramp(sn(a),-.35,.82))
    m=cs(a)+.065*sn(a)
    dark=0;lit=0
    for j in (-.47,.04,.55):
        dark+=gauss(m-j,.046)*ramp(h,550+7*j,569+7*j)*ramp(h,589,583)
        lit+=gauss(m-j-.15,.15)*ramp(h,544,563)
    base=scale(base,.96-.26*dark+.082*lit-.17*gauss(h-505,9)-.12*ramp(h,572,590))
    # soft knuckle pads
    for i in (-.67,-.21,.26,.69):
        base=scale(base,1+.089*gauss(m-i,.22)*gauss(h-548-i*6,6)-.068*gauss(m-i,.17)*gauss(h-565-i*4,2.2))
    base=scale(base,1-.083*gauss(h-567,12)*gauss(cs(a)-.8,.28))
    return base
def lower(x,d,h,u,v,s):
    a=(u+(9-1.25)/11.)*2*pi
    c=cs(a);k=sn(a);t=v*566
    # centre the pleat, turn-up, then kneecap
    width=table(h,[(520,36),(600,39),(612,42),(630,41),(641,40),(647,23),(681,23),(728,21)])
    fx=51+width*k+3*ramp(h,651,719)
    ch=table(t,[(0,524),(32,557),(78,599),(98,618),(110,625),(131,642),(148,648),(166,667),(191,691),(241,736),(251,743)])
    front=get(326+s*fx,ch);back=get(1206-s*fx,ch)
    base=mix(back,front,ramp(c,-.36,.36))
    prof=get(715+26*c,cl(ch,547,640))
    prof=mix(prof,get(709+14*c,cl(ch,653,731)),ramp(ch,643,648))
    base=mix(base,prof,ramp(k,.15,.83)*ramp(ch,536,556)*ramp(ch,621,599))
    # painted outseam
    line=gauss((a-2.5*pi)-.11*sn(h*.041),.047)
    base=scale(base,1-.13*line*ramp(ch,617,605)-.26*gauss(ch-649,12)-.16*gauss(ch-622,2))
    base=mix(base,get(326+s*51,cl(ch,522,610)),ramp(base[:,0]-base[:,2],3,15)*ramp(ch,618,609))
    # protect skin at the opening
    knee=scale(get(326+s*(51+k*19),cl(ch,652,732)),1-.16*gauss(ch-646,14))
    base=mix(base,knee,ramp(ch,643,650))
    base=mix(torso_paint(x,d,h),base,ramp(t,0,30))
    # contact with inner legs
    base=scale(base,1-.19*ramp(k,-.60,-1)*ramp(h,718,565))
    # stockings, rib and two bands
    sh=table(t,[(241,735),(251,744),(276,767),(303,793),(350,838),(398,884),(419,904),(434,917),(450,923)])
    rw=table(sh,[(731,24),(757,24),(804,22),(843,17),(884,14),(914,15)])
    sock=get(326+s*(54+rw*k),cl(sh,745,909))
    flat=get(326+s*(54+rw*k),cl(sh,778,909))
    sock=mix(sock,flat,ramp(sh,784,766))
    sock=mix(sock,[82,96,115],.94*(ramp(sh,750,752)*ramp(sh,757,755)+ramp(sh,760,762)*ramp(sh,767,765)))
    sock=scale(sock,1+.034*cs(a*29)-.08*gauss(sh-742,2)-.13*ramp(sh,905,924))
    base=mix(base,sock,ramp(t,243,245))
    # Oxford quarters from profile, laces, toe caps and heel counter
    boot_h=table(t,[(434,912),(450,921),(477,936),(517,954),(534,965),(548,980),(556,985),(566,990)])
    bx=cl(719-.96*d,691,829)
    bh=cl(boot_h,922,987)
    edge=table(bx,[(690,934),(715,937),(732,936),(742,922),(754,926),(768,934),(787,945),(806,951),(824,960),(832,968)])
    side=get(bx,np.maximum(bh,edge))
    toes=get(326+s*(56+29*k+.09*(bh-915)),cl(bh,922+13*abs(k),987))
    heels=get(1206-s*(56+22*k),cl(bh,940,986))
    shoe=mix(side,toes,ramp(c,.32,.92))
    shoe=mix(shoe,heels,ramp(c,-.58,-.94))
    # quarters, throat curve and narrow saddle stitch
    stitch=gauss(bh-955+5*c,1.15)*ramp(abs(k),.60,.98)
    toe=gauss(bh-957+3*k*k,1.05)*ramp(c,.56,.85)
    shoe=scale(shoe,1-.16*toe+.07*stitch)
    # Soft edge of the quarters and polish over each toe
    pip=gauss(t-(441+10*(1-c)),1.4)
    shoe=scale(shoe,1-.27*gauss(t-(439+10*(1-c)),2.2)+.10*pip+.105*gauss(t-536,10)*ramp(c,.58,.96))
    sole=get(700+k*6,983+cl(t-554,0,7))
    shoe=mix(shoe,sole,ramp(t,549,551))
    shoe=scale(shoe,.92-.20*gauss(t-549,2.2)+.075*gauss(t-553,1.4))
    # shoe opening removes any stocking colour from the source heel 
    shoe=mix(shoe,get(716+13*c,951+3*k),ramp(shoe[:,1],119,151)*ramp(t,508,472))
    return mix(base,shoe,ramp(t,436+10*(1-c),438+10*(1-c)))
def make_atlas():
    # diffuse top light and close contact from the actual geometry
    pos=np.array(P);N=np.array([tuple(v.normal) for v in mesh.vertices])*[1,1,-1]
    assert len(N)==len(P)
    faces=np.array([tuple(p.vertices) for p in mesh.polygons])
    vv=pos[faces]
    gradients=np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0])
    sizes=np.linalg.norm(gradients,axis=1)
    dirs=-gradients/(sizes[:,None]+1e-7)
    centers=vv.mean(axis=1)
    occ=np.zeros(len(pos))
    for q in range(0,len(pos),64):
        sl=slice(q,q+64)
        rays=centers[None]-pos[sl,None]-N[sl,None]*2
        l2=(rays*rays).sum(-1)+2
        factor=np.maximum(0,(rays*N[sl,None]).sum(-1))*np.maximum(0,-(rays*dirs[None]).sum(-1))/l2
        occ[sl]=(factor*sizes[None]/(2*pi*l2+sizes[None])*(3600/(l2+3600))).sum(-1)
    value=1-cl(occ,0,.86)*.38-.074*N[:,2]-.018*N[:,1]
    coords=np.column_stack([pos,value])
    atlas=np.zeros((1024,1024,4),float)
    fill=np.zeros((1024,1024),bool)
    for poly,ids in zip(mesh.polygons,faces):
        st=np.array([tuple(mesh.uv_layers.active.data[i].uv) for i in poly.loop_indices])*[1024,-1024]+[0,1024]
        i,j=np.floor(st.min(axis=0)).astype(int);ii,jj=np.ceil(st.max(axis=0)).astype(int)
        if i==ii or j==jj:continue
        ty,tx=np.mgrid[j:jj,i:ii]
        a,b,c=st
        inv=np.linalg.inv(np.array([b-a,c-a]))
        rb,rc=np.moveaxis((np.stack([tx,ty],axis=2)+.5-a)@inv,-1,0)
        ra=1-rb-rc
        ok=np.minimum(np.minimum(rb,rc),ra)>=-1e-6
        Y=ty[ok];X=tx[ok]
        atlas[Y,X]=np.stack([ra[ok],rb[ok],rc[ok]],axis=-1)@coords[ids]
        fill[Y,X]=True
    print('Paint coverage',fill.mean(),flush=True)
    pixels=np.zeros((1024,1024,4),np.float32)
    for z,(l,t,r,b,_) in area.items():
        yy,xx=np.where(fill[t:b,l:r])
        u=(xx+.5)/(r-l);v=(yy+.5)/(b-t)
        yy+=t;xx+=l
        x,d,h,lt=atlas[yy,xx].T
        s=1 if z.endswith('1') and '-' not in z else -1
        if z in ['head','crown'] or z.startswith('ear'):col=skin(z,x,d,h,u,v)
        elif z=='trunk':col=torso_paint(x,d,h)
        elif z.startswith('arm'):
            col=mix(sleeve_paint(x,d,h,u,v,s),hand_paint(x,d,h,u,v,s,z),ramp(v*437,328,330))
        elif z.startswith('thumb'):col=hand_paint(x,d,h,u,v,s,z)
        elif z.startswith('leg'):col=lower(x,d,h,u,v,s)
        else:col=get(710+u*10,983+v*4)
        # cool, silvered photographic palette, lifted shadows
        mid=(col@np.array([.26,.59,.15]))
        col=mix(col,mid[:,None],.19)
        # silver print. Cool the slate and wool while preserving the rose in skin
        pigment=ramp(col[:,0]-col[:,2],16,-11)
        col=scale(col,.87*lt)*[.956,.992,1.032]+[22,26,32]
        col+=scale(np.broadcast_to([-6,3,8],col.shape),pigment)
        col=col+np.random.default_rng(8307).normal(0,1.26,(len(u),1))
        pixels[yy,xx,:3]=cl(col,18,249)/255.
    # grow border texels, including around every fan
    for _ in range(10):
        target=fill.copy()
        for orient,ax in [(1,0),(-1,0),(1,1),(-1,1)]:
            m=(~target)&np.roll(fill,orient,axis=ax)
            pixels[m]=np.roll(pixels,orient,axis=ax)[m]
            target|=m
        fill=target
    pixels[~fill,:3]=[.456,.428,.422]
    pixels[...,3]=1
    pixels[...,:3]=np.where(pixels[...,:3]>.04045,((pixels[...,:3]+.055)/1.055)**2.4,pixels[...,:3]/12.92)
    img=bpy.data.images.new('paint',width=1024,height=1024,alpha=False,float_buffer=True)
    img.pixels.foreach_set(pixels[::-1].flatten());img.update()
    scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=98
    scene.render.image_settings.color_mode='RGB'

    img.save_render(imagefile,scene=scene)
imagefile=os.path.join(D,'tmp','colour.jpg')
if 'cached' not in args or not os.path.exists(imagefile):make_atlas()
teximage=bpy.data.images.load(imagefile)

mat=bpy.data.materials.new('Winter guest')
if mat.node_tree is None:mat.use_nodes=True
nodes=mat.node_tree.nodes
sampler=nodes.new('ShaderNodeTexImage');sampler.image=teximage;sampler.location=(-550,260)
mat.node_tree.links.new(sampler.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
nodes.active=sampler
mesh.materials.append(mat)
