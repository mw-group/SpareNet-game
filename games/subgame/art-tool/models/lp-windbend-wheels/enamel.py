"""The colour atlas. All materials are painted in sRGB into the same UV layout.
There is no run-time lighting. Distances on the brake and the crown are in mm."""
import numpy as np
from numpy import pi,sin,cos,exp,sqrt,abs,maximum,minimum,hypot
import bpy
from pathlib import Path

def sat(a):
    return np.clip(a,0.,1.)
def smooth(lo,hi,a):
    f=sat((a-lo)/(hi-lo))
    return (3-2*f)*f*f
def gauss(a,w=1.):
    return exp(-((a/w)**2))
def arc(a):
    return (a+pi)%(pi*2)-pi
def glint(a,center,w):
    return gauss(arc(a-center),w)
def saw(a):
    return a-np.floor(a+.5)
def lay(a,b,w):
    w=sat(w)[...,None]
    return (1-w)*a+w*b
def add(c,v):
    return np.asarray(c)*v[...,None]
def col(n):
    return np.asarray([int(n[i:i+2],16) for i in (0,2,4)],np.float32)
def ramp(v,*steps):
    # Piecewise painted gradients. Entries are (position, swatch).
    return np.stack([np.interp(v,[e[0] for e in steps],[e[1][i] for e in steps]) for i in range(3)],axis=-1)
def softnoise(u,v):
    # Smooth paper/stipple variation in the grain, in texture coordinates.
    x=np.floor(u);y=np.floor(v)
    def knot(a,b):
        return np.mod(np.sin(a*13.392158+b*43.50332)*371.356,1.)*2-1.
    tx=smooth(0,1,u-x);ty=smooth(0,1,v-y)
    return ((1-tx)*knot(x,y)+tx*knot(x+1,y))*(1-ty)+((1-tx)*knot(x,y+1)+tx*knot(x+1,y+1))*ty
def grain(u,v):
    return (softnoise(u/1.2,v/1.2)*2.7+softnoise(u/4,v/3)*1.6+softnoise(u/11,v/8)*1.7)
def poly(x,y,n,angle=0):
    a=np.arctan2(y,x)
    return np.hypot(x,y)*cos(saw((a-angle)*n/(2*pi))*2*pi/n)
def mask(d,w=.36):
    return smooth(w,-w,d)

