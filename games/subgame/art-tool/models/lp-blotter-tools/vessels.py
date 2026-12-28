from studio import *
def inkmask(c,u,v):
    x=(u-.5)/.134;y=(v-.279)/.184
    d=np.minimum(rect(x,y,1,.756,.23),np.hypot(x,y+.033)-.956)
    c=mix(c,'110e2e',fill(d-.058,.048)*.87)
    c=mix(c,gold(u*2.1,v),fill(d-.022))
    c=mix(c,'853a15',fill(d+.043))
    c=mix(c,mul('fff1c6',.944+.06*y+.042*cos(7*x)),fill(d+.072))
    blue='14295b'
    a=abs(x)
    # heraldic steel nib
    sh=np.maximum(a-np.interp(y,[-.25,.16,.43,.47],[0,.245,.161,.161]),np.maximum(-.241-y,y-.47))
    sh=np.maximum(sh,np.minimum(.012-a,.098-y))
    sh=np.maximum(sh,.055-np.hypot(x,y-.125))
    sh=np.minimum(sh,rect(x,y-.55,.2,.053,.012))
    c=mix(c,blue,fill(sh))
    c=mix(c,'3e529a',fill(sh)*sm(x,0,.025)*.73)
    sh=np.maximum(np.hypot(x,np.minimum(0,y+.468))-.091,a-(y+.28)*(-.48))
    c=mix(c,'cb2430',fill(sh))
    c=lit(c,spot(x,y,-.041,-.45,.016,.046,-.4)*.69)
    for i in range(3):
        q=y+.14+i*.141
        c=mix(c,blue,fill(np.maximum(abs(q)-.046,np.maximum(.29-a-.056*i+.37*q,a-.797+i*.122-.6*q))))
    c=mix(c,'d6871a',fill(star((a-.591)/.126,(y-.23)/.20)))
    return c
def ink(u,v):
    c=grad(v,0,.035,.082,.116,.20,.355,.438,.49,.52,.562,.62,.655,.685,.731,.78,
        '131333','2032af','426cf4','202487','2443ca','213caa','132467','202c97','3c5de2','0d1754','293bb3','416bfa','1d2586','0e1538','141638')
    # cobalt glass. Bent softbox streaks and a blue kick just above the foot
    w=u+.009*sin(9*v)+.013*gl(v,.535,.028)-.005*gl(v,.079,.025)
    hi=gl(w,.341,.027)+gl(w,.653,.013)*.8+.72*gl(w,.139,.024)+gl(w,.86,.027)
    q=wrap(u+.007*sin(v*19))
    c=lit(c,(gl(q,0,.09)*.40+hi*.50+gl(w,.588,.05)*.6)*gl(v,.18,.146),'126afe')
    c=lit(c,gl(.027-abs(q),0,.13)*.33*gl(v,.22,.17),'006cff')
    c=mul(c,1-.21*gl(v,.39,.089)+.076*cos(8*tau*u))
    c=lit(c,(.22+.87*gl(v,.47,.049)+.82*gl(v,.637,.045)+.4*gl(v,.085,.034))*hi,'acdfff')
    c=lit(c,(.21+hi)*(.76*gl(v,.48,.009)+.65*gl(v,.636,.009)+.45*gl(v,.081,.007)+.37*gl(v,.715,.006)))
    c=lit(c,(gl(w,.325,.006)+gl(w,.12,.006)+gl(w,.877,.006)+gl(w,.663,.005))*(.68*gl(v,.405,.125)+.62*gl(v,.623,.075)))
    side=sm(abs(u-.5),.385,.35)
    for h,s in [(.29,.011),(.322,.006)]:
        c=mix(c,line(c,v-h,s,u),side)
    c=inkmask(c,u,v)
    # cap
    cap=mul('32324b',.47+.72*gleam(u,v)+.27*cos(6*tau*u)+.34*sm(v,.822,.98))
    ridge=wrap(u*42)
    mask=band(v,.831,.952,.015)*(1-band(u,.45,.55,.009))
    cap=mul(cap,1-.6*gl(ridge,0,.11)*mask)
    cap=lit(cap,mask*gl(ridge,.23,.104)*(.082+.3*gleam(u,v)))
    cap=lit(cap,gl(v,.965,.009)*(.37+.81*gleam(u,v))+.14*gl(v,.823,.006)+.15*gleam(u,v))
    cap=mix(cap,gold(u,v),fill(star((u-.5)/.03,(v-.89)/.06)))
    c=mix(c,cap,sm(v,.762,.77))
    c=line(c,v-.826,.017,u)
    return scuff(c,u,v,gl(v,.484,.022)+gl(v,.96,.03)+gl(v,.08,.021))
def topcap(u,v):
    x=u-.5;y=v-.5;r=np.hypot(x,y)
    c=grad(r,0,.32,.36,.395,.443,.47,.5,'474962','24263c','19172d','76758b','393b51','27253a','9a9bb1')
    c=line(c,r-.366,.008,u)
    c=lit(c,gl(u-v,.22,.21)*.13)
    return wings(c,x/.286,y/.33,1)
