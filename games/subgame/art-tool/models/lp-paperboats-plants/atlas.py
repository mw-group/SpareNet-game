"""Pond plants. The colour work is in display (sRGB) units.
Each little painting has its own coordinate system. Repeat at exactly
the same address for a whorl of petals, a cluster of leaflets, etc.
"""
import numpy as np, bpy, os
from math import pi
from numpy import sin,cos,sqrt,arctan2,abs,exp
rect={'cap':(0,0,400,400),'button':(400,0,200,200),
      'clover':(400,200,200,200),'stipe':(600,0,224,400),
      'back':(824,0,200,200),'lime':(824,200,200,200),
      'leaf':(0,803,116,221),'leafB':(116,803,116,221),
      'gill':(232,933,392,91),'stem':(624,828,400,110),'stalk':(624,938,400,86)}
for i in range(4):
    rect['silk'+str(i)]=(156*i,400,156,209)
    rect['silkB'+str(i)]=(156*i,609,156,194)
    rect['reed'+str(i)]=(624+100*i,400,100,428)
for i in range(3): rect['gold'+str(i)]=(232+130*i,803,130,130)
pad=5.5
def uv(k,u,v):
    x,y,w,h=rect[k]
    return ((x+pad+(w-2*pad)*u)/1024,1-(y+pad+(h-2*pad)*(1-v))/1024)

def clamp(a):
    return np.clip(a,0,1)
def soft(a,b,t):
    r=clamp((t-a)/(b-a))
    return r*r*(3-2*r)
def e(t):return exp(-t*t)
def c(t): return np.asarray(t)[...,None]
def mix(a,b,w):
    return a+(np.array(b)-a)*c(clamp(w))
def ramp(v,*pts):
    col=np.array(pts[0][1],dtype=float)
    for (t,_),(end,hue) in zip(pts,pts[1:]):col=mix(col,hue,soft(t,end,v))
    return col
def noise(x,y,s=0):
    # continuous value noise, including off the canvas
    def val(i,j):
        n=sin(127.1*i+311.7*j+87.7*s)*43758.5453
        return 2*(n-np.floor(n)) - 1
    i,j=np.floor(x),np.floor(y)
    a,b=soft(0,1,x-i),soft(0,1,y-j)
    return ((1-a)*val(i,j)+a*val(i+1,j))*(1-b)+((1-a)*val(i,j+1)+a*val(i+1,j+1))*b
def fleck(im,x,y,x0,y0,w,h,color,opacity=1,slope=0):
    dx,dy=x-x0,y-y0
    r=((dx+slope*dy)/w)**2+((dy-slope*dx)/h)**2
    im+=c(opacity*soft(1.32,.45,r))*(color-im)
def paint(k,x,y):
    if k in ('cap','button'):return cap(x*2-1,y*2-1,k=='button')
    if k=='stipe':return stipe(x,y)
    if k=='gill':return gill(x,y)
    if k.startswith('reed'):return reed(x*2-1,y,int(k[-1]))
    if k.startswith('leaf'):return leaf(x*2-1,y,k=='leafB')
    if k in ('stem','stalk'):return stem(y,x,k=='stalk')
    if k in ('clover','lime','back'):return trefoil(x*2-1,y,k)
    if k.startswith('silk'):return silk(x*2-1,y,int(k[-1]),'B' in k)
    if k.startswith('gold'):return gold(x*2-1,y*2-1,int(k[-1]))
def bake():
    page=np.zeros((1024,1024,4),dtype=np.float32)
    page[:,:,3]=1
    for k,(l,t,w,h) in rect.items():
        y,x=np.mgrid[0:h,0:w]
        u,v=(x+.5-pad)/(w-2*pad),1-(y+.5-pad)/(h-2*pad)
        col=paint(k,u,v)
        if col is None:col=np.full((h,w,3),[110,153,34])
        # Broken stipple in the last glaze
        tooth=2.2*noise(x*.36,y*.36)+1.6*noise(x*.8,y*.8,1)+1.9*noise(x*.16,y*.16,3)
        page[t:t+h,l:l+w,:3]=clamp((col+c(tooth))/255)
    im=bpy.data.images.new('Garden paint',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(page[::-1]).ravel())
    im.file_format='JPEG'
    im.filepath_raw=os.path.abspath('tmp/garden.jpg')
    im.save(quality=97)
    bpy.data.images.remove(im)

