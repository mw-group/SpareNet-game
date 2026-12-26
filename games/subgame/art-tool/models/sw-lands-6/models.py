"""Silhouettes, section lofts and edge-matched cutouts. Distances in metres, Z up."""
from math import *
from mathutils import Vector, geometry
from collections import defaultdict, Counter
import json
ATLAS=json.load(open('layout.json'))
def uv(chart,u,v):
    x,y,w,h=ATLAS[chart]
    return ((x+w*max(0,min(1,u)))/1024,1-(y+h*max(0,min(1,v)))/1024)
def loop(n):
    return ((k,(k+1)%n) for k in range(n))
def rect(a,b,c,d):
    return [(a,b),(c,b),(c,d),(a,d)]
square=rect(0,1,1,0)
def inside(p,poly):
    x,y=p
    return sum(1 for i,j in loop(len(poly)) if ((poly[i][1]>y)!=(poly[j][1]>y)) and
            (x<poly[i][0]+(poly[j][0]-poly[i][0])*(y-poly[i][1])/(poly[j][1]-poly[i][1])))%2
def triangulate(poly,holes):
    rings=[poly]+holes; coords=[]; edges=[]
    for ring in rings:
        n=len(coords)
        coords.extend(Vector(p) for p in ring)
        edges.extend((n+i,n+j) for i,j in loop(len(ring)))
    pts,_,faces,ids,*_=geometry.delaunay_2d_cdt(coords,edges,[],0,1e-6)
    for f in faces:
        p=sum((pts[i] for i in f),Vector((0,0)))/3
        if inside(p,poly) and not any(inside(p,h) for h in holes):
            yield [sum(rings,[])[ids[i][0]] for i in f]

class Form:
    def __init__(self,name,budget,sheet=False):
        self.name='sw-'+name
        self.budget=budget
        self.sheet=sheet
        self.v=[]; self.index={}; self.tris=[]
    def vertex(self,point):
        key=tuple(round(x,6) for x in point)
        if key not in self.index:
            self.index[key]=len(self.v)
            self.v.append(key)
        return self.index[key]
    def face(self,ps,chart,tex=square):
        vs=[(self.vertex(p),uv(chart,*t)) for p,t in zip(ps,tex)]
        assert len(vs) in (3,4)
        self.tris.append(vs[:3])
        if len(vs)==4:self.tris.append([vs[0],vs[2],vs[3]])
    def plane(self,outer,put,chart,mapper,holes=[]):
        for ps in triangulate(outer,holes):
            self.face([put(*p) for p in ps],chart,[mapper(*p) for p in ps])
    def band(self,a,b,chart,mapper=None):
        for i,j in loop(len(a)):
            self.face([a[i],a[j],b[j],b[i]],chart if type(chart)==str else chart[i],mapper(i,j) if mapper else square)
    def orient(self):
        links=defaultdict(list)
        for ti,t in enumerate(self.tris):
            for i,j in loop(3):
                a,b=t[i][0],t[j][0]
                assert a!=b
                links[tuple(sorted((a,b)))].append((ti,a<b))
        adj=defaultdict(list)
        for edge,p in links.items():
            if len(p)==1 and self.sheet:continue
            assert len(p)==2,(self.name,p,[self.v[i] for i in edge])
            (i,a),(j,b)=p;adj[i].append((j,a==b));adj[j].append((i,a==b))
        seen={};self.shells=0
        for k in range(len(self.tris)):
            if k in seen:continue
            self.shells+=1
            todo=[k];seen[k]=False; comp=[]
            while todo:
                i=todo.pop();comp.append(i)
                for j,rev in adj[i]:
                    flag=seen[i]^rev
                    if j in seen:assert seen[j]==flag
                    else:seen[j]=flag;todo.append(j)
            volume=0
            for i in comp:
                t=self.tris[i]
                if seen[i]:t.reverse()
                a,b,c=[Vector(self.v[f[0]]) for f in t]
                normal=(b-a).cross(c-a)
                assert normal.length>1e-8,(self.name,t)
                volume+=normal.z if self.sheet else normal.dot(a)
            if volume<0:
                for i in comp:self.tris[i].reverse()
        print(self.name,len(self.tris),'of',self.budget,'shells',self.shells)
        assert len(self.tris)<=self.budget
        return self

