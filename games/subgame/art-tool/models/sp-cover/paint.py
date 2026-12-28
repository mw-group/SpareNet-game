import numpy as np
from shape import market,woodcenters,chip_fields
from numpy import sin,cos,pi,abs,exp,arctan2,hypot,sqrt
tau=pi*2
def col(x):return np.asarray(x)[...,None]
def clamp(t):return np.clip(t,0,1)
def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)
def ramp(t,l=0,r=1):return smooth((t-l)/(r-l))
def mix(a,b,w):
    w=col(clamp(w))
    return a*(1-w)+b*w
def tint(base,delta,t):return base+col(t)*delta
def peak(x,w):return exp(-(x/w)**2)
def step(d,w=.005):return ramp(d,w,-w)
def repeat(a):return (a+.5)%1-.5
def hash(x,y):
    w=sin(x*531.113+y*414.371+431.516)*14353.4349
    return w-np.floor(w)
def noise(u,v):
    a=np.floor(u);b=np.floor(v)
    x=smooth(u-a);y=smooth(v-b)
    return ((hash(a,b)*(1-x)+hash(a+1,b)*x)*(1-y)+(hash(a,b+1)*(1-x)+hash(a+1,b+1)*x)*y)*2-1
def specks(u,v,rad=.12):
    a=np.floor(u);b=np.floor(v)
    dx=u-a-.25-hash(a,b)*.5;dy=v-b-.25-hash(b+8,a-10)*.5
    return ramp(hypot(dx,dy),rad,rad*.33)*hash(b,a+7)
def patina(u,v):
    return noise(u*24,v*21)*4.4+noise((u+v*.34)*57,v*79)*4.5+noise(u*133,v*164)*5.8
def rounded(x,y,r):
    return np.minimum(0,np.maximum(x+r,y+r))+hypot(np.maximum(x+r,0),np.maximum(y+r,0))-r
def beam(x,y,a,b,c,d):
    t=clamp(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2))
    return hypot(x-a-t*(c-a),y-b-t*(d-b))

def snow(x,y,z,nx,ny,nz,lit,ao):
    mid=mix([151,149,211],[244,188,195],ramp(lit+.1*nz,-.06,.72))
    ret=mix(mid,[253,222,193],ramp(lit,.53,1))
    ret=tint(ret,[5,9,12],clamp(nz)*.8)
    ret=tint(ret,[9,7,9],peak(lit-.75,.22))
    ret=tint(ret,[20,9,16],ramp(nz,-.35,-1))
    ret=tint(ret,[8,9,14],peak(z-.115,.074))
    ret=tint(ret,[-88,-80,-52],ao)
    u=x+.131*y;v=z+.177*y-.14*x
    u=np.where(abs(nx)>.76,y+.19*x,u);v=np.where(abs(nz)>.76,y-.12*z,v)
    ret+=col(patina(u,v)+noise(u*10,v*12)*4.8)
    # granular ice and small compressed dents with crescent lips
    for f in (5.4,9.8):
        a=u*f;b=v*f
        i=np.floor(a);j=np.floor(b)
        s=hash(i+9,j+11)
        dx=a-i-.24-.52*hash(i,j);dy=b-j-.24-.52*hash(j+7,i)
        r=hypot(dx,dy*1.24)
        mask=ramp(s,.46,.75)
        ret=tint(ret,[-33,-29,-15],mask*peak(r,.14))
        ret=tint(ret,[31,28,19],mask*peak(hypot(dx+.051,dy+.104),.103))
    glitter=specks(u*17,v*17,.147)*35+specks(u*45,v*38,.21)*23
    a=u*3.29;b=v*3.29;i=np.floor(a);j=np.floor(b)
    dx=a-i-.29-.42*hash(i+1,j);dy=b-j-.29-.42*hash(j,i)
    star=(peak(dx,.019)*peak(dy,.106)+peak(dy,.021)*peak(dx,.094))
    glitter+=star*hash(i,j+9)*71
    return ret+col(glitter)