def cap(x,y,bud):
    r=sqrt(x*x+y*y)
    a=arctan2(y,x)
    n=noise(x*6,y*6,1)
    marks=noise(x*22,y*22)+.6*noise(x*45,y*45,2)
    rr=r+.008*n+.003*marks
    l=-x*.72-y*.5
    d=sqrt((x+.28)**2+(y+.32)**2)
    val=clamp(.98-abs(rr)**1.52*.88+l*.36+.027*n+.012*marks)
    im=ramp(val,(0,(149,17,43)),(.27,(201,29,38)),(.63,(236,47,36)),(.91,(255,77,34)),(1,(255,95,37)))
    if bud:im=mix(im,[255,152,103],.28+val*.11)
    # painted bounce and rolled edge
    im+=c(e((rr-.79)/.112)*(1-.75*l))*[21,11,3]
    im+=c(e((rr-.862)/.035)*(.79+.21*sin(a*7+n)))*[34,29,17]
    im=mix(im,(117,19,28) if not bud else (174,53,40),soft(.877,1.,rr))
    im+=c(e((rr-.934)/.020))*[9,2,1]
    im+=c((e(d/.245)*.62+e(d/.12)*.38)*(1+.09*marks))*[16,60,31]
    im+=c(4*marks+4*n+2*noise(8*a,70*r))*[1,.77,.62]
    rng=np.random.default_rng(75+int(bud))
    for i in range(105 if not bud else 40):
        th=rng.uniform(0,2*pi)
        rad=rng.uniform(.14,.845)
        s=rng.uniform(.005,.023)*(1.5 if bud else 1.)
        fleck(im,x,y,rad*cos(th),rad*sin(th),s,s*.72,[255,174,78],rng.uniform(.14,.45),rng.uniform(-.8,.8))
    if not bud:
        # Irregular ivory scales, with reflected red on the lip and a contact shadow
        spots=[(.139,.076,.142),(-.42,.22,.145),(.3,.53,.126),(.52,-.12,.146),
               (-.055,-.49,.11),(-.56,-.32,.125),(-.78,-.015,.082),
               (-.38,.64,.084),(.011,.765,.066),(.636,.354,.09),
               (.505,-.57,.083),(.082,-.767,.068),(-.331,-.65,.079),(-.18,.416,.063)]
        for i,(px,py,s) in enumerate(spots):
            rho=np.hypot(px,py)
            rx,ry=px/rho,py/rho
            dx=(x-px)/s
            dy=(y-py)/s
            tx=(dx*rx+dy*ry)*(1+rho*rho*.6)
            ty=(dy*rx-dx*ry)*(.95+.08*sin(i*3))
            th=arctan2(ty,tx)
            w=.065*sin(3*th+i*7)+.045*sin(5*th+i)+.024*sin(7*th+2*i)+.018*marks
            dist=sqrt(tx*tx+ty*ty)+w
            shadow=sqrt((tx-(.094*(rx+ry)+.205*rho))**2+(ty-.134*(rx-ry))**2)+w
            im=mix(im,[89,5,24],.38*e(shadow/1.09)**.6+.30*e((shadow-.95)/.18))
            level=clamp(1.05-dist**2*.57-.318*(dx+dy)-.13*rho-.40*rho*tx+n*.044+marks*.02)
            spot=ramp(level,(0,(214,124,82)),(.36,(250,194,138)),(.67,(255,227,185)),(1,(255,249,225)))
            spot+=c(14*e((dist-.82)/.092)+marks*2.8)*[.6,.86,1]
            im=mix(im,spot,soft(1.055,.929,dist))
    for dx,dy,s in [(-.323,-.354,.055),(-.26,-.368,.019),(-.38,-.29,.022)]:
        fleck(im,x,y,dx,dy,s*.69,s,[255,241,173],.7,.81)
    return im
def gill(x,v):
    a=x*2*pi
    z=v+.008*sin(7*a)
    t=38*a+.58*sin(12*a)+.61*sin(7*a+5*z)+.38*sin(3*a-4*z)
    f=cos(t)*.5+.5
    split=soft(.25,.71,z+.18*sin(17*a))
    light=(.19+.8*abs(sin(clamp(z)**.77*pi))**.85)*(.85+.16*sin(a*4+sin(a*11)))
    ripple=.83*f**.54+.28*split*cos(2*t+.68)
    val=clamp(.15+light*(.34+.51*ripple+.095*sin(t+.53))+.023*noise(x*115,z*6))
    im=ramp(val,(0,(103,37,28)),(.3,(155,70,40)),(.52,(200,117,68)),(.82,(248,181,107)),(1,(255,217,151)))
    im+=c(light*17*e((f-.91)/.087))*[1,.94,.75]
    return mix(im,[111,26,22],soft(.86,1.02,z))