def rubber(a,p,sgn):
    # p is meridian distance from the centre of the running surface.
    # The same drawing continues past the shoulder and onto the sidewalls.
    u=a*(1008/pi)
    lit=.5+.5*sin(a+.23)
    s=p/75.
    c=ramp(p,(0,[53,52,64]),(18,[56,55,68]),(40,[48,48,62]),(65,[43,44,58]),
           (76,[51,51,65]),(89,[54,52,65]),(99,[41,39,51]),(105,[31,30,42]),
           (124,[38,36,48]),(139,[34,32,42]),(145,[21,20,30]),(152,[11,12,21]))
    c+=add([24,28,37],(lit-.57))
    c+=add([15,17,28],(smooth(.78,.99,lit)-.4)*smooth(130,75,p))
    sky=glint(a,1.72,1.24)
    hot=glint(a,2.65,.78)+.68*glint(a,.23,.71)
    # Broad, irregular reflected skylight and a fine bright edge.
    c+=add([26,27,33],gauss(p-12-9*sin(a*3),27)*(.24+hot*.83+lit*.51))
    c+=add([12,23,43],gauss(p-(57+6*cos(a*4)),20)*(.26+sky*1.1))
    c+=add([27,35,51],gauss(p-(61+9*cos(a*3.0)),4+5*lit)*sky)
    c+=add([11,9,8],gauss(p-82,14)*(.2+lit))
    c+=add([57,28,8],gauss(p-66,11)*glint(a,-1.18,.99))
    c+=add([46,23,10],gauss(p-82,3)*glint(a,-1.12,.85))
    c+=add([9,14,25],gauss(p-89,4)*glint(a,1.36,1.7))
    c+=add([10,14,29],gauss(p-105,2.3)*(.1+lit))
    c-=add([12,13,16],gauss(p-102,1.))
    # Rolling wear: elongated scuffs, small rubbed streaks and fine mottling.
    c+=add([.95,.94,1.],grain(u,p))
    c+=add([4,4,4],softnoise(u/29+sgn*5,p/3)*smooth(141,70,p))
    wear=softnoise(u/18,p*1.45+.15*sin(u))
    c+=add([12,12,14],smooth(.48,.93,wear)*smooth(110,30,p))
    for k in range(2):
        l=(p-(4 if k==0 else 39))/(96 if k==0 else 55)
        h=sat(l)
        # A pair of tapered, swept water channels with a narrow cut at the heel.
        phase=u*18/2016-.248+sgn*.046*smooth(74,14,p)
        cen=(.04-1.04*h+.37*h**2-.032*sin(h*pi)) if k==0 else (.017-.459*h+.16*h*h)
        thick=(6.0 if k==0 else 2.75)*np.power(maximum(.0,sin(pi*h)),.83)
        x=saw(phase-cen)*112.
        edge=abs(x)-thick
        tips=smooth(.005,.065,l)*smooth(.99,.89,l)
        ridge=(.35+lit*.53+.23*gauss(p-55,25))
        c+=add([54,55,66],tips*gauss(x-thick-1.65,1.35)*ridge)
        c-=add([19,18,22],tips*gauss(x+thick+1.2,1.5)*(.7+lit*.3))
        c+=add([19,22,32],tips*gauss(x+thick+2.85,.75)*(.32+hot*.6))
        trench=lay(col('090b13'),col('242235'),lit*.55+gauss(x+thick-1.5,1.65)*.28)
        trench+=add([7,8,14],gauss(x+thick-1.2,.95))
        c=lay(c,trench,mask(edge,.9)*tips)
        c=lay(c,col('11121f'),tips*.42*mask(edge+1.6))
    # Stray scuffs along the shoulder and the rubber parting line.
    for j in range(3):
        xx=saw(5*a/pi+.12+j*.31)*201.6
        where=86+6*sin(a*3+j)+4*j-xx*(.47-.1*j)
        chip=gauss((p-where),.65+j*.32)*gauss(xx,6+6*abs(sin(a*5)))
        c+=add([29,31,34],chip*(.32+.68*lit))
        c-=add([16,15,18],gauss((p-where-1.65),.76)*gauss(xx,6.1))
    # Minimal raised markings and seam line on the rubber sidewall.
    seam=gauss(p-135.6,.78)
    c-=add([12,12,12],seam)
    c+=add([12,13,15],gauss(p-134.4,.65)*lit)
    bar=saw(2*(a-.4)/pi)*504+(p-120)*.64
    for j in [-1,0,1]:
        dist=maximum(abs(bar-j*14)-4.7,abs(p-120)-6)
        c+=add([19,20,23],mask(dist)*(lit*.7+.3))
        c-=add([17,18,22],gauss(dist-.6,.7))
    return c

