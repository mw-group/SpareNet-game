"""Pattern painting. Values are on the paper (sRGB) scale, before warm stock tint."""
import numpy as np
pi=np.pi
tau=pi*2
sin,cos,abs,exp=np.sin,np.cos,np.abs,np.exp
def clamp(x):return np.clip(x,0,1)
def step(x,w=1):return clamp(x/w+.5)
def fade(x,a,b):
    t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,p):return a+p*(b-a)
def ink(x,r=1):return exp(-(x/r)**2)
def ramp(x,a,b):return np.clip((x-a)/(b-a),0,1)
def fmod(x,t):return (x+.5*t)%t-.5*t
grain=np.random.default_rng(541).standard_normal((383,383))
def noise(x,y):
    a=np.floor(x).astype(int);b=np.floor(y).astype(int)
    s=x-a;t=y-b
    def read(i,j):return grain[(a+i)%383,(b+j)%383]
    return mix(mix(read(0,0),read(1,0),s),mix(read(0,1),read(1,1),s),t)
def daub(x,y):
    # Broad washes under a broken fan of bristles.
    n0=noise(x*.067,y*.042)
    x=x+2.1*n0+2.4*noise(x*.033,y*.054)+.094*y
    n1=noise(x*.19,y*.076)
    n2=noise(x*.57,y*.18)
    n3=noise(x*1.15,y*1.04)
    return n0*.56+n1*.68+n2*.54+n3*.37
def light(col,q,w,s,amount=1):
    d=q+w*(.24*s+.17*noise(q*.15,s))
    edge=fade(d,1.38*w,.45*w)
    return mix(col,240+11*s,amount*edge*(.20+.8*fade(s+.5*noise(q*.09,s*1.3),-.8,.21)))
def wash(x,y):
    """Fibres clump in the direction of the stroke. No white grain on wool."""
    n=noise(x/38,y/62)
    q=x+6*n+3*noise(x/16,y/42)+.09*y
    return (n*.53+noise(q/13,y/36)*.63+noise(q/4,y/17)*.51+
            noise(q/2,y/7)*.34+noise(x/1.8,y/2.1)*.26)
def pigment(x,y):
    # Low contrast, broad overlapping dry passes, angled with each fold.
    d=noise(x/46,y/36)
    a=x+5*d+2.6*noise(x/9,y/28)+.8*noise(x/2,y/5)
    b=y+.83*x+7*d
    u=noise(a/16,b/52)
    v=noise(a/6,b/39)
    w=noise(a/2.5,b/14)
    return (6*np.tanh(3.2*u)+4*np.tanh(2*v)+5*w+3*noise(a,b/1.8))
def fold(d,w,shadow):
    # One deep turn under a wide, low-contrast plane of heavy fabric.
    u=d/w
    return shadow*(.41*ink(u-1.22,1.52)-.66*ink(u+.12,.84)
                   -.33*fade(u,.22,-.36)*ink(u+.43,1.13)-.18*ink(u+1.5,1.56))
def rim(c,dist,along,width,gate):
    # Skip sections of the contour with a dry brush, never scatter white dots.
    pool=noise(along/24,3.4)+.17*noise(along/9,9.1)
    q=dist+1.9*noise(along/6,dist/10)+1.2*noise(along/3,dist/3)
    return mix(c,225+5*pool,gate*fade(q,width*.64,width*.21)*fade(pool,-1.04,.11))
def strap(bg,d,h,b=19,lum=1,stud=0):
    x=abs(d)-b
    c=54+24*lum+7*sin(h*.037)+7*cos(d*.13)-.34*d+5*noise(d/4,h/13)
    c=c-24*ink(x+4,1.9)+31*ink(x+1.4,2)+9*ink(x+7,2.5)
    if stud:
        r=np.hypot(fmod(h,stud),d)
        c=c-56*ink(r,4)+33*ink(r-3.6,1.8)
    return mix(bg*(1-.84*fade(x,13,0)),c,step(-x,2))
def buckle(bg,x,y,w=25,h=25):
    a=abs(x)-w;b=abs(y)-h
    d=np.maximum(a,b)
    c=bg*(1-.64*ink(d-3,5))
    c=mix(c,126+32*step(y-x,5)+21*ink(d,1.8)-41*step(d-2),step(3.8-abs(d)))
    c=mix(c,155-4*x,step(2.55-abs(x))*step(y)*step(h-y))
    return c
