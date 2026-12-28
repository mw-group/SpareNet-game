# sRGB polychrome surface painting. All the light below becomes pigment.
import numpy as np, mathutils as mu
from math import pi
from numpy import sin,cos,exp,sqrt,maximum as mx, minimum as mn,abs,arctan2 as atan
def sat(t):return np.clip(t,0,1)
def S(x,w=1.):
    t=sat(.5+.5*x/w)
    return t*t*(3-2*t)
def G(x):return exp(-x*x)
def grain(x):return (sin(12.6*x+sin(21*x))*0.45+sin(x*3.4+.7*cos(x*4.5))*.55)
def rgb(col):
    if isinstance(col,str):return np.array(list(bytes.fromhex(col)),float)
    return np.array(col)
def b(t):return np.asarray(t)[...,None]
def mix(a,c,t):return rgb(a)*(1-b(t))+rgb(c)*b(t)
def ink(col,t=1):
    global paint
    paint=mix(paint,col,sat(t))
def glow(col,t=1):
    global paint
    paint=paint+rgb(col)*b(t)
def ellipse(x,y,rx,ry,w=1.15):return S((1-np.hypot(x/rx,y/ry))*min(rx,ry),w)
def line(x,y,w,soft=1.2):return S(w-abs(x-y),soft)
def grad(a,c,d,t):
    return mix(mix(a,c,sat(t+1)),d,sat(t))
def skin():
    ink(grad('cd7050','ffbd8c','ffe1b2',light*.94+.08))
    glow((9,12,6),G((z-1200)/140))
def face():
    xx=abs(x)
    skin()
    ink('ffbd91',.48*G((z-1152)/100)*G(x/110))
    # reflected colour, apricot blush, stippled edge
    glow((9,10,4),G((z-1012)/39)*G(x/136))
    ink('d75f47',G((xx-203)/80)*G((z-1102)/71)*.31)
    dx=(xx-193)*1.2;dy=z-1095
    ink('ff805f',ellipse(dx,dy,63,52,5)*.74)
    ink('ff6654',ellipse(dx-3,dy-3,58,47,3)*.28)
    glow((14,21,13),G((dy-22)/16)*G((dx+4)/55))
    ink('ffcc95',ellipse(dx+18,dy-25,6,4)+.65*ellipse(dx-2,dy-27,3,3))
    for i in range(4):
        glow((14,15,5),line(dx-dy*.35,-27+i*16,1.5,2)*G((dy+6)/10))
    # bridge and freckles
    ink('ed734a',G((z-1152)/40)*G(x/104)*.22)
    for px,pz,r in [(47,1172,3.5),(64,1160,3),(55,1139,4.5),(80,1130,3.5),(92,1114,2.5),(122,1105,4),(149,1116,3),(170,1101,3.5),(161,1128,2.7),(34,1180,2.5),(207,1134,3)]:
        ink('bf553d',ellipse(xx-px,z-pz-4*sin(x/17),r,r*.94)*.62)
    # smiling mouth
    px=x-1;py=z-1064
    q=px/62
    top=10*q*q+4
    bot=46*q*q-32
    ink('db7357',.35*G((py-bot)/10)*G(q/.99))
    ink('fff0cc',.60*G((py-bot+7)/6)*G(q/.71))
    ink('9e3431',S(mn(top-py,py-bot),1.6))
    ink('e86153',S(mn(mn(top-2-py,py-bot-3),-11-((px-3)/11)**2-py),1.9))
    ink('ff9a76',S(mn(mn(top-3-py,py-bot-5),-17-((px-3)/10)**2-py),2.2)*.6)
    ink('682229',line(py,top,3.8-q*q,1.6)*S(64-abs(px),2))
    ink('90332a',ellipse(abs(px)-61,py-12,5.6,5))
    glow((17,27,22),G((abs(px)-62)/7)*G((py-22)/5))
    # arching chestnut brows
    h=(xx-124)/43
    arc=1274-10*h*h-7*h
    r=9-3*h-3*h*h-7*S(-h-.92,.11)
    ink('c56d48',line(z,arc-5,r+.8,5)*S(1-abs(h),.14)*.5)
    ink('512326',line(z,arc,r,1.4)*S(1-abs(h),.13))
    ink('8c4428',line(z,arc+1,r-3,1.6)*S(.96-abs(h),.12))
    # eyes. separated lash, sclera, glass iris, reflected sky and glints
    dx=(xx-132)*1.07;dy=z-1187
    ink('d0764e',ellipse(dx,dy-5,66,74,16)*.62)
    ink('fff2d7',ellipse(dx,dy,58,64))
    ink('ffcda5',ellipse(dx,dy,57,64)*S(dy-30,27)*.5)
    qx=dx+6-.03*dy;qy=dy+2
    iris=np.hypot(qx/40,qy/62)
    ink('271731',S(1-iris,.028))
    ink(grad('19152b','39294b','776299',-qy/50),S(.91-iris,.033))
    glow((15,12,13),G((iris-.73)/.13)*G((qy+39)/27)*(.7+.3*sin(atan(qx,qy)*17)))
    ink('211629',ellipse(qx,qy-7,23,44))
    ink('171322',ellipse(qx,qy-7,20,30))
    ink('5f5581',ellipse(qx+1,qy-29,31,19)*.4)
    # lash rising to an outside flick
    lid=62*sqrt(mx(0,1-(dx/59)**2))
    lash=line(dy,lid,4+3*S(dx+14,35),1.6)*S(57-abs(dx),2)*S(dy,3)
    lash=mx(lash,line(np.hypot(dx/59,dy/62),1,.097,.023)*S(dy-1,4)*S(dx,20))
    lash=mx(lash,line(np.hypot(dx/59,dy/62),1,.057,.024)*S(dy-5,5))
    flick=ellipse(dx-65,dy-9-.40*(dx-64)-.021*(dx-65)**2,16,6.8,1.6)
    ink('321b25',mx(lash,flick))
    ink('211520',line(dy,lid-1,3.8,1.4)*S(51-abs(dx),3))
    ink('fff8de',ellipse(qx+12*np.sign(x),qy-27,10,12))
    ink('ffedbf',ellipse(qx-14*np.sign(x),qy+31,4.3,5.6)*.92)
    ink('fcda9f',ellipse(qx+6*np.sign(x),qy+48,4,2.4)*.74)
