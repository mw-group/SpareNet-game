"""Hand-authored colour bake for the twelve tiles. Coordinates follow the relief in terrain.py.
Paint in display RGB, supersample before converting to Blender's scene linear image buffer.
"""
import bpy, numpy as np
from math import pi, sin, cos, radians
import terrain as T

def C(hexstr):
    if isinstance(hexstr,str):
        return np.array(list(bytes.fromhex(hexstr)),np.float32)
    return np.asarray(hexstr,np.float32)
def sat(x): return np.clip(x,0.,1.)
def fade(a,b,x):
    x=sat((x-a)/(b-a))
    return x*x*(3-2*x)
def bell(x):return np.exp(-x*x)
def mix(a,b,t):
    a=C(a)
    return a+(C(b)-a)*np.asarray(t,dtype=np.float32)[...,None]
def add(a,t,c=(1,1,1)):a+=np.asarray(t,dtype=np.float32)[...,None]*C(c)
def ink(a,t,c):a+=(C(c)-a)*np.asarray(t,dtype=np.float32)[...,None]
def xy(x,y,s,t,a=0):
    X=x-s; Y=y-t
    return X*cos(a)+Y*sin(a),Y*cos(a)-X*sin(a)
def box(x,y,w,h,r):
    X=abs(x)-w+r;Y=abs(y)-h+r
    return np.sqrt(np.maximum(0,X)**2+np.maximum(0,Y)**2)+np.minimum(np.maximum(X,Y),0)-r
def noise(x,y,f,seed=0):
    rng=np.random.default_rng(seed)
    z=rng.standard_normal((509,509),dtype=np.float32)
    a=x*f+128; b=y*f+128
    i=np.floor(a).astype(np.int32);j=np.floor(b).astype(np.int32)
    m=fade(0,1,a-i);n=fade(0,1,b-j)
    def q(d,e):return z[(j+e)%509,(i+d)%509]
    return ((1-n)*((1-m)*q(0,0)+m*q(1,0))+n*((1-m)*q(0,1)+m*q(1,1))).astype(np.float32)
def crop(A,x,y,u,v,r,h=None):
    h=h or r
    i,j=np.searchsorted(x[0],[u-r,u+r])
    a,b=np.searchsorted(y[:,0],[v-h,v+h])
    return A[a:b,i:j],x[a:b,i:j]-u,y[a:b,i:j]-v
def dab(A,x,y,u,v,w,h,color,opacity=1,a=0,edge=.22):
    B,X,Y=crop(A,x,y,u,v,max(w,h)*1.5)
    X,Y=xy(X,Y,0,0,a)
    d=((X/w)**2+(Y/h)**2)**.5
    ink(B,fade(1+edge,1-edge,d)*opacity,color)
def flecks(A,x,y,rng,count,c1,c2,r=.005):
    for k in range(count):
        u,v=rng.uniform(-.435,.435,2)
        R=rng.uniform(.0015,r)
        dab(A,x,y,u,v,R*1.25,R*.78,c1 if k%3 else c2,rng.uniform(.22,.7),rng.uniform(-.8,.8))
def glint(A,x,y,u,v,w,h,c,opacity=1):
    B,X,Y=crop(A,x,y,u,v,1.3*max(w,h))
    d=(np.sqrt(abs(X/w))+np.sqrt(abs(Y/h)))**2
    ink(B,fade(1.28,.83,d)*opacity,c)
def bead(A,x,y,u,v,r,dark,bright,hilite='fff9cd'):
    B,X,Y=crop(A,x,y,u,v,2*r)
    U=X/r;V=Y/r
    d=np.hypot(U,V)
    ink(B,bell(np.hypot(U-.1,V+.33)*.85)*.68,dark)
    ink(B,fade(1.17,.88,d),mix(dark,bright,fade(-1,.36,(V-U*.47)-.17*d)))
    ink(B,bell(np.hypot(U+.25,V-.28)*2.3),hilite)
def small_leaf(A,x,y,px,py,l,w,a,shadow,mid,bright,alpha=1,bend=.22):
    B,X,Y=crop(A,x,y,px,py,l*1.38)
    X,Y=xy(X,Y,0,0,a)
    t=X/l; q=(Y-l*bend*t*(1-t))/w
    d=(2*t-1)**2+q*q/(.64+.8*sat(t))
    body=mix(mid,bright,fade(.01,.86,t+.13*q))
    ink(body,bell((q+.16)*4)*.4,mid)
    ink(body,bell((q-.32)*4)*.45,bright)
    ink(B,fade(1.6,.37,d)*alpha*.48,shadow)
    ink(B,fade(1.2,.77,d)*alpha,body)