def shirt(u,z,src):
    t=(u-.5)*tau
    x=sin(t)*np.interp(z,[841,894,1000,1041,1174,1255,1323,1388,1429,1445],[178,184,159,142,160,176,177,171,163,104])
    l=cos(t);a=abs(x)
    r=abs(t)*151
    side=abs(sin(t))
    q=x*.92+z*.16+18*sin(t*3+z*.012)
    s=wash(q,z);e=noise(z*.18,q*.33)
    # Broad planes of coat, compressed at the small of the back.
    upper=fade(z,1040,1425)
    back=42+upper*28+9*side+6*sin(4*t+.006*z)+6*s
    back+=6*sin(q*.056+z*.012)+14*fade(z+.38*a+5*s,1334,1446)
    back+=fold(z-1069-.32*a+12*sin(t*4)+4*s,18,24)
    back+=fold(z-1137+.43*x+4*s,27,19)*fade(-x,12,136)
    back+=fold(x-.37*(z-1246)+7*sin(z*.018)+4*s,21,23)*fade(z,1390,1161)
    back+=fold(a-103+.25*(z-1150)+3*s,17,17)*fade(z,1350,1054)
    back-=20*ink(z-1013,45)+16*fade(side,.65,1)*fade(z,1137,1276)
    back+=fold(z-893+.25*a+1.9*s,13,23)
    back+=pigment(141*sin(t)+.36*z+12*sin(z*.019+t*2),z)
    # stretched apron bib
    seam=r-133-(z-1080)*.106
    bib=29+7*cos(t*7+sin(t*4)+z*.009)+5*s+6*sin(z*.025+t*3)
    for h,b,angle in [(1015,13,.19),(1063,18,.28),(1148,15,.13),(1294,21,-.24)]:
        d=z-h-angle*a-10*sin(t*5)+3*s
        bib+=fold(d,b,19)
    edge=np.maximum(seam,z+.24*a-1281)+s
    bib+=.6*pigment(x-.2*z,z)
    c=mix(back*(1-.65*ink(edge-4,8)),bib+12*ink(edge+6,3),step(-edge,3))
    # apron braces laid over rolled shoulders, crossed on back
    for sign in (-1,1):
        p=x*sign
        d=p-113-.045*(z-1234)+.00044*(z-1342)**2+.91*e
        bb=strap(c,d,z,17,.9,35)
        bb=buckle(bb,d,z-1347,21,16)
        c=mix(c,bb,step(l)*step(z-1220))
        rr=strap(c,(p-.564*(z-1215))*.87+e,z,17,.93)
        c=mix(c,rr,step(-l)*step(z-989))
    # Continue the sling up from the leg chart into the two back buckles.
    # The first eight stations of each thigh meet half the 16-point yoke.
    left=71*(4*pi-8*abs(t))/5+53+.23*(841-742)
    sling=mix(left,(2.555-abs(t))*142,fade(z,841,966))
    c*=1-.24*fade(z,964,849)
    c=mix(c,strap(c,sling,z,17,1),step(979-z)*step(-l))
    # stacked cast shadows at the belt
    h=z-974-(8*sin(t*2+.5)+10*cos(t*3))+1.2*e
    c=strap(c,h,x,26,1,45)
    c=mix(c,buckle(c,x+38,h,39,29),step(l))
    c=mix(c,buckle(c,a-94,h,22,28),step(-l))
    # Sling keeper stamped into the belt at the rope seat
    br=np.hypot(x*.89,z-976)-33
    ring=32+8*s+96*ink(br+3,4)+29*ink(br+9,2.2)
    c=mix(c*(1-.8*ink(br,7)*step(-l)),ring,step(-br+3)*step(-l))
    # five stone marking pegs, black slits between the leather sockets
    for i in range(5):
        dx=x-(i-2)*39
        y=z-1135-.0025*x*x
        dx+=y*(i-2)*-.064+.48*e
        cy=y-[8,1,0,-9,-4][i];width=10+.028*cy
        a1=abs(dx)-width
        edge=np.maximum(a1,np.maximum(cy-56,-cy-66))
        c*=1-step(l)*.85*ink(np.maximum(edge+3,0),9)
        m=94+55*step(dx+5)+38*step(dx-6)+.64*cy+11*s
        m=mix(m,221+16*s,step(cy-48-.22*dx))
        m*=1-.5*fade(y,-9,-46)
        c=mix(c,m,step(-edge)*step(l))
        h=y-.011*dx*dx
        sock=24+11*cos(.176*dx)+34*ink(h+2,2.2)+27*ink(abs(dx)-16,2.5)
        c=mix(c,sock,step(-h)*step(35+h)*step(18.5-abs(dx))*step(l))
    # enamel time dial without a hand, worn metal rolled rim
    dx=(x+82)*1.22;dy=(z-1261+.22*dx)*.86
    d=np.hypot(dx,dy)
    th=np.arctan2(dx,dy)
    dial=175+.72*dy+14*s-44*ink(d-26,1.45)-76*ink(d-31,1.7)+54*ink(d-34,2)
    dial-=131*(step(d-17)*step(24-d)*step(1.42-abs(fmod(th,pi/6)*d))+ink(d,2.45))
    c*=1-.86*step(l)*ink(np.maximum(d-34,0),7)
    c=mix(c,dial,step(l)*step(35-d))
    c+=4*s+2*e
    c*=1-.72*fade(z-.64*a,1273,1406)*fade(a,159,73)*fade(l,-1,.65)
    # A little stone flour has settled on the top plane of the yoke.
    c+=fade(z+7*s+.14*a,1369,1454)*fade(a,44,135)*(26+4*s)
    c+=9*fade(-l,.56,.9)*fade(z,1265,1411)
    return c
