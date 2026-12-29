# Full-resolution colour and relief painting in atlas space.
from numpy import sin as sn, cos as cs, exp as ex, abs as ab, sqrt as rt, maximum as mx, minimum as mn
def sat(t):return np.clip(t,0,1)
def bell(d,w):return ex(-((d/w)**2))
def mix(a,b,t):
    t=np.asarray(t)[...,None];return a*(1-t)+b*t
def col(v,c=(1,1,1)):return np.asarray(v)[...,None]*np.array(c)
def rr(x,y,w,h,r=1.5):
    a=ab(x)-w+r;b=ab(y)-h+r
    return np.hypot(mx(a,0),mx(b,0))+mn(mx(a,b),0)-r
def hash2(x,y):
    v=sn(x*12.9898+y*78.233+2.273)*43758.5453
    return (v-np.floor(v))*2-1
def noise(x,y,scale=1,t=None):
    x=x/scale;y=y/(t or scale)
    i=np.floor(x);j=np.floor(y);x-=i;y-=j
    x=x*x*(3-2*x);y=y*y*(3-2*y)
    return (hash2(i,j)*(1-x)+hash2(i+1,j)*x)*(1-y)+(hash2(i,j+1)*(1-x)+hash2(i+1,j+1)*x)*y
def scratch(w,h,seed):
    im=np.zeros((h,w))
    rng=np.random.default_rng(seed)
    rand=rng.uniform
    for i in range(w*h//1040):
        x=rand(0,w);y=rand(0,h)
        ang=rand(-1.6,1.6) if i%2 else rand(-.24,.24)
        l=min(240,4+rng.exponential(23))
        sx,sy=cos(ang)*l,sin(ang)*l
        sl=np.s_[max(0,int(y+min(0,sy)-2)):int(y+max(0,sy)+3),max(0,int(x-2)):int(x+sx+3)]
        z=im[sl]
        yy,xx=np.indices(z.shape);xx=xx+sl[1].start-x;yy=yy+sl[0].start-y
        t=(xx*sx+yy*sy)/l**2;f=(yy*sx-xx*sy)/l
        z+=bell(f,rand(.37,1.13))*sat(mn(t,1-t)*6)*rand(-.68,1.35)
    return im
def saveimage(name,pix):
    height,width=pix.shape[:2]
    im=bpy.data.images.new(name,width=width,height=height,alpha=False)
    im.pixels.foreach_set(np.dstack([np.clip(pix[::-1]/255,0,1),np.ones((height,width))]).astype('f').ravel())
    im.update()
    im.filepath_raw=os.path.abspath(name)
    im.file_format='JPEG' if name.endswith('jpg') else 'PNG'
    im.save(quality=95)
    bpy.data.images.remove(im)
def loadsrc(path):
    im=bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    buf=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1,:,:3]*255
def swatches():
    global src
    src={}
    for path,names in [('grain',['fig','blue']),('patina',['stain','redwood']),('trim',['duck','bronze','rubber','red']),('wear',['canvas','brass','grit','hull'])]:
        img=loadsrc('art/'+path+'.png')
        ny,nx=img.shape[:2];ny//=2;nx//=len(names)//2
        for j,key in enumerate(names):
            y=j//(len(names)//2)*ny;x=j%(len(names)//2)*nx
            r=img[y+6:y+ny-6,x+6:x+nx-6].copy()
            src[key]=r-r.mean((0,1))
def sample(key,x,y):
    # Pixel pitch is that of the original material paintings. Reflect across
    # patch bounds to avoid a brightness step when wrapping a long strip.
    tex=src[key]
    def fold(v,n):
        return np.abs((v.astype('i')+n-1)%(2*n-2)-n+1)
    return tex[fold(y,tex.shape[0]),fold(x,tex.shape[1])]
def grain(a,b,x,y):
    return sample(a,x,y)*.63+sample(b,x+358,y+197)*.55
