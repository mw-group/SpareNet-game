from studio import *
from supplies import iron

def casing(u,v):
    # around the four red walls, bevels run along the x-axis
    x=wrap(u*2-.5)*2
    a=wrap(u*2)*2
    c=grad(u,0,.097,.122,.155,.307,.342,.385,.454,.538,.58,.614,.673,.842,.876,.91,1,
    '65192e','8d1526','d3262b','c5242c','fb3f32','ff593b','ffbf8a','dc302b','c82129','ff4c36','ff9363','f93927','b31727','801429','65172b','65192e')
    c=mul(c,1-.41*gl(v,0,.031)-.45*gl(v,1,.031)+.102*sin(v*7))
    c=lit(c,.598*gl(v,.063,.019)+.435*gl(v,.91,.037))
    c=lit(c,(.22+.49*gl(v,.69,.297))*gl(abs(x),.496,.026))
    c=wings(c,(v-.5)/.389,x/.889)
    return scuff(c,u,v,.789*gl(abs(x),.414,.118)+.91*gl(v,.08,.041))
def sharpback(u,v):
    c=grad(v,0,.19,.57,.87,1,'802037','ad1020','e93030','ff5942','ffc189')
    c=lit(c,.115*gl(u,.17,.055))
    for i in range(4):
        d=rect(u-.265-i*.156,v-.501,.043,.243,.039)
        c=lit(c,.42*gl(d,.018,.012))
        c=mix(c,'a51c24',fill(d))
        c=mul(c,1-.45*gl(d,-.016,.021))
    return c
def bore(u,v):
    c=grad(v,0,.091,.195,.246,.288,.34,.378,.465,.562,.749,.967,1,
        'e5292f','e12a24','b71926','ff9672','ffcb8a','86192e','471627','352137','101325','070c16','0e0e18','090b16')
    c=mul(c,.825+.28*cos(tau*(u-.42))+.061*sin(19*u))
    c=lit(c,.32*gl(v,.272,.021)*gleam(u,v))
    return c
def edge(u,v):
    s=iron(u,v)
    s=mul(s,.924+.096*sin(u*11)+.027*worn(u,v))
    s=mul(s,1-.73*gl(v,.251,.061))
    s=lit(s,gl(v,.302,.019)*.62+.27*gl(v,.135,.048)+.29*gl(v,.918,.035))
    s=mix(s,'171a2e',band(v,.151,.249)*band(u,.156,.836))
    s=mul(s,1-.34*gl(v,.848,.015))
    c=grad(v,0,.091,.152,.543,.918,1,'fa4439','ad2b32','7b2030','9d2338','bd302e','ff7755')
    c=mul(c,.68+.437*sin(u*7))
    c=mix(c,s,fill(rect(u-.5,v-.516,.424,.398,.009)))
    return scuff(c,u,v,.51)
def rivet(u,v):
    x=(u-.5)*2;y=(v-.5)*2
    c=bolt(gold(u*.103,v*.16),x,y,.887)
    return mix(c,grad(v,0,.28,.5,.78,1,'a05015','be6412','fcc428','ffdd64','fda320'),sm(np.hypot(x,y),.743,.861))
