"""Paint the atlas, in sRGB, in the local coordinates of each garment."""
import bpy, os, numpy as np
from numpy import sin,cos,pi,exp,sqrt,minimum as mn,maximum as mx,abs,hypot,interp,clip
from sculpt import charts,fx,fz
def sat(t):return clip(t,0,1)
def col(c):
    if isinstance(c,str):return np.array(tuple(bytes.fromhex(c)),float)
    return np.asarray(c)
def a(x):return np.asarray(x)[...,None]
def mix(c,d,t):return col(c)+(col(d)-col(c))*a(sat(t))
def add(c,t,tint=(1,1,1)):return col(c)+a(t)*tint
def shade(c,x,steps):
    return np.stack([interp(x,[k for k,v in steps],[col(v)[i] for k,v in steps]) for i in range(3)],-1)
def g(x):return exp(-x*x)
def bell(x,y,w,h):return g(x/w)*g(y/h)
def fill(d,r=.65):return sat(.5-d/(2*r))
def spot(x,y,w,h):return fill((hypot(x/w,y/h)-1)*min(w,h))
def line(x,y,p,q,r=0):
    u,v=p;du,dv=q[0]-u,q[1]-v
    t=sat(((x-u)*du+(y-v)*dv)/(du*du+dv*dv))
    return hypot(x-u-t*du,y-v-t*dv)-r
def poly(x,y,points):
    d=1e4
    inside=np.zeros(x.shape,bool)
    for p,q in zip(points,points[1:]+points[:1]):
        d=mn(d,line(x,y,p,q))
        if p[1]!=q[1]:inside^=((p[1]>y)!=(q[1]>y))&(x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0])
    return np.where(inside,-d,d)
def floss(x,y):
    return 3*sin(x*1.65+2*sin(.046*y))+2.6*sin(3.4*x+y*.063+1.6*sin(x*1.6))+3*cos(x*.82+sin(y*.08))+1.7*cos(x*2.82+y*.045)+3.4*sin(x*.36+cos(y*.034))
def wool(x,y):
    return 1.65*cos(2.7*x+1.9*y+sin(y*.29))+1.2*sin(2*x-2.6*y+sin(x*.35))+.9*sin(y*.34+sin(.73*x))
def silver(t):
    return shade(None,t,[(0,'4c3745'),(.22,'76616a'),(.48,'a7959b'),(.68,'c8bac0'),(.89,'ebe0df'),(1.1,'fff7ed')])
