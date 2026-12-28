bits=[(64,-65,92,55,-.38),(-95,8,73,61,.63),(12,119,64,49,-.4),(134,58,38,24,-.72)]
foam=[(-213,-161,53),(-138,-230,34),(-240,-73,25),(194,156,45),(255,110,26)]
# Hand-authored parametric texture paintings, sRGB. Units are tile coordinates unless stated.
from math import pi
import numpy as np
from numpy import sin,cos,sqrt,exp,abs,minimum as mn,maximum as mx,hypot as hyp,arctan2 as atan
tau=2*pi
dims=dict(
    enamel=(398,101),soup=(148,148),grip=(68,84),
    iron=(144,144),ironside=(294,64),panhandle=(81,132),
    plate=(184,184),leftovers=(184,184),plateside=(170,38),porcelain=(36,36),
    crumb0=(55,47),crumb1=(54,53),crumb2=(51,39),crumb3=(24,24),
    board=(202,156),boardedge=(182,30),hole=(46,25),end=(24,24),knife=(64,69),blade=(103,37),bladeedge=(36,15),
    rack=(166,166),rackedge=(151,25),post=(54,98),rail=(32,115),brass=(30,30),
    basin=(181,164),china=(144,27),chinain=(80,18),water=(168,153),bubble=(42,42),tap=(66,172),
    valver=(72,41),valveb=(72,41),hot=(28,28),cold=(28,28),
    coaming=(167,167),lid=(137,137),lidback=(138,138),lidtrim=(141,25),chute=(53,53),hinge=(48,26),pewter=(147,37),
    dark=(38,38),underwood=(64,64),
    backfloor=(158,161),backwall=(319,61),endpost=(23,47),
    wall=(210,86),floor=(177,174),staves=(398,162),head=(165,165),
    foot=(101,101),bitts=(194,91),crown=(103,103),rope=(218,51),
    canvas=(320,118),lifeline=(226,30)
)
def layout(scale,mode=0):
    spaces=[(0,0,1024,1024)]
    items={}
    def key(name):
        x,y=dims[name]
        return -(x*y,max(x,y),min(x,y),x+y)[mode%4]
    for name in sorted(dims,key=key):
        cand=[]
        w,h=[round(v*scale)+10 for v in dims[name]]
        for a,b,c,d in spaces:
            for r,x,y in ((False,w,h),(True,h,w)):
                if x<=c and y<=d:
                    lo,hi=sorted((c-x,d-y))
                    cand.append(([(lo,hi),(c*d-x*y,lo),(hi,lo),(b+y,a)][mode//4],a,b,x,y,r))
        if not cand:return
        _,x,y,w,h,rot=min(cand)
        items[name]=(x+5,y+5,h-10 if rot else w-10,w-10 if rot else h-10,rot)
        temp=[]
        for a,b,c,d in spaces:
            if x>=a+c or x+w<=a or y>=b+d or y+h<=b:temp.append((a,b,c,d));continue
            if a<x:temp.append((a,b,x-a,d))
            if b<y:temp.append((a,b,c,y-b))
            if a+c>x+w:temp.append((x+w,b,a+c-x-w,d))
            if b+d>y+h:temp.append((a,y+h,c,b+d-y-h))
        spaces=[]
        for i,(a,b,c,d) in enumerate(temp):
            if c<18 or d<18:continue
            if any(x<=a and y<=b and x+w>=a+c and y+h>=b+d for j,(x,y,w,h) in enumerate(temp) if i!=j):continue
            spaces.append((a,b,c,d))
    return items
tiles=layout(1.08,7)
def atlasuv(pic,u,v):
    x,y,w,h,r=tiles[pic]
    a,b=u*w,v*h
    return ((x+(b if r else a))/1024,(y+(a if r else b))/1024)
def c(v):
    if isinstance(v,str):return np.array(tuple(bytes.fromhex(v)),np.float32)
    return v
def clip(t):return np.clip(t,0.,1.)
def s(t):
    a=clip(t)
    return a*a*(3-2*a)
def lerp(a,b,t):return c(a)+(c(b)-c(a))*clip(t)[...,None]
def shade(a,x,col=(1,1,1)):return c(a)+np.asarray(x)[...,None]*np.array(col,dtype='f')
def grad(a,pts):
    steps,cols=zip(*pts)
    cols=np.array([c(z) for z in cols]).T
    return np.stack([np.interp(a,steps,x) for x in cols],-1).astype('f')
def g(d,width):return exp(-((d/width)**2))
def band(d,width,blur):return s((width+.5*blur-abs(d))/blur)
def inside(d,edge):return s(.5-d/edge)
def fract(x):return x-np.floor(x)
def dist(x):return abs(fract(x+.5)-.5)
def seg(x,y,a,b,p,q):
    f=clip(((x-a)*(p-a)+(y-b)*(q-b))/((p-a)**2+(q-b)**2))
    return hyp(x-a-f*(p-a),y-b-f*(q-b))
def rect(x,y,w,h,r):
    u,v=abs(x)-w+r,abs(y)-h+r
    return hyp(mx(u,0),mx(v,0))+mn(0,mx(u,v))-r
def hash2(x,y):return fract(np.sin(x.astype('d')*123.37+y.astype('d')*371.9+3.8)*43758.5).astype('f')*2-1
def noise(x,y):
    a,b=np.floor(x),np.floor(y)
    u,v=s(x-a),s(y-b)
    return (hash2(a,b)*(1-u)+hash2(a+1,b)*u)*(1-v)+(hash2(a,b+1)*(1-u)+hash2(a+1,b+1)*u)*v
def tooth(u,v):return noise(u*9,v*9)*.4+noise(u*26,v*26)*.4+noise(u*84,v*84)*.46+noise(u*180,v*180)*.49
def anchor(x,y):
    q=abs(x)
    a=mn(abs(hyp(x,y-.62)-.175)-.066,seg(x,y,0,.41,0,-.7)-.078)
    a=mn(a,seg(q,y,0,.24,.36,.24)-.066)
    a=mn(a,seg(q,y,0,-.624,.41,-.446)-.069)
    a=mn(a,seg(q,y,.404,-.447,.64,-.183)-.069)
    a=mn(a,mx(mx(-1.28*(q-.40)-y-.27,y-.04+.35*(.685-q)),q-.695-(y+.2)*.23))
    return mn(a,mx(q*.91-y-.81,y+.58))
def star(x,y):
    t=atan(y,x)+pi/2
    a=abs((t+pi/8)%(pi/4)-pi/8)
    return hyp(x,y)*(1+2.5*sin(a))-(.79+.21*cos(4*t)),sin(8*t)
def icon(a,x,y,kind='anchor',light='ffce56',dark='bd601d'):
    if kind=='anchor':
        d=anchor(x,y)
        a=shade(a,-53*g(anchor(x-.005,y+.075),.094))
        mat=lerp(dark,light,.58+y*.48)
        mat=shade(mat,78*clip((d-anchor(x+.04,y-.052))/.075))
    else:
        d,p=star(x,y)
        a=shade(a,-28*g(star(x,y+.06)[0],.072))
        mat=lerp(dark,light,.55+.44*np.sign(p))
        mat=shade(mat,30*y+25*g(hyp(x,y),.23))
    return lerp(a,mat,inside(d,.033))
def bolt(a,x,y,r=1,silver=False):
    x,y=x/r,y/r
    d=hyp(x,y)
    a=shade(a,-58*g(hyp(x,y+.18),1.26)+27*g(hyp(x,y+.12)-1.24,.12))
    shine=grad(y,[(-1,'66301a'),(-.73,'a65319'),(-.38,'d87a1e'),(.22,'ffbe3a'),(.75,'ffda66'),(1,'ffe597')])
    if silver:shine=grad(y,[(-1,'2d2530'),(-.5,'44495a'),(.36,'919ba0'),(1,'d2dfdc')])
    shine=shade(shine,92*g(hyp(x+.35,y-.42),.34)+28*g(d-.84,.115)-57*clip((d-.86)*8))
    return lerp(a,shine,inside(d-1,.13))
def brass(u,v,phase=0):
    p=tau*(u-phase)
    f=.46+.36*cos(p)+.13*cos(3*p+sin(5*v))+.025*noise(u*18,v*9)
    a=grad(f,[(0,'733019'),(.17,'ae5518'),(.48,'e78f23'),(.75,'ffbf39'),(.98,'ffe580')])
    return shade(a,75*g(dist(u-phase+.12+.025*sin(v*6)),.043)+42*g(dist(u-phase-.244),.021)+6*tooth(u,v),(1,1,1.2))
def stripes(d):return (g(d,.05)+.6*g(d-.069,.014)+.32*g(d+.18,.025))
def bubble(x,y):
    r=hyp(x,y)
    a=grad(r,[(0,'abe5f0'),(.67,'c7f2f2'),(.87,'fefff9'),(1,'68b5d6')])
    return shade(a,26*y+84*g(hyp(x+.36,y-.42),.27)+27*g(hyp(x-.35,y+.54),.21))
def water(u,v,sink=False):
    x,y=u*2-1,v*2-1
    r=1+rect(x,y,1,1,.23) if sink else hyp(x,y)
    a=grad(r+.04*noise(x*5,y*5),[(0,'81e6ed' if sink else 'b9f5ec'),(.57,'4ac4df' if sink else '76dad8'),(.8,'37adc9' if sink else '4bb8be'),(.93,'248caa' if sink else '288d9d'),(1,'215470')])
    a=shade(a,10*noise(6*x,y*8)+4*tooth(u,v)+11*y+6*sin(9*x+6*y))
    c1=x+.04*sin(17*y+sin(5*x))+.043*noise(x*5,y*6)
    c2=y+.042*sin(17*x+sin(5*y))
    p=sin(c1*8+c2*5)+cos(c2*10-2*c1)
    a=shade(a,(21*g(p,.25)+13*g(p-.45,.46))*clip(.5+noise(x*4,y*3)),(1,.86,.69))
    a=shade(a,51*g(r-.892+.013*sin(12*x+8*y),.009)*clip(.34+sin(x*7-y*4)))
    for xx,yy,w,h in ([(-.4,.19,.202,.115),(.52,-.39,.28,.092),(.22,-.67,.09,.033)] if sink else [(-.41,.35,.36,.135),(.33,-.24,.32,.112),(.22,.48,.174,.058),(-.33,-.49,.205,.067)]):
        d=hyp((x-xx)/w,(y-yy-.075*(x-xx))/h)
        k=clip((x-xx)/w*2*(1 if xx<0 else -1)+.45)
        a=shade(a,g(d-1,.115)*k*70+g(d-.82,.126)*k*-14)
    if sink:
        a=shade(a,-36*g(hyp(x,y-.64),.35))
        # submerged annular drain, glassy foam ring beneath spout
        xx=x+.008*sin(y*24)
        yy=y+.048+.009*sin(23*x)
        radius=hyp(xx,yy*.91)
        dr=grad(radius,[(0,'2e6b83'),(.111,'2d6983'),(.129,'699fa5'),(.14,'e1f1db'),(.165,'6eb2c0'),(.18,'1b7898')])
        dr=shade(dr,60*g(radius-.09,.012)*clip(cos(atan(yy,xx)*6)) + 23*g(radius,.035))
        a=lerp(a,dr,.62*inside(radius-.181,.034))
        w=hyp(x*.9,y-.586)
        a=shade(a,51*g(w-.132,.01)*clip(.34+.86*sin(21*x))+22*g(w-.213,.009))

        rng=np.random.default_rng(24)
        for i,(cx,cy,radius) in enumerate(foam):
            dx,dy=x*350-cx,y*316-29-cy
            d=hyp(dx,dy)
            a=shade(a,-35*g(d-radius,18))
            for k in range(10):
                f=rng.random()*tau
                l=radius*rng.uniform(.53,1.65)
                rr=rng.uniform(6,23)
                qx,qy=(dx-l*cos(f))/rr,(dy-l*sin(f))/rr
                q=hyp(qx,qy)
                t=lerp('76d1e7','faffff',.32+qy*.38+q*.36)
                a=lerp(a,t,inside(q-1,.22))
                a=shade(a,51*g(hyp(qx+.34,qy-.47),.31))
            if i in [2,4]:a=lerp(a,bubble(dx/radius,dy/radius),inside(d-radius,2))
    else:
        for xx,yy,rr in [(.51,.23,.058),(.398,.31,.026),(-.67,-.15,.047),(-.55,-.16,.026),(-.13,.685,.036)]:
            d=hyp(x-xx,y-yy)
            a=shade(a,45*g(d-rr,.011)-21*g(d-rr-.014,.012)+80*g(hyp(x-xx+.31*rr,y-yy-.46*rr),rr*.34))
    return a
def cooking(pic,u,v,x,y,r,t,n):
    if pic=='enamel':
        a=grad(v,[(0,'111e29'),(.045,'425567'),(.077,'364758'),(.1,'172132'),(.143,'163746'),(.24,'16536a'),(.32,'1c6681'),(.49,'207f97'),(.58,'227a96'),(.66,'185467'),(.69,'143245'),(.73,'16516b'),(.786,'31849c'),(.838,'4baac1'),(.858,'79c5cb'),(.893,'2e6e89'),(.928,'13364a'),(.965,'165064'),(1,'142a3d')])
        f=12*cos(tau*(u-.4))+6*sin(8*pi*u)+7*n
        a=shade(a,f)
        k=u+.007*sin(10*v)+.004*n
        light=stripes(k-.426)+.68*stripes(k-.84)+.65*stripes(k-.13)+.47*stripes(k-.628)
        a=shade(a,(43*g(v-.55,.089)+19*g(v-.32,.18))*light,(.96,1,.88))
        a=shade(a,67*g(v-.839,.018)*(.46+light)+100*light**2*g(v-.845,.049))
        a=shade(a,24*g(v-.145,.015)*light,(1,.63,.35))
        d=abs(v-.46)
        a=shade(a,-27*g(d-.082,.011))
        a=lerp(a,shade('ffe9c2',-13+f*.88+21*light+9*sin(28*v)),inside(d-.073,.009))
        a=shade(a,27*g(v-.528,.008))
        dx,dy=(u-.5)*14.15,(v-.453)*2.76
        rd=hyp(dx,dy)
        a=shade(a,-73*g(hyp(dx,dy+.052),.54))
        a=lerp(a,grad(rd,[(0,'297c90'),(.33,'135168'),(.398,'112e43'),(.412,'98441a'),(.428,'ffad23'),(.467,'ffdf7a'),(.488,'b3661d'),(.50,'612e21')]),inside(rd-.504,.022))
        a=icon(a,dx/.427,dy/.427)
        for i in [.25,.75]:a=shade(a,-56*g(hyp((u-i)/.073,(v-.512)/.126),1.))
        # short, broken drybrush highlights at the lip and heel
        for height in (.069,.79,.855):
            w=noise(u*89,v*25)
            a=shade(a,g(v-height-.005*w,.009)*clip(w*2-.25)*74,(1,.92,.78))
        return a
    if pic=='soup':return water(u,v)
    if pic=='grip':
        d=mn(v,1-v)
        return shade(brass(u,v,.5),-83*g(d,.06)+19*g(d-.103,.024)-50*g(d-.146,.018)+28*g(d-.181,.015))
    if pic=='ironside':
        a=grad(v,[(0,'262230'),(.075,'444350'),(.17,'211f2c'),(.23,'443642'),(.385,'45404a'),(.485,'4f525d'),(.516,'262333'),(.571,'656475'),(.625,'b6a89c'),(.672,'d3c7ac'),(.72,'5d6069'),(.82,'42434e'),(.95,'2a2a38'),(1,'31303b')])
        lit=stripes(u-.35)+.67*stripes(u-.84)
        a=shade(a,8*tooth(2*u,1.3*v)+n*4+9*sin(8*pi*u)+lit*(22+72*g(v-.65,.074)))
        for i in [.477,.568]:a=bolt(a,u-i,(v-.816)*.21,.013,True)
        return a
    if pic=='iron':
        a=grad(r,[(0,'655961'),(.5,'55505b'),(.86,'41404e'),(1,'31303b')])
        rng=np.random.default_rng(40)
        for i in range(30):
            j,k=rng.uniform(-.72,.72,2)
            z=rng.uniform(-.3,.5)
            a=shade(a,(14+rng.uniform(-26,12))*g(seg(x,y,j,k,j+z,k+.41*z),.008)*g(r,.8))
        return shade(a,8*n+7*noise(u*126,v*118)+3*sin(155*r+3*n)+4*sin(r*70+n)+11*g(hyp(x+.47,y+.19),.42),(1,.88,.82))
    if pic=='panhandle':
        a=wood(u,v,1,'rose')
        a=shade(a,34*cos(tau*(u-.5))-15+42*g(u-.365,.057)+21*g(v-.92,.033)-39*g(v-.25,.035))
        a=lerp(a,shade(brass(u,v,.5),-63*g(v,.07)+38*g(v-.17,.012)-59*g(v-.23,.023)),inside(v-.224,.006))
        a=bolt(a,u-.5,(v-.347)*1.51,.044)
        q=hyp((u-.5)*1.55,v-.778)
        return lerp(a,grad(q,[(0,'321e22'),(.061,'572924'),(.075,'a45027'),(.085,'ffbd52'),(.10,'9e4e23')]),inside(q-.101,.008))

def dining(pic,u,v,x,y,r,t,n):
    if pic=='porcelain':return shade('cfba9e',14*g(r,.55)-17*r+3*n)
    if pic=='plateside':
        a=grad(v,[(0,'b59177'),(.11,'dbc69e'),(.18,'956f58'),(.35,'c3a98d'),(.697,'e8d2b7'),(.726,'ad6426'),(.791,'fcd369'),(.829,'17374b'),(.9,'15546f'),(1,'247c8b')])
        return shade(a,9*sin(tau*3*u)+11*cos(tau*(u-.4))+4*n)
    if pic in ('plate','leftovers'):
        a=grad(r,[(0,'fffdf0'),(.42,'fff9e7'),(.56,'f6e7ce'),(.621,'e3c8a5'),(.676,'fffdf0'),(.735,'fff6e0'),(.864,'fff6de'),(.877,'fef2d5'),(.887,'b06e26'),(.898,'ffcf5c'),(.91,'16465e'),(.945,'227e90'),(.965,'319ca5'),(1,'174157')])
        a=shade(a,(7*sin(t*2)+6*y-4*x)+4*n+g(r-.962,.013)*(22+83*clip(cos(3*t-.7))**10)+27*g(r-.692,.013)*clip(-x-.6*y))
        a=icon(a,x/.113,(y-.785)/.113,'star')
        for q in [-1,1]:
            a=bolt(a,x-.17*q,y-.77,.019)
        if pic=='plate':return a
        a=lerp(a,shade('a2a598',12*n+31*y),.24+.45*s((r-.87)*20))
        dx,dy=x+.08,y-.008
        d=hyp(dx,dy)
        th=atan(dy,dx)
        scratch=.012*noise(x*17,y*22)+.02*noise(x*7,y*7)
        a=lerp(a,'c05a20',(.48+.2*noise(12*x,12*y))*band(d-.446+scratch,.055+.033*cos(3*t),.025)*s(1+sin(2*th+5)))
        a=lerp(a,'e99539',.36*inside(d-.464+scratch,.057))
        for k,(cx,cy,w,h,rot) in enumerate(bits):
            dx,dy=x*345-cx,y*345-cy
            ex=(cos(rot)*dx+sin(rot)*dy)/w
            ey=(-sin(rot)*dx+cos(rot)*dy)/h
            q=hyp(ex,ey)
            a=lerp(a,['ac461b','809630','e34113','b25109'][k],.77*inside(q-1.15+scratch*7,.18))
            a=shade(a,-83*g(hyp(ex-.07,ey+.14),1.014))
        rng=np.random.default_rng(711)
        for i in range(35):
            rr,ang=rng.uniform(.34,.76),rng.uniform(-pi,pi)
            q=hyp(x-rr*cos(ang),y-rr*sin(ang))
            r1=rng.uniform(.007,.031)
            a=lerp(a,['bc5812','d04912','a9a92a'][i%3],inside(q-r1,.01)*.86)
            a=shade(a,26*g(q,r1*.59))
        return a
    if pic.startswith('crumb'):
        x,y=x*1.325,y*1.425
        r=hyp(x,y)
        if pic=='crumb0':
            d=hyp(x,y-.14*x*x)+.052*n
            a=grad(d,[(0,'ffda74'),(.5,'ffaf43'),(.7,'e7791c'),(.84,'b74f17'),(1,'883720')])
            for i in [-.42,-.03,.39]:a=shade(a,-58*g(x-.27*y-i,.046)*g(y,.58)+25*g(x-.27*y-i-.08,.056)*g(y,.58))
            return shade(a,14*n+9*y)
        if pic=='crumb1':
            a=grad(r,[(0,'8fb528'),(.44,'b1d332'),(.75,'83b534'),(.97,'377029')])
            k=mn(abs(y-.084*sin(x*4)),dist((x-abs(y)*.56)*2)*.49)
            return shade(a,67*g(k,.048)*g(r,.78)+13*n+17*y,(1,.87,.33))
        if pic=='crumb2':
            y-=.37*x*x
            a=grad(hyp(x,y*1.32),[(0,'f44815'),(.49,'fd7038'),(.67,'ffac42'),(.746,'ff3814'),(1,'aa2119')])
            for z in [-.46,-.24,.18,.43]:
                a=shade(a,92*g(hyp(x-z,(y+.048)*.56),.067),(1,1,.6))
            return shade(a,10*n+17*y)
        return shade('fb9122',20*n-62*r*r+29*y)
def wood(u,v,count=1,style='oak',seams=True):
    # cross grain, length grain, plank count
    q=u*count
    off=hash2(np.floor(q),np.floor(q)*0)
    y=v+off*1.23
    j=noise(q*2,y*4)
    ripple=.09*noise(q*1.6,y*2)+.023*noise(q*4,y*4)+.005*sin(y*24)
    k=q+ripple+.025*sin(q*12+y*5)
    gr=noise(k*9,y*3.8)
    n=noise(k*27,y*9.1)
    fiber=noise(k*50,y*22)
    z=noise(k*2.5,y*2.8)*11+gr*11+n*6+fiber*5-12*g(dist(k*5+.44*gr),.09)+6*j+11*off
    # a few whorls
    d=hyp(fract(q)-.45-.15*off,(v-.5-off*.31)*2.54)
    z+=(-33*g(d,.063)+9*sin(d*53+gr)*g(d,.27))
    if seams:z+=-46*g(dist(q),.046)-37*g(dist(q+.011*j),.016)+27*g(dist(q-.057),.025)+11*g(dist(q+.065),.016)
    a,col,amt={'oak':('d48a44',(1,.89,.67),1),'honey':('e49a51',(1,.94,.73),.98),'maple':('ffd483',(.79,1,1),.72),'rose':('b2582d',(1,.78,.59),.85),'blue':('247e92',(.66,1,1),.64),'walnut':('9d5d36',(1,.78,.63),.97)}[style]
    return shade(a,z*amt,col)
def timber(pic,u,v,x,y,r,t,n):
    if pic=="rackedge":return shade(wood(v,u,1,"blue",False),-50*g(v,.3)+26*g(v-.85,.12)+25*v)
    if pic=='underwood':return shade(wood(u,v,5,'walnut'),-23+8*n)
    if pic=='board':
        a=wood(u,v,5,'maple')
        px,py=380*x,290*y-20
        d=rect(px,py+20,335,247,49)
        dh=hyp(px+284,py-174)
        # routed channel runs around the handhold
        d=mx(d,62-dh)
        a=shade(a,-49*g(d,5.1)+28*g(d-7,3)+10*g(d+6,3)-49*g(dh-36,7)+4*n,(.89,1,.88))
        a=shade(a,22*g(rect(px,py+20,366,275,42),6))
        rng=np.random.default_rng(321)
        for i in range(26):
            qx,qy=rng.normal(0,75),rng.normal(-55,42)
            ang=rng.choice([1.05,2.1,-.46])+rng.normal(0,.21)
            l=rng.uniform(30,93)
            d=seg(px,py,qx,qy,qx+l*cos(ang),qy+l*sin(ang))
            a=shade(a,-29*g(d,1.6)+9*g(d-3,1.6))
        # knife contact and soft falloff
        ax,ay=px+68,py-150
        q=ax*.994+ay*.11
        z=ay*.994-ax*.11
        d=mn(rect(q-184,z,117,52,14),mn(seg(q,z,26,31,127,-6)-29,seg(q,z,307,10,455,10)-34))
        return shade(a,-72*inside(d,24)-33*g(d,28),(1,.91,.8))
    if pic=='boardedge':
        return shade(wood(v,u,1,'honey',False),-47*g(v,.25)+41*g(v-.84,.16)+25*v+9*sin(6*pi*u))
    if pic=='hole':return shade(wood(v,u,1,'walnut',False),-62+91*g(v-1,.15)+17*v)
    if pic=='blade':
        h=(y+.93-.48*mx(0,-x*1.7)**2)
        a=grad(u+.093*y,[(0,'8999a6'),(.224,'e7fbfb'),(.388,'afbac6'),(.46,'d6e4e8'),(.77,'8292a7'),(.92,'b7bec3'),(1,'5e4b49')])
        a=shade(a,8*n+5*noise(u*4,v*50)+30*g(v-.895,.023))
        return lerp(a,shade('fffff4',-38*g(h-.31,.09)-48*g(h,.06)),inside(h-.34,.028))
    if pic=='bladeedge':return shade('657385',y*33)
    if pic=='knife':
        a=shade(wood(u,v,1,'rose',False),cos(tau*(u-.935))*32-33+26*g(u-.069,.026)+29*g(u-.845,.029)-35*g(v-.23,.076))
        a=lerp(a,shade(brass(u,v,.955),24*g(v-.139,.025)-59*g(v-.19,.02)),inside(v-.2,.022))
        for p in [.35,.591,.822]:a=bolt(a,dist(u-.937),v-p,.055)
        return a
    if pic=='end':return shade('783820',8*n+12*sin(r*25)-11*r)
    if pic in ('rack','floor','backfloor','head'):
        if pic=='head':
            a=wood(v,u,5,'honey')
            a=shade(a,12-65*g(r-.853,.054)-32*g(r-.81,.133)+5*n)
            b=shade(wood(t/tau+.25,r,20,'oak'),-87*g(r-.856,.014)+33*g(r-.904,.013)+29*g(r-.988,.016)+22+4*sin(102*r+n))
            a=lerp(a,b,inside(.873-r,.007))
            d=hyp(x-.37,y-.36)
            a=shade(a,-74*g(d-.103,.015)-49*g(d,.116)+27*g(d-.13,.011))
            return lerp(a,shade('b8642a',15*y+13*cos(d*112)+11*n),inside(d-.092,.014))
        if pic=='rack':
            a=wood(u,v,7,'blue')
            d=rect(x,y,.88,.88,.11)
            a=shade(a,-52*g(d,.022)+41*g(d-.039,.014)+26*g(d+.049,.018)+34*g(d-.11,.021)+13*y+7*n)
            a=shade(a,-45*g(hyp(abs(x)-.835,abs(y)-.835),.155)-30*g(y+.88,.049)-28*g(y-.90,.04))
            a=lerp(a,'fdca64',.92*band(d-.072,.008,.009)*s((.27-mn(abs(x),abs(y)))*11))
            a=lerp(a,shade('165970',5*n+10*y),.87*inside(r-.33,.02))
            a=lerp(a,'f1b45a',band(r-.318,.009,.012))
            return icon(a,x/.275,y/.27,'anchor','ffdf7c','dc9040')
        op=pic=='backfloor'
        a=wood(v if op else u,u if op else v,5,'oak' if op else 'walnut')
        d=mn(1-abs(x),1-y if op else 1-abs(y))
        a=shade(a,-77*g(d,.092)-25*g(d,.24)+5*n+6*y+8*g(r,.67))
        # subtle shipping brand with fish in a circular seal
        px,py=x+.03,y-.04
        f=hyp(px,py)
        k=mn(abs(f-.33)-.009,abs(f-.375)-.005)
        k=mn(k,mx(hyp((px+.04)*.62,py)-.124,.019-hyp(px+.131,py-.024)))
        k=mn(k,mx(abs(py)-.79*(px-.107),px-.246))
        a=lerp(a,'653521',inside(k,.011)*clip(.41+.24*n))
        return a
    if pic in ('wall','backwall','endpost'):
        if pic=='endpost':
            a=shade(wood(u,v,1,'walnut'),24*y)
            return bolt(a,x+.19,y*2.29-.61,.29)
        op=pic=='backwall'
        q=fract(u*3) if op else fract(u-.038)
        d=mn(q,1-q)
        a=wood(v,u*2.2,1,'oak' if op else 'honey',False)
        a=shade(a,np.interp(v,[0,.06,.09,.355,.426,.468,.563,.646,.92,1],[-52,-14,-25,8,30,40,27,-14,-25,-77])+n*3)
        a=shade(a,33*clip(noise(u*84,v*29)*1.5-.29)*g(v-.43,.032)+29*g(v-.427,.015)+27*g(v-.549,.016)-21*g(v-.638,.012)-22*g(d-.131,.024))
        iron=shade('4c4650',n*8+13*sin(q*60)+30*g(d-.039,.014)+47*g(v-.438,.022)+32*g(v-.544,.018)+13*sin(v*24)+21*band(v-.5,.058,.02)-39*g(d-.126,.009))
        for p in [.219,.788]:
            iron=bolt(iron,d-(.068 if op else .078),(v-p)*(.487 if op else .357),.026 if op else .026)
        mask=inside(d-.125,.006)
        if op:
            mask=inside(d-.115,.012)*inside(abs(v-.516)-.471,.021)
        a=lerp(a,iron,mask)
        if not op:
            b=rect(q-.50,(v-.22)*.355,.143,.029,.027)
            a=shade(a,39*g(b-.013,.006)-31*g(b,.008))
            a=lerp(a,shade('532b1e',-19*g(v-.258,.046)+6*n),inside(b,.011))
            b=rect(q-.50,(v-.776)*.355,.145,.03,.029)
            a=shade(a,-42*g(b,.011)+26*g(b-.018,.008))
            a=lerp(a,shade('643518',10*n+12*y),inside(b,.012))
        return a
    if pic=='staves':
        a=wood(fract(u+.025),v,20,'oak')
        a=shade(a,12*cos(tau*(u-.42))+9*sin(3*tau*u)+14*v-53*g(v,.074)+23*g(v-.98,.032)+5*n)
        for mid,h in [(.201,.049),(.799,.055)]:
            d=abs(v-mid)-h
            a=shade(a,-83*g(d,.023)-36*g(d,.051))
            lit=(stripes(u-.405)+.66*stripes(u-.895)+.46*stripes(u-.109))
            b=shade('4c4650',11*n+lit*38+8*sin(16*pi*u)+9*cos(31*v)-27*g(d,.008)+g(v-mid-h+.014,.008)*(45+28*lit)+19*g(v-mid+h-.011,.004))
            b=bolt(b,(fract(u*10)-.5)/10,(v-mid)*.404,.0105)
            a=lerp(a,b,inside(d,.004))
        return a
def hardware(pic,u,v,x,y,r,t,n):
    if pic=='water':return water(u,v,True)
    if pic=='bubble':return bubble(x,y)
    if pic=='basin':
        q=rect(x*450,y*420,367,332.5,83)
        z=rect(x*450,y*420+29,367,332.5,83)
        a=shade('fff7e7',4*n-19*g(z,14)+13*g(z-18,7)-10*g(rect(x*450,y*420,436,404,92),12)-6*x)
        for i in [-1,0,1]:
            a=shade(a,-103*g(hyp(x*450-i*146,y*420-353),49))
        return a
    if pic in ('china','chinain'):
        return shade('ffeed7',3*n+8*cos(tau*(u-.42))+(-7-64*v if pic=='chinain' else -73+94*v+11*g(v-.73,.073)))
    if pic=='brass':return shade('ffbd42',33*y-56*r*r+65*g(r-.79,.1)+64*g(hyp(x+.37,y-.35),.25))
    if pic in ('hot','cold'):
        hot=pic=='hot'
        a=shade('eb4e25' if hot else '187fa8',7*n+11*y-19*g(r-.83,.082)+53*g(r-.72,.06))
        return lerp(a,'fff6cd',inside(r-.408,.05))
    if pic.startswith('valve'):
        a=shade(brass(u,v,.4),-61*g(v,.116)-68*g(v-.398,.099)+26*g(v-.201,.029))
        return lerp(a,shade('e74b27' if pic=='valver' else '197ba0',9*sin(tau*u)+12*cos(tau*4*u)+46*g(v-.849,.071)-56*g(v-.5,.173)+48*g(dist(u*4-.735),.104)*g(v-.789,.182)),inside(.56-v,.015))
    if pic in ('tap','post','rail'):
        d=mn(v,1-v)
        a=brass(u,v,.36 if pic!='rail' else .26)
        if pic=='post':
            a=shade(a,-68*g(v,.086)+33*g(v-.09,.026)-59*g(v-.156,.027)+35*g(v-.192,.02)-67*g(v-.756,.031)+58*g(v-.91,.044))
            a=lerp(a,shade('105370',26*sin(6*pi*u)),band(v-.724,.029,.009))
        if pic=='tap':
            a=shade(a,-56*g(v-.012,.032)+45*g(v-.044,.014)-70*g(v-.091,.013)-63*g(v-.872,.016)+42*g(v-.907,.012)-52*g(v-1,.027)+35*g(v-.523,.076))
        if pic=='rail':
            a=shade(a,-88*g(d,.024)+37*g(d-.043,.016))
        return a
    if pic in ('pewter','lidtrim'):
        light=stripes(u-.34)+.7*stripes(u-.78)
        a=grad(v,[(0,'434454'),(.14,'6e707e'),(.28,'909da3'),(.36,'c0c3b9'),(.42,'a7acaa'),(.52,'aebdc6'),(.67,'d1d6ca'),(.76,'53535c'),(1,'21202d')])
        return shade(a,7*n+8*cos(u*6*pi)+light*44)
    if pic=='hinge':
        a=shade(brass(u,v,.15),-64*g(abs(y)-.89,.06)+48*g(v-.56,.087)-46*g(v-.78,.04))
        return bolt(a,u-.125,(v-.328)*.52,.05,True)
    if pic in ('dark','chute'):return shade('262433' if pic=='dark' else '111321',5*n-8*r+13*g(r-.98,.08))
    if pic in ('lid','lidback','coaming'):
        a=shade('94a5ac',7*n+14*sin(t*3)+7*sin(t*6+.39)+5*y+4*sin(70*r+n))
        a=shade(a,33*g(r-.974,.017)+12*g(r-.89,.084)-27*g(r-1,.024))
        if pic=='coaming':
            a=shade(a,48*g(r-.815,.013)-32*g(r-.836,.009))
            q=abs(fract((t/tau+.25)*10+.5)-.5)/10*tau
            a=bolt(a,q*r,r-.891,.051)
            return shade(a,-70*g(y-.681,.103)*g(x,.62))
        a=shade(a,-29*g(r-.823,.013)+35*g(r-.845,.019)-37*g(r-.73,.12))
        if pic=='lid':
            a=lerp(a,shade('405364',7*n+22*r+6*y),inside(r-.768,.022))
            a=shade(a,-46*g(r-.744,.105))
            # fish skeleton painted on the underside
            px,py=(x+.043)*1.04-(y-.315)*.266,(y-.315)*1.04+(x+.043)*.266
            k=abs(py)-.033
            k=mx(k,abs(px)-.366)
            for b in [-.128,.046,.22]:
                k=mn(k,seg(px,abs(py),b,0,b+.058,.167)-.029)
            k=mn(k,mx(mx(abs(py)-.398*(px+.693),px+.221),.048-hyp(px+.392,py-.024)))
            k=mn(k,mx(abs(py)-.846*(px-.303),px-.535))
            a=lerp(a,shade('ffdf97',5*n+26*y),inside(k,.011))
        else:a=icon(a,x/.66,y/.66,'anchor','f8ebbb','9f754c')
        return a
    if pic=='bitts':
        a=grad(v,[(0,'152233'),(.077,'304454'),(.134,'243043'),(.169,'516678'),(.22,'253447'),(.245,'151c2f'),(.32,'273449'),(.42,'11162b'),(.53,'172139'),(.6,'16273b'),(.655,'111c30'),(.707,'303144'),(.77,'373953'),(.84,'474e69'),(.913,'556078'),(1,'434f64')])
        light=stripes(u-.378)+.67*stripes(u-.824)
        return shade(a,6*n+light*(13+62*g(v-.865,.073))+24*g(v-.779,.012)+12*cos(tau*u*3)*g(v-.8,.26))
    if pic in ('foot','crown'):
        a=shade('48566d',6*n+18*y-6*x+23*g(r-.91,.045))
        if pic=='foot':
            return bolt(shade(a,-49*g(r-.71,.17)),abs(x)-.731,abs(y)-.731,.116)
        a=shade(a,-42*g(r-.74,.017)+25*g(r-.71,.019)+26*g(hyp(x+.44,y-.35),.24))
        a=lerp(a,'fdb646',band(r-.778,.018,.011))
        return icon(a,x/.6,y/.6,'star','fee295','be762c')
    if pic in ('rope','lifeline'):
        outer=pic=='lifeline'
        q=u*(30 if outer else 18)+v*3-.09*sin(tau*v)
        lift=cos(tau*(v-(.49 if not outer else .72)))
        a=shade('f5cc84',47*lift-39+31*cos(tau*(q-.41))-65*g(dist(q),.088)+7*sin(tau*q*5)+6*n+13*sin(tau*3*u),(1,1,.8))
        if outer:
            d=dist(u*4)
            a=lerp(a,shade(brass(v,u,.78),-82*g(d-.06,.01)),inside(d-.16,.011))
        return a
    if pic=='canvas':
        q=dist(u*4-.5)
        d=q-.248
        lits=cos(tau*(v-.72))
        light=cos(tau*u-.40)*cos(tau*v)+.22*sin(4*pi*u)
        a=lerp('ef4926','fff4df',inside(-d,.009))
        a=shade(a,-19+20*lits-43*light-25*g(v-.51,.072)-28*g(dist(v),.079)+6*n+9*sin(tau*4*u),(1,1,.93))
        a=shade(a,46*g(v-.731-.103*cos(tau*u),.059)*(.71+.56*cos(5*tau*u))+37*g(v-.239,.068))
        a=shade(a,-56*g(abs(d)-.013,.016)+36*g(d+.029,.012)+19*g(d-.039,.017)-31*g(dist(v-.5),.01))
        return a
def paint(name,u,v):
    x,y=u*2-1,v*2-1
    r,t,n=hyp(x,y),atan(y,x),tooth(u,v)
    for fn in (cooking,dining,timber,hardware):
        a=fn(name,u,v,x,y,r,t,n)
        if a is not None:return a
    raise ValueError(name)
def atlas(samples=2):
    full=np.zeros((1024,1024,3),'f')+49
    for name,(a,b,w,h,rot) in tiles.items():
        y,x=np.mgrid[:h*samples,:w*samples].astype('f')
        pic=paint(name,(x+.5)/(w*samples),(y+.5)/(h*samples))
        pic=pic.reshape(h,samples,w,samples,3).mean(axis=(1,3))
        if rot:pic=pic.transpose(1,0,2)
        pic=np.pad(pic,((5,5),(5,5),(0,0)),'edge')
        full[b-5:b-5+pic.shape[0],a-5:a-5+pic.shape[1]]=pic
    return np.clip(full,0,255).astype('uint8')
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(atlas()[::-1]).save('tmp/atlas.png')
