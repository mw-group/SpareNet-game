"""The ink plate. Graded washes & bristle marks in the same coordinates as the cut patterns.
The generated design painting is also the source for the ribbon studies and old wood grain.
"""
import numpy as np
from numpy import sin,cos,pi,exp
from shape import areas
sat=lambda x:np.clip(x,0,1)
def mix(a,b,w):return a+(b-a)*sat(w)
def soft(t):
    x=sat(t)
    return x*x*(3-2*x)
def ramp(a,b,t):return soft((t-a)/(b-a))
def bump(x,r):return exp(-(x/r)**2)
def pick(im,x,y):
    x,y=np.broadcast_arrays(x,y)
    i=np.floor(x).astype(int);j=np.floor(y).astype(int)
    a=x-i;b=y-j
    j%=im.shape[0];i%=im.shape[1]
    l=(j+1)%im.shape[0];k=(i+1)%im.shape[1]
    return mix(mix(im[j,i],im[j,k],a),mix(im[l,i],im[l,k],a),b)
def dab(x,y):
    return pick(grain,x,y)
def fleck(x,y):
    return dab(x*.63,y*.48)+.58*dab(x*1.58,y*1.35)
def bristle(x,y):
    return (dab(x*.041,y*.029)*5+dab(x*.101+y*.036,y*.051)*5+dab(x*.19,y*.028)*4+
            dab(x*.29,y*.12)*3+dab(x*.8,y*.07)*3+fleck(x,y)*2)
def nick(x,y):
    return dab(x*.13,y*.17)+dab(x*.42,y*.5)*.56+dab(x*.81,y*.09)*.25
def study(x,y):
    return pick(design,x,y)
def wear(x,y,tone):
    return mix(tone,248,sat(.3+.63*nick(x,y)+.35*dab(x/25,y/15)))
def scumble(x,y,seed):
    # Flats and chisel-ended brush marks; the loaded edge skips over the paper tooth.
    rng=np.random.default_rng(seed)
    z=x*0.;H,W=x.shape
    for i in range(int(H*W*.0025)):
        px=rng.integers(0,W);py=rng.integers(0,H)
        a=rng.uniform(3,16);b=rng.uniform(13,52)
        sl=rng.uniform(-.47,.47)
        br=rng.uniform(-.25,.25)
        if seed==5:sl=sl*.41+.19*sin(px*.038+py*.01)
        if i%7==0:b*=.34;a*=1.55
        w=int(1.6*a+b*abs(sl)+6)
        box=np.s_[max(0,py-int(b*1.4)):py+int(b*1.4),max(0,px-w):px+w]
        a0=(x[box]-px+5.);b0=(y[box]-py+5.)
        my=b0/b+.4*br*a0/a
        mx=(a0-sl*b0)/a+br*my*my
        # broken paint edge with larger fields of dry and light pigment
        n=.1*sin(a0*3.3-sl*b0*3.3)+.063*cos(4*mx+my*2.5)+.083*sin(mx*9.6)
        alpha=ramp(1.01,.57,abs(mx)+my*br+.4*n)*ramp(1,.5,abs(my)+n+abs(mx)*.22)
        z[box]=mix(z[box],rng.normal()*17.+6*mx,alpha*rng.uniform(.45,.91))
    return z
def matt(z,tooth):
    return z*.77+9*np.floor((z+tooth*4+18)/39)
