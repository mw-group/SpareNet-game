"""Colour layers. All materials, glazes, light and dark accents end up in one sRGB image."""
import numpy as np
from numpy import sin,cos,sqrt,pi,exp,maximum as mx,minimum as mn
def sat(a):return np.clip(a,0,1)
def ramp(a,b,t):
    v=sat((t-a)/(b-a));return v*v*(3-2*v)
def blend(a,b,t):
    t=np.asarray(t)[...,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def add(a,b,t):return a+np.asarray(b)*np.asarray(t)[...,None]
def glow(x,y,rx,ry):
    return exp(-((x/rx)**2+(y/ry)**2))
def three(d,a,b,c):
    return blend(blend(a,b,ramp(-.83,.26,d)),c,ramp(.16,1,d))
def disk(x,y,r):return np.hypot(x,y)-r
def stroke(x,y,a,b,c,d,r,rr=None):
    u=sat(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2))
    return np.hypot(x-a-u*(c-a),y-b-u*(d-b))-r-(0 if rr is None else (rr-r)*u)
def box(x,y,w,h,r):
    a=abs(x)-w+r;b=abs(y)-h+r
    return np.hypot(mx(0,a),mx(0,b))+mn(0,mx(a,b))-r
def turn(x,y,a):return x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
def ink(col,color,d,w=.005,t=1):return blend(col,color,ramp(w,-w,d)*t)
def band(col,color,d,r,w=.005,t=1):return ink(col,color,abs(d)-r,w,t)
def wash(col,t,c=(57,16,27)):return blend(col,c,sat(t))
def noise(x,y):
    # Smooth value noise, with a repeatable pigment grain at every scale
    i=np.floor(x);j=np.floor(y);a=ramp(0,1,x-i);b=ramp(0,1,y-j)
    def hash(i,j):
        f=sin(i*427.21+j*73.03+72.321)*45783.291
        return f-np.floor(f)-.5
    return (hash(i,j)*(1-a)+hash(i+1,j)*a)*(1-b)+(hash(i,j+1)*(1-a)+hash(i+1,j+1)*a)*b

def stamp(col,x,y,r,wing=False):
    # two concentric rolled edges and a pressed envelope in sealing wax
    X=x/r;Y=y/r;d=np.hypot(X,Y)+.022*sin(9*X+Y*4)*cos(6*Y)
    col=wash(col,ramp(1.33,.95,np.hypot(X-.027,Y+.08))*.75)
    l=sat(.5+.6*(Y-X))
    col=ink(col,blend([126,26,21],[235,78,40],l),d-1,.035)
    col=band(col,[95,25,22],d-.8,.064,.025)
    col=band(col,[255,148,84],d-.932,.032,.035,.8*l)
    col=band(col,[255,133,66],d-.72,.038,.025,(1-l)*.7)
    col=ink(col,blend([187,44,22],[255,99,51],l),d-.699,.02)
    if wing:
        q=box(X,Y,.504,.34,.049)
        col=ink(col,[92,31,17],q-.061,.03)
        col=ink(col,blend([217,108,29],[255,213,100],l),q,.026)
        col=band(col,[255,235,154],q+.055,.027,.02)
        col=ink(col,[112,44,22],stroke(abs(X),Y,0,-.086,.47,.26,.055),.023)
        col=ink(col,[132,57,21],stroke(abs(X),Y,.143,.001,.447,-.285,.034),.02)
    else:
        d=mn(abs(Y+.137-.67*abs(X))-.047,abs(Y-.34)-.038)
        col=ink(col,[105,20,18],mx(d,box(X,Y,.49,.341,.02)),.037)
    col=add(col,[49,52,45],glow(X+.421,Y-.735,.181,.084))
    return col

def emblem(col,x,y):
    h=abs(x)
    for j in [2,1,0]:
        X=h-.09;Y=y+j*.069
        t=sat(X/(.422-j*.039))
        line=Y-.064-.111*t**2
        bound=mx(.082-X,X-.412+j*.04)
        feather=mx(abs(line)-(.075-.065*t**3),bound)
        feather=mn(feather,disk(X-.411+j*.04,line,.013))
        col=wash(col,ramp(.069,-.014,feather)*.96)
        col=ink(col,[116,53,24],feather-.014)
        col=ink(col,three(.61+line*7-t*.24,[118,50,25],[230,137,43],[255,225,127]),feather)
        col=band(col,[255,231,144],feather+.014,.006,.004,ramp(-.035,.04,line))
        col=add(col,[23,33,16],glow(line+.036,X-.14,.011,.18))
    col=stamp(col,x,y,.191,True)
    return col

