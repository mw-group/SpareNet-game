from studio import *
colors=['f84939','ffb51b','28b876','9260d6','2b8beb']
def grain(u,v):
    x=tau*(u+.007*sin(9*v+tau*4*u)+.003*sin(16*v+tau*7*u))
    return (.065*sin(22*x)+.032*sin(43*x+1.2)+.024*sin(95*x)+.029*worn(u,v)+.063*sin(x*6+.61))
def lead(u,v,i,short):
    a=wrap(u*6+.5)*2
    c=mul(colors[i],.68+.30*cos(tau*(u-.43))+.10*cos(tau*u*3))
    c=lit(c,.28*gl(abs(a),.91,.073)+.105*gl(abs(a),.82,.073)+.37*gl(u,.399,.068)+.12*gl(u,.728,.031))
    c=lit(c,gl(a,-.72,.014)*.38+gl(a,.64,.018)*.16)
    c=mul(c,1+.17*grain(u,v))
    if short:
        c=mul(c,.56+.45*sm(v,.19,.455))
        c=line(c,v-.473,.008,u)
        c=line(c,v-.493,.004,u,True)
    else:
        c=mul(c,1-.31*gl(v,0,.037))
        c=line(c,v-.042,.008,u)
        c=line(c,v-.066,.003,u,True)
        # every other facet has a foil maker's stamp
        x=wrap(3*u-.25)/.18
        y=(v-.32)/.12
        c=wings(c,y,x,2)
        c=mix(c,'fff4b2',fill(star((v-.481)/.024,x/.43)))
        c=mix(c,'fff6bf',band(v,.531,.667)*fill(abs(x)-.072))
    d=v-(.726 if short else .686)-.028*(a*a-.5)-.006*worn(u,v)
    w=grad(v,.65,.736,.86,1,'ad5526','e99950','ffde97','f8b669')
    w=mul(w,(1+grain(u,v))*(.85+.182*cos((u-.4)*tau)+.129*gl(abs(a),.82,.18)))
    w=lit(w,.34*gl(d,.014,.008))
    c=mix(c,w,sm(d,-.003,.004))
    c=mul(c,1-.32*gl(d,-.004,.006))
    l=mul(colors[i],.67+.22*cos((u-.42)*tau)+.13*cos(a*2.4))
    l=lit(l,.7*gl(u,.367,.044)+.24*gl(u,.692,.074)+.5*gl(v,.993,.017))
    d=v-.912+.004*sin(u*18.85)
    c=mix(c,l,sm(d,0,.005))
    return scuff(c,u,v,gl(d,-.22,.041)+.38*gl(abs(a),.85,.18))
def tail(u,v):
    c=grad(v,0,.072,.176,.387,.456,.483,.54,.915,1,'c3545d','ffd7bf','ffafa4','f58182','b84d58','702e3e','37394a','b1b8c1','37384c')
    c=mul(c,.81+.19*cos((u-.38)*tau)+.04*worn(u,v))
    c=lit(c,.28*gleam(u,v))
    s=chrome(u,v*.6)
    for y in [.56,.625,.81,.875,.966]:
        s=mul(s,1-.59*gl(v,y,.012))
        s=lit(s,.44*gl(v,y+.019,.011))
    s=mul(s,1-.59*gl(wrap(u*18),0,.081)*band(v,.668,.77,.009))
    s=line(s,v-.718,.023,u)
    return mix(c,s,sm(v,.47,.49))
