"""Hand laid out shared paint. UV rectangles are in pixels, bottom up.
All sheets have 6 pixels of clamped extension on every edge."""
import numpy as np
import math, bpy
from pathlib import Path
from math import pi
from numpy import sin, cos, exp, sqrt, absolute as ab, minimum as mn, maximum as mx
tiles={}
def row(y,h,*cells,x=0):
    for k,w in cells:
        assert x+w<=1024 and y+h<=1024
        tiles[k]=(x,y,w,h)
        x+=w
row(0,160,('sign',388),('back',306),('checks',330))
row(160,144,('race',450),('grille',250),('fr',108),('fy',108),('fb',108))
row(304,180,('blue',304),('red',304),('blid',132),('rlid',132),('goldcap',152))
row(484,204,('gold',284),('paper',212),('stone',244))
row(484,142,('bweight',142),('yweight',142),x=740)
row(626,62,('wing',156),('lens',128),x=740)
row(688,182,('bark',306),('cut',154),('heart',154),('mast',124),('tower',78),('cedar',68))
row(688,91,('tire',140),x=884)
row(779,91,('white',140),x=884)
row(870,154,('leg',80),('steel',76),('trim',64),('chrome',66),('lamp',94),('strut',64),('lip',64),('beam',150),('cuff',96),('crown',104),('hinge',66),('band',100))
pad=6
def texuv(k,u,v):
    x,y,w,h=tiles[k]
    assert -.0001<=u<=1.0001 and -.0001<=v<=1.0001,(k,u,v)
    return ((x+pad+(w-2*pad)*u)/1024,(y+pad+(h-2*pad)*v)/1024)
def C(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),np.float32)
    return np.asarray(c,dtype='f')
def sat(t):return np.clip(t,0,1)
def mix(a,b,t):return C(a)+(C(b)-C(a))*sat(t)[...,None]
def grad(t,*stops):
    if isinstance(stops[0],str): stops=list(zip(np.linspace(0,1,len(stops)),stops))
    return np.stack([np.interp(t,[s[0] for s in stops],[C(s[1])[j] for s in stops]) for j in range(3)],-1).astype('f')
def bell(t,w):return exp(-((t/w)**2))
def box(t,mid,r):return ab(t-mid)<r
def dist(x,y):return sqrt(x*x+y*y)
def noise(rows,cols):
    # periodic noise, use integer lattice for low frequency brushed value changes
    a=rng.standard_normal((rows,cols)).astype('f')
    i=x*cols;j=y*rows;ii=i.astype(int)%cols;jj=j.astype(int)%rows
    tx=i%1;ty=j%1
    return (a[jj,ii]*(1-tx)+a[jj,(ii+1)%cols]*tx)*(1-ty)+(a[(jj+1)%rows,ii]*(1-tx)+a[(jj+1)%rows,(ii+1)%cols]*tx)*ty
def fill(c):
    global col
    col=np.broadcast_to(C(c),(*x.shape,3)).copy()
def paint(mask,c,opacity=1):
    global col
    col=mix(col,c,np.array(mask)*opacity)
def light(k,color=(1,1,1)):
    global col
    col+=np.array(k)[...,None]*C(color)
def mult(k):
    global col
    col*=np.array(k)[...,None]
def poly(u,v,pts,c,t=1):
    m=np.zeros_like(x,dtype=bool)
    for (a,b),(p,q) in zip(pts,pts[1:]+pts[:1]):
        if q!=b:m^=((v>b)!=(v>q)) & (u < (p-a)*(v-b)/(q-b)+a)
    paint(m,c,t)
def flare(u,v,s=1):
    light(s*(46*bell(u,.11)*bell(v,.012)+112*bell(u,.018)*bell(v,.036)+48*bell(dist(u,v),.065)),(.84,.97,1))
def fastener(u,v,r=1):
    u=u/r;v=v/r
    d=dist(u,v)
    paint(dist(u-.10,v+.30)<1.37,'16132a',.68)
    paint(d<1.24,'141529')
    paint(d<1.04,grad(v,(-1,'7f8fa9'),(-.66,'d8e9fa'),(-.50,'4a536e'),(.48,'46495d'),(.85,'fff4d5')))
    paint(mx(ab(u),ab(u)*.5+ab(v)*.866)<.58,'303041')
    paint(mx(ab(u),ab(u)*.5+ab(v)*.866)<.44,grad(v,(-.4,'636e88'),(.4,'161524')))
    paint(dist(u+.36,v-.76)<.24,'ffffff')