rim=['abe967','ffdf80','ffbbd6','e0f4ff','c7acfc','b86a3e']
deep=['317250','c07138','bd577b','6798d6','5c419c','713222']
def meadow(A,x,y,j,rng,n,b,br):
    # Broad strokes run diagonally beneath smaller broken areas of turf.
    t=.41+.37*np.sin(21*y-13*x+2*n+.41*b)+.21*b+.12*br
    A[:]=mix(['6fc546','58ba42'][j],['c9f565','b1eb53'][j],fade(-.32,1.37,t))
    add(A,n*5+b*2+br*2,(.9,.66,.48))
    for k in range(300):
        u,v=rng.uniform(-.457,.457,2)
        dab(A,x,y,u,v,rng.uniform(.012,.045),rng.uniform(.002,.008),('387933','f6ff7c')[k%2],rng.uniform(.03,.131),rng.normal(.64,.17),.48)
    for k in range(20):
        u,v=rng.uniform(-.405,.405,2)
        for h in range(-1,2 if k%3 else 1):
            l=rng.uniform(.024,.051)
            small_leaf(A,x,y,u+.006*h,v,l,.0075,1.28-h*.65,'48903e','69ae3b' if k%2 else '8ec63c',
                       'e8ff75' if k%2 else 'b2e944',.73,.4*h)
    flecks(A,x,y,rng,98,'ffffa0','509639',.0042)
    for u,v in ([(-.26,-.195),(.34,.105),(-.085,.32),(.014,-.366)] if j==0 else
                [(-.32,.218),(.105,.273),(.341,-.221),(-.33,-.137)]):
        bead(A,x,y,u,v,.009,'9c8625','ffdc3c')
        bead(A,x,y,u+.021,v-.008,.0055,'878231','ffe352')
    for k,(u,v,a) in enumerate(T.grass[j]):
        W,X,Y=crop(A,x,y,u,v,.20)
        U,V=xy(X,Y,0,0,radians(a))
        ink(W,.56*bell(np.hypot((U-.02)/.107,(V+.012)/.062)),'387539')
        ink(W,.82*bell(np.hypot(U/.075,V/.032)),'20532e')
        ink(W,.88*bell(np.hypot(U/.05,V/.027)),'113f21')
        for l in [-1,0,1]:
            ink(W,.72*bell(np.hypot((U-.042*l)/.024,(V+(.008 if l else -.009))/.020)),'153a28')
        for h in [-1,1]:
            small_leaf(W,X,Y,.026*h,-.007,.063,.012,-.54 if h==1 else -2.5,
                       '396128','3b8a35','bcdb44',.95,.22*h)
    # Ivory wildflower, petals are hand-shaded inside one low relief.
    u,v=T.daisy[j]
    B,X,Y=crop(A,x,y,u,v,.154)
    ink(B,bell(np.hypot((X-.008)/.075,(Y+.018)/.042))*.65,'336528')
    for a,l,w in [(.31,.094,.018),(3.47,.083,.015),(-.84,.065,.014)]:
        small_leaf(B,X,Y,0,0,l,w,a,'29552a','318432','c4ed48',1,.39)
    ink(B,bell(np.hypot(X-.003,Y+.007)/.046)*.93,'635722')
    for i in [1,0,2,4,3]:
        U,V=xy(X,Y,.0,0,2*pi*i/5+1.28)
        d=np.hypot((U-.029)/.028,V/(.015+.006*sat(U/.038)))
        ink(B,fade(1.48,.92,d)*.75,'916129')
        pet=mix('dca862','fffcee',fade(.002,.037,U+(Y-X)*.11))
        add(pet,6*bell(V/.004))
        ink(B,fade(1.07,.93,d),pet)
        ink(B,bell((d-.79)/.16)*fade(.015,.05,U),'ffffff')
    bead(B,X,Y,0,0,.018,'c26b0c','ffca19','fff7a3')
    dab(B,X,Y,-.005,.006,.004,.003,'fff6a3')

