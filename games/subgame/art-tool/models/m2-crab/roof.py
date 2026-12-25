from forms import *

def roofheight(a,r):
    c=cos(a)
    return 1.978-.738*r**1.72+(.497*max(c,0)**3+.21*abs(sin(a))**4+.012*max(-c,0)**2-.018*sin(a*3)+.02*sin(6*a+1))*r
def roofpoint(a,r,h):
    return V((1.133*r*sin(a)*(1-.15*abs(sin(a))**4*max(0,min(1,(r-.46)/.44))),-.937*r*cos(a),roofheight(a,r)+h))
def roof(m):
    # Continuous steps leave just the thickness visible under each course.
    lower=None
    for row,(n,offset,rad,ht) in enumerate([(14,-.48,1.,0),(12,.11,.765,.024),(9,-.46,.502,.04)]):
        m.chart('shingle_'+str(row),[698,572,398][row],[89,82,80][row])
        rings=[]
        params=[(-.065,-.159),(0,-.064),(-.006,0)] if row==0 else [(-.048,-.104),(.004,-.052),(-.007,0)]
        for k,(dr,dz) in enumerate(params):
            ids=[]
            for j in range(n*4):
                b,f=divmod(j,4)
                t=[0,.108,.5,.892][f]
                a=(b+t+offset)*2*pi/n
                chip=[-.045,-.01,.009,-.006][f]
                shift=(.016*cos(b*13.92+1+row*7.7)+.014*sin(b*4.14+row)) if f else 0
                u=rad+dr+(.42 if k==0 and row else 1)*(chip+shift)
                h=dz+ht+(.007*sin(7*a+row)-(.068 if f==0 else .01 if f!=2 else 0))*(.7 if k==0 else 1)
                ids.append(m.v(roofpoint(a,u,h)))
            rings.append(ids)
        if lower is not None:
            # connect across stagger without twisting
            ang=((offset/n-lowerOffset/lowerN)*lowerN*4)
            d=round(ang)%len(lower)
            low=lower[d:]+lower[:d]
            m.chart('slope_'+str(row),[0,668,516][row],[0,67,56][row])
            m.bridge(low,rings[0],0,1)
            m.chart('shingle_'+str(row),[698,572,398][row],[89,82,80][row])
        m.bridge(rings[0],rings[1],0,.49)
        m.bridge(rings[1],rings[2],.49,1)
        lower=rings[2];lowerOffset=offset;lowerN=n
    # Carve three contiguous eight-sided foundations from the ridge line
    # with two shared side walls.
    xvals=[-.469,-.374,-.25,-.036,.2,.33,.431]
    ys=[.045,.067,.054,.015,.068,.13,.136]
    widths=[.073,.108,.141,.186,.148,.12,.077]
    rows=[]
    for r in range(3):
        rows.append([m.v((xvals[j],ys[j]+widths[j]*(r-1),1.995-.156*(abs(xvals[j])/.516)**2+.016*sin(j*2+r))) for j in range(7)])
    for j in [1,3,5]:rows[1][j]=None
    ring=rows[0]+[rows[1][6]]+rows[2][::-1]+[rows[1][0]]
    # lower ring starts at about -18 degrees, align with front edge
    ring=ring[2:]+ring[:2]
    m.chart('crown',337,68)
    m.bridge(lower,ring,0,1)
    for k,(x,y,rx,ry,zt,lean) in enumerate([(-.37,.07,.112,.089,2.236,.019),(-.025,.027,.209,.146,2.561,.115),(.345,.105,.123,.092,2.317,.094)]):
        j=k*2
        prev=rows[0][j:j+3]+[rows[1][j+2]]+rows[2][j:j+3][::-1]+[rows[1][j]]
        m.chart('stone_'+str(k),115 if k!=1 else 176,80 if k!=1 else 115)
        for i,t in enumerate([.32,.841,1]):
            loop=[]
            for h in range(8):
                a=(h-3)*pi/4
                u,v=cos(a),sin(a)
                q=(1-.135*t*t+(.08 if i==1 else 0))*(1+.06*cos(3*h+7*k+2*i))
                xx=x+lean*t+rx*q*math.copysign(abs(u)**.59,u)
                yy=y+t*.026+ry*q*math.copysign(abs(v)**.64,v)
                z=(1-t)*(1.965-.1*(k!=1))+zt*t+(.067 if k==1 else .038)*t*u+.019*sin(5*h+k*4+i*2)-.012*t
                loop.append(m.v((xx,yy,z)))
            m.bridge(prev,loop,[0,.26,.755][i],[.26,.755,.86][i])
            prev=loop
        m.end(prev,m.v((x+lean,y+.027,zt+.007)),.86,.14)
    bib(m)
    post(m)
    gutter(m)

