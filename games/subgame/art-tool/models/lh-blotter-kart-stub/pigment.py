"""Brushes in world space and the flattened surface. Colours are painter's sRGB."""
import numpy as np
from numpy import sin,cos,sqrt,abs,exp,hypot,maximum as big, minimum as small,pi
def sat(x):return np.clip(x,0,1)
def S(x):
    t=sat(x)
    return t*t*(3-2*t)
def g(x):return exp(-np.minimum(55,x*x))
def spot(x,y):return g(x)*g(y)
def I(d,w=.002):return S(.5-d/(2*w))
def ink(s):return np.frombuffer(bytes.fromhex(s),'u1').astype('f') if isinstance(s,str) else np.asarray(s,dtype='f')
def mix(a,b,t):return ink(a)+(ink(b)-ink(a))*np.expand_dims(sat(t),-1)
def mul(c,k):return ink(c)*np.expand_dims(k,-1)
def rect(x,y,h,k,r=0.):
    a=abs(x)-h+r;b=abs(y)-k+r
    return hypot(big(a,0),big(b,0))+small(big(a,b),0)-r
def seg(x,y,x0,y0,x1,y1):
    dx=x1-x0;dy=y1-y0
    t=sat(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy))
    return hypot(x-x0-t*dx,y-y0-t*dy)
def wing(x,y,wings=True):
    # measured in nib half-heights
    a=abs(x)
    d=big(big(.48*(y-1)+a,.33*(-y-1)+a-.15),abs(y)-1)
    d=big(d,.027+.006*(1-y)-a)
    d=big(d,.122-hypot(x,y-.043))
    if wings:
        for k in range(3):
            X=a-.553+.083*k
            Y=y-.256+.237*k
            ny=Y-.22*X-.13*X*X
            h=.865-.192*k
            band=big(big(-X-.21*ny,X-h),abs(ny)-.086)
            band=big(band,-ny+(X-h)*.72+.022)
            band=big(band,ny-X*.55-.022)
            d=small(d,band)
    return d
def badge(c,x,y,r,dark=False,wings=True):
    d=wing(x/r,y/r,wings)*r
    if dark:
        c=mix(c,'ffea89',I(d-.003,.003))
        c=mix(c,'77320f',I(d-.001))
        c=mix(c,mix('923712','b84b10',.5-y/r),I(d+.0025))
    else:
        c=mix(c,'5b151f',I(d-.006,.0035))
        c=mix(c,'ffa632',I(d-.002))
        c=mix(c,mix('ffbb47','fff2a3',.46+y/r),I(d+.001))
        c+=mul([27,35,47],g((d+.003)/.002))
    return c
def chrome(x,z,bright=1):
    # sky, reflected navy horizon, warm desktop bounce
    c=mix('5e5363','eee6dd',S((z+1.2)/.88))
    c=mix(c,'756b7a',S((z+.61)/.42))
    c=mix(c,'484559',S((z+.31)/.24))
    c=mix(c,'a9b2d0',S((z+.13)/.19))
    c=mix(c,'fff9e9',S((z-.02)/.56))
    c=mix(c,'bcc5df',S((z-.52)/.62))
    return (c+mul([41,36,33],g((x-.135)/.115)+g((x+.32)/.075))+mul([32,38,44],g((z-.5)/.13)))*bright
def woodgrain(a,h):
    k=a+.067*sin(4*a+3*h)+.018*sin(8*a+4*h)
    return .5*sin(k*163+2*h)+.27*sin(a*307+sin(h*13+a*8))+.7*sin(k*61+6*h)+.22*sin(a*490+h*29)+.65*sin(k*27+h*4)+.3*sin(a*19+h)