def robe(u,v,x,y):
    # Distance around the skirt in gores, panel gap centred on +/-16
    s=((u*32+8)%32-16)
    t=pi*s/16
    back=u*32-24
    r=abs(back)
    fx=x+9*sin(v*4.5+t*3)+.01*y
    pen=bristle(fx,y)
    dry=nick(fx,y)
    warp=.035*dry+.055*dab(fx*.05,y*.032)+.03*dab(fx*.1,y*.09)
    light=169-18*sin(t)+22*cos(t)+24*sin(v*pi*.88)
    light-=48*bump(v-.345,.167)*(1+.34*cos(t))
    light-=30*bump(abs(s)-4,.93)*ramp(.5,.09,v)
    light+=24*bump(v-.145,.085)
    # radiating slashes at the hollow of the waist
    h=abs(s)+warp
    light-=48*bump(h-(2.77-3.1*(v-.30)),.53)*bump(v-.239,.125)
    light+=18*bump(h-(2.17-4*(v-.3)),.74)*bump(v-.22,.13)
    light-=44*bump(s+.4,.76)*bump(v-.4,.18)
    # pressure folds; one broad dark wash, one sharp tapering cut, a dry foot
    z=light.copy()
    grooves=[(-13.57,1.3,56,.8),(-11.7,1.1,32,.28),(-9.76,-.54,69,.65),(-7.14,.96,53,-.2),
             (-4.22,.85,91,-.38),(-2.02,.3,57,.7),(-.44,.72,46,-.4),
             (1.15,.07,74,-.3),(3,.13,96,-.9),(5.92,-.74,86,-.72),(8.83,-.28,72,.6),(11.25,.57,68,-.3),(13.48,-.05,86,-.56)]
    for i,(p,b,a,g) in enumerate(grooves):
        d=(s-p+warp*.76-b*(1-v)**2-.186*sin(5*v+p))
        w=(.34+.12*cos(p))*(.72+.45*v+.26*sin(6*v+p))
        power=(.65+.32*sin(v*4+p*1.5)+.24*sin(9*v+2.1*p))*ramp(.20+g*.1,.54+g*.12,v)
        power+=.42*bump(v-.82,.28)*ramp(.49,.89,v)
        z-=a*(.66*bump(d,w*1.26)+.45*bump(d-.055,w*.35)+.26*bump(d+.22,w*2))*power
        z+=19*bump(d-.61,.5)*power
        z-=24*bump(d-.31-.24*sin(v*7),.085)*bump(v-.77+.13*sin(p),.21)
    # actual brush surface taken from the white flanks in the concept
    f=.5+.5*sin(s*1.47+v*1.22)
    p=f*.94
    cy=375+295*v
    cx=314-v*90+p*(28+84*v)
    pigment=(study(cx,cy)-196)*.29
    z-=25*bump(h-7.11,.97)*bump(v-.55,.26)+29*bump(h-10,.68)*bump(v-.71,.27)
    z-=33*bump(r-3,.89)*ramp(.28,.64,v)
    z+=12*bump(h-6,.77)
    # broad chevron-shaped washes under the throat of the collar
    bib=v-.185+.032*h-.003*dry
    z-=39*bump(bib,.013)*ramp(3.4,1.0,h)+26*bump(bib-.033,.026)*ramp(3,1,h)
    z+=24*bump(bib+.021,.023)*ramp(3.4,1.0,h)
    z-=54*bump(h-1.58-.73*sin(8*v),1.43)*bump(v-.416,.202)
    z-=43*bump(h-4.47-.77*cos(v*19),.47)*bump(v-.45,.097)
    strokes=scumble(x,y,5)
    z=matt(z,dry)+pen*.85+pigment+strokes
    z+=11*ramp(120,210,z)
    # underside shadows; broad, bristly tide line, a few isolated dry streaks
    ink=.898+.014*sin(2.5*s+.4)+.011*cos(s*4)+.011*dab(fx*.09,6)+.005*dab(fx*.55,6)+.005*dry
    dirty=24*bump(v-ink+.025,.047)*ramp(-1.4,.2,dry+.9*dab(fx*.12,y*.04))
    z-=dirty+15*ramp(.6,.93,v)
    z=mix(z,13+sat((z-60)/150)*52+pen*.54+pigment*.38,ramp(-.003,.002,v-ink))
    z-=22*ramp(.96,.995,v)
    z=np.clip(z,12,232)
    # broken light on the lateral turning edges
    for q in [-8,8]:
        d=(s-q+.06*sin(v*17)+.018*dry)
        mask=ramp(.164,.06,abs(d))*ramp(-.2,.37,.17+sin(v*56+q)*.26+.27*dry)
        mask*=bump(v-.43,.039)+bump(v-.713,.054)+bump(v-.826,.03)+bump(v-.94,.021)
        z+=14*bump(d,.49)*bump(v-.71,.23)
        z=mix(z,211+pen,ramp(.988,.996,v+.002*dry)*bump(s-q,1.60)*ramp(-.12,.64,.1*dry+.4*sin(s*7.32)))
        z=mix(z,251+dry*4,mask)
        z-=18*bump(d+.28,.23)*ramp(.07,.22,v)*ramp(.93,.7,v)
    # high collar: grey pooled ink just below the turned edge
    h=v+warp*.024
    z-=31*bump(h-.13-.024*cos(2*t),.025)*ramp(.21,.115,h)
    z-=36*bump(h-.038,.019)
    z=mix(z,239+pen*.7,ramp(.023,.009,h))
    z=mix(z,83+pen,ramp(.004,.0001,h))
    # dark folded infill and five regularly spaced pressed white tapes 
    w=1.99+.21*cos(v*4)+.23*sin(v*6)
    r=r/w
    f=(back/w)
    lobe=dab(x*.08+sin(v*7),v*4.1)
    base=52+16*sin(f*9+v*2)+11*sin(f*14+.8)+lobe*5+pen*.65-29*bump(r-.96,.15)+strokes*.81
    base-=19*ramp(.67,.98,v)
    for i,(cx,cy,sz) in enumerate([(1450,210,30),(1451,279,33),(1454,355,37),(1453,434,41),(1454,519,46)]):
        center=.162+i*.111
        by=(v-center)*673
        bx=f*sz
        tape=study(cx+np.clip(bx,-sz,sz),cy+by)
        shadow=study(cx+np.clip(bx-1.5,-sz,sz),cy+by-3)
        window=ramp(-20,-13,by)*ramp(37,32,by)
        shade=ramp(90,155,shadow)*window
        base=mix(base,9+pen*.16,shade*.94)
        base-=19*bump(by-8,16)*bump(bx,21)+21*bump(by-9+abs(bx)*.29,3)
        ribbon=ramp(84,116,tape)*window
        base=mix(base,1.22*tape-34+pen*.44,ribbon)
    bound=r+.004*dry
    top=v-.092+.006*cos(f*2)
    z-=51*bump(bound-1.035,.09)*ramp(.0,.023,top)
    z+=21*bump(bound-1.18,.105)*ramp(.0,.023,top)
    z=mix(z,base,ramp(1.03,.998,bound)*ramp(-.003,.003,top))
    return z