def cut(d,width=.47,power=1):
    global c,bump,rough,shade
    line=bell(d,width)
    c*=col(1-power*.67*line)
    c+=col(power*(bell(d-width*1.39,width*.5)*48+bell(d+width*1.6,width*.59)*32)*(1+.27*burr),(1,.966,.905))
    bump-=power*(line*1.23+.48*bell(d,width*2))
    rough+=line*.14
    shade*=1-.32*power*line
def pin(x,y,r,angle=0):
    global c,bump,rough,metal
    d=np.hypot(x,y)
    e=d-r
    inside=sat(-e*4)
    c=mix(c,col(51+cloud*12+burr*9+16*bell(d,.8*r)+6*cs(d*14),(.98,1,1.016)),inside)
    bump+=inside*(.87+bell(d,r*.72)*1.2+.031*cs(d*13))
    rough-=inside*.083
    metal+=inside*.05
    cut(e,.44,1.34)
    cut(e+.74,.14,.56)
    c+=col(bell(e-.52,.23)*(26+16*pat))
    if angle:
        s=sn(angle)*x+cs(angle)*y;q=cs(angle)*x-sn(angle)*y
        slit=rr(q,s,r-.64,.56,.22)
        c*=col(1-.84*sat(-slit*6))
        c+=col(bell(slit-.22,.13)*61)
        bump-=sat(.52-slit*2)*1.68
    else:
        cut(d-r*.4,.25,.68)
        c*=col(1-.68*sat(3*(r*.32-d)))
        bump-=sat(r*.35-d)*2
def steel(edge,base=(56,65,77),rub=0,scale=1):
    global c,bump,rough,metal
    g=grain('blue','stain',X,Y)
    brush=noise(X,Y,95,2.3)*5+noise(X,Y,24,.96)*4
    halo=sat(edge+cv*1.63)
    # Worn bluing reveals a cold, burnished edge with a thin broken oxide rim.
    a=halo*(.927+.4*cloud+noise(X,Y,91,57)*.22)+burr*.196+pat*.273+scuff*.55
    brk=sat((a-.78)*2.6)
    bare=sat((a-1.06)*3.34)
    c=col(1+cloud*.113+halo*.213+rub*.19,base)+g*.91
    c+=col((brush+3*rnd+burr*3+scuff*42)*scale)
    c=mix(c,col(.87+cloud*.22+burr*.09,(143,95,58)),brk*.72)
    c=mix(c,col(.88+cloud*.12+rnd*.06,(184,172,151)),bare*.94)
    c+=col(sat(a-.52)*16+mx(scuff,0)*18,(1,.942,.822))
    rough=.443+.068*cloud+.038*burr+g[:,:,0]*.0024-.085*rub-.062*halo+.064*brk-.12*bare
    metal=.84-cloud*.048-.25*brk+.33*bare+.025*burr
    bump=g.mean(2)*.007+.028*brush+.026*rnd-.35*scuff-.12*bare+.046*burr
def walnut(fore=False):
    global c,rough,metal,bump
    a=Y+14*sn(.006*X+.008*Y)+7*sn(.017*X+.02*Y)+2*cloud
    if not fore:a+=.083*X
    g=grain('fig','redwood',X,a)
    # Open pores under hand rubbed oil
    flake=noise(X,a,44,2.9)
    pores=sat((noise(X,a+flake,19,1.4)-.42)*3.4)
    tone=.89+.103*cloud+.091*flake+.06*sn(.18*a+.48*cloud)+.057*sn(.085*a)-.106*pores
    c=col(tone,(122,55,28) if not fore else (125,57,27))+g*1.12
    c+=col(5*burr+2*rnd+42*scuff+54*sat(pat-1.18),(1,.85,.59))
    bump=g[:,:,0]*.006+.039*rnd+.047*burr-.24*pores-.42*scuff
    rough=.396+.052*cloud+.046*burr+.088*pores
    metal=0*rough