def horn(col,X,Y,grit):
    h=np.hypot(X,Y)
    d=abs(h-.206)-.039
    # coiled post horn with a flared bell and mouthpiece
    d=mn(d,mx(abs(h-.291)-.039,mx(Y-.017,X-.148)))
    d=mn(d,stroke(X,Y,.087,-.276,.292,-.113,.041,.029))
    d=mn(d,stroke(X,Y,.282,-.12,.39,.115,.032,.089))
    d=mn(d,stroke(X,Y,.292,.167,.502,.082,.023))
    d=mn(d,stroke(X,Y,-.281,-.082,-.335,.085,.029,.038))
    d=mn(d,stroke(X,Y,-.395,.071,-.296,.107,.024))
    d=mn(d,stroke(X,Y,-.078,-.289,-.127,-.37,.017,.026))
    d=mn(d,stroke(X,Y,-.042,-.289,-.018,-.367,.018,.024))
    col=ink(col,[95,50,24],d-.013,.009,.59)
    col=ink(col,blend([199,125,59],[255,230,159],sat(.6+Y+grit*.29)),d+.003*grit,.004,ramp(-.84,-.37,grit))
    col=band(col,[255,239,182],d+.009,.004,.004,.62)
    return col

def studs(col,dX,dY,r,wear):
    x=dX/r;y=dY/r;d=np.hypot(x,y)
    col=wash(col,ramp(1.86,.88,d-.19*wear)*.89,[102,47,19])
    col=ink(col,[63,33,21],d-1.23,.13)
    col=ink(col,three(y-x,[113,52,22],[190,106,43],[255,209,113]),d-.96,.103)
    col=add(col,[68,73,65],glow(x+.261,y-.461,.37,.24))
    return col