def parapet(k,x,y,z,at,base):
    s,d,top,row=at.T
    if k=='wall-broken':
        D=np.sort(chip_fields(x,y,z*1.17),axis=1)
        gap=abs(D[:,0]-D[:,1])
        seam=peak(gap,.026)*ramp(z,.041,.12)
        base=tint(base,[-74,-66,-48],seam)
        base=tint(base,[14,16,15],peak(gap-.061,.046))
        cross=z-.137-.039*sin(9*x+3*y)-.015*cos(18*x+8*y)
        op=ramp(abs(x),1.13,.739)*ramp(abs(y),.097,.196)
        base=tint(base,[-68,-57,-39],peak(cross,.017)*op)
        return tint(base,[15,19,13],peak(cross+.033,.023)*op)
    high=k=='wall-high'
    length=2.324 if k=='wall-corner' else 2.4
    side=np.where(s<length/2,1,-1)
    t=s+side*np.maximum(0,.184-abs(d))*ramp(np.minimum(s,length-s),.15,.055)
    q=z+.009*sin(s*11+d*14)+.007*sin(s*17-z*4)+.003*noise(s*26,d*13)
    hole=hypot(s-1.2,z-1.038)
    if high:
        q+=.012*sin(s*4)+.01
        width=.562
        height=.343
    else:width=.475;height=.232
    i=np.floor(q/height)
    a=q/height-i
    offset=np.where(i%2==0,.074,.59)+.036*sin(i*12.1+3.7)
    u=t/width+offset+.025*sin(z*14+s*3+d*11)+.008*sin(z*33+d*17)
    b=u%1
    # eroded arrises, violet mortar, reflected light at the foot of every brick
    dx=(abs(b-.5)-.5)*width
    dy=(abs(a-.5)-.5)*height
    dist=rounded(dx,dy,.046)+.003*noise(t*14,z*14)
    op=ramp(z,.048,.142)*ramp(row,-.73,-1.44)
    if high:op*=ramp(hole,.208,.332)
    base=tint(base,[-30,-32,-23],peak(dist,.041)*op)
    base=tint(base,[-58,-49,-31],peak(dist,.010)*op)
    base=tint(base,[30,25,19],peak(dist+.036,.024)*op*((a-.5)*1.44-(b-.5)*.82))
    base=tint(base,[12,8,10],op*(hash(np.floor(u),i)*2-1))
    cap=top-z-.084+.018*cos(t*17+10*d)+.028*sin(t*11-8*d)+.006*noise(t*33,d*33)
    cap-=.048*clamp(cos(18*t+7*d))**5
    cap=np.minimum(cap,(-row-1.04)*.117)
    shading=ramp(row,-3.4,-1.19)
    if high:
        cap=np.minimum(cap,hole-.237+np.maximum(0,1.17-z))
        shading*=ramp(hole,.24,.36)
        base=tint(base,[-55,-53,-39],ramp(hole,.253,.19))
        base=tint(base,[22,18,14],peak(hole-.28,.035))
    base=tint(base,[-71,-62,-41],peak(cap-.006,.024)*shading)
    base=tint(base,[21,21,18],peak(cap+.037,.033)*shading)
    base=tint(base,[8,11,10],step(cap,.012)*shading)
    return base

def paint(m,names,vals,occ):
    x,y,z,nx,ny,nz=vals[:,:6].T
    at=vals[:,6:10]
    u,v=vals[:,10:12].T
    ao,shadow=occ.T
    nd=-nx*.606-ny*.519+nz*.603
    lit=clamp(.415+.51*nd+.11*nz-shadow*.42)
    ao=clamp(ao*1.7+.27*ramp(z,.11,0))
    base=snow(x,y,z,nx,ny,nz,lit,ao)
    k=m.name
    if k.startswith('wall'):
        result=parapet(k,x,y,z,at,base)
    else:
        result=base.copy()
        for key in np.unique(names):
            use=names==key
            args=[p[use] for p in (x,y,z,nx,ny,nz,at,u,v,base,lit,ao)]
            if k=='snowman':result[use]=snowman(key,*args)
            elif k=='logs':result[use]=logs(key,*args)
            elif k=='hay':result[use]=hay(key,*args)
            else:result[use]=oranges(key,*args)
    collar=.066+.025*sin(16*x+11*y)+.016*cos(24*x-20*y)+.007*sin(x*43+y*38)+.007*noise(x*54,y*55)
    collar+=.026*clamp(cos(x*11+y*17))**4
    if k=='snowman':
        collar=.071+.017*cos(7*arctan2(x,y))+.013*sin(x*31-y*19)
        result=tint(result,[-38,-34,-21],peak(z-collar,.017))
        result=mix(result,base+col(23*peak(z-collar+.021,.019)),step(z-collar,.006))
    if k!='snowman':
        result=tint(result,[-53,-41,-34],peak(z-collar,.024))
        result=mix(result,base+col(17*peak(z-collar+.022,.026)),step(z-collar,.009))
    return tint(result,[-54,-42,-19],ramp(z,.046,-.006))