def head(u,z,src):
    t=(u-.5)*tau;l=cos(t);x=sin(t)*90
    arc=abs(t)*90
    s=daub(t*86,z);e=noise(t*43,z*.48)
    # Skin and worn brow, frontal study; cool dark side planes
    c=147+21*cos(t-.8)+18*sin(t*4)+18*s
    brow=src(345-.496*x,179-(z-1590)*.67)
    c=mix(c,brow*1.08,fade(l,.28,.6)*fade(z,1570,1589))
    c*=1-.43*ink(z-1574,22)
    # goggle strap and folded ear
    d=z-1576-.13*(arc-55)
    c=mix(c,strap(c,d,arc,10,.4),step(arc-53))
    ear=np.hypot((arc-141-.19*(z-1584))*.84,(z-1584)*.54)
    c=mix(c,94+58*ink(ear-11,3)-69*ink(ear-6,3)+21*s+.91*(z-1572),step(16-ear))
    c=mix(c,strap(c,z-1572,x,7,0),step(24-arc))
    # Kerchief falls to a crooked point across the chin
    w=wash(x+.43*z,z)
    b=z-1559+.33*arc-.0024*arc**2-10*cos(t*3)+5*sin(t)+w
    cloth=82+8*sin(b*.062)+7*w+15*cos(t)+.36*(z-1500)
    f=src(345-.52*x,208+(1556-z)*.674-3*sin(t))
    cloth=mix(cloth,np.minimum(f,156),.66*fade(l,.19,.71)*fade(z,1445,1472)*fade(z,1561,1544))
    for h,sl in [(1530,-.29),(1498,-.61),(1475,.44),(1446,-.32)]:
        d=z-h-sl*x+1.8*w-.12*arc
        cloth+=fold(d,9,24)
    cloth+=19*ink(b+4,4)-19*ink(b+13,7)
    cloth=np.clip(cloth+.84*pigment(b,x),24,143)
    c=mix(c*(1-.7*ink(b-4,7)),cloth,step(-b))
    # turban over the dome
    scalp=191+33*cos(t-.65)+16*s+11*e
    c=mix(c,scalp,fade(z,1619,1653))
    q=z-1633-3*sin(3*t)
    wrap=58+11*sin(3*t)+7*w
    for sh in (0,17,-11):
        h=q-sh+9*sin(2*t-.081*sh)+w
        wrap+=fold(h+6,5,23)
    wrap=mix(wrap,src(344-.5*x,145-(q)*.64),.58*fade(l,.2,.72))+.62*pigment(q,x)
    c=mix(c*(1-.68*ink(abs(q)-21,7)),wrap,step(21-abs(q)))
    c+=3*w+3*e
    return light(c,1690-z,18,s)