def duck(edge,stitches):
    global c,rough,metal,bump
    g=grain('duck','canvas',X,Y)
    twill=sn(1.14*X+.15*Y)*cs(1.72*Y)*.6+.4*sn(Y*1.53)
    c=col(.95+.147*cloud+.055*burr+.075*twill,(100,88,56))+g*.78
    c+=col(10*noise(X,Y,80,6)+scuff*28)
    c*=col(1-.42*bell(edge-6.8,1.15)-.36*bell(edge,.97))
    bump=g.mean(2)*.015+twill*.13+.08*burr-.66*bell(edge-7,1.15)
    rough=.834+.047*cloud+.06*twill;metal=0*bump
    for dist,q in stitches:
        thread=rr((q+2.35)%4.7-2.35,dist+.092*((q+2.35)%4.7-2.35),1.88,.47,.46)
        c*=col(1-.47*bell(dist,1.04))
        c=mix(c,col(.92+.11*burr+.14*sn(q*12),(209,179,122)),sat(.61-thread*3))
        bump+=1.08*bell(thread+.33,.46)-.43*bell(dist,1.1)
def rubber():
    global c,rough,metal,bump
    g=grain('rubber','grit',X,Y)
    c=col(.96+cloud*.19,(36,34,35))+g*.79+col(3*burr+23*scuff)
    bump=g[:,:,0]*.012+.07*burr-.25*scuff
    metal=0*bump;rough=.73+.051*cloud+.04*rnd
def engraved():
    global c,rough,bump
    # Escutcheon with a hand-cut diamond field and a double incised border
    x=np.interp(U*4064,bodyU,bodyY);q=(ab(VV-.5)-.25)*161
    p=x+42-.84*q
    e=rr(p,q,38-2.6*sn(q*.12),16.25+1.7*sn(.063*p),11)
    m=sat(-e*3)
    d=mn(ab(((p+.76*q+.98)%1.96)-.98),ab(((p-.76*q+.98)%1.96)-.98))
    c*=col(1-m*(.51-d*.49))
    c+=col(m*bell(d-.63,.2)*(23+11*cloud),(1,.61,.41))
    bump+=m*(1.81*np.sqrt(d+.04)-1.66)
    rough+=m*.136
    cut(e,.51,1.16);cut(e-1.81,.21,.67)
    c+=col(bell(e-1,1)*31,(1,.72,.57))