def stipe(x,y):
    a=x*2*pi
    u=x+.006*sin(a*5+y*5)+.002*sin(a*13-8*y)
    grain=(noise(58*u,3*y)+.56*noise(136*u,6*y)+.35*noise(172*u,9*y))
    n=noise(14*u,y*4,4)
    key=cos(a+2.24)
    light=clamp(.71+.245*key+.06*cos(3*a-.4)-.35*e((y-.08)/.25)-.6*soft(.55,1,y)+.035*n+.024*grain)
    im=ramp(light,(0,(114,50,46)),(.22,(173,96,67)),(.42,(202,139,96)),(.67,(241,191,133)),(.89,(255,225,178)),(1,(255,244,208)))
    im+=c(6*grain+3*n+7*cos(a*8+1)*e((y-.35)/.38))*[.6,1,1.05]
    im+=c(e((y-.41)/.19)*e((key-.98)/.21))*[10,11,10]
    rng=np.random.default_rng(27)
    for i in range(112):
        u,v=rng.random(),rng.uniform(.18,.95)
        fleck(im,x,y,u,v,rng.uniform(.0017,.0065),rng.uniform(.006,.034),[255,250,195] if i%3 else [140,50,30],rng.uniform(.10,.31),.05*sin(u*34))
    return im

def reed(x,y,k):
    t=clamp(y)
    a=abs(x)
    stripe=x+.037*sin(8*y+k*1.8)+.018*sin(16*y+2*k)
    grain=noise(stripe*14,6*y,k)+.54*noise(32*stripe,11*y,k+1)
    patch=noise(stripe*4,5*y+k,6)
    ridge=.095*e((a-.16)/.24)-.083*e((a-.91)/.22)
    s=1 if k in [0,2] else -1
    light=clamp(.043+.68*t+.116*sin(pi*t)+ridge+.075*x*s+.038*grain+.042*patch+
                .20*e((y-.79-.066*x+.06*k)/.093)*(.67+.41*x*s)+[.026,-.078,.081,-.156][k])
    im=ramp(light,(0,(20,79,48)),(.19,(35,113,48)),(.42,(66,151,36)),(.673,(119,188,34)),(.85,(174,212,29)),(1,(227,238,75)))
    if k in [1,3]:im+=c(.5+.5*cos(y*6))*[-8,2,11]
    im+=c((2.6*grain+6*patch+5*sin(stripe*14.3)))*[1,.7,.5]
    # valley shadow, then the sharp little bevel on the rib
    im+=c((.38+t*.81)*(-34*e((x+.096*s)/.107)+27*e(x/.041)
             +15*e((x-.047*s)/.17)+56*e((a-.955)/.058)-17*e((a-.866)/.052)))*[1,.75,.32]
    im+=c(soft(.74,.99,y)*(.88+.12*grain))*[23,12,2]
    rng=np.random.default_rng(30+k)
    for i in range(22):
        cx,cy=rng.choice([-1,1])*rng.uniform(.12,.91),rng.uniform(.21,.86)
        fleck(im,x,y,cx,cy,rng.uniform(.009,.047),rng.uniform(.006,.046),[255,249,112] if i%4 else [4,69,35],rng.uniform(.095,.29),.002)
    for cx,cy,s in [(.45,.72-.06*k,.073),(.27,.744-.06*k,.046),(-.36,.497+.029*k,.059),(-.47,.496+.029*k,.028)]:
        fleck(im,x,y,cx,cy,s,.13*s,[255,252,156],.57)
    return im

def stem(u,v,clover):
    a=u*2*pi
    x=u+.012*sin(a*4+7*v)+.006*sin(v*12+u*6*pi)
    strand=noise(26*x,4*v)+.56*noise(53*x,11*v,5)
    d=cos(a+2.21-.38*sin(v*10))
    val=clamp(.393+.208*d+.093*cos(a*3-.83+1.07*sin(v*8))+.045*cos(6*a+.82)+.041*strand-.37*soft(.26,0,v)+.092*sin(v*5-1.2)-.28*soft(.854,1,v))
    im=ramp(val,(0,(18,69,40)),(.22,(38,106,32)),(.5,(93,156,18)),(.75,(160,201,32)),(1,(211,225,60)))
    im+=c(4*strand+21*e((d-.92)/.098)*soft(.2,.48,v))*[1,.74,.44]
    if clover:im+=np.array([-9,4,12])
    return im