def circ(n,x,y,r,alpha=0):
    return [(x+cos(i*tau/n+alpha)*r,y+sin(i*tau/n+alpha)*r) for i in range(n)]
def lowdoor(far):
    m=Form('lowdoor'+('-far' if far else ''),24 if far else 200)
    # Crown peaks slightly above the ends, retaining the same three landmarks on both cuts.
    edge=[(-.99,0),(.991,0),(1,1.816),(.04,1.95),(-1,1.819)] if far else [
      (-.994,.026),(-.578,0),(-.227,.025),(.176,.004),(.629,.024),(.989,.008),
      (1,1.816),(.609,1.887),(.57,1.851),(.037,1.95),(-.206,1.918),(-.243,1.881),(-.577,1.866),(-1,1.819)]
    # Crown highlights are warped into both board charts at bake time.
    def board(x,z):
        return .5+x*.5,1-z/1.95
    front=lambda x,z:(x,-.05,z)
    back=lambda x,z:(x,.05,z)
    m.plane(edge,back,'bare',board)
    for i,j in loop(len(edge)):
        a,b=edge[i],edge[j]
        chart='edge' if abs(b[1]-a[1])>1 else 'shine' if a[1]>1 else 'shade'
        m.face([front(*a),front(*b),back(*b),back(*a)],chart,[(0,1),(0,0),(1,0),(1,1)])
    if far:
        rim=rect(-.51,.755,.51,1.205)
        m.plane(edge,front,'door',board,[rim])
        m.face([front(*p) for p in rim],'farlock')
        return m.orient()
    holes=[]
    for i,h in enumerate([1.523,.376]):
        def height(x):
            return h+(-.014 if i else .017)*x+(1-abs(x))*(-.028 if i else .026)
        w=.084 if i else .098
        rim=[(x,height(x)+a*w) for a in [-1,1] for x in ([-.974,0,.974] if a<0 else [.974,0,-.974])]
        holes.append(rim)
        put=lambda x,z:(x,-.101-.009*(1-abs(x))-.01*(z-height(x))/w,z)
        m.plane(rim,put,'door',board)
        m.band([front(*p) for p in rim],[put(*p) for p in rim],['shade','shade','end','shine','shine','end'],
               lambda i,j:[(0,0),(0,1),(1,1),(1,0)])
    # Open L-cradles. Their sockets replace the corresponding face of the door.
    for x in [-.308,.308]:
        section=[(-.05,.853),(-.277,.853),(-.306,.891),(-.306,1.063),(-.251,1.048),(-.251,.906),(-.05,.906)]
        l,r=x-.052,x+.052
        holes.append(rect(l,.853,r,.906))
        for xx in [l,r]:
            m.plane(section,lambda y,z:(xx,y,z),'end',lambda y,z:((-y-.05)/.26,(1.065-z)/.212))
        for k,(a,b) in enumerate(zip(section,section[1:])):
            c=['shade','edge','wrap','shine','end','rail'][k]
            m.face([(l,*a),(r,*a),(r,*b),(l,*b)],c,rect(.06,.94,.33,.03) if k==2 else square)
    m.plane(edge,front,'door',board,holes)
    # The lower bevel seats on the inner arris of the cradles.
    cross=[(-.108,.921),(-.182,.906),(-.232,.948),(-.233,1.04),(-.193,1.086),(-.111,1.079),(-.082,1.028),(-.082,.956)]
    for x in [-.45,.45]:
        m.plane(cross,lambda y,z:(x,y,z),'end',lambda y,z:((-y-.082)/.151,(1.086-z)/.18))
    for i,j in loop(8):
        a,b=cross[i],cross[j]
        v=lambda p:.02+(1.086-p[1])/.18*.96
        m.face([(-.45,*a),(.45,*a),(.45,*b),(-.45,*b)],'wrap',rect(0,v(a),1,v(b)))
    # Two folds taper and pull apart as they fall from the underside.
    for s in [-1,1]:
        x=s*.033
        base=[(x-.029,-.182,.906),(x+.029,-.182,.906),(x,-.147,.91)]
        tip=[(x+s*.024-.032,-.204,.808),(x+s*.024+.025,-.201,.786 if s==1 else .817),(x+s*.02,-.174,.816)]
        a,b=(.01,.46) if s==-1 else (.51,.97)
        m.face(base,'shade',square[:3]);m.face(tip,'end',square[:3])
        m.band(base,tip,'rag',lambda i,j:rect(a,.015,b,.97))
    return m.orient()

