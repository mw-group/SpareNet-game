import numpy as np
from math import pi
from numpy import sin,cos,sqrt,exp,maximum as mx,minimum as mn,abs,hypot
sat=lambda x:np.clip(x,0,1)
def col(h):
    return np.array(list(bytes.fromhex(h)),np.float32)
def mix(a,b,k):
    return a+(b-a)*np.asarray(k,np.float32)[...,None]
def step(x,w=.008):return sat(.5+.5*x/w)
def line(d,w=.01,aa=.007):return step(w-abs(d),aa)
def gauss(x,s):return exp(-mn(12,abs(x/s))**2)
def tile(x,size):return abs((x+size*.5)%size-size*.5)
def smooth(x):
    y=sat(x)
    return y*y*(3-2*y)
def grad(x,p):
    u,c=zip(*p)
    c=np.array([col(s) for s in c])
    return np.stack([np.interp(x,u,h) for h in c.T],-1).astype(np.float32)
def box(x,y,w,h,r):
    a,b=abs(x)-w+r,abs(y)-h+r
    return mn(mx(a,b),0)+hypot(mx(a,0),mx(b,0))-r
def smax(a,b,k=.07):
    h=sat(.5+.5*(a-b)/k)
    return a*h+b*(1-h)+k*h*(1-h)
def dark(C,a):return C*(1-a[...,None])
def add(C,a,c='ffefce'):return C+np.asarray(a[...,None])*col(c)
def nearest(u,centers):
    d=u-centers[0]
    for t in centers[1:]:d=np.where(abs(u-t)<abs(d),u-t,d)
    return d
def seam(C,d,vis=1,w=.008):
    C=dark(C,vis*(.34*line(d,w,.008)+.115*gauss(d,.029)))
    return add(C,vis*.162*gauss(d-.019,.011))
def rivet(C,d,g,vis=1):
    a=hypot(d,g)
    C=dark(C,vis*(.43*line(a,.014)+.13*gauss(a,.025)))
    return add(C,vis*.52*gauss(hypot(d-.005,g+.009),.009))
def joint(C,d,g,vis=1,spacing=.169,width=.008):
    return rivet(seam(C,d,vis,width),d+.046,tile(g,spacing),vis)
def hinge(C,d,k):
    C=dark(C,.30*gauss(d,.039)*k)
    C=seam(C,d,k*1.33,.015)
    return add(C,.21*gauss(d-.056,.031)*k)
def hatch(C,u,v,w,h,r,vis=1):
    d=box(u,v,w,h,r)
    C=seam(C,d,vis*1.4,.01)
    C=rivet(C,abs(u)-w+.06,abs(v)-h+.055,vis)
    return dark(C,.092*step(-d)*vis)
def hash2(a,b):
    i=(a.astype(np.int32)*134775813 + b.astype(np.int32)*8191)
    i=(i^(i>>13))*1274126177
    return ((i^(i>>16))&65535).astype('f')/32768-1
def noise(a,b):
    x,y=np.floor(a),np.floor(b)
    f,g=smooth(a-x),smooth(b-y)
    return (1-f)*((1-g)*hash2(x,y)+g*hash2(x,y+1))+f*((1-g)*hash2(x+1,y)+g*hash2(x+1,y+1))
def brush(u,v):
    w=v+.009*noise(u*4,v*4)+.003*sin(7*u+v*3)
    return (noise(u*1.96,w*3)*2.2+noise(u*5,w*14)*2.4+noise(u*6,w*65)*3.55+
            noise(u*35,w*35)*2.51+noise(u*109,w*83)*2.15)
