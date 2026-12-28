"""UV paintings. Colours are authored in sRGB. One continuous canvas per tailored panel."""
import numpy as np
from numpy import sin,cos,pi,sqrt,exp,abs,maximum,minimum
from form import rect
def sat(x):return np.clip(x,0,1)
def smooth(x):
    x=sat(x);return x*x*(3-2*x)
def ramp(x,l,h):return smooth((x-l)/(h-l))
def blur(x,w):return exp(-(x/w)**2)
def spot(x,y,w,h):return exp(-((x/w)**2+(y/h)**2))
def ell(x,y,w,h):return sqrt((x/w)**2+(y/h)**2)
def c(col):
    if isinstance(col,str):return np.array(list(bytes.fromhex(col)),np.float32)
    return np.asarray(col,np.float32)
def mix(a,b,w):
    return c(a)+(c(b)-c(a))*sat(w)[...,None]
def base(a):
    global C
    C=np.zeros((*u.shape,3),np.float32)+c(a)
def ink(col,mask):
    global C
    C=mix(C,col,mask)
def light(col,strength):
    global C
    C+=c(col)*strength[...,None]
def dot(x,y,w,h,col,f=.12,a=1):
    ink(col,ramp(ell(x,y,w,h),1+f,1-f)*a)
def line(x,y,x0,y0,x1,y1,w):
    dx=x1-x0;dy=y1-y0
    t=sat(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy))
    return np.hypot(x-x0-t*dx,y-y0-t*dy)-w