def portrait(u,v):
    # Map the brush coordinates through the facial loops
    t=20*u-10
    x=np.sign(t)*interp(abs(t),np.arange(11),fx)
    X=abs(x);h=v*302
    y=interp(h,fz[:20],[264,282,306,329,351,367,378,389,397,406,415,422,429,439,451,469,485,499,507,515])
    c=shade(None,y,[(264,'985146'),(302,'e59464'),(336,'ffbe89'),(371,'ffca94'),(406,'ffb780'),(438,'ed8a5d'),(492,'bc6452')])
    c=add(c,-36*(X/145)**5-20*g((X-144)/6)+9*bell(x,y-338,87,49),(1,1.19,.93))
    c=mix(c,'ff7759',.77*bell(X-101,y-402,33,27))
    c=mix(c,'ff7558',.43*fill(hypot((X-102)/29,(y-403)/23)-1,.18))
    c=add(c,11*bell(X-99,y-391,22,7))
    for m,n,r in [(92,390,1.65),(98,389,1.25),(107,394,.95)]:
        c=mix(c,'ffe4bd',spot(X-m,y-n,r,r)*.85)
    for m,n,r in [(35,382,1.1),(42,388,1.6),(48,383,1),(34,390,1.2),(115,400,1.2),(119,395,1)]:
        c=mix(c,'c35d41',spot(X-m,y-n,r,r)*.79)
    # sockets, lashes, reflected light, iris and pupil
    dx=X-61;dy=y-360+.025*dx
    R=hypot(dx/25,dy/30)
    c=add(c,-34*bell(dx,dy+12,31,29)-15*g((R-1)/.14)+10*bell(dx,dy-33,24,4),(1,1.4,1.16))
    c=mix(c,'593037',fill((R-1)*25))
    c=mix(c,shade(None,dy,[(-30,'9a7370'),(-15,'f8ddc0'),(8,'fff4dc'),(30,'ffcfa7')]),fill((hypot(dx/23.9,(dy-1)/29.7)-1)*23))
    ix=(dx+2)*np.sign(x);iy=dy-1
    r=hypot(ix/19.8,iy/27.8)
    iris=shade(None,iy,[(-26,'181525'),(-11,'242044'),(8,'36315c'),(19,'6a6097'),(28,'9087b2')])
    iris=add(iris,-38*sat((r-.76)*5)+5*sin(24*np.arctan2(ix,iy))*sat(iy/21))
    iris=mix(iris,'18132f',fill((hypot(ix/12.7,(iy+2.4)/20)-1)*13))
    iris=add(iris,23*bell(ix+4,iy+11,19,7),(.95,.98,1.2))
    iris=mix(iris,'fffced',spot(ix+7,iy+11,4.7,6.2))
    iris=mix(iris,'fff0d2',spot(ix-8,iy-14,2.1,2.4))
    c=mix(c,iris,fill(19*(r-1)))
    c=mix(c,'301e29',fill((abs(R-.978)-.086)*25)*sat((-dy+2)/14))
    c=add(c,14*bell(dx,dy+36,21,3))
    # silver brows
    b=(X-65)/33; by=y-312-9*b*b-6*b
    rb=hypot(b,by/(11.2-2*clip(b,-1,1)))
    c=add(c,-36*fill((hypot(b,(by-3)/12)-1)*13,4))
    brow=silver(.52-.24*by/12-.12*b-.18*rb**4+.055*sin(.16*X+.1*by))
    c=mix(c,add(brow,floss(by+.08*X,X)),fill((rb-1)*12))
    # cheek hair soft point
    edge=X-(140-7*cos((y-314)*.024)+4*sin((y-345)*.066))
    c=add(c,-22*g(edge/6))
    c=mix(c,silver(.43+.18*sin(.065*y)-.22*g((edge-1)/3)+.052*sin(.35*edge)+.01*floss(edge,y)),fill(-edge)*sat((409-y)/14))
    # Beard with swept tufts, pulled toward the chin
    start=interp(X,[0,24,40,57,88,101,118,133,143],[208,201,178,164,159,165,173,182,187])
    dh=h-start
    c=add(c,-30*g(dh/7))
    flow=x*(1+.0017*(h-205))+5*sin(h*.075+.023*X)*sin(x*.042)
    e=.42+.33*g((h-215+X*.14)/27)-.20*g(dh/9)-.33*sat((h-223)/39)+.075*cos(flow*.145)+.042*sin(flow*.27)
    e-=.26*g((h-171)/16)*g((X-70)/56)+.12*sat((X-120)/20)
    c=mix(c,silver(e+.008*floss(flow,h)),fill(1-dh,2))
    # open smiling mouth
    q=X/36
    dy=(h-181+12*q**2)/25
    d=mx(hypot(q,dy)-1,-dy-.7)
    c=mix(c,'9a4c42',.75*g(d/.25))
    inner=shade(None,dy,[(-.6,'3b1920'),(.22,'6a2223'),(.98,'b84130')])
    inner=mix(inner,add('f97557',26*bell(x+6,h-199,13,5)),fill((hypot(x/27,(h-210)/16)-1)*18))
    c=mix(c,inner,fill(16*d))
    c=mix(c,'67252a',fill(14*(abs(d)-.058)))
    # moustache, the UV rows follow the lifted tips
    m=interp(X,[0,9,25,39,58,77,94,101,108,113],[149,148,147,147,148,149,149,146,138,131])
    width=interp(X,[0,7,18,35,55,77,94,101,108,113],[11,16,19,19,18,17,15,12,7,0])
    d=mx(abs(h-m)-width,X-112)
    c=add(c,-41*g(mx(d-1,0)/6)-11*g((d-7)/8))
    flow=(h-m)+sin(X*.056)*2.7+.075*X
    t=.64+.28*g((h-m+5)/8)-.33*sat((h-m)/17)-.17*g(x/8)+.07*sin(X*.076)+.010*floss(flow*1.6,x)
    c=mix(c,silver(t-.08*g(d/2)),fill(d,.95))
    # button nose
    nx=x/24;ny=(y-383)/17.6;rn=hypot(nx,ny)
    c=add(c,-40*g((rn-1)/.32)*sat(.6+ny))
    nose=add('ff9a61',35*g(rn)-31*ny-19*rn**3,(.32,1,.94))
    nose=add(nose,44*bell(x+5,y-375,9,4)-52*bell(X-13,y-391,2.9,1.6))
    c=mix(c,nose,fill((rn-1)*16,1.6))
    c=mix(c,'ffddb0',.9*spot(x+6,y-374,3.7,1.8))
    return mix(c,shade(None,h,[(284,'8c4642'),(292,'c97655'),(296,'e59165'),(298,'ffe2b7'),(302,'f7deb8')]),sat((h-274)/6))