def face(c,x,z):
    # lower lash shadow and double-rimmed porcelain oval
    a=abs(x);X=a-.099;Y=z-1.12
    e=(hypot((X-.042*Y)/.052,Y/.077)-1)*.061
    c=mix(c,'fb6f33',.72*spot((a-.158)/.056,(z-1.029)/.046))
    c=mix(c,'ff8651',.33*I(hypot(a-.16,z-1.029)-.038,.007))
    for dx,dy,r in [(.143,1.03,.0055),(.164,1.043,.006),(.171,1.021,.005),(.154,1.012,.003)]:
        c=mix(c,'b34321',I(hypot(a-dx,z-dy)-r))
    c=mix(c,'ac4210',.68*g((e-.001)/.011))
    c=mix(c,'ffed7d',I(e-.006)*sat(-Y*24))
    c=mix(c,mix('b85816','61211b',Y*14+.5),I(e-.002))
    white=mix('f3cca5','fffdf1',S((Y+.077)*12))
    white=mix(white,'c18166',.65*g((e+.002)/.014)*sat(Y*15))
    c=mix(c,white,I(e+.003))
    # dark ink irises, warm rim, broad cool reflection and two hard glints
    B=X+.006;D=Y+.004
    iris=hypot(B/.042,D/.065)
    eye=mix('17101f','5b3226',sat(-D*18))
    eye=mix(eye,'080922',g(iris*1.53))
    eye+=mul([48,54,74],spot(B/.035,(D-.023)/.022))
    eye+=mul([56,39,37],spot(B/.023,(D+.049)/.011))
    eye=mix(eye,'1b1021',S((iris-.81)*5))
    c=mix(c,eye,I(iris-1,.036))
    c+=mul([19,26,37],spot((B*x/abs(x+.0000001)+.013)/.019,(D-.024)/.02))
    c=mix(c,'fffefa',I(hypot(x-np.sign(x)*.093+.012,D-.026)-.013))
    c=mix(c,'ffebcc',I(hypot(x-np.sign(x)*.093-.014,D+.019)-.005,.0017))
    # lifted soft brows
    t=sat((a-.083)/.073)
    y0=1.245-.03*t*t+.007*sin(pi*t)+.004*np.sign(x)
    dx=a-(.083+.073*t)
    br=hypot(dx,(z-y0)*.89)-(.013-.006*t+.002*sin(pi*t))
    c=mix(c,'9d320d',g((br+.001)/.009)*.52)
    c=mix(c,'311321',I(br))
    c=mix(c,'67402c',I(br+.004)*S((z-y0+.005)/.013))
    c+=mul([59,55,50],g((z-y0-.006)/.003)*g((t-.27)/.32)*I(br+.003))
    # curved laughing mouth
    h=z-1.009-.019*(x/.072)**2
    mouth=(hypot(x/.069,h/np.where(h<0,.047,.014))-1)*.04
    mouth=small(mouth,hypot(a-.062,z-1.026)-.009)
    c=mix(c,'fff281',I(mouth-.006,.004)*sat((1.025-z)*25))
    c=mix(c,'9c3c17',I(mouth-.002))
    c=mix(c,mix('64152a','270f21',S((h+.045)/.036)),I(mouth))
    tongue=(hypot((a-.016)/.034,(z-.964)/.026)-1)*.028
    c=mix(c,mix('fa5449','bd2438',S((z-.971)/.026)),I(tongue)*I(mouth+.004))
    c+=mul([49,76,46],spot((x+.016)/.016,(z-.983)/.006))
    c+=mul([18,23,15],spot(x/.022,(z-1.053)/.011))
    return c
