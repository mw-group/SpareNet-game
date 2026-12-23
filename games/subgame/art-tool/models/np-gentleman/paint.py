"""Bake the three painted studies, cloth grain, seams, ambient colour
and new detail directly into the unwrapped low-poly cage's sRGB atlas."""
import numpy as np
import bpy,form
from math import pi
from numpy import cos,sin,exp,clip,abs,sqrt,maximum as mx,minimum as mn
def picture(path):
    img=bpy.data.images.load(str(path.resolve()))
    w,h=img.size
    pixels=np.empty(w*h*4,np.float32)
    img.pixels.foreach_get(pixels)
    pixels=pixels.reshape((h,w,4))[::-1,:,:3]
    return 255*lin_srgb(pixels) if img.is_float else 255*pixels
def lin_srgb(c):
    return np.where(c<.0031308,12.92*c,1.055*mx(0,c)**(1/2.4)-.055)
def sample(src,x,y):
    x=clip(x,0,src.shape[1]-1.001);y=clip(y,0,src.shape[0]-1.001)
    i=x.astype(int);k=y.astype(int)
    return mix(mix(src[k,i],src[k,i+1],x-i),mix(src[k+1,i],src[k+1,i+1],x-i),y-k)
def rgb(a):return a[...,None]
def mix(a,b,f):return a+(b-a)*rgb(clip(f,0,1))
def G(x,c,w):return exp(-((x-c)/w)**2)
def ramp(x,l,h):
    t=clip((x-l)/(h-l),0,1);return t*t*(3-2*t)
def line(x,*args):return np.interp(x,args[::2],args[1::2])
def coat(u,v):
    j=u*28-7; k=abs((j+7)%14-7);b=(j>7)
    amt=ramp(v,.075,.25)
    # Approximate the lay of a tailor's pattern, easing around the side seams.
    a=mix2(line(k,0,0,1,.15,2,.31,3,.505,4,.676,5,.82,6,.94,7,.996),
             line(k,0,0,1,.215,2,.407,3,.595,4,.76,5,.885,6,.962,7,.999),amt)
    a=mix2(a,k/7,ramp(v,.059,.017))
    ya=line(v,0,44,.012,57,.025,76,.044,95,.068,122,.105,170,.152,222,.226,301,.299,385,.365,459,.414,518,.485,601,.603,738,.74,897,.872,1046,.986,1197,1,1210)
    yb=line(v,0,25,.014,40,.033,60,.056,89,.078,119,.226,297,.365,457,.485,603,.603,735,.74,892,.986,1201,1,1210)
    y=np.where(b,yb,ya)
    y+=a**1.55*line(v,0,5,.012,5,.025,13,.044,20,.068,32,.105,14,.15,0,.74,0,1,-62)
    wf=line(y,39,39,60,48,80,83,115,130,144,184,173,179,217,166,272,160,313,159,372,147,432,133,465,131,509,142,590,162,668,173,740,185,910,211,1080,239,1160,253,1182,240,1196,201,1214,114)
    wb=line(y,23,22,40,55,68,81,104,119,146,182,184,177,220,165,320,154,384,141,450,131,481,132,549,152,620,171,752,190,906,216,1053,240,1160,256,1188,225,1218,130)
    x=np.where(b,923+np.sign(14-j)*wb*a,333+np.sign(j)*wf*a)
    col=sample(cloth,x,y)
    # Compound colour and value gradients, softer in the side panels.
    near=ramp(k,5.72,7)
    twill=sample(cloth,355+(u*1080)%40,834+(v*930)%104)
    col=mix(col,twill+rgb(12*(1-v)),near*.9)
    ao=1-.29*G(k,6.7,1.7)*G(v,.32,.245)-.175*G(k,6.25,1)*G(v,.56,.19)
    ao-=.22*G(j,3.98,1.85)*G(v,.334,.158)
    ao-=.22*G(j,1.8,1.35)*G(v,.386,.05)
    ao-=.12*G(v,0,.019)
    ao+=.045*sin(j*3.12+v*1.15)*ramp(v,.39,.77)
    ao*=1-.16*G(v,1,.007)+.058*G(v,.986,.005)
    return col*rgb(ao)*[.98,1.018,1.073]+[7,9,10]