def side(a,v):
    p=75+v
    c=rubber(a,p,1)
    # Deliberately high-contrast turned and painted lip, including a rolled
    # shadow line between the bead and the machined rim.
    u=a*1008/pi
    L=.5+.5*sin(a+.32)
    spec=glint(a,2.08,.42)+.7*glint(a,.35,.18)+.55*glint(a,-1.14,.55)
    # Straight triangles along the bead are slightly inset at mid-chord.
    t=(a*15/pi)%1
    v=v+6.27*t*(1-t)*smooth(63,72,v)*smooth(116,103,v)
    alloy=ramp(v,(70,[36,29,37]),(72,[102,99,115]),(73.5,[229,232,242]),
       (75,[245,241,238]),(77,[193,186,193]),(83,[136,129,150]),(84,[116,111,129]),
       (85,[44,42,64]),(86,[19,18,34]))
    alloy+=add([60,61,69],L-.46)+add([43,49,59],spec)
    alloy+=add([25,17,14],glint(a,-.93,.66))
    alloy+=add([9,10,11],softnoise(u/18,v*1.2))
    alloy+=add([52,57,66],gauss(v-75,1)*(.25+L))
    c=lay(c,alloy,smooth(70.4,71.7,v))
    enamel=ramp(v,(84,[9,12,28]),(87,[18,31,80]),(92,[28,57,147]),(100,[26,49,132]),
                (105,[18,29,83]),(108,[13,19,55]),(110,[12,18,51]),(112,[27,45,100]),(116,[7,11,31]))
    enamel+=add([10,28,60],(1-L)*.53+glint(a,2.7,.5)*.3)
    enamel+=add([36,77,120],gauss(v-109.3,1.)*(spec+.15))
    enamel+=add([29,55,85],gauss(v-87.1,.79)*(.15+L*.58))
    c=lay(c,enamel,smooth(84,86,v))
    gold=ramp(v,(84,[255,249,143]),(90,[255,200,5]),(99,[250,160,2]),(104,[245,142,0]),(107,[137,56,11]))
    gold+=add([22,36,18],(L-.5)+.6*spec)
    mark=saw((a-.886)/pi)*1008-.63*(v-95)
    stripe=gauss(v-95,1.28)*smooth(51,59,abs(mark))
    c=lay(c,gold,stripe)
    for j in [-1,0,1]:
        bound=maximum(abs(mark-j*31)-12,abs(v-95.5)-9.3)
        c=lay(c,col('090e23'),mask(bound-1.8)*.83)
        c=lay(c,gold,mask(bound))
        c+=add([49,61,60],gauss(v-87.2,.96)*mask(bound))
        c+=add([19,30,29],gauss(mark-j*31+11,1.)*mask(bound))
    edge=(gauss(v-73.5,1)+gauss(v-83,1)+gauss(v-109,1.1))
    c+=add([46,49,59],smooth(.44,.85,softnoise(u/12,v/1.6))*edge)
    # Irregular chips on the outside of the rolled lip.
    for pos,ln,angle in [(.31,6,.23),(1.91,12,.095),(1.944,4,.26),(2.69,8,-.14),
                         (3.64,6,.35),(4.30,8,.29),(5.72,13,-.12),(5.755,4,-.23)]:
        dx=arc(a-pos)*321
        dy=v-81-angle*dx
        c-=add([63,60,64],gauss(dy,1.04)*gauss(dx,ln))
        c+=add([91,92,98],gauss(dy+1.6,.72)*gauss(dx+1.2,ln*.92))
    return c

def cavity(a,x):
    q=abs(x)/48
    rim=gauss(q-1,.13)
    reflection=glint(a,-1.55,.85)+.38*glint(a,-2.96,1.06)
    c=lay(col('101632'),col('1e3795'),reflection*(.4+.6*q))
    c-=add([7,13,29],rim+gauss(q,.42)*.75)
    c+=add([5,9,24],gauss(q-.82,.24))
    c+=add([22,42,59],gauss(q-.93,.046)*reflection*.55)
    c+=add([13,28,46],gauss(a%(2*pi/5)-.14,.15)*(.28+reflection)*q)
    return c

def braking_edge(a,v):
    # v from 0..88 traverses the outside edge and the undercut.
    L=.51+sin(a+.39)*.43
    c=ramp(v,(0,[109,113,137]),(1.3,[182,182,190]),(5,[87,85,110]),
            (9,[43,40,53]),(11,[23,21,35]),(13,[11,13,22]),(18,[28,33,60]),
            (33,[20,21,43]),(48,[11,13,25]),(65,[16,19,35]),(88,[11,13,25]))
    c+=add([92,94,102],(L-.45)*smooth(14,3,v))
    c+=add([26,31,36],glint(a,2.02,.5)*smooth(10,0,v))
    c+=add([16,30,56],(sin(5*a+v*.045)**4)*gauss(v-25,10)*(.2+L*.4))
    return c

