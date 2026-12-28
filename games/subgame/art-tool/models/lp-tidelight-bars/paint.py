"""All art is in sRGB. Local coordinates on an atlas tile go up from the lower left."""
import numpy as np, math, bpy
from numpy import pi,sin,cos,exp,sqrt,abs,arctan2
tiles={
 'bark':(0,0,420,404),'cut':(420,0,192,192),'moss':(420,192,192,140),
 'leaf':(420,332,96,72),'twig':(516,332,96,72),'pile':(612,0,188,564),
 'cap':(800,0,124,156),'rope':(924,0,100,78),'cord':(924,78,100,78),
 'red':(800,156,112,128),'gold':(912,156,112,128),
 'star':(800,284,128,128),'kelp':(928,284,96,128),
 'amber':(0,404,68,160),'pink':(68,404,68,160),'flame':(136,404,68,160),
 'reef':(204,404,252,160),'crown':(456,404,156,160),
 'turf':(800,412,224,152),'rock':(0,564,512,460),'stack':(512,564,512,460)}
pad=5
def uv(k,u,v):
    x,y,w,h=tiles[k]
    return ((x+pad+(w-2*pad)*u)/1024,(y+pad+(h-2*pad)*v)/1024)
def sat(t):return np.clip(t,0,1)
def sm(t):
    t=sat(t)
    return t*t*(3-2*t)
def step(x,a,b):return sm((x-a)/(b-a))
def bell(x,w):return exp(-((x/w)**2))
def per(x):return (x+.5)%1-.5
def mix(a,b,t):
    return np.asarray(a)+(np.asarray(b)-np.asarray(a))*sat(np.asarray(t))[...,None]
def mul(a,t):return np.asarray(a)*np.asarray(t)[...,None]
def add(a,b,t=1.):return a+mul(b,t)
def grad(t,cols):
    a=0
    for i,c in enumerate(cols):a=add(a,c,sat(1-abs(sat(t)*(len(cols)-1)-i)))
    return a
def noise(x,y,n,m,seed=1):
    a=np.random.default_rng(seed).uniform(-1,1,(m,n)).astype('f')
    x=x*n;y=y*m
    i=np.floor(x).astype(int); j=np.floor(y).astype(int)
    tx=sm(x-i);ty=sm(y-j)
    return (1-ty)*((1-tx)*a[j%m,i%n]+tx*a[j%m,(i+1)%n])+ty*((1-tx)*a[(j+1)%m,i%n]+tx*a[(j+1)%m,(i+1)%n])
tau=2*pi
def wood(x,y):
    # Vary strand direction with a slow tide and displace the grain around the knots.
    a=x*tau;b=y*tau
    warp=.021*sin(2*a+b)+.011*sin(3*a-3*b+.6)+.018*cos(a-2*b+1.8)
    wave=y+.58*warp+.004*noise(x,y,7,8)
    ks=[]
    for cx,cy,w,h in [(.38,.243,.105,.07),(.815,.321,.057,.036),(.595,.745,.119,.077),(.175,.665,.058,.038),(.532,.475,.054,.034),(.92,.08,.076,.051)]:
        u=per(x-cx)/w
        v=per(wave-cy)/h
        v+=.19*sin(2*u+.5)*bell(u,1.8)
        r=sqrt(u*u+v*v+.0001)+.044*sin(4*arctan2(v,u))
        ks.append((u,v,r))
        wave-=h*v*.68*exp(-.6*r*r)
    t=wave+.004*noise(x,wave,8,18,4)
    band=10*t+.095*sin(t*tau*5+.7)+.06*sin(a+tau*t*7)+.065*noise(x,t,4,13)
    d=per(band)
    l=.46-.26*cos(b-.33)+.092*sin(3*b+a)+.058*noise(x,t,4,17)
    l+=.10*sin(pi*abs(d))-.34*bell(d,.044)-.124*bell(d,.155)+.135*bell(d+.163,.064)+.085*bell(d-.094,.038)
    l+=.09*noise(x,t,6,51,4)+.048*noise(x,t,12,110)+.051*noise(x,t,36,180)
    secondary=per(t*29+.21*sin(tau*(t*6+x))+.08*noise(x,t,5,24))
    l+=(-.17*bell(secondary,.060)+.096*bell(secondary+.136,.094))*step(noise(x,t,6,30),-.63,.2)
    fine=per(t*68+.25*sin(tau*(t*12-x)))
    l+=.13*bell(fine,.095)*step(noise(x,t,12,40,39),-.05,.6)
    for u,v,r in ks:
        l2=.415+.156*sin(r*12+1.7)+.13*v-.25*bell(r,.43)+.15*bell(r-1.01,.083)+.063*noise(x,wave,15,60)+.105*bell(r-.586,.052)-.143*bell(r-.72,.046)
        l=l+(l2-l)*step(r,1.27,.76)
        l+=.18*bell(r-1.24,.067)*sat(v+.4)
    # shadow beneath the two saddles
    for xx in [.25,.75]:
        l-=.368*exp(-((per(x-xx)/.147)**4+(per(y-.566)/.164)**4))
    # tapered glints interrupt the flow of the grain
    for cx,cy,dy,w,r in [(.78,.214,.09,.059,.003),(.677,.358,-.04,.072,.004),(.146,.226,-.043,.091,.003),(.121,.308,.026,.062,.002),(.826,.687,.059,.071,.003),(.315,.815,-.058,.083,.004),(.418,.58,.035,.096,.0025),(.797,.851,-.036,.097,.0029),(.352,.439,.059,.085,.003)]:
        dx=per(x-cx)
        d=per(t-cy+dx*dy)
        f=bell(dx,w)
        l+=.176*f*bell(d,r)-.132*f*bell(d+.005,.0028)+.084*f*bell(d+.013,r*.66)
    l+=.06*noise(x,t,9,98,44)
    return grad(l,[(48,23,39),(83,40,42),(124,61,43),(174,90,49),(218,139,70),(255,203,112)])