def shore(A,x,y,j,rng,n,b,br):
    A[:]=mix(['efb95b','ec9d48'][j],['fff49d','ffdf74'][j],sat(.75+.15*n+.066*b+.065*br))
    add(A,3*br+3*b,(.55,.84,1))
    flecks(A,x,y,rng,390,'fffbd1','ce7f3c',.004)
    for k in range(3):
        w=.32-.024*(k%2)
        t=(x/w+1)*.5
        f=sat(np.sin(pi*sat(t)))**.65
        # Curved crest, lit slip edge with the longer lee side in amber.
        y0=.265-.24*k-.08*j+(.033,.023,.031)[k]*np.sin(pi*(2*t-1)*1.06+.64*k)+.007*np.cos(pi*(2*t-1)*2.15+.85*k)
        d=(y-y0-.0016*br)/(.013+.987*f)
        ink(A,.44*bell((d+.009)/.048)*f,'ce8134')
        ink(A,.62*bell((d+.009)/.014)*f,'c27a38')
        ink(A,.79*bell((d-.019)/.033)*f,'fff7af')
        ink(A,.73*bell((d-.004)/.005)*f,'fffcd6')
        ink(A,.37*bell((d-.063)/.008)*f,'fff7be')
        ink(A,.29*bell((d+.058)/.0085)*f,'e5a342')
    for k in range(12):
        u,v=rng.uniform(-.401,.401,2)
        r=rng.uniform(.003,.009)
        for h in range(3):
            dab(A,x,y,u,v-.003,r,r*.73,'fff7a2',.95)
            dab(A,x,y,u,v,r,r*.73,'cf792f',rng.uniform(.45,.85))
            r*=.7;u+=.02;v+=rng.uniform(-.007,.01)
    u,v=T.stone[j]
    B,X,Y=crop(A,x,y,u,v,.134)
    ink(B,.41*bell(np.hypot((X-.012)/.062,(Y+.012)/.036)),'ad5a2a')
    # A tumbled ochre beach stone with a fine pale inclusion.
    U,V=xy(X,Y,0,0,-.43);U/=.043;V/=.034
    d=np.hypot(U,V)*(1.+.05*np.sin(4*np.arctan2(V,U)+.6))
    ink(B,.62*fade(1.28,.87,d),'8c4626')
    stone=mix('a94e22','ffd180',fade(-1,.44,.65*V-.67*U-.56*d*d+.16))
    ink(stone,.38*bell((U+.27*V-.32+.08*np.sin(V*4))*9),'ffdc95')
    ink(B,fade(1.05,.89,d),stone)
    dab(B,X,Y,-.02,.012,.010,.004,'fff0ae',.78,-.25)
    for u,v,r in [(u+.028,v-.047,.011),(u+.053,v-.035,.007),(u-.052,v-.008,.005)]:
        bead(A,x,y,u,v,r,'b0672e','f7b15a')

def blossom(A,x,y,j,rng,n,b,br):
    A[:]=mix(['f483ad','ef6599'][j],['ffdfeb','ffbed6'][j],sat(.72+.17*n+.039*b+.032*br))
    add(A,(2*br+2*b),(1,.9,.54))
    # Long washes of colour swirl between the fallen petals.
    for k in range(4):
        t=0.23*k-.356+.07*j
        d=y-t-.06*np.sin(6*x+1.3*k)-.011*b
        ink(A,bell(d/.049)*.21,'fff3dc')
        ink(A,bell((d+.044)/.007)*.19,'fff1e2')
    flecks(A,x,y,rng,118,'fff6ce','df5587',.005)
    for k in range(11):
        u,v=rng.uniform(-.399,.399,2)
        B,X,Y=crop(A,x,y,u,v,.082)
        s=rng.uniform(.018,.043)
        r=np.hypot(X,Y)/s
        w=.84+.17*np.cos(5*np.arctan2(Y,X)+k)
        ink(B,.36*fade(1.1,.9,r/w),'fff9ee' if k%2 else 'f385b2')
        ink(B,fade(.24,.13,r)*.26,'fff8df')
    for x0,y0,angle,kind in T.petals[j]:
        B,X,Y=crop(A,x,y,x0,y0,.081)
        U,V=xy(X,Y,0,0,radians(angle)); U=U/.039; V=V/.022
        def shape(u,v):
            return np.sqrt(u*u+(v/(.86+.32*sat(.5+u)))**2)+.31*bell((v-.055)*5)*fade(.45,.81,u)
        d=shape(U,V)
        s,t=xy(X-.003,Y+.008,0,0,radians(angle))
        ink(B,.65*bell(shape(s/.042,t/.025)),'9c2a5b')
        ink(B,.49*fade(1.18,.99,d),'c55274')
        p=mix(['f38ba4','c83469'][kind],['fffaf0','ff93ad'][kind],fade(-.95,.58,U+.39*V))
        add(p,16*bell((V-.32+.08*np.sin(U*3))/.22)-11*bell(V/.15))
        ink(B,fade(1.04,.90,d),p)
        ink(B,.76*bell((d-.80)/.135)*fade(-.4,.35,V+U*.4),['fffffc','ffd0cd'][kind])
        ink(B,.61*bell((V-.06)*12)*bell((U+.44)*3),'fff2bd')
    for k in range(7):
        u,v=rng.uniform(-.4,.4,2)
        bead(A,x,y,u,v,.006,'c55267','ffcd71')
        dab(A,x,y,u+.013,v-.006,.004,.004,'fff3c2')