def paint(name,x,y,z,nx,ny,nz,u,v,ao):
    a=abs(x)
    key=.82*nz-.47*nx-.31*ny
    gloss=lambda X,Y,Z,p:np.maximum(0,(nx*X+ny*Y+nz*Z)/hypot(hypot(X,Y),Z))**p
    noise=sin(147.33*u+77.3*v)*sin(v*1.3751-u*9.31)
    if name=='pencil':
        ang=np.arctan2(x,.25-y)
        sh=key*.37+.5+.21*cos(ang*2)+.085*sin(5*ang+.7)
        c=mix('d6680c','ffcc17',sh)
        c=mix(c,'ffde31',spot((x+.039)/.126,(z-1.132)/.251)*sat(-ny*3)*.88)
        c+=mul([9,9,6],g((z-1.17)/.14))
        c-=mul([5,31,5],sat((1.0-z)*2.8))
        c+=mul([22,64,57],g((abs(ang)-.744)/.035)*.9+g((abs(ang)-2.21)/.035)+.75*g((ang+.56)/.07)+.36*g((ang-2.69)/.04))
        c+=mul([14,23,21],g((abs(ang)-1.11)/.075))
        c+=mul([4,4,3],woodgrain(ang,z*.4))
        # blonde wood and graphite
        mark=1.255+.011*cos(6*ang)+.004*sin(11*ang)+.0012*cos(23*ang)
        c+=mul([16,42,61],g((z-mark+.004)/.005))
        t=(z-1.24)/.33
        lam=woodgrain(ang,t)
        w=mix('cd7841','ffda93',sat(.36+.72*key+.05*cos(6*ang)+.03*lam))
        w+=mul([25,23,26],g((ang+.57)/.27)+g((ang-2.49)/.24)*.8)
        w+=mul([6,9,10],lam)
        w+=mul([36,32,30],g((z-mark-.002)/.004))
        c=mix(c,w,I(mark-z))
        c=mix(c,'89482e',.65*g((z-1.575)/.004))
        lead=mix('1f1928','605c74',.39+.39*key+.21*cos(ang*6+.7))
        lead+=mul([126,124,148],g((ang+.7)/.17)+g((ang-2.23)/.18)+.22*g((ang-.37)/.14)+.24*g((ang+2.6)/.27))
        lead+=mul([10,10,12],lam+g((z-1.782)/.038))
        c=mix(c,lead,I(1.576-z))
        m=(y<.115)&(z>.942)&(z<1.291)
        c[m]=face(c[m],x[m],z[m]-.014)
        m=(y>.374)&(z<1.228)&(z>.955)
        c[m]=badge(c[m],x[m],z[m]-1.100,.091,True)
        c=mix(c,'8f381a',g((z-.679)/.008)*.8)
        rib=(z-.559)/.036
        metal=chrome(sin(ang)*.45,.48*sin(2*pi*rib)+.1)
        metal=mix(metal,'383447',.52*g((cos(2*pi*rib)+1)/.34))
        metal+=mul([41,42,43],g((ang+.57)/.095)+g((ang-2.26)/.12))
        c=mix(c,metal,I(z-.68))
        c=mix(c,'4a3542',I(z-.536))
    elif name=='arm':
        c=mix('be4c03','ffc20a',.49+key*.58)
        c+=mul([44,66,64],gloss(-.35,-.48,.75,10)+gloss(.23,.62,.88,12))
        c+=mul([49,47,53],g((u%194-158)/8)*g((v-845)/40))
        c=mix(c,'b54d05',g((v-877)/5)*.56)
        c=mix(c,mix('bc7661','fffae9',.65+key*.54),I(880-v,.65))
        c+=mul([32,41,43],g((v-887)/2.2))
        c=mix(c,'a85831',.5*g((v-900)/2.2))
    elif name in ('glove','thumb'):
        c=mix('bd7059','fff6e6',.65+key*.5)
        c+=mul([26,26,26],g((key-.66)/.28))
        if name=='glove':
            ang=((u-641)%194)/181*2*pi
            m=sat((-sin(ang)+.4)*1.4)
            w=v+3*cos(ang)
            for k in [695,722]:
                c=mix(c,'813926',m*.75*g((w-k)/2.6))
                c+=mul([19,26,28],m*g((w-k-6)/4))
    elif name=='wheel':
        c=mix('18152a','5b5565',.41+key*.52)
        c+=mul([80,72,63],gloss(.1,-.75,.82,17)+gloss(-.4,.7,.5,15))
        c+=mul([22,19,24],g((v-470)/1.1))
        c+=mul([69,64,61],g((v-483)/2.25)*(g((u-1004)/36)+g((u-725)/36)))
    elif name=='stem':
        c=chrome(x,nz,.83)
        c=mix(c,'2c2030',I(564-v,1.5))
    elif name=='bumper':
        c=chrome(x,nz)
        c+=mul([86,84,85],gloss(.44,.62,.6,16)+gloss(-.6,-.7,.5,21)+gloss(.45,-.68,.5,20)+gloss(-.56,.65,.53,22))
        c+=mul([39,32,33],g((x+.218+.036*nz)/.035)+g((x-.264+.036*nz)/.071))
        c-=mul([27,30,35],g((x+.128+.036*nz)/.049))
        c=mix(c,'251b28',.76*g((a-.417)/.006))
        c+=mul([56,48,43],g((a-.431)/.01))
    elif name=='curl':
        t=(u-733)/161
        h=np.interp(v,[505,512,528,545,561,569,595,621,628],[0,.25,.5,.75,1,1,.5,0,0])
        lam=woodgrain(t*2,h)
        c=mix('b35b24','ffdb9c',.58+.6*key+.1*sin(t*9))
        c+=mul([6,10,9],lam)
        d=small(h,1-h)-.092-.014*cos(t*32)
        c=mix(c,mix('d15b05','ffbe11',key*.54+.56),I(d,.019))
        c+=mul([28,56,64],g((d-.013)/.017))
        c+=mul([23,24,24],g((t-.79)/.2)+.45*g((h-.45)/.26))
        c+=mul([35,55,36],g((d+.05)/.035)*g((t-.76)/.19))
    else:
        c=kart(x,y,z,nx,ny,nz,u,v,key)
    c=mix(c,c*[.32,.16,.24],(.84 if name in ('thumb','glove') else 1.1)*ao**.85)
    return c+noise[:,None]*2