def hair(u,v):
    x=524*u;y=v*246
    b=mx(0,mn(x,524-x))
    # S waves and split locks around the occiput
    k=b+12*sin((y-28)*.041+cos(.023*b)*.8)+8*sin((y-100)*.019)*sin(.041*b)-8*g((y-195)/29)
    k+=6*sin(.024*y+.074*b)*g((b-114)/100)
    k+=9*sin(y*.022)*g((b-27)/43)
    k=k*(1+.003*mx(y-160,0)*sat((182-b)/100))+(b-262)*.0031*mx(y-135,0)*sat((b-170)/80)
    k+=7*cos(x*.017+y*.018)*sat(b/60)*sat((262-b)/35)+9*sin(x*.034+y*.032)*sat(b/176)
    q=k*pi/33
    light=.56-.34*g(y/38)+.145*g((y-101+15*cos(q*.45))/34)-.36*sat((y-146)/95)
    light+=.163*sin(q+.52)+.076*cos(q*2+.6)-.116*g((sin(q)+1)/.26)+.04*cos(q*3)+.032*sin(.186*k)
    light+=.078*g((y-89+13*cos(q)+17*sin(.025*b))/8)*(.55+.45*cos(q))
    light-=.21*bell(b-43,y-123,34,58)+.1*g((b-8)/9)
    light+=.0118*floss(k,y)
    return silver(light)
def ear(u,v):
    x=2*u-1;y=2*v-1
    r=hypot(x,y)
    rr=hypot(x+.02-.19*sat(y*4),y+.035)
    c=shade(None,r,[(0,'f28957'),(.26,'c75c42'),(.38,'e5754a'),(.49,'ffa36b'),(.62,'ffb478'),(.75,'ef8a53'),(.84,'b96247'),(1,'8a5350')])
    c=add(c,15*bell(x+.17,y-.2,.22,.29)-18*y+15*bell(x+.28,y+.51,.26,.17))
    c=mix(c,'bd5037',fill(rr-.375,.055)*.89)
    c=mix(c,'fc8758',.89*bell(x+.11,y-.15,.26,.17))
    c=add(c,20*bell(x+.38,y+.3,.24,.17))
    c=mix(c,silver(.43+.05*sin(x*6)+.095*sin(y*4)+.007*floss(x*38,y*32)),sat((r-.746)*9)*sat((x+.51)*5))
    return c
def gold(t):return shade(None,t,[(0,'74382a'),(.16,'a64e23'),(.35,'d7791c'),(.62,'ffb730'),(.81,'ffda60'),(1,'fff6b5')])
def metal(c,d,y=0):
    c=mix(c,'462329',.58*g(mx(d,0)/2.4))
    c=mix(c,gold(.51+.22*sin(1.85*d)+.24*cos(y*.33)-.4*sat(d+1)),fill(d,.5))
    return c
def anchor(x,y):
    X=abs(x)
    d=abs(hypot(X,y+17)-6.6)-2.8
    d=mn(d,line(X,y,(0,-10),(0,19),3.1))
    d=mn(d,line(X,y,(0,-6),(13,-6),2.15))
    d=mn(d,mx(abs(hypot(X,y+8)-26)-3.05,8-y))
    d=mn(d,poly(X,y,[(23,1),(13,9),(24,13)]))
    d=mn(d,poly(X,y,[(0,23),(-2,16),(7,19)]))
    return d
def cord(c,y,x):
    c=add(c,-23*g((y-2)/3))
    q=.59-.08*y+.21*cos(y*1.14)+.076*sin(x*2+y)
    return mix(c,gold(q),fill(abs(y)-3.2))
def crown(u,v):
    x=(u-.5)*270;y=(v-.5)*270;r=hypot(x,y)
    t=np.arctan2(x,-y)
    c=shade(None,r,[(0,'375584'),(55,'2e4a78'),(114,'203961'),(124,'263e69'),(134,'0e1b36')])
    seam=sin(t*3)*r*.33
    c=add(c,-11*g(seam/1.2)+6*g((seam-2)/1.5)+wool(x,y)-.073*x+3*sin(.075*r+t*3))
    return c