def hair():
    global paint
    face()
    k=abs(u)
    deep=paint.copy()
    # reflected warmth and grouped locks turn under
    t=(k-10.65)/3.65
    t=t+.24*sin((v-7)*.35)+.16*sin(v*.73+t*2.2)
    t=mix(t[:,None],((k-10.65)/3.65)[:,None],S(k-18,2))[:,0]
    rib=cos(2*pi*t)
    strand=t*40+sin(t*6)*1.6+.9*cos(v*.71)
    sheen=.72*G((v-7-.61*sin(5*t))/1.65)+.29*G((v-2)/.55)
    hue=.52*light+.32*rib+.37*sheen-.42*G((v-15)/2)-.13-.28*G((v-2)/1.55)
    ink(grad('361924','713525','bb6338',hue))
    ink('3b1920',G((rib+1)/.18)*.59)
    glow((38,26,13),G((rib-.87)/.7)*sheen)
    # calligraphic strokes of varying width and length
    glow((25,19,12),grain(strand*.61)*(.15+.85*sheen))
    glow((25,17,10),G((sin(t*8*pi+v*.13)-.75)/.16)*sheen)
    glow((43,34,17),G((v-7-.61*sin(5*t))/.44)*G((sin(37*t+.66*v)-.85)/.33))
    # sweeping front curls
    back=paint.copy()
    d=v-10
    sweep=d+.05*(k-3)**2+.07*cos(k*1.5+.3*d)
    q=(v-10)*(1+.055*(k-3)**2)+.14*(k-3)**2
    shade=G((q-2.80)/1.33)
    hue=.48*light-.62*G(d/.92)-.78*G(k/.54)+.38*shade-.45*G((v-16)/.88)-.19
    ink(grad('341622','723325','bc6237',hue))
    glow((18,13,9),sin(12*sweep)*.53+sin(sweep*4)*.52+sin(sweep*22+1.6)*.34)
    glow((39,27,14),G((q-2.85)/.37)*(.62+.38*grain(sweep*5)))
    glow((35,28,15),G((k-3.4-.26*d)/.72)*G((d-3.7)/1.62)*(.7+.3*sin(sweep*9)))
    ink(back,S(k-6.92-.25*sin(d*1.3),.42))
    edge=mx(k-6.66-.32*sin((v-3)*.97),d+.06)
    # Shadow and fine strands at the temple
    ink('451921',G((k-7.18)/.62)*S(11-v,2)*.72)
    glow((29,19,7),G((k-6.94-.20*sin((v-3)*.9))/.075)*G((v-8)/2))
    ink('371728',G((k-8.3)/1.4)*G((v-5.7)/2.1)*.85)
    edge=mn(edge,v-.21-.26*S(10-k,.5))
    deep=mix(deep,'a33c23',.31*G((edge+.12)/.43))
    ink(deep,1-S(edge,.070))
    # tapered strokes along the sweep of the fringe
    curl=q+.12*sin(k*2.7)
    glow((44,29,13),G((curl-2.66)/.085)*G((k-2.94)/1.54)*S(d,1))
    glow((39,26,11),G((curl-3.04)/.13)*G((k-2.43)/1.07)*S(d,1))
    glow((47,34,20),G((curl-2.24)/.085)*G((k-4.5)/.49)*S(d,1))
    glow((18,12,6),G((d-1.61)/.105)*S(k-.42,.25)*S(5.85-k,.62))
    curl=mx(abs(k-10),abs(v-3))
    ink('3b151f',G((v-3.8)/.27)*G((k-10)/1.01)*.72)
    glow((54,30,15),G((v-3.23)/.16)*G((k-10)/.7))
    glow((24,12,6),G((curl-.54)/.098)*S(3.5-v,.14)*S(3.18-v,.2))
    # curl at lower temple
    fly=mn(1.02-abs(k-8.48+.87*sin(v*.74+.3)),v-1.34)
    fly=mn(fly,5.17-v)
    glow((28,15,6),G((fly-.24)/.24)*S(v-2,.71)*S(3.75-v,.54)*S(k-7,.23))
    ink('37141b',G((fly-.02)/.14)*.38*S(3.7-v,.28)*S(k-6.8,.23))