def iron(k,u,v,x,y,z,A,B,C,ao,grain,grit,L):
    # Bottle glass green, iron oxide showing at the edge of the enamel
    h=abs(x)
    d=.62*C-.261*A-.26*B+.155*sin(z*6+y*3+x*2)+.057*grain
    col=three(d,[14,47,45],[37,95,66],[100,148,85])
    rust=three(grit,[90,40,21],[162,80,32],[229,132,52])
    brass=three(L+grit*.3,[106,52,23],[224,148,53],[255,231,137])
    if k in ('lining','inside','inback','throat'):
        warmth=ramp(1.65,.47,z)
        t=(.56+.44*ramp(.68,-.471,y)) if k!='lining' else .8
        col=blend([24,22,35],[116,57,39],sat(warmth*t*.56+.14*L+.1*grain))
        if k=='inside':
            col=band(col,[163,86,41],y+.365,.014,.008,.57)
            col=band(col,[26,16,25],y+.39,.017,.013)
            col=add(col,[62,61,21],glow(y+.425,z-1.13,.113,.689))
        elif k=='lining':
            col=blend(col,[39,67,50],.52)
            d=box(x,z-1.18,.434,.134,.049)
            col=band(col,brass,d,.023,.007,.74)
            col=band(col,[33,22,22],d-.042,.013)
            col=band(col,[133,126,69],mx(h-.547,abs(z-.885)-.36),.012,.008,.6)
        elif k=='throat':col=blend(col,[17,14,17],.72)
    elif k=='iron':
        # Follow the rolled front rail as it leans forward over the claws.
        yphys=y
        y=mn(y+.02,1.29)
        lip=1.73*(.962-v)-.379
        y=blend(y[:,None],lip[:,None],ramp(.601,.939,v))[:,0]
        X=yphys-.118;Y=z-1.225
        col=add(col,[21,19,10],glow(X,Y,.644,.349))
        # Shallow dents: shadowed upper face, lifted lower rim
        for a,b,r in [(-.373,.31,.103),(.361,-.211,.107),(.124,.497,.143),(-.317,-.187,.054)]:
            p,q=turn(X-a,Y-b,.63)
            col=add(col,[48,52,27],(glow(p,q+.022,r,.037)-glow(p,q-.021,r,.058))*.68)
        col=horn(col,X*np.sign(-x),Y,grit)
        col=wash(col,.54*glow(yphys-.76,z-.887,.165,.136)+.462*glow(yphys-.625,z-.88,.129,.108))
        edge=mn(lip+.375,.987-yphys)
        rail=z-.801-.129*ramp(.529,.966,v)
        cut=mn(edge,rail)
        col=wash(col,ramp(.063,-.008,cut)*.58,[42,29,19])
        col=ink(col,three(d-.29,[20,39,37],[43,88,63],[108,142,68]),cut)
        col=band(col,[13,39,35],cut,.012,.008)
        col=band(col,[126,165,102],cut+.022,.009,.007,.76)
        col=band(col,brass,edge-.047,.012,.006)
        col=band(col,brass,rail+.034,.009,.005,.72)
        col=band(col,[24,40,30],rail+.156,.011,.007)
        col=band(col,brass,rail+.137,.009,.005,.78)
        col=band(col,[160,183,104],lip+.433,.014,.007,.64)
        chip=mn(mn(abs(cut),abs(rail)),mn(abs(rail+.132),abs(edge-.043)))
        oxide=grit+.71*grain+.21*sin(22*z+9*yphys)
        flake=sat(ramp(.155,.69,oxide-.64*chip/.112)+.86*ramp(.828,1.084,oxide))
        col=add(col,[52,47,11],ramp(.27,.71,oxide-mx(chip-.017,0)*6)*.64)
        col=blend(col,rust,flake)
        for xx,zz in [(edge+.056,rail+.074),(edge+.051,z-1.266),(edge+.047,z-1.642),(yphys-.098,rail+.069)]:
            col=studs(col,xx,zz,.04,grit)
    elif k=='rim':
        col=three(cos(v*5-1.65)*.9,[22,37,35],[41,95,66],[98,146,86])
        col=band(col,brass,v-.457,.047,.027)
        col=band(col,[202,169,84],v-.693,.022,.015,.75)
        col=band(col,[31,31,27],v-.814,.073,.048)
        col=blend(col,rust,ramp(.55,.915,grit)*.8)
    elif k=='back':
        D=mn(.589-h,mn(z-.794,.549-np.hypot(x,mx(0,z-1.232)*1.102)))
        col=three(.29+.4*L+.15*grain,[12,39,32],[36,84,58],[101,151,80])
        col=add(col,[25,28,12],glow(x,z-1.239,.514,.416))
        col=wash(col,ramp(.07,-.028,D)*.58,[32,29,22])
        col=band(col,[13,37,35],D,.023,.014)
        col=band(col,[108,140,81],D+.056,.014,.012)
        col=band(col,brass,D+.084,.012,.006)
        col=band(col,[102,131,68],z-.656,.016,.007)
        col=blend(col,rust,ramp(.294,.619,grit-abs(D+.016)*5))
        col=studs(col,h-.556,z-.717,.046,grit)
        col=studs(col,h-.603,z-1.126,.042,grit)
        col=emblem(col,x,z-1.231)
        col=wash(col,glow(x+.47,z-.836,.118,.088)*.68)
    elif k=='door':
        # recessed face rail, pin line, slot escutcheon and hinges
        edge=mn(.642-h,mn(z-.414,.616-np.hypot(x,mx(0,z-1.167))))
        col=three(.21+.29*L+grain*.16,[23,57,41],[44,94,60],[90,144,72])
        col=add(col,[3,17,9],glow(x,z-1.18,.594,.542))
        col=wash(col,.47*ramp(.097,.0,edge),[21,32,25])
        col=band(col,[84,132,77],edge-.026,.018)
        col=band(col,[26,46,34],edge-.073,.011)
        col=band(col,brass,edge-.051,.009)
        col=blend(col,rust,ramp(.28,.67,grit-mx(edge,0)*4))
        for X,Z in [(h-.535,z-.519),(h-.547,z-1.253),(h-.296,z-1.62)]:col=studs(col,X,Z,.034,grit)
        slot=box(x,z-1.186,.419,.119,.063)
        col=wash(col,ramp(.05,-.008,slot)*.94)
        col=ink(col,[98,53,17],slot-.01)
        col=ink(col,brass,slot+.003)
        col=band(col,[255,222,116],slot+.023,.009)
        col=band(col,[94,45,17],slot+.069,.012)
        col=band(col,[234,173,76],slot+.083,.011)
        # paper docket with a bent corner and handwritten marks
        X,Y=turn(x-.361,z-.872,-.074)
        d=mx(box(X,Y,.189,.111,.016),X-Y-.253)
        col=wash(col,.84*ramp(.055,.0,d))
        col=ink(col,[130,71,30],d-.014)
        col=ink(col,three(Y*6+.276+grit*.204,[162,88,38],[235,181,111],[255,241,183]),d)
        col=band(col,[157,98,49],d+.022,.004,.003,.6)
        for Y0 in (.011,-.043):
            line=Y-Y0-.005*sin(X*47)
            col=ink(col,[130,72,29],mx(abs(line)-.004,abs(X)-.141))
        col=ink(col,[94,58,36],mx(abs(Y-.03-.009*sin(121*X)-.006*cos(X*59))-.008,abs(X+.036)-.084))
        col=studs(col,abs(X)-.147,Y-.066,.016,grit)
        lock=np.hypot(x,z-.776)
        col=band(col,[76,33,16],lock-.082,.042)
        col=band(col,brass,lock-.082,.026)
        col=band(col,[255,215,121],lock-.087,.008)
        col=wash(col,glow(x,z-.607,.15,.164)*.97)
    elif k.startswith('sill') or k=='return':col=blend(col,[21,38,33],.34)
    return col