def gold_button(x,y):
    r=hypot(x,y)
    a=np.arctan2(y,x)
    c=ramp(r,(0,[50,21,16]),(4,[64,33,23]),(4.6,[204,107,3]),
           (5.2,[255,176,7]),(7.05,[255,198,37]),(8.3,[180,95,11]),(9,[81,30,10]))
    c+=add([65,85,73],sin(a-.4)*.68+gauss(y-5+x*.5,1.9)*.35)
    c+=add([64,94,166],gauss(r-7.3,.74)*(.55+sin(a-.44)*.52))
    hexagon=poly(x,y,6,.56)
    c=lay(c,col('ffe486'),mask(hexagon-4.22)*smooth(-2,-4,y))
    c=lay(c,lay(col('220f1c'),col('a4580f'),smooth(1,-5,y)),mask(hexagon-3.94))
    return c
def rotor(x,y):
    a=np.arctan2(y,x)
    r=hypot(x,y)
    # Light sweeps over concentric machining marks, with warm reflected road
    # colour caught by one part of the ring.
    L=.5+.5*sin(a-.45)
    S=.66*glint(a,2.47,.55)+.39*glint(a,.69,.62)+.5*glint(a,-.91,.63)+.25*glint(a,-2.66,.47)
    glare=glint(a,2.29,.13)+glint(a,-.64,.18)+glint(a,.91,.11)
    g=softnoise(a*24,r*1.35)
    brushed=sin(r*4)*2.5+sin(7.4*r+1.2)*1.3+sin(1.72*r-.4)*1.6+g*4.1
    # The perimeter highlight fits the actual polygon edges.
    d=poly(x,y,20,pi/12)-130*cos(pi/20)
    c=lay(col('888193'),col('d9d4d6'),sat(S+.24*L+.17))
    c+=add([39,41,47],.4*S+.6*glare+.3*glint(a,2.5,.28))
    c+=add([9,15,22],L-.5)+add([24,13,3],glint(a,-1.19,1.02))
    c+=add([1,1,1],brushed)
    c-=add([32,29,41],gauss(r-91,4.5))
    c-=add([23,23,30],gauss(r-123.9,1.1)*.35)
    c-=add([28,29,36],gauss(r-95.8,.54)*.6)
    c+=add([39,39,45],gauss(r-94.7,.57)*.61)
    c+=add([28,29,32],gauss(r-122.6,.55)*.54)
    c+=add([79,79,90],gauss(d+2.24,.82)*(.27+.8*L))
    c=lay(c,lay(col('514c63'),col('f5faff'),L),mask(-d-1.3,.51))
    c=lay(c,lay(col('2b2432'),col('9791a4'),L),mask(-d-.37,.54))
    # Groups of swept drillings; each has a cut rim, a black opening and
    # light on the inner wall. They are wholly part of the texture.
    step=2*pi/5
    for j,(rr,offset,radius) in enumerate([(115,1,4.45),(104,7,3.4),(117,16,4.7),
                  (108,22,3.6),(117,31,4.4),(105,37,3.4),(115,46,4.25),(111,59,4.05)]):
        ph=(a-pi/2-np.deg2rad(offset))/step
        alpha=a-saw(ph)*step
        dx=x-rr*cos(alpha);dy=y-rr*sin(alpha)
        dis=hypot(dx,dy)
        hl=(dy-.48*dx)/(dis+.006)
        c=lay(c,lay(col('fffaf7'),col('585266'),.5+.5*hl),mask(dis-radius-1.1))
        c=lay(c,lay(col('161529'),col('6d7087'),smooth(.3,-.86,hl)),mask(dis-radius))
        c=lay(c,col('1a1b30'),mask(hypot(dx+.62,dy-1.12)-radius+.72)*mask(dis-radius+.54))
    # A dished indigo backplate, under the floating star carrier.
    c=lay(c,lay(col('13162e'),col('fff6f4'),1-L),mask(r-89.5))
    recess=lay(col('0a0c1a'),col('252e52'),gauss(r-77,15)*(.4+.6*glint(a,-1.38,2.31)))
    recess+=add([6,12,25],gauss(r-83,1.8)*(.16+1-L))
    c=lay(c,recess,mask(r-87.8))
    # The star is a tapered web with five rounded seats.
    b=saw((a-pi/2)/step)*step
    t=a-b
    u=r*cos(b);v=r*sin(b)
    xx=x-85*cos(t);yy=y-85*sin(t)
    dot=hypot(xx,yy)
    def web(U,V,R):
        end=U-85
        side=abs(V)-13.6-maximum(85-U,0)*.19-maximum(60-U,0)**2*.018
        shape=minimum(maximum(side,end),hypot(end,V)-13.65)
        h=maximum(1-abs(shape-(R-52))/10,0)
        return minimum(shape,R-52)-h*h*2.5
    h=web(u,v,r)
    c=lay(c,col('0a0b19'),smooth(7,1,h)*.86)
    c=lay(c,col('13131d'),mask(h-1.6))
    h2=web(u+sin(t)*1.37-cos(t)*.55,v+cos(t)*1.37+sin(t)*.55,r+sin(a)*1.37-cos(a)*.55)
    shine=sat(.5+(h2-h)*.38)
    webc=lay(col('252439'),col('6e7085'),.22*L+S*.58+gauss(v-12,11)*.14)
    webc+=add([20,20,25],gauss(h+4,1.28)*shine*.55)
    c=lay(c,lay(col('0c0c16'),col('c5c7d0'),shine**2),mask(h))
    c=lay(c,webc,mask(h+2.3))
    cut=maximum(maximum(abs(v)-6.2-(66-u)*.22,53-u),u-70)
    cut=maximum(cut,(abs(v)-5+abs(u-62)-10)*.73)
    c=lay(c,lay(col('171625'),col('858599'),smooth(66,56,u)),mask(cut-1.3))
    c=lay(c,col('0b0b17'),mask(cut))
    c=lay(c,lay(col('15162e'),col('29304e'),1-L),mask(cut+2.2))
    c-=add([31,29,36],gauss(dot-10,3.2))
    c=lay(c,col('140f18'),mask(dot-10.1))
    c=lay(c,gold_button(xx,yy),mask(dot-8.95))
    # Central bearing. Cool steel, with a single six-flat axle cap.
    c=lay(c,col('11121c'),mask(r-46.8))
    ring=ramp(r,(0,[57,55,65]),(34,[31,30,47]),(35,[19,16,30]),(37,[68,68,83]),
              (39,[53,54,69]),(42,[39,39,57]),(44,[23,21,34]),(45,[84,86,105]),(46,[37,40,54]))
    ring+=add([69,70,82],gauss(r-43.8,1.12)*L+gauss(r-37,1.3)*(1-L)*.67)
    ring+=add([21,23,30],S)
    c=lay(c,ring,mask(r-45.4))
    hexr=poly(x,y,6,.02)
    n=a-saw((a-.02)*3/pi)*pi/3
    facet=.5+.5*sin(n-.35)
    c=lay(c,col('0d0e19'),mask(poly(x-.8,y+1.1,6,.02)-30.4))
    c=lay(c,lay(col('47435b'),col('f4f5f6'),facet),mask(hexr-28.95))
    c=lay(c,lay(col('605b73'),col('fff9ec'),.4*L+.46*facet+.37*S),mask(hexr-25.4))
    c+=add([55,56,56],gauss(hexr-25.6,1)*(.55+.45*sin(a-.31)))
    c-=add([27,23,23],gauss(hexr-28,.77)*.8)
    c=lay(c,lay(col('343044'),col('f0edf3'),1-L),mask(r-21))
    c=lay(c,col('0a0913'),mask(r-19.6))
    c=lay(c,lay(col('26263a'),col('56566a'),smooth(17,-13,y)),mask(r-16.2))
    c+=add([16,19,23],gauss(r-15,.8)*L)
    c+=add([.74,.81,.91],grain(x*1.38,y*1.38))
    return c