def arm(k,u,v,x,y):
    sign=1 if k=='L' else -1
    t=u*2*pi
    p=x+10*cos(v*7+sign)+.11*y*sign
    ink=bristle(p,y)
    mark=nick(p,y)
    a=v+.002*mark
    # Plane lighting on the spiralling sleeve
    z=152-32*cos(t-.18)-sign*12*(-cos(t)) + 38*sin(t+.16)
    z+=17*bump(v-.62,.23)+17*bump(v-.27,.14)
    z-=53*bump(u-.83,.135)
    z-=36*bump(u-.13,.103)*ramp(.095,.34,v)
    crease=.142+.027*cos(t+.17)+.016*sin(t*2.1)+.002*mark
    z+=17*bump(v-crease+.053,.069)
    z-=59*bump(v-crease-.038,.031)+58*bump(v-crease-.012,.009)
    z+=23*bump(v-crease+.019,.019)
    # compression and diagonal stress folds at elbow
    for i,(q,w,power) in enumerate([(.352,.038,36),(.437,.015,48),(.47,.031,47),(.509,.012,50),(.548,.031,30),(.706,.029,22),(.82,.016,27)]):
        d=a-q-.054*cos(t+1.35+i*.25)-.027*sin(t*2-v*5)
        w=w*(.94+.46*cos(t+i*2))
        strength=.46+.54*sin(t*1.35+i*1.27)
        z+=(-power*bump(d,w)+16*bump(d+.023,w*2))*strength
    z-=41*bump(u-.666+.078*sin(v*7)+mark*.006,.05)*ramp(.17,.5,v)
    z-=37*bump(u-.345+.12*sin(v*5-5.8),.047)*bump(v-.29,.135)
    # tapered wedge from the painted sleeve
    sx=307+49*v+13*sin(t+.2)
    sy=162+197*v
    z+=19*bump(u-.32,.14)+18*bump(v-.077,.07)
    z-=26*bump(u-.64,.093)*bump(v-.415,.154)
    z=matt(z,mark)+ink*.92+(study(sx,sy)-194)*.36+scumble(x,y,40+sign)
    z+=9*ramp(138,214,z)
    z=mix(z,143-31*cos(t+.25)+ink,ramp(.886,1,v)*.94)
    z=np.clip(z,14,225)
    outer=u-.501+.025*sin(v*12+.6)+mark*.004
    rip=ramp(-.6,.23,.13+.38*mark+.58*sin(v*18+sign)+.45*dab(y*.06,7))
    outerlight=bump(v-.146,.034)+bump(v-.406,.032)+bump(v-.64,.031)+bump(v-.784,.02)
    z=mix(z,247+ink*.43,ramp(.033,.012,abs(outer))*rip*outerlight)
    z=mix(z,245+ink*.39,ramp(.015,.005,abs(a-crease+.012))*ramp(-.2,.42,mark+.6)*bump(u-.42,.188))
    return z
