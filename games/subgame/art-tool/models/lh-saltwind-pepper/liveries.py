"""Saltwind / Pepper. Pigments and linework are evaluated on the assembled airframe,
including the edges of the UV charts. Distances for brush strokes are in metres."""
import numpy as np
from numpy import sin,cos,sqrt,abs,minimum as mn,maximum as mx,exp
from paint import rgb,sat,mix
def interp(x,*knots):
    return np.interp(x,*zip(*knots)).astype('f')
def soft(t):
    t=sat(t)
    return t*t*(3-2*t)
def s(t,w=.006):
    return soft(.5+t/w)
def glow(x,r):return exp(-((x/r)**2))
def line(x,r,w=.005):return s(r-abs(x),w)
def dist(x,y):return np.hypot(x,y)
def rep(x,r):return (x+r*.5)%r-r*.5
def box(x,y,a,b,r):
    x=abs(x)-a+r
    y=abs(y)-b+r
    return dist(mx(x,0),mx(y,0))+mn(mx(x,y),0)-r
def stroke(x,y,x1,y1,x2,y2):
    x=x-x1
    y=y-y1
    a,b=x2-x1,y2-y1
    t=sat((x*a+y*b)/(a*a+b*b))
    return dist(x-t*a,y-t*b)
def shade(c,f):
    return c*f[...,None]
def lift(c,f):
    return mix(c,(255,245,196),sat(f))
def ink(c,d,w=.004,power=.6):
    # recessed seam with a rolled edge on the light side
    c=shade(c,1-.115*power*glow(d,.025))
    c=lift(c,power*.53*glow(d-w-.005,.0055))
    return mix(c,(62,21,30),power*glow(d,w+.002))
def riv(c,x,y,r=.009,alpha=1):
    d=dist(x,y)
    c=shade(c,1-.26*alpha*glow(d,1.62*r))
    c=lift(c,.66*alpha*glow(d-r,.32*r)*sat(.3-1.2*y/r))
    c=mix(c,[63,29,26],.56*alpha*s(r-d,r*.56))
    return lift(c,.48*alpha*glow(dist(x+r*.26,y-r*.33),.57*r))
def socket(c,d,t):
    c=shade(c,1-.19*glow(d,.025))
    c=lift(c,.74*glow(d-.012,.006)*sat(.35-25*t))
    c=mix(c,[97,32,21],s(.007-d))
    dark=mix(rgb(32,22,32),[100,49,39],sat(.15-13*t))
    c=mix(c,dark,s(-d))
    c=lift(c,.45*glow(d+.016,.004)*sat(-t*80-.1))
    return c
rand=np.random.default_rng(1103).uniform(-1,1,(512,512)).astype('f')
def noise(x,y):
    a,b=np.floor(x).astype('i'),np.floor(y).astype('i')
    u,v=soft(x-a).astype('f'),soft(y-b).astype('f')
    def at(i,j):return rand[(b+j)&511,(a+i)&511]
    return (1-u)*((1-v)*at(0,0)+v*at(0,1))+u*((1-v)*at(1,0)+v*at(1,1))