def spoke(i,u,v):
    # Evaluate the painted wing in the actual local YZ plane. This keeps
    # the fine curves continuous where the blade changes section.
    x=98+112*u
    y=-28+204*v
    a=i*2*pi/5+np.arctan2(y,x)
    r=hypot(x,y)
    light=.5+.5*sin(a-.45)
    l=x-112
    t=(y-89)*.91
    d=hypot(l,t)
    angle=np.arctan2(t,l)
    angle=np.where(angle>1,angle-2*pi,angle)
    k=(angle+1.61)/2.13
    glow=gauss(angle+.7,.6)*(.6+.4*light)
    c=ramp(d,(0,[6,10,36]),(31,[11,17,61]),(45,[23,50,135]),(58,[27,58,130]),
             (72,[18,34,110]),(82,[18,45,134]),(94,[30,68,180]),(110,[27,54,136]),(117,[14,26,72]))
    c+=add([7,18,45],light-.39)
    c+=add([16,49,75],gauss(d-97,9)*glow)
    c+=add([29,47,78],gauss(d-37,2.7)*(.22+.7*light))
    c+=add([26,59,93],gauss(d-111,2.4)*(.26+.6*light))
    # A trailing crescent of bright metal, slightly off the axis of the casting.
    w=20.5*(1.-sat((k-.21)/.748)**2.23)+.2
    mid=66+2.1*sin(k*4)-4.*k
    z=(d-mid)/w
    spec=gauss(k-.35+.19*cos(a),.2)+.3*gauss(k-.58+.15*cos(a),.043)
    metal=ramp(z,(-1,[64,62,94]),(-.88,[144,141,161]),(-.52,[113,110,137]),(-.06,[147,145,164]),
               (.00,[225,218,231]),(.09,[199,200,211]),(.56,[219,224,237]),(.88,[234,236,248]),(1,[181,186,201]))
    metal+=add([42,44,55],light-.55)
    metal+=add([34,32,29],spec-.21)
    metal+=add([38,37,39],gauss(z-.01,.047)*(.52+spec))
    metal+=add([18,20,29],gauss(z-.85,.067))
    metal+=add([.7,.7,.8],grain(x,y))
    metal+=add([11,9,9],softnoise(d*1.4,6*k)*.25)
    c=lay(c,col('101536'),mask(abs(d-mid)-w-1.8,.71)*smooth(.98,.94,k)*smooth(-.23,-.15,k))
    c=lay(c,metal,mask(abs(d-mid)-w,.61)*smooth(.968,.94,k)*smooth(-.22,-.15,k))
    c+=add([44,89,139],gauss(d-mid-w-3.6,.85)*gauss(k-.59,.2))
    c+=add([18,33,51],gauss(d-mid-w-6,.54)*gauss(k-.48,.17))
    c=lay(c,col('090d22'),.91*gauss(r-116,21)+.76*gauss(r-215,14))
    # Narrow painted facet along each exposed edge. Its reflected colour
    # picks up the sky on one side and blue bounce in the other recess.
    for j,(radii,az) in enumerate([([112,151,176,194,212],[-12,-6.5,-.5,7.5,19]),
                                   ([112,148,175,194,212],[24,23.5,31,41,51])]):
        xx=radii*cos(np.radians(az))
        yy=radii*sin(np.radians(az))
        dist=200.
        for t in range(4):
            dx=xx[t+1]-xx[t]
            dy=yy[t+1]-yy[t]
            wt=sat(((x-xx[t])*dx+(y-yy[t])*dy)/(dx*dx+dy*dy))
            dist=minimum(dist,hypot(x-xx[t]-dx*wt,y-yy[t]-dy*wt))
        shade=(.15+.55*light) if j==0 else (.20+.64*(1-light))
        c=lay(c,col('0b1237'),smooth(5.,.0,dist)*.68)
        c+=add([40,70,121],gauss(dist-3.65,1.08)*shade*gauss(r-165,36))
    return c