def decoration(dx,dy,scale,leaf=True):
    # embroidered marguerite, golden stitches
    dx=dx/scale;dy=dy/scale
    if leaf:
        for h in [-1,1]:
            l=dx*h
            ink('975128',line(dy,1+.001*l*l,2.4,1.8)*S(117-l,2)*S(l,3))
            for i,a in enumerate([.62,-.58]):
                p=l-60;q=dy-(16 if i==0 else -9)
                X=p*cos(a)+q*sin(a);Y=q*cos(a)-p*sin(a)
                leafmask=S(1-abs(X/22)**1.42-abs(Y/9.5)**1.6,.16)
                ink('895329',leafmask)
                ink(mix('667537','adb83b',S(Y,2)),leafmask*.9)
            ink('995328',ellipse(l-100,dy-11,9,10,1.7))
            ink('ed6036',ellipse(l-100,dy-13,9,9,1.7))
            ink('fff7c4',ellipse(l-98,dy-16,3,3,1))
    for i in range(8):
        a=i*pi/4+.06
        X=dx*cos(a)+dy*sin(a);Y=dy*cos(a)-dx*sin(a)
        ink('b45924',ellipse(X-22,Y+1,17,10,2)*.87)
        ink('ffefba',ellipse(X-22,Y,15,9,1.4))
        ink('fffce4',ellipse(X-26,Y-1,9,5,1.7))
        ink('f2bf6a',ellipse(X-19,Y+1,7,1.5,1)*.76)
    ink('ab471d',ellipse(dx,dy,15,15))
    ink('ff9820',ellipse(dx,dy-1,13,13))
    ink('ffe548',ellipse(dx+1,dy-4,10,8))
    ink('ffffc2',ellipse(dx+4,dy-6,4,3))