def starlight(A,x,y,i,j,rng,n,b,br):
    frost=i==3
    if frost:
        A[:]=mix(['8fbdeb','7eb1e6'][j],'fffeff',sat(.79-.12*j+.103*n+.056*b))
        for k in range(4):
            d=y-.22*k+.36-.093*np.sin(4.1*x+1.3*k+j)-.004*br
            p=.6+.33*np.sin(11*x+1.7*k)
            ink(A,bell((d+.031)/.03)*.14*p,'6ca2df')
            ink(A,bell(d/.043)*.75*p,'ffffff')
        flecks(A,x,y,rng,142,'ffffff','a0c5f3',.0053)
    else:
        A[:]=mix(['9464dc','764ac5'][j],['edcbff','d6b0ff'][j],sat(.68+.143*n+.042*b+.025*br))
        # Long arcs of milky lavender, broken by subtle blue and coral eddies.
        for k in range(3):
            d=y-.335*k+.34-.128*np.sin(4.1*x+1.3*k+j)-.024*n-.006*b
            ink(A,bell((d+.042)/.074)*.27,'8d84f2')
            ink(A,bell((d-.025)/.042)*.33,'ffc2ee')
            ink(A,bell(d/.0095)*.17,'ffdafe')
        flecks(A,x,y,rng,177,'ffeacd','9062e0',.0043)
    add(A,br*1.96)
    for k in range(13):
        u,v=rng.uniform(-.401,.401,2)
        r=rng.uniform(.006,.016)
        glint(A,x,y,u,v,r,r*1.27,'ffffff' if frost else 'fff8d5',.83)
        dab(A,x,y,u-.022,v+.009,.004,.004,'ffffff',.72)
    for k,(p,q,w,h,a) in enumerate((T.snow if frost else T.moon)[j]):
        B,X,Y=crop(A,x,y,p,q,1.71*w)
        U,V=xy(X,Y,0,0,a)
        U/=w;V/=h
        d=np.hypot(U,V)
        if frost:
            d*=1+.068*np.cos(np.arctan2(Y,X)*3+k)
            ink(B,.26*bell(np.hypot((U-.22)/1.16,(V+.24)/1.2)),'4784ce')
            ink(B,.42*bell((d-1.01)/.221)*fade(.46,-.72,V-U*.31),'7aa8e4')
            z=mix('9dc4ea','ffffff',fade(-1.24,.32,.72*V-.43*U-.53*d*d+.18))
            ink(B,fade(1.051,.83,d),z)
            ink(B,.66*bell((d-.82)/.23)*fade(-.1,.69,V-.5*U),'ffffff')
            ink(B,.48*bell((d-.99)/.059)*fade(.03,-.67,V-U*.41),'a0c9ff')
            ink(B,.56*bell((d-.73)/.048)*fade(.1,-.49,V-U*.41)*fade(0,-.29,U),'ffffff')
            for u,v,r in ([(-.81,-.64,.010),(-.61,-.77,.006),(.59,.72,.012)] if (j+k)%2 else
                          [(.88,-.48,.014),(.72,-.67,.009),(-1.,.16,.008)]):
                dab(B,X,Y,u*w+.002,v*h-.005,r*1.2,r,'87b5e6',.68)
                dab(B,X,Y,u*w,v*h,r,r*.9,'ffffff')
            for l in range(5):
                u,v=rng.uniform(-.86,.86,2)
                r=rng.uniform(.002,.008)
                dab(B,X,Y,u*w,v*h,r,r*.9,'ffffff',.83)
        else:
            # Plum-coloured lunar blisters in the lilac powder.
            ink(B,.51*bell(np.hypot(U-.11,V+.21)*.93),'563397')
            ink(B,.68*bell((d-1.02)/.12)*fade(.74,-.5,V-U*.46),'7746b7')
            z=mix('5f329e','b88bfa',fade(-1.08,.43,.57*V-.43*U-.88*d*d+.26))
            ink(z,bell(np.hypot((U+.38)*2.3,(V-.38)*3))*.75,'e2beff')
            ink(z,fade(.51,1.05,d)*.43,'773caf')
            ink(B,fade(1.04,.92,d),z)
            ink(B,bell((d-.87)/.048)*.41*fade(.1,.81,U+.84*V),'dfabff')
            features=[[(.35,.33,.201),(.13,.51,.076)], [(-.15,-.38,.135),(.24,.48,.071),(.38,-.2,.06),(-.44,-.29,.07)],[(.45,.032,.12),(-.3,-.28,.065)]]
            for u,v,r in features[(k+j)%3]:
                t=np.hypot(U-u,V-v)
                ink(B,fade(r+.04,r-.01,t)*.75,'d2a0ff')
                ink(B,fade(r+.02,r-.02,np.hypot(U-u,V-v-.038))*.67,'6944ae')
            dab(B,X,Y,-w*.49,h*.43,.011,.005,'ecd4ff',.9,.65)
    for px,py in T.spark[i][j]:
        B,X,Y=crop(A,x,y,px,py,.108)
        U=X/(.020 if frost else .01626)
        V=Y/(.020 if frost else .018)
        d=np.maximum(abs(U),abs(V))+.99*np.minimum(abs(U),abs(V))
        r=np.hypot(U,V)
        ink(B,.55*bell(r*.49),'79c6ff' if frost else 'ffb794')
        glint(B,X,Y,0,0,.068,.078,'67aff7' if frost else 'ffdc79',.71)
        ink(B,.85*fade(1.27,1,d),'5099ff' if frost else 'cb723f')
        core=mix('58a5fa' if frost else 'ffb02e','bfffff' if frost else 'fffbb2',sat(.84*V-.45*U+.5))
        ink(B,fade(1.04,.81,d),core)
        ink(B,bell(r*3.0),'ffffff')
        glint(B,X,Y,0,0,.009,.011,'fffefd')
        for u,v,s in [(.021,.026,.004),(-.027,-.018,.0037)]:
            dab(B,X,Y,u,v,s,s,'65adf4' if frost else 'fff9ba',.94)

