# Coordinates are measured up from the bottom edge. Supersample in sRGB.
import numpy as np, math
from numpy import sin,cos,exp,sqrt,pi,abs,minimum as mn,maximum as mx,arctan2 as atan
from PIL import Image,ImageFilter
from atlas import tiles
rng=np.random.default_rng(8417)
S=3
sheet=np.zeros((1024,1024,3),np.uint8)
def sat(x):return np.clip(x,0,1)
def ease(x):return sat(x)**2*(3-2*sat(x))
def ga(x,s=1):return exp(-.5*(x/s)**2)
def lob(x):return (x+.5)%1-.5
def c(x):
    if isinstance(x,str):return np.array(list(bytes.fromhex(x)),np.float32)
    return np.array(x,dtype='f')
def mix(a,b,t):return c(a)+(c(b)-c(a))*np.asarray(sat(t))[...,None]
def noise(sx,sy=None):
    w,h=W*S,H*S
    return np.array(Image.fromarray(rng.normal(size=(int(H/(sy or sx))+2,int(W/sx)+2)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def base(col):
    global im
    im=np.zeros((*u.shape,3),'f')+c(col)
def begin(name):
    global u,v,X,Y,W,H,tile,grain,n,fuzz
    tile=name;X,Y,W,H=tiles[name]
    v,u=np.mgrid[.5:H*S,.5:W*S].astype('f');u/=W*S;v/=H*S
    n=noise(18)*.55+noise(7)*.25+noise(3)*.17
    grain=noise(1)*.62+noise(2)*.4
    fuzz=noise(.52)
    base('d6dbef')
def shade(a,b='ffffff'):
    im[:]+=np.asarray(a)[...,None]*c(b)/255
def lay(col,alpha):
    im[:]=mix(im,col,alpha)
def fill(d,col,al=1,aa=.003):
    lay(col,al*ease(.5-d/aa))
def ramp(t,*keys):
    result=c(keys[0][1])
    for (a,ca),(b,cb) in zip(keys,keys[1:]):
        result=mix(result,cb,(t-a)/(b-a))
    return result
def end(f=1):
    shade((grain*3.1+fuzz*2+n*4)*f)
    if tile in ('pine','hat','face','rear','rock','bell0','bell1','ball','scarf','twig','nose','dark'):
        # close the longitudinal seam before extending the gutters
        f=ease((abs(u-.5)-.445)/.054)
        lay(.5*(im+im[:,::-1]),f)
        if tile in ('face','rear'):
            lay(snow(.52+.16*v-.48*ease((v-.64)/.24)-.45*ease((.23-v)/.23)),f)
    a=Image.fromarray(np.clip(im,0,255).astype('B')).resize((W,H),Image.Resampling.LANCZOS)
    sheet[Y-5:Y+H+5,X-5:X+W+5]=np.pad(np.asarray(a),((5,5),(5,5),(0,0)),mode='edge')
def len2(x,y):return sqrt(x*x+y*y)
def box(x,y,w,h,r):
    a,b=abs(x)-w+r,abs(y)-h+r
    return mn(mx(a,b),0)+len2(mx(a,0),mx(b,0))-r
def line(x,y,x1,y1,x2,y2):
    a,b=x2-x1,y2-y1;t=sat(((x-x1)*a+(y-y1)*b)/(a*a+b*b))
    return len2(x-x1-t*a,y-y1-t*b)
def petal(x,y,k=8):
    a=atan(y,x)
    return len2(x,y)-(.18+.82*(.5+.5*cos(k*a))**1.85)*(.86+.14*cos(k/2*a))
def weave(x,y):
    return 2.4*cos(2*pi*(x+y*1.35))+2*cos(2*pi*(x-y*1.36))+grain*3
def snow(t):
    return ramp(t,(0,'666b9c'),(.14,'8d9dd2'),(.34,'c0cfef'),(.54,'e7ecff'),(.78,'f9fcff'),(1,'fff9e9'))
def glints(x,y,count,r=.007):
    for i in range(count):
        a,b=rng.random(2)
        d=len2(x-a,y-b);s=r*rng.uniform(.4,1.4)
        shade(39*ga(d,s*.64)-13*ga(d-s,s*.45))
def gem(x,y,cols):
    d=len2(x,y)
    fill(len2(x,y+.14)-1.14,'603148',.35,.28)
    fill(d-1.08,'371e32',1,.1)
    fill(d-1,ramp(-.5*y+.47-.2*x-.28*d,(0,cols[0]),(.42,cols[1]),(1,cols[2])),1,.075)
    fill(len2(x+.32,y-.43)-.19,'fff7d4',.96,.16)
def bells():
    for i in range(2):
        begin('bell'+str(i))
        # symmetric repeat from centre back to centre front
        x=(u-.5)*2; y=v
        g=.50+.095*cos(x*pi*2)+.12*cos(x*3*pi)-.15*x*x+.22*ga(x+.31,.15)+.21*ga(x-.68,.087)
        g+=.086*cos(x*16+y*3)+n*.024+grain*.009
        spec=ga(x+.29-.085*cos(y*8),.055)+.54*ga(x-.63+.1*y,.046)+.32*ga(abs(x)-.96,.026)
        g+=.21*spec+.13*ga(y-.76,.13)-.13*ga(y-.29,.08)
        g-=.52*ease((y-.775)/.20)*(.74+.3*cos(x*9))
        # Rim, shadow within, shoulder mouldings
        g=mix1(g,rscalar(y,[(0,.0),(.09,.15),(.117,.33),(.134,.13),(.144,.75),(.166,1),(.19,.76),(.212,.56),(.226,.17),(.24,.63),(.25,.27)] )+.14*sin(8*x)+.10*spec,ease((.266-y)/.024))
        for a in [.319,.665]:
            g+=.23*ga(y-a,.012)-.31*ga(y-a+.022,.008)+.14*ga(y-a+.039,.006)
        g+=.052*sin(120*y+2*n)*ga(y-.73,.042)
        # starbursts stamped into the metal
        k=lob(u*6);l=(y-.49)*3.01
        big=(np.round(u*6)%2)
        def punch(h):return petal(k*2.28,l*1.97+h,8)+(.24-.24*big)+n*.025
        g+=.43*ease(.5-punch(.087)*14)-.42*ease(.5-punch(0)*18)+.18*ga(len2(k,l),.084)
        g=mix1(g,.5*(g+g[:,::-1]),ease((abs(x)-.79)/.21))
        g+=.33*ga(abs(k)-.49,.021)*ga(l,.079)
        if i:base(ramp(g,(0,'471430'),(.22,'992248'),(.43,'d73462'),(.66,'fa6290'),(.83,'ff97b0'),(1,'ffebe5')))
        else:base(ramp(g,(0,'592334'),(.18,'9d4020'),(.4,'e37b16'),(.65,'ffb52d'),(.84,'ffdb66'),(1,'fff5bd')))
        shade(62*spec*ga(y-.76,.043))
        shade(48*ga(abs(k)-.5,.028)*ga(l,.07))
        shade(20*ga(y-.16,.01))
        end(.54)
        begin('bow'+str(i))
        # longitudinal ribbon stripes
        q=u+.008*n
        al=.48-.26*cos(v*2*pi)+.21*sin(q*2*pi-.6)-.2*ga(q,.17)+.10*ga(q-.80,.07)+.04*cos(25*v-q*6)+n*.034
        base(ramp(al,(0,'60122b'),(.26,'9e1429'),(.55,'e42c2a'),(.79,'ff5a39'),(1,'ff9b56')) if not i else ramp(al,(0,'8c301e'),(.3,'d27013'),(.6,'ffba2d'),(.82,'ffe474'),(1,'ffffc6')))
        # folded velvet in the mouth of the bow
        lay('500f20' if not i else '9a3816',.72*ga(u,.117)*ga(v-.5,.184))
        shade(28*ga(u-.175,.046)*ga(v-.5,.25))
        band=abs(abs(v-.5)-.345)
        lay('6c2124',ga(band,.03)*.55)
        fill(band-.018,mix('db7524','fff3a0',al+.2))
        shade(weave(u*36,v*38))
        end(.9)
    begin('star')
    x=u*2-1;y=v*2-1
    a=atan(x,y);t=lob(a*5/(2*pi));d=len2(x,y)
    e=d*(cos(t*2*pi/5)+1.32*abs(sin(t*2*pi/5)))
    k=.65+.19*y-.22*x+.11*np.sign(t)*sin(a-1)+.22*ga(d,.32)-.4*ease((e-.6)/.3)+.59*ga(e-.84,.065)
    base(ramp(k,(0,'bd5013'),(.45,'ff9f13'),(.68,'ffdb42'),(.87,'ffef71'),(1,'ffffd7')))
    shade(40*ga(x+.22,.14)*ga(y-.18,.08))
    end(.68)
    begin('dark')
    x=u*2-1;y=v*2-1
    base(ramp(.35+.28*y+.2*cos(x*pi*2)+.6*ga(y-.25,.19)*ga(x+.12,.17)+.21*ga(y+.62,.14),(0,'100d29'),(.35,'232041'),(.78,'555783'),(1,'adbddf')))
    end(.55)
def mix1(x,y,a):return x+(y-x)*a
def rscalar(t,keys):return np.interp(t,*zip(*keys))
def head():
    for name in ['face','rear']:
        begin(name)
        a=(u-.5)*pi; x=sin(a);y=v
        val=.52+.2*cos(a)+.087*cos(a*3)+.16*y-.48*ease((y-.64)/.24)-.45*ease((.23-y)/.23)+n*.028
        base(snow(val))
        shade(weave(u*85,v*52)*.48)
        glints(u,v,44)
        if name=='face':
            for side in (-1,1):
                xx=(x*side-.57); yy=(y-.389)
                lay('ff605d',.56*ga(xx,.21)*ga(yy,.09))
                lay('ff9085',.5*ga(xx,.156)*ga(yy,.067))
                for dx,dy,r in [(-.071,.002,.0065),(.04,.024,.009),(.091,-.006,.007),(-.008,-.014,.006)]:
                    fill(len2((xx-dx)*.55,yy-dy)-r,'b34038',.81)
                # eyebrows
                b=x*side-.334
                e=len2((b+.019)/.146,(v-.709+.038*(b/.14)**2+.112*b)/.022)
                fill(e-1.14,'a47372',.39,.35)
                fill(e-1,mix('2b1424','67413d',ga(e,.46)),1,.09)
                ex=(b-.024*(y-.54))/.127;ey=(v-.542)/.092
                d=len2(ex,ey)
                lay('614264',ga(d,.98)*.57)
                fill(d-1.04,'fff2e7',1,.09)
                fill(d-.95,ramp(ey+.4*ex,( -1,'685171'),(-.34,'232039'),(.14,'130e20'),(.84,'41314b')))
                fill(abs(d-.83)-.062,'160f22',.79,.05)
                fill(len2(ex+.31*side,ey-.38)-.227,'ffffff',1,.07)
                fill(len2(ex-.27*side,ey+.23)-.1,'ffe8c2',1,.11)
            for j in range(-4,5):
                dx=j*.111;dy=.206+.109*(j/4)**2
                ex=(x-dx)/(.054-.003*abs(j));ey=(v-dy)/(.033-.0016*abs(j))
                d=len2(ex,ey)+.052*cos(6*atan(ex,ey)+j)
                fill(d-1.28,'72546b',.54,.43)
                fill(d-1,ramp(ey-.35*ex,(-.8,'191429'),(.22,'30273c'),(.94,'73657c')),1,.09)
                fill(len2(ex+.28,ey-.42)-.17,'eddfd2',.83,.15)
            lay('bf5b4f',.72*ga(x,.139)*ga(y-.399,.062))
        end(.75)
    begin('hat')
    # brim, red stitched ribbon, wool felt crown and wavy frosting
    x=(u-.5)*2; y=v
    k=.42+.19*cos(x*4)+.086*sin(11*x)+.053*n
    k+=.25*ga(y-.154,.018)-.26*ga(y-.266,.033)+.16*ga(y-.71,.17)-.22*ga(y-.008,.09)
    base(ramp(k,(0,'0f0c23'),(.46,'21203b'),(.7,'30325a'),(1,'565d88')))
    shade(weave(u*57,v*40))
    t=(y-.27)/.181
    lay('0d071b',ga(t-.99,.12)*.67)
    fill(abs(t-.5)-.49,ramp(k+.11*sin(pi*t),(0,'6b1429'),(.49,'c32229'),(.86,'f64631'),(1,'ff8252')))
    fill(abs(abs(t-.5)-.363)-.024,'ffc968',ease(.5+(abs(lob(u*31))-.115)*16))
    shade(weave(u*50,v*85)*.5)
    # little painted holly and berries
    for s in (-1,1):
        dx=((x+.152)*.99)*s;dy=y-.362
        p=(dx*3.75+dy*2.53);w=(dy*5.09-dx*2.76)
        d=abs(w)-.36*abs(sin(pi*sat(p)))**.76-.081*cos(p*6*pi)
        d=mx(d,mx(-p,p-1))
        fill(d-.087,'281029',.56)
        fill(d,ramp(w,(-.39,'12483d'),(0,'268041'),(.32,'a7cd39')))
        fill(mx(d,abs(w)-.011),'d1e773')
    for dx,dy in [(-.055,.014),(.048,.016),(0,-.015)]:gem(((x+.152)*.99-dx)/.051,(y-.383-dy)/.043,['800e26','df1a1f','ff6440'])
    t=y-.756+.026*sin(2*pi*(u*7+.3))+.016*sin(2*pi*u*11)+.071*ga(x-.17,.068)+.051*ga(x+.66,.051)+n*.003
    lay('100c21',.88*ga(t+.011,.023))
    fill(-t,snow(.15+.82*ease(t/.109)**.51),1,.008)
    end()
    begin('scarf')
    x=u*10+.13*cos(2*pi*v)+.013*n
    q=.53-.31*cos(v*2*pi)+.129*cos(u*6.28)+n*.048
    fill(v-2,ramp(q,(0,'713643'),(.43,'d8996b'),(.8,'ffe1a9'),(1,'fff4d5')))
    d=abs(lob(x))
    lay('83231b',ga(d-.25,.033)*.28)
    fill(d-.25,ramp(q,(0,'530f21'),(.4,'ae1822'),(.79,'ed3022'),(1,'ff7440')),1,.024)
    shade(weave(u*95,v*42)*1.57)
    end()
    begin('tail')
    t=.45-.34*cos(u*2*pi)+.18*sin(v*pi)+.038*n
    base(ramp(t,(0,'79172a'),(.44,'be1d1d'),(.9,'f53920'),(1,'ff7650')))
    gold=ramp(t,(0,'ac6349'),(.6,'ffd091'),(1,'fff9d9'))
    fill(v-.155,gold)
    fill(abs(v-.225)-.015,gold)
    fill(abs(abs(lob((u-.054)*4))+.942*abs(v-.48)-.218)-.025,gold)
    fill(abs(v-.77)-.017,gold)
    shade(weave(u*47,v*37))
    shade(-36*ease((.174-v)/.045)*cos(128*u))
    end()
    begin('nose')
    x=u*2*pi;y=v
    s=.58-.235*cos(x)+.118*sin(x)-.24*ga(y,.12)+.025*n
    q=lob(5*v+.116*sin(x*2+v*8)+.044*n)
    s+=(-.275*ga(q,.061)+.13*ga(q-.136,.116))*(.62+.37*cos(3*x+y*8))
    base(ramp(s,(0,'74212a'),(.36,'d44a0e'),(.61,'f9740e'),(.88,'ffb328'),(1,'ffe66a')))
    end()
def land():
    import field
    begin('snow')
    t=.087+.729*ease((v+.016*sin(u*pi*12)+.03*n)/.53)**.68+.13*sin(5*v-1.5)+.051*cos(19*u+v*7)+.047*n
    # blue contact and broken rim moving out toward the eaves
    t-=.073*ga(u-.5,.164)+.096*ga(v-.445,.123)
    shadeX=ga(u-.288,.069)*ga(v-.825,.042)
    shadeY=ga(u-.337,.102)*ga(v-.862,.053)
    t-=.67*shadeX+.195*shadeY
    base(snow(t))
    glints(u,v,55)
    end(.81)
    begin('ball')
    h=np.asarray(Image.fromarray(field.ballmap().astype('f')).resize((W*S,H*S),Image.Resampling.BICUBIC))
    base(snow(.061+.894*h+n*.054))
    shade(weave((u+v*.23)*110,v*68)*.28)
    glints(u,v,168,.005)
    for i in range(21):
        a,b=rng.random(2)
        dx=(u-a)*1.48;dy=v-b
        d=abs(dx)**.64+abs(dy)**.64
        fill(d-.052,'ffffff',.86,.02)
    end(.93)
    begin('leaf')
    x=2*u-1;y=v
    base(ramp(.24+.36*sin(y*2.9)+x*.22+.065*sin(28*y-abs(x)*6)+n*.06,(0,'132b41'),(.32,'0d5c53'),(.67,'249957'),(1,'a1db49')))
    fill(abs(x)-.042,'d5d952',.68)
    end()
    begin('pine')
    x=u*4;y=v
    # fans of needles curling up under the snow
    b=lob(x-.5);t=cos(b*2*pi)
    g=.32+.20*t+.22*ga(y-.38,.16)+.055*sin(x*3*pi)+.049*n
    g-=.34*ease((.33-y)/.23)+.24*ease((y-.62)/.31)
    h=b*(6-1.9*y)+.21*sin(8*y+4*b)+.082*n
    g+=.074*sin(2*pi*h)+.041*cos(17*pi*b+cos(y*13)*1.5)+.032*sin(72*b-y*11)
    g+=.13*ga(y-.434+.04*t,.054)+.12*ga(y-.386+.043*t,.02)
    g+=.116*ga(y-.446,.075)+.04*ga(y-.55,.096)
    base(ramp(g,(0,'0c2538'),(.32,'0c4847'),(.55,'106458'),(.82,'259564'),(1,'87c751')))
    a=sin(2*pi*u+.28)
    sr=y-(.688-.126*a-.039*cos(4*pi*u)-.072*t+.015*sin(57*u)+.009*n)
    top=.936-.039*cos(6*pi*u)-.011*n-y
    depth=mn(sr,top)
    lay('082437',ga(depth+.027,.048)*.87)
    fill(-depth,snow(.12+.89*ease(depth/.144)**.51-.14*ga(top,.035)+.057*t+n*.048),1,.007)
    end(.86)
    begin('rock')
    x=u*10;y=v
    w=x+.25*sin(y*6+x*1.75)+.113*sin(13*y-x*2)+.04*n
    g=.57+.16*sin(2*pi*u+.12)+.129*cos(6*pi*u+.43)+.09*cos(22*pi*u-1.4*y)
    g+=.074*cos(14*pi*u+4*y)+n*.066+.038*noise(6,16)
    # chipped plane breaks
    facets=(u+.081*sin(11*u+y*2)-.27*y)
    g+=.152*lob(facets*4)+.104*lob(3.82*y+.69*sin(u*21+.55))+.10*ga(y-.475,.084)-.29*ease((.44-y)/.34)-.17*ga(y-.688,.045)
    g+=.1*ga(lob(w)-.44,.062)
    base(ramp(g,(0,'302b48'),(.2,'484360'),(.44,'666284'),(.68,'8684a3'),(.84,'a8a6c3'),(1,'c9bdd0')))
    for a,b,k in [(.256,.557,1),(.64,.68,-1),(.421,.47,-1),(.95,.593,1),(.746,.512,1)]:
        t=(b-v)*4.8
        q=(u-a)-k*(t*.033+sat((t-.37)*6)*.027-sat((t-.52)*4)*.013)
        d=abs(q+.002*n)-.005*(1-sat(t))**.61+.3*mx(t-1,0)
        fill(mx(-t,d-.003),'d8c5cc',.36)
        fill(mx(-t,d),'332842',.85)
    # Clipped corners with a thin top light catch on the chipped shale
    for xx,yy,wh,ht in [(.075,.469,.032,.058),(.198,.544,.047,.067),(.366,.49,.048,.067),(.525,.445,.027,.055),(.547,.403,.012,.022),(.859,.477,.038,.082),(.898,.46,.014,.042)]:
        t=(u-xx)/wh;h=(v-yy)/ht-.44*t
        d=mx(abs(t)-.82,mx(h-.16+.76*abs(t-.017),-.94-h+.98*abs(t+.284)))
        fill(d,'352e53',.48,.06)
        fill(mx(d,h+.252),'aca4bf',.68,.084)
        fill(mx(d,abs(h+.236)-.063),'ddd3da',.68)
    sr=y-.708+.019*sin(31*u)+.016*cos(64*u)+n*.007
    r=(y-.357+.036*sin(u*53))/.066
    t=(lob(u-.22))/.116
    d=mx(sr,(1.-t*t-r*r)*.055)
    lay('292040',ga(d+.027,.035)*.7)
    fill(-d,snow(.144+.806*ease(d/.17)**.51+n*.048+.055*sin(29*u)+.27*ga(t,.78)*ga(r,.69)),1,.006)
    end(.83)
    begin('twig')
    x=u; y=v
    w=x*10+.16*cos(x*27+y*5)+.18*cos(12*y)+n*.056
    k=.51-.267*cos(x*2*pi)+.065*cos(x*6*pi-1.65)+n*.048
    k+=.057*sin(w*6.28)+.034*sin(w*12.57)+.036*noise(1,12)
    k+=.12*ga(y-.91,.046)-.24*ga(y-.471,.136)
    k-=.18*ga(lob(w/2),.036)*ga(v-.31,.27)
    base(ramp(k,(0,'3e1a26'),(.32,'693222'),(.55,'994e24'),(.8,'c07534'),(1,'ffb853')))
    for tx,ty in [(.35,.218),(.53,.79),(.8,.089)]:
        d=len2((x-tx)/.04,(y-ty)/.044)
        lay('692b1d',.7*ga(d,.48)+.53*ga(d-1,.11))
        shade(32*ga(d-1.24,.116))
    t=(y-.34)*12+.15*sin(x*6.28)+.025*n
    g=.55-.219*cos(6.28*x)-.286*cos(t*6.28)-.26*ga(lob(t),.052)+.09*sin(x*6.28*3+t*.8)
    lay('4a191d',.69*ga(t,.26)+.69*ga(t-3,.25))
    fill(abs(t-1.5)-1.51,ramp(g,(0,'651323'),(.28,'a91c1d'),(.63,'e3301e'),(.88,'ff6841'),(1,'ffaf57')))
    p=(v-.938)/.062
    fill(-p,ramp(.47+.34*sin(p*18)+.15*sin(7*x),(0,'b96b35'),(.33,'e4984d'),(.85,'ffd47d')))
    end()

def timber(d,w=.08,s=1,orientation=0):
    # distance field for layered, hand-hewn timber, measured in metres
    k=-d/w
    p=(v*6 if orientation==0 else u*6)
    h=k*3+.69*sin(p*2)+.266*sin(5*p+6*k)+n*.24
    val=.39+.37*ga(k-.319,.179)+.15*ga(k-.82,.14)-.23*ga(k,.105)
    val+=.074*cos(h*pi*2)+.042*sin(33*k+n)+.095*n
    lay('6e342c',.55*ga(d,.049))
    fill(d+.004,ramp(val*s,(0,'3e1c27'),(.33,'6c301f'),(.55,'9e4b22'),(.8,'cb793a'),(1,'ffbb63')),1,.016)
def gilt(d):
    fill(d-.019,'6b2c19',.91,.025)
    fill(d,ramp(-d,(0,'e7821b'),(.018,'ffca4a'),(.036,'ffef93')),1,.012)
def lamp(x,y,circle=False):
    if circle:
        d=len2(x,y)-.353
    else:
        d=box(x,y,.403,.455,.047)
    g=.66+.3*cos(x*6.6)-.42*y+.105*cos(y*16)+.22*ga(d+.054,.028)+.036*n
    lay('ffad31',ga(d,.066)*.65)
    fill(d,ramp(g,(0,'eb5d11'),(.29,'ff8a13'),(.61,'ffbf2a'),(.94,'ffe76c'),(1,'fff2b3')),1,.013)
    # dark leaded muntins and reflected light on the glass
    b=mn(abs(x),abs(y))-.029
    fill(mx(d,b-.025),'e07512',.65,.052)
    fill(mx(d,b),mix('712718','cd6f26',ga(b+.014,.006)))
    fill(mx(d,abs(x-y*.46+.174)-.026),'fffbe3',.38)
def village():
    for tile in ['front','back']:
        begin(tile)
        x=(u-.5)*4.34;y=.37+4.29*v
        a=abs(x)
        ht=4.68-.91*a
        g=.833-.16*ga(y-.348,.18)-.17*ga(y-2.64,.24)+.117*cos(x*3+y)+.082*n
        base(ramp(g,(0,'98533a'),(.43,'d99c69'),(.73,'ffdcab'),(1,'fff4d6')))
        if tile=='front':
            # bright plaster in a timber skeleton
            for xc in [-1.44,1.44]:
                d=box(x-xc,y-1.69,.559,.641,.093)
                lay('733424',ga(d,.165)*.66)
            lay('69312a',.69*ga(box(x,y-1.35,.69,.978,.34),.15))
        else:
            # back & returns share the same bracing
            d=abs(len2(a-2.23,y+.17)-2.092)-.118
            timber(mx(d,y-2.55),.14)
            timber(abs(x)-.154,.17)
            timber(box(x,y-.55,.262,.162,.049),.14)
            for i in [-1,1]:gilt(len2(x-.038*i,y-2.067)-.032)
        timber(abs(a-2.096+.035*sin(y*2))-.238,.243)
        timber(box(a-2.07,y-.563,.312,.174,.03),.196)
        timber(abs(y-2.64)-.192,.23,1.06,1)
        timber(abs(ht-y-.146)-.141,.151)
        timber(mx(.651-a,abs(y-3.517+.69*a)-.127),.14)
        for xp in [0,1.06,-1.06]:
            gilt(petal((x-xp)/.145,(y-2.65)/.147,8)*.14)
            for sign in (-1,1):
                dx=(x-xp)*sign-.31;dy=y-2.646
                gilt((len2(dx/.099,(dy-.31*dx)/.04)-1)*.053)
        if tile=='back':
            timber(len2(x,y-3.54)-.521,.12)
            gilt(petal(x/.354,(y-3.54)/.364)*.39)
            gilt(len2(x,y-3.54)-.096)
        if tile=='front':
            timber(len2(x,y-3.537)-.489,.134)
            lamp(x,y-3.537,True)
        lay('48212a',.57*ease((y-ht+.467)/.49))
        shade(-27*ga(2.28-y,.106)-19*ga(y-2.395,.18)-14*ga(a-1.85,.145))
        end(.83)
    for i in range(2):
        begin('door'+str(i))
        x=(u-.5)*1.50;y=v*1.99
        base(mix('957059','f9d69f',.5+.5*cos(y*3)))
        d=len2(x,mx(0,y-1.258))-.701
        timber(d,.192,1.1)
        t=abs(lob(x*4.77+.012*sin(13*y)+.006*n))
        k=.477+.223*sin(y*2.15)+.081*cos(x*14)+.069*n-.45*ga(t-.48,.046)+.173*ga(t-.384,.056)
        k+=.044*sin(x*102+.33*sin(8*y)+.6*n)-.213*ga(d+.212,.069)
        fill(d+.187,ramp(k,*([(.05,'111c37'),(.4,'193768'),(.7,'22578d'),(1,'56a7ce')] if not i else [(0,'591432'),(.39,'a31b25'),(.63,'da3021'),(1,'ff7843')])))
        fill(y-.027,'342137')
        for h in [.214,.882]:
            fill(box(x+.445,y-h,.095,.049,.021),'412438')
            gilt(len2(x+.401,y-h)-.021)
        gem((x-.365)/.066,(y-.711)/.073,['a44110','fba926','fff36e'])
        # wreath painted on planks
        x=x-.017;y=y-1.223
        t=atan(x,y);r=len2(x,y)
        lay('241425',ga(r-.26,.082)*.8)
        a=(r-.241)+.024*cos(12*t)
        fill(abs(a)-.092,ramp(.49+.26*cos(16*t-14*r)+.18*sin(35*t)+.092*n,(0,'133035'),(.39,'105638'),(.66,'288034'),(1,'a4c535')))
        for j in range(6):
            b=j*pi/3
            gem((x-.256*sin(b))/.031,(y-.256*cos(b))/.033,['8e1223','fb351a','ffa05a'])
        d=mx(abs(x)-.174,abs(y+.197)-.038-.288*abs(x))
        fill(d-.022,'95232b')
        fill(d,'ff3723')
        gem(x/.056,(y+.198)/.056,['97182a','e12d25','ffc45a'])
        end(.85)
        begin('roof'+str(i))
        h=v+.019*sin(9*u)+.006*n
        k=.41+.283*sin(3.2*h)+.19*ga(h-.263,.085)-.23*ga(h-.477,.043)+.23*ga(h-.548,.028)-.36*ga(h-.963,.089)
        k+=.064*cos(63*h+sin(9*u))+.043*noise(13,1.62)+.086*n
        base(ramp(k,*([(0,'441934'),(.4,'8d2025'),(.63,'bc2e26'),(.82,'ed4531'),(1,'ff8754')] if not i else [(0,'191e3d'),(.4,'173359'),(.67,'245a85'),(.82,'4286b0'),(1,'7acadb')])))
        for t in range(5):
            d=abs((u-.1-t*.2)*2.861)+abs(v-.29)
            fill(d-.071,'ffb65e',.87)
        end()
    begin('window')
    x=(u-.5)*1.14;y=(v-.5)*1.34
    base('7e3c26')
    timber(box(x,y,.569,.66,.057),.142,1.12)
    lamp(x,y-.033)
    timber(box(x,y+.578,.569,.077,.028),.097,1.13,1)
    end()
    for tile in ['stone','chim']:
        begin(tile)
        X=u*(5 if tile=='stone' else 2)
        Y=v*(2 if tile=='stone' else 4)
        x=lob(X-.5+np.floor(Y)*.5+.018*sin(Y*3))
        y=lob(Y-.5)
        d=box(x,y,.49,.478,.099)+.013*n
        g=.456+.173*y-.11*x+.092*cos(X*2.8+Y)+.074*n-.36*ga(d,.034)+.24*ga(d+.075,.048)*sat(.75+y)
        g+=.044*sin(9*x-11*y)
        base(ramp(g,(0,'2c2036'),(.22,'4d3d56'),(.5,'736882'),(.72,'958eaa'),(1,'c5b9cb')))
        end()

def save():
    Image.fromarray(sheet[::-1]).save('tmp/atlas.jpg',quality=97,subsampling=0)
if __name__=='__main__':
    bells();head()
    if 'land' in globals():land()
    if 'village' in globals():village()
    save()