def pencil(i):
    m=Form('pencil2' if i else 'pencil')
    a=tau*(np.repeat(np.arange(6)/6,2)+np.tile([-.012,.012],6)-.5)
    H=np.stack((sin(a),cos(a)),1)
    R=ring(12,-1/24)
    L=[zloop(m,r*(R*(1-f)+H*f),z,y=1.05) for z,r,f in [(-16.55,.76,0),(-16.29,1.029,0),(-15.07,1.032,0),(-14.97,1.192,0),(-13.56,1.192,0),(-13.39,1.124,1),(10.21,1.124,1),(14.38,.343,.12)]]
    L.append(m.loop([(0,1.05,16)]))
    m.strip(L[:6],tile('pink',115,74,tail),[0,.088,.467,.505,.944,1])
    m.strip(L[5:],tile(m.n,125,358,lambda u,v:lead(u,v,i,False)),[0,.7,.915,1],np.r_[np.column_stack([np.arange(6)/6,np.arange(6)/6+.024]).ravel(),1])
    disc(m,L[0],end('rubber','ffabb0',26),R)
    return m
def tin(u,v,jar):
    p=gleam(u,v)
    if jar:
        c=grad(v,0,.034,.092,.13,.165,.207,.296,.56,.683,.733,.771,.805,.84,.88,.92,.963,1,
            '102939','13515a','238f90','09434e','10525b','0a525b','147a81','179f9e','11757a','063e45','137786','5af8dc','dafff2','358c8b','082f42','19445b','081527')
        c=mul(c,.96+.098*cos(u*8*tau)+.071*sin(u*3*tau))
        c=lit(c,(.24+.69*gl(v,.773,.072)+.58*gl(v,.081,.063))*p,'90ffef')
        c=lit(c,(.18+p)*(.68*gl(v,.789,.008)+.63*gl(v,.104,.008)+.32*gl(v,.195,.006)))
        c=line(c,v-.188,.012,u);c=line(c,v-.71,.012,u)
        c=line(c,v-.67,.003,u,True)
        x=wrap((u-.5)*2)*2
        c=wings(c,x/.621,(v-.434)/.413,1)
        d=star(x/.048,(abs(v-.435)-.179)/.044)
        c=mix(c,gold(u,v),fill(d))
        c=mix(c,gold(u,v),fill(star((abs(x)-.82)/.064,(abs(v-.43)-.171)/.045)))
    else:
        c=grad(v,0,.061,.094,.15,.42,.63,.694,.736,.76,.81,.85,.882,.943,1,
            '604b52','c09c80','f1d5ac','c3b3ab','ffedd2','fff4d2','d4c0ac','493344','2247a0','4776de','fbf8e7','d1c2ae','978793','3d3c58')
        c=mul(c,.88+.085*cos((u-.389)*tau)+.04*cos(u*4*tau))
        b=grad(v,.25,.33,.465,.52,'123168','23529c','488ecd','265385')
        b=mul(b,.95+.13*sin(11*u))
        c=mix(c,b,band(v,.26,.503))
        x=wrap((u-.5)*2)*2
        c=wings(c,x/.577,(v-.381)/.249)
        for y in [.26,.503]:c=line(c,v-y,.006,u)
        c=lit(c,(.41+.66*gl(v,.807,.041))*p)
        c=lit(c,gl(v,.81,.014)*(.33+p))
        for i,(x,y,co) in enumerate([(.124,.81,2),(.662,.759,0),(.86,.154,1),(.355,.78,4),(.775,.231,4),(.343,.167,4),(.307,.187,0),(.567,.119,1)]):
            d=np.hypot((u-x)*2.26,v-y)
            c=mix(c,colors[co],fill(d-.021,.003))
            c=mix(c,colors[co],fill(np.hypot((u-x-.013)*2,v-y+.033)-.009,.002))
            if y>.7:c=mix(c,colors[co],fill(rect((u-x)*2,v-y+.044,.009,.063,.008),.002))
            c=lit(c,spot(u,v,x-.003,y,.002,.01)*.72)
    return scuff(c,u,v,gl(v,.096,.061)+gl(v,.76,.053))
def water(u,v):
    r=np.hypot(u-.5,v-.5)
    c=grad(r,0,.33,.426,.469,.5,'6dcbd1','4598ac','26507b','9cf2f8','31607b')
    for a in [.93,2.50,4.07,5.64]:
        q=np.hypot(u-.5-.26*cos(a),v-.5-.26*sin(a))
        c=mul(c,1-.42*gl(q,0,.106))
        c=lit(c,.45*gl(q,.093,.011)*band(u-.5-.26*cos(a),-.084,.05))
    return c