def band(u,v):
    x=(u-.5)*1012;y=142*v
    cloth=shade(None,y,[(0,'a66b4e'),(9,'ebc7a0'),(18,'fff1d6'),(38,'fffef0'),(60,'ffebcc'),(77,'e8bb8f'),(93,'a96647'),(100,'572e26')])
    cloth=add(cloth,1.7*wool(x,y)+1.7*sin(.7*x+.36*y)+2.8*cos(x*.08+.05*y)+4*cos(x*.019))
    c=shade(None,y,[(96,'061427'),(106,'13213b'),(115,'223a60'),(125,'192b4c'),(128,'3b5374'),(132,'192943'),(139,'0b1428')])
    c=add(c,3*cos(.041*x)+wool(x,y)-12*g(y-124)+5*g(y-122)*sin(x*1.1))
    c=mix(c,cloth,fill(y-99))
    c=cord(c,y-103,x)
    # Enamel and brass insignia
    bx=x*1.15;by=(y-62)*1.11
    r=hypot(bx,by)
    c=mix(c,'572d23',.69*g(mx(hypot(bx,by-4)-32,0)/4))
    c=mix(c,'10213d',fill(r-32))
    c=mix(c,add('1e365c',-by*.53+14*g((r-28)/1.6)),fill(r-30))
    d=anchor(bx,by)
    c=metal(c,d,by)
    return add(c,48*g((d+1.35)/1)*sat(.5+.55*sin(.31*by)+.3*sin(.48*bx)))
def bill(u,v):
    x=(u-.5)*264;y=v*78
    c=shade(None,y,[(0,'0f1d39'),(9,'214068'),(27,'345483'),(34,'1b3159'),(37,'385982'),(42,'122442'),(47,'0a1429'),(78,'192848')])
    c=add(c,4*cos(.053*x)+wool(x,y))
    return cord(c,y-26+13*(x/132)**6,x)
def paint(me,scale=2):
    rng=np.random.default_rng(511)
    atlas=np.zeros((1024,1024,3),'f')
    for key,(x,y,w,h) in charts.items():
        fn=globals().get({'face':'portrait'}.get(key,key.rstrip('RL')))
        if fn is None:
            c=np.zeros((h,w,3))+[38,79,130]
        else:
            v,u=np.mgrid[0:h*scale,0:w*scale].astype('f')
            c=fn((u+.5)/(w*scale),(v+.5)/(h*scale))
            c=c.reshape(h,scale,w,scale,3).mean((1,3))
        c+=rng.normal(0,1.65,(h,w,1))
        atlas[y-6:y+h+6,x-6:x+w+6]=np.pad(c,((6,6),(6,6),(0,0)),mode='edge')
    import bake; bake.bake(me,atlas)
    img=bpy.data.images.new('Maro painted colour',1024,1024,alpha=False)
    rgba=np.ones((1024,1024,4),'f')
    rgba[:,:,:3]=clip(atlas[::-1]/255,0,1)
    img.pixels.foreach_set(rgba.ravel())
    img.update()
    img.filepath_raw=os.path.abspath('tmp/wax.jpg')
    img.file_format='JPEG'
    img.save(quality=99)
    return bpy.data.images.load(img.filepath_raw)
def thread(c,d,t,value=38):
    phase=cos(1.18*t+.15*sin(.43*t))
    return add(c,g(d/.82)*(value*sat(1.7*phase+.52)-9),(.9,.91,.84))
def edge(c,d,t):
    c=add(c,-26*g((d-1.4)/3)-11*g((d-3)/8)+21*g((d+2.3)/1.7)+6*g((d+4)/3)-12*g((d+6)/1.2),(.55,.89,1))
    return thread(c,d+6,t)
def button(c,x,y,r):
    X=x/r;Y=y/r
    R=hypot(X,Y)
    c=mix(c,'07122b',.93*g(mx(hypot(X,Y-.18)-.97,0)/.26))
    q=.54-.19*Y-.10*X-.19*R+.24*g((R-.84)/.084)-.27*g((R-.65)/.085)+.26*bell(X+.24,Y+.44,.4,.32)+.22*bell(X-.32,Y-.74,.49,.25)
    b=gold(q)
    d=anchor(X*45,Y*45)
    b=add(b,57*fill(d,1.6)-27*g((d-1.6)/2))
    b=mix(b,'fffade',.94*bell(X+.38,Y+.46,.17,.135))
    return mix(c,b,fill((R-1)*r,.6))
