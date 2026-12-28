from check import *
from PIL import Image
import sys
from math import pi
from numpy import sin,cos,exp,sqrt,maximum as mx,minimum as mn,clip,where
S=1 if 'fast' in sys.argv else 2
# signed distance brushes. positive inside.
def sat(a):return clip(a,0.,1.)
def smooth(a):a=sat(a);return a*a*(3-2*a)
def ga(x,w=1):return exp(-(x/w)**2)
def rgb(s):
    if not isinstance(s,str):return np.asarray(s)
    return np.array(list(bytes.fromhex(s)),float)
def C(a):return np.asarray(a)[...,None]
def blend(a,b,t):
    return rgb(a)*(1-C(t))+rgb(b)*C(t)
def boost(a,b):return rgb(a)*C(b)
def ramp(a,b,c,t):
    return blend(blend(a,b,sat(t*1.45)),c,sat((t-.65)*2.85))
def sd(x,y,w,h):return (1-sqrt((x/w)**2+(y/h)**2))*min(w,h)
def rectangle(x,y,w,h,r):
    u=abs(x)-w+r;v=abs(y)-h+r
    return r-sqrt(mx(u,0)**2+mx(v,0)**2)-mn(mx(u,v),0)
def path(x,y,points):
    d=1e20;inside=False
    for (a,b),(c,e) in zip(points,points[1:]+points[:1]):
        X=x-a;Y=y-b;u=c-a;v=e-b
        t=sat((X*u+Y*v)/max(.000001,u*u+v*v))
        d=mn(d,(X-t*u)**2+(Y-t*v)**2)
        if v!=0:inside=inside^(((y>=b)!=(y>=e))&(X<Y*u/v))
    return where(inside,1,-1)*sqrt(d)