def fract(t):return t-np.floor(t)
def sw(x):return sin(2*pi*x)
def cw(x):return cos(2*pi*x)
def drawface():
    x=(u-.5)*.58;z=v*.49+.921
    X=abs(x)
    # warmth of the reflected light around the chin
    base('ba6344')
    ink('ea945f',.94*spot(x,z-1.14,.284,.194))
    light([25,31,20],spot(x,z-1.16,.216,.167))
    light([19,17,9],spot(x,z-1.015,.112,.05))
    light([20,10,6],blur(z-.964,.019)*blur(x,.205))
    light([-46,-41,-24],ramp(X,.214,.289))
    a=abs((x-.049)/np.where(x<.049,.33,.235))
    roof=1.412-.108*maximum(0,sin(a*2.38))**.82+.01*np.sign(x-.049)*a
    ink('83362c',.75*ramp(z-roof,-.08,.02))
    light([-29,-22,-13],blur(z-roof+.016,.023))
    light([-36,-31,-20],ramp(z,1.02,.936)*ramp(X,.07,.26))
    # sunburnt, dappled cheeks
    a=X-.181;b=z-1.073-.15*a
    ink('ee5b43',.65*spot(a,b,.087,.068))
    dot(a,b,.061,.05,'f5674d',.19,.52)
    dot(a+.017,b-.021,.012,.004,'ffc592',.4,.6)
    for i in range(4):
        t=a+.014-i*.01-.27*b
        ink('ffbd80',blur(t,.0023)*blur(b+.007,.013)*.45)
    # painted occlusion behind the spectacle rims
    d=ell(X-.13,z-1.149,.106,.108)-1
    ink('873035',.27*blur(d,.163))
    ink('53202a',.13*blur(d+.025,.072))
    ink('872f26',spot(x,z-1.151,.037,.018)*.56)
    # lashes and eye whites
    q=X-.12;h=z-1.161-q*.105
    ink('b64835',spot(q,h-.032,.079,.061)*.70)
    D=ell(q,h,.066*(1+.061*np.tanh(h*41)),.074)
    ink('ffe2ae',blur(D-1,.08)*.69)
    ink('782f27',blur(D-1.09,.12)*ramp(h,-.02,.067)*.75)
    outer=ell(q,h-.006,.069,.078)
    ink('341627',ramp(outer,1.02,.978)*ramp(h,-.056,.006))
    flick=(h-.027-(q-.066)*.47-28*(q-.066)**2)
    ink('361623',ramp(abs(flick),.013-(q-.066)*.4,.009-(q-.066)*.4)*ramp(q,.051,.063)*ramp(q,.091,.086))
    ink(mix('fff1cb','ffffed',ramp(h,-.074,-.034)),ramp(D,1.016,.973))
    ink('c58c89',ramp(h,.025,.08)*ramp(D,1,.97))
    # ink line iris, reflected sky and two catch lights
    xx=q+.009;hh=h+.001
    ir=ell(xx,hh,.049,.071)
    ink('24172b',ramp(ir,1.028,.991))
    ink(mix('8762ae','29204e',ramp(hh,-.068,.021)),ramp(ir,.94,.865))
    light([19,14,24],blur(ir-.76,.095)*ramp(hh,-.003,-.047))
    light([18,20,33],spot(xx-.009,hh+.05,.023,.012))
    dot(xx,hh-.009,.033,.052,'191429',.07)
    ink('514675',ramp(hh,.007,.019)*ramp(ir,.98,.9)*.68)
    ink('1d1429',ramp(hh,.016,.06)*ramp(ir,.98,.93)*.57)
    dot(x-np.sign(x)*.111+.014,hh-.029,.0125,.0154,'fffdef',.105)
    dot(x-np.sign(x)*.111-.019,hh+.037,.0056,.006,'fffbea',.23)
    dot(x-np.sign(x)*.111-.008,hh+.049,.0034,.003,'f8d6e1',.38,.85)
    # soft expressive eyebrows
    t=(X-.106)/.045
    b=z-1.294+.012*t*t+.003*t
    de=ell(t,b,1.02,.011-.003*np.clip(t,-1,1))
    ink('823824',blur(de,.99))
    ink('50231d',ramp(de,1.12,.88))
    light([58,32,21],blur(b-.003,.004)*ramp(abs(t),1,.6))
    # nose
    a=z-1.111
    ink('99412a',spot(x,a+.015,.031,.011)*.82)
    dot(x,a,.029,.023,'d97048',.34)
    ink('ffae66',spot(x,a-.008,.023,.016)*.94)
    dot(x+.007,a-.009,.008,.0037,'ffdf9e',.38)
    dot(X-.015,a+.008,.004,.0029,'9c402d',.6,.72)
    # freckles
    for i,(px,pz,r) in enumerate([(.022,1.146,.0026),(.037,1.121,.0035),(.055,1.103,.0038),(.084,1.094,.0025),(.091,1.076,.0037),(.148,1.089,.0024),(.207,1.096,.0035),(.223,1.08,.0031),(.068,1.121,.0024)]):
        dot(X-px,z-pz+.004*sin(x*34+i),r,r,'9e462d',.39,.85)
    # smile
    t=x/.052
    up=1.043+.009*t**2
    lo=1.002+.048*t**2
    ink('9f4228',spot(x,z-1.022,.054,.028)*.54)
    ink('ffbf85',blur(z-lo+.004,.004)*ramp(abs(t),.85,.54))
    mouth=minimum(up-z,z-lo)
    ink(mix('8d2d34','471522',ramp(z,1.012,1.045)),ramp(mouth,-.002,.001))
    dot(x,z-1.016,.032,.011,'fa7669',.16)
    ink('ffbf86',ramp(mouth,.003,.007)*ramp(z,1.034,1.039)*ramp(abs(t),.84,.62))
    ink('fff7d5',ramp(mouth,.004,.006)*ramp(z,1.036,1.039)*ramp(abs(t),.69,.6))
    ink('6b2320',blur(z-up,.0036)*ramp(X,.056,.047))
    dot(X-.051,z-1.052,.0056,.0048,'702424',.23)
def hair(st,flow,shine,mask,top):
    # paint interrupted clusters, each tapered along its lock
    q=st+.011*sw(1.2*st+flow*.7)+.006*sw(3*st+.7*flow)
    strand=(sw(11*q+.16*sw(st*3))+.7*sw(19*q+.4)+.53*sw(31*q+.03*sw(flow*4))+.38*sw(47*q))
    core=(.5-.5*cw(st))**.45
    base('321921')
    light([26,11,7],core)
    light([24,10,5],sw(st*.5+.8)*.25+.45)
    light([30,15,10],core*mask)
    light([10,5,3],sw(4*st+.1*sw(flow*2))*mask*.4)
    light([53,31,16],shine*core)
    light([30,21,11],shine**4*blur(fract(st)-.59,.21))
    light([7,4,2],strand*(.28+.55*mask+shine))
    light([-17,-8,-5],blur(fract(st+.5)-.5,.064))
    light([-17,-9,-5],top)