def mix2(a,b,f):return a+(b-a)*clip(f,0,1)
def head(u,v):
    j=24*u-12;k=abs(j);s=np.sign(j)
    y=36+770*v
    M=form.portrait
    ix=line(y,*sum([[t[0],i] for i,t in reversed(list(enumerate(M)))],[]))
    xs=np.array([[0]+t[1]+[0] for t in M]);ys=np.array([t[2] for t in M])
    def at(grid):
        i=mn(17,ix.astype(int));a=ix-i;l=mn(11,k.astype(int));d=k-l
        return (1-a)*(grid[i,l]*(1-d)+grid[i,l+1]*d)+a*(grid[i+1,l]*(1-d)+grid[i+1,l+1]*d)
    dx=at(xs);px=at(ys)
    top=ramp(y,205,88)
    sy=y-ramp(k,3,7)*line(y,430,0,559,12,610,48,666,67,690,72,745,99,806,79)
    # Paint a single face across the centre, fair into the profile beyond the cheek.
    fx=310-8*ramp(y,406,80)+s*dx*(1-.03*top)-15*G(j,-5,1.8)*G(y,165,60)
    fy=mx(52,y)
    front=sample(skin,fx,fy)
    side=sample(skin,px,clip(sy,82,721))
    # Beneath the earlobes, the projected outline falls away to the jaw.
    # Continue the skin over the underside rather than sampling the backdrop.
    jaw=sample(skin,706+17*k,clip(546+.41*(y-560),518,627))
    side=mix(side,jaw,ramp(y,545,607)*ramp(k,5,3))
    front=mix(front,jaw,ramp(y,542,582)*ramp(k,2.5,4.45))
    front=mix(front,jaw,ramp(y,626,665)*ramp(k,1.75,3))
    side=mix(side,sample(skin,mn(1096,px-28),mn(495,sy)),ramp(k,8,9.1)*ramp(y,489,579))
    bx=1498-s*dx*1.022
    back=sample(skin,bx,clip(sy,53,747))
    lock=sample(skin,1498-s*mn(133,dx*.72),clip(sy,57,594))
    back=mix(back,lock,ramp(dx,132,184)*ramp(y,398,454))
    side=mix(side,lock,ramp(k,7.5,8.83)*ramp(y,454,505))
    blend=ramp(k,4.05+top*.45-.58*ramp(y,550,576),6.4+top*.35-1.15*ramp(y,550,590))
    col=mix(mix(front,side,blend),back,ramp(k,7.85,10.1))
    # Keep the lower curls separate from the neck and turn the chin under.
    n=ramp(y,673-27*ramp(k,5,10),750)
    neck=sample(skin,295+sin(pi*j/12)*91,clip(717+.37*(y-727),691,775))
    col=mix(col,neck,n)
    col=mix(col,jaw,.78*G(k,3,.92)*G(y,624,28))
    col=mix(col,neck,ramp(y,652,680)*ramp(k,1.8,3.2)*ramp(k,8,6))
    col=mix(col,neck,ramp(y,661,684)*ramp(k,3,2))
    col=mix(col,back,ramp(k,9.5,11)*ramp(y,643,603)*ramp(y,509,560))
    col=mix(col,np.array([211,199,189]),ramp(y,95,43))
    ao=1-.23*G(y,711,47)*G(k,0,4.3)-.22*ramp(y,746,809)
    col=col*rgb(ao)
    # Faded silver salts and cool halftones
    return mix(col,col.mean(axis=-1,keepdims=True)+np.array([-3,2,8]),.27)*[.969,1.001,1.052]+[2,4,5]