def flower(ret,x,y,size,bright=1,spin=.1,p=8):
    a=arctan2(y,x)+spin;r=hypot(x,y)/size
    angle=repeat(a*p/tau)*tau/p
    b=(r*cos(angle)-.58)/.41
    d=hypot(b,r*sin(angle)/(.136 if p==8 else .152))
    ret=tint(ret,[-54,-39,-34],peak(d,.97))
    ret=mix(ret,tint(mix([232,151,71],[255,237,171],.71+.26*cos(a*3)-.18*b),[19,24,18],peak(angle,.06)),step(d-1,.174)*bright)
    ret=mix(ret,[139,47,27],step(r-.235,.04))
    return mix(ret,mix([226,86,10],[255,221,60],.5+.5*sin(a+.3)),step(r-.18,.043))
def rivet(ret,x,y,r,gold=False):
    a=arctan2(y,x)
    d=hypot(x,y)/r
    ret=mix(ret,[64,25,31],step(d-1.15,.13))
    hi=clamp(.45+.6*sin(a-.6))
    m=mix([123,50,27] if gold else [104,54,41],[255,205,74] if gold else [254,207,141],hi)
    ret=mix(ret,m,step(d-.95,.13))
    return tint(ret,[54,60,71],peak(d-.67,.16)*hi)

def knit(x,y):
    a=repeat(x)
    b=repeat(y+abs(a)*1.32)
    return (peak(b,.196)*22-peak(b+.45,.155)*19-peak(a,.093)*14-peak(abs(a)-.46,.085)*13)

def scarf(key,u,v,lit,ao):
    tail=key=='tail'
    # a band of little stranded wool stars over two-colour chevrons
    if tail:
        x=(u-.7)*2.5
        y=(1-v)
    else:
        x=(u-.5)*13
        y=v
    thread=knit(x*8,y*10)
    C=mix([12,41,62],[34,154,149],lit)
    C=tint(C,[19,24,9],peak(y-.76,.18))
    a=repeat(x+.5)
    band=.49-.57*abs(a)
    if tail:
        band=.347+.205*(abs(repeat(x*2))*2)
    stripe=step(abs(y-band)-.078,.016)
    C=mix(C,mix([200,88,19],[255,199,68],lit),stripe)
    C=mix(C,mix([206,131,65],[255,234,166],lit),step(abs(y-band-.089)-.032,.015))
    d=abs(repeat(x*2))+.92*abs(y-.68)
    if tail:
        C=flower(C,x*1.38,(y-.708)*2.75,.357,1,.0,6)
        C=mix(C,[250,160,37],step(abs(y-.19)-.028,.013))
        tassel=repeat(x*6.7)
        gold=mix([159,65,25],[255,183,38],lit*.86+.31*cos(tassel*tau))
        C=mix(C,gold,step(y-.146,.018))
    else:
        dx=abs(repeat(x));dy=abs(y-.608)
        shape=np.minimum(dx*1.75+dy-.19,dx+abs(dy-.061)*2.35-.194)
        C=mix(C,mix([198,130,85],[255,239,187],lit),step(shape,.015))
        C=mix(C,[241,149,42],step(d-.057,.01))
        C=tint(C,[-12,-29,-24],peak(y-.16,.026)+peak(y-.822,.024))
    return C+col(thread*.69-ao*40)