def drawbob():
    p=minimum(u,1-u)*28
    ss=np.interp(p,[0,.68,1.64,2.54,3.97,5.05,6.6,8.17,9.87,11.95,14],[0,.02,.43,.73,1,1.17,1.6,2,2.5,3,3.5])
    fl=v+.037*sw(ss-.3)*sin(v*pi)
    st=ss+.124*sin(2*pi*(v-.48))*sin(pi*v)*sin(pi*ss/3.5)+.053*sw(ss+.1)*sw(v+.2)
    shine=blur(fl-.49-.051*cw(ss*.5),.131)+.28*blur(fl-.23,.05)
    hair(st,fl,shine,ramp(v,.04,.44)*ramp(v,.91,.59),ramp(v,.67,.95))
    light([-25,-10,-3],ramp(p,1.9,.08))
    light([-16,-7,-3],ramp(v,.22,.055))
    light([10,6,4],blur(fl-.50-.045*cw(ss*.52),.057)*blur(fract(st)-.46,.24))
    light([16,10,5],blur(fl-.49-.045*cw(ss*.52),.13)*blur(fract(st)-.44,.023))
    d=ell(p-4,v-.433,.69,.075)
    ink('3c1c1e',ramp(d,1.69,.9)*.91)
    ink('a24b32',ramp(d,1.12,.81))
def drawbang():
    p=(u-.551)/np.where(u<.551,.551,.449)
    q=abs(p)
    st=.025+.88*v**.84+.21*q+.068*sw(q-.18)+.072*cw(.65*q+.3*v)
    shine=blur(q-.55-.16*v,.233)*blur(v-.44,.28)
    hair(st,q,shine,ramp(v,0,.41),ramp(v,.55,.93))
    light([-34,-17,-10],ramp(v,.46,.03))
    light([-29,-12,-6],ramp(q,.21,.01)+ramp(q,.85,1))
    light([19,10,7],blur(v-.206+.03*cw(q),.03))
    light([20,10,4],blur(v-.427+.044*cw(q),.067)*blur(q-.51,.32))
    light([11,7,5],blur(v-.31+.071*cw(q),.017)*blur(q-.44,.24))
def drawframe():
    t=u-.025
    g=(cw(v-.1)+.74*sw(13*t+.18*sw(v))+.71*cw(7*t+.06*sw(v+u))+.5*cw(18*t)+.26*sw(v*3+t*14))
    base('351722')
    light([49,24,12],ramp(v,.45,.16)*ramp(v,1,.72))
    light([62,30,11],ramp(g,.33,2.25))
    light([40,23,10],blur(v-.823,.081))
    light([151,117,59],blur(v-.886,.025)*(.22+.78*ramp(sw(t*4+.45),.5,.96)))
    light([96,62,36],blur(v-.613,.1)*ramp(cw(t*2-.22),.54,.93))
def drawtrim():
    a=np.where(v>.5,(v-.61)/.39,v/.39)
    base('8e4226')
    light([137,107,51],ramp(u,.25,.16)+.5)
    light([75,76,70],blur(a-.76,.17))
    light([45,64,62],blur(u-.1,.03))
    ink('49201a',ramp(u,.86,.9))
    light([91,47,23],blur(u-.977,.025))
    light([82,67,39],blur(v-.51,.22)*blur(u-.974,.01))
def drawhat():
    # spiral coiled braid: teeth alternating with the tightly sewn ridge
    rings=np.interp(v,[0,.162,.211,.451,.61,.734,.84,.93,1],[0,5.5,7,13,13,16.25,19.5,23,27])
    f=fract(rings+.045*sw(u*17)+.025*sw(u*49+v*2))
    tube=sin(f*pi)**.39
    weft=cw(86*u+.29*abs(f-.48)*2+.077*sw(27*u+v*5)+.13*rings)
    base('dda361')
    light([29,34,38],tube)
    light([16,23,28],blur(f-.72,.17))
    light([4,8,11],weft*tube)
    light([-4,-7,-9],blur(weft+.99,.56))
    light([16,34,43],ramp(v,.14,.229))
    light([-49,-51,-34],ramp(v,.166,.025))
    light([-26,-34,-24],blur(v-.457,.038))
    light([-17,-28,-35],blur(v-.62,.017))
    light([15,14,13],blur(v-.189,.014))
    light([-37,-37,-31],ramp(v,.34,.439)*ramp(v,.69,.54)*ramp(abs(u-.5),.38,.438))
    mask=ramp(v,.449,.46)*ramp(v,.61,.598)
    p=(v-.454)/.15
    ribbon=mix('451e1a','82432d',blur(p-.56,.39)*(.76+.14*sw(u*7)))
    ink(ribbon,mask)
    light([40,21,11],mask*(blur(p-.89,.04)+.6*blur(p-.16,.04)))
    light([8,6,3],mask*sw(u*197+sw(v*3)))
    light([-22,-10,-8],ramp(abs(u-.5),.385,.422)*mask)