def brass(u,v,x,y):
    t=(u-.5)*pi*2
    a=v+.003*nick(x,y)
    d=bristle(x,y)
    z=33+16*cos(t+.63)+15*sin(3*t+.5)+d*.81
    z+=93*bump(t+.68,.29)*(.64+.38*sin(v*16-3)) +26*bump(t-.15,.17)
    z+=49*bump(t-1.33,.19)+88*bump(t+1.58,.11)
    z+=88*bump(t-2.75,.3)
    z+=42*bump(a-.045,.016)+53*bump(a-.204,.034)-48*bump(a-.108,.044)
    z+=44*bump(a-.532,.008)-28*bump(a-.554,.016)
    z+=115*bump(a-.594,.014)+28*bump(a-.625,.031)-22*bump(a-.653,.018)
    z=mix(z,13+d*.32+9*sin(t),ramp(.667,.686,a))
    z+=99*bump(a-.674,.008)
    return z
def board(u,v,x,y):
    # Edge-joined oak with polished wear strip on the low bevel
    t=np.where(v<.58,(v-.15)/.335,1-(v-.684)/.277)
    t=sat(t)
    k=1-t
    p=y+2*sin(10*u+.024*y)+.9*sin(23*u+.16*y)
    dust=nick(x,y)
    grain=bristle(p,x)
    # painted grain from the uninterrupted left half of the working face
    src=study(76+256*(.5+.49*sin(5*u+v*7)),766+55*k)
    z=58+grain*.93+(src-65)*.68+10*cos(6*u+1.2)+5*sin(23*u+.47)
    z+=scumble(y.T,x.T,8).T*.71
    # splits and whorls
    for i in range(2):
        g=(.32-v) if not i else (v-.81)
        q=np.hypot((u-.752)*2.85,g-.024)+dust*.002
        z-=26*bump(q-.032,.005)+17*bump(q-.058,.007)
        z-=35*bump(q,.012)
        z+=24*bump(q-.043,.005)
        for j in range(7):
            dy=g-.127+j*.042+.003*sin(16*u+j*5.4)+.0025*dust
            mark=bump(u-(.085+.833*(j%2)),.07+.03*(j%3))
            z-=42*bump(dy,.006)*mark
            z+=29*bump(dy-.008,.0041)*mark
        z-=27*bump(g-.072+.004*sin(u*27)+.003*dust,.01)*bump(u-.59,.22)
        z+=17*bump(g-.085+.004*sin(u*27)+.003*dust,.006)*bump(u-.59,.22)
    z-=14*bump(t-.73-.03*sin(17*u)+.012*dust,.033)+9*bump(t-.29,.022)
    for i,b in enumerate([.214,.31,.525,.62,.91]):
        z-=22*bump(p-(51+i*5),1.3)*bump(u-b,.174)
        z+=19*bump(p-(52.7+i*5),1.1)*bump(u-b,.164)
    z+=15*bump(v-.45,.043)
    z=mix(z,106+grain+dust*12,ramp(.465,.492,v)*ramp(.70,.64,v))
    z+=96*bump(v-.499+.008*dust,.014)+35*bump(v-.657+.003*dust,.009)
    z-=34*bump(v-.518,.012)
    z-=22*ramp(.66,.8,v)
    # inked iron shoe over the pole joint, two old studs
    a=abs(u-.5)
    z-=30*bump(a,.052)*ramp(.1,.9,t)
    r=np.maximum(a*1.9-.066,.478-t)
    z=mix(z,13+grain*.5,ramp(.018,.001,r))
    z=mix(z,75+grain+21*sin(45*u)+45*bump(a-.029,.002),ramp(.001,-.009,r))
    z+=73*bump(a-.032,.002)*ramp(.41,.59,t)
    z+=65*bump(r+.013,.005)
    for h in [.61,.89]:
        dx=1.9*(u-.5);dy=(t-h)*.30
        d=np.hypot(dx,dy)
        z=mix(z,12+67*ramp(.014,.01,d)+105*bump(dx+.006,.008)*bump(dy-.006,.006),ramp(.023,.017,d))
    # undersurface, rubbed leading edge, rubbed back
    z=mix(z,19+dust*6,ramp(.135,.11,v))
    z=mix(z,177+grain*1.16+dust*12, ramp(.107,.121,v)*ramp(.181,.149,v+.016*dust+.009*sin(92*u)))
    z+=75*bump(v-.129+.004*dust,.007)
    z=mix(z,155+grain+dust*9,ramp(.929,.962,v+.014*dust))
    z-=27*bump(u-.981,.009)+18*bump(u-.018,.01)
    z+=46*bump(abs(u-.5)-.49,.004)*ramp(-.53,.32,dust)
    return z