def snowman(key,x,y,z,nx,ny,nz,at,u,v,base,lit,ao):
    p=at[:,0]
    if key=='face':
        # expression lives on the face so the silhouette stays soft from the side
        q=x/1.061-.008;h=z-1.045-.11*x
        a=abs(q)
        blush=peak((a-.221),.089)*peak(h+.039,.058)
        c=mix(base,[255,103,86],blush*.82)
        c=tint(c,[-59,-41,-28],peak(h-.184,.055)*ramp(a,.32,.2))
        for X,H in [(.212,-.054),(.242,-.041),(.20,-.025)]:
            c=tint(c,[48,43,49],peak(hypot(a-X,h-H),.007))
        # Two polished bits of coal with eye sockets, bounced light and sparks
        X=q-np.sign(q)*.146;H=h-.036
        r=hypot(X,H*.92)
        c=tint(c,[-82,-69,-61],peak(r,.061))
        c=tint(c,[58,47,34],peak(r-.053,.011)*clamp(-H*28))
        eye=mix([36,23,41],[103,48,35],ramp(H,.009,-.036))
        eye=tint(eye,[54,65,63],peak(hypot(X-.005,H+.028),.011))
        c=mix(c,eye,step(r-.041,.003))
        c=mix(c,[255,240,190],step(hypot(X+.012,H-.015)-.0103,.003))
        c=mix(c,[250,182,126],step(hypot(X-.013,H-.006)-.004,.002))
        b=beam(a,h,.071,.093,.193,.155)+.002*sin(a*32)
        c=tint(c,[-74,-61,-56],peak(b,.042))
        brown=mix([44,19,34],[96,49,39],.35+.54*sin(76*(h-a*.508)-3))
        c=mix(c,brown,step(b-.021,.004))
        # tight upside-down pout
        mouth=beam(q,h+q*q*5.7,-.063,-.086,.053,-.084)
        c=tint(c,[-84,-63,-61],peak(mouth,.019))
        c=mix(c,[95,42,52],step(mouth-.008,.003))
        c=tint(c,[37,39,34],peak(beam(q,h+q*q*5.4,-.06,-.106,.047,-.106),.009))
        return mix(base,c,ramp(y,0,-.18))
    if key=='belly':
        c=base
        for X,Z in [(-.038,.479),(-.017,.271)]:
            dx=x-X;dy=z-Z
            r=hypot(dx,dy);a=arctan2(dy,dx)
            c=tint(c,[-91,-69,-52],peak(hypot(dx-.008,dy+.011),.079))
            btn=mix([123,48,25],[227,128,47],lit)
            btn=tint(btn,[44,33,15],peak(r-.059,.005))
            btn=tint(btn,[-84,-51,-26],peak(r-.049,.005)+peak(r-.075,.005))
            btn=tint(btn,[41,26,19],peak(r-.065,.011)*sin(a-.8))
            b,cross=abs(dx),abs(dy)
            btn=mix(btn,[66,24,29],step(hypot(b-.019,cross-.019)-.012,.004))
            for side in (-1,1):
                dist=beam(dx,dy,-.02,-side*.019,.02,side*.019)
                btn=tint(btn,[-63,-51,-26],peak(dist,.013))
                btn=mix(btn,[255,222,136],step(dist-.0059,.003))
            c=mix(c,btn,step(r-.075,.004))
        return mix(base,c,ramp(y,-.15,-.22))
    if key in ('scarf','tail'):return scarf(key,u,v,lit,ao)
    if key=='hat':
        a=(u-.5)*tau
        C=mix([112,23,39],[248,76,26],lit)
        C=tint(C,[24,27,4],peak(v-.73,.22)*lit)
        C=tint(C,[-50,-32,-15],peak(p-18.86,.33)+peak(p-16.15,.6))
        C=tint(C,[44,45,38],peak(p-17.79,.146))
        C=mix(C,[255,179,95],step(abs(p-17.4)-.078,.064)*.77)
        C+=col(patina(x+y*.48,z)*.9+noise(u*57,v*22)*7)
        C=flower(C,repeat(a/pi)*pi*.25,(p-19.58)*.159,.078,.98,-.18)
        fleck=specks(u*73,v*18,.24)
        C=tint(C,[84,87,82],fleck)
        bail=abs(a)
        d=(p-19.29)*.17+.041*(bail-1.57)
        C=mix(C,[81,33,40],step(abs(d)-.016,.004)*ramp(bail,1.45,1.57))
        C=mix(C,[241,149,62],step(abs(d)-.009,.004)*ramp(bail,1.45,1.57))
        C=rivet(C,(bail-1.57)*.276,(p-19.32)*.154,.038,True)
        C=tint(C,[-38,-29,-31],ao)
        snowline=(20.79-p)*.068+.008*cos(38*a)+.011*sin(15*a)
        C=tint(C,[-78,-42,-25],peak(snowline,.018))
        return mix(C,base,step(snowline,.006))
    if key.startswith('twig') or key.startswith('fork'):
        C=mix([76,31,37],[169,78,29],lit)
        C=tint(C,[43,36,17],sin(u*41+4*v+sin(v*9))*lit-ao)
        C=tint(C,[33,28,23],peak(repeat(7*u+.36*sin(v*6)),.14))
        C=mix(C,[242,153,71],ramp(v,.83,.92))
        if key.startswith("twig"):
            return mix(base-col(64*peak(v-.089,.034)),C,ramp(v,.069,.123))
        return C
    if key=='nose':
        c=mix([176,43,17],[255,139,10],lit+.09)
        c=tint(c,[35,35,17],peak(u-.61,.117))
        c=tint(c,[-72,-37,-16],peak(repeat(v*5+.109*sin(u*12+v*3)),.068))
        c=tint(c,[26,28,8],peak(repeat(v*5+.11*sin(u*12+v*3)-.142),.09))
        cheek=snowman('face',x,y,z,nx,ny,nz,at,u,v,base,lit,ao)
        return mix(cheek-col(64*peak(v-.147,.044)),c-col(ao*33),ramp(v,.137,.186))
    return base

