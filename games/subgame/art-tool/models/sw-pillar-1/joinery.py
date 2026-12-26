# Joinery. Coordinates use Blender orientation, in metres.
from math import *
from layout import B,bowls
def pairs(p):return zip(p,p[1:]+p[:1])
def rect(l=0,t=0,r=1,b=1):return [(l,b),(r,b),(r,t),(l,t)]
def prop(m,far):
    def ring(x,b,h):return [(x,-b,-h),(x,b,-h),(x,b,h),(x,-b,h)]
    def flow(i,ps):
        m.f(ps,'pushup' if i==2 else 'push',[(x/2.8,[.5+y/.30,.5-z/.32,.5-y/.30,.5-z/.32][i]) for x,y,z in ps])
    a=ring(0,.15,.16)
    m.f(a,'ironboot',rect(),(-1,0,0))
    if far:
        b=[(2.59 if z>0 else 2.8,y,z) for x,y,z in ring(2.8,.1326,.1428)]
        for i,((p,q),(s,r)) in enumerate(zip(pairs(a),pairs(b))):flow(i,[p,q,r,s])
        m.f(b,'pushup',rect(.85,0,1,1))
        return
    for r in [(.26,.15,.16),(.303,.136,.146),(.90,.136,.146),(1.365,.15,.16)]:
        b=ring(*r)
        for i,((p,q),(s,v)) in enumerate(zip(pairs(a),pairs(b))):flow(i,[p,q,v,s])
        a=b
    # Fracture follows three long points angled away from the splinter roots.
    rim=[(2.33,-.138,-.149),(2.21,-.02,-.143),(2.8,.127,-.149),
        (2.18,.135,-.071),(2.60,.14,.008),(2.13,.13,.093),
        (2.26,.138,.15),(2.24,-.033,.145),(2.78,-.137,.145),
        (2.12,-.132,.065),(2.31,-.13,-.025)]
    marks=[0,2,6,8,11]
    for i,(p,q) in enumerate(pairs(a)):
        edge=(rim+rim[:1])[marks[i]:marks[i+1]+1]
        flow(i,[p,q,edge[-1]])
        for u,v in pairs(edge):
            if v==edge[0]:continue
            flow(i,[p,v,u])
    for i,(p,q) in enumerate(pairs(rim)):
        ps=[(2.07,0,0),p,q]
        m.f(ps,'pushup' if i%3 else 'sun',[(.706,.48),(.71+.28*(p[0]-2.07)/.73,.02),(.71+.28*(q[0]-2.07)/.73,.98)])

def frame(m,far):
    def profile(d,y):
        l=2.5-d;r=2.15+d;t=3.95-d;b=3.60+d;f=-.30
        return [(-l,y,f),(-r,0 if far else y,f),(-r,y,b),(r,y,b),(r,0 if far else y,f),(l,y,f),
            (l,y,t),(-l,y,t)] if far else [(-l,y,f),(-r,y,f),(-r,y,b),(r,y,b),(r,y,f),(l,y,f),
            (l,y,b),(l,y,t-.069),(l-.069,y,t),(-l+.069,y,t),(-l,y,t-.069),(-l,y,b)]
    def face(ps,side):
        def f(P,key,U):m.f(P,key,U,(0,side,0))
        if far:
            for i,j,k,l in [(0,1,2,7),(4,5,6,3)]:
                f([ps[i],ps[j],ps[k],ps[l]],'post',[(0,1),(0,0),(.86,0),(.86,1)])
            f([ps[i] for i in [2,3,6,7]],'lintel',rect())
        else:
            for i,j,k,l in [(0,1,2,11),(4,5,6,3)]:
                f([ps[i],ps[j],ps[k],ps[l]],'post',[(0,1),(0,0),(.86,0),(.86,1)])
            ring=[ps[i] for i in [11,2,3,6,7,8,9,10]]
            def uv(p):
                x,y,z=p
                return (.5+x/4.922,(3.911-z)/.272)
            boss=[(-.865,side*.166,3.737),(.865,side*.166,3.737),(.865,side*.166,3.812),(-.865,side*.166,3.812)]
            for P in [ring[:4]+[boss[1],boss[0]],ring[3:5]+[boss[2],boss[1]],ring[4:]+[boss[3],boss[2]],[ring[7],ring[0],boss[0],boss[3]],boss]:
                f(P,'lintel',list(map(uv,P)))
    a,b=[profile(0,y) for y in ((-.193,.193) if far else (-.15,.15))]
    for side,loop in [(-1,a),(1,b)]:
        if far:face(loop,side);continue
        end=profile(.039,side*.2)
        face(end,side)
        for i,((p,q),(u,v)) in enumerate(zip(pairs(loop),pairs(end))):
            if i in (0,4):key='shade'
            elif i in (2,9,6,11):key='shade'
            else:key='sun'
            ps=[p,q,v,u]
            length=dist(p,q)
            m.f(ps,key,rect(.01,.16,.01+length/5.15,.32),(0,0,-1) if i in (0,4) else (0,side,0))
    for i,((p,q),(u,v)) in enumerate(zip(pairs(a),pairs(b))):
        ps=[p,u,v,q]
        if v==q:ps.pop()
        if p==u:ps.pop(0)
        d=dist(p,q)
        key='sun' if p[2]>3.8 and q[2]>3.8 else 'shade' if i in (0,2,4,5) else 'post'
        if i==5 and not far:key='shade'
        m.f(ps,key,[(dist(p if t[1]<=0 else u,t)/5.12,.5+t[1]*2.5) for t in ps])