def lamp(c,x,z,r,red=False,socket=False):
    dx=x/r;dz=z/r
    h=hypot(dx,dz);p=hypot(dx,dz+.13)
    c=mix(c,'480f21',.8*I(p-1.035,.175))
    c=mix(c,'451323',I(h-1.03,.04))
    bevel=chrome(dx*.44,dz*.76-.37*dx+.2)
    c=mix(c,bevel,I(h-.965,.04))
    c=mix(c,'74302c' if not socket else '322139',I(h-.79,.035))
    c=mix(c,'ffbf45' if not red else 'ffaca3',I(h-.724,.034))
    # lens depth
    if socket:
        return mix(c,mix('21102a','643321',S(.5-.5*dz)),I(h-.66,.035))
    l=mix('8c0720' if red else 'da5903','ff2511' if red else 'ffce14',S((.69-h)/.225))
    l=mix(l,'ff7653' if red else 'fffed1',spot(dx/.4,(dz-.11)/.44))
    l+=mul([46,64,53],g((h-.55)/.07)*sat(-dz*3))
    l+=mul([26,33,22],spot((dx-.16)/.32,(dz+.34)/.17))
    l=mix(l,'fffce6',I(hypot(dx+.195,dz-.295)-.125,.052))
    l+=mul([78,78,75],spot((dx+.175)/.18,(dz-.26)/.14))
    c=mix(c,l,I(h-.666,.03))
    c+=mul([86,75,68],spot((dx+.488)/.14,(dz-.69)/.104))
    c+=mul([97,87,71],spot((dx-.116)/.16,(dz-.904)/.076))
    return c