def drawbow():
    x=abs(u-.5)
    h=v-.5
    base('421b1c')
    light([68,31,16],blur(h,.226)*ramp(x,.063,.28))
    light([52,28,17],blur(h-.13,.06)*ramp(x,.061,.27))
    light([-48,-20,-10],blur(h+.035-.06*sw(x*1.1),.062)*blur(x-.169,.15))
    light([23,14,9],blur(h+.12,.035)*blur(x-.18,.14))
    light([6,3,2],sw(v*49+.12*sw(u*2)))
    ink(mix('36131a','934c2e',blur(h,.25)*ramp(x,.063,.041)),ramp(x,.068,.059))
    light([51,27,19],blur(x-.036,.008)*blur(h,.22))
    light([21,9,6],blur(x-.467,.012)*blur(h,.19))
def earpanel():
    x=u-.5;y=v-.5
    d=ell(x,y,.445,.457)
    base('4b2320')
    ink('b95937',ramp(d,1,.86))
    light([52,47,33],blur(d-.678,.243))
    light([28,31,21],blur(d-.701,.14)*ramp(y,-.12,.25))
    ink('913b2e',ramp(d,.568,.296))
    dot(x+.059,y+.086,.128,.159,'cd5d40',.35)
def drawunder():
    base('93472e')
    light([57,28,21],ramp(v,0,1))
    ink('362024',ramp(abs(u-.5),.162,.215)*ramp(v,.2,.72))
def woven():
    light([2.8,3,3],sw(U*.49+sw(V*.5)*.13)+sw(V*.36+U*.15))
def detail(x,w,s=1):
    return ramp(abs(x),w+s,w-s)
def trim(z,t,which=1):
    light([-21,-34,-26],blur(z+2,2.3))
    ink('feb656',detail(z,1.55,.49))
    ink('ffe899',detail(z-.6,.86,.51))
    if which:
        m=ramp(cw(t),-.67,-.1)
        light([-25,-57,-48],blur(z-4,1.39)*m)
        ink('ffdf92',m*detail(z-4.7,.75,.47))
def flower(x,y,s):
    x=x/s;y=y/s
    r=sqrt(x*x+y*y)
    p=fract(np.arctan2(x,y)/2/pi*7+.51)-.5
    leaf=ell(p*2,r-6,.895,5.2)
    ink('113636',blur(r,11.8)*.68)
    ink('19544b',ramp(leaf,1.52,.95))
    ink('efa14f',ramp(leaf,1.15,.92))
    ink('fff6cd',ramp(leaf,1,.55))
    light([22,16,9],blur(p,.102)*blur(r-7,2.9))
    dot(x,y,4.8,4.9,'af5e24')
    dot(x,y,4.15,4.05,'ffb72d')
    dot(x+.64,y-.7,3.1,2.7,'ffdb58')
    dot(x+1.22,y-1.3,1.7,1.22,'fffaca')
def sprig(x,y):
    p=abs(x)
    z=y-((p-8)*.50-7)
    ink('245444',ramp(abs(z+1.2),3,.4)*ramp(p,36,29))
    ink('ffce65',ramp(abs(z),1.8,.45)*ramp(p,36,30))
    ink('fff4be',ramp(abs(z-.33),.95,.25)*ramp(p,36,30))
    for dx,dy,an,l in [(17,2.7,2.02,6.1),(20,-8,.07,6.9),(31,-2.7,.19,6.6),(34,8.4,.72,7.1),(25,7.8,1.84,5)]:
        q=p-dx;h=y-dy
        a=q*cos(an)+h*sin(an);b=q*sin(an)-h*cos(an)
        d=ell(a,b,l,2.94)
        ink('184344',ramp(d,1.8,1)*.77)
        ink('ed912d',ramp(d,1.17,.87))
        ink('ffd258',ramp(d,.94,.52))
        light([35,31,64],blur(b+1,1)*ramp(d,1.17,.6))
    flower(x,y,1.21)