def end(x,y):
    u=2*x-1;v=2*y-1
    R=sqrt(u*u+v*v)
    a=arctan2(v,u)
    u+=.083;v-=.061
    r=sqrt(u*u+v*v);ang=arctan2(v,u)
    f=r+.017*sin(ang*3+r*3)+.011*cos(ang*5)+.012*noise(x,y,9,9)
    p=per(4.04*f-ang/tau+.047*sin(ang*4))
    l=.73+.063*v-.072*u-.077*r+.05*noise(x,y,5,5)+.024*noise(x,y,28,28)
    l+=.056*sin(2*tau*p)-.315*bell(p,.075)+.17*bell(p+.14,.092)-.27*bell(r,.145)
    l+=.07*bell(per(11*f),.117)
    edge=R+.015*cos(a*7)+.013*sin(13*a)
    l+=.23*bell(edge-.84,.043)-.19*bell(edge-.913,.023)
    c=grad(l,[(110,45,29),(157,69,33),(213,124,52),(248,183,86),(255,231,156)])
    t=.56+.19*sin(a)+.18*noise(x,y,11,12)+.07*sin(22*a)
    c=mix(c,grad(t,[(53,26,37),(123,57,38),(215,122,56)]),step(edge,.915,.947))
    for A,L,W in [(.31,.25,.061),(2.25,.71,.052),(3.6,.6,.043),(-1.28,.54,.055),(-.69,.85,.042)]:
        dist=per((a-A)/tau)*tau*R+.02*sin(12*R+A)
        k=W*sat((R-L)/(1-L))+.003
        c=mix(c,[255,233,157],step(abs(dist+k*1.4),k,.001)*step(R,L-.03,L+.01)*.85)
        c=mix(c,[93,42,33],step(abs(dist),k+.009,k-.007)*step(R,L,L+.03))
    return c
def foliage(x,y,top=False,kind='moss'):
    u=x*2-1;v=y*2-1
    r=sqrt(u*u+v*v)
    a=arctan2(v,u)
    l=.71+.14*v-.14*u-.34*r**3+.18*noise(x,y,6,5)+.07*noise(x,y,24,18)
    # radial overlapping leaf brush strokes
    for i,(radius,count,width,depth) in enumerate([(1,25,.117,.20),(.795,21,.13,.21),(.57,15,.13,.185),(.35,11,.12,.19),(.16,6,.098,.17)]):
        theta=(a/tau*count+.34*i+.09*sin(a*3+4*i))
        w=per(theta)*tau/count*radius/width
        h=(r-radius+.08+.047*cos(np.round(theta)*tau/count*7)+.04*sin(a*4))/depth
        shape=sqrt((w*(1+.24*h))**2+h*h)
        f=.58-.26*radius**3+.105*v-.12*u+.076*sin(a*14+i)+.116*cos(3*w)+.07*sin(4*h+1)-.11*h
        f+=.095*bell(w+.31,.25)+.05*noise(x,y,36,28,3)
        l-=.16*bell(shape-1,.19)*step(h,-.6,0)
        l+=(f-l)*step(shape,1.12,.76)
    if kind=='turf':l+=.078*noise(x,y,12,9)
    l+=.041*noise(x,y,38,32)-.33*step(r,.821,.985)
    if kind=='moss':l-=.221*bell(r,.465)+.082*bell(r-.304,.068)
    l+=.072*bell(per(a/tau*27+.125*sin(r*32)),.096)*step(r,.319,.674)
    if kind=='moss':cols=[(19,70,62),(47,125,68),(99,174,56),(171,211,69),(239,244,126)]
    else:cols=[(23,61,62),(51,110,73),(110,166,64),(183,209,76),(247,243,139)]
    return grad(l,cols)