def blanket(c,snowline,base):
    c=tint(c,[-87,-59,-37],peak(snowline+.008,.046))
    edge=tint(base,[-38,-48,-25],peak(snowline,.018))
    edge=tint(edge,[17,19,17],peak(snowline-.046,.035))
    return mix(c,edge,ramp(snowline,-.006,.007))
def yarn(c,d,t,light,w=.033):
    rr=(d/w)
    twist=repeat(t+rr*.39)
    profile=clamp(.47+.54*cos(twist*tau)-.27*rr)
    C=mix([105,47,32],[255,184,81],profile*.77+.24*light)
    C=tint(C,[40,59,44],peak(rr-.29,.41))
    C=tint(C,[-69,-62,-36],peak(abs(rr)-.95,.22))
    c=tint(c,[-83,-67,-42],peak(rr,.0+1.72))
    return mix(c,C,ramp(abs(rr),1.2,.95))
def hay(key,x,y,z,nx,ny,nz,at,u,v,base,lit,ao):
    j=at[:,0]
    a=arctan2(z-.49,x)
    a=np.where(a>pi*.5,a-tau,a)
    r=hypot(x,z-.49)
    # wavy ribbons following a whirl around the end of the bale
    rad=r+.013*sin(4*a+r*4)+.006*sin(7*a+r*16)
    t=rad*.94+a/tau*.123
    g=noise(10*rad,6*np.cos(a))+noise(4*x+2*z,6*z-2*x)*.42
    lines=sin(t*tau/.123)*.51+.25*sin(t*tau/.0615+.24)+.11*cos(t*tau/.0246)
    strand=noise(t*49,cos(a)*6+sin(a)*6)+.63*noise(t*99,x*14+3*z)
    jag=sin(t*158+12*noise(7*x,11*z))
    glow=clamp(.16+.59*lit-.20*ao+.19*lines+.17*strand+.081*g+.037*jag)
    end=mix([136,56,22],[255,174,29],glow*1.38)
    end=tint(end,[7,66,64],ramp(glow,.65,1.01))
    end=tint(end,[37,36,19],peak(repeat(t/.123+.008),.064))
    end=tint(end,[-82,-60,-23],peak(repeat(t/.123+.296),.083))
    end=tint(end,[-65,-52,-31],peak(r,.078))
    # Individual flyaway stalks swept around the end in short tapered bundles
    for i in range(4):
        th=a+i*2.418
        progress=repeat(th*2.3873+.179*i)
        profile=repeat((rad+.028*progress+progress**2*.047)*22+i*.413+sin(5*a+i)*.15)
        streak=peak(progress,.301)*ramp(r,.08,.22)
        end=tint(end,[-72,-49,-18],peak(profile+.16,.103)*streak)
        end=tint(end,[56,51,25],peak(profile,.11)*streak)
    end=tint(end,[17,18,7],noise(81*rad,5*a))
    # Lapped cut stalks running down the binding
    length=y+.042*sin(4*a)
    B=length+.022*sin(5*a+13*y)+.011*cos(10*a+6*y)+.034*sin(2*a)
    stroke=noise(B*80,cos(a)*5+sin(a)*4)+.49*noise(B*140,a*4)
    bundle=noise(B*14,cos(a)*3+sin(a)*2)+.36*sin(B*67-a*2)
    q=clamp(.226+.54*lit+.22*stroke+.22*bundle-.21*ao)
    C=mix([128,53,24],[252,158,23],q*1.31)
    C=tint(C,[19,64,53],ramp(q,.61,.95))
    C=tint(C,[-64,-39,-13],peak(repeat(B*17),.055))
    C=tint(C,[41,43,22],peak(repeat(B*17-.125),.047))
    edge=abs(y)-.523+.029*sin(9*a)+.016*sin(16*a+.4)
    C=tint(C,[-63,-42,-17],peak(edge+.006,.03))
    C=mix(C,end,ramp(edge,-.017,.024))
    C=yarn(C,abs(y+.018*sin(4*a))-.321,a*11.46,lit,.039)
    C+=col(patina(x+y,z-.49*y))
    drip=.079*sin(y*14+x*8)+.049*cos(y*23-x*15)+.032*sin(8*x+11*y)
    F=z-.884+.052*cos(x*13)-.032*sin(y*14)+drip
    endcap=z-.904+.063*cos(x*9)+.029*sin(18*x)+.068*clamp(cos(x*17+2.3))**4+(abs(y)-.57)*.19
    alpha=ramp(abs(y),.344,.56)
    F=F*(1-alpha)+endcap*alpha
    F=np.maximum(F,z-.966)
    return blanket(C,F,base)