def bladewall(i,u,v):
    q=abs(v-.5)*2
    illum=.55+.4*sin((i+u*.4)*pi*.4)
    c=lay(col('0c0d25'),col('202f80'),(.48+.37*q)*(.5+illum*.52))
    c+=add([12,24,59],gauss(q-.81,.35)*(.27+.51*illum))
    c+=add([33,49,84],gauss(q-.94,.044)*(.08+.55*illum))
    return lay(c,col('0a0d20'),.9*gauss(u-.01,.18)+.78*gauss(u-1.,.16))

def motion(a,v):
    # Circumferentially smeared reflection of the five spokes.
    r=212-100*v
    # Correct for the straight chords and the changing arc length with radius.
    # Reconstruct the right and left radial weights of each actual triangle.
    da=pi/10
    t=(a/da)%1
    right=112*t+100*maximum(t-v,0.)
    left=r-right
    a=a-da*t+pi/30+np.arctan2(right*sin(da),left+right*cos(da))
    r=sqrt(r*r-2*left*right*(1-cos(da)))
    v=(212-r)/100
    q=5*(a-.57+.51*sat(v)**.6)
    beam=.5+.5*sin(q)
    h=.5+.5*sin(a-.35)
    c=ramp(v,(0,[12,24,62]),(.12,[32,52,112]),(.22,[51,68,130]),(.36,[74,85,137]),
              (.55,[84,93,141]),(.82,[42,48,84]),(1,[10,14,34]))
    c+=add([26,29,35],h-.43)
    c+=add([78,77,71],(beam**2-.385)*gauss(v-.44,.36))
    c+=add([34,38,43],gauss(v-.4,.26)*glint(a,2.03,.59))
    c+=add([28,34,45],gauss(v-.685,.06)*beam)
    for k in range(13):
        u=arc(a-k*2.32)
        line=.135+.046*k+.046*sin(k*6.4)-u*.018
        c+=add([87,94,108],gauss(v-line,.007+.004*(k%3))*gauss(u,.64))
    c+=add([4,5,7],sin(159*v+2*sin(a))*.55+softnoise(a*2,r*1.16))
    return c