def lens(u,z,side,src):
    a=(u-.5)*2;b=(z-.5)*2
    r=np.hypot(a,b)/.748
    s=daub(a*47,b*38)
    lit=side*a+b
    metal=36+13*lit+10*s+72*ink(r-.75,.05)+35*ink(r-.887,.033)+103*ink(r-.742,.023)*step(lit)
    metal-=31*ink(r-.615,.052)+24*ink(r-.81,.021)
    lens=232+11*s+4*lit-50*fade(r,.37,.58)-26*ink(r-.52,.04)+43*ink(r-.46,.022)*step(-lit)
    # The outer annulus returns from the hard cup onto the painted temple
    surround=100+27*b+12*s+17*sin(b*21+a*4)-34*ink(b+.32,.1)
    band=b+.05
    tape=55+9*s+25*ink(abs(band)-.149,.036)-17*ink(abs(band)-.104,.02)
    surround=mix(surround,tape,step(.18-abs(band),.024))
    # Follow the ten points of the socket back into the head chart so
    # the kerchief and goggle tape continue through the two temples.
    th=np.arctan2(b,a)%(2*pi)
    sector=th/(pi/5)
    j=np.floor(sector).astype(int)
    arc=(sector-j)*(pi/5)
    f=sin(arc)/(sin(arc)+sin(pi/5-arc))
    def socket(vals):
        v=np.array(vals)
        return mix(v[j],v[(j+1)%10],f)
    ax=socket([3,3,2,1,0,0,0,1,2,3])
    hz=socket([1573,1604,1604,1604,1604,1573,1545,1545,1545,1545])
    radial=abs(np.hypot(a,b)*cos(arc-.1*pi)/cos(.1*pi))
    tem=radial*.5-.5
    patch=head(.5+side*ax/16,hz+tem*2*(hz-1571),src)
    patch*=1-.59*ink(radial-.735,.075)
    surround=mix(surround,patch,fade(a,.32,.69)*fade(radial,.73,.91))
    metal+=37*ink(r-.82,.023)+23*ink(r-.858,.016)
    c=mix(metal,lens,step(.543-r,.029))
    return mix(c,surround,step(r-.936,.064))
def pants(u,z,src,side):
    # Z follows the cloth down the bent leg. Positive l is the kneecap.
    t=tau*u-pi
    o=cos(t);l=sin(t)
    x=t*71
    s=wash(x+sin(z*.018+t)*16+33*side,z)
    e=noise(x*.24,z*.32)
    k=z-514-8*sin(t*2)+side*9
    high=fade(l,-.44,.91)
    exposed=fade(o,-.82,.27)
    # Deep shade under the seat and behind the knee, pooled wash on its cap.
    c=31+16*exposed+21*high+6*side*o+6*s+2*e
    c+=7*cos(4*t+.006*z)+5*noise(x/24+z/125,z/84)
    c-=18*ink(k-27,72)*fade(l,.46,-.56)+22*fade(z,733,847)
    c+=21*ink(k-11,62)*high+9*fade(o,-.03,.84)*ink(k,89)
    # The shadows fan away from each bent knee. Vary their direction and
    # spread across the inner seam so each side has a different pattern.
    q=3*s+2*side*sin(4*t+z*.02)
    c+=fold(k-58-58*l-24*o+q,19,32)*fade(l,.81,.06)
    c+=fold(k-108+62*l-39*o+q,23,25)*fade(l,.95,.18)
    c+=fold(k+12+46*l+15*o+q,13,27)*fade(l,.6,-.55)
    c+=fold(k+46-35*o+46*l+q,15,30)*fade(o,-.83,.07)
    c+=fold(k+69+28*l+16*o+q,16,31)
    c+=fold(k+94-16*l-16*o+q,10,20)
    c+=fold(67*o+.38*k+5*s-11,14,22)*high*fade(k,38,-24)
    c+=13*fade(l,.38,.91)*ink(k-47,68)
    c+=pigment(x+side*43+.29*z+19*sin(t+z*.025),z)
    c*=1-.17*fade(z,459,403)
    c=np.clip(c,11,124)
    # Seat webbing with a dark cast shadow either side of the keeper.
    h=z-686-55*l+41*o+3*sin(t*4)+.9*e
    c=strap(c,h,x,21,.97,43)
    c=buckle(c,x-26,h,25,25)
    d=x+53+(.23*(z-742))
    c=mix(c,strap(c,d,z,17,.87),step(h-17))
    c+=3*s+1.5*e
    # A soft ashy lip on the high fold, also seen head-on during a step.
    cap=abs(z-(549 if side>0 else 693)-12*o)+16*abs(t-1.77)
    c+=27*fade(cap,31,6)*fade(l,.54,.96)
    # Overlapping puttees. Reserve the very light value for the hands.
    roll=z+34*u+8*sin(2*t+z*.032+side)+5*cos(t+.019*z)+1.2*s
    d=fmod(roll,34)
    band=116+14*o+12*l+4*side+6*s+2*e+9*sin(3*t+z*.025)
    band+=.49*d-36*ink(d+13,4.6)+5*ink(d-9,6)
    band+=.64*pigment(roll*.79,x*.6)
    band-=41*ink(z-390-8*l,18)+18*ink(z-171,14)
    band=np.clip(band,31,158)
    c=mix(c,band,step(397-z+8*sin(2*t)+s,2))
    # Scuffed cloth shoes and a quiet turned sole. The straps are darker
    # at the welt, with no specular streak running down the boot.
    a=t*48
    shoe=50+7*l+11*o+6*s+1.6*e+5*sin(t*4+z*.036)
    shoe+=.79*pigment(z*1.3+12*cos(t*2+.032*z),a)
    for h,sl in [(139,15),(110,-14),(88,-9)]:
        d=z-h-sl*o-1.5*s
        shoe+=fold(d,7.8,25)
    toe=fade(l,.10,.86)
    shoe+=toe*(21*ink(z-61,22)-15*ink(z-34,6))
    shoe+=9*fade(o,.21,.88)*ink(z-50+10*l,26)
    shoe+=10*ink(z-32,4)
    shoe=strap(shoe,z-153-6*l+e*.61,a,11,.28)
    shoe=buckle(shoe,a,z-153-6*l,11,14)
    shoe=mix(shoe,20+3*s+22*ink(z-20,3)-9*ink(z-14,2.5),step(23-z))
    return mix(c,shoe,step(170-z+6*l+e))