def badge(c,a,b):
    # Airmail. Oxblood roundel, double ruled and gold leaf, wax-sealed letter.
    x=abs(a)
    y=b
    rad=dist(x,y)
    c=shade(c,1-.21*glow(rad-1,.04))
    red=mix(rgb(111,23,27),[193,44,27],sat(.5+y*.45))
    red=lift(red,.075*glow(rad-.815,.02))
    c=mix(c,red,s(1-rad,.02))
    gold=mix(rgb(247,174,84),[255,245,182],sat(.6+y*.6))
    c=mix(c,gold,line(rad-.932,.036,.014))
    c=mix(c,[243,135,58],line(rad-.862,.009,.01)*.8)
    ivory=mix(rgb(255,222,168),[255,253,218],sat(.52+b*1.2))
    # graduated feathers
    wing=10
    for i in range(3):
        e=1.26-i*.135
        y0=.227-i*.221
        u=sat((x-.4)/(e-.4))
        v=y-y0-(.24-i*.034)*u**1.45
        end=e-x-.05*sat(-v*10)
        d=mx(mx(abs(v)-(.076+.004*u)-.001*sin(3*u),.405-x),-end)
        d=mx(d,-.032+mx(0,.051-end)*.46+mx(0,-v-.044)*.56)
        wing=mn(wing,d)
    c=mix(c,[89,14,23],s(.035-wing,.015))
    c=mix(c,ivory,s(-wing,.012))
    c=mix(c,[235,142,77],s(-wing,.012)*glow(x-.56,.11)*.75)
    env=box(x,y,.586,.387,.06)
    c=mix(c,[96,19,26],s(-env,.012))
    c=mix(c,ivory,s(-.056-env,.017))
    seam=stroke(x,y,0,-.073,.534,.327)
    d=stroke(x,y,.194,.052,.542,-.332)
    c=mix(c,[182,51,32],line(d,.019,.016)*s(-.032-env,.014))
    c=shade(c,1-.21*glow(seam,.055)*s(-y+.75*x-.07,.015))
    c=mix(c,[128,24,29],s(.027-seam,.011)*s(-env,.015))
    wax=dist(x,y+.072)
    c=mix(c,[157,17,24],s(.096-wax,.013))
    c=mix(c,[248,50,37],s(.068-wax,.02))
    c=lift(c,.94*glow(dist(a+.024,y+.044),.028))
    return c