def badge(C,u,v,R):
    # Circular club roundel and the flying letter. v points up.
    ok=(abs(u)<R+.03)&(abs(v)<R+.03)
    R=np.broadcast_to(R,u.shape)[ok];x=abs(u[ok])/R;y=v[ok]/R;r=hypot(x,y)
    aa=.006/R
    ink=col('102e3c')
    paper=col('fff3d2')
    darkblue=col('105064')
    d=mix(darkblue,col('29717c'),.45+.52*y)
    d=mix(d,col('f3ca77'),line(r-.927,.013,aa)*.87)
    # three flight feathers
    for i in range(3):
        h=y+.047-.146*i-.24*(x-.39)**2-.113*(x-.39)
        h=h-.1*i*(x-.39)
        w=.674+.05*i
        edge=mx(.28-x,mx(abs(h)-.062,(x-w)-.55*h))
        d=mix(d,ink,step(.025-edge,aa))
        d=mix(d,paper,step(-edge,aa))
    # raised paper envelope and flap
    v=y+.039
    b=box(x,v,.44,.301,.033)
    d=mix(d,ink,step(.038-b,aa))
    letter=mix(col('f7dfaf'),paper,.92-.37*x-.17*y)
    letter=mix(letter,ink,step(-v-.05,aa)*line(v-.074+.81*x,.014,aa))
    letter=mix(letter,ink,line(v+.074-.814*x,.024,aa))
    d=mix(d,letter,step(-b,aa))
    seal=hypot(x,v+.049)
    d=mix(d,col('822929'),step(.119-seal,aa))
    d=mix(d,col('ed4527'),step(.089-seal,aa))
    d=add(d,.68*gauss(hypot(x,v+.011),.034))
    C[ok]=mix(C[ok],d,step(1-r,aa))
    return C
def sky(u,v,k):
    # painted reflections, from warm sea mist to the deep upper corners of the glass
    G=grad(v,[(-.1,'142b49'),(.20,'356698'),(.43,'3d8db8'),(.74,'225d94'),(1.07,'101e42')])
    x=u+.10*sin(4.1*k)-.062*v+.025*cos(v*4)
    v=v-(.205*gauss(x-.74,.19)*(.65+.46*cos(k*5.9))+.034*cos(x*14+k))
    for h,circles in enumerate([[(.68,.27,.206),(.34,.26,.12),(.49,.30,.17),(.88,.3,.131),(.1,.3,.077)],
                               [(.06,.10,.226),(.263,.20,.157),(.37,.155,.09),(.43,.18,.082),(.77,.137,.128),(.949,.12,.234)]]):
        d=2
        for a,b,r in circles:
            d=mn(d,hypot((x-a)*1.35,v-b)-r)
        d+=.011*noise(u*21,v*13)
        sky=mix(col('769ace'),col('fff9db'),sat(.47+d*4+v*.93))
        G=mix(G,sky,step(-d,.026)*sat(v*3.35)*(1 if h else .91))
    v=v+(.205*gauss(x-.74,.19)*(.65+.46*cos(k*5.9))+.034*cos(x*14+k))
    G=add(G,.08*gauss(v-.52-.08*sin(2*k),.18))
    d=u-.227*v-.11-.052*sin(k*3.77)
    G=add(G,gauss(v-.62,.33)*(.20*gauss(d,.19)+.48*gauss(d,.048)+.26*gauss(d-.09,.017)),'c1fcff')
    G=add(G,.73*gauss(d,.042)*gauss(v-.843,.087),'fffdec')
    G=add(G,.28*gauss(v-.13,.028)*gauss(u-.65,.18),'a1deff')
    return G
def window(C,d,u,v,k,bolts,scale,occ):
    # signed distance from the glass. Distinct, hand-highlighted brass, seal and recess
    m=d<.16
    if not m.any():return C
    a=d[m];x=u[m];y=v[m]
    r=a/scale
    light=sat(.25+.45*y+.22*sin(x*9+y*6))
    brass=mix(col('97501e'),col('ffce68'),light)
    brass=add(brass,.46*gauss(r-.055,.012)*(.3+.78*light))
    pane=sky(x,y,k[m])
    pane=mix(pane,col('13223c'),.74*gauss(r,.047))
    pane=add(pane,.39*gauss(r+.036,.011)*sat(.95-.7*y),'b9eaff')
    ring=mix(col('3f231d'),brass,step(.071-r))
    ring=mix(ring,col('1b2233'),step(.021-r))
    ring=add(ring,gauss(r-.044,.019)*.54*bolts[m])
    ring=mix(ring,pane,step(-r))
    W=add(C[m],.27*gauss(r-.106,.016))
    W=dark(W,.26*gauss(r-.078,.038))
    C[m]=mix(W,ring*(1-occ[m]*.28)[:,None],step(.086-r))
    return C