def coat():
    t=2*pi*(u-.5)
    x=U-236
    a=V
    # folds come to a narrow point below the smocked bodice
    wave=10*t+.30*sin(4*t)
    rib=cos(wave+.082*sw(2*v))
    skirt=ramp(v,.425,.387)
    base('218c88')
    light([27,49,43],blur(sin(t),.78)*.9)
    light([-10,-25,-21],ramp(v,.54,.72)*blur(cos(t),.56))
    light([13,21,19],blur(v-.606,.068))
    light([0,-23,-17],blur(v-.452,.017))
    light([16,32,24],blur(v-.433,.009))
    light([-17,-43,-34],blur(v-.417,.016))
    light([-13,-32,-29],skirt*blur(v-.368,.1))
    light([21,32,31],rib*skirt)
    light([0,-23,-18],skirt*exp(-5*(rib+1)))
    light([8,15,12],skirt*cw(2*u*10+.2*sw(v))*blur(v-.35,.086))
    light([8,19,15],skirt*blur(v-.192,.092))
    light([-25,-78,-58],ramp(v,.126,.073))
    light([20,30,27],blur(v-.108,.008))
    woven()
    light([-43,2,35],ramp(v,.016,.004))
    ink('9e5e38',ramp(v,.075,.051))
    light([-17,-11,-8],blur(v-.056,.01))
    trim(a-35-1.22*cos(wave),u*66)
    # piping, scallop and shadow
    edge=(v-.762)*245
    light([-13,-47,-39],blur(edge+2.5,6.7))
    light([-13,-25,-24],blur(edge+5,11))
    ink('399d96',ramp(abs(cos(t)),.49,.27)*ramp(v,.43,.56)*ramp(v,.74,.69)*.68)
    sprig(x,a-142)
    flower(236-abs(x),a-142,.98)
    ink(mix('ffebbe','fff9df',blur(v-.785,.063)),ramp(edge,-.66,.5))
    light([-40,-38,-23],blur(edge-1,1.1))
    light([-13,-42,-65],blur(edge-4,1))
    light([-17,-32,-29],ramp(v,.796,.901))
    ink(mix('b05938','924229',ramp(v,.932,1)),ramp(v,.916,.923))
def sleeve():
    t=2*pi*(u-.5)
    base('208881')
    light([31,55,48],ramp(cos(t),-.95,.66))
    light([-10,-29,-23],ramp(-cos(t),.12,.82)*ramp(v,.31,.72))
    light([14,23,18],blur(v-.72,.11)*blur(cos(t)-.6,.63))
    light([14,17,11],blur(v-.32,.071))
    light([-7,-25,-19],blur(v-.209,.049))
    light([10,21,18],blur(v-.254,.061)*sin(12*t+.42*sw(v*3)))
    light([-16,-51,-42],blur(v-.18,.018))
    ink(mix('08545d','12827e',ramp(cos(t),-.83,.42)),ramp(v,.184,.166))
    light([8,13,14],sw(u*64)*ramp(v,.175,.163))
    light([14,34,31],blur(v-.146,.01)+blur(v-.038,.008))
    light([-17,-54,-53],ramp(v,.049,.013))
    woven()
    trim(V-22.5,u*38,0)
    ink('ffe3a0',detail(V-16,.87,.52)*ramp(cw(u*34),-.59,-.14))
    ink('399d96',ramp(v,.77,.98)*.9)
    flower(U-129,V-75,.87)
def palm(finger=False):
    base('c66a43')
    light([36,38,23],blur(u-.5,.39))
    light([11,14,13],blur(v-.65,.17))
    light([-75,-60,-41],ramp(v,.76,1))
    if not finger:
        t=fract(u*4)
        ink(mix('b35739','ef975e',blur(t-.5,.39)),ramp(v,.43,.36))
        light([22,19,16],blur(v-.176,.093)*blur(t-.51,.27))
        dot(t-.51,v-.124,.146,.067,'ffb48b',.35,.72)
        light([-33,-16,-7],blur(t-.5,.076)*blur(v-.47,.07))
    else:
        dot(u-.68,v-.69,.11,.18,'ffaf81',.3,.7)
