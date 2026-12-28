from studio import *
# Bevelled rectangular sections, mapped bottom-left around via top to bottom
perim=[0,.035,.194,.23,.5,.535,.694,.73,1]
def eraserart(u,v):
    a=wrap(2*(u-.115))/.16
    b=wrap(2*(u-.365))/.27
    e=np.minimum(abs(a),abs(b))
    g=gl(b,-.929,.11)+gl(b,.939,.091)+gl(a,.918,.085)+gl(a,-.911,.094)
    q=grad(u,0,.037,.173,.212,.27,.471,.514,.574,.69,.724,.76,1,'aa9190','bcabab','f3efe1','fff9e4','fff9e8','f6f0e5','e5d9cc','ded4d0','a49ba9','867786','a49295','ad9a98')
    q=mul(q,1-.22*gl(v,.056,.033)-.27*gl(v,.641,.02)-.1*gl(v,.956,.03)+.014*worn(u,v))
    q=lit(q,g*.135+.18*gl(v,.92,.027))
    # graphite crumbs on the worn end
    d=sin(360*u+111*v)+cos(287*u-239*v)+sin(579*u+13*v)
    q=mix(q,'5c515d',.57*sm(v,.69,.97)*sm(d,2.19,2.86))
    p=grad(v,.073,.096,.124,.26,.37,.51,.585,.625,'14305a','3e6ce3','194ba3','359cef','5bb5fa','308fe4','2254af','132b60')
    p=mix(p,'fff5d8',band(v,.294,.428))
    for y in [.12,.282,.44,.59]:p=line(p,v-y,.006,u)
    p=mul(p,.41+.55*np.clip(.54+.46*cos((u-.349)*tau),0,1)+.058*cos(4*tau*u))
    p=lit(p,gl(v,.087,.009)*.57+gl(v,.617,.009)*.33+g*.285+gl(abs(b),1.08,.096)*.16)
    p=wings(p,b/.768,(v-.362)/.191,1)
    loz=abs(a)/.318+abs(v-.362)/.06
    p=mix(p,'a95f23',fill(loz-1.12))
    p=mix(p,'ffcb3b',fill(loz-.997))
    p=mix(p,'db2d29',fill(loz-.615))
    p=mix(p,gold(u,v),fill(star((abs(a)-.546)/.114,(v-.362)/.026)))
    p=scuff(p,u,v,.95*gl(e,.87,.15)+gl(v,.61,.029))
    return mix(q,p,band(v,.071,.631))
def rubber(u,v):
    c=grad(v,0,.17,.73,.925,1,'a59192','c8bcbc','ece3df','fff3e5','fdf1d6')
    return lit(mul(c,1-.16*gl(u,.8,.11)*gl(v,.684,.239)+worn(u,v)*.017),gl(abs(u-.5),.453,.038)*.124)
def eraser():
    m=Form('eraser');L=[]
    # Tight sleeve and overhanging right-hand end are a single skin.
    for z,w,h,b,x,sl in [(-3.7,1.62,1.016,.36,0,0),(-3.52,1.785,1.172,.402,0,0),(-3.37,1.79,1.184,.4,0,0),(-3.269,1.882,1.28,.3,0,0),(-3.22,1.91,1.3,.28,0,0),(1.14,1.91,1.3,.28,0,0),(1.23,1.89,1.274,.28,0,0),(1.29,1.79,1.19,.34,0,0),(2.76,1.79,1.19,.394,0,-.087),(3.38,1.68,1.11,.46,-.063,-.257),(3.67,1.37,.862,.5,-.184,-.246)]:
        P=bevelbox(w,h,b)
        if not L:A=P
        L.append(m.loop([(x+i,1.2+j,z+sl*(i*.551+j*.494)) for i,j in P]))
    m.strip(L,tile('sleeve',192,165,eraserart),[0,.027,.058,.074,.093,.608,.63,.648,.838,.933,1],perim)
    k=tile('rubberend',54,36,rubber)
    disc(m,L[0],k,A);disc(m,L[-1],k,P)
    return m