def paint(name,u,v,x,y):
    if name=='robe':return robe(u,v,x,y)
    if name in ['R','L']:return arm(name,u,v,x,y)
    if name=='brass':return brass(u,v,x,y)
    if name=='board':return board(u,v,x,y)
    a=(u-.5)*2*pi
    d=bristle(x,y)
    if name.startswith('shoe'):
        return 29+13*sin(a)+d*.5-13*bump(v-.23,.055)+22*bump(v-.34,.04)+25*bump(v-.55,.14)*bump(a+.7,.85)
    if name=='lip':
        return mix(231+12*sin(a*2)+d,36+18*cos(a)+d*.7,ramp(.16,.33,v))+36*bump(v-.24,.03)-28*bump(v-.97,.32)
    if name=='arc':
        return 200+37*cos(v*pi*2)+8*cos(u*pi)+bristle(y,x)+30*bump(v-.11,.094)+48*bump(v-.38,.073)-24*bump(v-.485,.052)
    if name=='floor':return 11+d*.23
    if name=='tongue':return 34+18*cos(a+.3)+143*bump(a+.67,.53)*bump(v-.59,.114)+77*bump(a-2.4,.49)*bump(v-.64,.21)+d*.65
    if name=='ferrule':
        t=v+.08*nick(x,y)+.04*sin(9*a)
        wood=52+18*cos(a+.44)+24*bump(cos(a+.63)-1,.097)+11*sin(4*a)
        return mix(147+22*cos(a+.36),wood,ramp(.18,.83,t))+d*ramp(1,.75,v)
    if name=='pole':
        theta=a
        z=52+18*cos(theta+.44)+d*ramp(0,.082,v)+24*bump(cos(theta+.63)-1,.097)+11*sin(4*theta+v)
        return mix(z,50+35*sin(theta)+14*sin(theta*6)+d,ramp(.48,.56,v))+77*bump(v-.547,.011)-32*bump(v-.565,.019)+43*bump(v-.943,.04)
    if name.startswith('end'):
        return 43+d+9*sin(43*np.hypot(u+.75,.7*v))+112*ramp(.848,.95,v)+58*bump(v-.072,.038)
    return 23+d
def create(concept):
    global design,grain
    design=concept.astype(float)
    grain=np.random.default_rng(91445).normal(0,1,(401,401))
    canvas=np.full((1024,1024),69.)
    for i,(key,(l,t,r,b)) in enumerate(areas.items()):
        # extrapolate a 5 px bleed at every edge
        y,x=np.mgrid[t-5:b+5,l-5:r+5];x=x+.5-l;y=y+.5-t
        u=sat(x/(r-l));v=sat(y/(b-t))
        z=paint(key,u,v,x,y)
        canvas[t-5:b+5,l-5:r+5]=z
    from finish import bake,build
    return bake(canvas,build()[0])
if __name__=='__main__':
    from PIL import Image
    im=Image.fromarray(create(np.asarray(Image.open('concept.png').convert('L'))))
    im.convert('RGB').save('tmp/ink.jpg',quality=97,subsampling=0)