def blade(c,x,y,z):
    h=(y+.497)*1.136
    d=rect(x,h,.354,.234,.032)
    c=mix(c,'ffac5b',.74*g((d-.019)/.005))
    c=mix(c,'8c1119',I(d-.016,.004))
    c=mix(c,'3e2030',I(rect(x,h+.009,.355,.234,.034),.006))
    c=mix(c,mix('5d4950','9c8790',.5+sin(19*x)),I(d-.004))
    metal=mix('9da6c4','fffcf7',.25+.43*cos(h*15+3.3)+.13*sin(x*13+2*h)+.11*sin(16*h-x*6))
    metal+=mul([10,11,13],sin(h*504+sin(x*7))*.48+g((h-.183)/.017))
    metal+=mul([26,24,22],g((x+.20+h*.50)/.081)+.7*g((x+.092+h*.5)/.022)+g((x-.27+h*.67)/.048))
    metal=mix(metal,mix('7b7790','e7e9f8',.4+.5*sin(22*x)),I(.195-h,.003))
    metal+=mul([76,67,66],g((h-.193)/.006))
    metal+=mul([71,66,58],g((d+.008)/.006))
    c=mix(c,metal,I(d))
    c=mix(c,'fffcf4',.82*g((d+.003)/.0038))
    X=x;Y=h-.025
    r=hypot(X,Y)
    c=mix(c,'463644',.72*I(hypot(X,Y+.013)-.085,.014))
    c=mix(c,'20192a',I(r-.085))
    disk=mix('252133','888497',.35+.47*cos(42*Y-21*X+.4))
    disk+=mul([118,108,99],g((r-.071)/.005)*sat(.6+Y*14-X*8))
    disk+=mul([62,60,69],spot((X+.046)/.018,(Y-.044)/.014))
    groove=Y+X*.55
    disk=mix(disk,'e9dbe0',I(abs(groove+.003)-.012))
    disk=mix(disk,'1a1423',I(abs(groove)-.011))
    return mix(c,disk,I(r-.075))