def leaf(x,y,k):
    u=x*2-1
    l=.39+.39*y+.077*cos(u*4)+.098*np.tanh(-14*u)+.095*bell(u,.062)
    l+=.05*sin((y-abs(u)*.34)*20)+.036*noise(x,y,10,11)
    l-=.31*step(abs(u),.67,1.15)+.19*bell(y,.21)
    return grad(l,[(10,60,56),(13,116,84),(39,181,105),(166,222,86),(255,249,142)] if k=='leaf' else [(28,49,83),(31,107,109),(43,177,140),(103,222,157),(237,251,169)])
def twig(x,y):
    w=x+.02*sin(9*y+tau*x*2)+.015*noise(x,y,9,3)
    l=.32+.26*y+.17*sin(tau*x)+.072*sin(tau*6*w)+.062*noise(w,y,29,5)+.11*bell(per(9*w),.1)
    return grad(l,[(52,27,41),(115,56,42),(192,102,53),(246,176,87)])
def shroom(x,y):
    s=sin(tau*x)
    l=.52+.18*s-.34*bell(y-.38,.095)+.35*bell(y-.205,.13)+.07*cos(8*tau*x)-.35*bell(y,.115)
    c=grad(l,[(100,42,37),(183,108,62),(255,209,134),(255,249,209)])
    f=(y-.46)/.54
    l=.23+.54*step(f,0,.87)+.19*s*(1-f)+.04*noise(x,y,18,13)
    l+=.38*bell(f-.073,.053)-.07*bell(f-.156,.044)
    c=mix(c,grad(l,[(136,31,52),(203,43,37),(250,68,37),(255,126,65),(255,215,129)]),step(f,-.032,.004))
    for u,v,w,h in [(.106,.28,.051,.113),(.432,.435,.054,.157),(.788,.312,.066,.144),(.266,.665,.07,.127),(.623,.72,.068,.135),(.959,.55,.034,.09),(.581,.21,.025,.054),(.314,.255,.021,.048),(.89,.8,.038,.061)]:
        z=(f-v)/h
        r=sqrt((per(x-u)/w)**2+z*z)
        c=mix(c,[166,52,33],step(r,1.29,.83)*.8)
        c=mix(c,mix([255,180,94],[255,249,193],.57+.56*z),step(r,1.04,.87))
    return add(c,[24,53,61],bell(per(x-.179),.057)*bell(f-.61,.19))
def line(x,y,k):
    wave=x*5-.52*y
    d=per(wave)
    l=.31+.26*sin(y*pi)+.17*cos(d*5)-.16*bell(abs(d)-.48,.074)+.09*y
    l+=.07*cos(tau*wave*3)+.028*noise(x,y,24,12)-.22*bell(per(x),.067)
    return grad(l,[(121,55,34),(184,112,59),(239,178,97),(255,222,150),(255,249,206)] if k=='rope' else [(10,48,62),(15,78,85),(30,137,131),(65,181,159),(145,234,193)])
def enamel(x,y,k):
    l=.27+.41*y-.184*cos(tau*y)+.185*sin(tau*x)*(1-y)
    l+=.12*bell(y-.11,.06)+.026*noise(x,y,15,13)
    v=y+.009*noise(x,y,6,6)
    l+=.13*bell(v-.47,.015)-.23*bell(v-.442,.013)
    c=grad(l,[(92,34,56),(157,37,46),(222,51,38),(254,100,57),(255,182,95)] if k=='red' else [(125,53,27),(190,86,16),(238,141,13),(255,196,24),(255,245,138)])
    c=mix(c,[255,236,183],.93*(step(v,.38,.394)-step(v,.437,.449)))
    return gloss(x,y,c)
