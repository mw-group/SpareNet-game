"""The colours are display referred. All light, glints and small relief go in the one atlas."""
import numpy as np
from numpy import sqrt,abs,cos,sin,exp,pi,maximum as mx, minimum as mn, arctan2
T=2*pi
def sat(x):return np.clip(x,0.,1.)
def E(x):return exp(-x*x)
def S(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def edge(x,w=1.25):return S(w,-w,x)
def V(x):return np.asarray(x)[...,None]
def mix(a,b,f):return np.asarray(a)+V(sat(f))*(np.asarray(b)-a)
def C(r,g,b):return np.array([r,g,b])
def norm(x,y):return sqrt(x*x+y*y)
def oval(x,y,w,h):
    return edge((norm(x/w,y/h)-1)*min(w,h))
def wavy(x):return .56*sin(x*1.21)+.3*sin(3.17*x-1.7)+.14*sin(x*9.7+.78)
def shade(tag,x,y,z,nx,ny,nz,ao,u,v):
    n=tag.rstrip('RL');s=1 if tag.endswith('R') else -1
    X=abs(x)
    noise=(np.mod(sin(12.9898*x+78.233*y+7.213*z)*43758.5453,1)-.5)
    sun=.84*nz-.345*ny-.22*nx
    ambient=(.50+.43*sun+.11*nz-ao*.89)
    gold=C(247,178,54)
    skin=mix([199,109,80],[255,199,139],.49+.44*sun+.09*nz)
    skin=mix(skin,[255,217,165],.24*S(.27,.9,sun))
    skin+=V(4*E((sun+.58)/.18)+noise*2)
    skin-=V(ao)*C(60,83,65)
    if n in ['face','jaw','nose','ear','neck']:
        a=skin.copy()
        if n=='neck':return a-V(.5+ao*.5)*C(12,18,15)
        if n=='jaw':return a
        if n=='ear':
            hot=E((y+29)/54)*E((z-1105)/52)
            a=mix(a,[255,137,94],.52*hot+.25)
            a+=V(23*E((v-.51)/.145))
            a=mix(a,[165,69,49],.62*S(.68,1,v))
            a+=V(30*E((v-.903)/.09)*E((z-1094)/16))
            a-=V(E((X-219-.005*(z-1100)**2)/11)*E((z-1107)/33)*S(-30,-63,y))*C(59,79,54)
            return mix(skin,a,S(0,.29,v))
        if n=='nose':
            a=mix(a,[250,133,75],.54)
            a-=V(E((z-1100)/10))*C(40,55,48)
            a+=V(E((x+4)/16)*E((z-1123)/7))*C(30,50,50)
            nose=mix(a,[255,243,207],.89*oval(x+7,z-1123,5,2.6))
            nosemask=S(.015,.53,v)
            a=skin.copy()
            v=np.interp(z,[1092,1138],[.45,.605])
        # warm cheeks, reflected light, shadow along the hairline
        front=S(-35,-105,y)
        a+=V(front*(.35+.65*E((z-1150)/134)))*C(9,14,8)
        a-=V(E((v-1)/.113))*C(35,55,44)
        a+=V(E((z-1007)/20)*front)*C(16,6,0)
        a=mix(a,[255,100,68],front*.84*E((X-135)/48)*E((z-1090)/34))
        a=mix(a,[255,152,119],front*.18*E((X-109)/79)*E((z-1099)/57))
        a-=V(E((z-1103)/14)*E(x/31))*C(67,60,38)
        for i in [0,1,2]:
            a=mix(a,[205,72,48],.44*front*oval(X-122-9*i-.56*(z-1086),z-1086,1.9,5.6))
        a=mix(a,[255,222,176],.78*front*oval(X-124,z-1096,6,2))
        # delicate shadows of the frames
        radius=norm(X-79,z-1143)
        a-=V(front*(.6*E((radius-54)/7)+.5*E((radius-55)/15)))*C(30,48,35)
        a-=V(front*E((z-1145)/8)*E(x/24))*C(18,38,28)
        for i in range(2):
            t=(X-123-4*i)/43
            k=1129-12*i+6*sin(pi*t)-10*t
            a=mix(a,[157,63,40],front*.76*edge(abs(z-k)-3*sin(pi*t),1.8)*S(0,.26,t)*S(1,.58,t))
            a+=V(front*E((z-k+4)/3)*E((t-.46)/.34)*13)
        # eyes
        dx=X-76+.053*(z-1151);dz=z-1152
        r=norm(dx/24,dz/39)
        a-=V(E((r-1)/.27)*front)*C(25,42,35)
        a-=V(front*E((X-80)/42)*E((z-1180)/21))*C(22,30,20)
        a+=V(front*E((r-1.18)/.12)*S(0,-22,dz))*C(29,31,22)
        eye=mix([41,23,37],[155,77,37],S(8,-38,dz))
        eye+=V(E((r-.79)/.14)*S(-6,-32,dz))*C(60,58,9)
        eye=mix(eye,[34,20,33],edge((norm(dx/19,(dz-6)/30)-1)*20,2))
        eye+=V(E((dz-18)/10))*C(19,13,16)
        eye=mix(eye,[54,23,28],S(.85,1,r))
        a=mix(a,[58,26,34],front*oval(dx,dz-2,25.2,40.8))
        a=mix(a,eye,front*edge((r-1)*24))
        a=mix(a,[255,252,235],front*oval(x-np.where(x>0,76,-76)+6,z-1169,7.7,8.9))
        a=mix(a,[255,231,186],front*.9*oval(dx-7,dz+22,3.6,3.8))
        # eyebrows of brushed silver
        t=(X-32)/88
        bh=1214+16*sin(pi*t+.16)+2*t-2*S(70,105,X)
        w=7.7*sat(sin(pi*t))**.6*(1.34-.82*t)
        mask=edge(abs(z-bh)-w,1.5)*front*S(0,.045,t)*S(1,.97,t)
        a-=V(E((z-bh+5)/10)*S(.0,.13,t)*S(1,.82,t)*front)*C(77,83,63)
        brow=mix([101,67,68],[247,231,221],S(-6,4,z-bh))
        a=mix(a,brow,mask)
        # heart-shaped smile and dimples
        q=X/58
        high=1071+9*q*q
        low=1073-60*sqrt(sat(1-q**2.45))
        lip=mx(mx(z-high,low-z),X-57.6)
        a-=V(front*(E((lip-1.5)/4)*.7+E((X-57)/10)*E((z-1077)/10)))*C(45,62,40)
        a+=V(front*E(x/27)*E((z-1007)/4))*C(29,34,21)
        mouth=mix([68,19,29],[171,54,42],S(1068,1007,z))
        mouth=mix(mouth,[49,15,28],E((lip+1)/2)*.8)
        tongue=norm(x/44,(z-1014)/27)
        mouth=mix(mouth,mix([219,72,71],[255,148,112],E(x/32)*E((z-1025)/12)),edge((tongue-1)*20))
        dy=z-(1068+.003*x*x)
        tx=abs(X-16)-12
        sdf=norm(mx(tx,0),mx(abs(dy)-8,0))+mn(mx(tx,abs(dy)-8),0)-5
        mouth-=V(E((sdf-2)/5))*C(35,22,20)
        mouth=mix(mouth,mix([255,244,218],[208,150,121],S(1059,1074,z)),edge(sdf))
        a=mix(a,mouth,front*edge(lip))
        if n=="nose":a=mix(a,nose,nosemask)
        return a
    if n in ['hair','knot','knotneck','pinroot']:
        t=abs(2*u-1)
        if n=='hair':
            # flowing channels fan out from her part, change direction over the ears
            roll=S(.0,.07,t)*S(.63,.39,t)
            split=S(.67,.47,t)
            wave=v+.135*sin(t*11+.64+v*2)*E((v-.22)/.41)-.23*S(.26,.64,t)+.05*sin(t*5+8*v)
            sweep=wave*4.6
            flow=(t+.046*sin(u*T*3+v*6))*7+.43*sin(5*v+1.5*t)+.41*sin(v*8+t*6)*E((t-.62)/.24)
            boundary=.35+.24*S(.37,.66,t)+.46*S(.64,.84,t)
            fringe=S(.56,.45,t-.18*v)*S(.87,.7,v)
            groove=E((wave-.065)/.037)*roll
            lobe=.076*cos(flow*T+.9)+.025*cos(T*flow*2)
            ch=E((sin(flow*pi))/.37)*.12
            bands=wave*3-.16*sin(wave*6+5*t)
            ch=(ch-lobe)*(1-fringe)+fringe*(.15*E(sin(bands*pi)/.47)-.04*cos(bands*T-.7))
            shade=.56+.235*nz-.095*ny-.055*nx-.26*E(v/.095)-.46*ao-.26*E(t/(.036+.075*v))*S(.76,.2,v)-ch
            shade-=.285*E((v-.14-.15*S(.14,.45,t))/.052)*E((t-.34)/.19)
            shade-=.155*E((v-.36)/.07)*E((t-.59)/.17)
            gl=E((v-.27-.093*cos(t*9))/.09)*1.12*fringe
            gl+=(1-fringe)*(.72*E((v-.47-.061*sin(flow*3))/.12)+.84*E((v-.775-.025*cos(flow*2))/.105))
            gl+=.28*E((v-.59)/.17)*fringe
            # curved forelock dipping over each temple
            cut=.143+.21*S(.07,.27,t)-.185*S(.315,.55,t)
            front_wave=E((t-.27)/.225)
            shade+=front_wave*(.115*E((v-cut-.11)/.092)-.171*E((v-cut)/.035))
            shade-=.18*E((v-.81+.04*sin(t*12))/.06)*E((t-.88)/.37)
            shade+=.074*cos(26*flow/7-1.13*v)*E((t-.86)/.24)
            shade-=.24*E((v-.98)/.11)
            gl-=.22*E((v-.99)/.066)
            # fine tapering strands
            b=(v-.66*cut+.042*sin(9*t+v*12))*94+2*sin(9*t)+.13*sin(61*wave)
            f=flow*9+.65*sin(19*v+7*t)
            stria=(1-fringe)*(.65*wavy(f*3.6)+.55*wavy(f*7.4)) + fringe*(.65*wavy(b*2.05)+.55*wavy(b*4.33))
        else:
            if n=='pinroot':
                u=(arctan2(x,30-y)/T+.5)%1
                v=np.interp(z,[1390,1407,1440,1470,1490,1498],[0,.14,.35,.58,.8,1])
            flow=u*11+v*1.66-.24*sin(v*5+u*6)
            shade=.57+.27*nz-.10*ny-.07*nx-.22*E(v/.24)-.42*ao-.088*E(sin(flow*pi)/.3)
            gl=E((v-.55+.069*cos(11*u))/.121)*1.32
            stria=.8*wavy(flow*16)+.6*wavy(flow*33)
            if n=='knotneck':return mix([99,73,89],[178,149,161],.5-.4*v+.16*nz)
        shade+=stria*.069+gl*(.20+.046*stria)+.014*noise
        a=mix([91,68,86],[210,196,207],S(-.13,.71,shade))
        a=mix(a,[255,250,246],S(.5,1.12,shade))
        return a+V(stria*5+gl*4)
    if n in ['pin','rim','temple','bridge']:
        metal=.48+.4*nz-.19*nx-.1*ny-.28*ao
        a=mix([100,43,23],[254,180,40],S(.03,.6,metal))
        a+=V(E((metal-.82)/.144))*C(55,67,113)
        a+=V(E((metal-.33)/.09))*C(45,32,9)
        a+=V(S(.95,1,nz))*C(47,71,116)
        if n=='rim':
            a-=V(E((u-.54)/.093))*C(12,36,29)
            a+=V(oval(X-44,z-1191,8,6)+.74*oval(X-109,z-1105,6,5))*C(62,117,195)
            a-=V(E((u-.252)/.09))*C(37,51,24)
        if n=='pin':
            red=mix([100,19,22],[255,86,46],metal)+V(37*E((metal-.85)/.074))
            a=mix(red,a,S(.3,.325,v) if s<0 else 0)
            a+=V(oval(x+183,z-1482,7,5))*C(31,42,73)
        return a
    return fabric(tag,n,s,x,X,y,z,nx,ny,nz,ao,u,v,noise,skin,sun)
def hem(a,d,bright=1,width=15):
    a-=V(E((d+width*.44)/7))*C(34,24,22)
    t=d/width
    ribbon=mix([180,86,27],[255,192,52],.42+.26*bright-.34*t)
    ribbon+=V(E((t+.24)*5))*C(56,58,65)
    ribbon-=V(E((t-.43)*8))*C(39,32,7)
    return mix(a,ribbon,edge(abs(d)-width*.5,1.7))
def waves(a,x,y,amt=1):
    # three rows of interlocking circular wave fans
    lines=0
    for i in [2,1,0]:
        r=norm((x+.5*(i+1))%1-.5,y-i*.249)
        mask=edge(r-.54,.027)*S(-.06,.14,y-i*.249)
        stripe=edge(abs(((r-.108)/.155+.5)%1-.5)-.195,.14)
        lines=lines*(1-mask)+mask*stripe
    return a+V(lines*amt)*C(57,41,46)
def fold(h,w,d,t,amount=1):
    mask=E(d/t)
    return amount*(.6*E((h-w*.94)/(w*1.14))-E(h/w))*mask
def flower(a,x,y,z,light):
    z=z-777
    def petals(x,z):
        p=(arctan2(x,z)+pi/5)%(T/5)-pi/5
        r=norm(x,z)
        return norm(r*sin(p),r*cos(p)-45)-35
    d=petals(x,z)
    a-=V(E(mx(petals(x-2,z+8),0)/7)*S(0,85,y))*C(51,25,26)
    a-=V(E(mx(petals(x,z+4),0)/14)*S(0,85,y))*C(32,19,22)
    petal=mix([224,184,159],[255,248,223],.68+.28*light)
    petal+=V(14*E((d+6)/4)-24*E(norm(x,z)/37))
    petal-=V(22*E(d/3))
    a=mix(a,petal,edge(d,1.8)*S(10,95,y))
    p=(arctan2(x,z)+pi/8)%(T/8)-pi/8
    r=norm(x,z);ray=norm(r*sin(p),r*cos(p)-29)
    d=mn(mn(r-13,ray-6.5),mx(r-30,r*abs(sin(p))-2.6))
    a-=V(E(d/4)*S(0,80,y))*C(46,55,45)
    return mix(a,mix([214,111,28],[255,213,60],.65+.39*E((z-5)/6)),edge(d)*S(0,80,y))
def lapel(a,x,y,z,v,skin,light,noise):
    # fabric crossing the chest with an ivory folded edge
    front=S(32,-49,y)
    shift=10*E((z-932)/28)
    t=(z-734)*.43+5+.00019*(z-720)**2-shift
    t=t+2*sin((z-710)*.032)
    l=-t+14+.18*(795-z)
    def facing(a,d,show):
        w=26
        a=a.copy()
        a-=V(E((abs(d)-w-1)/8)*show)*C(62,45,36)
        silk=mix([163,110,88],[255,239,207],.76+.17*light+.12*E(d/13))
        silk+=V(noise*5+3*sin(d*2.4)+10*E((abs(d)-w+8)/3.5))
        silk-=V(E((abs(d)-w+2)/2.5))*C(28,37,29)
        return mix(a,silk,show*edge(abs(d)-w,1.9))
    top=866-.69*x
    chest=skin-V(E((z-top)/13))*C(46,60,46)
    a=mix(a,chest,edge(top-z)*front*S(-92,-65,x)*S(85,61,x))
    a=facing(a,x-l,S(716,739,z)*front*S(-9,6,t-x))
    a=facing(a,x-t,front)
    # back collar dips into a short V
    d=2.1*(v-.876)-.00158*abs(x)
    b=facing(a,d*255-26,1)
    a=mix(a,b,1-front)
    return a
def fabric(tag,n,s,x,X,y,z,nx,ny,nz,ao,u,v,noise,skin,sun):
    if n in ['calf','arm','grip','foot','palm']:
        return details(n,s,x,X,y,z,nx,ny,nz,ao,u,v,noise,skin,sun)
    if n in ['sole','base']:
        if n=='base':return mix([120,65,41],[200,128,68],.6+.26*sin(y*.38)+.1*sin(x*.5))
        straw=mix([139,76,43],[254,201,126],.34+.38*nz-.09*ny+.085*noise)
        straw+=V(12*cos(256*u*pi+sin(14*v))+6*sin(476*u*pi+sin(8*v)))
        straw+=V(22*E((v-.19)/.09)-50*E((v-.54)/.047)+18*E((v-.68)/.09)-24*E(v/.099))
        return straw
    light=.53+.33*nz-.155*ny-.109*nx-.72*ao
    if n=='obi':
        f=26*u+.06*sin(T*6*u)
        a=mix([159,71,19],[255,186,40],light+.18)
        t=((f+.5)%1-.5)
        d=abs(t)*.7-.24
        a+=V(33*E((v-.34)/.18)-68*E((v-.95)/.14)-27*E(v/.14))
        a+=V(10*sin(13*T*v+f*T)+8*sin(14*T*v-f*T))*C(.72,.73,.46)
        for j in [-1,1]:
            h=(v-.5)*j-d
            a-=V(E(h/.071))*C(47,45,23)
            a+=V(E((h-.102)/.092))*C(19,22,14)
        return a
    # Plum crepe and the shade under the hems
    m=.17*E((sun+.2)/.4)+.22*E((sun-.64)/.37)
    tone=.456+.38*sun+.065*m+.04*nz-.92*ao
    q=x+2.5*sin(.096*z+.025*y)+1.5*sin(y*.15)
    wrinkle=0
    if n=='blouse':
        # compression above the sash, folds radiate from armpits
        h=z-597-7*sin(x*.023+.007*y)
        wrinkle+=fold(h-.19*(186-X),11,X-115,65,.9)
        wrinkle+=fold(h-43-.34*(161-X),10,X-131,51,.94)
        wrinkle+=fold(h-61-.54*(137-X),9,X-102,48,.52)
        wrinkle+=fold(X-136+.19*(z-775),12,z-777,76,.77)
        wrinkle+=fold(X-122+.42*(z-754),9,z-738,48,.56)
        wrinkle+=fold(h+9,8,X-35,116,.84)
        wrinkle+=fold(h-10-.14*x,12,x-26,105,.86)*S(-50,110,y)
        tone-=.34*E((z-573)/12)
    if n=='sleeve':
        wrinkle=fold(X-223+.48*(z-779),9,z-785,74,.72)
        wrinkle+=fold(X-246+.41*(z-716),14,z-720,60,.58)
        wrinkle+=fold(v-.226-.22*sin(T*u),.032,v-.29,.12,.86)
        wrinkle-=.26*E(v/.055)
        tone+=.05*cos(6*T*u+3*v)
        tone-=.23*S(.885,.955,v)
    if n=='coat':
        h=z-534
        wrinkle=fold(X-128+.46*h,11,h+36,51,1)
        wrinkle+=fold(X-106+.8*h,9,h+30,36,.57)
        wrinkle+=fold(h+21+.23*x,13,x+14,66,.82)
        wrinkle+=fold(X-29+.09*h,12,h+20,34,.7)
        tone-=.33*E((v-.98)/.16)+.15*E((v-.04)/.046)
    if n=='pants':
        tone-=.128+.56*E(v/.23)+.23*E(X/60)
        wrinkle=fold(z-287-.46*X,12,X-78,72,.95)
        wrinkle+=fold(z-278-.19*(X-90),9,X-178,63,.76)
        wrinkle+=fold(z-317-.33*X,10,X-65,53,.81)
        tone-=.2*S(.72,.86,v)
    tone+=wrinkle*.355+.037*noise+.011*sin(2*z+q*.2)
    a=mix([44,14,48],[145,46,102],S(-.2,.59,tone))
    a=mix(a,[197,79,139],S(.54,1.14,tone))
    a+=V(4*noise+2.9*sin(.258*x+.08*y)*sin(.85*z))
    if n=='blouse':
        a=flower(a,x,y,z,light)
        a=lapel(a,x,y,z,v,skin,light,noise)
    if n=='sleeve':
        a=waves(a,u*6,(.80-v)*3.35,S(.82,.76,v)*.88)
        a=hem(a,(v-.832)*295,light,18)
    if n=='coat':
        a=waves(a,u*12,(v-.088)*1.89,S(.082,.14,v)*.92)
        a+=V(12*E((v-.117)/.032)-18*E((v-.062)/.039))
    if n=='pants':
        a=waves(a,u*6,(.655-v)*2.26,S(.65,.59,v)*.87)
        a=hem(a,(v-.667)*233,light,16)
    return a
def details(n,s,x,X,y,z,nx,ny,nz,ao,u,v,noise,skin,sun):
    a=skin.copy()
    if n=='calf':
        a-=V(E(v/.22))*C(22,34,30)
        a+=V(E((v-.68)/.31)*S(-.1,-1,ny))*C(18,16,4)
    if n=='arm':
        a-=V(E(v/.27))*C(27,44,33)
        a+=V(E((v-.67)/.31)*S(-.1,-1,ny))*C(14,14,3)
    if n=='grip':
        if s<0:a-=V(S(.68,.797,v)+S(.041,-.026,v))*C(41,61,38)
        else:a+=V(13*E((v-.729)/.053))
        a+=V(19*E((v-.083)/.05)+14*E((v-.633)/.051))
        # fingers curl across inside and around the bottom
        r=arctan2(X-330,z-438)
        c=S(-.12,-.7,np.cos(r))+S(-.36,-.83,sin(r))*.93
        show=sat(c)*S(42,23,abs(y+3))*S(458,437,z)
        for i in (-1,0,1):
            d=y+3-24*i+3*cos(r+.46*i)+2*sin(r*2)
            a-=V((.89*E(d/3.5)+.34*E(d/7))*show)*C(69,82,56)
            a+=V(E((d+6)/4)*show)*C(25,21,17)
        # curled thumb above index
        t=X-311
        d=z-(451-.08*t-.017*t*t)
        c=S(-7,-38,y)*E((t+6)/37)*S(343,325,X)
        a-=V((E(d/4)+.3*E(d/9))*c)*C(62,77,51)
        a+=V(E((d-9)/6)*c)*C(29,27,20)
        f=norm((X-286+.13*(z-439))/16,(z-438)/22)
        a-=V(E((f-1)/.24)*S(-33,-52,y)*S(465,439,z))*C(37,44,30)
        a+=V(E(f)*S(-27,-48,y))*C(18,20,13)
        a+=V(oval(X-290,z-433,8,7)*S(-31,-49,y))*C(15,14,13)
        a-=V(E((z-425-.32*(X-308))/4)*E((X-308)/27)*S(26,48,y))*C(39,48,32)
        if s>0:
            a-=V((E((z-432-(X-330)*.26)/4)+.35*E((z-445-(X-330)*.31)/5))*E((X-332)/27)*S(-37,-52,y))*C(48,64,45)
    if n=='foot':
        dx=X-121+.072*y
        for i in [-27,-3,20,39]:
            d=dx-i+.07*(y+126)
            c=S(-98,-136,y)
            a-=V((E(d/3.3)+.24*E(d/6))*c)*C(84,97,65)
            a+=V(E((d-6)/4)*c)*C(20,21,13)
            a+=V(E((d-7)/6)*E((z-54)/5)*c)*C(14,18,17)
        # lacquered braid and thong
        d=(y+119-abs(dx+22)*1.08+S(69,35,z)*-13)*.64
        d=np.where(dx<-22,(y+119-abs(dx+22)*2.1+S(67,34,z)*-15)*.43,d)
        d=mx(abs(d)-9, -y-144)
        d=mn(d,mx(abs(dx+22)-5,y+118))
        a-=V(E(mx(d,0)/8))*C(87,83,56)
        strap=mix([187,92,19],[255,210,65],.45+.4*sun)
        strap+=V(47*E((d+5)/3))
        a=mix(a,strap,edge(d,1.9))
    return a