def fingers(x,b,lit,s):
    h=b+1.6*sin(.072*x)+.037*x+.67*s
    d=fmod(h+10,24)
    c=191+24*lit+13*s-24*(d/10)**2
    c+=27*ink(d-4,4)-91*ink(d+10,2)-54*ink(d-11,1.7)
    c+=36*ink(x,11)*ink(d,6)-17*ink(x+10,5)
    c-=27*ink(abs(x)-16,2.6)
    return c
def sleeve(u,z,src,side):
    t=u*tau
    a=-cos(t);l=sin(t);x=t*66
    s=daub(x+9*sin(.028*z-t),z)
    e=noise(x*.49,z*.33)
    # Weight of the folded sleeves. The powder lies in a broad muted
    # patch on the shoulder. Only a short part of its crest catches light.
    w=wash(x+.37*z+9*sin(t*2)+50*side,z)
    q=z+8*sin(t*2+.7)+2.8*w
    c=57+19*a+7*l+7*w+7*sin(3*t-.014*z)+1.8*e
    c+=fold(q-73-38*l+24*a,18,19)*fade(a,.84,.11)
    c+=fold(q-124+37*l-31*a,15,28)
    c+=fold(q-158-31*l+25*a,17,25)*fade(l,.92,.2)
    c+=fold(q-196+26*l,11,25)
    c+=fade(57-z+46*a+12*l+6*w,-68,33)*(22+12*a+6*side)
    c+=pigment(x+.55*z+14*sin(.025*z+t)+75*side,z)
    c+=fold(z-84+48*l-22*a+2*w,15,20)*fade(l,.03,.80)
    c=np.clip(c,15,132)
    crest=abs(t-pi-.53+.001*z)*74+.1*abs(z-36)
    c=rim(c,crest,z+57*side,29,fade(z,76,50)*fade(z,1,24)*.39)
    # Turned cuff, two broad overlapping planes and the dark hollow
    # beneath them. The wrist stays sharply separated from the sleeve.
    h=z-248+8*l+5*sin(t*2)+1.6*s
    roll=91+17*a+9*l+7*w+2*e+6*cos(h*.061-1.26*l)
    roll+=fold(-h-3+7*sin(2*t+side)-1.3*w,8,29)
    roll+=fold(-h+24+8*sin(t)-1.7*w,10,32)
    roll+=8*ink(h+29,6)-27*ink(h-32,6)
    roll+=.85*pigment(h*1.3,x)
    c=mix(c*(1-.6*ink(h+35,14)),np.clip(roll,25,135),step(36-abs(h),3))
    # Chalk-white meaty ridge of the forearm, tendon strands clear of it
    q=t+.67*(z-337)/300
    skin=190+32*a+15*l+12*cos(t*3+.004*z)+12*s+7*e
    skin+=16*ink(cos(q*2),.42)-24*ink(cos(q*2+.48),.27)
    skin+=21*ink(sin(t*3-1.3),.36)*fade(z,449,561)
    skin-=94*ink(h-33,26)+39*ink(z-336+27*l,11)*step(l)
    skin+=21*ink(z-326-19*l,10)*step(-l)
    skin=light(skin,abs(t-pi)*46,18,s)
    skin-=22*ink(z-631+16*sin(t),5)
    # closed hand, edge of thumb, four overlapping fingers
    b=l*54
    finger=fingers((z-747)*.67,b,.66+a*.7,s)
    skin=mix(skin,finger,fade(z+24*cos(t),683,734))
    # Thumb curls round the heel of the haft
    thumb=np.hypot((z-695-.18*b)*.75, (fmod(t-1.16,tau)*43+.52*(z-695)))
    skin=mix(skin*(1-.67*ink(thumb-21,4)),203+23*s+22*l-31*ink(z-716,2),step(20-thumb,6))
    skin-=49*ink(z-698-26*a,3.7)*fade(l,.25,.81)
    skin+=28*ink(z-690-26*a,7)*fade(l,.25,.81)
    return mix(c,skin,step(h-37))