def logs(key,x,y,z,nx,ny,nz,at,u,v,base,lit,ao):
    Z=z/.942
    K=np.array(woodcenters)
    diff=np.hypot(x[:,None]-K[None,:,0],Z[:,None]-K[None,:,1])
    I=diff.argmin(axis=1)
    X=x-K[I,0];H=Z-K[I,1]
    r=hypot(X,H)
    a=arctan2(H,X)
    a=np.where(a>pi*.5,a-tau,a)
    rad=r+.004*sin(a*4+I)+.004*cos(7*a+2*r+I*.5)
    # A lighter band of hard sapwood and several eccentric growth rings
    centerx=X+.019*cos(I*11+2)
    centerz=H+.017*sin(3*I)
    R=hypot(centerx,centerz)+.008*sin(a*3+I)*clamp(r*7)+.004*sin(6*a+20*r)
    ring=repeat(R*(20.5+2*cos(I*2.48))+.109*I+.12*sin(R*41))
    intensity=clamp(.45+.49*lit-.32*ao+.066*noise(X*18,H*21))
    end=mix([187,80,28],[255,191,64],intensity)
    end=tint(end,[-68,-51,-15],peak(ring,.102)+.45*peak(repeat(R*43-.4),.115))
    end=tint(end,[16,26,25],peak(ring+.17,.133))
    end=tint(end,[20,27,23],peak(rad-.178,.022))
    end=tint(end,[-81,-63,-28],peak(rad-.202,.012)+.53*peak(R,.031))
    for j in range(3):
        q=repeat(a/tau-.377*j-.142*I+.009*sin(r*58+I*3))
        crack=peak(q*r,.00092)*ramp(r,.119+.03*sin(I*18+j*7),.193)
        end=tint(end,[-154,-103,-47],crack)
    # long bark flecks
    A=a*3.82+.29*sin(y*11+I)+.17*sin(y*21+a*3)
    bark=mix([72,31,39],[174,80,39],lit)
    bark=tint(bark,[30,14,4],noise(3*A,7*y)+noise(1.3*A,3*y))
    bark=tint(bark,[-52,-33,-14],peak(repeat(A),.123))
    bark=tint(bark,[31,25,18],peak(repeat(A-.17),.123))
    bark=tint(bark,[-68,-47,-23],ramp(rad,.23,.275)+.81*ao)
    bark=tint(bark,[49,31,13],peak(rad-.217,.012)*ramp(abs(y),.318,.379))
    cut=ramp(.207-rad,-.004,.004)*ramp(abs(y),.321,.355)
    C=mix(bark,end,cut)
    C+=col(patina(x+y,z-y))
    # A scalloped blanket over the top row and two smaller pillows on the shoulders
    lip=.71-.044*cos(17*x+.8)-.025*sin(35*x-2*y)-.028*cos(x*42)
    main=Z-lip+.124*ramp(abs(y),.377,.26)
    side=Z-.313+.046*cos(19*y+3*x)+.021*sin(31*y)-.047*ramp(abs(y),.31,.36)
    side=np.minimum(side,abs(x)-.674+.024*cos(y*23))
    snowline=np.maximum(main,side)
    return blanket(C,snowline,base)