def coat(u,v):
    x=(u-.25)*730
    X=abs(x);bx=x-365;B=abs(bx);y=v*286
    ang=x*2*pi/730
    c=shade(None,y,[(0,'0e1a36'),(29,'2e5685'),(77,'2c5584'),(124,'1b3f67'),(155,'234a76'),(231,'2e5685'),(248,'254873'),(257,'305686'),(266,'102340'),(283,'0a172f')])
    # Flutes of the flared skirt and the compressed waist
    p=ang*8-.2+.16*sin(.042*y)
    folds=sin(p)+.36*sin(2*p-1.3)
    l=11*cos(ang)**2+12*folds*sat((y-100)/133)-26*abs(sin(ang))**6*g((y-92)/70)
    l+=5*sin(ang*4+.025*y)*g((y-75)/45)
    l+=(-11*g((y-146+6*cos(ang*7))/9)+6*g((y-134+9*cos(ang*7))/11))*abs(sin(ang))**2
    c=add(c,l,(.48,.83,1))
    # back seam, kick pleat and tab
    c=add(c,-16*g(B/2)+9*g((B-4)/2))
    c=thread(c,B-5,y,28)
    d=B-.11*mx(0,y-161)
    c=mix(c,add('132b4b',B*.38),fill(d)*sat((y-161)/5))
    c=edge(c,-d,y)
    c=edge(c,y-260,x)
    c=thread(c,y-247,x)
    # angled welt pockets
    dx=X-114-.16*(y-180)
    cut=mx(abs(dx)-8,abs(y-180)-31)
    c=edge(c,cut,y)
    c=add(c,10*g((dx-6)/2)*g((y-179)/33)-16*g((dx+6)/2)*g((y-179)/33))
    # curved side of the double breasted placket
    pl=x+54-.06*mx(y-88,0)-.011*mn(0,y-94)**2
    c=mix(c,edge(c,-pl,y),sat((y-61)/22))
    # white shirt with split points
    shirt=shade(None,y,[(0,'b67254'),(9,'f9dbb3'),(16,'fff4d5'),(36,'fff6d9'),(56,'d59a78')])
    shirt=add(shirt,-38*g((X-.48*(y-11))/2)*g((y-20)/18)-26*g((X-17)/7)*sat((y-32)/17))
    c=mix(c,shirt,fill(mn(X*.72+y-51,y-13)))
    # oversize fall and lapels with stitched edges
    d=y-30+6*cos(ang*2)
    d=mx(d,47-X+.48*y)
    fall=add('244971',10*sin(ang*2+.4)+16*g((y-17)/9))
    c=edge(mix(c,fall,fill(d)*fill(11-y)),d,x)
    for hand in (-1,1):
        t=x*hand
        if hand<0:
            lap=[(66,11),(90,33),(67,36),(87,49),(48,63),(6,71),(-24,60),(0,47),(50,13)]
        else:
            lap=[(58,10),(91,32),(66,36),(85,50),(51,65),(13,73),(-39,79),(-53,89),(-48,76),(-32,64),(0,46),(49,11)]
        d=poly(t,y,lap)
        c=add(c,-22*fill(poly(t,y-4,lap),5),(.55,.98,1.14))
        color=add('2c5687',14*bell(t-61,y-34,34,18)-21*g((y-66)/16)-9*sin(.062*t),(.52,.91,1.06))
        c=edge(mix(c,color,fill(d)),d,t-y*.52)
    for j in (101,150,196):
        c=button(c,X-35,(y-j)*(.93+.0019*(j-101)),14.2-1.35*((j-100)/49))
    d=hypot(mx(0,B-51),mx(0,abs(y-150)-10))-10
    c=add(c,-26*fill(hypot(mx(0,B-51),mx(0,abs(y-153)-10))-10,5))
    c=edge(mix(c,add('244976',14*cos(.03*bx)-.48*(y-150)),fill(d)),d,bx+.32*y)
    c=button(c,B-41,y-150,12.6)
    return add(c,wool(x,y)*1.4)