def gloss(x,y,c):
    for ofs,b in [(0,1),(.5,.64)]:
        c=mix(c,[255,242,176],b*(.42*bell(per(x-.184-ofs),.068)*bell(y-.743,.129)+.66*bell(per(x-.178-ofs),.037)*bell(y-.752,.055)))
        c=mix(c,[255,246,217],b*bell(per(x-.233-ofs),.015)*bell(y-.698,.026))
    return c
def pile(x,y):
    # footing .00-.145, shaft .145-.695, brass band .695-.786, painted cap to 1
    u=x*tau
    side=sin(u-.36)*.134-.066*cos(2*u-.21)
    q=x+.008*noise(x,y,5,5)+.005*sin(3*u+13*y)
    d=per(q*9+.146*sin(13*y+u*4))
    l=.454+.18*y+side+.077*sin(27*q*tau)+.08*noise(q,y,25,5)+.054*noise(q,y,66,13,3)
    l+=.083*bell(d+.116,.064)-.17*bell(d,.06)
    l-=.22*bell(y-.143,.039)+.16*bell(y-.698,.04)
    for a,b in [(.33,.24),(.68,.463),(.84,.294),(.12,.523)]:
        r=sqrt((per(q-a)/.035)**2+((y-b)/.041)**2)
        l+=.19*sin(10*r+2)*bell(r,.94)-.18*bell(r,.49)
    c=grad(l,[(56,26,38),(92,44,39),(151,74,43),(199,116,61),(253,191,99)])
    z=y/.145
    a=z+.042*sin(3*u+z*3)+.028*noise(x,z,9,3)
    l=.306+side+.342*step(a,.47,.639)-.39*step(z,.78,1.)+.075*cos(5*u)+.106*noise(x,z,12,4)+.066*noise(x,z,23,9)+.163*bell(a-.61,.035)
    l+=.091*step(noise(x,z,10,4),-.083,.1)+.031*noise(x+z*.137,z,65,15)-.078
    for cx,cy in [(.225,.58),(.465,.4),(.71,.56),(.918,.421)]:
        d=per(x-cx+.083*(a-cy)+.014*abs(a-.398))
        l+=(.177*bell(d+.011,.006)-.274*bell(d,.006))*bell(a-cy,.363)
    c=mix(c,grad(l,[(36,33,65),(70,69,103),(100,107,146),(151,155,192),(226,220,215)]),step(z,1.02,.983))
    for a,b,n in [(.332,.402,2),(.547,.654,3)]:
        v=(y-a)/(b-a)+.19*sin(u+.5)+.046*cos(2*u)
        t=(v*n)%1
        w=per(17*x-.57*t)
        f=.46+.18*sin(u)+.27*sin(pi*t)-.065*cos(tau*w*3)+.13*sin(tau*w)-.16*bell(w,.12)-.29*bell(per(t),.104)
        c=mul(c,1-.35*bell(v-.5,.67))
        c=mix(c,grad(f,[(103,46,27),(164,95,45),(236,168,93),(255,217,147),(255,248,200)]),step(abs(v-.5),.521,.481))
    z=(y-.695)/.091
    l=.49+side+.26*sin(3*z-.24)+.14*cos(u*5)+.075*noise(x,z,16,5)+.23*bell(z-.83,.059)-.24*bell(z-.16,.09)-.4*bell(z,.064)
    r=sqrt((per(x*8)/.207)**2+((z-.5)/.218)**2)
    l+=.31*bell(r,.88)-.34*bell(r-1,.18)+.26*bell(z-.572,.075)*bell(r,.73)
    c=mix(c,grad(l,[(76,32,29),(150,67,23),(213,113,18),(251,180,42),(255,238,135)]),step(z,-.028,.024))
    v=(y-.786)/.214
    l=.29+.61*step(v,0,.84)+side*(1-v)-.16*bell(v,.13)+.042*noise(x,v,20,6)
    red=grad(l,[(94,21,43),(173,32,39),(229,48,33),(251,85,41),(255,162,75)])
    zig=v-.16*(abs(per(x*8))*4-1)+.013*noise(x,v,25,4)
    red=mix(red,[255,240,192],(.84+.13*sin(u))*step(abs(zig-.415),.098,.071))
    red=gloss(x,v,red)
    return mix(c,red,step(v,-.02,.01))