def sharpener():
    m=Form('sharpener')
    P=np.array([[-.77,-1],[-.95,-.949],[-1,-.78],[-1,.733],[-.925,.926],[-.752,1],[.752,1],[.925,.926],[1,.733],[1,-.78],[.95,-.949],[.77,-1]])
    L=[]
    for x,r in [(-1,.849),(-.91,1),(.91,1),(1,.874)]:
        L.append(m.loop([(x*(2.13-.284*b*r),1.7+1.7*b*r,a*1.60*r) for a,b in P]))
    # seam at a bottom corner
    U=[0,.071,.136,.348,.38,.41,.59,.62,.652,.864,.909,.944,1]
    V=[0,.069,.931,1]
    k=tile('scarlet',246,93,casing)
    for i in range(3):
        for j in range(12):
            if i==1 and j==5:continue
            l=(j+1)%12
            m.face([L[i][j],L[i][l],L[i+1][l],L[i+1][j]],k,[(U[j],V[i]),(U[j+1],V[i]),(U[j+1],V[i+1]),(U[j],V[i+1])])
    disc(m,L[0],tile('vents',65,65,sharpback),P)
    D=ring(12,1/24)
    B=[L[-1]]
    for r,x in [(1.186,2.123),(1.013,1.971),(.362,-.98)]:
        B.append(m.loop([(x-.167*b*r,1.65+b*r,a*r) for a,b in D]))
    m.strip(B,tile('bore',147,66,bore),[0,.269,.414,1])
    disc(m,B[-1],end('shadow','090916',14),D)
    # extrude the mouth of a steel blade from the top perimeter
    Q=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
    C=[[L[1][5],L[2][5],L[2][6],L[1][6]]]
    for y,rx,rz in [(3.402,1.538,1.095),(3.644,1.445,.931)]:
        C.append(m.loop([(a*rx,y-.053*a,b*rz) for a,b in Q]))
    k=tile('plane',103,86,edge)
    def plank(q):return np.array([.5,.5])+q*np.array([.421,.39])
    def bridge(A,B,ax,bx):
        for j in range(len(A)):
            l=(j+1)%len(A)
            m.face([A[j],A[l],B[l],B[j]],k,[ax[j],ax[l],bx[l],bx[j]])
    bridge(C[0],C[1],.5+Q*.5,.5+Q*.468)
    bridge(C[1],C[2],.5+Q*.468,plank(Q))
    a=np.arange(12)*tau/12-3*pi/4;D=np.stack([cos(a),sin(a)],axis=1)
    S=[]
    for r,y in [(.454,3.644),(.365,3.95)]:
        S.append(m.loop([(.104+a*r,y-.053*(.104+a*r)/1.445,.12+b*r) for a,b in D]))
    t=plank((D*.454+[.104,.12])/[1.445,.931])
    for i in range(4):
        j=(i+1)%4;h=i*3
        m.face([C[2][i],C[2][j],S[0][h+2]],k,[plank(Q[i]),plank(Q[j]),t[h+2]])
        m.face([C[2][i],S[0][h+2],S[0][h+1],S[0][h]],k,[plank(Q[i]),t[h+2],t[h+1],t[h]])
        m.face([C[2][j],S[0][3*j],S[0][h+2]],k,[plank(Q[j]),t[3*j],t[h+2]])
    k=tile('bolt',43,43,rivet)
    for i,(a,b) in enumerate([(.5,.355)]):
        for j in range(12):
            l=(j+1)%12
            m.face([S[i][j],S[i][l],S[i+1][l],S[i+1][j]],k,.5+np.array([D[j]*a,D[l]*a,D[l]*b,D[j]*b]))
    m.face(S[1],k,.5+D*.355)
    return m
def grips(u,v):
    c=grad(v,0,.048,.129,.179,.211,.312,.39,.465,.571,.667,.747,.808,.908,.974,1,
        'ae1423','f1292c','ff3f2e','ff7052','ff8c6b','ff3a2d','d71c24','aa1326','de2528','e53a29','fc4536','c6232f','6b0a1e','841124','ae1423')
    c=mul(c,1-.19*cos(u*3*tau+.132)+.071*cos(7*u*tau)-.41*gl(wrap(u),0,.078)*gl(v,.918,.081))
    c=lit(c,(.15+.4*gl(u,.393,.147)+.39*gl(u,.71,.052))*gl(v,.19,.028)+gl(v,.708,.024)*.24)
    c=lit(c,gl(v,.374,.049)*(.19+.34*gl(u,.47,.09))+.16*gl(v,.011,.021))
    c=lit(c,(spot(u,v,.412,.241,.038,.055,-.036)+spot(u,v,.803,.189,.024,.044)+spot(u,v,.907,.258,.006,.042))*.93)
    return scuff(c,u,v,gl(v,.256,.1)*.93)