def segment(x,y,a,b):
    dx=b[0]-a[0];dy=b[1]-a[1]
    u=x-a[0];v=y-a[1]
    t=sat((u*dx+v*dy)/(dx*dx+dy*dy))
    return np.hypot(u-t*dx,v-t*dy)
def hallmark(A,x,y):
    # A tiny recessed version of the courier's winged envelope stamp.
    B,X,Y=crop(A,x,y,0,0,.134)
    for shift,c,opacity in [(.005,'fff1ac',.85),(0,'ab582a',.76)]:
        U=abs(X);V=Y+shift
        ds=abs(box(U,V,.051,.035,.008))
        ds=np.minimum(ds,segment(U,V,(.049,.027),(.0,-.005)))
        ds=np.minimum(ds,segment(U,V,(.048,-.03),(.016,.003)))
        for k in range(3):
            ds=np.minimum(ds,segment(U,V,(.065,.014-k*.014),(.105-.011*k,.029-.019*k)))
        ink(B,fade(.006,.002,ds)*opacity,c)
def wood(A,x,y,j,rng,n,b,br):
    A[:]=mix('733222','bf6333',sat(.5+.28*n+.21*br))
    for k,(px,py,w,h,a) in enumerate(T.boards):
        u,v=xy(x,y,px,py,a)
        # Carved end splits and bands of growth flowing around a knot.
        K=[(.081,.042),(-.102,-.012),(.042,-.049),(-.055,.055),(.054,-.105)][k]
        if j: K=(-.86*K[0],-K[1])
        U=u-K[0];V=v-K[1]
        scale=[.84,.59,.91,.68,1.][(k+j)%5]
        E=np.hypot(U/(.086*scale),(V+.003*np.sin(40*U))/(.024*scale))
        grain=noise(u*.21,v,42,k+100+j*5)
        silk=noise(u*.122,v,158,k+44)
        f=v+.007*np.sin(17*u+k+v*18)+.008*np.sin(10*u+42*v+1.4*k)+.003*grain
        has_knot=k in ((0,3) if j==0 else (1,2))
        if has_knot:
            f+=np.tanh(V*120)*.015*bell(E*.57)
        else:
            f+=.013*np.sin(12*u+21*v)*bell(E*.52)
        curl=6.28*(f*24+np.sin(44*f+2*k+6*u)*.43+.08*silk)
        narrow=np.sin(curl)*.5+.5
        z=(.74+.063*grain+.012*silk+.049*np.cos(51*f)+.094*np.sin(curl)-.25*narrow**12+.043*br)
        color=[['ffab55','ffe19c','ffc163','f99742','ffe4a7'],['ff9e50','ffcd82','ffa351','f88c40','ffda94']][j][k]
        plank=mix('a54023' if k!=4 else 'ae5a2f',color,z)
        add(plank,14*bell(v/.109)+3*silk,(1,.96,.67))
        if has_knot:
            # Fine nested rings, soft grain highlights and heartwood.
            e=E*(1+.128*np.sin(67*u+32*v+1.3)+.05*grain)
            ink(plank,fade(1.72,.34,e),'d46a2d')
            ink(plank,bell((e-1.21)/.084)*.53,'ffd37f')
            ink(plank,(bell((e-1.09)/.099)+bell((e-.59)/.13))*.58,'9c431f')
            ink(plank,fade(.43,.22,e),'8f3b23')
            ink(plank,bell((e-.75)/.12)*.52,'ffb954')
        # Uneven planed edges, cuts, dents and golden rubbed rims.
        p=noise(u,v*1.4,27,50+k)
        d=-box(u,v,w+.006,h+.006,.032)+.0019*p+.0008*br
        for l in range(3):
            s,t=(rng.choice([-1,1]),rng.uniform(-h*.67,h*.67))
            D=(w-s*u)
            m=rng.uniform(.032,.112)
            split=v-t-.12*D-.002*np.sin(120*u+l)
            c=fade(m,0,D)
            ink(plank,c*bell((split+.003)/.002)*.93,'ffdd86')
            ink(plank,c*bell(split/(.001+c*.003))*.95,'903b22')
        bias=sat(.42+.54*np.where((w-abs(u))<(h-abs(v)),np.sign(u)*(-cos(a)+sin(a)),np.sign(v)*(sin(a)+cos(a))))
        ink(plank,.53*fade(.002,.028,d)*bell((d-.019)/.018)*bias,'ffe19c')
        ink(plank,(.91-.53*bias)*fade(.026,.001,d),'a84120')
        ink(plank,(.70+.21*bias)*bell((d-.017)/.0047)*sat(.83+.24*p),'ffefae')
        ink(plank,.46*fade(.011,.002,d),'69221d')
        ink(A,fade(-.014,.003,d)*.9,'632321')
        ink(A,fade(-.002,.004,d),plank)
        if k<4:
            for s in [-1,1]:
                a1,a2=T.coord(px,py,s*(w-.049),.082*s,a)
                B,X,Y=crop(A,x,y,a1,a2,.039)
                D=np.hypot(X,Y)
                ink(B,bell((D-.017)/.004),'ffcf77')
                ink(B,fade(.019,.013,D),'74321a')
                bead(B,X,Y,0,0,.0118,'994a16','ffc65d')
    hallmark(A,x,y)