def bib(m):
    poly=[(0,-.29),(.18,-.236),(.308,-.082),(.382,.099),(.338,.187),(.174,.229),(-.021,.196),(-.178,.144),(-.32,.129),(-.366,.057),(-.298,-.116),(-.172,-.254)]
    z=.540
    m.chart('bib',246,121)
    for i,(r,depth) in enumerate([(.89,-.815),(1,-.939),(.88,-.993),(.49,-1.03)]):
        loop=[]
        for x,v in poly:
            u=x*r*.92;h=v*r*.833
            loop.append(m.v((u,depth+.88*u*u+1.22*h*h-.566*h+.084,h+z)))
        if i:m.bridge(prev,loop,[0,.226,.355][i-1],[.226,.355,.672][i-1])
        prev=loop
        if not i:back=loop
    m.end(prev,m.v((0,-.984,z)),.672,.328)
    m.chart('underbib',62,50)
    ids=[m.v((0,-.768,z))]
    for i in range(len(poly)):
        m.face([back[i],back[(i+1)%len(poly)],ids[0]],[(.5+poly[j][0],.5+poly[j][1]*1.4) for j in [i,(i+1)%len(poly)]]+[(.5,.5)])

def post(m):
    # bent, clipped corners on a thick paper envelope
    m.chart('post',124,88)
    loop=[(-.46,-.5),(.45,-.5),(.5,-.433),(.5,.42),(.463,.5),(-.434,.5),(-.5,.42),(-.5,-.416)]
    a=.478
    C=roofpoint(a,.79,.095)
    U=unit((cos(a),sin(a),.05))
    W=unit((-sin(a),cos(a),.91))
    N=unit(U.cross(W))
    def co(x,y,d):
        return C+U*(.347*x-.08*y)+W*(.226*y+.121*x)+N*(d-.027*x*x-.013*y*y-.144*(x+.43)-.016*y)
    C+=N*.058
    prev=None
    for i,d in enumerate((-.032,-.002)):
        edge=[m.v(co(x,y,d)) for x,y in loop]
        cen=m.v(co(0,0,d+.009))
        if prev:
            m.chart('crease',117,17)
            m.bridge(prev,edge,0,1)
        m.chart('post' if i else 'paper',124 if i else 61,88 if i else 42)
        for j in range(8):
            k=(j+1)%8
            m.face([edge[j],edge[k],cen],[(loop[q][0]+.5,loop[q][1]+.5) for q in (j,k)]+[(.5,.5)])
        prev=edge

def gutter(m):
    path=[(-.337,-.938,1.706,.056),(-.462,-.895,1.673,.058),(-.61,-.842,1.619,.061),
          (-.717,-.769,1.585,.067),(-.781,-.719,1.51,.055),(-.785,-.756,1.422,.052),(-.78,-.841,1.398,.064)]
    m.chart('copper',92,151)
    for i,(x,y,z,r) in enumerate(path):
        T=unit(V(path[min(6,i+1)][:3])-V(path[max(0,i-1)][:3]))
        U=unit(T.cross(V((1,0,0)))) if not i else unit(U-T*U.dot(T))
        W=unit(T.cross(U))
        loop=m.ring((x,y,z),U*r,W*r,7)
        if i:m.bridge(prev,loop,(i-1)*.14+.08,i*.14+.08)
        else:m.end(loop,m.v(V((x,y,z))+T*.035),.08,-.08)
        prev=loop
    m.end(prev,m.v(V((x,y,z))-T*.045),.92,.08)