def paint(dst,ss=2):
    # Draw with bleed beyond each chart and filter down once for the game.
    out=np.empty((1024,1024,3),np.float32)
    out[:]=[24,27,43]
    def patch(x,y,w,h,brush,pad=7):
        x1=x-pad; y1=y-pad
        W=w+pad*2; H=h+pad*2
        for row in range(0,H,64):
            last=min(row+64,H)
            u,v=np.meshgrid((np.arange(W*ss)+.5)/ss-pad,(np.arange(row*ss,last*ss)+.5)/ss-pad)
            c=brush(u,v)
            out[y1+row:y1+last,x1:x1+W]=np.clip(c,1,255).reshape(last-row,ss,W,ss,3).mean((1,3))
    for j in range(2):
        patch(8,8+166*j,1008,150,lambda u,v:rubber((j+u/1008)*pi,abs(v-75),np.sign(v-75)))
        patch(8,340+j*132,1008,116,lambda u,v:side((j+u/1008)*pi,v))
    patch(8,610,400,400,lambda u,v:rotor((u-200)*.65,(200-v)*.65))
    patch(426,604,590,52,lambda u,v:cavity(2*pi*u/590,(v-26)*48/26))
    patch(426,672,590,34,lambda u,v:braking_edge(2*pi*u/590-pi/15,v*88/34))
    for i in range(5):
        patch(426+i*121,722,106,114,lambda u,v:spoke(i,u/106,v/114))
        patch(426+i*121,852,106,52,lambda u,v:bladewall(i,u/106,v/52))
    patch(426,920,590,96,lambda u,v:motion(2*pi*u/590,v/96))
    rgb=np.clip(out[::-1]/255,0,1)
    rgba=np.ones((1024,1024,4),np.float32)
    rgba[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    img=bpy.data.images.new('Windbend',1024,1024,alpha=False,float_buffer=True)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    scene=bpy.context.scene
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=98
    scene.render.image_settings.color_mode='RGB'
    scene.render.dither_intensity=0.
    img.save_render(str(Path(dst).resolve()),scene=scene)
    bpy.data.images.remove(img)