def glass(c,x,y,z,h,nx,ny,nz):
    # h measures meridian distance from the canopy centreline
    Y=y-.122
    f=abs(Y/1.229)
    q=h/.355
    d=(z-.366-.076*f**2-.064*f**4-.025*f**6)*1.12
    d=mn(d,.738-abs(x)*.22)
    # Sill has an outer pin-line, a narrow bright side and dark rubber seal
    c=shade(c,1-.19*glow(d+.065,.033))
    c=ink(c,d+.074,.005,.84)
    c=lift(c,.67*glow(d+.051,.007)*(.68-.28*ny))
    c=lift(c,.24*glow(d+.037,.022))
    c=mix(c,[109,26,29],s(d+.023))
    c=mix(c,[35,27,40],s(d+.012))
    c=mix(c,[37,52,67],s(d-.004))
    c=lift(c,.46*glow(d-.012,.004))
    # Compounded sky gradients. The horizon bows up towards both ends.
    A=(x+.14*nx)
    t=1-q+.232*abs(Y)**2
    tint=sin(y*4+nx)*.07+.02*noise(y*7,x*21)
    sky=mix(rgb(22,56,102),[87,173,218],sat(.92-.93*t+tint))
    sky=mix(sky,[106,197,239],.54*glow(t-.44,.24))
    sky=mix(sky,[100,187,231],.82*glow(t-.96,.184))
    sky=mix(sky,[20,53,82],.75*soft((.238-t)*8))
    skyline=.151+.041*sin(y*6+nx*.32)+.032*sin(y*13)+.009*noise(y*30,x*12)
    sky=mix(sky,[33,68,101],s(skyline-t,.014)*.64)
    sky=lift(sky,.2*glow(t-skyline+.036,.018))
    # Painted cumulus clusters. Use wrap-around arcs for the two windscreens.
    a=y+.32*ny+.035*nx
    b=t+.058*sin(a*4)-.013*noise(a*18,t*19)
    hcloud=10
    for center,height,width in [(-1.31,.53,.26),(-.58,.405,.29),(-.18,.315,.14),(.83,.404,.34),(1.42,.5,.224)]:
        u=(a-center)/width
        v=(b-height)/width
        e=mn(mn(dist(u,v+.265)-.55,dist(u+.523,v+.407)-.414),dist(u-.49,v+.44)-.385)
        e=mn(e,dist(u-.815,v+.536)-.25)
        e=mn(e,dist(u+.878,v+.58)-.255)
        e=mx(e,-v-.53-.22*cos(u*1.1))
        hcloud=mn(hcloud,e*width)
    # reflected cloud banks in the nose and rear canopy
    side=abs(A)
    X=A+.072*ny
    wind=mn(mn(dist(X-.097,z-.581)-.119,dist(X-.238,z-.597)-.073),dist(X+.013,z-.554)-.106)
    wind=mn(wind,mn(dist(X+.15,z-.536)-.051,dist(X+.249,z-.532)-.091))
    sky=mix(sky,[196,241,253],glow(z-.573,.033)*soft((abs(Y)-.78)/.19)*.55)
    hcloud=mn(hcloud,wind+soft((1-abs(Y))/.18)*.16)
    cloud=mix(rgb(105,161,196),[249,253,237],sat(.10+(b-.224)*3.36+noise(a*9,t*12)*.22))
    haze=soft((abs(Y)-.81)*5)
    cloud=mix(cloud,mix(rgb(115,180,211),[255,249,216],sat((z-.536)*7.4)),haze)
    sky=mix(sky,cloud,.89*s(-hcloud,.022)*s(b-.192,.19))
    sky=lift(sky,.31*glow(hcloud+.017,.018)*s(b-.35,.18))
    sky=mix(sky,[198,238,255],.29*glow(b-.24,.037))
    # Streaks of reflected skylight
    wisp=abs(x)-.197-.071*sin(Y*2.96)-.085*Y*Y
    sky=mix(sky,[191,236,255],glow(wisp,.074)*.51)
    sky=mix(sky,[226,250,255],glow(wisp-.016,.013)*.6*glow(y+.36,.98))
    sky=mix(sky,[231,252,250],glow(wisp+.027,.005)*.53*glow(y+.48,.6))
    sky=mix(sky,[242,255,255],.53*glow(z-.825-.12*cos(y*3.9),.012)*glow(y+.26,.5))
    shine=dist((y+.73-.40*x)/.262,(x-.141-.129*(y+.73))/.049)
    sky=lift(sky,glow(shine,1.34)*.61)
    sky=mix(sky,[255,255,243],s(.75-shine,.49))
    sky=lift(sky,glow(dist((y+.48)/.108,(x-.242)/.019),1))
    flare=x-.192*ny+.37*(z-.67)+.03
    sky=mix(sky,[222,251,255],haze*(.37*glow(flare,.081)+.42*glow(flare-.017,.014)))
    sky=mix(sky,[255,253,240],haze*.68*glow(dist(flare/.036,(z-.69)/.142),1))
    sky=mix(sky,[207,251,255],.51*glow(x-.183-.11*(y-.7),.022)*glow(y-.76,.28))
    sky=shade(sky,1-.545*glow(d-.023,.059)-.19*glow(d-.024,.013))
    sky=mix(sky,[167,223,249],glow(d-.051,.006)*.55)
    c=mix(c,sky,s(d-.021))
    # Painted standing bow across cabin
    w=.055+.012*s(d+.029,.023)*glow(d,.123)
    rail=box(y-.286,d-.492,w,.56,.039)
    c=shade(c,1-.42*glow(rail-.002,.041)*s(d+.092,.045))
    c=mix(c,[83,21,30],s(.009-rail))
    red=mix(rgb(175,32,22),[255,67,36],sat(.34+nz*.74))
    red=lift(red,.52*glow(y-.267,.008)+.29*glow(d-.45,.04))
    c=mix(c,red,s(-rail))
    c=lift(c,.63*glow(rail+.01,.006)*sat(.5-8*(y-.286)))
    c=riv(c,y-.286,d+.026,.013)
    return c