def wool(u,v):
    fine=sample(cloth,342+(u*443)%71,756+(v*800)%144)
    return rgb((fine.mean(axis=-1)-83)*.77)+np.array([95.,101.,112.])
def sleeve(u,v,left):
    t=pi*2*u
    outer=(1-cos(t))*.5;front=sin(t)
    crest=G(v,.142,.103)*outer
    elbow=.403+.028*sin(t+.5)+.011*cos(t*2.0)
    # Soft folds with paired highlight and contact shadow
    a=.815+.19*outer+.055*front+.21*crest
    a-=.28*G(v,.057,.13)*(1-outer)
    a+=.108*cos(t*3+v*5)+.049*cos(t*5-v*9)
    a+=.125*G(v,.28+.072*sin(t),.038)-.18*G(v,.302+.073*sin(t),.018)
    for yy,w,d in [(elbow-.045,.019,.16),(elbow,.013,.25),(elbow+.055,.028,.17),(elbow+.095,.021,.08)]:
        a+=(G(v,yy-w,w)-1.3*G(v,yy,w*.75))*d*(.58+.48*front if not left else .84+.20*front)
    if left:a+=.16*front*ramp(v,.4,.55)-.105*(1-outer)
    a-=.14*G(v,.012,.014)
    a+=.088*G(v,.032,.008)
    a-=.30*G(v,.723,.009)
    a+=.13*G(v,.699,.008)
    a+=.079*G(v,.617+.032*cos(t+.65),.034)
    a-=.062*G(v,.674,.0027)
    a+=.079*G(v,.67,.003)
    a-=.15*G(u,.804,.005)+.054*G(u,.298,.004)
    a+=.10*G(u,.812,.004)
    col=(wool(u,v)-[5,8,9])*rgb(a)+[5,7,8]
    # Narrow facing
    col=mix(col,np.array([204,191,169])*rgb(.61+.32*outer),G(v,.731,.006))
    # Leather, knuckle pads and the seams between curled fingers
    val=.72+.30*outer+.12*sin(t+.3)+.085*cos(t*3)
    val-=.33*G(v,.746,.027)
    val+=.2*G(v,.825+.009*sin(2*t),.018)+.17*G(v,.906,.02)
    val-=.17*G(v,.87,.01)+.11*G(v,.954,.008)
    q=sin(t)+.092*sin(v*29+.3)+.05
    for r in [-.52,-.06,.43]:
        val+=ramp(v,.813,.904)*(-.46*G(q,r,.06)+.123*G(q,r+.107,.115))
        val-=ramp(v,.86,.82)*ramp(v,.756,.79)*G(q,r,.036)*.17*outer
    leather=np.array([104,77,65])*rgb(val)+[9,12,17]
    return mix(col,leather,ramp(v,.733,.741))
def leg(u,v):
    t=2*pi*u
    a=1+.13*cos(t-.4)+.05*cos(3*t)+.075*cos(5*t)
    a-=.69*G(v,.036,.127)
    a-=.14*G(u,.75,.155)
    a-=.09*G(u,.24,.007)+.12*G(u,.76,.005)
    a+=.07*G(u,.255,.007)+.07*G(u,.775,.005)
    for shift,width,d in [(.349,.018,.16),(.404,.022,.2),(.449,.032,.21)]:
        x=shift+.023*sin(2*t-1+shift*20)+.007*sin(t*3)
        a+=d*(G(v,x-width,width)-G(v,x,.77*width))
    a+=.10*G(v,.517,.008)-.24*G(v,.532,.009)
    pants=np.array([123,117,111])*rgb(a)+[4,8,15]
    pants+=.245*(wool(u,v)-[97,101,110])
    a=.94+.093*cos(t)+.117*sin(t)
    a+=.45*G(v,.704,.045)*G(cos(t),1,.16)-.36*ramp(v,.643,.54)
    a-=.14*G(v,.786,.011)
    a+=.23*G(v,.754,.022)*cos(t*3+.2)
    shoe=np.array([83,60,51])*rgb(a)+[9,12,17]
    sole=np.array([59,47,45])+rgb(17*G(v,.863,.011)+10*G(v,.91,.003)-10*G(v,.926,.007))
    shoe=mix(shoe,sole,ramp(v,.832,.844))
    heel=abs(u-.5);l=.633+.096*G(heel,.5,.15)
    for h in [l,.757-.135*G(heel,.157,.085)]:
        shoe+=rgb(13*G(v,h+.008,.005)-22*G(v,h,.004))
    j=mn(u,1-u)
    for i in range(4):
        h=.568+.026*i+.008*cos((u-.5)*48+i*pi)
        shoe+=rgb((17*G(v,h,.004)-29*G(v,h-.004,.01))*ramp(j,.077,.068))
        shoe-=rgb(23*G(j,.068,.014)*G(v,h,.008))
    return mix(pants,shoe,ramp(v,.53,.54))