def leaf(color,x,y,a,w,h):
    X=(cos(a)*x+sin(a)*y)/w
    H=(cos(a)*y-sin(a)*x)/h
    shape=abs(H)+X**2
    color=tint(color,[-49,-42,-14],peak(shape,.97))
    olive=mix([33,71,41],[139,162,43],.55+.48*H-.15*X)
    olive=tint(olive,[64,60,13],peak(H,.11))
    return mix(color,olive,step(shape-1,.164))
def stamp(color,x,y,scale):
    X=abs(x)/scale;Y=y/scale
    color=flower(color,x,y,scale,.94,.16)
    D=beam(X,Y,1.03,-.63,1.47,.284)
    color=mix(color,[54,77,34],step(D-.048,.034))
    for cx,cy,a in [(1.16,-.68,-.73),(1.64,-.29,.74),(1.18,.05,-.99),(1.54,.55,1.23)]:
        color=leaf(color,X-cx,Y-cy,a,.316,.166)
    return color
def plank(a,b,width,light,offset=0):
    y=(b+offset)/width
    n=np.floor(y)
    y=y%1
    X=a+.121*sin(n*6.79+2.85)
    # Warm knots which pull the grain around them
    R=hypot(X*6,(y-.51)*.86)
    dev=.18*peak(R,.51)*sin(4*(y-.51))
    g=b+width*dev+.008*sin(11*a+7*b)+.006*sin(23*a-16*b)
    lines=noise(a*6,g*97)+.52*noise(a*11,g*187)
    band=noise(a*4,g*28)+.39*sin(g*55)
    val=clamp(.14+.75*light+.08*lines+.12*band+.068*cos(n*143))
    C=mix([98,36,29],[226,123,56],val)
    C=tint(C,[41,47,19],ramp(val,.68,1))
    C=tint(C,[25,16,8],peak(repeat(g*24),.069))
    C=tint(C,[-58,-32,-14],peak(R-.135,.045)+peak(R,.055))
    C=tint(C,[37,29,12],peak(R-.22,.051))
    return C
def boards(C,t,width):
    r=repeat(t/width)*width
    C=tint(C,[-78,-46,-27],peak(r,.0063)+.47*peak(r,.015))
    C=tint(C,[58,39,17],peak(r+.011,.007))
    return C