def shank(u,v):
    x=wrap((u-.125)*2)*2
    c=grad(u,0,.098,.21,.295,.381,.458,.514,.69,.796,.859,.971,1,
        'f43a31','ff6b4e','ff3a2d','f32b21','de2434','a21426','bb1225','cc2033','9f131d','af1724','eb232c','f43a31')
    c=mul(c,1-.37*gl(v,.36,.053)-.19*gl(v,.17,.074)+.069*cos(v*31))
    c=lit(c,.433*gl(abs(x),.536,.071)+gl(v,.303,.019)*.334)
    c=mix(c,'72232d',fill(star(x/.437,(v-.173)/.104))*.73)
    c=mix(c,gold(u,v),fill(star(x/.416,(v-.168)/.093)))
    c=line(c,v-.315,.011,u)
    q=iron((.1+u*.526+v*.49)%1,v)
    q=lit(q,gl(x,.42,.04)*.438+.2*gl(x,-.399,.044))
    q=mul(q,1-.44*gl(abs(x),.873,.17)-.49*gl(v,.375,.031))
    q=lit(q,.37*gl(x,-.611,.198)*sm(v,.62,.8))
    # Socket head appears only on the outward side of each blade.
    vx=[.382,.59,.736,.927,1]
    dx=x*1.484*np.interp(v,vx,[.846,1.103,.918,.52,.152])
    px=np.interp(v,vx,[1.167,.034,-.554,-.923,-.984])-dx
    py=np.interp(v,vx,[3.524,1.381,.27,-1.316,-1.969])+dx*np.interp(v,vx,[.372,.095,.029,.025,0])
    q=mix(q,bolt(q,px/.624,(py-1.38)/.624),band(u,.48,.77))
    return mix(c,q,sm(v,.352,.388))
def scissors():
    m=Form('scissors');N=14
    a=pi-tau*np.arange(N)/N
    F=np.array([.25,.968246])
    T=F[::-1]*[1,-1]
    k=tile('grips',276,96,grips)
    b=tile('blades',154,225,shank)
    for side in [-1,1]:
        flip=side==-1
        def verts(points):
            return m.loop([(side*x,1.504-y if flip else y,z) for x,y,z in points])
        # Sweep the grip around its elliptical hole. Leave only the throat open.
        R=[]
        for rx,rz,y in [(2.63,4.256,1.484),(3.048,4.619,.804),(2.63,4.256,.127),(1.818,3.453,.127),(1.446,3.083,.41),(1.446,3.083,1.15),(1.818,3.453,1.484)]:
            q=np.array([3.84,10.45])+np.outer(rx*sin(a)*(1+.064*cos(a)),T)+np.outer(rz*cos(a),F)
            R.append(verts([(x,y,z) for x,z in q]))
        # split chart at the top inside edge
        V=[.198,.389,.605,.741,.821,.962,0]
        for i in range(7):
            j=(i+1)%7
            for h in range(N):
                if i<2 and h in [0,N-1]:continue
                g=(h+1)%N
                v,w=V[i],V[j] if i!=5 else 1
                m.face([R[i][h],R[i][g],R[j][g],R[j][h]],k,[(h/N,v),((h+1)/N,v),((h+1)/N,w),(h/N,w)])
        H=[[R[0][-1],R[0][0],R[0][1],R[1][1],R[2][1],R[2][0],R[2][-1],R[1][-1]]]
        # The steel layers are separated at the bearing
        for x,z,w,cy,r,slope in [(1.997,5.411,1.01,.764,.723,.284),(1.261,3.682,.946,.749,.742,.369),(1.167,3.524,.846,.551,.198,.372),(.034,1.381,1.103,.535,.187,.095),(-.554,.27,.918,.535,.184,.029),(-.923,-1.316,.52,.537,.159,.025),(-.984,-1.969,.152,.554,.077,0)]:
            H.append(verts([(x+a*w,cy+h*r,z-slope*a*w) for a,h in [(-.742,1),(0,1),(.742,1),(1,0),(.742,-1),(0,-1),(-.742,-1),(-1,0)]]))
        m.strip(H,b,[0,.151,.346,.382,.59,.736,.927,1])
        m.cap(H[-1],end('steel','bfc9dc',16),np.array([[.1,1],[.5,1],[.9,1],[1,.5],[.9,0],[.5,0],[.1,0],[0,.5]]))
    return m