def ribbon():
    ink(grad('7b1924','d7392b','ff7441',light*.86))
    glow((9,7,2),grain(.35*z+.018*x))
def straw():
    # concentric golden braid. V measured over rounded crown
    h=np.interp(v,[0,1,2,3,4,5,6,7,8,9,10,11,12,13],[0,4,4.24,4.74,5,7,9,9.3,11,12.25,13.8,15.6,17.6,20.4])
    # using real radius at centre of hat avoids pole artifacts
    h=np.where(v>11,20.4-np.hypot(x,y-20)/38.7,h)
    h+=.027*sin(44*pi*u+v*2)+.016*cos(18*pi*u-v)
    r=h%1
    count=np.rint(np.interp(np.floor(h),[0,4,5,8,11,13,15,17,20],[72,106,105,77,69,61,46,29,4]))
    plait=2*pi*(u*count+.79*abs(r-.50)+.24*np.floor(h))
    ridge=sin(pi*r)**.68
    sh=.70*light-.27+.42*ridge-.58*G(r/.116)+.18*G((r-.78)/.105)
    sh+=.09*sin(plait)+.046*cos(2*plait+.7)
    sh-=.42*G((v-6.05)/.59)+.39*G((v-8.1)/.44)
    ink(grad('a55325','eea644','fff299',sh))
    glow((26,24,23),G((r-.67)/.23)*S(cos(plait+.86),.5))
    glow((12,10,7),grain(83*h+sin(u*290)))
    brim=paint.copy()
    ribbon()
    glow((25,14,8),G((v-7.74)/.19)+.75*G((v-7.09)/.045))
    ink('962024',line(v,7.92,.037,.025)*.7+G((v-7.03)/.10)*.64)
    ink(brim,1-S(mn(v-6.92,8.10-v),.033))
    # paired laid ribbon ends cross the rear brim
    shadow=paint.copy()
    X=abs(x);Y=y-371
    l=X*.53+Y*.85
    w=X*.85-Y*.53-58
    tail=mn(41+.042*l-abs(w),97-l+.19*w)
    ink('81351c',S(tail+10,11)*.58)
    ink(grad('942119','dd3f27','ff7350',.36+.28*cos(w*.12)+.12*grain(.34*w+.017*l)),S(tail,2))
    ink('ffc073',line(tail,7,1.7,1.7)*.72)
    ink(shadow,1-S(mn(y-311,mn(v-3.47,6.8-v)*50),4))
def blouse():
    # fluted hem, inset yoke, piped white collar
    p=(u-.5)*2*pi
    gather=cos(8*p+.45*sin(3*p)+.17*v+.06*cos(v*4))
    cloth=.89*light+.33*gather*S(6.3-v,2)+.10*sin(16*p+.8*v)*G((v-5)/1.9)
    ink(grad('c96014','ffac15','ffe657',cloth))
    glow((14,9,6),G((gather-.87)/.16)*G((v-4)/1.9))
    glow((6,6,3),grain(48*p+v))
    # gathered seam
    q=z-681-13*(1-cos(p))
    ink('ac4511',line(q,0,1.85,2)*.53)
    ink('fff887',line(q,5,2.2,1.9)*.68)
    ink('e17518',G(q/35)*S(-q,5)*(.5+.5*sin(32*p)))
    border=v+.026*cos(8*p+.6)
    ink('a7450c',line(border,3.11,.055,.04)*.66)
    ink('fff392',line(border,3.26,.05,.07)*.79)
    ink('fff4a4',line(border,2.86,.043,.05)*S(sin(90*p),.3))
    ink('9d390e',S(1.5-v,.65)*.56)
    glow((23,24,15),G((v-2.2)/.31))
    # petal collar
    s=abs(sin(p))
    cut=812+207*(s-.45)**2-10*cos(p)
    ink('b85312',G((z-cut+3)/9)*.72)
    ink(grad('df9656','ffe0a6','fffae1',light+.34),S(z-cut,1.8))
    ink('dea266',line(z,cut+8,1.7,1.6)*.66)
    ink('ffffea',line(z,cut+12,2,1.6)*.63)
    ink('c87a4a',line(z,883,3.2,2))
    ink(grad('b85034','f6976c','ffbf8b',light),S(z-886,1.6))
    # embroidered chest, additional small flower high on back
    mask=paint.copy()
    decoration(x*1.06,z-747,.99)
    ink(mask,S(y,5))
    mask=paint.copy()
    decoration(x,z-746,.77,False)
    ink(mask,S(-y,5))