def oranges(key,x,y,z,nx,ny,nz,at,u,v,base,lit,ao):
    X,Y,j,l=at.T
    l=int(l[0]+.5); barrel=l==2
    cx,cy,w,h,ang,high=market[l]
    if key.startswith('crop'):
        U=X*.813*w;V=Y*.813*h
        if barrel:
            P=np.array([(cos(i*pi/2)*w*.46,sin(i*pi/2)*w*.46) for i in range(4)])
            r=.091
        else:
            P=np.array([(.374*w*a,.364*h*b) for a,b in ((1,1),(-1,1),(-1,-1),(1,-1))])
            r=min(w,h)*.316
        dd=hypot((U[:,None]-P[:,0]),(V[:,None]-P[:,1]))
        i=dd.argmin(axis=1)
        a=(U-P[i,0])/r;b=(V-P[i,1])/r
        R=hypot(a,b)
        diff=np.sort(dd,axis=1)
        q=diff[:,1]-diff[:,0]
        shine=peak(hypot(a+.325,b+.364),.32)
        light=clamp(.81+.12*lit-.13*(a+b)-.22*R-.36*ao+.065*cos(i*13+l)-.41*peak(q,.021))
        C=mix([146,35,14],[255,112,3],light*1.64)
        C=tint(C,[34,73,18],ramp(light,.50,.97))
        C=tint(C,[21,55,65],shine)
        C=tint(C,[17,53,79],peak(hypot(a+.3,b+.42),.13))
        C+=col(patina(x,y)*.8)
        C=tint(C,[-55,-39,-16],peak(R,.146))
        C=mix(C,[83,66,22],step(R-.101,.063))
        sg=np.where(i%2==0,-1,1)
        C=leaf(C,(a-.33*sg)*sg,b+.187,-.43,.491,.292)
        C=tint(C,[25,34,37],specks(U*34,V*34,.23)*peak(R-.65,.46))
        c=clamp((high+.026-z)/.043)
        C=tint(C,[-91,-58,-29],c+.8*peak(R-1.37,.19))
        frosting=(X*.345+Y*.63-.684)*.22+.021*sin(x*31)-.059*ramp(z-high,.013,.068)
        return blanket(C,frosting,base)
    if barrel:
        a=arctan2(Y,X)
        q=(a+pi/2)*.293
        wid=.293*pi/8
        C=plank(z,q,wid,lit)
        C=boards(C,q+wid*.5,wid)
        y1=abs(z-.307)
        C=stamp(C,repeat(q/(.293*pi))*.293*pi,z-.306,.104)
        band=abs(y1-.166)-.038
        B=mix([63,36,46],[128,91,81],lit)
        B=tint(B,[39,37,43],peak(band+.013,.006))
        B=tint(B,[23,24,26],sin(a*16+.4))
        B=tint(B,[-52,-45,-29],peak(band+.004,.003))
        B=rivet(B,repeat(q/(2*wid)-.5)*2*wid,y1-.165,.017)
        C=tint(C,[-59,-39,-17],peak(band-.005,.016))
        C=mix(C,B,step(band,.004))
        lip=clamp((j-4)/2)
        C=tint(C,[27,24,12],peak(j-5,.3))
        C=tint(C,[-55,-42,-29],peak(j-6,.42))
        frost=.033*sin(4*a)+.02*cos(8*a)-.014+.065*sin(a)
    else:
        horizontal=abs(X)<abs(Y)
        U=np.where(horizontal,X*w,Y*h)
        edge=np.where(horizontal,(1-abs(X))*w,(1-abs(Y))*h)
        t=z-.5*high
        D=high-.19
        C=plank(U,t,D/2,lit,.5*D)
        C=boards(C,t,D/2)
        C=stamp(C,U,t,high*.196)
        # horizontal rails and thick vertical cleats with hammered head nails
        R=plank(U,z,high*.32,lit*1.04)
        cut=abs(t)-(.5*high-.103)
        C=tint(C,[-67,-39,-21],peak(cut,.028))
        R=tint(R,[47,32,14],peak(cut-.019,.01))
        R=tint(R,[-47,-34,-17],peak(cut,.011))
        C=mix(C,R,ramp(cut,.005,.013))
        E=plank(z,U,.21,lit*.94+.093)
        E=tint(E,[42,30,17],peak(edge-.067,.01)+peak(edge-.028,.012))
        E=tint(E,[-37,-31,-26],peak(edge-.084,.006))
        E=rivet(E,edge-.064,abs(t)-(.5*high-.055),.014)
        C=tint(C,[-93,-56,-32],peak(edge-.087,.018))
        C=mix(C,E,ramp(edge,.094,.080))
        C=tint(C,[43,36,21],peak(j-4.64,.74))
        C=tint(C,[-42,-37,-23],peak(j-5.98,.25))
        C=boards(C,np.where(abs(X)>abs(Y),X*w,Y*h)+.17,1.23)
        frost=.04*X+.047*Y+.044*cos(x*22-y*12)+.02*sin(x*41)-.010
    C+=col(patina(x+y,z)*.53-41*ao)
    frost+=.051*peak(x+.533,.072)+.035*peak(x-.375,.059)
    return blanket(C,z-high+frost,base)