def details(k,u,v,x,y,z,A,B,C,ao,grain,grit,L):
    if k=='lock':
        X,Y=turn(x,z-.644,-.061)
        col=three(L+.224*grain,[117,53,24],[212,122,32],[255,219,101])
        q=box(X,Y,.109,.106,.031)
        col=band(col,[131,60,21],q,.006)
        col=band(col,[255,218,109],q+.012,.006)
        d=mn(disk(X,Y-.031,.038),mx(abs(X)-.023+.13*Y,abs(Y+.026)-.043))
        col=ink(col,[255,210,100],d-.011)
        col=ink(col,[92,43,20],d-.006)
        col=ink(col,[51,26,20],d)
    elif k=='letter':
        X,Y=turn(x+.285,z-1.465,.284)
        q=box(X,Y,.206,.127,.008)
        col=three(L+.32*grain,[176,99,32],[246,190,111],[255,245,199])
        col=band(col,[182,85,32],abs(X)+0*Y-.164,.004,.004,.13)
        col=ink(col,[171,87,31],stroke(abs(X),Y,.181,-.114,.034,-.012,.005),.005)
        d=Y+.022-.67*abs(X)
        col=wash(col,ramp(.036,.0,abs(d))*.44,[116,50,22])
        col=ink(col,[255,235,178],-d,.004,.84)
        col=band(col,[179,103,46],q+.008,.006)
        col=stamp(col,X,Y+.016,.068)
    elif k.startswith('lime'):
        col=three(L+.2*grain,[106,51,31],[232,165,94],[255,236,183])
        col=wash(col,ramp(.31,.98,cos(12*pi*u+v))*ramp(.73,.47,v)*.55)
        col=add(col,[20,26,24],ramp(.48,1,sin(12*pi*u+v))*ramp(.72,.51,v))
        col=band(col,[255,234,181],v-.68,.065,.046,.91)
        col=blend(col,[146,74,33],ramp(.722,.82,v))
        col=blend(col,[69,34,25],ramp(.803,.89,v))
    elif k.startswith(('leaf','kelp')):
        col=three(L+.19*grain,[45,49,20],[119,131,20],[213,195,44])
        veins=sin(4*pi*u+sin(v*13+u*3)*.54)
        col=add(col,[33,26,1],veins*.71)
        col=band(col,[245,213,62],veins,.154,.14,.49)
        col=wash(col,ramp(.37,.061,v)*.74,[49,42,18])
        col=add(col,[45,24,10],ramp(.6,.98,v))
    elif k.startswith(('brow','vine','thornvine')):
        b=k.startswith('brow')
        col=three(L+.16*grain,[40,15,37],[105,28,57],[185,64,70])
        curl=2*pi*u+.74*sin(v*6.18)
        col=add(col,[18,9,5],sin(5*curl+sin(v*9))*sin(pi*v))
        col=add(col,[44,24,12],ramp(.83,1,cos(4*curl+v*4))*sat(L+.16)*sin(pi*v))
        col=wash(col,ramp(.38,.02,v)*(.23 if b else .66))
        col=add(col,[26,11,8],sat(.48+L)*ramp(-.35,.9,sin(curl*3+2*v)))
        if b:col=blend(col,[51,16,37],.26)
    else:col=three(L,[145,68,18],[246,151,26],[255,239,107])
    return col