def paint(tag,u,z,src):
    side=-1 if tag.endswith('L') else 1
    if tag=='coat':return shirt(u,z,src)
    if tag=='face':return head(u,z,src)
    if tag.startswith('lens'):return lens(u,z,side,src)
    if tag.startswith('leg'):return pants(u,z,src,side)
    if tag.startswith('arm'):return sleeve(u,z,src,side)
    if tag.startswith('fist'):return fingers(17+11*ink(u-.5,.18),(z-.5)*54/.49,.9,daub(u*44,z*59))
    s=daub(u*154,z if z.max()>2 else z*120)
    t=tau*u
    if tag=='tab':
        w=wash(u*166+26*sin(z*2+t),z*291)
        c=31+13*sin(t*2.45+z*2)+5*w+6*sin(t*4.25+z*3)
        d=abs(u-.5)-.47
        c+=10*ink(d+.035,.017)+12*ink(d+.09,.019)
        c+=fade(z+.024*w,.52,1)*(37+6*w)
        c+=fold(z-.71+.58*abs(u-.55)+.011*w,.049,24)
        c+=pigment(u*175+12*cos(t+z*3),z*252)
        c+=fade(z+.019*s,.86,1)*(14+6*w)
        return np.clip(c,9,112)
    if tag.startswith('tie'):return 53+14*sin(t+z*4)+6*s+17*ink(u-.14,.092)
    if tag=='iron':
        a=fmod(u,1/6)*6
        c=27+18*cos(t)+7*s+38*ink(a,.08)+36*ink(u-.83,.055)
        c+=35*ink(z+221,11)+108*ink(z+243,4)+26*ink(z+173,6)
        c+=27*fade(z,830,1100)+92*ink(z-1091,8)
        c+=fade(z+14*s,1087,1214)*(139+46*sin(3*t)+25*s)+65*ink(z-1241,9)
        return light(c,abs(fmod(u-.02,.5))*155,3,s,.92)
    if tag=='wood':
        return 82+21*s+21*cos(t)+17*cos(5*t+.02*z)+45*ink(z+99,7)-36*ink(z-140,18)
    if tag=='maul':
        c=181+35*cos(t)+16*s+12*sin(5*t+.01*z)
        c+=22*ink(fmod(u,1/8),.011)
        c-=65*ink(abs(z)-60,5)+41*ink(abs(z)-71,3)+35*fade(abs(z),73,96)
        c+=34*ink(abs(z)-54,2)
        return light(c,abs(fmod(u-.117,1))*196,14,s)
    if tag.startswith('sole'):return 19+9*s+9*sin(23*z)
    if tag=='crown':return 233+11*s
    if tag in ('strike','butt'):
        r=np.hypot(u-.5,z-.5)
        return 162+21*s+24*cos(t)+25*sin(36*r)-31*ink(r-.39,.026)+64*ink(r-.462,.023)
    return (239 if tag=='edge' else 156)+15*s