def glaze(x,y,i):
    # Continue the painted lighting over the chart boundary around the rim.
    glow=sat(.5-.84*x+.41*y)
    field=np.sin(x*16+y*18)+.52*np.sin(x*44-y*42)
    c=mix(C(rim[i])-C((38,43,30)),C(rim[i])+C((7,4,1)),glow)
    add(c,field*(7 if i==0 else 4),(1,.86,.51))
    return c
def folded_side(u):
    a=np.floor(u)
    d=u-a
    turn=np.minimum(d/.138,1)*pi/2
    run=.788*sat((d-.138)/.862)
    x=.394+.072*np.sin(turn)
    y=-.394-.072*np.cos(turn)+run
    return x*np.cos(a*pi/2)-y*np.sin(a*pi/2),x*np.sin(a*pi/2)+y*np.cos(a*pi/2)
def top(x,y,i,j):
    rng=np.random.default_rng(1147+i*36+j)
    n=noise(x,y,4,13+i+j*8)
    b=noise(x,y,12,61+i+j*2)
    br=noise(x+y,.56*x-.6*y,71,71+i)
    A=np.zeros((*x.shape,3),np.float32)
    if i<3:
        [meadow,shore,blossom][i](A,x,y,j,rng,n,b,br)
    elif i<5:
        starlight(A,x,y,i,j,rng,n,b,br)
    else: wood(A,x,y,j,rng,n,b,br)
    d=-box(x,y,.466,.466,.053 if i==5 else .072)
    l=sat(.5+.99*(y-x))
    if i!=5:
        # The same value is carried across the UV cut on the rolled lip.
        add(A,(5+8*l)*bell((d-.042)/.074)+4*l-5,(1,.93,.69))
        edge=glaze(x,y,i)
        ink(A,.14*fade(.047,0,d),deep[i])
        ink(A,fade(.026,.002,d),edge)
        add(A,(15+15*l+3*b)*bell((d-.017-.001*br)/.014),(1,.91,.69))
        # Scarred highlights, thin and broken where the edge has been rubbed.
        ink(A,(.18+.32*l)*bell((d-.013+.0013*br)/.0048)*sat(.68+.42*b),
            ['fff598','fff9bd','fff4db','ffffff','edd3ff'][i])
        add(A,(9+8*l)*bell((d-.010)/.0046)*sat(.43+.52*b))
        add(A,(1.7*b-2.4*br)*fade(.067,.015,d))
    else:
        ink(A,fade(.012,.001,d),rim[i])
    add(A,1.1*rng.standard_normal(x.shape,dtype=np.float32))
    return A