def brush(k,u,v,pos,norm,occ):
    x,y,z=pos.T
    nx,ny,nz=norm.T
    X=abs(x)
    planes=k in ('wing','under','stab')
    if planes:
        a,b=x,y+z*.4
    else:
        a,b=y-.31*x,z+x*.52
    dry=noise(a*4,b*10)*.48+.3*noise(a*10,b*49)+.20*noise(a*26,b*117)
    fleck=noise(a*96+b*8,b*153)
    rough=noise(a*7,b*86)
    # Sky, sun and warm reflection off the sea
    back=sat(-.49*ny+.77*nz+nx*.19+.17)
    sun=sat(.38+nz*.605-.236*ny+.095*nx+dry*.026)
    refl=glow(nz+.95,.22)
    red=mix(rgb(133,25,27),[238,49,28],soft(sun))
    red=mix(red,[255,83,47],back**3*.90)
    red=mix(red,[188,52,37],.51*refl)
    red=lift(red,.088*glow(nz+.68,.085))
    cream=mix(rgb(171,119,90),[255,233,189],sat(.23+.93*sun))
    cream=mix(cream,[255,248,220],sun**2*.85)
    cream=mix(cream,[227,203,175],.51*refl)
    gold=mix(rgb(151,63,20),[255,175,45],sat(.04+sun))
    gold=lift(gold,.52*glow(nz-.81,.15))
    c=red
    suppress=1
    spec=glow(nz-.688-.021*dry,.14)*.17
    spec+=glow(nz-.69-.023*dry,.034)*(.37+.18*dry)
    spec*=sat(.65-ny*.24+.32*nx)
    # Little hot, broken strokes; no view-dependent specular
    if k=='body':
        h=abs(v-266)/interp(y,(-3.125,63),(-2.835,125),(-2.807,138),(-2.736,161),(-2.33,192),(-1.16,231),(-.61,254),(-.24,258),(.53,255),(1.23,203),(1.41,186),(2.05,114),(2.37,99),(3.30,63),(3.54,37))
        # cream spear, rolled at the nose and pulled up at the tail
        mid=.059+.055*y+.007*y*y+.044*glow(y+.43,1.379)
        mid-=.042*glow(y+2.52,.63)
        w=.077+.046*glow(y+.745,1.85)
        w*=soft((2.597-y)/2.497)**.54
        ty=z-mid-w
        by=z-mid+w
        c=mix(c,cream,s(-ty)*s(by))
        c=mix(c,gold,line(ty-.009,.010)*s(w-.01))
        c=lift(c,glow(ty+.007,.003)*.54*s(w-.01))
        c=shade(c,1-.18*glow(by+.006,.006))
        # deck highlight, rubbed amber on the shoulder
        spec+=.34*glow(h-.245-dry*.004,.012)*glow(y+1.67,.96)
        spec+=.23*glow(h-.254,.074)*glow(y+1.67,.88)
        spec+=.19*glow(h-.188,.012)*glow(y-1.91,.53)
        c=lift(c,spec)
        c=lift(c,.58*glow(h-.239,.004)*glow(y+2.14,.182))
        # barrel and service panel seams
        for l in [-2.581,-1.593,1.62,2.356,3.372]:
            d=y-l
            mask=1 if l!=3.372 else s(.19-z,.12)
            c=ink(c,d,.0035,mask*.56)
            c=riv(c,d-.032,rep(h*1.7-.061,.193),.010,mask*.88)
        c=ink(c,y+1.466,.003,.45)
        c=riv(c,y+1.5,z-.179,.014)
        c=riv(c,y+1.5,z+.195,.014)
        c=ink(c,h-.82,.002,.30)
        # Smile under the spinner
        t=(y+2.774)*.88-(z+.38)*.22
        d=box(x,t,.201,.049,.043)
        c=socket(c,mx(d,z+.272),t)
        # cheek grilles
        D=((y+2.751)*1.08+(X-.363)*.91)
        for off in [-.092,-.034,.024,.082]:
            t=z+.064
            d=box(D-off+.265*t,t,.017,.054,.016)
            c=lift(c,glow(d-.004,.005)*.83)
            c=mix(c,[67,31,38],s(-d))
        # exhaust recessed into each cowl cheek
        t=z+.271+.025*(y+1.92)
        d=box(y+2.011-.22*t,t,.286,.052,.046)
        c=socket(c,d,t)
        c=mix(c,[147,92,57],.76*glow(t+.021,.006)*s(-d-.025))
        # main access door and latch aft of cockpit
        d=box(y-1.154,z-.042-.08*(y-1.2),.352,.24,.054)
        c=ink(c,d,.004,.72)
        for j in [-1,1]:
            c=riv(c,abs(y-1.154)-.306,z-.042-.08*(y-1.2)-j*.189,.011)
        c=socket(c,box(y-1.157,z-.225,.101,.018,.015),z-.225)
        c=lift(c,.86*line(z-.224,.005)*line(y-1.157,.082))
        # fuel cap on upper decking
        r=dist(x,y+1.898)
        c=mix(c,[99,27,19],s(.083-r))
        c=mix(c,cream,s(.071-r))
        c=mix(c,red,s(.054-r))
        c=lift(c,line(x,.035)*line(y+1.898,.007))
        # spinner and dark recessed prop mounting collar
        c=ink(c,u*.006-.649,.003,.74*s(abs(z+.055)-.124,.062))
        c=shade(c,1-.35*glow(u-86,8))
        c=mix(c,[59,25,29],s(92-u,.88))
        c=mix(c,gold,s(86-u,.93))
        sc=lift(cream,.34*glow(nz-.654,.07)+.84*glow(dist(nx-.311,nz-.622),.192))
        sc=mix(sc,[255,255,247],glow(dist((x-.115)/.06,(z-.007+.34*(y+3))/.044),1))
        sc=lift(sc,.82*glow(h-.245,.012)*glow(u-39,21))
        sc=ink(sc,(u-76)*.007,.002,.5)
        c=mix(c,sc,s(82-u,.84))
        # canopy base shaded down side / frame
        c=glass(c,x,y,z,h,nx,ny,nz)
        # do not put scuffs on the glass or on the smooth spinner
        suppress=(1-soft((z-.34)*13)*s(1.33-abs(y-.12),.25))*s(y+2.82,.12)
    elif planes:
        main=k!='stab'
        if main:
            front=interp(X,(.45,-.97),(.624,-.895),(.745,-.853),(.922,-.818),(1.119,-.785),(1.55,-.718),(2.55,-.59),(3.06,-.52),(3.52,-.447),(3.795,-.389),(3.987,-.317),(4.118,-.239),(4.173,-.181),(4.2,-.16))
            back=interp(X,(.45,.68),(.624,.609),(.745,.581),(1.119,.558),(1.55,.543),(2.55,.514),(3.06,.492),(3.52,.456),(3.795,.425),(3.987,.361),(4.118,.245),(4.173,.085),(4.2,-.04))
        else:
            front=interp(X,(.12,2.54),(.24,2.57),(.39,2.627),(.947,2.769),(1.193,2.845),(1.34,2.918),(1.422,2.997),(1.449,3.075),(1.46,3.17))
            back=interp(X,(.24,3.49),(.39,3.474),(.947,3.461),(1.193,3.443),(1.34,3.405),(1.422,3.342),(1.449,3.264),(1.46,3.17))
        chord=mx(back-front,.08)
        q=(y-front)/chord
        t=X-(3.164 if main else 1.065)
        if not main:t*=1.55
        c=mix(c,cream,s(t))
        c=mix(c,gold,line(t+.033,.033))
        c=lift(c,.75*glow(t+.004,.008))
        c=mix(c,cream,line(t+.133,.029))
        # broad lacquer glints, fine dry line on leading edges
        if main:
            light=.5+.25*sin(x*3)+.15*dry+.22*glow(X-1.32,.49)
        else:light=.64+.12*dry
        if k!='under':
            ed=(q-.081-.006*dry-.01*sin(x*3.3))*chord
            spec+=s(nz-.17,.4)*(.24*glow(ed,.107)+light*glow(ed,.013)+.31*glow(ed+.031,.004))
            spec+=.18*glow(q-.38,.24)*(.76+.3*sin(x*4))*s(nz-.15)
        c=lift(c,spec)
        # spar, rounded flaps, trim tabs
        c=ink(c,y-front-.173*chord,.0028,.43)
        rub=soft((noise(x*29,y*54)+.31*noise(x*69,y*113)-.67)*3.5)
        c=lift(c,.35*rub*glow(q-.025,.025))
        c=lift(c,.57*rub*glow(t+.058,.014)*s(nz-.33))
        c=riv(c,rep(x,.127),y-front-.16*chord,.0066,.66)
        if main:
            d=box(X-2.323,y-(.511-.038*(X-2.32)),1.591,.30,.051)
            c=ink(c,d,.008,.89)
            for l in [.68,1.30,2.788,3.865]:
                g=s(-d+.007) if l==2.788 else .65 if l==.68 else s(d,.016)
                c=ink(c,X-l,.0035,.64*g)
                c=riv(c,X-l+.024,rep(y,.14),.007,g*.68)
            c=ink(c,X-2.22,.006,s(-d+.018)*.81)
            for a0 in [.919,2.01,2.437,3.64]:
                D=box(X-a0,y-(.211-.038*(X-2.32)),.053,.024,.008)
                c=ink(c,D,.0037,.56)
            c=ink(c,X-.644,.005,.63)
            c=shade(c,1-.43*glow(X-.524,.091))
            # socket at wingtip
            c=ink(c,(X-4.161)+.215*(y+.095)**2,.005,.72)
            c=mix(c,gold,s(X-4.173,.006))
            c=shade(c,1-.46*s(X-4.189,.008))
            if k=='wing':
                c=badge(c,(x-np.sign(x)*2.038)/.416,(-y-.093)/.416)
        else:
            d=box(X-.812,y-3.423,.532,.216,.045)
            c=ink(c,d,.006,.89)
            c=ink(c,X-.301,.003,.55*s(d))
            c=shade(c,1-.32*glow(X-.174,.077))
        f=(u%512)-6 if main else (u-6)%165
        c=mix(lift(red,spec*s(f-7,13)),c,soft(f/(24 if main else 13)))
    elif k=='fin':
        edge=z-1.056+.022*(y-3.25)
        c=mix(c,cream,s(edge))
        c=mix(c,gold,line(edge+.019,.017))
        c=lift(c,spec+.16*glow(z-1.3,.043))
        c=lift(c,.33*glow(y-2.43-(z-.404)*.76,.019))
        d=mx(.496-z,y-3.431-.138*(z-.51))
        c=ink(c,d,.005,.81)
        c=ink(c,z-.51,.003,.46*s(-d))
        c=riv(c,y-3.39-.138*(z-.51),rep(z,.121),.007)
        c=badge(c,(y-3.184)/.244,(z-.766)/.244)
        c=shade(c,1-.22*glow(z-.443,.089))
        c=mix(lift(red,spec),c,soft((z-.417)/.085))
    elif k=='light':
        bulb=mix(rgb(7,224,135),[254,41,18],x>0)
        c=mix(bulb,[255,255,222],.27+.69*glow(dist(ny+.23,nz-.26),.48))
    else:
        c=lift(c,spec)
        if k=='gear':
            c=ink(c,z+.667,.006,.73)
            c=mix(c,gold,line(z+.647,.011))
            c=shade(c,1-.31*glow(z+.388,.12))
            c=mix(lift(red,spec),c,soft((1017-v)/9))
        else:
            main=X>.6
            D=y+np.where(main,.35,1.85).astype('f')
            H=z+np.where(main,1.02,1).astype('f')
            d=H-.036-.22*D
            c=mix(c,cream,line(d,.037)*s(D-.02))
            c=ink(c,H-.161,.004,.6)
            r=dist(D,H)
            c=shade(c,1-.49*glow(r-.07,.023))
            c=mix(c,[77,33,32],s(.086-r))
            c=mix(c,cream,s(.068-r))
            c=mix(c,[61,58,61],s(.046-r))
            c=lift(c,.77*glow(dist(D+.006,H-.006),.021))
            c=mix(c,mix([31,23,35],[92,42,39],sat(H+.24)),s(.125-abs(X-1.145*main),.026)*s(.208-H,.069))
            c=lift(c,.54*glow(D+.139,.043)*glow(H-.174,.033))
    # contact occlusion and fine brush grain
    c=shade(c,1-.90*occ)
    wear=.59*soft((fleck+.54*rough+.64*dry-1.042)*4)
    wear*=.2+.8*glow(nz-.621,.28)
    c=lift(c,wear*suppress)
    return np.clip(c+(dry*10.2+rough*1.4+fleck*1.28)[...,None],0,255)