def cabin(C,x,y,z,B,ao,X):
    # Four brass portholes
    h=nearest(y,[-1.195,-.25,.695,1.64])
    v=z-(.529+.118*smooth((y-.58)/1.62))
    d=hypot(h,v)-.217
    C=window(C,d,h/.434+.5,v/.434+.5,y-h,tile(np.arctan2(h,v),pi/4)<.062,.93,ao)
    # wraparound windscreen
    low=smax((.512-z+.028*x)*1.25,-3.363-y,.11)
    upper=smax((z-1.321+.164*x*x)*1.22,y+2.096+.487*(z-.53),.229)
    d=smax(smax(upper,low,.17),.069-x,.157)
    d=mx(d,-z)
    u=(x+.59*mx(0,y+2.93))/1.468
    v=(z-.474)/(.885-.166*x*x)
    bolt=mn(tile(x-.025,.163),tile(y-.01,.155))
    C=window(C,d,u,v,1.07+.585*(X<0),bolt<.009,1,ao)
    # Dorsal mail compartment light
    w=.437-.111*(y-2.636)
    d=mx(box(X,y-2.652,w,.315,.155),.75-z)
    C=window(C,d,X/.84+.5,(2.65-y)/.68+.5,0*y+.75,tile(X,.146)<.008,.952,ao)
    return C
def radial(C,x,z,r,a,nz):
    # radial cylinder heads with cooling fins, chrome push rods, little bronze crankcase
    q=np.arctan2(x-2.7,z-1.24)
    h=(q+pi/9)%(pi/4.5)-pi/9
    u=sin(h)*r;v=cos(h)*r
    bed=mix(col('170f1a'),col('433038'),sat(.45-.65*cos(q)))
    rib=sat((v-.207)*18)*sat((.43-v)*22)
    cooling=.5+.5*cos(184*v)
    cylinder=grad(u,[(-.098,'241c24'),(-.068,'57444a'),(-.04,'b4a397'),(-.01,'605655'),(.07,'191a22')])
    cylinder=dark(cylinder,.65*(1-cooling))
    bed=mix(bed,cylinder,rib*step(.083-abs(u)))
    rod=u+.045+.124*(v-.336)
    bed=add(bed,rib*(.38*line(rod,.015)+.43*line(rod+.008,.006)))
    bed=add(bed,gauss(v-.394,.02)*gauss(u,.068)*.39)
    bed=add(bed,line(r-.221,.01)*.42)
    bed=dark(bed,.76*gauss(r-.438,.027))
    # bright metal
    glint=gauss(cos(q)-.56,.14)+.39*gauss(cos(q)+.94,.13)
    rim=mix(col('9f4f1e'),col('ffce65'),sat(.35+.44*cos(q)+.26*glint))
    rim=add(rim,.31*gauss(a-5.87,.32)+.22*glint)
    rim=dark(rim,.68*gauss(a-4.73,.27))
    rim=dark(rim,.39*gauss(a-6.34,.068))
    rim=mix(rim,C,sat((a-6.65)*2.8))
    C=mix(bed,rim,step(a-4.46,.11))
    spinner=mix(col('93481c'),col('ffcc67'),sat(.44+.52*nz))
    spinner=add(spinner,.54*gauss(cos(q)-.55,.14)+.14*gauss(a-.66,.87))
    spinner=dark(spinner,.41*gauss(a-2.58,.109))
    spinner=add(spinner,.27*gauss(a-2.424,.117))
    return mix(C,spinner,step(3.013-a,.021))