def tubeart(u,v):
    # Soft dents and scraped foil, lettering replaced by the nib drop device
    x=wrap(2*(u-.5))*2
    wrinkle=sin(55*u+v*13)+sin(80*u-8*v)
    dent=(.5*gl(v,.26,.128)+.3*gl(v,.63,.042))*(cos(40*u+v*4)+.7*sin(50*u+12*v))
    q=u+.018*dent+.017*sin(u*tau*4)*sin(19*v)
    s=chrome(q,v*1.6)
    s=mul(s,1+.16*dent+.043*wrinkle-.25*gl(v,.288,.01)-.42*gl(v,.78,.023))
    s=lit(s,.61*gl(v,.079,.012)+.28*gl(v,.683,.009)+.48*gl(v,.731,.014))
    s=mul(s,1-.63*gl(v,.103,.009)-.24*gl(v,.017,.009))
    s=lit(s,.18*cos(tau*u*36)*band(v,.012,.081))
    p=grad(v,.281,.296,.351,.56,.64,.67,'731733','de2e30','ff4432','eb352e','bf192b','511430')
    p=mul(p,.834+.223*cos((q-.441)*tau)+.046*cos(38*q)+dent*.11)
    p=lit(p,.33*gleam(q,v)+.08*gl(q,.398,.1))
    for y in [.321,.622]:p=line(p,v-y,.009,q)
    for y in [.342,.601]:p=line(p,v-y,.0025,q,True)
    # Large cream wings and red paint drop
    p=wings(p,x/.698,(v-.469)/.213,2)
    a=x/.126;b=(v-.468)/.043
    sh=np.maximum(np.hypot(a,np.minimum(0,b+.295))-.71,abs(a)-(.94-b)*.603)
    p=mix(p,'d31d29',fill(sh,.02))
    p=scuff(p,q,v,.64)
    s=mix(s,p,band(v,.286,.653))
    cap=grad(v,.78,.8,.82,.844,.903,.953,.979,1,'110f23','34374e','5e6172','1b2037','3a3f54','292638','697490','242236')
    cap=mul(cap,.7+.41*cos((u-.37)*tau)+.15*sin(u*25))
    cap=lit(cap,.29*gleam(u,v))
    groove=wrap(u*24)
    cap=mul(cap,1-.59*gl(groove,0,.14)*band(v,.849,.961))
    cap=lit(cap,gl(groove,.254,.106)*band(v,.849,.961)*.22)
    cap=line(cap,v-.825,.008,u)
    return mix(s,cap,sm(v,.787,.797))
def paint(u,v):
    a=u+.019*sin(8*v)
    c=grad(v,0,.155,.29,.43,.52,.68,.93,1,'721020','ae1328','ee2427','ff5336','cd141d','e32124','ff5434','ff8861')
    c=mul(c,.81+.215*cos((a-.37)*tau)+.09*cos(a*tau*3-v*6))
    c=lit(c,gl(v,.385,.057)*(.22+gleam(a,v)*.45))
    c=lit(c,spot(a,v,.352,.414,.062,.028,.35)+.85*spot(a,v,.685,.42,.042,.04)+spot(a,v,.29,.8,.033,.11,-.25)+.87*spot(a,v,.68,.86,.051,.023))
    return c