def crest(u,v,color='fff9dc',shadow=False):
    # local coordinates -1..1
    if shadow:crest(u-.022,v+.067,'272137')
    for X in [u,-u]:
        poly(X,v,[(-.98,.46),(-.24,.34),(-.15,.19),(-.18,.08),(-.81,.20)],color)
        poly(X,v,[(-.77,.12),(-.24,.023),(-.36,-.13),(-.63,-.064)],color)
        poly(X,v,[(-.55,-.13),(-.37,-.18),(-.41,-.27)],color)
    poly(u,v,[(.3,.81),(-.32,-.095),(-.06,-.095),(-.32,-.84),(.32,.092),(.06,.092)],color)
def coat(u,v,corner=.10):
    return mn(mn(u,1-u),mn(mn(v,1-v),(mn(u,1-u)+mn(v,1-v)-corner)*.707))
def bevel(d,s=1,t=None):
    if t is None:t=y
    light((bell(d-.022*s,.010*s)*(.3+t)*68-bell(d,.008*s)*51-bell(d-.052*s,.013*s)*42+bell(d-.068*s,.008*s)*36)*(.9+.16*n))
def aging(d,amount=1):
    f=noise(62,86)+.53*noise(20,26)
    m=(f+1.0*n>(1.58+d*24)/amount)&(d>-.008)
    paint(m,'723927',.91)
    paint(m&(f>1.22),'ded7bf',.96)
    paint(m&(f>1.9),'fffadd')
def band(v,a,b,c,fringe=.011):
    paint((v>a-fringe)&(v<b+fringe),'171526',.8)
    paint((v>=a)&(v<=b),c)
    light(bell(v-b,fringe*.5)*50+bell(v-a+fringe,fringe*.5)*28)
def chipstreaks(num,amount=1):
    for i in range(num):
        a,b=rng.uniform(0,1,2)
        u=x-a;v=y-b+rng.uniform(-.74,.5)*u
        L=rng.uniform(.007,.05)
        s=ab(u)/L+ab(v)/.004
        paint(s<1,'fff5da',.8*amount)
        paint(ab(u)/L+ab(v-.006)/.005<1,'241c30',.6*amount)
def strip(u,p=1):
    t=2*pi*u
    return (.76+.16*cos(t-.97)+.066*sin(t*3)+.29*bell(cos(t-.66)-1,.055)+.17*bell(cos(t+1.1)-1,.09)+.37*bell(cos(t-1.58)-1,.012))**p
def line(v,base,mid,top):
    return grad(v,(0,base),(.59,mid),(1,top))
def winged(k):
    blue=k=='bweight'
    d=coat(x,y,.153)
    fill(grad(y,*(['09194a','0e43ad','1263d7','328aff','81d5ff'] if blue else ['96270d','e07406','ffb709','ffcf18','fff774'])))
    light(17*sin(x*5)-21*bell(x-.87,.12)+n*2)
    paint((y>.89-.27*x)&(d>.065),'fffcde',.16)
    paint(y<.102+.135*x,'50202f' if not blue else '081843',.24)
    paint(d<.041,'331833' if not blue else '0c1440',.65)
    paint(d<.022,'120f29',.62)
    light(bell(d-.057,.016)*(57+62*y)+bell(d-.025,.008)*64)
    aging(d-.037,1.13)
    for sx in [.135,.865]:
        for sy in [.135,.865]:fastener(x-sx,y-sy,.043)
    crest((x-.5)*2.55,(y-.48)*3.05,'924019' if not blue else '0c2e80')
    crest((x-.5)*2.55,(y-.513)*3.05,grad(y,(.2,'ffda88' if not blue else '8fdef9'),(.5,'fffde0'),(.7,'ffffff')))
    flare(x-.31,y-.942)
    flare(y-.72,x-.056,.7)
def chevrons(u,v,small=False):
    # x and y from -1..1
    a=u+ab(v)
    d=mn(1-ab(v),mn(a+0.025,(1.02-a))*.8)
    paint(d>-.13,'030c22',.88)
    paint(d>-.064,'a64805' if not small else 'aa2330')
    paint(d>-.016,grad(v,(-1,'ff9215'),(-.05,'ffcf22'),(.055,'ffed59'),(.80,'ffc129'),(1,'fff888')) if not small else line((v+1)/2,'ffba73','fffbd7','ffffff'))
    light(bell(d-.034,.024)*(66+29*v)+bell(d-.13,.09)*29)
    paint((d>.085)&(v>.36+.24*u),'ffffff',.21)