def periodic(x,a,n=8):return abs((x-a+n*.5)%n-n*.5)
def paint(name,pts,N,uvl,occ,F):
    x,y,z=pts.T;X=abs(x);u,v=uvl.T
    nx,ny,nz=N.T
    # color design in display space, warm key and a cool bounce
    L=sat(.4+.51*nz-.135*ny-.18*nx+.118*abs(nx))
    key=sat(.65*nz-.28*ny-.22*nx+.18)
    rim=ga(nz-.46,.15)*sat(.98*nx+.8*ny+.05)
    shine=ga(nz-.58,.1)*ga(nx+.56,.32)+ga(nz-.75,.12)*ga(nx-.12,.45)
    def leather(k=0):return ramp('211538','49276b','9255ae',L*.82+key*.12+k)
    def trim():return ramp('100e23','302644','656087',L*.9)
    def violet():return ramp('35135e','8438c7','d684ff',L+(.07*abs(nx)))
    def gold():return ramp('a73513','ff8610','ffd244',L+.075)
    def pearl():return ramp('92769f','e9e0f2','fffef9',L+.035)
    def steel():return ramp('231f38','756881','e2deff',L)
    def metal(t):
        a=ramp('29253a','857386','ecdbd2',.28+.38*t+.39*ga(t-.23,.32))
        a=blend(a,'53455c',.66*ga(t+.28,.19))
        return blend(a,'fff8ee',ga(t-.4,.115)*.95+ga(t+.72,.09)*.55)
    col=leather()
    def put(c,t):
        nonlocal col
        col=blend(col,c,sat(t))
    def mark(d,c,b=1,alpha=1):put(c,smooth(.5+d/b)*alpha)
    def light(t):put('fff8de',t)
    def dark(t):put('170e2d',t)
    def seam(d,w=1.5,g=.55,bright='d49cb6'):
        dark(ga(d,w*1.6)*.85)
        put(bright,ga(d-w*1.6,w*.69)*g)
    def cord(d,width=4,a=1):
        dark(.85*ga(d,width*1.55)*a)
        put('ffebd3',smooth((width-abs(d))/1.9)*a*(.54+.44*L))
    def armor(d,w=1):
        nonlocal col
        dark(ga(d+w*3,w*6)*.81)
        mark(d,gold(),1.3*w)
        put('bd4013',ga(d-3*w,3*w)*.73)
        put('fff19a',ga(d-8*w,1.46*w)*.84)
        light(.21*ga(d-15*w,8*w)*L)
    def folds(Y,T,freq,amount=1):
        r=Y+sin(T*1.4+Y*.11)*4.5+6*sin(T*3-Y*.02)
        a=ga(cos(r*freq)+.86,.35)*amount
        dark(a*.52)
        light(.16*ga(cos((r-4.3)*freq)+.87,.36)*amount)
    if name=='face':
        # face, cheek blush, eyelids and arched brows
        col=ramp('993930','ea8050','ffce8c',.87-.22*(X/82)**2-.16*((z-1547)/53)**2+.12*ga(X,41))
        put('de3b33',.46*ga(X-66,24)*ga(z-1540,13))
        put('fff2ac',.26*ga(X-43,22)*ga(z-1542,5))
        put('692332',.48*ga(z-1591,17))
        put('ae4a33',.65*ga(X-43,32)*ga(z-1575,18))
        # almond outer eye
        q=(X-45)/26
        ey=1560+q*4+q*q*1.8
        dz=z-ey
        e=1-q*q-((dz-1)/14)**2
        mark(e+.25,'9f4029',.25)
        mark(e,blend('fff1c6','c99d93',sat((dz-2)*.13)),.15)
        iris=sd(X-41.7,z-1562,15.2,16)
        mark(mn(e*9,iris),'301322',1)
        mark(mn(e*9,iris-2.4),ramp('46201c','ba5817','ffbc22',sat((1568-z)/18)),1.0)
        mark(mn(e*9,sd(X-41,z-1564,8.6,12)),'190f21',1.3)
        mark(sd(X-38,z-1568,3.9,4.2),'fffadb',1)
        mark(sd(X-48,z-1555,2.2,2.6),'fff1b1',.8)
        lid=ey+2+12.7*sqrt(sat(1-q*q))
        mark(mn(3.8+q*1.75-abs(z-lid),1.03-abs(q)),'2a101e',.48)
        mark(path(X,z,[(60,1575),(82,1579),(69,1561),(65,1559),(68,1569)]),'2a101d',1)
        mark(mn(1.6-abs(z-ey+11*sqrt(sat(1-q*q))),mn(.98-q,q-.25)*9),'652420',1)
        mark(path(X,z,[(17,1584),(25,1584),(60,1599),(77,1594),(63,1604),(53,1604),(18,1590)]),'49151b',1)
        # nose and smile
        put('a43429',.58*ga(X,12)*ga(z-1537,5))
        mark(sd(X-7,1538-z,2.8,1.4),'7c2b21',1)
        light(.84*ga(x+3,5)*ga(z-1547,3))
        yy=1517+.007*x*x+x*.036
        put('c64e39',ga(x,23)*ga(z-1515,5.5)*.86)
        mark(mn(28-X,2.0-abs(z-yy)),'78222c',1.5)
        mark(sd(X-26,z-yy,2.1,2.4),'762124',1)
        light(.55*ga(x,10)*ga(z-1511,1.5))
        for a,b in [(56,1536),(65,1539),(48,1538)]:
            put('bb4a30',.75*ga(X-a,1.6)*ga(z-b,1.6))
        # sweeping pointed fringe, painted in bands following the sculpt
        fringe=mn(999, z-np.interp(x,[-103,-90,-81,-75,-60,-39,-23,-11,2,25,41,65,82,91,101],[1518,1547,1578,1593,1598,1588,1597,1583,1590,1603,1592,1601,1588,1555,1534]))
        haircoord=x-.94*(z-1590)+.006*(z-1610)**2+6*sin(x*.04)
        hair=ramp('240f21','732b25','bf5332',.24+.26*cos(haircoord/6.6)+.41*ga(z-1608+sin(x/11)*3,5)+.09*cos(haircoord*.86))
        dark(.6*ga(fringe,5))
        mark(fringe,'27111c',1.1)
        mark(fringe-2.4,hair,1.4)
        occ*=.33
    if name=='lining':
        col=ramp('140f20','291625','592025',.38+.19*sin(u*2)+.12*v)
    if name=='rim':
        col=trim()
        put('060722',.82*ga(v-.85,.23))
        light(.36*ga(v-.27,.07))
    if name=='gasket':
        col=trim()
    if name=='helmet':
        col=pearl()
        # lacquered crown stripe
        d=33-X
        mark(d+4,'fff5d8',1.4);mark(d+2,'ab4722',1.5);mark(d,gold(),1.5)
        light(.66*ga(d-3,1.2))
        p=v-1.44-.12*sin(u*.78)
        mark(-p,trim(),.06)
        mark(-p-.18,gold(),.04)
        mark(-p-.49,trim(),.06)
        light(.66*ga(p-.1,.05))
        # wing vents
        vent=mn(path(X,z,[(78,1667),(126,1698),(117,1670),(99,1665)]),-y-198)
        rear=mn(path(X,z,[(74,1589),(143,1615),(124,1588),(103,1582),(85,1582)]),y+153)
        chin=mn(path(X,z,[(0,1462),(17,1463),(29,1474),(0,1470),(-6,1471),(-6,1462)]),-y-313)
        vent=mx(vent,mx(chin,rear))
        mark(vent+3,'fffcf5',2)
        mark(vent+1.5,'957797',1.5)
        mark(vent,'37263f',1.4)
        light(.25*ga(vent-4,1))
        # pivot
        d=19-sqrt((y+236)**2+(z-1592)**2)
        mark(d+3,'fff7ec',1.5)
        mark(d,metal((z-1592)/21),1)
        mark(d-5,'352548',1);mark(d-9,steel(),1)
        mark(d-14,gold(),1)
        light(.6*ga(z-1630-.23*(y+80),2.3)*ga(y+147,50))
        light(.44*ga(z-1641-.23*(y+80),1.5)*ga(y+142,37))
        light(shine*.65)
        edge=(z-1524-.13*(y+50))
        deco=ga(y+114,92)*smooth((150-X)/20)*sat((y+242)/74)
        put('b898ae',deco*ga(edge,6)*.85)
        light(deco*ga(edge-5,2.8))
        light(ga(z-1697-.14*(y+96),5)*ga(y+139,42)*.87)
        light(.72*ga(X-39,1.6)*smooth((v-1.66)*3))
        dark(.42*ga(v-2,.14)*ga(u-12,2.3))
        light(.83*ga(v-7,.11)*ga(u-12,2.3))
    if name=='torso':
        v=np.interp(v,[0,1,2,13],[0,.5,1,12])
        a=periodic(u,6,12);front=6-a
        k=ga(a-2.92,.77)*ga(v-5,3)
        put(trim(),k*.78)
        folds(v*44,a, .255,ga(v-3,1.02)*(.48+.4*k))
        seam((front-1.64-.24*sin(v*1.5))*70,2)
        cord((a-1.68+.17*cos(v*1.31))*70,3.4,smooth((v-1.6)*2)*smooth(7-v))
        cord((v-2.01-.13*cos(u*2.1))*50,4)
        cord(front*70,5,smooth(v-2.2))
        seam((v-2.4)*52,2)
        cord((v-6.95+.34*front)*56,4,smooth(2.1-front))
        cord(a*75,3.3,smooth(v-2))
        dark(.36*ga(a,.022))
        # waistband and stretch panels
        belt=mn((v-1.05-.18*cos(a*1.3))*64,(1.83-v+.1*cos(2*a))*62)
        mark(belt,trim(),2)
        seam(belt-2,2)
        cord((v-1.21-.13*cos(a*1.5))*62,2.6,smooth(2.46-a))
        pad=path(a,v,[(.12,1.37),(.75,1.44),(1.08,1.79),(.16,1.68)])
        mark(pad-.006,gold(),.05)
        dark(.53*ga((a-1.4+.4*v)*84,2.3)*smooth(1.2-v))
        dark(.45*ga(v-.09,.09))
        # back protector pulled to a point along spine
        panel=mn(mn((1.32-.075*(v-6)**2-a)*81,(v-4.02-.61*a)*63),(8.77-.27*a-v)*50)
        armor(panel,1.2)
        # ivory swallow on orange 
        bird=path((u-6)*84,(v-6.13)*64,[(-78,2),(-60,14),(-44,17),(-27,38),(5,54),(65,62),(14,45),(-4,28),(-5,17),(15,15),(77,31),(37,6),(73,-7),(9,-3),(-12,-12),(-3,-29),(22,-46),(51,-57),(3,-50),(-22,-38),(-39,-17),(-54,-6)])
        put('b73a19',ga(bird+1,3)*.58)
        mark(bird,'fff4d7',1.7)
        mark(sd((u-6)*84+52,(v-6.13)*64-7,3,2),'d1530c',1)
        mark(v-9.08,trim(),.05)
        seam((v-9.26)*21,1.6)
        folds(v*23,u,.52,sat(v-10)*.85)
    if name=='sleeve':
        a=periodic(u,3.5)
        put(trim(),sat((a-1.94)*1.33)*.74)
        cord((a-.83)*53,3.9,smooth((v-1.18)*2))
        folds(v*35,u,.29,ga(v-6.1,1.64)*(.96-.67*ga(a,.9)))
        d=mn((1.68-a-.58*(v-1.87)**2)*51,(3.2-v)*49)
        armor(d)
        light(.61*ga(d-16,2.7)*smooth(3.5-u))
        light(.46*ga(u-3.73,.115)*ga(v-1.55,.74))
        dark(ga((a-1.13)*47,1.55)*sat(v-3.3)*.61)
        e=sd((u-4)*44,(v-7.1)*28,43,46)
        mark(e,trim(),1.4);seam(e,2)
        g=mn((v-9.2)*19,(13.76-v)*21)
        armor(g,.89)
        light(.62*ga(a-.66,.048)*smooth(g/9))
        dark(.45*ga(v-12.54,.08))
        mark(v-13.74,trim(),.06)
    if name=='leg':
        a=periodic(u,.73);b=periodic(u,2.05)
        put(trim(),.8*ga(b-1.84,.93))
        cord((b-.65-.11*sin(v*1.5))*57,4.9,smooth((v-.76)*1.2))
        seam((b-1.03)*61,1.5)
        folds(v*32,u,.31,ga(v-7.5,2.3)*(.93-.75*ga(a,1.4)))
        # knee pad
        d=mn((1.41-a-.14*(v-6.87)**2)*60,(2.3-abs(v-6.9))*42)
        armor(d)
        put('ffec8d',ga(d-17,2)*.61*smooth(8-v))
        put('ffec8d',ga(a-.39,.062)*.75*ga(v-6,.94))
        mark(v-10.89,trim(),.06)
        seam(27*(v-11),2)
        folds(v*39,u,.31,.71*ga(v-15,.79))
        e=mn((1.27-periodic(u,.64))*44,(3-abs(v-12.9))*38)
        mark(e,leather(.045),1.7)
        seam(e,2)
        cord((periodic(u,1.72))*42,3,smooth(v-11)*smooth(17-v))
        heel=mn((v-11.27-.41*cos((u-4)*2))*34,(15.59-v)*25)
        heel=mn(heel,(.97-abs(u-4)+.16*cos(v))*40)
        mark(heel,leather(.045),1.2)
        seam(heel,2)
        cord((v-12.32+.34*cos((u-4)*2))*31,3.2,smooth((.78-abs(u-4))*7))
        seam((v-16.26)*32,1.5)
        seam((periodic(u,0)-1.6)*52,1.5)
        bolt=sd((u-2)*45,(v-15.9)*25,16,16)
        mark(bolt,steel(),1);mark(bolt-3,trim(),1);mark(bolt-9,gold(),1)
        toe=mn((18.53-v)*45,(1.16-periodic(u,0))*46)
        mark(mn(toe,(v-17.92)*30),leather(.12),1.5)
        mark(v-18.89,leather(.07),.06)
        seam((v-19.07)*24,1.3)
        mark(v-19.48,'191327',.08)
        put('0f0d1c',ga((y%19)-9,2)*sat(v-19))
    if name=='thumb':
        col=leather(-.09)
        seam((v-1.3)*32,2)
    if name in ('glove','knuckle','bridge'):
        col=leather(-.1)
        t=(X-337)/28
        a=sat((-y-412)*.05)
        k=(t%1)-.5
        dark(.96*ga(abs(k)-.5,.102)*a)
        put('ac75b0',ga(k+.24,.12)*a*.42)
        light(.27*ga(k,.23)*ga(z-1004,8))
        for l in [958,987]:
            seam(z-l+cos(t*pi*2)*1.5,1.6,.27)
        dark(.77*ga(y+402,2.1))
    if name=='chassis':
        r=periodic(u,0,12)
        col=violet()
        # sump casting, ribbed transmission and painted intake grille
        edge=mn((r-2.38)*78,(8.53-v)*50)
        mark(edge,trim(),2)
        dark(.38*smooth(edge/10))
        e=rectangle(y+47,z-550,164,136,76)
        mark(e,steel(),2)
        mark(e-12,trim(),2)
        mark(e-26,boost(steel(),.64),2)
        mark(e-38,trim(),2)
        light(.28*ga(e-20,3)*sat((z-480)/160))
        for j in range(4):
            d=rectangle(y+55,z-479-47*j,98-abs(j-2)*13,13,12)
            mark(d-2,'100e1b',1)
            mark(d-4,ramp('2a233a','58536a','bdacb4',.6+.37*sin((z-479)*pi/23.5)),1)
        a=ga(y+10,320)*smooth(edge/24)
        seam((z-381),3)
        # fuel tank
        top=smooth((6.92-v)*6)*smooth((2.47-r)*8)
        stripe=45-X
        put('ffecd6',top*smooth((stripe+5)*.6))
        put(gold(),top*smooth(stripe*.7))
        light(.78*top*ga(stripe-5,2.1))
        cap=43-sqrt((y+117)**2+x*x)
        mark(cap,trim(),2);mark(cap-6,metal((y+118)/32),1.5);mark(cap-13,trim(),2);mark(cap-21,steel(),2)
        dark(.5*ga(r-1.98,.11)*top)
        light(.68*ga(r-1.77,.052)*top)
        light(.47*ga(r-1.45,.18)*top*ga(y+186,169))
        # chassis tail graphics and seat
        lower=(r-2.84+.23*sin((v-11)*1.08))*57
        put(trim(),smooth(.5+lower/1.6)*sat(v-7))
        put(gold(),ga(lower+9,3.1)*sat(v-9))
        light(ga(r-1.3,.072)*.82*sat(v-12))
        put(gold(),smooth((.86-r)*4)*smooth((v-12.76)*5)*smooth((15.86-v)*5))
        put('fcf1fe',ga(r-1.55,.035)*.77*sat(v-12))
        seat=mn(mn((v-6.91)*69,(12.68-v)*46),(2.53-.14*cos(v*4)-r)*67)
        mark(seat,trim(),2)
        put('221a31',smooth((seat-9)*.19)*.79)
        seam(seat-5,2)
        put('dda487',ga(seat-13,1.2)*(.55+.45*cos(y*.54))*.82)
    if name=='fairing':
        col=pearl()
        # forward swept forms, graphic wings
        front=path(y,z,[(-590,903),(-403,929),(-219,885),(-146,810),(-12,777),(-107,675),(-136,481),(-180,426),(-285,515),(-479,734)])
        mark(-front+12,boost(pearl(),.91),3)
        light(ga(front-17,3.4)*.9)
        mark(1.83-v,boost(pearl(),.66),.1)
        blade=path(y,z,[(-540,865),(-363,842),(-102,756),(-185,739),(-121,717),(-248,693),(-181,633),(-279,658)])
        g=sat((z-620)/244)
        mark(blade+6,'fffcef',4)
        mark(blade+1,'d95710',1.5)
        mark(blade-3,ramp('d6460b','ff8810','ffd249',g+.16),2.1)
        seam1=path(y,z,[(-516,848),(-234,741),(-167,735),(-261,721)])
        mark(seam1,'cf460b',2,.92)
        seam2=path(y,z,[(-502,836),(-221,696),(-257,696)])
        mark(seam2,'bb390d',2,.78)
        light(smooth(blade*.5)*ga(blade-9,3.5)*.48)
        light(ga(z-891+.14*(y+355),4)*ga(y+356,94))
        mark(path(y,z,[(-286,540),(-189,448),(-159,504),(-163,570),(-196,528)]),violet(),2)
    if name=='nose':
        col=violet()
        a=periodic(u,0,10)
        mask=mn(v-1,5.7-v)
        shade=(z-947-.22*(y+807)+.0015*(y+743)**2)*-1
        dark(sat(shade*.091)*.41)
        seam(shade,3)
        light(.79*ga(shade+8,3.2))
        light(.61*ga(shade+16,7))
        seam((v-.62)*28,2)
        light(.73*ga(v-.93,.09))
        mark(v-4.84,trim(),.07)
        mark(a-4.64,trim(),.09,.58)
        light(ga(a-1.31,.068)*.57)
        light(ga(a-.94,.19)*.26)
        light(ga(a-.24,.17)*.24)
        dark(.5*ga(v-4.7,.19))
        vent=path(y,z,[(-734,935),(-611,954),(-643,926),(-686,922)])
        mark(vent+4,'c880ee',3);mark(vent,trim(),1.9)
        put('bb80ed',ga(vent-3,1.6)*.38)
        # v icon
        logo=mn(path(X,z,[(-4,1024),(37,1059),(14,1056),(-4,1046)]),-y-652)
        mark(logo,'fff3df',2)
        mark(mn(path(X,z,[(-4,1069),(39,1074),(20,1078),(-4,1077)]),-y-650),gold(),2)
    if name in ('taillight','headlight'):
        ta=name=='taillight'
        d=rectangle(x,z-(967 if ta else 951),62 if ta else 75,25 if ta else 37,12)
        col=np.zeros_like(pts)+rgb('710e37' if ta else '2e194b')
        mark(d+5,'ec0934' if ta else 'fff2b1',2)
        mark(d-1,'ff7441' if ta else 'fffde8',2)
        mark(d-6,'ff1520' if ta else 'fffef7',3)
        light(.85*ga(d-3,1.85))
        light(.75*ga(z-982,3)*ga(x,45))
    if name=='shield':
        t=sat((z-1080)/155)
        col=ramp('1e2757','438ddd','adfaff',.23+t*.75+.09*cos(X/20))
        put('153368',.46*ga(X-94,12))
        light(ga(X-73,1.86)*.64+ga(x+36,16)*.22+ga(X-45,4)*.23)
        light(.25*ga(z-1155-x*.57,13))
        light(.8*ga(z-1229+.00125*X**2,2.7))
        put('d2fcff',smooth((v-2.16)*4)*.45)
    if name in ('mirror','bar','peg','stem'):
        col=trim()
        if name=='mirror':
            col=violet()
            v=where(v<1,1,v)
            light(.26*ga(v-1.66,.28))
            light(.65*ga(z-1165-.26*(X-410),3.6))
            d=(v-2.03)
            mark(d,trim(),.13)
            mark(d-.94,ramp('457dc1','9ad8f6','fffbea',.52+.009*(z-1150)),.08)
            light(ga(X+z*.55-1052,8)*sat(d))
        else:
            light(.17*ga(nz-.52,.19))
            if name=='bar':
                mark(v-3.03,metal(nz),.07)
                mark(v-3.87,trim(),.06)
                mark(.68-v,steel(),.07)
    if name=='pipe':
        col=metal(nz)
        light(ga(nz-.53,.07)*.49)
        put('898dc2',.44*ga(nz-.89,.21))
        mark(v-9.94,'171122',.09)
        put('fff5d7',ga(v-9.46,.44)*.86)
        for a in [4.19,4.8,6.36,7.05,8.25,9.05]:
            seam((v-a)*73,4,.75,'f8eae3')
        dark(.51*ga(v-6.83,.26))
        put('503242',.65*ga(v-4.35,.19))
        light(ga(v-8.76,.15)*.6)
    if name=='swing' or name=='fork':
        t=ny if name=='fork' else nz
        col=metal(t)
        if name=='fork':
            mark(v-3.13,gold(),.08)
            light(ga(ny-.17,.12)*.58)
            mark(1.51-v,trim(),.07)
            seam((v-3.3)*47,3)
            seam((v-3.73)*47,2.5)
            d=sd(y+733,z-336,22,20)
        else:
            put('252643',.43)
            seam((v-1.83)*56,3)
            d=sd(y-694,z-336,21,23)
        mark(d+4,'191728',2);mark(d,metal((z-336)/21),1.5)
        mark(d-5,trim(),1);mark(d-11,steel(),2)
    if name in ('guard','guardcap'):
        col=pearl()
        mark(28-X,gold(),2)
        light(.82*ga(X-36,1.8))
        seam((y+964),3)
        dark(sat((-nz)*1.4)*.4)
    if name=='tag':
        col=trim()
        d=rectangle(x,(z-671)*1.24,70,86,7)
        mark(d,'fff2dc',1.4)
        mark(d-6,'412858',1.5)
        mark(d-13,'fff2dc',1.4)
        mark(mn((z-701),d-16),violet(),1.5)
        mark(path(X,z,[(-4,637),(-4,665),(46,683)]),violet(),1.7)
        mark(path(X,z,[(22,648),(45,672),(44,649)]),gold(),1.7)
    if name not in ('headlight','taillight'):
        if name not in ('face','lining'):
            light(.075*rim+.06*key**4)
            put('adbfff',sat(-nx*.72+ny*.62-.38)*.13)
        col=col*(1-C(occ)*[.72,.81,.65])
    return clip(col,0,255)