def tube():
    m=Form('tube');L=[];R=ring(10)/[.95105652,1]
    for z,w,h,y,bend,fold in [(-8.2,2.25,.21,1.053,0,1),(-7.13,2.3,.34,1.18,0,1),(-6.99,2.21,.237,1.198,0,1),(-5.51,2.008,.863,1.316,.115,.42),(-4.33,1.94,1.416,1.54,-.03,.04),(-3.3,1.9,1.674,1.703,0,0),(3.93,1.91,1.66,1.71,0,0),(4.36,1.74,1.527,1.713,0,0),(5.41,.834,.778,1.703,0,0),(5.92,.832,.778,1.71,0,0),(6.11,1.15,1.093,1.689,0,0),(7.86,1.07,1.024,1.67,0,0),(8.1,.886,.87,1.66,0,0)]:
        P=R*np.array([w,h])
        P=P*(1+fold*((np.sum(R**8,axis=1)**(-.125)-1)))[:,None]
        if not L:A=P
        L.append(m.loop([(i,y+j+bend*cos(i*3),z+bend*i) for i,j in P]))
    m.strip(L,tile('foil',178,285,tubeart),[0,.084,.108,.2,.265,.31,.67,.701,.758,.786,.82,.961,1])
    disc(m,L[0],end('crimp','a1afc5',20),A);disc(m,L[-1],end('cap','373242',36),P)
    R=ring(11);F=[]
    for r,h,x,z in [(1,0,2.59,8.62),(.949,.274,2.59,8.62),(.78,.477,2.58,8.62),(.38,.73,2.42,8.76),(.142,1.12,2.55,8.92)]:
        pts=[]
        lip=[(2.46,6.1),(1.596,6.443),(1.262,7.564),(.985,8.419),(.232,9.409),(.945,10.418),(2.474,10.897),(3.876,10.611),(4.769,9.721),(4.569,8.347),(3.935,6.803)]
        for a,b in lip:
            pts.append((x+(a-2.59)*r,h,z+(b-8.62)*r))
        F.append(m.loop(pts))
    F.append(m.loop([(2.88,1.3,9.02)]))
    m.strip(F,tile('vermillion',110,62,paint),[0,.17,.391,.63,.91,1])
    m.cap(F[0],end('paintbase','a01727'),.5+R*.5)
    return m
def iron(u,v):
    return grad((.66*u+.3*v+.05*sin(13*v+u))%1,0,.16,.266,.32,.43,.456,.63,.75,.88,.94,1,'4d5773','677391','dee9fc','fffef1','a6adbc','626b80','bccce5','f7eee6','fdfefe','8b8d9d','656578')
def press(u,v):
    x=u*17.16-8.5;y=v*5.5
    top=3.41+.094*x+.27*cos((x-1)*.47)
    h=sm(y,2.1,5.12)
    c=grad(y,0,.13,.244,.421,.793,1.01,1.273,1.578,2.21,3.73,
        '0f1526','383248','121628','292838','414359','666982','29293d','171529','3d3e55','777b93')
    c=lit(c,gl(u,.79,.045)*.192+gl(u,.214,.041)*.165)
    c=lit(c,gl(y,.966,.049)*.33)
    c=line(c,y-.339,.038,u)
    c=mul(c,1-.6*gl(y,1.39,.25))

    m=iron(u,v)
    m=mul(m,.49+.4*sm(y,2.51,1.82))
    m=lit(m,gl(y,1.943,.058)*.39)
    # staple window
    m=mix(m,'1b2037',fill(rect(x-5.98,y-2.24,.676,.177,.126),.024))
    m=lit(m,gl(y,2.066,.041)*gl(x,6.04,.61)*.26)
    c=mix(c,m,sm(x,-3.61,-3.59)*sm(y,1.46,1.5))
    p=grad(y,.99,1.57,2.34,2.687,2.769,2.864,3.653,4.24,5.4,
        '1157a1','1a88d2','1d65a9','103867','33a4ec','2a8ed7','207bc5','419fea','8fe2ff')
    p=mul(p,1+.07*sin(x*1.135)+.135*gl(x,7.361,.44))
    p=lit(p,gl(y,4.243+.086*x,.09)*.29+gl(x,-6.64,.26)*.21)
    p=wings(p,(x-2.22)/3.837,(y-3.77)/1.527)
    p=bolt(p,(x+5.927)/.612,(y-2.667)/.612,slot=False)
    p=scuff(p,u,v,sm(y,3.9,5.1)+gl(y,2.75,.22))
    c=mix(c,p,sm(y,2.685,2.735)+(1-sm(x,-3.922,-3.61))*sm(y,1.6,1.7))
    return c