def names(far):
    m=Form('leaf-names'+('-far' if far else ''),16 if far else 84)
    edge=rect(-.55,0,.55,2.3)
    def outer(s):return [(x,s*.08,z) for x,z in edge]
    m.band(outer(-1),outer(1),['shade','edge','shine','side'],lambda i,j:rect(0,0,1,1) if i%2==0 else [(0,1),(0,0),(1,0),(1,1)])
    for s,chart in [(-1,'leaf'),(1,'plainleaf')]:
        proj=lambda x,z:(.5+x/1.1,1-z/2.3)
        if far:
            m.face(outer(s),chart);continue
        ring=outer(s)
        for e,d in [(rect(-.455,.06,.455,2.209),.08),(rect(-.428,.083,.428,2.178),.02)]:
            inset=[(x,s*d,z) for x,z in e]
            for i,j in loop(4):
                q=[ring[i],ring[j],inset[j],inset[i]]
                m.face(q,chart,[proj(x,z) for x,y,z in q])
            ring=inset
        # turned wooden pull grows from the face; no buried base.
        foot=circ(5,-.369,1.024,.036,pi/2)
        grip=circ(5,-.369,1.024,.051,pi/2)
        m.plane(e,lambda x,z:(x,s*.02,z),chart,proj,[foot])
        m.band([(x,s*.02,z) for x,z in foot],[(x,s*.08,z) for x,z in grip],'edge')
        m.plane(grip,lambda x,z:(x,s*.08,z),'end',lambda x,z:((x+.421)/.104,(1.076-z)/.104))
    return m.orient()

def distant_case(m):
    # The left outer stile and its nearly parallel leaf share one outside plane.
    # Keep an actual opening, lining, ceiling and floor even on the distance cut.
    plan=[(-.54,.299),(.548,.299),(.513,-.28),(.746,-.721),(.700,-.747),
          (.456,-.296),(.451,.219),(-.451,.219),(-.454,-.307),(-.538,-.797),(-.59,-.787)]
    lo=[0,0,.042,.211,.211,.183,.237,.237,.183,.211,.211]
    hi=[2.10,2.10,2.059,1.924,1.924,1.946,1.861,1.861,1.946,1.924,1.924]
    a=[(*xy,z) for xy,z in zip(plan,lo)]
    b=[(*xy,z) for xy,z in zip(plan,hi)]
    for i,j in loop(len(plan)):
        chart=['bare','side','scar','edge','panel','side','case','side','panel','edge','side'][i]
        tex=rect(1,1,0,0) if i in (1,4,5,7,10) else square
        m.face([a[i],a[j],b[j],b[i]],chart,rect(1,.998,0,.105) if i==0 else tex)
    for row,c,d in [(a,'rail','bare'),(b,'rail','shade')]:
        m.face(row[5:9],d)
        m.plane(plan[:6]+plan[8:],lambda x,y:row[plan.index((x,y))],c,
                lambda x,y:((x+.6)/1.36,(.30-y)/1.1))
    return m.orient()