def receiver(x,t):
    global c,bump,rough,metal,shade
    h=np.interp(mn(t,1-t),perim[:13],[p[1] for p in profile[:13]])
    l=mn(t,1-t)*217
    a=(t-.5)*217
    rib=ab(a)-7.25
    ledge=rr(x-118,h-10,96,1.38,1.23)
    # Angled leading cut on the long blind recess
    side=mx(rr(x-129,h-48,72,12,8),56-x+(h-48)*.76)
    side=np.where(t>.5,side,128)
    win=np.where(t<.5,rr(x-160,h-52.5,44,10.6,3.65),86)
    gate=rr(x-160,l,44,12,4.4)
    w=mn(win,gate)
    edge=mx(mx(bell(l-82,1.35),bell(l-20,1.38)),mx(bell(x-14,1.31),bell(x-219,1.53)))
    edge=mx(edge,mx(.71*bell(w-1,.8),.68*bell(side-1,.67)))
    edge=mx(edge,.67*bell(rib-.6,.64))
    steel(edge,rub=bell(h-50,17)*bell(x-49,62))
    # Subtle milled feed lines and a warm iron patina
    c+=col(6*noise(x,l,26,1.72)+4*noise(x,l,5,.38))
    c+=col(8*bell(l-25,8)+7*noise(x,l,49,18),(1,.61,.31))
    c+=col(bell(l-84,4.7)*(12+6*pat)+bell(l-92,2)*12)
    # Fine anti-glare cuts across the rib.
    m=sat(-rib*3)
    c=mix(c,col(39+10*cs(x*4.9)+7*cs(a*4.1)+burr*5+5*cloud,(.92,.973,1)),m*.93)
    bump+=m*(.62+.23*cs(x*4.9)+.125*cs(a*4.1))
    rough+=m*.16
    cut(rib,.52,1.13);cut(rib-1.84,.24,.86)
    c+=col(bell(rib-1.03,.45)*(33+20*burr))
    c*=col(1-.43*sat(-rr(x-67,a,15,17,3)/4))
    # Machined pocket, concentric border and three flutes
    m=sat(-side)
    c*=col(1-.13*m-.21*bell(side+1.15,1.27))
    c+=col(m*(6*sn(6*h)+bell(side+2,1.6)*16+8*bell(h-49,10)))
    bump-=m*.48
    cut(side,.52,.73);cut(side+2.28,.21,.55)
    for off in [43,48,53]:
        slot=mx(rr(x-131,h-off,55,1.27,1.27),75-x+(h-48)*.63)
        slot=np.where(t>.5,slot,45)
        m=sat(.5-slot)
        bump-=m*1.67
        c*=col(1-.61*m)
        c+=col(bell(slot-.62,.39)*(26+9*burr))
        shade*=1-.18*m
    cut(w,.58,.95)
    c*=col(1-.55*sat(-w))
    c*=col(1-.51*bell(x-215,.51)-.48*bell(x-15,.65)-.22*bell(x-222,3))
    bump-=.84*bell(x-215,.47)
    cut(ledge,.32,.6)
    cut(rr(x-118,h-14,96,.28,.26),.18,.44)
    for x0,h0,r,s in [(32,19,5.45,.76),(94,19,4.46,0),(106,53,3.74,-.46)]:
        pin(x-(np.where(t<.5,106,49) if x0==106 else x0),h-h0,r,s)
    pin(x-38,h-38,6.12,-.9)
    spot=np.hypot(x-48.3,h-38)
    cut(spot-1.68,.32)
    c=mix(c,[191,55,23],sat((1.43-spot)*4))
    c*=col(1-.36*bell(x-17,2.8))
def body():
    global c,bump,rough,metal,shade
    x=np.interp(U*4064,bodyU,bodyY);t=VV
    if x.min()>12:
        receiver(x,t);return
    if x.min()>-130:
        walnut();engraved()
        c+=col(12*bell(t-.5,.07)+17*bell(x+71,29)*bell(ab(t-.5)-.27,.08),(1,.72,.47))
        rough-=.041*bell(x+48,37)
    elif x.min()>-251:
        edge=mn(x+250,-130-x)
        q=217*t
        duck(edge,[(edge-3.5,q),(edge-10.8,q+1.85),(ab(t-.5)*217-88,x)])
        panel=rr(x+190,217*(t-.253),49,17,4.2)
        c*=col(1-.45*sat(-panel/3)-.16*bell(edge,3.4))
        cut(panel,.54,.84)
        c+=col(bell(panel+3,.51)*sat(cs(q*1.5+x*1.5)+.34)*67,(1,.9,.66))
        c*=col(1-.5*sat(-rr(x+190,217*(t-.245),46,31,6)/11))
    elif x.min()>-295:
        walnut()
    else:
        rubber()
        # moulded ribs run around the perimeter of the recoil pad
        rib=bell(x+309,9)
        c+=col(rib*(9*cs(t*tau*105)+6)+bell(x+317,1)*21)
        bump+=rib*.32*cs(t*tau*105)
    c*=col(1-.47*bell(x+250,3.4)-.43*bell(x+130,3.7))
    c+=col(bell(x+296,1.03)*69,(1,.86,.68))
    c*=col(1-.76*bell(x-12,1.28)-.45*bell(x+294,.73))
    bump-=1.81*bell(x-12,.66)