def inkwell():
    m=Form('inkwell');R=ring(16)
    L=[]
    for y,r,b in [(0,4.64,1),(.73,5.1,1),(5.46,4.93,1),(6.1,4.54,1),(6.52,3.78,.84),(7.47,3.48,.71),(8.14,2.44,0),(8.85,2.35,0),(8.94,2.94,0),(10.91,2.94,0)]:
        q=R.copy();q*=1+b*((np.sum(q**4,axis=1)**(-.25)-1)*.91)[:,None]
        L.append(yloop(m,q*r,y))
    m.strip(L,tile('cobalt',398,218,ink),[0,.081,.449,.492,.552,.627,.683,.754,.811,1])
    # shallow lid crown
    T=yloop(m,R*2.54,11.3)
    k=tile('lid',80,80,topcap)
    for i in range(16):
        j=(i+1)%16
        m.face([L[-1][i],L[-1][j],T[j],T[i]],k,.5+np.array([R[i]*.5,R[j]*.5,R[j]*.414,R[i]*.414]))
    m.face(T,k,.5+R*.414)
    disc(m,L[0],end('inkbase','191956',34),R)
    return m

def paper(u,v):
    # printed paper inside the spool
    c=grad(v,0,.055,.15,.52,.89,.97,1,'edd9b1','a98972','b79872','e1c49b','c8a77e','8f705a','f8e6c1')
    c=mul(c,.95-.1*cos((u-.17)*tau)+.068*sin(u*31)+worn(u,v)*.036)
    x=abs(wrap(u*5));y=v-.493
    d=x+.49*abs(y)-.108
    for i in range(2):
        h=y-.073+i*.145
        d=np.minimum(d,np.maximum(abs(h)-.049,np.maximum(.134-.017*i-x,x-.351+.049*i-h*.256)))
    c=mix(c,'874220',.502*fill(d,.009))
    for g in [.185,.8]:c=mix(c,'863c1d',gl(v,g,.014)*.69)
    return lit(c,gl(wrap(u-v*.072-.32),0,.003)*.23)
def tapeart(u,v,yellow):
    base='ffae20' if yellow else '46b7ae'
    p=gleam(u,v)
    side=mul(base,.75+.16*cos((u-.24)*tau)+.13*cos(u*tau*3)+.11*sin(tau*u*5))
    side=lit(side,.52*p+.11*gl(v,.45,.115),'fff1bb' if yellow else 'b4ffff')
    side=mul(side,1-.14*gl(v,.35,.032)-.19*gl(v,.65,.037))
    side=lit(side,(.48*gl(abs(v-.5),.135,.006)+.24*gl(abs(v-.5),.151,.008))*(p+.32))
    if yellow:
        # nine cream spots, following the original spacing
        x=wrap(u*9-.5)*3.48;y=(v-.5)*10.45
        d=np.hypot(x,y)
        side=mix(side,'bb6414',fill(d-.831,.05)*.62)
        side=mix(side,mul('fff5d8',.93+.13*gleam(u,v)+.08*sin(u*tau*3)),fill(d-.779,.023))
    q=wrap(u-.778-.006*sin(119*v)-.03*(v-.45))
    side=mul(side,1-.43*gl(q,-.004,.004))
    side=lit(side,.39*gl(q,.001,.003))
    # wound edges and pale kraft paper lip
    t=np.minimum(v,1-v)/.34
    face=mul(base,.88+.13*cos(u*6*tau)+.055*sin(u*18+v*2))
    face=lit(face,.105+gl(t,.62,.33)*.09)
    face=mul(face,1-.155*pulse(t*13.7+u)*band(t,.325,.967)-.072*sin(64*t+41*u))
    face=lit(face,.18*gl(t,.93,.032)+(.58*gl(t,.963,.018)+.26)*p)
    face=mul(face,1-.43*gl(t,.271,.036)-.23*gl(t,1,.028))
    c=grad(t,0,.046,.113,.196,.207,.253,.29,'78553f','e3b987','fff9dc','f7e8c2','b5956a','9c7353','573c33')
    face=mix(face,mul(c,.95+.094*sin(u*tau*3)),sm(t,.29,.278))
    return scuff(mix(face,side,sm(t,.994,1.012)),u,v,gl(t,.98,.16),.65)
def spool(up):
    m=Form('tapeup' if up else 'tape')
    R=ring(30 if up else 28)
    p=[(3.17,-1.53),(3.27,-1.7),(3.56,-1.7),(3.66,-1.58),(4.87,-1.58),(5,-1.45),(5,1.45),(4.87,1.58),(3.66,1.58),(3.56,1.7),(3.27,1.7),(3.17,1.53)]
    vs=[0,.027,.069,.094,.311,.346,.654,.689,.906,.931,.973,1]
    if not up:
        for i in (8,3):p.pop(i);vs.pop(i)
    def loop(r,y):
        return zloop(m,R*r,y,y=5) if up else yloop(m,R*r,y+1.6)
    L=[loop(*a) for a in p]
    m.strip(L,tile(m.n,322,111,lambda u,v:tapeart(u,v,up)),vs)
    m.join(L[-1],L[0],tile('kraft',217,38,paper),0,1)
    return m