def sleeve():
    angle=(u-4/14)*pi*2
    q=angle+pi
    crease=sin(angle*6+.91*v+.6*sin(angle*2))
    ink(grad('c86513','ffb417','ffe960',light*.86+.12*G((v-5)/1.6)*crease))
    glow((5,5,1),grain(55*angle+v))
    ink('ab4010',G((v-6.1)/.44)*.51)
    ink('ffec84',line(v,6.81,.085,.10)*.76)
    ink('ac4a0a',line(v,7.24,.058,.074)*.75)
    ink('fff09b',line(v,7.48,.069,.07)*S(sin(q*40),.23))
    ink('ab4410',G((v-8.79)/.41)*.8)
    X=(u-.848)*575;Y=(3.94-v)*53
    ink('938125',line(X,0,2,1.6)*S(36-abs(Y+32),2))
    for h in [-1,1]:
        ink('80822f',ellipse(X*h-14,Y+52-(X*h-14)*.53,16,8,1.5))
        ink('e1c744',ellipse(X*h-13,Y+52-(X*h-14)*.53,11,2,1.5))
    decoration(X,Y,.91,False)
def legs():
    Y=v
    denim=grad('1b2341','265687','599dd0',light*.89-.16*G((v-.9)/1.5))
    ink(denim)
    glow((6,7,6),grain((z+x*.7)*.6))
    glow((18,19,25),G((v-4.8+.68*cos(4*pi*u))/ .28)*S(v-3.6,1))
    ink('162238',G((v-5.35+.41*cos(4*pi*u))/.25)*.25)
    # fly and curved patch pockets
    xx=abs(x)
    pocket=381+abs(xx-117)*.38
    p=mn(65-abs(xx-117),mn(z-pocket,459-z))
    ink('182847',line(p,0,3,2)*S(y,20)*.68)
    ink('ffa954',line(p,7,1.8,2)*S(sin(xx*.5+z*.55),.42)*S(y,20)*.85)
    ink('101d37',line(xx,0,3,2)*S(z-320,10)*.7)
    ink('ffbb63',line(xx,9,1.6,2)*S(z-345,10)*S(cos(z*.5),.5)*.7)
    # cuff
    ink('13203c',G((v-6.02)/.44)*.58)
    ink(grad('4f5c76','7799b2','c3d1cd',light),S(v-6.6,.12))
    ink('fff4bd',line(v,7.19,.071,.08)*.82)
    ink('424966',line(v,7.85,.06,.09)*.72)
    ink('fff5bd',line(v,7.64,.062,.083)*S(sin(34*2*pi*u),.35))
    ink('485268',line(u,.5,.008,.006)*.65)
    ink('44273b',G((v-9)/.58)*.74)
    ink(grad('ae583e','f39c67','ffcd90',light),S(v-9.34,.15))
    # shoes, scalloped vamp, two pale stitch bars, reflected light, rubber toe line
    vamp=11.1+G((u-.25)/.105)
    ink(grad('741834','d83329','ff7244',light*.93),S(v-vamp,.12))
    ink('842132',line(v,vamp,.11,.11))
    glow((34,24,12),G((v-vamp-.43)/.20))
    ink('8a2120',line(v,13.95+.33*cos((u-.25)*11),.055,.1)*S(.13-abs(u-.25),.024)*.5)
    for t in [12.72,13.24]:
        ink('972029',line(v,t+.09,.16,.08)*S(.064-abs(u-.25),.01)*.75)
        ink('ffebbb',line(v,t,.107,.095)*S(.055-abs(u-.25),.008))
    glow((40,44,39),G((u-.207)/.042)*G((v-14.16)/.27))
    # leather topline, heel tabs and sole welt
    seam=mn(abs(u-.25)-.132,.17-abs(u-.25))
    ink('a62927',line(seam,0,.004,.004)*S(v-12.4,.4)*S(15.-v,.2)*.47)
    ink('fca468',line(seam,.009,.0035,.004)*S(v-12.36,.26)*S(15.-v,.2)*.72)
    ink('fc5835',S(.045-abs(u-.75),.006)*S(v-11.44,.11)*S(14.5-v,.11))
    ink('ffa775',line(abs(u-.75),.035,.0034,.003)*S(v-11.57,.09)*S(14.4-v,.13))
    ink('ffc487',line(v,14.90,.047,.09)*S(sin(232*u),.34)*.68)
    ink('7c1924',G((v-15.07)/.31)*.8)
    ink(grad('bc613a','ffbe72','fff3c1',light+.3),S(v-15.58,.08))
    ink('c16a43',line(v,16.6,.07,.08))
    ink('9d4828',S(v-17.12,.13))