def table(m,far):
    # The legs grow out of notches in the lower rail. Each apron and both
    # outer faces of each leg are on one plane, with shared corner edges.
    Z=.82
    corners=[(-1.4,-1,Z),(1.4,-1,Z),(1.4,1,Z),(-1.4,1,Z)]
    m.f(corners,'distant' if far else 'desk',rect())
    if far:
        # Single folded trestle in profile. Keep the long sightline underneath.
        def end(y):
            return [(-1.4,y,Z),(-1.298,y,0),(-1.105,y,.65),(1.105,y,.65),(1.298,y,0),(1.4,y,Z)]
        a,b=end(-1),end(1)
        for ps,s in [(a,-1),(b,1)]:
            m.f([ps[i] for i in (0,1,2)],'post',[(.2,0),(0,.4),(.16,.85)],(0,s,0))
            m.f([ps[i] for i in (3,4,5)],'post',[(.27,0),(.13,.38),(.28,.87)],(0,s,0))
            m.f([ps[i] for i in (0,2,3,5)],'sun',rect(.24,0,.89,.6),(0,s,0))
        for i in range(5):
            if i==2:
                ps=[a[i],b[i],b[i+1],a[i+1]]
                m.f(ps,'dressed',[(.5+x*.32,.5-y*.49) for x,y,z in ps])
            else:m.f([a[i],b[i],b[i+1],a[i+1]],'shade' if i in [1,3] else 'post',rect(0,0,.55,1))
        return
    def shim(A,B,C,D):
        for P,k in [([A,B,C],'shade'),([B,A,D],'sun'),([C,B,D],'sun'),([A,C,D],'post')]:
            m.f(P,k,[(.37,.55),(.48,.55),(.39,.15)],tuple(sum(p[j] for p in P)/3-sum(p[j] for p in [A,B,C,D])/4 for j in range(3)))
    cut=[];feet=[]
    for i,(x,y,h) in enumerate(corners):
        dx=copysign(1,x);dy=copysign(1,y)
        c=(x-.33*dx,y,.681);d=(x,y-.33*dy,.681)
        t=.087 if i in [0,3] else 0
        A=(x,y,t);B1=(x-.28*dx,y,0);C=(x,y-.28*dy,0)
        if t:
            shim((x,y,0),(x-.263*dx,y,0),(x,y-.24*dy,0),(x,y,t))
        if i%2:c,d=d,c;B1,C=C,B1
        cut.append((d,c));feet.append((C,A,B1))
        m.f([C,B1,A],'shade',None,(0,0,-1))
        m.f([B1,C,d,c],'shade',rect(.63,.04,.8,.87),(-dx,-dy,0))
    base=[]
    for i,(p,q) in enumerate(pairs(corners)):
        j=(i+1)%4
        a,b=cut[i];c,d=cut[j]
        base.extend([a,b])
        l,s,t=feet[i];u,v,w=feet[j]
        n=(q[1]-p[1],p[0]-q[0],0)
        m.f([p,b,c,q],'post',rect(.225,.0,.91,.61),n)
        m.f([p,s,t,b],'post',[(.23,0),(.07,0),(.07,.87),(.21,.95)],n)
        m.f([q,c,u,v],'shade',[(.64,.98),(.62,0),(.46,0),(.46,.87)],n)
    m.f(base,'dressed',[(.5+x*.32,.5-y*.49) for x,y,z in base],(0,0,-1))
    for j,(x,y,r) in enumerate(bowls):
        f=.19+j*.56
        n=6 if j==1 else 7
        h=Z+r*.81
        ring=[(x+r*cos(f+i*tau/n),y+r*sin(f+i*tau/n),h) for i in range(n)]
        m.f(ring,'bowl',[(.5+.5*(a-x)/r,.5-.5*(b-y)/r) for a,b,_ in ring])
        for i,(a,b) in enumerate(pairs(ring)):
            u=(i%4)*.193
            m.f([(x,y,Z),b,a],'crock',[(u+.13,1),(u+.249,0),(u,0)])
        # The high edge seats on the underside of one facet. 
        phi=f+3*pi/n
        def point(l,w,z=0):return (x+l*cos(phi)-w*sin(phi),y+l*sin(phi)+w*cos(phi),Z+z)
        shim(point(.016,0),point(.26,-.077),point(.27,.064),point(.11,0,.089/cos(pi/n)))
    x,y,w,d,t=B
    def page(a,b,c):
        return (x+cos(t)*a*w-sin(t)*b*d,y+sin(t)*a*w+cos(t)*b*d,Z+c)
    def folio(v):
        return [page(a,v,b) for a,b in [(-.5,0),(.5,0),(.5,.076),(0,.035),(-.5,.081)]]
    a,b=folio(-.5),folio(.5)
    for side,P in [(-1,a),(1,b)]:
        m.f(P,'ledge',[(u,v) for u,v in [(0,.72),(.33,.72),(.33,.47),(.165,.61),(0,.44)]],(-side*sin(t),side*cos(t),0))
    for i,((p,q),(s,r)) in enumerate(zip(pairs(a),pairs(b))):
        if i in (2,3):m.f([p,s,r,q],'book',[(v,u) for v,u in [((4-i)*.5,1),((4-i)*.5,0),((3-i)*.5,0),((3-i)*.5,1)]])
        elif i==0:m.f([p,s,r,q],'post',rect(.16,.05,.59,.92))
        else:m.f([p,s,r,q],'shade',rect(.23,.04,.44,.27))