def shell(k,u,v,x,y,z,A,B,C,ao,grain,grit,L):
    h=abs(x);s=np.sign(x)
    D=L+.103*grain+.14*C-.04
    col=three(D,[113,27,43],[237,67,37],[255,150,64])
    back=three(L,[74,21,40],[159,31,44],[226,81,44])
    shin=-.37*A-.579*B+.728*C
    if k in ('face','muzzle'):
        # bright face with a round, warm, pale muzzle and three belly plates
        front=ramp(-.82,-1.145,y)
        cap=ramp(-.856,-.061,y)*ramp(.52,1.03,z)
        line=.669+.144*exp(-(x/.26)**2)-.097*ramp(-1.03,-.56,y)
        light=three(L,[157,67,39],[249,165,88],[255,215,141])
        col=blend(col,light,ramp(.041,-.027,z-line))
        col=add(col,[8,17,15],front*glow(x,z-.634,.277,.2))
        q=z-.397+.29*x*x-.072*(y+.87)
        for i in [0,.123]:
            col=wash(col,(.39*exp(-((q+i)/.016)**2)+.21*exp(-((q+i+.025)/.032)**2))*ramp(.42,.233,h))
            col=add(col,[23,31,14],exp(-((q+i-.024)/.023)**2)*ramp(.427,.262,h))
        col=band(col,[172,61,28],z-.29+.51*abs(y-.44)+.15*h,.019,.025,.42*ramp(.1,.35,y))
        col=wash(col,cap*.81+.1*ramp(.4,.12,z))
        col=blend(col,[249,71,43],glow(h-.254,z-.744,.127,.088)*front*.78)
        col=blend(col,[210,60,24],glow(x,z-.838,.068,.052)*.41*front)
        for px,pz,r in [(.057,.843,.009),(.091,.814,.008),(.024,.813,.006),(.135,.832,.009),(.286,.724,.021),(.224,.755,.017),(.263,.78,.012),(.191,.732,.013)]:
            q=disk(h-px,z-pz,r)
            col=ink(col,[178,47,22] if px<.17 else [255,202,103],q,.004,front*.85)
        pout=z-.653+.049*(x/.116)**2
        col=wash(col,glow(x,pout-.007,.103,.021)*front*.6)
        col=add(col,[16,39,34],glow(x,pout+.025,.101,.021)*front)
        col=blend(col,[100,35,24],ramp(.018,.006,abs(pout))*front*ramp(.135,.078,h))
        col=wash(col,glow(h-.105,z-.601,.016,.026)*front*.42)
    elif k.startswith('eye'):
        X=(x-s*.196)/.151;Y=(z-1.129)/.17
        d=np.hypot(X,Y)
        e=three(Y,[255,185,88],[255,249,190],[209,105,51])
        face=ramp(-.98,-1.047,y)
        col=wash(col,ramp(1.14,.96,d)*face*.77)
        col=blend(col,[74,22,23],ramp(1.027,.97,d)*face)
        col=blend(col,e,ramp(.947,.876,d)*face)
        X+=s*.121;Y-=.005
        iris=np.hypot(X,Y)
        honey=three(-Y*1.41,[65,24,22],[183,75,10],[255,211,36])
        honey=add(honey,[32,36,13],sin(26*np.arctan2(Y,X))*.42*ramp(.22,-.57,Y))
        col=blend(col,[85,30,20],ramp(.723,.666,iris)*face)
        col=blend(col,honey,ramp(.669,.631,iris)*face)
        col=blend(col,[41,17,26],ramp(.464,.417,np.hypot(X,Y-.078))*face)
        col=add(col,[42,18,1],glow(X,Y+.511,.27,.085)*face)
        col=blend(col,[255,255,238],ramp(.202,.137,np.hypot(X+.248,Y-.269))*face)
        col=blend(col,[255,244,182],ramp(.11,.061,np.hypot(X-.272,Y+.229))*face)
    elif k.startswith('feel'):
        col=add(col,[21,31,22],sat(C)*.97)
        col=wash(col,ramp(.264,.01,v)*.51)
    else:
        if k.startswith(('hook','thumb')):
            t=ramp(.08,.722,v)
            col=blend(col,back,t)
            col=wash(col,ramp(.831,1,v)*.33)
            col=add(col,[28,16,15],exp(-((u-.522)/.16)**2)*sin(pi*v))
            col=wash(col,ramp(.18,.34,v)*ramp(.39,.688,-B)*ramp(.65,.27,C)*.17)
            for px,py,rx,ry in [(.366,.323,.034,.048),(.418,.445,.019,.027),(.514,.288,.051,.063),(.605,.346,.022,.032),(.651,.159,.021,.048),(.278,.137,.028,.036),(.804,.276,.02,.025)]:
                q=np.hypot((u-px)/rx,(v-py)/ry)+.34*grit
                col=blend(col,[255,188,95],ramp(1.14,.69,q)*.77*ramp(.02,.49,C-.5*B))
            if k.startswith('thumb'):
                col=wash(col,ramp(.52,.86,v)*.26)
        if k.startswith('leg'):
            col=blend(col,back,ramp(.59,.728,v))
            col=wash(col,ramp(.78,1,v)*.47)
            col=wash(col,ramp(.23,.012,v)*.47)
        if k.startswith(('arm','leg')):
            for a in ([.308,.632] if k.startswith('leg') else [.213,.83]):
                q=v-a+.018*cos(2*pi*u)
                col=wash(col,.6*exp(-((q-.014)/.049)**2)+.351*exp(-(q/.009)**2))
                col=add(col,[45,43,22],exp(-((q+.02)/.012)**2))
        if k.startswith(('leg','claw')):
            spots=[(.358,.398,.041,.038),(.299,.439,.023,.022),(.402,.516,.031,.025),(.491,.386,.035,.034),(.621,.411,.02,.019),(.563,.484,.028,.029),(.043,.435,.019,.018)]
            if k.startswith('claw'):
                spots=[(.287,.388,.019,.061),(.333,.536,.027,.114),(.39,.37,.013,.047),(.456,.591,.023,.067),(.408,.786,.041,.121),(.346,.798,.015,.041),(.512,.741,.014,.048),(.558,.857,.021,.091),(.647,.484,.02,.061),(.704,.617,.012,.041),(.197,.546,.018,.065),(.415,.192,.013,.048)]
                col=wash(col,ramp(.226,.01,v)*.42)
            for ox,oy,rx,ry in spots:
                q=np.hypot((u-ox)/rx,(v-oy)/ry)+.35*grit
                col=blend(col,[255,200,101],ramp(1.2,.72,q)*.71)
        col=add(col,[29,41,24],ramp(.802,1,shin+.026*grain)**3)
    return col