def accessories(key):
    global c,rough,bump,metal,shade
    u=U;t=VV;l=ab(t-.5)
    dist=np.hypot(u-.5,t-.5)*2
    if key=='pump':
        walnut(True)
        x=np.interp(u,pumpArc,[i[0] for i in pumpPath])
        d=mn(x-300,488-x)
        e=np.where((x>311.5)&(x<467.5),ab((x-318+6.5)%13-6.5),12)
        e=mn(e,ab(d-7.5)*1.8)
        c*=col(1-.62*bell(e,1.26)-.19*bell(e,2.3))
        c*=col(1-.57*bell(d,.58)-.34*bell(l,.071))
        c+=col((bell(e-2.32,.8)*(35+18*pat)+bell(e-3.3,1.7)*11+bell(d-4,1)*27),(1,.87,.62))
        bump-=.42*bell(e,.41);rough-=.046*sat((e-1)*.7)
    elif key=='barrel':
        x=np.interp(u*2656,barS,barY)
        j=mn(ab(x-233),ab(x-242))
        steel(mx(.15*bell(l-.16,.025),mx(bell(j-1,1),bell(x-676,1.33)*1.13)),rub=.19)
        c+=col(6*noise(x,Y,41,1.42)+16*bell(l-.162,.045)+5*bell(l-.105,.021))
        c*=col(1-.48*bell(l-.5,.12)-.47*bell(x-222,3))
        cut(j,.56)
        c+=col(39*bell(j-1.54,.58)+42*sat((u-.986)*120))
        c*=col(1-.37*bell(x-570,13)*bell(l-.5,.12)-.52*bell(x-657,21)*bell(l,.067))
    elif key=='tube':
        x=np.interp(u,tubeArc,[i[0] for i in tubePath])
        edge=mn(ab(x-603),ab(x-632))
        steel(bell(edge,1.48),(54,59,64),rub=bell(x-342,118))
        # polish from the full slide travel
        run=bell(l-.224,.07)*sat((x-232)/14)*sat((473-x)/25)
        c+=col(run*(31+12*noise(X,Y,220,3))+13*bell(l-.19,.042))
        rough-=run*.14
        c*=col(1-.27*bell(l,.082)-.39*bell(x-568,18)-.49*bell(x-222,12))
        knurl=sat((x-609)*2)*sat((627.5-x)*2)
        check=sn(t*20*tau+x*1.65)*sn(t*20*tau-x*1.65)
        c=mix(c,col(48+12*check+7*burr,(1,.98,.935)),knurl)
        bump+=.75*check*knurl
        cut(ab(x-618.5)-9.1,.53);cut(edge,.61)
    elif key.startswith('case'):
        reserve=key!='case4'
        x=u*(73 if reserve else 70)
        g=grain('red','hull',X,Y)
        c=col(.964+.115*cloud+.033*sn(Y*1.21),(170,36,21))+g*.89+col(26*scuff+3*burr)
        rough=.455+cloud*.073+g[:,:,0]*.0018;metal=rough*0
        bump=g[:,:,0]*.008+.079*sn(Y*1.21)+.036*burr
        if reserve:
            edge=mn(x-21.2,45.76-x)
            keep=[c,bump,metal,rough]
            duck(edge,[(edge-3.1,t*63)])
            m=sat(edge*2)
            c=mix(keep[0],c,m)
            bump,metal,rough=[a*(1-m)+b*m for a,b in zip(keep[1:],(bump,metal,rough))]
            c*=col(1-.49*bell(edge,.72))
        m=sat((20.7-x)*3)
        g=grain('bronze','brass',Y,X)
        c=mix(c,col(1+.084*cloud,(190,130,58))+g+col(9*noise(X,Y,2,74)+scuff*39),m)
        metal+=m*.93;rough-=.143*m
        # Transverse burnish around the shells, interrupted by the cloth and crimp.
        wear=bell(l-.22,.043)*.57+bell(l-.32,.027)*.22+bell(l-.11,.06)*.31
        c+=col(wear*(m*46+18+6*cloud),(1,.91,.72))
        c*=col(1-.19*bell(x-22,4.2)-.10*bell(x-59,4.4))
        bump+=m*(g.mean(2)*.005+.101*cs(X*.85))
        cut(x-4.5,.48);cut(x-20.4,.44)
        c+=col(bell(x-2.3,1.33)*47+bell(x-19,.56)*28+bell(x-(69 if reserve else 65),1.1)*24)
        c*=col(1-.27*bell(t-.75,.11))
    elif key.startswith('primer'):
        g=grain('bronze','brass',Y,X)
        c=col(1+.084*cloud,(179,118,53))+g+col(6*sn(dist*131)+scuff*39)
        rough=.39+.06*cloud;metal=.94+0*u;bump=g.mean(2)*.005+.08*cs(dist*131)
        c=mix(c,col(166+burr*7,(1,.91,.82)),sat((.303-dist)*41))
        cut(dist-.332,.041);cut(dist-.864,.033);cut(dist-.765,.017,.67)
        # A ring of unlettered punch dots
        m=bell(dist-.61,.036)*sat(sn(np.arctan2(t-.5,u-.5)*12)*3-1.74)
        c*=col(1-.57*m);bump-=.67*m
    elif key.startswith('crimp'):
        g=grain('red','hull',X,Y)
        fold=ab(sn(4*np.arctan2(t-.5,u-.5)+dist*.63))
        c=col(.78+.27*fold+.109*cloud,(155,33,18))+g
        rough=.5+.04*cloud;metal=0*t;bump=fold*2+.044*burr
        c*=col(1-.62*bell(fold,.155)-.59*bell(dist,.108))
        cut(dist-.94,.036)
    elif key=='butt':
        rubber()
        x=(u-.5)*34;h=(t-.5)*125
        c+=col(9*sn(Y*1.32)+15*bell(dist-.935,.042))
        bump+=.18*sn(Y*1.32)
        pin(x,ab(h)-36,3.93,-.98)
    elif key in ['bore','boreend','well','well1','well2','pumpin','tube1']:
        steel(0,(21,22,24))
        c*=col((.34+bell(u,.15)*1.08) if key=='bore' else .45 if key=='boreend' else .67)
        rough+=.14
    else:
        edge=mx(bell(u-.05,.036),bell(u-.953,.04))
        steel(edge*.76+bell(l-.22,.032)*.19,(49,56,65))
        if key=='bolt':
            x=u*86;z=t*48
            c+=col(65+9*noise(X,Y,36,1.6),(1,.89,.78))
            c*=col(1-.46*bell(x-58.9,.82)-.25*bell(x-5,5)-.42*bell(l-.135,.08))
            rough-=.098
            cut(x-59,.47);pin(x-71,z-12,3.85,-.88)
            cut(rr(x-35,z-7.5,20,.78,.78),.26,.63)
        if key=='carrier':
            c+=col(32+7*noise(X,Y,59,1.5))
            cut(rr(u*78-39,mn(t,1-t)*46,27,4.3,4.3),.53)
        if key=='clamp':
            pin((u-.303)*50,(ab(t-.5)-.25)*93,4.65,-.84)
            cut((ab(u-.3)-.121)*50,.41)
        if key=='tube2':pin((u-.5)*8,(t-.5)*8,2.84,.65)
        if key=='trigger':
            c+=col(34+11*cs(t*23),(1,.85,.6))
            rough-=.089
        if key=='bow':c+=col(11*bell(l-.33,.094))
        if key=='leaf1' or key=='leaf2':
            x=(u-.5)*36;z=69+14*t
            c+=col(7*sn(Y*.98))
            bump+=.07*sn(Y*.98)
            r=np.hypot(ab(x)-9.94,z-78.32)
            cut(r-2.65,.39);cut(r-3.4,.16,.63)
            if key=='leaf1':
                m=sat((2.07-r)*8)
                c=mix(c,col(1+cloud*.044,(255,224,151)),m)
                metal*=1-m;rough+=.12*m
            c+=col(bell(z-81.2,.64)*24)
        if key=='leaf':
            s=mn(t,1-t)*93
            c*=col(1-.41*bell(s-24,4))
            c+=col(26*bell(s-13,1)+9*sn(X*.63))
            bump+=.09*sn(X*.63)
            pin(24*u-14.5,s-5,2.5,.58)
            cut(24*u-19.2,.27,.62)
            cut(24*u-4.7,.37)
        if key.startswith('blade'):
            if key=='blade':
                m=sat((u-.641)*22)*sat((t-.212)*83)*sat((.61-t)*80)
            else:m=sat((t-.45)*32) if key=='blade2' else t*0
            c=mix(c,col(.98+.037*burr,(250,81,7)),m)
            metal*=1-m