def pigment(name,co,normal,ao,par):
    global x,y,z,nx,ny,nz,u,v,paint,light
    x,y,z=co.T
    nx,ny,nz=normal.T
    u,v=par.T
    paint=np.zeros((len(z),3))
    L=.90*nz-.22*nx-.21*ny
    light=.13+.72*L-.78*ao
    if name=='head':hair()
    elif name=='hat':straw()
    elif name=='nose':
        face()
        d=np.hypot(x/37,(z-1145)/29)
        ink('bd5531',G((d-.91)/.19)*S(1148-z,9)*.65)
        ink(grad('d26946','f39464','ffbc84',light),S(.965-d,.095))
        ink('fcda9d',ellipse(x+8,z-1158,10,4)*S(v-1.3,.6))
        ink('c25435',ellipse(abs(x)-21,z-1133,4,3)*.73)
    elif name=='ear':
        # dark bed of hair under a rosy curved helix
        hair()
        dx=abs(x)-322;dy=z-1116
        rad=np.hypot((abs(u)-8)/.57,(v-5.5)/.96)

        ink('481723',G((rad-1.10)/.23)*.68)
        ink(grad('ae4027','ed8055','ffb179',light),S(1.08-rad,.075))
        ink('aa3d2a',ellipse(dx+5,dy-2,24,34,4)*.87)
        ink('ec6c4e',ellipse(dx+12,dy+9,17,21,3))
        glow((35,27,12),G((rad-.79)/.16)*S(dy-1,8))
    elif name=='coat':blouse()
    elif name=='sleeve':sleeve()
    elif name=='jeans':legs()
    elif name=='sole':
        rad=np.hypot((abs(x)-129)/102,(y+39)/136)
        ink('86352a')
        ink('cc6540',line(rad,.87,.055,.038))
        ink('cc6540',line(cos(y*.21+abs(abs(x)-129)*.085),1,.46,.22)*S(.72-rad,.08)*.74)
    elif name=='bow':
        ribbon()
        p=2*pi*u-pi*.75
        glow((27,13,8),G((v-3)/.71)+sin(7*p+v*.8)*.35)
        ink('821425',G((sin(p)*3)**2)*G((v-1)/1.8)*.9)
        ink('8c1820',S(v-3.83,.6))
        glow((22,16,8),G((v-2.83)/.46)*G((sin(p)-.59)/.4))
        ink('73132a',G((sin(p)+.79)/.14)*G((v-2.34)/1.32)*.8)
        ink('ff9360',G((v-3.4)/.11)*.44)
        ink('71111d',S(v-4.03,.19))
        ink('991623',G((v-.16)/.48)*.89)
        glow((17,14,5),sin(42*u+sin(2*v))*.68)
    elif name=='knot':
        ribbon()
        glow((18,11,8),cos(12*u))
        ink('881823',G((abs(x)-36)/6)*.89)
        glow((39,31,21),G((abs(x)-26)/4)*.66)
    else:
        skin()
        ink('ed754e',.17*G((v-2.88)/.91))
        if name=='finger':
            ink('ffdfb2',ellipse(u-.54,v-1.72,.068,.38,.014)*.62)
            ink('d95131',G(v/.64)*.11)
    # warm occlusion wash and cool bounce
    return paint*(1-b(ao)*[.22,.37,.38])+b(mx(0,-nz-.26))*[7,4,11]