def legs():
    t=2*pi*(u-.5);x=U-115;a=V
    base('965225')
    light([110,86,46],blur(v-.059,.04))
    ink(mix('ffbc5a','fff1c3',blur(v-.096,.044)),ramp(v,.03,.043))
    light([-16,-66,-64],blur(v-.077,.006))
    light([-47,-78,-53],blur(v-.121,.008))
    # honey canvas with reinforced round toe
    ink(mix('e17a0d','ffb81b',ramp(v,.141,.234)),ramp(v,.129,.141))
    shoe=ramp(v,.12,.16)*ramp(v,.369,.34)
    light([10,36,28],shoe*blur(x,46))
    light([9,28,22],shoe*blur(v-.27,.057))
    d=abs(x)-47+9*sw(v*3+.26)
    light([-36,-62,-24],blur(d-1,2.4)*shoe)
    ink('ffe190',detail(d,1)*shoe)
    ink('fff1b4',detail(d+4,.9)*shoe*ramp(cw(a/6),-.71,.07))
    d=V-68+.026*x**2
    light([-15,-52,-22],blur(d,2)*shoe)
    ink('fffabc',detail(d-2,.9,.4)*ramp(cw(x/6),-.53,.04)*shoe)
    light([-20,-44,-23],blur(abs(x)-103,2)*shoe)
    ink('ffe17a',detail(abs(x)-106,.86,.4)*shoe)
    for y,w in [(77,15),(88,12)]:
        d=line(x,a-y+.004*x*x,-w,0,w,0,2.44)
        ink('a95823',ramp(d,3,-1)*.85)
        ink('fff8ca',ramp(d,.67,-.61))
    light([-24,-45,-36],blur(v-.337,.012))
    light([19,34,38],blur(v-.35,.011))
    ink(mix('bb6337','df8858',blur(v-.418,.051)),ramp(v,.368,.378))
    # trousers
    ink(mix('bc8248','f3cb85',blur(v-.749,.221)),ramp(v,.463,.484))
    pant=ramp(v,.483,.495)
    light([-23,-47,-29],pant*blur(x+56,21))
    light([-27,-57,-29],pant*blur(v-.637,.018))
    light([8,12,9],pant*blur(v-.702-.034*cw(u*2),.026))
    light([-8,-23,-11],pant*blur(v-.731-.041*cw(u*2),.017))
    light([-14,-22,-8],pant*blur(v-.821-.039*sw(u),.06)*blur(x+43,30))
    ink(mix('e1a258','ffe09e',ramp(v,.481,.61)),ramp(v,.635,.625)*pant)
    light([-13,-33,-24],blur(v-.499,.016))
    light([12,31,26],blur(v-.601,.012)+blur(v-.519,.007))
    light([-38,-47,-21],blur(x-57,1.67)*pant)
    light([13,26,13],blur(x-59,1.1)*pant)
    ink('fff1b6',detail(x-53,.83,.47)*ramp(cw(a/6),-.75,.09)*pant)
    # inset patch pockets, faded topstitch
    q=(x+7)%230-115
    pocket=maximum(abs(q)-21,maximum(243+.35*abs(q)-a,a-273))
    light([-38,-24,-9],blur(pocket,1.75))
    light([15,19,16],blur(pocket+2,1.25))
    ink('ffefb9',detail(pocket+4,.86,.42)*ramp(cw((q+a)/5.6),-.4,.17))
    light([-35,-53,-31],ramp(v,.81,1))
    woven()
def soles():
    base('a95121')
    x=abs(u-.5);d=ell(x,v-.5,.49,.49);p=V-x*28
    light([48,49,23],blur(d-.87,.034)+blur(d-.66,.026))
    light([47,54,29],ramp(cw(p/11),.19,.5)*ramp(d,.69,.6))
    light([50,50,18],ramp(d,.88,.98))
def atlas():
    global u,v,U,V,C
    tex=np.zeros((1024,1024,3),np.uint8)+53
    funcs=dict(ear=earpanel,face=drawface,hat=drawhat,frame=drawframe,bang=drawbang,bob=drawbob,trim=drawtrim,bow=drawbow,under=drawunder,coat=coat,sleeve=sleeve,leg=legs,sole=soles,hand=palm,thumb=lambda:palm(True))
    rng=np.random.default_rng(101)
    for key,(x,y,r,b) in rect.items():
        k=key.rstrip('L')
        if k not in funcs:continue
        w=r-x;h=b-y
        V,U=np.mgrid[0:2*h,0:2*w].astype(np.float32)*.5+.25
        u=U/w;v=V/h
        funcs[k]()
        C=C.reshape(h,2,w,2,3).mean((1,3))
        C+=rng.normal(0,1.24,(h,w,1))
        tex[y-5:b+5,x-5:r+5]=np.pad(C[::-1].clip(0,255).astype(np.uint8),((5,5),(5,5),(0,0)),mode='edge')
    return tex
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(atlas()).save('tmp/atlas.jpg',quality=98,subsampling=0)
