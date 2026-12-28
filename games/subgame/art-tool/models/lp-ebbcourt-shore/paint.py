"""Paint the color sheet from shaped fields, drawn masks and dry brush marks."""
from layout import cells
import numpy as np,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from numpy import sin,cos,pi,sqrt,abs,exp,maximum,minimum
rng=np.random.default_rng(27)
R=rng.uniform
S=2
out=Image.new('RGB',(1024,1024))
def col(c):
    if isinstance(c,str): return np.array(list(bytes.fromhex(c)),float)
    return np.asarray(c)
def sat(t): return np.clip(t,0,1)
def mix(a,b,t):return col(a)+(col(b)-col(a))*sat(np.asarray(t))[...,None]
def grad(t,*cs):
    t=sat(t)*(len(cs)-1)
    c=col(cs[0])
    for i,co in enumerate(cs[1:]): c=mix(c,co,t-i)
    return c
def light(a,t):
    t=np.asarray(t)[...,None]
    return a*(1+t*.68)+[75,52,17]*maximum(0,t)+[36,22,-9]*minimum(0,t)
def noise(dx,dy=None):
    dx=max(2,round(w/dx));dy=max(2,round(h/(dy or w/dx)))
    return np.asarray(Image.fromarray(rng.normal(size=(dy,dx)).astype('f')).resize((w*S,h*S),Image.Resampling.BICUBIC))
def start(key):
    global x,y,u,v,w,h,name,fine,grain,mottle
    name=key
    a,b,W,H=cells[key]
    w=W-12;h=H-12
    v,u=(np.indices((h*S,w*S))+.5)/S;x=u/w;y=v/h
    mottle=.52*noise(25,21)+.31*noise(9,9)+.17*noise(4,3)
    grain=noise(8,1.45)*.028+noise(25,3)*.042
    fine=noise(1,1)*.014