def wardrobe(far):
    m=Form('wardrobe-open'+('-far' if far else ''),40 if far else 190)
    def ring(w,d,h):return [(x,y,h) for x,y in rect(-w,-d,w,d)]
    if far:
        return distant_case(m)
    else:
        # The plinth, lining and flared cornice are sections of one case.
        rows=[(.482,.244,0),(.498,.26,.115),(.522,.285,.205),(.509,.27,1.915),
              (.513,.273,1.976),(.55,.30,2.025),(.55,.30,2.1)]
        rings=[ring(*r) for r in rows]
        m.face(rings[0],'shade');m.face(rings[-1],'bare')
        for k,(a,b) in enumerate(zip(rings,rings[1:])):
            if k==2:
                for i,j in [(1,2),(2,3),(3,0)]:
                    m.face([a[i],a[j],b[j],b[i]],'bare' if i==2 else 'side',rect(0,.998,1,.105) if i==2 else square)
            else:
                m.band(a,b,['edge','rail','','rail','shade','rail'][k])
        rim=rect(-.457,.257,.457,1.863)
        put=lambda x,z:(x,-.285+(z-.205)/1.71*.015,z)
        wall=lambda x,z:(x,.222,z)
        outer=rings[2][:2]+rings[3][1::-1]
        mouth=[put(*p) for p in rim]
        m.band(outer,mouth,['shine','edge','edge','edge'],lambda i,j:[(0,1),(0,0),(1,0),(1,1)])
        m.face([wall(*p) for p in rim],'inside')
        for i,j in [(0,1),(2,3)]:
            m.face([mouth[i],mouth[j],wall(*rim[j]),wall(*rim[i])],'bare' if i==0 else 'shade')
        rail=circ(6,-.071,1.661,.034,.083)
        for s in [-1,1]:
            profile=[(mouth[0][1],.257),(.222,.257),(.222,1.863),(mouth[2][1],1.863)]
            m.plane(profile,lambda y,z:(s*.457,y,z),'side',lambda y,z:((y+.285)/.507,(1.863-z)/1.606),[rail])
        for i,j in loop(6):
            a,b=rail[i],rail[j]
            m.face([(-.457,*a),(.457,*a),(.457,*b),(-.457,*b)],'rail',
                rect(.01,(1.692-a[1])/.062,.99,(1.692-b[1])/.062))
    for side,angle in [(-1,100),(1,120)]:
        rad=radians(angle)
        # u runs hinge to free edge, d is positive into the wardrobe when shut.
        def local(u,z,d=.026):
            hinge=.299 if side==1 else .290
            return (side*(.478-u*cos(rad)-d*sin(rad)),-hinge-u*sin(rad)+d*cos(rad),z)
        outline=rect(0,.211,.49,1.924)
        def proj(u,z):return (u/.49,(1.924-z)/1.713)
        m.band([local(*p) for p in outline],[local(*p,-.026) for p in outline],
               ['shade','edge','shine','edge'],lambda i,j:[(0,1),(0,0),(1,0),(1,1)])
        for sign in [-1,1]:
            def point(u,z):return local(u,z,sign*.026)
            chart='scar' if sign<0 and side==1 else 'panel'
            rim=rect(.052,.295,.438,1.85)
            def panel(u,z):return local(u,z,sign*.009)
            for i,j in loop(4):
                a,b=outline[i],outline[j];c,d=rim[j],rim[i]
                m.face([point(*a),point(*b),panel(*c),panel(*d)],chart,[proj(*p) for p in [a,b,c,d]])
            if side==1 and sign==1:
                # D pull. Straps painted at the two ends, nail spacing matches exterior.
                handle=[rect(.329,z-.042,.414,z+.042) for z in [.824,1.156]]
                m.plane(rim,panel,chart,proj,handle)
                a,b=[[panel(*p) for p in foot] for foot in handle]
                d=[local(.329,.774,.136),local(.414,.774,.136),local(.414,.858,.084),local(.329,.858,.084)]
                e=[local(.329,1.126,.084),local(.414,1.126,.084),local(.414,1.212,.136),local(.329,1.212,.136)]
                m.band(a,d,['end','edge','shade','rail'])
                for i,j in loop(4):
                    m.face([d[i],d[j],e[3-j],e[3-i]],'tie',[(0,0),(0,1),(1,1),(1,0)])
                m.band(b,e,['shade','edge','end','rail'])
            else:
                m.face([panel(*p) for p in rim],chart,[proj(*p) for p in rim])
    return m.orient()

def rug():
    m=Form('doormat',44)
    outline=[(-.593,-.358),(-.521,-.398),(-.123,-.38),(.222,-.399),(.579,-.376),(.6,-.136),
             (.571,.157),(.594,.37),(.198,.392),(-.201,.375),(-.566,.40),(-.60,.181)]
    z=[.027,.036,.028,.04,.026,.034,.027,.039,.031,.034,.026,.037]
    top=[(x,y,z[i]) for i,(x,y) in enumerate(outline)]
    bottom=[(.988*x,.983*y,0) for x,y in outline]
    def tex(x,y):return (.5+x/1.2,.5-y/.8)
    m.plane(outline,lambda x,y:top[outline.index((x,y))],'rug',tex)
    m.plane(outline,lambda x,y:bottom[outline.index((x,y))],'rug',tex)
    m.band(bottom,top,'rug',lambda i,j:rect(.01,.11,.89,.062))
    return m.orient()