def bake(V,F,U,P,T,tree,norm,samples=72):
    # Fibonacci dome visibility projected into vertex normals
    t=np.arange(samples*2)
    z=(t+.5)/samples-1
    q=t*2.399963
    directions=np.column_stack((cos(q)*sqrt(1-z*z),sin(q)*sqrt(1-z*z),z))
    obsc=[]
    for p,n in zip(V,norm):
        st=mu.Vector(p+.7*n)
        dots=directions@n
        hits=[(d,tree.ray_cast(st,mu.Vector(r),350)[3]) for r,d in zip(directions,dots) if d>0]
        obsc.append(sum(d*(1-t/350)**1.4 for d,t in hits if t is not None)/sum(d for d,t in hits))
    ao=np.array(obsc)
    tex=np.zeros((1024,1024,3))
    cap=np.zeros((1024,1024),np.int32)
    owner=np.zeros((1024,1024),np.int32)
    for idx,name in enumerate(np.unique(T)):
        jj,ii,tri,weights=[],[],[],[]
        for k in np.flatnonzero(T==name):
            uv=U[k]
            (x0,y0),(x1,y1)=np.floor(uv.min(0)).astype(int),np.ceil(uv.max(0)).astype(int)
            yy,xx=np.mgrid[y0:y1,x0:x1]
            pts=np.array([xx.ravel()+.5,yy.ravel()+.5,np.ones(xx.size)])
            A=np.vstack((uv.T,np.ones(3)))
            w=np.linalg.inv(A)@pts
            inside=(w.min(axis=0)>=-1.e-8)
            jj.extend(yy.ravel()[inside]);ii.extend(xx.ravel()[inside])
            tri.extend([k]*np.sum(inside));weights.extend(w.T[inside])
        jj,ii,tri,weights=map(np.array,(jj,ii,tri,weights))
        if not len(jj):continue
        ids=F[tri]
        def interp(a):return np.einsum('ij,ijk->ik',weights,a)
        N=interp(norm[ids]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        tex[jj,ii]=pigment(name,interp(V[ids]),N,np.sum(ao[ids]*weights,1),interp(P[tri]))
        cap[jj,ii]+=1
        owner[jj,ii]=idx+1
    print('Coverage',np.mean(cap>0),'Overlap pixels',np.sum(cap>1),'ao',ao.mean())
    rng=np.random.default_rng(6)
    tex+=rng.normal(size=(1024,1024,1))*1.65
    mask=cap>0
    for step in range(12):
        added=np.zeros_like(tex)
        total=np.zeros(mask.shape)
        for shift in [(-1,0),(1,0),(0,-1),(0,1)]:
            known=np.roll(mask,shift,(0,1))
            total+=known
            added+=np.roll(tex,shift,(0,1))*b(known)
        grow=(~mask)&(total>0)
        tex[grow]=added[grow]/b(total[grow])
        mask|=grow
    return np.clip(tex/255,0,1)