def arm(u,v):
    x=u*184;y=v*212
    t=u*2*pi
    c=shade(None,y,[(0,'204472'),(18,'2f5989'),(60,'2b5586'),(121,'244c7b'),(183,'294f7e'),(193,'305987'),(204,'102443'),(212,'0d203a')])
    l=-17*cos(t)-12*g((y-3)/7)+9*g((y-10)/6)-8*g((y-102-7*cos(t))/6)+5*g((y-113-8*cos(t))/8)
    l+=(-24*g((y-94+5*cos(t))/6)+16*g((y-81+5*cos(t))/9))*sat(sin(t))
    c=add(c,l,(.52,.9,1.05))
    c=thread(c,y-12,x,28)
    c=thread(c,y-191,x,26)
    for j in [145,166]:
        d=y-j
        c=add(c,-26*g((d-4)/5))
        c=mix(c,gold(.56-.17*cos(t)+.17*g((d+2)/1.8)+.075*cos(1.8*x+d*.97)-.13*sin(.66*d)),fill(abs(d)-5.4))
        c=add(c,26*g((abs(d)-4)/.74))
    return add(c,wool(x,y)*1.24)
def hand(u,v):
    x=u*176;y=v*100
    base=shade(None,y,[(0,'9b5143'),(8,'e88b60'),(20,'ffba83'),(32,'ffb680'),(46,'ef9265')])
    base=add(base,-13*cos(2*pi*(x-20)/106)+8*sin(.17*x)*g((y-38)/7))
    def finger(t,s):
        return add('ffaf79',-13*g(s/10)+12*g((s-22)/15)+11*cos(2*pi*(t-.1))-15*sat((s-30)/13)-23*g((s-17)/2.2)*sat(-cos(t*pi*2))-.9*g((s-19)/1),(1,1,.85))
    base=mix(base,finger((x-118)/58,y),fill(112-x))
    return mix(base,finger((x+6)%47/35-6/35,y-58),fill(52-y))
def leg(u,v):
    y=v*212
    t=(u*14-1.5)*2*pi/14
    x=t*33.423
    s=sin(t);f=cos(t)
    c=shade(None,y,[(0,'7f574f'),(16,'ad7b67'),(31,'c9997c'),(48,'f1ceaa'),(62,'ffe8c5'),(73,'ecc6a3'),(78,'c38d75'),(84,'fff1d0'),(94,'ffeecc'),(103,'d2a087'),(111,'7c4e43')])
    k=y-68-5*sin(t+.45)
    c=add(c,-26*mx(0,-s)**3+9*f+15*g(k/5)-17*g((k+7)/5)*f**2+6*sin(3*t-.5))
    c=add(c,-13*g((x-52)/1.6)+6*g((x-55)/2))
    c=thread(c,y-93,x)
    shoe=shade(None,y,[(109,'211726'),(122,'402631'),(141,'61403e'),(160,'43282a'),(167,'281923'),(173,'684138'),(179,'935c44'),(184,'63382b'),(190,'482928'),(194,'342029'),(202,'7b4232'),(208,'60352a'),(212,'69382a')])
    shoe=add(shoe,17*g((x+4)/31)*g((y-143)/13)+12*bell(x+15,y-139,9,5)+6*sin(t*3+.2)-18*mx(0,-s)**2+6*g((y-162)/2))
    d=abs(x)-34-.18*(y-120)
    shoe=add(shoe,15*g((d-3)/1.9)-23*g(d/1.6))
    shoe=thread(shoe,d+4,y,33)
    shoe=thread(shoe,y-174,x,54)
    for h in (121,130):
        q=line(abs(x),y,(0,h),(13,h-1),1.8)
        shoe=mix(shoe,'23141f',fill(q-1))
        shoe=mix(shoe,'b37c57',fill(q))
    shoe=add(shoe,19*g((y-181)/1.5)+12*g((y-195)/1.8)+9*cos(x*.75)*g((y-203)/6))
    return add(mix(c,shoe,fill(108-y)),wool(x,y)*.81)

def sole(u,v):
    x=(u-.5)*44;y=(v-.5)*62
    r=hypot(x,y*.71)
    c=shade(None,r,[(0,'844139'),(13,'73362b'),(15,'572927'),(16,'a65231'),(18,'bb714b'),(19,'4e2226'),(22,'2f1b23')])
    d=anchor(x*2.6,(y+5)*2.6)
    c=add(c,26*fill(d,1.3)*sat((12-y)/3))
    c=add(c,-33*g((y-12)/1.4)+15*sat((y-13)/2)*sin(1.7*x))
    c=add(c,35*sat(cos(np.arctan2(x,y*.71)*23))*g((r-17.7)/1.25))
    return c