def kart(x,y,z,nx,ny,nz,u,v,key):
    a=abs(x)
    # lacquer, soft light gradients and hand lined edge highlights
    c=mix('911328','ff3b32',.44+key*.46+.17*sin(y*4+1)+.09*cos(x*6))
    c=mix(c,'ff6248',.26*g((z-.665)/.182))
    c-=mul([34,13,3],g((z-.361)/.085))
    c+=mul([35,38,39],g((nz-.38)/.28)*S((z-.36)/.14))
    c+=mul([46,45,40],g((nz-.71)/.14)*S((a-.29)/.136))
    c+=mul([51,33,16],g((z-.376)/.012))
    # soft window shapes on the enamel
    c+=mul([44,33,30],g((nz-.49)/.21)*S((z-.39)/.18)+g((a-.435)/.016)*S((nz-.09)/.6))
    c+=mul([52,43,36],g((z-.765)/.027)*g((y-.703)/.018))
    c+=mul([37,24,17],g((z-.39)/.024)*g((y+.4)/.25))
    edge=np.interp(y,[-.756,-.715,-.673,-.373,-.295,-.266,-.225,-.16,-.091,-.022,.088,.329,.403,.446,.502,.541,.598,.66,.699,.718,.722],[.522,.566,.591,.754,.795,.794,.771,.687,.59,.558,.558,.568,.585,.63,.76,.794,.808,.80,.779,.747,.717])
    onside=S((a-.37)/.06)
    c-=mul([26,10,11],g((edge-z-.109)/.077)*onside)
    c+=mul([65,57,46],g((edge-z-.029)/.012)*onside)
    c+=mul([78,71,72],g((edge-z-.024)/.009)*onside*(g((y-.6)/.12)+g((y+.36)/.115)))
    c+=mul([29,22,15],g((z-.732)/.092)*g((y-.723)/.015))
    c+=mul([20,16,17],S((z-.382)/.27)*g((y+.69)/.08)*g((a-.44)/.025))
    # deep satin runner under the tub
    run=mix('221d2b','554f65',.52+.49*nz-.15*nx+.18*sin(y*4))
    run+=mul([48,48,50],g((z-.319)/.021))
    run-=mul([16,15,16],g((z-.345)/.01)+g((z-.264)/.017))
    run+=mul([25,18,19],g((z-.282)/.007))
    c=mix(c,run,I(z-.358))
    # chamfer sparkle
    c+=mul([94,90,79],(g((nz-.63)/.074)*g((a-.417)/.039)+.64*g((nz-.76)/.12)*g((y-.685)/.037))*S((z-.42)/.07))
    c+=mul([51,27,30],g((a-.386)/.008)*S((nz-.33)/.4)*S((z-.451)/.12))
    # swept pinstripes and inset insignia on both sides
    m=(a>.407)&(z>.361)
    p=y[m];q=z[m]
    t=sat((p+.644)/1.26)
    curve=.454-.079*(1-t)**10+.227*t**11+.026*sin(6*t-.4)*(1-t)
    b=S((p+.64)/.35)*S((.628-p)/.26)
    bulge=.0005+.037*b
    d=big(abs(p+.012)-.628,big(abs(q-curve)-bulge,.006*b-abs(q-curve)))
    side=mix(c[m],'7c141b',I(d-.005,.0021)*(.34+.66*S(b*3)))
    side=mix(side,mix('ffae34','ffe9a1',.53+(.5*sin(p*14)+.3)+8*(q-curve)),I(d))
    side+=mul([17,18,16],g((d+.004)/.002))
    X=p-.142;Z=q-.467
    r=hypot(X,Z)
    side=mix(side,'761728',I(r-.099))
    side=mix(side,mix('ffab32','fffbaa',.55+Z*6),I(r-.092))
    side=mix(side,mix('83112a','c52726',.5+6*Z),I(r-.081))
    side=badge(side,X,Z,.067,False,False)
    c[m]=side
    # rear service panel, warm lamps and shaving outlet, chrome serving as rim
    m=(y>.661)&(z>.352)&(a<.433)
    p=x[m];q=z[m]
    d=rect(p,q-.483,.402,.179,.072)
    back=c[m]
    back=mix(back,'71112a',I(d-.004)*.74)
    back=mix(back,mix('f28b35','ffdd83',.43+q-.29+cos(11*p)*.34),I(d))
    back=mix(back,mix('971428','ce282b',S(.45+(q-.507)*3+.12*sin(p*11))),I(d+.012))
    back-=mul([28,16,12],g((d+.019)/.009))
    back=badge(back,p,q-.505,.086)
    back=lamp(back,abs(p)-.297,q-.508,.063,True)
    back=lamp(back,abs(p)-.297,q-.404,.042)
    back=lamp(back,p-.295,q-.655,.076,False,True)
    c[m]=mix(c[m],back,S((y[m]-.661)/.032)*S((.433-abs(p))/.014))
    m=(y<-.657)&(z>.353)
    p=x[m];q=z[m]
    f=c[m]
    f=mix(f,'ffcf65',I(abs(q-.391)-.005)*I(abs(p)-.344))
    f+=mul([59,57,41],g((q-.52)/.014))
    f=lamp(f,abs(p)-.321,q-.456,.081)
    c[m]=f
    m=(y<-.23)&(a<.392)&(z>.534)
    c[m]=blade(c[m],x[m],y[m],z[m])
    # seat cushion and rear deck
    m=(y>-.073)&(y<.563)&(a<.378)&(z>.46)
    d=rect(x[m],y[m]-.213,.328,.26,.132)
    seat=mix(c[m],'461a2a',I(d))
    seat=mix(seat,'7b2b2a',I(d+.015))
    seat+=mul([42,33,19],g((d+.023)/.006))
    c[m]=seat
    c+=mul([54,38,30],g((y-.551)/.016)*S((nz-.24)/.5))
    return c