def tuft(u,v,i):
    c=grad(v,0,.129,.246,.445,.524,.571,.604,.68,.797,.885,.945,1,
        '61312c','ac5b2a','e1a154','ad5925','683021','361c27','855030','572830','532724','d89541','ffa250','ba5639')
    c=mul(c,(1+grain(u,v))*(.84+.206*cos((u-.411)*tau)))
    c=lit(c,.34*gleam(u,v))
    s=chrome(u,v)
    for y in [.603,.65,.743]:
        s=mul(s,1-.66*gl(v,y,.009))
        s=lit(s,gl(v,y+.012,.006)*.53)
    s=line(s,v-.68,.012,u)
    s=mul(s,1-.47*gl(v,.78,.016))
    c=mix(c,s,band(v,.577,.776))
    c=line(c,v-.531,.009,u)
    c=line(c,v-.565,.004,u)
    d=v-.857-.028*sin(tau*(u*3+v))-.089*grain(u,v)
    b=mul(colors[i],(.67+.38*sm(v,.807,.917))*(.841+.236*cos((u-.41)*tau)+.44*grain(u,v)))
    b=lit(b,.48*gleam(u,v)*sm(v,.855,.91))
    b=lit(b,.89*spot(u,v,.341,.92,.039,.017,-.7)+.72*spot(u,v,.408,.945,.018,.01))
    brush=mix(c,b,sm(d,-.035,.01))
    # Striations caught between the paint and the ferrule
    g=u+.038*cos(v*20)+.013*sin(u*3*tau+v*11)
    brush=mul(brush,1+band(v,.781,.978,.019)*(.081*cos(tau*18*g)+.046*cos(tau*29*g)))
    brush=lit(brush,gl(g,.624,.012)*gl(v,.871,.073)*.407+gl(v,.916,.012)*gl(u,.774,.021)*.77)
    return brush
def brushes():
    m=Form('brushes');R=ring(16)
    L=[yloop(m,R*r,y) for y,r in [(0,4.86),(.67,5.19),(1.32,5.2),(2.04,5.08),(11.51,5.38),(11.89,5.61),(12.55,5.59),(13,5.25),(12.66,4.91),(8.38,4.8)]]
    m.strip(L,tile('wash',314,153,lambda u,v:tin(u,v,False)),[0,.058,.098,.145,.715,.751,.805,.844,.882,1])
    disc(m,L[0],end('ceramic','af9b92',35),R)
    holes=[]
    for i,(x,z,h) in enumerate([(3.69,5.39,28.09),(5.95,-4.04,31.05),(-4.4,-6.38,33.98),(-5.36,3.67,28.09)]):
        P=np.array([x,z]);ax=P/np.linalg.norm(P);D=ring(7)
        t=P-ax*.37;C=ax*2.52
        B=[]
        for y,r,dx in [(8.38,.555,0),(h-10,.67,0),(h-8.37,.797,0),(h-5.96,.69,0),(h-4.02,1.234,0),(h-2.21,.899,.08)]:
            cent=C+(t-C)*(y-8.38)/(h-8.38)+ax*dx
            B.append(yloop(m,D*r,y,*cent))
        B.append(m.loop([(x+ax[0]*.75,h,z+ax[1]*.75)]))
        holes.append(B[0])
        m.strip(B,tile('brush'+str(i),68,194,lambda u,v,i=[0,4,1,2][i]:tuft(u,v,i)),[0,.459,.584,.776,.876,.94,1])
    # Water closes against each handle exactly, without submerged polygons.
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    sets=[L[-1]]+[q[::-1] for q in holes]
    poly=[[Vector((m.p[j][0],m.p[j][2],0)) for j in poly] for poly in sets]
    ids=sum(sets,[])
    k=tile('water',68,68,water)
    for tri in tessellate_polygon(poly):
        a=[ids[i] for i in tri]
        m.face(a,k,[(.5+m.p[j][0]/9.6,.5+m.p[j][2]/9.6) for j in a])
    return m