def paper(u,v):
    # Ink of a local broadsheet. Broken columns, rules and the mountain engraving.
    y=1-(v-.12)/.76
    x=(u-.028)/.42
    x=np.where(u<.51,x,(u-.53)/.44)
    q=clip(x,0,1)
    val=1-.11*cos(2*pi*u)+.16*G(u,.974,.017)-.035*y
    inside=ramp(x,.031,.044)*ramp(x,.97,.954)*ramp(y,.028,.035)*ramp(y,.979,.96)
    base=np.array([202,188,161])*rgb(val)+[7,10,14]
    ink=np.array([77,67,61])
    f=(x*4)%1
    line=((y+.0015*sin(x*27))*96)%1
    block=(f>.058)&(f<.89+.055*sin(y*576+x*4))&(line>.18)&(line<.69)
    mask=.57*block
    for a,b in [(.05,.122),(.46,.513),(.716,.754)]:
        mask=np.where((y>a)&(y<b),.82*(cos(236*x)>-.26)*(abs(y-a-.026)<.019)+.61*(abs(y-a)<.006),mask)
    insidePic=(x>.1)&(x<.9)&(y>.155)&(y<.413)
    peak=.34-.135*mx(0,1-abs((x-.63)*3.9))-.076*mx(0,1-abs((x-.31)*4.4))+.006*sin(87*x)
    mtn=.22+.28*(y>peak)+.22*(y>peak+.05+.026*sin(x*80))+.14*(y>.36+.013*cos(94*x))
    mask=np.where(insidePic,mtn,mask)
    mask+=.89*G(y,.14,.005)+.75*G(y,.426,.004)
    mask=np.where((v<.1)|(v>.9),.36+.23*sin(706*v+u*3)+.14*cos(v*1211),mask*inside)
    col=mix(base,ink,mask*.82)
    a=(.97-u)/.44
    page=sample(news,(a-.04)*news.shape[1]/.92,(y-.04)*news.shape[0]/.92)
    pressed=page*.74+[23,28,36]
    col=mix(col,pressed,ramp(a,.032,.049)*ramp(a,.968,.95)*ramp(y,.031,.044)*ramp(y,.97,.959))
    return col*rgb(1-.22*G(y,.65,.212)-.12*G(y,.86,.14))