def path(b):
    m=Form('path-b' if b else 'path',44,True)
    left,right=([
      [.485,.462,.538,.439,.494,.548,.442,.475,.527,.485],
      [.485,.547,.491,.53,.431,.505,.475,.539,.462,.485]] if b else [
      [.485,.539,.459,.506,.55,.439,.482,.541,.497,.485],
      [.485,.451,.536,.478,.519,.457,.531,.482,.549,.485]])
    xs=[-2,-1.63,-1.27,-.75,-.33,.24,.76,1.24,1.59,2]
    rows=[]
    for i,x in enumerate(xs):
        y=.015*sin(pi*i/3) if b else -.013*sin(pi*i/3)
        rows.append([(x,-left[i],.005),(x,y,.015),(x,right[i],.005)])
    def project(x,y,z):return ((x+2)/4,.5-y/1.10)
    for a,c in zip(rows,rows[1:]):
        for i in range(2):
            points=[a[i],c[i],c[i+1],a[i+1]]
            m.face(points,'path'+str(int(b)),[project(*p) for p in points])
    # Detached flecks sit outside the narrow places of the worn margin.
    for i,s in ([(1,-1),(3,-1),(4,1),(6,-1)] if b else [(1,1),(2,-1),(5,-1),(5,1)]):
        x=xs[i];y=s*.519
        points=[(x-.036,y,.005),(x-.009,y-.018,.005),(x+.028,y+.003,.005),(x+.006,y+.021,.005)]
        m.face(points,'brick',rect(.12,.58,.67,.18))
    return m.orient()

def feet():
    m=Form('feet',36,True)
    outline=[(.012,.254),(.053,.199),(.144,.169),(.208,.114),(.313,.063),
          (.524,.023),(.685,.058),(.781,.008),(.864,.004),(.973,.057),
          (.941,.193),(.975,.309),(.748,.535),(.728,.68),(.792,.862),(.658,.965),
          (.395,.987),(.278,.901),(.195,.595),(.059,.402)]
    for i in range(2):
        s=1 if i else -1
        def put(u,v):return s*(.15-(u-.5)*.112),(v-.5)*.282,.01
        m.plane(outline,put,'foot'+str(i),lambda u,v:(u if i==0 else 1-u,v))
    return m.orient()
def slivers():
    m=Form('slivers',36)
    for k,(a,b,c,d,w,z) in enumerate([(-.14,-.05,.098,-.044,.026,.032),(-.116,-.013,.14,-.012,.028,.035),(-.139,.027,.12,.021,.023,.03)]):
        base=[(a,b+.004,0),(c,d,0),(c-.005,d+w,0),(a+.008,b+w,0)]
        top=[(a+.008,b+.001,z),(a+.015,b+w,z*.92)]
        m.face(base,'shade')
        m.face([top[0],base[1],base[2],top[1]],'rail' if k==1 else 'shine',[(0,1),(0,0),(1,0),(1,1)])
        m.face([base[0],base[3],top[1],top[0]],'end')
        m.face([base[0],base[1],top[0]],'edge',[(0,1),(0,0),(1,1)])
        m.face([base[3],base[2],top[1]],'side',[(0,1),(0,0),(1,1)])
    return m.orient()

def bricks():
    m=Form('bricks',48)
    # Share the contact perimeter so there is no hidden geometry at the joint.
    shape=[(-.118,-.037),(-.099,-.054),(.117,-.053),(.115,.054),(-.114,.051)]
    rings=[]
    for a,fx,fy,z in [(-.041,.976,.971,0),(-.041,1,1,.055),(.015,.886,.762,.064),
                      (.083,1,.975,.074),(.083,.961,.93,.13)]:
        rings.append([(fx*x*cos(a)-fy*y*sin(a),fx*x*sin(a)+fy*y*cos(a),z) for x,y in shape])
    for i,chart in [(0,'shade'),(-1,'lightrock')]:
        m.plane(shape,lambda x,y:rings[i][shape.index((x,y))],chart,lambda x,y:(.5+x/.24,.5-y/.113))
    for k,(a,b) in enumerate(zip(rings,rings[1:])):
        def course(i,j):
            u0,u1=[(.25,.37),(.02,.99),(.46,.96),(.99,.01),(.04,.51)][i]
            if k==0:u0,u1=u1,u0
            return rect(u0,[1,.19,.97,.92][k],u1,[.04,.03,.78,.005][k])
        m.band(a,b,'shade' if k==2 else 'brick',course)
    return m.orient()