def texture():
    global c,shade,metal,rough,bump,X,Y,U,VV,pat,burr,rnd,cloud,scuff,cv
    import time
    swatches()
    output=np.empty((3,4096,4096,3),'u1')
    output[0]=[41,43,46];output[1]=[128,128,255];output[2]=[255,145,0]
    master=np.load('tmp/master.npy',mmap_mode='r')
    start=time.time()
    for idx,(key,(x,y,w,h)) in enumerate(charts.items()):
        print('painting',key,round(time.time()-start,1),flush=True)
        margin=9
        sc=scratch(w+2*margin,h+2*margin,12653+idx)
        xs=[-margin,w+margin]
        if key=='body':
            xs=[-margin]+[round(bu(j)*4064) for j in (-294,-250,-130,12)]+[w+margin]
        for left,right in zip(xs,xs[1:]):
            stride=450000//(right-left)
            for top in range(-margin,h+margin,stride):
                bottom=min(h+margin,top+stride)
                target=np.s_[y+top:y+bottom,x+left:x+right]
                norm=master[target].astype('f')
                cv=norm[:,:,3];occ=norm[:,:,2]
                sy,sx=np.mgrid[top:bottom,left:right]
                X=sx+x+.5;Y=sy+y+.5
                U=(sx+.5)/w;VV=(sy+.5)/h
                rnd=hash2(X,Y)
                burr=.83*noise(X,Y,5)+.68*noise(X,Y,2)+.42*rnd
                cloud=.6*noise(X,Y,117)+.47*noise(X,Y,44)+.4*noise(X,Y,16)+.28*noise(X,Y,6)
                pat=cloud*1.36+.46*burr+.22*noise(X,Y,8)
                scuff=sc[top+margin:bottom+margin,left+margin:right+margin]
                shade=np.ones_like(X)
                if key=='body':body()
                else:accessories(key)
                # The high-poly visibility term is softened on moving surfaces.
                power=.46 if key in ('tube','bolt','carrier') else .84
                shade*=np.clip(1-power*occ+.38*mn(cv,0),.25,1)
                c+=col(mx(cv,0)*(39+21*pat),(1,.958,.863))
                c*=col(.22+.78*shade)
                c+=col(sat((occ-.27)*2)*sat(pat+.2)*8,(1,.73,.52))
                dv,du=np.gradient(bump)
                # +V points upwards in the authored tangent frame
                nx=-du+norm[:,:,0];ny=dv+norm[:,:,1]
                div=1/rt(1+nx*nx+ny*ny)
                outn=np.stack([nx*div,ny*div,div],axis=-1)*127.5+127.5
                orm=np.stack((shade,np.clip(rough+.03*occ,.19,.993),sat(metal)),axis=2)
                output[0][target]=np.clip(c+.5,4,255)
                output[1][target]=np.clip(outn+.5,0,255)
                output[2][target]=np.clip(orm*255+.5,0,255)
    for i,name in enumerate(['field','normal','orm']):
        saveimage('tmp/'+name+'.jpg',output[i].astype('f'))
    print('finished maps',time.time()-start)