def ruler(u,v):
    x=wrap(u*2-.594)*2
    c=grad(abs(x),0,.58,.7,.763,.835,1,'ffd078','fbb954','efac50','fff09d','d87e24','a44821')
    c=mul(c,(1+.36*grain(u,v))*(.49+.51*sm(v,0,.214)))
    step=wrap(v*27-.211)
    d=sm(wrap(v*5.4-.0422),.083,.05)*sm(wrap(v*5.4-.0422),-.083,-.05)
    c=mix(c,'402335',.9*fill(abs(step)-.073-d*.035,.02)*band(x,.315-.5*d,.687))
    c=mix(c,'7c3921',band(x,-.621,-.564)*.67)
    a=np.hypot((x+.05)/.224,(v-.899)/.029)
    c=mix(c,'fff2ac',fill(a-1.19,.08))
    c=mix(c,'93461e',fill(a-1,.042))
    c=mix(c,'2e1b26',fill(a-.77,.068))
    return c
def jar():
    m=Form('jar');R=ring(16)
    L=[]
    for r,y in [(4.92,-.481),(5.35,.06),(5.4,.98),(5.26,1.32),(5.09,1.64),(5.05,9.76),(5.13,10.83),(5.4,11.01),(5.4,12.01),(5.12,12.4),(4.83,12.21),(4.738,11.7),(4.7,.21)]:
        Q=R*(np.sum(R**4,axis=1)**(-.082))[:,None]
        L.append(yloop(m,Q*r,y))
    m.strip(L,tile('jade',318,160,lambda u,v:tin(u,v,True)),[0,.047,.1,.129,.163,.66,.717,.733,.79,.831,.863,.881,1])
    disc(m,L[0],end('jbase','174A54'),Q)
    holes=[]
    for i,(x,z,tx,tz,h) in enumerate([(.36,1.57,2.09,5.72,27.67),(2.05,-1.07,6.41,-.712,30.63),(-.06,-1.67,1.22,-5.86,25.69),(-1.71,-1.51,-5.39,-3.29,28.66),(-1.77,1.43,-4.21,3.81,24.71)]):
        D=ring(6)
        P=np.array([x,z]);T=np.array([tx,tz])
        B=[yloop(m,D*r,y,*(P+(T-P)*(y-.21)/(h-.21))) for y,r in [(.21,.733),(1.47,.85),(h-4.19,.914),(h-3.9,.883),(h-1.24,.318)]]
        B.append(m.loop([(tx,h,tz)]))
        m.strip(B,tile('colour'+str(i),61,152,lambda u,v,i=i:lead(u,v,i,True)),[0,.035,.707,.737,.916,1])
        holes.append(B[0])
    T=[]
    for y,w,z in [(.21,2.54,.29),(31.68,2.54,.29),(32.045,2.29,.204)]:
        Q=bevelbox(w,z,.13)
        T.append(m.loop([(x-.061*t,y if y<1 else y-.036*x,.15*x+t) for x,t in Q]))
    m.strip(T,tile('boxwood',129,228,ruler),[0,.976,1],[0,.025,.067,.092,.5,.525,.567,.592,1])
    disc(m,T[-1],end('rulercap','f2b461',18),Q)
    holes.append(T[0])
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    sets=[L[-1]]+[q[::-1] for q in holes]
    poly=[[Vector((m.p[j][0],m.p[j][2],0)) for j in poly] for poly in sets]
    ids=sum(sets,[])
    k=end('jinside','081527')
    for tri in tessellate_polygon(poly):
        a=[ids[i] for i in tri]
        m.face(a,k,[(.5+m.p[j][0]/9.4,.5+m.p[j][2]/9.4) for j in a])
    return m