def trefoil(x,y,k):
    # heart shaped leaflets with a pale water mark
    a=abs(x)
    q=y-.21*a
    t=y+.046*a
    w=np.interp(y,[.0,.07,.313,.534,.752,.922,1],[.035,.222,.676,.953,1,.839,.507])
    dist=np.minimum((w-a)*.64,np.interp(a,[0,.199,.507,.839,1],[.842,.966,1,.922,.752])-y)
    n=noise(7*x,9*y,2)
    strand=noise(35*(a-.39*y-.21*y*y),6*y,1)
    light=.21+.54*y+.16*e((a-.51)/.32)+.056*strand+.051*n-.19*e(a/.13)-.32*e((dist-.019)/.073)-.17*x
    if k=='lime':light+=.098
    if k=='back':light=light*.57+.013
    im=ramp(light,(0,(5,79,55)),(.25,(20,112,51)),(.59,(57,159,42)),(.86,(118,190,29)),(1.13,(178,217,32)))
    im+=c(n*3+strand*3+sin(16*a-9*y)*4)*[1,.58,.35]
    # growth lines arch up towards edge
    for z in [.14,.282,.443,.60,.719]:
        d=y-z-(.34*a+.112*a*a)
        im+=c((17*e((d+.009)/.016)-13*e((d-.014)/.018))*soft(.89,.08,a))*[.83,1,.48]
    if k!='back':
        d=y-.462-.296*a+.118*a*a+.013*n+.007*strand
        mark=soft(.097,.076,abs(d)+.062*a**2)*soft(.80,.722,a)*soft(.296,.43,y)
        band=mix([138,192,26],[222,239,65],.4+.51*e((a-.42)/.34)-.17*x+.07*n+.06*strand)
        im=mix(im,band,.84*mark)
        im+=c(soft(.64,.96,y)*e((a-.62)/.342))*[17,18,11]
    im+=c((29*e((dist-.022)/.015)+11*e((dist-.056)/.042))*soft(.12,.56,y))*[1,.93,.3]
    im+=c((37*e(a/.025)-18*e((a-.048)/.037))*soft(.053,.22,y))*[1,.83,.17]
    im=mix(im,[18,81,42],soft(.24,.014,y)*.88)
    if k!='back':
        for u,v,s in [(-.65,.82,.044),(-.57,.87,.022),(.648,.676,.024),(-.31,.287,.021)]:
            fleck(im,x,y,u,v,s,s*.46,[248,248,150],.75,.14)
    return im

def leaf(x,y,back):
    a=abs(x)
    edge=np.interp(y,[0,.187,.409,.666,.842,1],[.185,.626,1,.925,.626,.0])
    q=a/np.maximum(.18,edge)
    n=noise((x-.62*y)*6,7*y,1)
    strand=noise((a-.8*y)*33,15*y,1)
    light=clamp(.26+.5*y+.12*e((a-.28)/.3)+.19*e((y-.68+.14*x)/.195)
                -.22*x-.24*q**3+.034*n+.036*strand-.25*soft(.335,.0,y))
    if back:light*=.69
    im=ramp(light,(0,(14,74,39)),(.26,(43,117,28)),(.55,(92,160,21)),(.77,(145,193,22)),(1,(191,221,41)))
    im+=c(5*n+2*strand+5*cos(q*19+y*8))*[1,.87,.78]
    for i in range(4):
        start=.118+i*.172
        d=y-start-(.19*a+.039*sin(a*3.6)+.064*a*a+.074*i*a)
        im+=c((35*e((d+.012)/.013)-38*e((d-.014)/.022)+16*e(d/.044))*soft(1,.6,q))*[1,.78,.23]
    im+=c((37*e((q-.954)/.044)-23*e((q-.826)/.053))*soft(.02,.34,y))*[1,.75,.42]
    width=.084-.053*y
    im+=c(-42*e((x-width)/.06)+21*e((x+width)/.076))*[1,.69,.39]
    vein=mix([137,172,27],[245,241,84],.36+.63*y-.21*x/width+.068*strand)
    im=mix(im,vein,soft(width+.025,width-.009,a)*(.68 if back else .94))
    for px,py,s in [(-.61,.485,.039),(-.475,.497,.022),(.38,.77,.026),(.716,.581,.021)]:
        fleck(im,x,y,px,py,s,s*.53,[253,246,129],.62)
    return im