def side(u,v,i):
    x=u*4
    t=1-v
    rng=np.random.default_rng(118+i)
    n=noise(x,t*.15,8,60+i)
    b=noise(x,t*.15,41,30+i)
    # Eased change of value as the light turns each rounded corner.
    l=.68-.32*np.cos(1.57*(x-.52))
    ground=['3c9555','f39943','e5718e','78b4ed','7951ce','b95a29'][i]
    A=mix(ground,deep[i],fade(.27,.94,t))
    add(A,n*5+b*3)
    if i in (0,2,3):
        # Organic hem, varying lobe width along the rim.
        q=x*[4.75,3,4,4.25][i]+.119*np.sin(x*13)+.075*np.sin(x*19)
        f=.313+.209*np.abs(np.sin(q*pi))**.74+.056*np.sin(x*30)+.02*n
        d=t-f
        if i==0:
            ink(A,.54*fade(.79,.83,t),'789229')
            ink(A,.36*bell((t-.81)/.037),'a0b943')
        if i==2:
            ink(A,.61*bell((t-.68)/.027),'ffb18c')
            ink(A,.52*bell((t-.756)/.023),'ffbc9c')
        if i==3:
            ink(A,.44*bell((t-.74+.043*n)/.041),'a9e8ff')
            for k in range(52):
                a=rng.uniform(0,4)
                h=rng.uniform(.48,.86)
                dab(A,x,v,a,1-h,.009,.049,'ddfbff',.64,.06)
        ink(A,.69*bell((d-.04)/.142),['14442e','','8c315c','436ec0'][i])
        topsoil=mix(rim[i],['558c2c','','db5588','83b4e9'][i],fade(.01,.63,t))
        add(topsoil,5*n+4*b+11*bell((d+.088)/.041))
        ink(topsoil,.35*bell((d+.022)/.034),deep[i])
        ink(A,fade(.021,-.022,d),topsoil)
    if i==1:
        for k in range(3):
            d=t-(.28+.238*k+.031*n+.059*np.sin(12*x+.66*k))
            ink(A,.69*bell((d-.042)/.106),'c56d30')
            ink(A,.69*bell(d/.056),'ffbf63')
        for k in range(125):
            a,h=rng.uniform(0,4),rng.uniform(.28,.82)
            dab(A,x,v,a,1-h,.007,.032,'ffc873' if k%2 else 'af5724',.59)
    if i==4:
        d=t-.49-.066*np.sin(13*x+.7)-.107*np.sin(6.28*x)
        ink(A,.47*bell((d-.035)/.148),'532b92')
        ink(A,.52*bell(d/.048),'c889fc')
        for k in range(34):
            a,h=rng.uniform(0,4),rng.uniform(.31,.79)
            dab(A,x,v,a,1-h,.006,.036,'ffdcaa',.9)
            if k%3==0:glint(A,x,v,a,1-h,.021,.135,'ffeebd',.87)
    if i==5:
        s=44*t+1.6*n+.8*b+.52*np.sin(x*6)
        add(A,10*np.sin(s)+8*np.sin(s*2.23)+9*noise(x,.6*t,18,199))
        ink(A,bell((t-.235)/.064),'783021')
        ink(A,bell((t-.31)/.035)*.85,'f7973f')
        ink(A,bell((t-.79)/.047)*.75,'f4a150')
        ink(A,bell((t-.73)/.038)*.55,'732c1c')
    if i!=5:
        X,Y=folded_side(x)
        ink(A,fade(.394,-.028,t),glaze(X,Y,i))
        add(A,-15*fade(.0,.26,t)+6*bell((t-.38)/.112)+2*b+2*n)
    else:
        ink(A,fade(.226,0,t),C(rim[i])-7)
    add(A,(l-.71)*54*fade(0,.23,t),(1,.95,.85))
    ink(A,fade(.77,1,t)*.81,deep[i])
    add(A,-22*fade(.85,1,t)-7*bell((t-.18)/.124))
    # Match the hem across the single longitudinal UV cut.
    length=int(A.shape[1]*.019)
    b=fade(1,0,np.arange(length,dtype=np.float32)/length)
    avg=.5*(A[:,0:1,:]+A[:,-1:,:])
    ink(A[:,:length],b,avg)
    ink(A[:,-length:],b[::-1],avg)
    return A
