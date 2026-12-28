from mesh import Surface
from paint import *
def enamel(u,v):
    x=u*288;y=v*180
    a=sin(tau*u*1.5)
    t=brush(y,x)*1.08+brush(x,y)*.56
    c=ramp(y,0,'431d31',22,'642036',43,'9e243a',65,'d22e2b',71,'962238',85,'a41727',95,'ea3929',116,'fa4d36',133,'ff6443',141,'ff8861',143,'db3021',145,'ff6944',151,'ec3e34',164,'be2529',180,'ec5833')
    c=depth(c,t+12*a+27*G((x-59)/12)*G((y-119)/19)+40*G((x-181)/15)*G((y-123)/10))
    c=wear(c,x,y,tone='ffb944',factor=sat(.20+G((y-139)/3)+G((y-94)/4)))
    c=mix(c,'185064',smooth(39,25,y+t*.41)*.71)
    h=(x+9)%36-18
    c=depth(c,-30*G((h+18)*1.8)+14*G((h+16)*1.4))
    c=mix(c,'6e2329',.72*G((y-78)/11))
    c=mix(c,rope(u,sat((y-69)/19),37)+V('142d3e'),smooth(10,9,abs(y-78.5)))
    xx=(x+27)%72-36
    q=mx(abs(xx)-7,abs(y-78)-15)
    c=mix(c,'572630',.7*smooth(4,0,q))
    c=mix(c,brass(.41+.16*sin((y-77)*.32)+.25*cos(.37*xx)+.31*G((abs(xx)-6)*2)+.34*G((y-92)*1.6)),smooth(.8,-.6,q))
    c=stud(c,xx,y-81,3.3)
    c=stud(c,xx,y-119,2.2)
    c=mix(c,'642033',.68*G(xx/13)*G((y-154)/11))
    for i in [45,117,189,261]:
        c=star(c,(x-i)*1.12,y-115,16,4,.415)
        for s in [-1,1]:
            c=mix(c,'ffdf91',smooth(1.8,1.,np.hypot(x-i-18*s,y-115)))
    return c
def leg(u,v):
    t=u*52;y=v*180
    q=ramp(u,0,'af6d42',.022,'fff0c9',.095,'fff9da',.22,'f2ce9a',.253,'cc9157',.28,'ffeabf',.489,'e0aa7a',.51,'ac6d56',.744,'aa6650',.76,'e2ad77',.975,'ffdfb1',1,'aa7844')
    c=depth(q,.4*wood(y,t)-67*G(v*13)-39*G((v-1)*9)-36*G((v-.54)*13))
    c=mix(c,brass(.42+.20*cos(t*.45)+.22*cos((y-12)*.45)),mx(smooth(.08,.069,v),smooth(.915,.924,v)))
    return stud(stud(c,t%13-6.5,y-20,3.45),t%13-6.5,y-96,3.4)
def crown(u,v):
    t=brush(u*152,v*62)
    c=ramp(v,0,'112b3a',.32,'193343',.38,'e77f1b',.46,'ffcf44',.48,'004a5b',.69,'137c80',.78,'50d6c1',.81,'d3690f',.89,'ffda43',.94,'ffef7b',1,'aa5926')
    c=depth(c,t+18*sin(tau*u*1.0))
    return stud(c,(u*152+9.5)%38-19,(v-.642)*62,6.25)
def glow(u,v):
    t=u*152;y=v*102
    x=(t+9.5)%38-19
    c=ramp(y,0,'c6550d',9,'ffa115',22,'ffe028',40,'fffb9c',60,'ffb419',73,'ffdf43',83,'a84b12',90,'ffb611',95,'fff18d',102,'ffcc21')
    c=depth(c,brush(t,y)*.34)
    c=mix(c,'ffffef',.99*G(x/11)*G((y-35)/18)+.65*G((x+7)/6)*G((y-53)/5))
    c=mix(c,brass(.46+.28*sin((abs(x)-18)*1.1)+.14*sin(y*.11)),smooth(15.9,17.3,abs(x))*smooth(92,85,y))
    return c
def painting():
    for k,f in zip(['red','strut','collar','lamp'],[enamel,leg,crown,glow]):tile(k,f)
def buoy():
    m=Surface();l=Surface('hard-light','lit_shine')
    n=16
    def ring(r,z,sx=1,sy=1):
        return [(r*sin((i-.5)*tau/n)*sx,-r*cos((i-.5)*tau/n)*sy,z) for i in range(n)]
    def spin(k,rs,ys,hole):
        sockets=[]
        for i in range(len(rs)-1):
            for j in range(n):
                f=[rs[i][j],rs[i][(j+1)%n],rs[i+1][(j+1)%n],rs[i+1][j]]
                if i==hole and not j%4:
                    sockets.append(f);continue
                a=(j%8)/8
                m.face(f,[(a,ys[i]),(a+.125,ys[i]),(a+.125,ys[i+1]),(a,ys[i+1])],k)
        return sockets
    base=[(0,-.4),(.54,-.4),(.757,-.255),(.812,.001),(.89,.055),(.89,.129),(.812,.164),(.68,.397),(.545,.47),(.38,.47),(0,.495)]
    b=spin('red',[ring(r,z) for r,z in base],np.array([0,22,46,67,73,85,92,131,146,161,180])/180,8)
    def lr(r,z):return ring(r,z,.17119/.18*.89/.868,1)
    c=spin('collar',[ring(0,1.675),ring(.126,1.675),ring(.27,1.685),ring(.268,1.8),lr(.17,1.78)],[0,.12,.39,.81,1],1)
    frames=[]
    for i in range(4):
        a=i*pi/2
        def sect(r,h,w,q):
            return [((r+x*q)*sin(a)+y*w*cos(a),-(r+x*q)*cos(a)+y*w*sin(a),h) for x,y in [(1,-1),(1,1),(-1,1),(-1,-1)]]
        f=[b[i],sect(.424,.572,.067,.058),sect(.327,1.071,.044,.046),sect(.316,1.137,.044,.046),sect(.209,1.587,.043,.042),c[i][::-1]]
        # both foot and head are part of the turned metalwork
        f[-1]=[c[i][3],c[i][2],c[i][1],c[i][0]]
        frames.append(f)
        y=[0,.143,.515,.556,.906,1]
        for j in range(5):
            for t in range(4):
                if j==2 and t%2:continue
                m.band('strut',[f[j][t],f[j][(t+1)%4]],[f[j+1][t],f[j+1][(t+1)%4]],y[j],y[j+1],[t/4,(t+1)/4],False)
    for i,F in enumerate(frames):
        T=frames[(i+1)%4]
        cross=[[F[2][1],F[2][2],F[3][2],F[3][1]]]
        for e in [1/3,2/3]:
            a=(i+e)*pi/2
            cross.append([(r*sin(a),-r*cos(a),h) for r,h in [(.373,1.071),(.291,1.071),(.281,1.137),(.363,1.137)]])
        cross.append([T[2][0],T[2][3],T[3][3],T[3][0]])
        m.grid('strut',cross,[.22,.31,.39,.45],wrap=True)
    l.grid('lamp',[lr(r,z) for r,z in [(.17,1.80),(.18,1.926),(.156,2.023),(.078,2.077),(0,2.11)]],[0,.36,.635,.818,1],np.arange(17)/16,True)
    return [m,l]