def paint(k,u,v,x,y,z,A,B,C,ao):
    L=-.406*A-.497*B+.762*C
    a=(x+.72*y)*13;b=(z+.49*x-.23*y)*17
    twist=noise(a*.38,b*.54)
    grain=noise(a*.42,b*1.62+twist*4)+.6*noise(a*2,b*3+twist*3)
    grit=noise(a*3.8,b*4.37)+.8*noise(a*6,b*9)+.6*noise(a*10,b*11)
    animal=k in ('face','muzzle') or k.startswith(('arm','leg','eye','feel','claw','hook','thumb'))
    if animal:fn=shell
    elif k in ('lock','letter') or k.startswith(('vine','thorn','leaf','brow','kelp','lime')):fn=details
    else:fn=iron
    col=fn(k,u,v,x,y,z,A,B,C,ao,grain,grit,L)
    # glaze, bounced light, pigment
    if k.startswith('eye'):
        ao*=.44
    elif k.startswith('vine') or k.startswith('thornvine'):
        ao*=.65
    if animal and not k.startswith('eye'):
        col=add(col,[14,4,2],ramp(-.317,-.96,C))
    col=add(col,[10,10,7],.731*grain+.72*grit)
    col=col*(1-np.minimum(.837,ao[:,None]*[.764,.994,.898]))+ao[:,None]*[10,6,12]
    return np.clip(col,0,255)