def sole(u,v,i):
    d=np.minimum(.5-abs(u-.5),.5-abs(v-.5))
    A=mix(C(deep[i])-19,C(deep[i])*.68,fade(.01,.33,d))
    add(A,4*noise(u,v,10,334))
    return A
def leaf(u,t,k):
    w=u*4
    q=np.minimum(w,4-w)
    h=t+.036*np.sin(4*w+k)+.038*np.abs(w-2)
    leaf=mix('123e2a','75bc26',fade(.04,.76,h))
    ink(leaf,fade(.41,.99,h),['deed4d','ffeb53','d6f044'][k%3])
    add(leaf,(23*np.sin(pi*q)+6*np.sin(4.5*pi*q)+4*np.cos(7*q+1.6*t))*fade(.06,.32,t),(1,1,.7))
    ink(leaf,.79*bell((q-.91)/.123)*fade(.18,.79,t),'efff68')
    ink(leaf,.64*bell((q-1.38)/.23)*bell((t-.41)/.3),'1f6424')
    ink(leaf,.46*bell((q-.091)/.14)*fade(.18,.8,t),'d1ef5f')
    ink(leaf,.36*fade(2,2.5,w)*fade(.96,.29,h),'1e673c')
    ink(leaf,.63*fade(.84,1.03,t),'fff471')
    return leaf
def bake(path,S=3):
    size=1024
    atlas=np.zeros((size,size,4),np.float32)
    atlas[:,:,3]=1
    def tile(rect,fun,*a):
        x0,y0,w,h=rect
        x,y=np.meshgrid((np.arange(w*S,dtype=np.float32)+.5)/(w*S),(np.arange(h*S,dtype=np.float32)+.5)/(h*S))
        if fun==top: x=(x-.5)*.932;y=(y-.5)*.932
        patch=fun(x,y,*a)
        patch=patch.reshape(h,S,w,S,3).mean(axis=(1,3))
        atlas[y0-5:y0+h+5,x0-5:x0+w+5,:3]=np.pad(patch,((5,5),(5,5),(0,0)),mode='edge')
    for k in range(12):
        tile(T.top_rect(k),top,k//2,k%2)
    for k in range(6):
        tile(T.side_rect(k),side,k)
        tile(T.bottom_rect(k),sole,k)
    for k in range(9):tile(T.leaf_rect(k),leaf,k)
    # Fill residual gutters from the nearest island border.
    for _ in range(9):
        for axis,d in ((1,1),(1,-1),(0,1),(0,-1)):
            black=(atlas[:,:,0]==0)
            atlas[black]=np.roll(atlas,d,axis=axis)[black]
    rgb=sat(atlas[:,:,:3]/255.)
    atlas[:,:,:3]=np.where(rgb>.04045,((rgb+.055)/1.055)**2.4,rgb/12.92)
    img=bpy.data.images.new('Town',size,size,alpha=False,float_buffer=True)
    img.pixels.foreach_set(atlas.ravel())
    img.update()
    cfg=bpy.context.scene.render.image_settings
    cfg.file_format='JPEG'; cfg.color_mode='RGB';cfg.quality=98
    img.save_render(str(path),scene=bpy.context.scene)
    bpy.data.images.remove(img)