def silk(x,y,k,back):
    # Petal form, velvety radial strokes and tinted light passing through the rim
    a=abs(x)
    edge=np.interp(y,[0,.19,.394,.638,.861,.96,1],[.36,.63,.821,1,.727,.396,.0])
    tip=np.interp(a,[0,.396,.727,1],[1,.96,.861,.638])
    dist=np.minimum(.64*(edge-a),tip-y)
    u=x/(.58+.6*y)+.023*sin(6*y+2*x)
    line=noise(22*u,y*4.5,k+1)
    grain=noise(61*u,9*y,1)+.5*noise(87*u,16*y)
    stroke=noise(9*u,y*3,2)+.2*noise(14*u,y*6,4)
    v=y+.021*stroke+.009*line
    light=.154+.643*soft(.014,.697,v)+.145*e((a-.45)/.37)+.054*stroke+.028*line+.016*grain
    light-=.248*e((np.maximum(0,dist))/.071)+.095*x+.16*e((a/.122))*(1-y)
    light+=.15*e((y-.71+.064*x)/.133)
    light-=.062*e((y/.161))
    if back:light=light*.727-.03+.064*y
    hues=[[(103,62,88),(173,142,165),(220,202,213),(255,240,218),(255,253,240)],
          [(132,32,83),(194,69,122),(238,124,169),(255,179,203),(255,221,217)],
          [(68,37,102),(105,72,162),(152,117,208),(192,164,246),(233,217,255)],
          [(148,55,13),(211,100,17),(255,170,19),(255,219,49),(255,244,126)]][k]
    im=ramp(light,*zip([0,.254,.557,.8,1.04],hues))
    # Warm thin light on the scalloped lobe
    rim=[[255,174,131],[255,117,113],[255,159,210],[255,135,25]][k]
    im=mix(im,rim,.47*e((dist-.014)/.06)*soft(.44,.9,y))
    im+=c(26*e((dist-.028)/.014)*soft(.34,.83,y))*[1,.79,.5]
    im+=c((stroke*2.3+grain*1.84+line*2.45)+11*e((x+.08)/.06)*e((y-.49)/.36))*[.61,.83,.94]
    # Pollen crumbs caught in the folds
    if not back:
        im=mix(im,[255,156,48],soft(.40,.015,y)*e((x/.57))*.31)
        for px,py,s in [(-.48,.351,.024),(-.33,.323,.049),(.32,.252,.032),(.44,.29,.018),(-.46,.447,.023),(.19,.179,.037)]:
            fleck(im,x,y,px,py,s,s*.61,[255,198,53],.91)
    else:
        # Sepal narrows to a point on the underside of each petal
        r=abs(x+.025*sin(y*9))
        w=np.interp(y,[0,.21,.331,.46,.563],[.78,.59,.49,.267,.0])
        im=mix(im,[79,36,68],.36*soft(.21,.016,r-w)*soft(.67,.484,y))
        f=.11+.89*y+.184*e((r/.366))+.064*stroke-.32*r
        bract=ramp(f,(0,(12,65,35)),(.31,(45,105,17)),(.52,(95,148,16)),(.8,(168,204,31)))
        bract+=c(42*e((r/.062))+17*e((r-w+.035)/.026)+5*line)*[1,.79,.33]
        im=mix(im,bract,soft(.019,-.015,r-w)*soft(.577,.54,y))
    return im

def gold(x,y,k):
    # Spiralling florets rather than a uniform bump texture
    r=sqrt(x*x+y*y)
    rng=np.random.default_rng(23)
    z=np.ones_like(x)*-1e3
    for i in range(107):
        a=i*2.39996
        rho=.109*sqrt(i)
        px=rho*cos(a)
        py=rho*sin(a)
        u,v=x-px,y-py
        radii=.118*rng.uniform(.88,1.09)
        d2=(u*u+v*v)/radii**2
        z=np.maximum(z,1.-d2+rng.uniform(-.18,.18))
    dy,dx=np.gradient(z)
    n=noise(x*18,y*18,5)
    light=clamp(.91-.47*r*r-.19*(x+y)+.026*n+.025*noise(6*x,6*y)+.179*(z-.55)-.49*(dx-dy))
    pal=[[(148,53,12),(210,94,6),(253,157,4),(255,201,8),(255,236,82)],
         [(178,79,13),(236,128,1),(255,187,12),(255,222,32),(255,248,118)],
         [(88,27,23),(138,46,13),(192,76,8),(235,121,6),(255,188,30)]][k]
    im=ramp(light,*zip([0,.29,.60,.86,1],pal))
    im+=c(32*e((z-.84)/.19)+4*n)*[1,.86,.45]
    im=mix(im,[130,53,12],soft(.83,1,r)*.64)
    return im