def draw():
    img=np.zeros((1024*S,1024*S,3),dtype=np.uint8)
    for i,name in enumerate(names):
        ids=np.where(c==i)[0]
        X=[];Y=[];A=[];I=[]
        for k in ids:
            a,b,d=uv[k]*S
            lo=np.floor(np.minimum(a,mn(b,d))).astype(int)
            hi=np.ceil(np.maximum(a,mx(b,d))).astype(int)
            y,x=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            x=x.ravel();y=y.ravel()
            p=x+.5-a[0];q=y+.5-a[1]
            h,j=b-a;l,m=d-a;den=h*m-j*l
            if abs(den)<1e-8:continue
            t=(p*m-q*l)/den;w=(q*h-p*j)/den
            mask=(t>=-1e-7)&(w>=-1e-7)&(w+t<=1.0000001)
            X.extend([x[mask]]);Y.extend([y[mask]])
            A.append(np.stack([1-w[mask]-t[mask],t[mask],w[mask]],1));I.append(np.full(mask.sum(),k,int))
        I=np.concatenate(I);A=np.concatenate(A)
        def interp(q):return np.einsum('ij,ijk->ik',A,q[I])
        N=interp(n[f])*.83+fn[I]*.17
        N/=np.linalg.norm(N,axis=1)[:,None]
        occ=np.sum(ao[I]*A,axis=1)
        col=paint(name,interp(v[f]),N,interp(local),occ,fn[I])
        img[np.concatenate(Y),np.concatenate(X)]=col
    for _ in range(6*S):
        mask=img[:,:,0]==0
        ys,xs=np.where(mask&(np.roll(~mask,1,0)|np.roll(~mask,-1,0)|np.roll(~mask,1,1)|np.roll(~mask,-1,1)))
        neigh=np.array([img[(ys+i)%len(img),(xs+j)%len(img)] for i,j in [(0,-1),(0,1),(-1,0),(1,0)]])
        img[ys,xs]=neigh.sum(0)/mx(1,(neigh[:,:,0]>0).sum(0))[:,None]
    out=Image.fromarray(img)
    out.resize((1024,1024),Image.Resampling.LANCZOS).save('tmp/color.jpg',quality=97,subsampling=0)
draw()