def save(p,t=0):
    p=light(p,t+fine)
    a,b,_,_=cells[name]
    im=Image.fromarray(np.clip(p,0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
    out.paste(Image.fromarray(np.pad(np.array(im),((6,6),(6,6),(0,0)),mode='edge')),(a,b))
def G(t,d=1):return exp(-(t/d)**2)
def edge(t,r=.5):return sat(.5+t/r)
def cycle(t):return (t+.5)%1-.5
def dot(a,b,dx,dy):return sqrt(((x-a)/dx)**2+((y-b)/dy)**2)
def brush(a,b,num=22):
    # tapered swoops with a highlight on the lip
    r=np.zeros_like(a)
    for i in range(num):
        t=(a-R(0,1))/R(.035,.25)
        f=(b-R(.01,.99)+R(-.014,.014)*t+R(-.012,.012)*t*t)*h
        r+=sat(1-t*t)*(R(-.22,.17)*G(f,R(.45,1.45))+.066*G(f-1.3,.65))
    return r
def wood(A=1):
    q=y+.013*sin(x*7+y*9)+.008*sin(x*19+y*8)+.007*mottle
    d=grain+.034*sin(q*68+sin(q*31)*3+sin(2*pi*x))+.026*sin(q*181)+.025*mottle
    for a,b,r in [(R(.14,.36),R(.18,.77),1),(R(.56,.82),R(.25,.88),.68)]:
        k=sqrt(((x-a)*w/2.25)**2+((q-b)*h)**2)/r
        d+=(-.20*G(k,2.3)-.16*G(k-5,1.15)+.132*G(k-6.6,1.2)-.098*G(k-10,1.1))*A
    return d+brush(x,q,35)*A
def path(cmd):
    # a list of points and cubic Beziers in normalized texture space
    pts=[]
    for c in cmd:
        if len(c)==2:pts.append(c)
        else:
            p0,p1,p2,p3=np.array([*pts[-1],*c]).reshape(4,2)
            for t in np.linspace(.02,1,50):
                pts.append((1-t)**3*p0+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*p3)
    im=Image.new('L',(w*S,h*S));ImageDraw.Draw(im).polygon([(a*w*S,b*h*S) for a,b in pts],255)
    return np.array(im)/255.
def decal(c,m,color,s=1.5):
    c=mix(c,'561d28',np.roll(m,round(s*S),axis=0)*.62)
    c=mix(c,light(col(color),.08*mottle+.05*sin(y*12)),m)
    return mix(c,'fff3ad',m*(1-np.roll(m,round(.78*S),axis=0))*.65)
# Layered fan thatch. The shingle ends follow the cut eave in the mesh.
start('roof')
p=grad(y,'efaf42','ffcf59','eca334','f4b137')
for i,(n,base,scale) in enumerate([(16,1,.42),(15,.646,.40),(16,.32,.39)]):
    a=x*n+i*.44+.13*sin(6*x+7*y+i)+.038*sin(18*x+12*y+i)+.018*noise(8,20)
    j=np.floor(a);t=cycle(a-.5)
    b=base+.033*sin(j*39+i)+.018*cos(j*18)+.029*sin(x*13+i)-.19*t*t-.014*abs(sin(a*pi*3))
    if not i:b=1.019-.042*t*t
    d=(b-y)/scale
    z=abs(t)
    straw=.055*noise(1,20)+.063*noise(3,21)+.04*sin(40*a+sin(a*9))+.03*mottle
    # narrow splits in individual bundles
    spl=abs(cycle(3*a+.09*sin(6*a)))
    seam=-.19*G(spl,.075)*(.32+G(d,.4))+.11*G(spl-.13,.068)
    mark=straw+seam+.076*cos(j*12.43+i*7+j*j*2)-.25*G(z-.50,.06)+.115*G(z-.40,.055)+.068*cos(t*6)
    layer=grad(d,'ce6a23','ffbd3f','ffce53','eca536','aa4d22')
    layer=light(layer,mark+.20*G(d-.085,.056)-.24*G(d,.026)+.07*G(d-.21,.11))
    p=light(p,-.53*G(d,.115)-.2*G(d,.27))
    p=mix(p,layer,edge(d,.018))
save(p,-.16*G(y,.035)-.18*G(y-1,.04)+.09*cos((x-.5)*6))
# Sun and two ivory curling breakers, worn thin over limewashed cedar
start('wall')
q=x*15+.033*mottle+.012*sin(y*15+x*8)
p=grad(y,'8f4e36','f7be7f','ffdda0','f2b773','a15838')
m=sat((.208-sqrt(((x-.5)*1.83)**2+(y-.48)**2))*300)*edge(.48-y,.005)
for a in np.linspace(-1.38,1.38,9):
    dx=(x-.5)*1.83;dy=.48-y
    m=maximum(m,edge(1-((dx*cos(a)+dy*sin(a))/.021)**2-((dy*cos(a)-dx*sin(a)-.293)/.055)**2,.28))
m+=path([(-.01,.51),(1.01,.51),(1,.69),(.89,.78,.79,.68,.7,.75),(.42,.97,.24,.55,-.02,.81)])
p=mix(p,grad(y,'ff8b34','f45829','b33826'),m*.92)
wave=path([(-.02,.55),(.18,.67,.235,.42,.37,.58),(.449,.68,.335,.78,.31,.683),(.35,.72,.38,.632,.321,.635),(.242,.638,.209,.879,-.02,.675)])
p=mix(p,'fff0c3',wave)
wave=path([(.23,.69),(.384,.94,.54,.482,.69,.513),(.82,.53,.80,.745,.72,.70),(.678,.68,.694,.62,.722,.622),(.697,.662,.755,.677,.75,.625),(.709,.448,.562,.955,.31,.774)])
p=mix(p,'fff0c3',wave)
p=mix(p,'fff0c3',path([(.76,.77),(.85,.76,.862,.45,1.02,.61),(1.01,.73),(.90,.60,.937,.77,.76,.77)]))
p=mix(p,'ffdfa1',sat((noise(1.6,6)+mottle-1.37)*.36))
seam=cycle(q)
save(p,.06*mottle+.06*cos(np.floor(q)*28)+noise(2,19)*.04+noise(.9,5)*.025-.53*G(seam,.041)+.145*G(seam-.09,.048)-.19*G(abs(x-.5)-.5,.036)-.13*G(y-1,.065))
for key,c,label in [('first','ef4d26','1'),('second','ffa91d','2'),('third','11aaa9','3')]:
    start(key)
    d=minimum(minimum(x,1-x)*w,minimum(y,1-y)*h)
    p=light(col(c),.17*sin(pi*x)-.22*cos(8*x)-.23*G(y,.16)+.036*mottle+.022*noise(1.5,9))
    p=mix(p,'ffeb9c',.71*G(d-2.8,.64))
    im=Image.new('L',(w*S,h*S));dr=ImageDraw.Draw(im);f=ImageFont.load_default(size=57*S)
    dr.text((w*S*.495,h*S*.43),label,fill=255,font=f,stroke_width=2*S,anchor='mm')
    im=im.resize((w*S,h*S),Image.Resampling.LANCZOS)
    # vertically stretch to fit
    im=im.resize((w*S,int(h*S*2.054))).crop((0,round(h*S*.411),w*S,round(h*S*1.411)))
    p=decal(p,np.array(im)/255,'fff5c6',3)
    save(p,-.17*G(d,1.6))
for key in ('red','aqua'):
    start(key)
    p=grad(y,*(['831e29','e54026','f05336','c42d22','80232c','521f2c'] if key=='red' else ['08334b','119294','25c1b0','168a8c','0c5166','422434']))
    curl=path([(.038,.79),(.23,.762,.35,.84,.46,.52),(.61,.104,.67,.55,.564,.593),(.592,.518,.548,.452,.498,.58),(.454,.707,.632,.826,.702,.512),(.795,.119,.883,.176,.994,.266),(.84,.24,.846,.456,.773,.665),(.692,.899,.48,.911,.426,.716),(.316,.888,.14,.81,.038,.79)])
    m2=path([(.761,.852),(.838,.79,.852,.37,.953,.456),(.904,.481,.93,.843,.761,.852)])
    curl=maximum(curl,m2)
    p=decal(p,curl,'ffa923' if key=='red' else 'ffcc50')
    p=mix(p,'ffdf87',G(y-.146,.015)*.86)
    p=mix(p,'ffdf87',G(y-.172,.007)*.65)
    p=mix(p,'ffce87',sat((noise(6,1.6)+mottle-1.85)*.33))
    save(p,.65*wood(.4)-.28*G(y,.078)-.21*G(y-.998,.06)+.056*G(y-.25,.04))
for key in ('leaf','shade'):
    start(key)
    a=abs(y-.49-.022*sin(6*x))
    phase=x*14-a*.94-.40*a*a+.03*mottle
    lobe=cycle(phase)
    p=grad(x,*(['134736','329446','68b937','a1d23c','e3d14b'] if key=='leaf' else ['102f32','15603e','299a44','58ae3e','badf49']))
    p=light(p,.16*cos(lobe*4.6)+.13*sin(np.floor(phase+.5)*84)-.22*G(abs(lobe)-.49,.069)+.09*G(lobe+.36,.069)+.045*sin(phase*26)+.04*mottle-.185*G(a-.50,.146)+.134*G(a-.438,.032)+.11*(y<.49)-.34*G(a,.074))
    p=mix(p,grad(x,'9e9c34','f4eb62','eeff8c'),edge((1-x*.75)*.045-a,.02))
    save(p,.12*G(a-.06,.024)+.023*noise(4,2))
# Trunk with wrapped tapering scales
start('bark')
a=x*21-.22*cos(pi*2*y)+.105*sin(x*24+5*y)+.055*mottle
d=a%1
p=grad(d,'6d3729','b4693c','d08a4b','c37848','da9e59','6d362b')
p=light(p,.55*grain+.052*mottle+.049*cos(7*np.floor(a))+.04*sin(y*144+x*34))
save(p,-.284*cos(2*pi*y+.41)-.29*G(x,.14)-.49*G(x-1,.11)+.068*G(d-.84,.09))
start('nut')
save(grad(dot(.38,.32,.65,.85),'ffdf66','f1ac23','b45919','6c2e1b'),.06*mottle+.045*sin(x*44+y*4)-.26*G(y,.16))
start('cask')
a=x*14+.03*mottle
p=grad(y,'6d3825','d37a38','b86030','652d22')
p=light(p,.085*cos(np.floor(a)*18)+.05*noise(2,19)-.42*G(cycle(a),.064)+.18*G(cycle(a)-.09,.046))
for i in (.14,.77):
    p=light(p,-.6*G(y-i-.065,.05))
    p=mix(p,grad((y-i+.055)/.11,'ca9672','643f41','372530'),edge(.056-abs(y-i),.016))
save(p,-.31*cos(2*pi*x))
start('cut')
a=dot(.48,.52,.5,.5)+.026*mottle
save(grad(a,'a3572f','d68748','ebad68','9d5333'),-.28*G(cycle(a*5.5),.12)+.06*mottle+.23*G(a-.88,.05))
# One continuous horseshoe. U climbs to the keystone and V wraps
# from the shadowed throat across the lit shoulder to the top of the arch.
start('stone')
a=x*10.5+.127*sin(y*12+x*14)+.143*sin(y*24+3*x)+.061*mottle+.018*noise(3,18)
j=np.floor(a);d=a%1
p=grad(x,'442336','7a3734','b55439','e87543','eb7740','ffad5a')
p=mix(p,'493338',sat((.233+.02*mottle-x)*33)*.57)
p=light(p,.098*sin(j*5)+.048*sin(41*a)+.05*noise(2,24)+.07*mottle-.36*G(cycle(a),.045)+.20*G(d-.086,.065)-.164*G(d-.86,.1)+.083*G(d-.26,.18))
for i in range(42):
    xx,yy=R(0,1),R(.01,.99)
    f=(x-xx)/R(.024,.13)
    e=(y-yy+f*.048+.009*mottle)
    p=light(p,sat(1-abs(f))*(-.47*G(e,.009)+.114*G(e-.014,.006)))
# painted wash line and narrow flecks of lichen
p=mix(p,'e5bb87',sat((noise(2)+.45*mottle-1.76)*.71)*G(x-.24,.05))
p=mix(p,(p+p[::-1])*.5,G(abs(y-.5)-.5,.05))
p=light(p,-.32*G(x-.894,.031)*G(y-.39,.067)-.43*G(x-.788,.047)*G(y-.39,.046))
save(p,.271*cos(2*pi*(y-.5))-.187*G(abs(y-.5)-.5,.131)-.147*G(x-.2,.15)+.092*G(y-.38,.075))
start('sail')
a=x*6+.054*mottle
p=grad(y,'ba7450','ffe5ae','ffedc2','e8b577')
u0=dot(.5,.34,.175,.198)
m=edge(1-u0,.04)*edge(.357-y,.01)
for k in [0,.072]:
    m=maximum(m,edge(.025-abs(y-.407-k-.022*sin(x*23)),.01)*sat(1-((x-.5)/.217)**6))
p=mix(p,'bf4e30',m*.86)
save(p,-.153*G(cycle(a),.058)+.099*G(cycle(a)-.081,.05)+.080*cos(27*x+y*4)+.048*mottle+.025*noise(2,6)-.32*G(y,.056)-.10*G(abs(x-.5)-.5,.055))
def rope(a,b):
    q=cycle(a-.61*b+.032*mottle)
    return light(grad(b,'883c20','fac05b','ffe396','db8c37','773622'),-.383*G(q,.072)+.164*G(q-.177,.091)+.06*sin(6*q)+.032*noise(1.5,2))
for key in ('post','mast'):
    start(key)
    p=grad(y,*(['9c4e2b','e5934c','743221','b9703f','725044','4c3433'] if key=='post' else ['73321e','e6934c','ce6d37','b45d32','c4713b','692f24']))
    q=x+.007*sin(13*y+x*22)+.006*mottle
    p=light(p,.064*noise(4,29)+.036*noise(1,13)+.05*mottle+.049*cos(q*81)-.13*G(cycle(q*8),.057))
    if key=='post':
        p=mix(p,grad(y,'c5ab33','77832d','484c27'),sat((y-.65+.048*mottle+.035*noise(3,14))*27)*.85)
        for i in range(38):
            a,b=R(0,1),R(.58,.81);r=R(1.15,5.4)
            d=dot(a,b,r/w,r/h*1.12)
            p=light(p,-.48*G(d-.98,.5))
            p=mix(p,grad(d,'693529','e1b681','fff5bf','997247'),sat((1-d)*5))
    for z in ([.105,.168] if key=='post' else [.62,.68]):
        b=(y-z+.008*sin(6*pi*x))/.065
        p=light(p,-.56*G(b-1,.44)-.22*G(b,.34))
        p=mix(p,rope(x*13,b),edge(minimum(b,1-b),.069))
    save(p,-.34*cos(2*pi*x+.48)-.23*G(y-1,.095)-.22*G(y,.042))
for key in ('deck','deck2','timber','cream','dark','log','line','strake','keel','boards','boards2','belly','rail'):
    start(key)
    if key=='line':
        save(rope(10*x,y))
        continue
    b={'deck':'dd8b4c','deck2':'e7a363','timber':'b25c32','dark':'713421','log':'c77544','strake':'995132','keel':'73412e','cream':'ffdc94','boards':'ba693c','boards2':'88442b','belly':'9c4a2b','rail':'f1b362'}[key]
    p=col(b)+np.zeros_like(x)[...,None]
    d=minimum(y,1-y)*h
    l=minimum(x,1-x)*w
    g=wood(.85)
    if key=='log':g+=-.32*cos(2*pi*y+.32)-.26*G(l,29)
    elif key.startswith('boards') or key=='belly':
        n=5 if key.startswith('boards') else 3
        if key=='boards':
            for xx in [.08,.92]:
                for yy in [.124,.876]:
                    g-=.68*G(dot(xx,yy,.037,.073))
            g-=.38*G(y-.12,.055)+.3*G(dot(.386,.753,.31,.126))+.38*G(dot(.792,.66,.105,.143))
        a=y*n+.018*mottle
        g+=-.52*G(cycle(a),.053)+.217*G(cycle(a)-.079,.062)+.094*cos(np.floor(a)*7.78)-.38*G(l,21)-.28*G(d,9)
    else:
        g+=-.3*G(d,4)+.162*G(d-6,2.6)+.14*G(y-.1,.07)-.143*y-.11*G(l,11)+.12*G(l-6,2.4)
        if key in ('deck','deck2','strake','keel'):
            for a in ([.086,.914] if key.startswith('deck') else [.064,.346,.642,.949]):
                for b in ([.22,.78] if key!='keel' else [.44]):
                    t=dot(a,b,4.5/w,4.5/h)
                    p=light(p,-.16*G(t-1,.76))
                    p=mix(p,grad(t,'865042','643933','372029'),edge(1-t,.28))
                    p=mix(p,'ffc986',G(t-1.31,.26)*sat((y-b)*24)*.77)
            g+=.077*G(y-.52,.4)-.22*G(l,2)+.036*mottle
        if key in ('keel','strake'):
            p=mix(p,'474030',sat((y-.69+.074*mottle+.1*sin(x*13))*31)*(.78 if key=='keel' else .16))
            g+=.08*mottle+.048*noise(7,3)
        if key=='cream':
            g+=.15*G(y-.33,.16)-.27*y*y
    if key=='rail':
        # natural edge bands on oiled seats
        for c in (.091,.909):
            g+=.105*G(x-c,.028)-.28*G(abs(x-c)-.04,.009)
            p=mix(p,'9e3a26',.71*G(abs(x-c)-.025,.011))
    save(p,g)
out.save('tmp/shore.jpg',quality=97,subsampling=0)