def coral(x,y,k):
    t=y+.015*noise(x,y,10,14)
    l=.27+.37*y+.23*sin(tau*x+.3)+.066*noise(x,y,11,10)+.05*sin(x*tau*4+y*9)
    l+=.13*bell(per(x-.178),.039)*(.55+.45*sin(y*23))-.26*bell(y,.105)
    l+=.09*bell(t-.79,.039)
    col={'amber':[(141,52,36),(202,93,22),(242,143,29),(255,195,56),(255,230,142)],
     'pink':[(134,32,73),(202,54,91),(239,99,136),(255,151,165),(255,205,186)],
     'flame':[(125,30,53),(189,46,50),(239,74,49),(255,115,78),(255,174,115)]}[k]
    c=grad(l,col)
    for i in range(5):
        d=(i%2)*.12
        u=per(4*(x+d+.032*sin(y*19)))/(.131+.047*cos(i))
        v=(t-.165-i*.144)/(.028+.009*sin(i))
        r=sqrt(u*u+v*v)
        c=mix(c,[255,226,149],(.48+.27*sin(tau*x+2*i))*step(r,1.29,.55))
    l2=.29+.37*step(t,.795,1.)+.175*sin(tau*x)+.24*bell(per(x-.165),.08)*bell(y-.926,.049)
    c=mix(c,grad(l2,[col[2],(255,173,101),(255,224,154),(255,248,216)]),step(t,.783,.879))
    c=add(c,[11,10,8],noise(x,y,14,26,42))
    for a,b in [(.16,.259),(.643,.32),(.817,.486),(.073,.622),(.462,.705),(.394,.509),(.643,.618)]:
        c=mix(c,[255,227,151],.74*bell(per(x-a),.029)*bell(y-b,.019))
    return c
def star(x,y):
    u=2*x-1;v=2*y-1
    a=arctan2(v,u)
    r=sqrt(u*u+v*v)
    d=per((a-pi/2)/tau*5)*tau/5
    h=r*cos(d);w=r*sin(d)
    l=.78+.12*v-.14*u-.36*abs(w)/.215+.132*bell(w,.076)-.17*step(h,.84,1.)+.055*noise(x,y,13,13)
    c=grad(l,[(141,33,51),(202,54,48),(246,85,44),(255,139,61),(255,192,100)])
    for cy,b in [(0,.16),(.38,.08),(.62,.057),(.794,.034)]:
        R=sqrt(w*w+(h-cy)**2)/b
        c=mix(c,[189,57,33],.7*bell(R-1,.31))
        c=mix(c,[255,237,142],step(R,1,.56))
    return c
funcs={'bark':wood,'cut':end,'moss':foliage,'twig':twig,'cap':shroom,'pile':pile,'star':star}
for k in tiles:
    if k in ['leaf','kelp']:funcs[k]=lambda x,y,k=k:leaf(x,y,k)
    if k in ['red','gold']:funcs[k]=lambda x,y,k=k:enamel(x,y,k)
    if k in ['rope','cord']:funcs[k]=lambda x,y,k=k:line(x,y,k)
    if k in ['flame','pink','amber']:funcs[k]=lambda x,y,k=k:coral(x,y,k)
    if k in ['turf','crown']:funcs[k]=lambda x,y,k=k:foliage(x,y,True,k)
def bake(ss=2):
    tex=np.empty((1024,1024,3),'f')
    for k,(x,y,w,h) in tiles.items():
        i,j=np.meshgrid((np.arange(w*ss,dtype='f')+.5)/ss,(np.arange(h*ss,dtype='f')+.5)/ss)
        u=(i-pad)/(w-2*pad);v=(j-pad)/(h-2*pad)
        c=funcs[k](u,v) if k in funcs else np.full(u.shape+(3,),145)
        tex[y:y+h,x:x+w]=c.reshape(h,ss,w,ss,3).mean((1,3))
    pix=np.ones((1024,1024,4),'f')
    c=sat(tex/255)
    pix[:,:,:3]=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
    im=bpy.data.images.new('Tidelight',width=1024,height=1024,float_buffer=True)
    im.pixels.foreach_set(pix.ravel())
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.color_mode='RGB'
    s.render.image_settings.quality=98
    im.save_render(str(__import__('pathlib').Path.cwd()/'tmp/tidelight.jpg'),scene=s)