def make(root):
    global skin,cloth,news
    news=picture(root/"news.png")
    skin=picture(root/'portrait.png');cloth=picture(root/'coat.png')
    print('paint sources',skin.shape,cloth.shape,skin[500,320],cloth[333,444])
    atlas=np.full((1024,1024,3),106.,np.float32)
    gen=np.random.default_rng(7141)
    for name,(x0,y0,x1,y1) in form.rects.items():
        w=x1-x0;h=y1-y0
        scale=2
        v,u=np.mgrid[:h*scale,:w*scale];v=(v+.5)/(h*scale);u=(u+.5)/(w*scale)
        if name=='coat':c=coat(u,v)
        elif name=='head':c=head(u,v)
        elif name.startswith('sleeve'):c=sleeve(u,v,name.endswith('L'))
        elif name.startswith('leg'):c=leg(u,v)
        elif name=='paper':c=paper(u,v)
        else:c=np.array([102,81,72])*rgb(.97+.19*sin(pi*2*u)+.14*G(v,.61,.14)-.12*G(v,.75,.03))+[7,8,11]
        c=c.reshape(h,scale,w,scale,3).mean(axis=(1,3))
        c+=gen.normal(0,1.65 if name=='head' else 3.2,(h,w,1))
        atlas[y0-6:y1+6,x0-6:x1+6]=np.pad(c,((6,6),(6,6),(0,0)),mode='edge')
    sculpt_light(bpy.data.meshes["body"],atlas)
    img=bpy.data.images.new('Nocturne',1024,1024,alpha=False)
    buf=np.ones((1024,1024,4),np.float32);buf[:,:,:3]=clip(atlas[::-1]/255,0,1)
    img.pixels.foreach_set(buf.ravel());img.update()
    img.file_format='JPEG';img.filepath_raw=str(root/'nocturne.jpg')
    img.save(quality=97)
    return bpy.data.images.load(str(root/'nocturne.jpg'))

def sculpt_light(me,atlas):
    """Diffuse light and short-range occlusion on the closed sculpt, in rest pose."""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    me.calc_loop_triangles()
    triangles=me.loop_triangles
    bvh=BVHTree.FromPolygons(form.P,[tuple(t.vertices) for t in triangles],all_triangles=True)
    directions=[Vector((cos(i*2.39996)*sqrt(1-z*z),sin(i*2.39996)*sqrt(1-z*z),z)) for i,z in enumerate(np.linspace(-.996,.996,160))]
    vals=[]
    for vert in me.vertices:
        n=vert.normal;p=vert.co+n*.0004
        shade=0.;sw=0.
        for d in directions:
            w=n.dot(d)
            if w<=.001:continue
            hit=bvh.ray_cast(p,d,.226)
            sw+=w
            if hit[3]!=None:shade+=w*(1-hit[3]/.226)**1.3
        ao=shade/sw
        fac=1.035-.53*ao+.109*n.z-.073*max(0,-n.z)
        if vert.co.z>1.553:fac=1+(fac-1)*.55
        vals.append(fac)
    vals=np.array(vals)
    points=np.array([p.uv[:] for p in me.uv_layers.active.data])*[1024,-1024]+[0,1024]
    weight=np.full(atlas.shape[:2],-10.)
    tint=np.ones_like(weight)
    for tri in triangles:
        a,b,c=points[list(tri.loops)]
        axes=np.stack([b-a,c-a]).T
        if abs(np.linalg.det(axes))<1e-6:continue
        dims=np.linalg.inv(axes)
        x0,y0=np.floor(np.min([a,b,c],axis=0)-3).astype(int)
        x1,y1=np.ceil(np.max([a,b,c],axis=0)+3).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        v,w=dims@np.stack((x+.5-a[0],y+.5-a[1])).reshape(2,-1)
        v=v.reshape(x.shape);w=w.reshape(x.shape);u=1-v-w
        t=mn(mn(v,w),u)
        cropped=weight[y0:y1,x0:x1];tar=tint[y0:y1,x0:x1]
        i,j,k=vals[list(tri.vertices)]
        use=t>cropped
        tar[use]=clip((u*i+v*j+w*k)[use],.54,1.18)
        cropped[use]=t[use]
    # soften vertex boundaries and bleed to filtering gutter
    for _ in range(2):
        tint=(tint*4+sum(np.roll(tint,j,axis=i) for i in (0,1) for j in (1,-1)))/8.
    atlas[:]=atlas*rgb(tint)+rgb(mx(0,1-tint))*[18,20,26]