def pressrim(u,v):
    x=(u-.5)*2
    s=grad(abs(x),0,.55,.666,.741,.86,.982,1,'53b8ff','54baf2','70d2ff','b4f2ff','59bbef','2188c7','1b6bb4')
    s=mul(s,.89+.09*sin(v*21)+.06*cos(v*46))
    s=lit(s,gl(v,.584,.018)*.31+gl(v,.895,.012)*.32+gl(v,.642,.019)*.19)
    s=mix(s,'fff3d0',band(abs(x),.067,.155)*band(v,.565,.916))
    s=scuff(s,u,v,gl(abs(x),.803,.19))
    s=lit(s,gl(v,.656,.019)*gl(abs(x),.77,.106)*.319)
    d=grad(abs(x),0,.55,.68,.742,.9,1,'333849','434458','6e6f83','8a8891','4e5065','262537')
    d=mul(d,.71+.28*sin(39*v))
    d=lit(d,.22*gl(v,.194,.005))
    # brushed stainless steel strike plate with crimp slots
    plate=iron(u,v)
    for a in [-.31,.31]:
        plate=mix(plate,'333346',fill(rect((x-a),48*(v-.274),.195,.086,.067)))
    d=mix(d,plate,fill(rect(x,42*(v-.274),.689,.97,.148)))
    s=mix(d,s,band(v,.538,.955))
    rail=iron(u,v)
    rail=mul(rail,.65+.49*gl(abs(x),.747,.096))
    rail=mul(rail,1-.68*gl(abs(x),.536,.044)-.16*gl(x,0,.29))
    rail=lit(rail,gl(v,.511,.006)*.339)
    return mix(s,rail,band(v,.384,.526))
def stapler():
    m=Form('stapler')
    # One uninterrupted U profile. The crimping shoe recedes under the nose.
    Q=np.array([(-8.5,.34),(-8.04,0),(8.017,0),(8.5,.36),(8.32,1.028),(7.94,1.274),
    (-3.881,1.274),(-4.441,1.518),(-4.731,1.836),(-3.745,1.901),(7.438,1.901),(7.74,2.12),(7.74,2.668),(8.32,2.681),(8.662,2.952),(8.536,4.226),(8.128,4.816),(7.318,5.251),(5.272,5.503),(-.244,5.26),(-3.297,4.98),(-5.705,4.353),(-6.996,3.625),(-7.501,2.828),(-7.376,2.102),(-7.135,1.663),(-6.981,1.327),(-8.003,1.187),(-8.383,.933)])
    T=[0,.015,.169,.185,.215,.231,.346,.36,.371,.391,.491,.504,.523,.539,.557,.591,.613,.638,.678,.762,.816,.859,.894,.92,.948,.961,.97,.981,.992,1]
    # inset bevel along the silhouette from unit normals
    normal=np.roll(Q,-1,axis=0)-Q
    normal=normal[:,::-1]*[-1,1];normal/=np.linalg.norm(normal,axis=1)[:,None]
    e=normal+np.roll(normal,1,axis=0);e/=np.sum(e*normal,axis=1)[:,None]
    a=np.array([.221]*6+[.106]*7+[.228]*13+[.125]*3)
    w=np.array([2.2]*6+[1.865]*3+[1.674]*4+[2.024]*13+[2.15]*3)
    L=[]
    for side,b in [(-1,1),(-1,0),(1,0),(1,1)]:
        pts=Q+e*(b*a)[:,None]
        L.append(m.loop([(side*(ww-aa*b*1.311),y,z) for (z,y),ww,aa in zip(pts,w,a)]))
    k=tile('streamline',88,378,pressrim)
    for i in range(len(Q)):
        j=(i+1)%len(Q)
        for B,C,x,wid in zip(L,L[1:],[0,.155,.845],[.155,.845,1]):
            m.face([B[i],B[j],C[j],C[i]],k,[(x,T[i]),(x,T[i+1]),(wid,T[i+1]),(wid,T[i])])
    for H in (L[0],L[-1]):
        m.cap(H,tile('rivet',253,91,press),(pts+[8.5,0])/[17.162,5.503])
    return m