def keepsakes():
    m=Form('keepsakes',120)
    # Button with worn bevel and drilled detail baked in.
    outline=circ(10,-.074,.041,.025,pi/10)
    def cap(x,y):return (x,y,.015)
    tex=lambda x,y:(.5+(x+.074)/.05,.5-(y-.041)/.05)
    m.plane(outline,cap,'button',tex)
    m.plane(outline,lambda x,y:(x,y,0),'end',tex)
    m.band([(x,y,0) for x,y in outline],[cap(x,y) for x,y in outline],'brick',lambda i,j:rect(.03,.82,.40,.06))
    # Short hexagonal pencil with a sharpened point.
    def pen(x,y,z):
        return (x*.927-y*.375-.006,.375*x+.927*y-.027,.009+z)
    section=circ(6,0,0,.01039,0)
    m.plane(section,lambda y,z:pen(-.06,y,z),'end',lambda y,z:(.5+y/.021,.5-z/.019))
    for i,j in loop(6):
        a,b=section[i],section[j]
        v=lambda p:(.5-.49*p[1]/.009) if abs(a[1]-b[1])>.0001 else .5-.36*p[1]/.009+.22*p[0]/.011
        m.face([pen(-.06,*a),pen(.032,*a),pen(.032,*b),pen(-.06,*b)],'pencil',rect(0,v(a),.765,v(b)))
        m.face([pen(.032,*a),pen(.032,*b),pen(.06,0,0)],'pencil',[(.765,.07),(.765,.93),(1,.5)])
    # Off-axis projection puts the large painted catchlight on the upper dome.
    rings=[]
    for k in range(4):
        theta=(k+.5)*pi/4
        rings.append([(.083+x,.033+y,.02+.02*cos(theta)/cos(pi/8)) for x,y in circ(8,0,0,.02*sin(theta)/cos(pi/8),pi/8)])
    def ball(p):
        x,y,z=p
        return (.5+((x-.083)+.087*(y-.033)-.081*(z-.02))/.041,.5-(.34*(y-.033)+.94*(z-.02))/.044)
    for i in [0,3]:
        ring=rings[i]
        for j in range(1,len(ring)-1):
            q=[ring[0],ring[j],ring[j+1]]
            m.face(q,'glass',[ball(p) for p in q])
    for a,b in zip(rings,rings[1:]):
        for i,j in loop(8):
            q=[a[i],a[j],b[j],b[i]]
            m.face(q,'glass',[ball(p) for p in q])
    return m.orient()

def powder():
    m=Form('powder',44)
    # A single fan from the high point on the wall, down into ragged tongues.
    outer=[(-.40,0),(-.366,-.066),(-.266,-.083),(-.231,-.158),(-.137,-.147),(-.102,-.251),
      (-.034,-.3),(.033,-.218),(.099,-.196),(.176,-.234),(.153,-.127),(.264,-.135),(.328,-.065),(.40,0)]
    tip=(-.044,0,.09)
    uvmap=lambda x,y:((x+.40)/.80,-y/.3)
    m.plane(outer,lambda x,y:(x,y,0),'shade',uvmap)
    for i,j in loop(len(outer)):
        a,b=outer[i],outer[j]
        m.face([(*a,0),(*b,0),tip],'dust' if j else 'lightrock',
               [uvmap(*a),uvmap(*b),uvmap(*tip[:2])] if j else [(0,1),(1,1),(.47,0)])
    for x,y,r in [(-.295,-.15,.028),(.252,-.193,.024),(.123,-.272,.018)]:
        pts=[(u,v,0) for u,v in circ(4,x,y,r,.31)]
        m.face(pts,'shade')
        for i,j in loop(4):
            m.face([pts[i],pts[j],(x-.25*r,y+.25*r,r*.91)],'dust' if i!=0 else 'lightrock',[(0,.88),(.3,.8),(.16,.28)])
    return m.orient()

def make_set():
    return [f(b) for f in [lowdoor,names,wardrobe] for b in (False,True)]+[rug(),path(False),path(True),feet(),slivers(),bricks(),keepsakes(),powder()]