def painting(k):
    if k in ['bweight','yweight']:winged(k)
    if k in ['sign','back']:
        u=x*2.5-1.25
        v=y*.95-.475
        d=mn(mn(1.25-ab(u),.475-ab(v)),(1.725-ab(u)-ab(v)-.12)*.707)
        fill(grad(y,'172339','0c152a','172442','304165'))
        if k=='sign':
            light((sin(2*pi*x*53)*sin(2*pi*y*21))*5)
            paint(d<.079,'09112b')
            for j in [-.70,.02,.74]:chevrons((j-u)/.32,v/.36)
            for i in [-1,1]:
                for j in [-1,1]:fastener(ab(u)-1.132,v-j*.25,.028)
        else:
            # pressed ribs, service hatch, post sockets
            light(22*bell(v,.08)-18*bell(v-.24,.04))
            for z in [-.29,.27]:
                a=v-z
                m=(ab(u)<1.09-.6*ab(a))
                light(m*(bell(a,.034)*-34+bell(a-.034,.014)*56+bell(a+.034,.014)*27))
            for i in [-1,1]:
                e=ab(u-i*.83)
                q=mn(.127-e,.18-v-.6*mx(e-.084,0))
                paint(q>-.026,'0d1222',.7)
                paint(q>0,grad(e,'59637d','778ba3','353c52','22263b','ccdcee'))
                for j in [.08,-.21]:fastener(u-i*.83,v-j,.04)
            for i in range(-3,4):
                t=u-i*.129-v*.35
                paint((ab(t)<.034)&(ab(v+.024)<.135),'a7bcce',.49)
                paint((ab(t)<.038)&(ab(v)<.13),'090e21')
            for i in [-1,1]:fastener(ab(u)-.58,v,.026)
        paint(d<.042,grad(y,'11162b','25304d','4c6290','8cadd8'))
        light(bell(d-.052,.008)*76+bell(d-.083,.007)*37-bell(d-.066,.01)*21)
        for j in [-1,1]:
            paint((d<.052)&(ab(v)<.12)&(ab(u)>1.17),'ffb616')
        aging(d-.023)
        flare(u+.71,d-.05,.8)
        light(-18*bell(d,.008))
    if k=='checks':
        # one bank of the gate checks
        d=coat(x,y,.026)
        fill(grad(y,'101735','202e50','0c1526','4e6792'))
        a=(x-.026)/.948*7;b=(y-.111)/.778*3
        m=(a>=0)&(a<7)&(b>=0)&(b<3)
        paint(m,grad(y,(0,'141329'),(.46,'1c2036'),(.52,'242a3d'),(1,'4c5771')))
        paint(m&((np.floor(a)+np.floor(b))%2==0),grad(y,'96acce','fff3dd','fffefa','fffefa'))
        light(m*(bell(a%1,.046)*-35+bell((a-.055)%1,.06)*28+bell(b%1,.05)*-30))
        paint(m&(y>.67-.41*x),'daeaff',.14)
        for z in [.1,.90]:
            light(bell(y-z,.014)*67)
            paint(box(y,z,.009),'ffd15b')
        light(bell(d-.018,.009)*51)
        for z in [.22,.78]:fastener((x-.012)*3,y-z,.024)
    if k=='race':
        fill(grad(y,'771c32','df3021','fb4425','ff693e','ffa157'))
        d=coat(x,y,.07)
        light(-22*bell(x-.89,.15)+n*3)
        paint((y>.68-.4*x),'ffe990',.10)
        paint(d<.046,'80172b')
        light(75*bell(d-.059,.009)+64*bell(d-.023,.009))
        for i in range(5):chevrons((x-.146-.177*i)/.073,(y-.49)/.334,True)
        for z in [.25,.75]:fastener((mn(x,1-x)-.041)*3,y-z,.031)
        aging(d-.024)
    if k=='grille':
        fill(grad(y,'0e1328','293754','18253e','425779'))
        d=coat(x,y,.045)
        a=ab(x-.5)-.199+.17*(y-.5)*np.sign(x-.5)
        m=(ab(y-.5)<.27)&(a>.01)&(a<.39)
        light(m*(-26*box(a%.059,.0295,.023)+36.*box(a%.059,.005,.004)))
        crest((x-.5)*5,(y-.5)*2.4,'ffd257',True)
        bevel(d)
        for z in [.16,.84]:fastener((mn(x,1-x)-.045)*1.8,y-z,.037)
    if k in ('fr','fb','fy'):
        u=x;v=(y-.5)/(1.02-.98*x)
        fill({'fr':'fc3922','fb':'1393f5','fy':'ffbf05'}[k])
        paint(ab(v)>.327,'fff5d5',.96)
        paint(ab(v)>.403,'242037')
        paint(x<.053,'fff3c9')
        crest((x-.333)*3.94,(v)*2.75,'fffbdf',True)
        mult(.88+.16*sin(x*12+v*1.5)+.12*sin(x*22+1.1)+v*.11)
        light(n*3+bell(u-.18,.038)*30)
    if k in ('blue','red','blid','rlid'):
        red=k[0]=='r'
        dark,deep,mid,pale=('49152b','a3201e','f24628','ffab64') if red else ('0b1936','144495','197dda','6adeff')
        if k.endswith('lid'):
            u=x*2-1;v=y*2-1;d=dist(u,v)
            fill(grad(v+.23*u,(-1,mid),(.35,pale),(.72,pale),(1,mid)))
            light(-52*bell(d-.853,.06)+66*bell(d-.94,.025)+22*bell(d-.75,.024))
            paint(d>.978,dark,.74)
            light(12*sin(x*11+y*9)+6*n-24*bell(d-.97,.057))
            for a,b,r in [(.25,.441,.168),(-.324,-.459,.102)]:
                q=dist(u-a,v-b)/r
                paint(q<1.41,deep)
                light(-22*bell(q-1.42,.16)+47*bell(q-1.59,.092))
                fastener((u-a)*.93,(v-b)*.93,r)
            chipstreaks(14)
            aging(ab(d-.91))
        else:
            fill(grad(y,(0,dark),(.109,deep),(.25,mid),(.76,mid),(.925,pale),(.95,mid),(1,deep)))
            paint(box(y,.534,.130),'ffedc0')
            paint(box(y,.534,.087),mid)
            for offset in [.25,.75]:
                a=x-offset
                d=dist(a*2,y-.536)
                paint(d<.161,deep)
                paint(d<.149,'fff8df')
                paint(d<.133,mid)
                crest(a*11.9,(y-.53)*7.6,'fff9dd')
            for h in [.069,.329,.732,.952]:
                v=y-h
                paint(box(v,.0,.043),grad(v,(-.046,dark),(-.028,deep),(.007,mid),(.024,pale),(.032,'ffeecf'),(.044,mid)))
                paint(box(v,-.014,.008),dark,.7)
                light(-64*bell(v+.045,.009)+24*bell(v+.058,.007)-44*bell(v-.042,.009))
            # enamel reflected warm road, cold sky and narrow brush streaks
            u=x+.0012*n
            mult(.58+.18*strip(2*u)+.23*strip(u)+.076*cos(u*4*pi-1)+.09*y)
            light(58*bell(u-.168,.015)+24*bell(u-.671,.047)+42*bell(u-.611,.007)+25*bell(u-.298,.022)+bell(u-.94,.009)*24,(.84,1,1.19))
            light(n*3+noise(5,180)*1.35)
            chipstreaks(32)
            aging(mn(mn(ab(y-.329),ab(y-.732)),mn(y,1-y)),1.25)
            flare(x-.168,y-.758)
            # each drum is clocked to put this trough between its two neighbours
            mult(1-.52*bell(x-.50,.093)-.09*bell(x-.397,.045)-.07*bell(x-.579,.05)
                 -.49*bell(mn(x,1-x),.083))
            light(14*bell(x-.798,.115)-13*bell(y,.055))
    if k=='goldcap':
        u=x*2-1;v=y*2-1
        d=dist(u,v)
        fill(grad(y-.16*x,'ef7606','ffb90a','ffdd29','fff697'))
        light(-42*bell(d-.78,.031)+62*bell(d-.737,.026)+27*bell(d-.92,.048))
        crest(u*1.51,v*1.38,'d8790d',True)
        light(n*3);aging(ab(d-.76),.85)
        chipstreaks(9)
    if k=='gold':
        fill(grad(y,(0,'9b330a'),(.28,'ffab0d'),(.51,'ffc11b'),(.58,'b5570d'),(.695,'ed8702'),(.73,'ffab00'),(.92,'ffca05'),(1,'fff379')))
        band(y,.061,.143,'272439')
        band(y,.303,.548,'141936')
        q=(x*8-(y-.305)*1.65)%1
        paint((q>.51)&box(y,.427,.097),'ffbb08')
        paint(box(y,.574,.011),'fff394')
        paint(box(y,.324,.008),'8895b5')
        for i in [.18,.69,.93]:
            light(-48*bell(y-i,.008)+31*bell(y-i+.012,.009))
        # inset reflectors in a rolled top and recessed foot bolts
        u=(x+.125)%.25-.125
        d=(ab(u)*8)**4+(ab(y-.818)*17)**4
        paint(d<.34,'97421a')
        paint(d<.209,'fffdec')
        fastener(u*2.3,y-.216,.031)
        mult(.21+.83*strip(x))
        light(10*n+24*sin(2*pi*x*2)*y)
        light(69*bell(x-.094,.012)+22*bell(x-.577,.022)+30*bell(x-.695,.005))
        chipstreaks(25)
        aging(mn(ab(y-.69),ab(y-.186)),1.32)
        flare(x-.094,y-.922)
    if k=='paper':
        v=y
        u=x-.5
        fill(grad(v,(0,'742422'),(.12,'eb4d0b'),(.34,'ffae28'),(.51,'ffe682'),(.69,'ffca43'),(.89,'fc6711'),(1,'971f1e')))
        light(+32*bell(dist(u*.5,v-.56),.33)+noise(65,10)*5+n*2)
        # folds of washi, hoops, and plum blossoms
        a=v+.018*cos(u*2*pi)*(2*v-1)
        f=(a*16)%1
        light(15*bell(f-.19,.16)-32*bell(f-.84,.107))
        for sign in [-1,1]:
            p=sign*u
            poly(p,v,[(.17,.195),(.275,.266),(.48,.298),(.324,.278),(.261,.228)],'ae3920')
            poly(p,v,[(.32,.267),(.37,.328),(.435,.343),(.408,.296)],'d44018')
            poly(p,v,[(.16,.761),(.23,.744),(.43,.823),(.34,.77),(.25,.72)],'ee7221')
        d=dist(u*.88,v-.523)
        paint(box(d,.197,.007),'d0531b')
        r=np.arctan2(u*.88,v-.523)
        petal=(.122+.047*cos(r*5)-.02*cos(r*10))
        paint(d<petal,'d73a18')
        for i in range(5):
            t=i*2*pi/5
            p=u*.88-.078*sin(t);q=v-.523-.078*cos(t)
            paint((dist(p,q)<.017)|((ab(sin(r-t))<.072)&(d<.088)&(cos(r-t)>0)),'fff3b2')
        paint(d<.037,'ffbe35')
        for z in [.083,.917]:band(v,z-.035,z+.035,'511e26')
        paint(ab(v-.5)>.431,'27192a')
        light(31*sin(x*6.28)*box(ab(v-.5),.439,.055))
    if k=='stone':
        # UV heights follow the profile breaks of the granite pedestal
        fill(grad(y,(0,'434043'),(.136,'938978'),(.165,'c2b79d'),(.214,'d1c495'),(.249,'968675'),(.391,'a59681'),(.429,'564945'),(.496,'a99e84'),(.55,'d3c9a5'),(.732,'5a4540'),(.777,'54484b'),(.792,'ecddbc'),(.836,'c2b897'),(.897,'a0977e'),(.916,'e5d7b0'),(.936,'71645d'),(.96,'bbad90'),(1,'ffeebf')))
        u=(x*2)%1
        light((noise(14,18)*6+noise(41,43)*4+noise(106,116)*6)+n*3)
        paint((y<.281)&(noise(7,9)+n*.42>1.2+4*y),'657138',.65)
        paint((y<.135)&(noise(13,21)+n*.2>1),'a5ad52',.52)
        light(13*cos(x*pi*2-2)+bell(u-.048,.023)*24-bell(u-.974,.035)*29)
        for z in [.133,.235,.408,.497,.524,.766,.907,.955]:
            light(37*bell(y-z,.004)-48*bell(y-z-.009,.006))
        # inset carved lotus pattern
        for z,s in [(.089,.039),(.329,.038),(.477,.031)]:
            a=ab(u-.5)
            t=(y-z)/s
            q=a*3+ab(t)
            p=(ab(a-.21)*4+ab(t-3*a+.82))
            light((q<.79)*-41.+(p<.444)*-28.+((q<.48)&(t<0))*70.+bell(q-.92,.08)*26)
        light((y<.557)*bell(y-.545,.024)*64,(1,.58,.11))
        # dark bronze geometric muntins drawn over the lit area
        v=(y-.555)/.182
        m=box(v,.5,.50)
        paint(m,grad(v,'ee7120','ffcb52','fffdbe','ffe686','ff9326'))
        a=mn(u,1-u)
        b=mn(v,1-v)
        q=ab(u-.5)+ab(v-.5)*.68
        bars=(a<.105)|(b<.102)|(ab(q-.256)<.023)|((a<.176)&(ab(v-.5)<.27))|((a<.316)&(ab(v-.5)<.026))
        paint(m&bars,grad(u,'2a1e2c','8f4929','733b20','31202b'))
        paint(m&(q<.092),'ee7022')
        light((y>.737)*bell(y-.742,.021)*41,(1,.49,.06))
        light((y>.795)*(y<.914)*(bell(u-.10,.047)*21-31*bell(u-.85,.092)))
        # Cast lip and engraved double course along the eaves.
        U=x%0.5*2
        rim=y-.81+.011*cos(U*2*pi)
        q=(y>.781)&(y<.935)
        light(q*(24*bell(rim,.0039)-47*bell(rim+.008,.0057)))
        light(-26*bell(y-.771,.009)-29*bell(y-.415,.011)+15*bell(y-.278,.017))
        # chipped patches and lichen, only on exposed stone
        flecks=noise(64,92)
        stains=noise(16,25)+.4*n
        paint((stains>.58)&q&(y<.851),'848346',.29)
        paint((flecks>1.48)&((y<.518)|q),'51463c',.40)
        paint((flecks<-1.51)&((y<.53)|q),'fff5d8',.79)
        light((y<.529)*(11*sin(x*4*pi)+n*4.5))
    if k=='bark':
        # long chisel planes, knots and forked bark fissures
        u=x;v=y
        a=v+.012*sin(u*13+v*9)+.005*sin(u*22-v*27)
        for p,q,s in [(.28,.678,.91),(.77,.247,.67),(.62,.865,.48)]:
            t=dist((u-p)*.52,v-q)
            a-=.053*s*bell(t,.117*s)*np.sign(v-q)
        fill(grad(a,'361c20','63301d','a95625','d3863b','bd6329','7f371d','341921'))
        light((noise(34,6)*6+noise(10,5)*8+n*4)+16*sin(23*pi*a)+7*sin(76*pi*a+1))
        for i in range(18):
            vv=a+sin(27*u+i*12.2)*.004+cos(u*13+i)*.012
            d=vv-(i+.3)/18
            l=.7+.24*sin(13*u+i*44.453)+.15*sin(24*u-i)
            paint(ab(d)<.008*l,'421b1a',.76)
            paint(ab(d+.011)<.004*l,'ffbc63',.46*l)
            paint(ab(d-.021)<.003*l,'eba454',.42*l)
        for p,q,s in [(.28,.678,.91),(.77,.247,.67),(.62,.865,.48)]:
            t=dist((u-p)*.52,v-q)/s
            paint(t<.059,grad(t,(0,'381824'),(.028,'652a19'),(.034,'f09c43'),(.047,'9c4720'),(.052,'58211a'),(.059,'f09e54')))
        light(25*bell(x-.024,.014)+21*bell(x-.971,.014))
        mult(.52+.37*y+.12*bell(y-.72,.234)+.08*bell(y-.99,.14))
        aging(mn(x,1-x),1.51)
    if k in ('cut','heart'):
        u=x*2-1;v=y*2-1
        a=np.arctan2(v,u);t=dist(u,v)
        wrap=t*(1+.066*cos(8*a+pi))
        w=u+(.107 if k=='cut' else -.129);h=v-(.04 if k=='cut' else -.075)
        r=dist(w,h)+.016*sin(a*5)+.013*sin(u*6+v*13)+n*.008
        r+=.016*sin(a*3+r*13)
        fill(grad(v,(-1,'ab5123'),(-.24,'dc8a42'),(.5,'ffc46d'),(1,'ffe794')))
        light(5*n-13*bell(r,.4))
        for i,p in enumerate([.07,.189,.249,.396,.548,.623,.764]):
            f=.65+.3*cos(a*2.0+i)+.16*sin(a*7+i)
            light(-57*bell(r-p,.024)*f+37*bell(r-p+.029,.019)*f,(.87,1,.73))
        s=t+.011*n+.018*sin(a*8)+.023*sin(a*5)
        paint(s>.778,grad(v,(-1,'af5524'),(.46,'ffd981'),(.93,'ffedac')))
        paint(s>.859,grad(v,(-1,'3b2122'),(.1,'652c19'),(1,'c36723')))
        light((s>.833)*(17*sin(23*a)+n*7)+bell(s-.87,.016)*33)
        for i,al in enumerate([.52,2.32,2.58,3.91,5.27] if k=='heart' else [.125,1.75,3.45,4.11,5.17]):
            U=u*cos(al)+v*sin(al);V=-u*sin(al)+v*cos(al)
            l=[.32,.66,.75,.49,.71][i]
            dd=V+.12*ab(U-.52)+.12*mx(0,.64-U)
            paint(ab(dd+.023)<(U-l)*.063,'ffe292')
            paint(ab(dd)<(U-l)*.076,'522221')
            paint((ab(dd+.46*(U-.62))<(U-.601)*.038)&(U<.79),'7c351c')
        mult(.89+.08*y+.05*bell(y-.73,.26))
        if k=='heart':
            t=dist(u-.32,v+.244)
            paint(box(t,.203,.015),'7d381d',.82)
            paint(box(t,.165,.006),'7d381d',.75)
            poly(u-.32,v+.244,[(-.142,-.06),(.066,.119),(.114,.076),(-.101,-.102)],'733420',.8)
    if k in ('mast','tower','lamp','cedar','leg','strut'):
        fill({'mast':'f3341c','tower':'fff0cf','lamp':'7588a3','cedar':'b0632e','leg':'818e9c','strut':'575d77'}[k])
        light(noise(7,46)*2+n*2)
        if k=='cedar':
            light(19*sin(x*99+.9*sin(y*27))+noise(6,30)*12)
            for z in [.05,.312,.615,.937]:
                band(y,z-.017,z+.017,'431b17')
                light(box(y,z,.016)*(n*9+29*cos(63*x-15*y)))
        if k=='mast':
            v=y+.142*cos(2*pi*x)
            paint(box(v,.386,.043),'fff3cb')
            paint(box(v,.4,.009),'ee2511')
            band(y,.711,.776,'fff4d3')
            paint(box(y,.74,.005),'c33019')
            for a in [.09,.153]:band(y,a-.016,a+.016,'ffe594')
            band(y,.968,1.01,'761627')
        if k in ('tower','leg','lamp'):
            band(y,.12,.194,'242036')
            band(y,.226,.288,'ffa810' if k!='tower' else 'e32a1a')
            band(y,.701,.746,'333349')
            band(y,.84,.853,'ffad06')
            band(y,.946,1.05,'282744')
            if k=='tower':
                paint((y<.71)&(y>.60)&(x>.21)&(x<.79),'1749ad')
                paint((y<.555)&(y>.511)&(x>.21)&(x<.79),'2388dd')
        if k=='strut':
            for z in [.07,.22,.86]:band(y,z-.04,z+.04,'b2c1d5')
        mult(strip(x,1.17)*(.7+.34*y))
        light(60*bell(x-.111,.017)+30*bell(x-.86,.034))
        light(-39*bell(y-.989,.05))
    if k in ('tire','white'):
        dark=k=='tire'
        fill(grad(y,*(('101122','1e1f30','2d3143','454d5c','28243a') if dark else ('706478','d9d5c6','fff6df','fffef7','b4b8bb'))))
        a=(x*6-ab(y-.5)*.7)%1
        m=box(y,.49,.345)
        light(m*(-box(a,.5,.07).astype('f')*41+bell(a-.414,.049)*28))
        for z in [.284,.687,.494]:
            light(-33*bell(y-z,.025)+18*bell(y-z-.041,.012))
        mult(.75+.21*strip(x/2))
        light(-34*bell(y,.13)-40*bell(1-y,.086))
    if k=='wing':
        fill(grad(y,'60102a','bf1613','fa3821','ff7844'))
        d=mn(y,1-y)
        light(bell(d-.083,.027)*52-43*bell(x,.053))
        for a in [.31,.51]:
            poly(x-a,y,[(0,.209),(.125,.205),(.34,.79),(.226,.74)],'fff6cf')
        flare(x-.63,y-.92)
    if k=='lens':
        fill(grad(y,'f79726','fff696','ffffed','fff89c','f49728'))
        light(13*sin(x*114)-bell(x,.15)*40-bell(x-1,.15)*44)
    if k=='beam':
        fill(grad(y,'161831','233355','455572','97b3cb'))
        paint(y<.26,'172438')
        light(51*bell(y-.276,.021))
        mask=(y<.183)&(x>.096+.6*y)&(x<.904-.58*y)
        paint(mask,grad(y,(0,'fffce6'),(.108,'ffdc52'),(.183,'fd9417')))
        light(25*bell(y-.19,.061)*bell(x-.48,.3),(1,.66,.27))
        for i in range(5):
            u=x+.1*y-.5-i*.061
            paint((ab(u)<.015)&box(y,.545,.135),'122034')
        for v in [.34,.78]:
            fastener((x-.132),y-v,.037)
        poly(x,y,[(.61,.3),(.71,.3),(.93,.72),(.81,.594)],'ffb005')
        d=coat(x,y)
        bevel(d)
    if k in ('steel','trim','chrome','lip'):
        fill(grad(x,*{
            'steel':['242239','465675','a0b5cc','535e75','363650','3c4360','8593ab','333047'],
            'trim':['090c1a','172144','384a66','1f253b','19192c','374463','101021'],
            'chrome':['474764','b6c2d7','ffffff','c8cfdd','757792','423e53','c9c2b2','807688'],
            'lip':['13213a','475577','92b5dd','465878','1a233e','2c3d5e','748ba6','1b2035']}[k]))
        mult(.66+y*.49)
        light(16*bell(x-.284,.018)+1.6*noise(13,30)+n*2)
    if k in ('cuff','crown'):
        fill(grad(y,'59172a','ba1b15','f23619','ff7650') if k=='crown' else grad(y,'101327','25283f','505776','9dacbc'))
        paint(coat(x,y,.11)<.07,'151429',.46)
        bevel(coat(x,y,.11),2)
        light(n*3)
        if k=='cuff':
            for z in [.182,.818]:fastener((x-.5)*.63,y-z,.081)
        else:
            poly(x,y,[(.35,.593),(.5,.39),(.65,.593),(.5,.51)],'ffebad')
    if k=='hinge':
        fill(grad(y,'202136','667391','c8deee'))
        light(52*bell(x-.11,.043)-52*bell(x-.919,.066))
        for v in [.18,.818]:fastener((x-.51)*.43,y-v,.082)
    if k=='band':
        fill(grad(y,'171732','282d4b','415073','829db7'))
        for i in range(3):
            q=y-.2-i*.23
            paint((ab(q-ab(x-.5)*.49)<.057)&(ab(x-.5)<.337),'ffca21')
        bevel(coat(x,y),2)
def atlas():
    global x,y,col,n,rng
    data=np.zeros((1024,1024,4),dtype='f')
    ss=2
    rng=np.random.default_rng(272)
    for k,(i,j,w,h) in tiles.items():
        W,H=w-pad*2,h-pad*2
        y,x=np.mgrid[0:H*ss,0:W*ss].astype('f')
        y=(y+.5)/(H*ss);x=(x+.5)/(W*ss)
        n=.44*noise(8,8)+.37*noise(25,30)+.26*rng.standard_normal(x.shape).astype('f')
        fill('ff00ff')
        painting(k)
        assert not np.all(col==C('ff00ff')),k
        tile=col.clip(0,255).reshape(H,ss,W,ss,3).mean(axis=(1,3))
        data[j:j+h,i:i+w,:3]=np.pad(tile,((pad,pad),(pad,pad),(0,0)),mode='edge')/255.
    data[:,:,3]=1
    img=bpy.data.images.new('Windbend',width=1024,height=1024,alpha=False)
    img.pixels.foreach_set(data.ravel())
    img.update()
    f=Path('tmp/paint.jpg').resolve()
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB'
    img.save_render(str(f),scene=sc)
    return f.read_bytes()
