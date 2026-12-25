from mathutils.geometry import delaunay_2d_cdt
def gate(far):
    m=Model('gateleaf',far)
    if far:
        a=rect(1.5,0,0,1.5,.137)
        b=rect(1.5,0,6,1.5,.096)
        m.sleeve(a,b,['front',wood(5),'gateback',wood(6)])
        m.face(b,wood(1));m.face(a,wood(7))
        return m
    # Continuous section, four shoulders in the ironwork front and rear.
    # The middle front is triangulated around the raised weight and pivot.
    levels=[(0,.100),(108,.1),(113,.148),(140,.15),(145,.102),
            (393,.106),(408,.149),(432,.144),(437,.098),
            (489,.1),(493,.15),(517,.144),(522,.103),
            (570,.098),(575,.144),(599,.15),(603,.10),(624,.095)]
    def pt(x,v,d):return (x,d,6*(624-v)/624)
    def tex(x,v,back=False):
        if back:return uv('back',x/3,(v-145)/248)
        return uv('front',x/3,v/624)
    crest=[(0,8),(.37,2),(1.12,6),(1.85,0),(2.74,4),(3,10)]
    def row(i,s):
        v,d=levels[i]
        return [pt(x,y,s*d) for x,y in (crest if not i else [(0,v),(3,v)])]
    # clip the irregular top plank ends into the pale rim
    for i in range(len(levels)-1):
        v,d=levels[i];w,e=levels[i+1]
        for s in [-1,1]:
            mid=v==145
            if mid and s<0:
                extra=[(.13,346,.15),(1,359,.15),(1.91,346,.15),(.98,220,.147),(2.61,201,.15),(2.61,237,.15)]
                points=[(0,v,-d),(3,v,-d),(3,w,-e),(0,w,-e)]+[(x,y,-h) for x,y,h in extra]
                # CDT vertex order can differ
                coords,_,fs,mapping,*_=delaunay_2d_cdt([Vector((x,y/104)) for x,y,_ in points],[],[],0,1e-6)
                for face in fs:
                    face=[points[mapping[k][0]] for k in face]
                    m.face([pt(*p) for p in face],[tex(x,y) for x,y,h in face])
            else:
                p=row(i,s)+row(i+1,s)[::-1]
                # Let the worn edge roll two pixels into its neighbours
                expand=1.85 if abs(e-d)>.03 else 0
                m.face(p,[tex(x,624-z*104+(-expand if abs(y)==d else expand),mid) for x,y,z in p])
        for k in [0,-1]:
            p=[row(i+1,-1)[k],row(i,-1)[k],row(i,1)[k],row(i+1,1)[k]]
            t=part('iron',.25,.2,.44,.77) if d>.13 and e>.13 else wood(5 if k==0 else 4,max(0,v-2)/624,min(624,w+2)/624)
            m.face(p,t)
    for i in range(len(crest)-1):
        m.face([row(0,-1)[i],row(0,-1)[i+1],row(0,1)[i+1],row(0,1)[i]],wood(0,i/6,(i+1)/6))
    m.face(row(-1,-1)+row(-1,1)[::-1],wood(7))
    return m
def pan(far):
    m=Model('pan',far)
    def octet(d,c,h):
        return [(x,y,h) for x,y in [(d,c),(c,d),(-c,d),(-d,c),(-d,-c),(-c,-d),(c,-d),(d,-c)]]
    def rim(d,c,h,k=0):
        a=octet(d,c,h)
        result=[]
        for i,(p,q1) in enumerate(zip(a,a[1:]+a[:1])):
            result.append(p)
            if i%2:
                x,y,z=np.add(p,q1)*.5
                result.append((x*(1-.009*k),y*(1-.01*k),h-.015*k))
        return result
    # Split long frame sections to keep the illustrated rivets in scale.
    if far:
        a=octet(4,2.90,-.3);b=octet(4,2.90,.30)
        m.face(b,project(b,'smallpan'))
        for i in range(8):
            j=(i+1)%8
            if i%2:
                m.face([a[i],a[j],b[j],b[i]],'iron')
                continue
            # Fork the shading at a pair of raised points per anchor.
            p,q1=np.array(b[i]),np.array(b[j])
            offset=(p+q1)*[.012,.012,0]+[0,0,.139]
            c=.575*p+.425*q1+offset
            d=.425*p+.575*q1+offset
            m.face([p,q1,d,c],part('chain',0,0,.24,1))
            m.face([a[i],a[j],q1,d,c,p],[uv('iron',u,v) for u,v in [(0,1),(1,1),(1,.13),(.575,0),(.425,0),(0,.13)]])
        return m
    A=rim(4,2.9,-.30)
    B=rim(4,2.9,.204,1)
    C=rim(3.93,2.86,.302,1)
    D=rim(3.51,2.67,.30)
    def framed(a,b,t,u):
        for i in range(12):
            j=(i+1)%12
            m.face([a[i],a[j],b[j],b[i]],t if i%3 else u)
    framed(A,B,part('iron',1,.07,.16,1),part('iron',.02,0,.5,1))
    framed(B,C,part('iron',.01,0,.95,.225),part('iron',.5,0,.98,.16))
    framed(C,D,part('iron',.06,1,.92,0),part('iron',.34,1,.74,0))
    # The entire stone field, bevel and lead share one projected UV space
    for j in range(4):
        a=j*pi/2
        def R(x,y,z):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
        def paint(face):
            def coord(x,y,z):
                r=.999 if z>.32 else (1.015 if abs(x)+abs(y)<3 else 1)
                return uv('pan',abs(x)*r/3.958,abs(y)*r/3.958)
            m.face(face,[coord(*p) for p in face])
        arc=[R(1.51*x,1.51*y,.30) for x,y in dots(24)[:7]]
        raised=[R(1.45*x,1.45*y,.346) for x,y in dots(24)[:7]]
        edge=[R(3.51,0,.3),R(3.51,2.67,.3),R(2.67,3.51,.3),R(0,3.51,.3)]
        paint(edge+arc[::-1])
        for i in range(6):paint([arc[i],arc[i+1],raised[i+1],raised[i]])
        paint(raised+[(0,0,.346)])
        # Four sagging bridles over the cut corners, throat curls inwards.
        # Each segment presents a broad illustrated face, not a stack of rings.
        rings=[]
        path=[(-.87,-.16,.404,0),(-.59,-.04,.354,0),(-.23,.105,.394,.02),(.037,.076,.35,.59),(.085,.056,.13,1.42),(.084,.011,-.11,1.61),(.062,.016,-.259,1.6)]
        for d,f,h,t in path:
            ring=[]
            for side,w in [(-1,1),(1,1),(1,-1),(-1,-1)]:
                r=3.45+(d+.054*w*sin(t))/sqrt(2)
                k=(f+side*.105)/sqrt(2)
                ring.append(R(r+k,r-k,h+.054*w*cos(t)))
            rings.append(ring)
        for i in range(len(rings)-1):
            u=[0,.27,.55,.82,0,.24,.45]
            t=part('chain',u[i],0,u[i+1] if u[i+1] else 1,1)
            m.sleeve(rings[i],rings[i+1],[t,wood(6,0,.13),t,wood(7,.1,.25)],turn=True)
        m.face(rings[0],part('iron',0,0,.07,.5));m.face(rings[-1],wood(6,0,.1))
    return m
def ladder(far):
    m=Model('ladder',far)
    for side in (-1,1):
        x=.275*side
        if far:
            x=.268*side
            m.face([(x-.042,-side*.008,0),(x-.042,-side*.008,1.8),(x+.042,side*.042,1.8),(x+.042,side*.042,0)],'pole')
        else:
            for i,(dy,height) in enumerate([(0,0),(.014*side,.9),(0,1.8)]):
                t=rect(x-(.012*side if i==1 else 0),dy,height,.035,.035)
                if i:
                    a=(i-1)*.5
                    r=part('pole',a,0,a+.5,1)
                    m.sleeve(last,t,[r,wood(5,a,a+.5),r,wood(4,a,a+.5)],turn=True)
                last=t
    for i in range(5):
        z=.18+i*.36
        j=1-abs(.9-z)/.9
        def section(s):
            x=s*(.24-.012*j);y=s*.014*j
            return [(x,y-.034,z-.038),(x,y+.034,z-.038),(x,y+.034,z+.038),(x,y-.034,z+.038)]
        if far:
            if i in (1,3):
                m.face([(-.24,-.03,z-.042),(.24,-.03,z-.042),(.24,.03,z+.042),(-.24,.03,z+.042)],wood(3,.1,.4))
        else:
            l=.115*i
            m.sleeve(section(-1),section(1),[wood(7,l,l+.23),wood(4,l,l+.23),wood(0,l,l+.23),wood(3,l,l+.23)],turn=True)
    return m
def rail(far):
    m=Model('rail',far)
    # End posts are split down their centre line. The gaps are open
    # mortises in one skin, no hidden skins at rail/post junctions.
    def p(i,j,s=-1):
        x=[-2,-1.91,-.092,.092,1.91,2][i]
        bend=[0,-.004,.037,.037,-.004,0][i]
        z=[0,.305,.414,.816,.95][j]-[0,.005,.047,.047,.005,0][i]*[0,.65,.8,.8,1][j]
        return (x+bend*(1-z),s*.08,z)
    def panel(i,j,k,l,tex,s):
        a=[p(i,j,s),p(k,j,s),p(k,l,s),p(i,l,s)]
        m.face(a,tex)
    if far:
        for i in [0,2,4]:
            s=1 if i==0 else -1
            m.face([p(i,0,s),p(i,4,s),p(i+1,4,-s),p(i+1,0,-s)],'bound' if i==2 else wood(3,0,.31))
        for i,j in [(1,3),(3,3),(1,1)]:
            def R(k,l):
                x,y,z=p(k,l)
                return (x,(.047 if l!=j else -.047)*(1 if i==1 else -1),z+(.012 if l!=j else -.012))
            m.face([R(i,j),R(i+1,j),R(i+1,j+1),R(i,j+1)],wood(3 if j==3 else 4,.22,.86))
        return m
    def edge(i,j,k,l,t):
        m.face([p(i,j),p(k,l),p(k,l,1),p(i,j,1)],t)
    levels=[[0,4],[0,1,2,3,4],[0,1,2,3,4],[0,1,2,3,4],[0,3,4],[0,4]]
    for i in [0,2,4]:
        for s in (-1,1):
            a=[(i,j) for j in levels[i]]+[(i+1,j) for j in levels[i+1][::-1]]
            t=part('bound',.18,0,.84,1) if i==2 else wood(3,.07,.44,.5 if i==0 else 0,1 if i==0 else .5)
            m.face([p(k,j,s) for k,j in a],[uv(t,p(k,j,s)[2]/.95,k-i) for k,j in a])
        edge(i,4,i+1,4,wood(0,.20,.27))
        edge(i,0,i+1,0,wood(7,.34,.41))
    for i in [1,2,3,4]:
        for j,k in ([(0,1),(2,3)] if i<=3 else [(0,3)]):
            edge(i,j,i,k,wood(4,.278,.573))
    # Torn tenon where the right lower bar sheared off.
    def splinter(s):
        return [p(3,1,s),(.26,s*.079,.28),(.325,s*.071,.357),(.245,s*.079,.39),p(3,2,s)]
    for s in (-1,1):
        end=splinter(s)
        m.face(end,project(end,wood(4,.2,.307),(0,2)))
    m.sleeve(splinter(-1),splinter(1),[wood(i,.14,.226) for i in [7,5,3,1,4]],omit=(4,))
    for i,j in [(1,3),(3,3),(1,1)]:
        for s in (-1,1):
            t=wood(2 if j==3 else 4,.05 if i==1 else .94,.65 if i==1 else .28)
            panel(i,j,i+1,j+1,t,s)
        edge(i,j,i+1,j,wood(6,.27,.87))
        edge(i,j+1,i+1,j+1,wood(0,.12,.76))
    return m
def bridge(far):
    m=Model('bridge',far)
    if far:
        # Plank ends sit inside the join, leaving the walking gaps.
        a=rect(0,1,-.133,.874,.984)
        b=rect(0,1,.008,.866,.979)
        m.sleeve(a,b,[wood(4),wood(5),wood(4),wood(5)])
        m.face(b,part('deck',0,0,1,.75))
        m.face(a,wood(5,0,1,0,3))
    else:
        for i in range(6):
            y=(i+.5)/3
            a=[-.90,-.833,-.87,-.891,-.827,-.884][i]
            b=[.84,.90,.883,.859,.89,.82][i]
            d=[.009,-.018,.007,.018,-.016,-.009][i]
            w=[.136,.147,.139,.14,.135,.141][i]
            z=[0,-.018,.009,-.006,.012,-.014][i]
            outline=[(a,y-w+d,z),(b,y-w-d,z+d*.54),(b-.016,y+w-d,z+d*.54),(a+.024,y+w+d,z)]
            if i in (0,2,5):
                outline[0]=(a+.105,y-w+d,z)
                outline.append((a,y-w+.084+d,z))
            g=[(x,t,-.105) for x,t,z in outline]
            s=[.11,.65,.8,.03,.24,.95][i]
            r=s+(.58 if s<.42 else -.58)
            m.face(outline,project(outline,wood([1,3,0,2,1,2][i],s,r)))
            m.face(g,project(g,wood(6,s,r)))
            m.sleeve(g,outline,[wood(5,s,r),wood(4,.13,.23),wood(4,s,r),wood(6,.33,.48),wood(3,.16,.21)])
    for s in (-1,1):
        x=.794*s
        if far:
            for a,b in [(.852,.951)]:
                m.face([(x+.026,0,a),(x+.026,2,a),(x-.026,2,b),(x-.026,0,b)],part('rope',0,0,.69,1))
            m.face([(x-.032,1+.034*s,0),(x-.032,1+.034*s,.91),(x+.032,1-.034*s,.91),(x+.032,1-.034*s,0)],part('rope',0,0,.40,1))
        else:
            m.line((x,0,-.144),(x,2,-.144),.078,part('rope',0,0,.59,1),part('shade',0,0,.74,1))
            def ring(y,height):
                return [(x+i*.032,y,height+j*.032) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            for j in range(2):
                t=part('rope',j*.365,0,j*.365+.365,1)
                u=part('shade',j*.415,0,j*.415+.415,1)
                m.sleeve(ring(j,.876+.045*j),ring(j+1,.921-.045*j),[u,t,t,u],turn=True)
            m.line((x,1,-.105),(x,1,.89),.052,part('rope',0,0,.42,1),part('shade',0,0,.44,1))
    return m
def basket(far):
    m=Model('basket',far)
    A=rect(0,0,-.16,1.2,1.2)
    if far:
        B=rect(0,0,0,1.2,1.2)
        m.sleeve(A,B,wood(4),omit=(1,3))
        m.face(B,'deck')
        m.face(A,wood(5,0,1,0,3))
        for s in (-1,1):
            m.face([(s*1.2,-1.2,-.16),(s*1.2,1.2,-.16),(s*1.083,1.2,.25),(s*1.083,-1.2,.25)],'weave')
    else:
        # U section from outer binding around the wicker rims into
        # the floor. The exposed ends have the same U, no inner caps.
        def sec(y,k):
            return [(x,y,z) for x,z in [(-1.2,-.16),(1.2,-.16),(1.2,.22+k),(1.165,.25+k),(1.04,.25+k),(1.04,0),(-1.04,0),(-1.04,.25+k),(-1.165,.25+k),(-1.2,.22+k)]]
        def end(y):
            row=sec(y,0)
            for indices,t in [([0,1,5,6],wood(4,.075,.91)),([1,2,3,4,5],part('bound',.35,0,.65,1)),([6,7,8,9,0],part('bound',.35,0,.65,1))]:
                a=[row[i] for i in indices]
                m.face(a,project(a,t,(0,2)))
        end(-1.2);end(1.2)
        for i in range(2):
            a=i*.5
            b=a+.5
            t=part('weave',a,0,b,1)
            u=part('rope',a,0,b,1)
            m.sleeve(sec(-1.2+1.2*i,-.028*i),sec(1.2*i,-.028*(1-i)),[wood(4,a,b,0,4),t,u,wood(1,a,b),part(t,0,1,1,0),part('deck',a,0,b,1),t,wood(1,b,a),u,part(t,0,1,1,0)],turn=True)
    for s in (-1,1):
        for k in (-1,1):
            a=np.array([s*1.12,k*1.127,.25])
            b=np.array([s*.064,k*.039,3.49])
            if far:
                d=np.array([.049,-s*k*.034,0])
                m.face([a-d,b-d,b+d,a+d],'rope')
            else:
                # Horizontal sections terminate exactly on the wicker.
                c=a+(b-a)*.055
                def R(g,w):return rect(*g,w,w)
                lashing='red' if s==1 and k==-1 else part('bound',.389,0,.612,1)
                m.sleeve(R(a,.059),R(c,.045),[lashing]*4)
                m.sleeve(R(c,.045),R(b,.04),['rope','shade','shade','rope'],turn=True)
    if far:
        m.face([(-.06,-.05,3.65),(-.06,-.05,4),(.06,.05,4),(.06,.05,3.65)],part('rope',0,0,.125,1))
        m.face([(-.14,0,3.46),(.14,0,3.46),(.14,0,3.7),(-.14,0,3.7)],part('iron',0,0,.28,1))
        return m
    # Octagonal iron eye, front and back annuli connected on both rims
    def eye(i,r,d):
        x,z=dots(8,pi/8)[i%8]
        return (x*r,d,3.6+z*r)
    for i in range(8):
        for y in [-.05,.05]:
            m.face([eye(i,.173,y),eye(i+1,.173,y),eye(i+1,.087,y),eye(i,.087,y)],part('iron',.26 if i%2 else .07,0,.4 if i%2 else .2,1))
        for r in [.173,.087]:
            m.face([eye(i,r,-.05),eye(i+1,r,-.05),eye(i+1,r,.05),eye(i,r,.05)],wood(3 if i<4 else 6,.12,.26))
    a=rect(0,0,3.7598,.06,.05)
    b=rect(0,0,4,.06,.05)
    m.sleeve(a,b,part('rope',0,0,.074,1),turn=True)
    return m
def eaves(far):
    m=Model('eaves',far)
    # The bearer pair stops short of the back. Their undersides touch
    # the slab at zero. The fascia zigzags around the board ends.
    if far:
        points=[(-2,-.32,0),(2,-.32,0),(2,.5,.205),(-2,.5,.205)]
        top=[(-2,-.32,.08),(2,-.32,.08),(2,.5,.30),(-2,.5,.30)]
        m.face(top,'roof');m.face(points,wood(6,0,1,0,2))
        m.sleeve(points,top,[wood(4),None,wood(5),None])
        for x in (-.89,.89):
            a=[(x-.204,-.32,0),(x-.204,.4,0),(x-.204,.5,.205)]
            m.face(a,project(a,wood(5),(1,2)))
            m.face([a[1],(x+.204,.4,0),a[2]],project([a[1],(x+.204,.4,0),a[2]],wood(5),(0,2)))
        return m
    lengths=[-.327,-.263,-.35,-.288,-.309,-.24,-.346,-.262,-.312,-.327]
    def sec(i):
        x=-2+4*i/9
        y=lengths[i]
        h=.08+(.0 if i in (0,9) else .014*sin(i*4.1))
        return [(x,y,0),(x,.5,.203),(x,.5, .3-(.009*(i%2) if i<9 else 0)),(x,y,h)]
    for i in range(9):
        a,b=i/9,(i+1)/9
        p,r=sec(i),sec(i+1)
        m.sleeve(p,r,[None if i in [2,6] else wood(6,a,b,0,2),wood(5,a,b),part('roof',a,0,b,1),wood(4,a,b)],turn=True)
        if i in [2,6]:
            x,y=p[0][:2];X,Y=r[0][:2]
            # tapered feet; use the ten spare faces for the return
            g=(x,.4,0);G=(X,.4,0)
            m.face([p[0],r[0],G,g],wood(6,a,b,0,2))
            m.face([p[0],g,p[1]],project([p[0],g,p[1]],wood(5,a,a+.24),(1,2)))
            m.face([r[0],G,r[1]],project([r[0],G,r[1]],wood(5,a,a+.24),(1,2)))
            m.face([g,G,r[1],p[1]],wood(4,a,b))
    return m
def chest(far):
    m=Model('chest',far)
    if far:
        a=rect(0,0,0,.5,.300)
        b=rect(0,0,.535,.5,.300)
        m.face(b,[uv('chest',v,u) for u,v in [(0,.713),(1,.713),(1,.29),(0,.29)]])
        m.face(a,wood(7,0,.41))
        m.face([a[0],a[1],b[1],b[0]],[uv('chest',v,u) for u,v in [(0,1),(1,1),(1,.713),(0,.713)]])
        m.face([a[2],a[3],b[3],b[2]],[uv('chest',v,u) for u,v in [(1,0),(0,0),(0,.29),(1,.29)]])
        for i in [1,3]:m.face([a[i],a[(i+1)%4],b[(i+1)%4],b[i]],wood(1,.05,.38,0,4))
        return m
    # Bent lid and rebate share the same edge rings as the foot.
    sections=[-.5,-.384,-.256,.256,.384,.5]
    def arch(x,i):
        k=[-.019,0,.004,.004,0,-.015][i]
        b=.316+k
        a=-.276-k
        return [(x,y,z) for y,z in [(b-.027,.01444+k*.76),(b,.343),(b-.007,.444+k),(.19,.53+k),(.024,.556+k),(-.151,.529+k),(a+.009,.452+k),(a,.343),(a+.02,.01444+k*.76)]]
    def get(a,j):return uv('chest',[0,56/238,.29,.39,.50,.605,.708,183/238,1][j],a+.5)
    for i,x in enumerate(sections):
        p=arch(x,i)
        if i==0 or i==5:
            m.face(p,project(p,wood(2,.38,.79,0,4.8),(1,2)))
        if i:
            for j in range(8):
                m.face([last[j],p[j],p[j+1],last[j+1]],[get(sections[i-1],j),get(x,j),get(x,j+1),get(sections[i-1],j+1)])
            m.face([last[8],p[8],p[0],last[0]],wood(6,sections[i-1]+.5,x+.5,0,2))
        last=p
    A=[(x*.112,-.274,.315+y*.112) for x,y in dots(8,pi/8)]
    B=[(x*.101,-.32,.315+y*.101) for x,y in dots(8,pi/8)]
    m.sleeve(A,B,[wood(3 if i<3 else 6,.2,.28) for i in range(8)])
    m.face(B,project(B,'seal',(0,2)))
    return m
def sign(far):
    m=Model('sign',far)
    if far:
        p=[(-.34,-.125,.83),(.35,-.125,.83),(.35,-.057,1.283),(-.34,-.057,1.283)]
        back=[(x,y+.183,z) for x,y,z in p]
        m.face(p,'farnotice');m.face(back,wood(3,.1,.49,0,2))
        m.sleeve(p,back,[None,wood(5,.14,.25),wood(1),None])
        m.face([(-.128,-.004,-.3),(-.063,.017,.84),(.072,.017,.84),(.036,-.004,-.3)],wood(4,0,.36))
        m.face([(-.042,-.093,-.3),(.01,-.046,.84),(.01,.087,.84),(-.042,.07,-.3)],wood(5,0,.4))
        return m
    for i,(x,y,z,h,k) in enumerate([(-.017,0,-.3,.08,.079),(-.041,-.022,.26,.072,.064),(.038,.041,.805,.065,.059),(.012,.102,1.30,.057,.059)]):
        p=rect(x,y,z,h,k)
        if i:
            a,b=[0,.35,.7][i-1],[.35,.70,1][i-1]
            m.sleeve(last,p,[wood(t,a,b) for t in [[6,7,6,5],[3,5,4,2],[4,4,4,3]][i-1]],turn=True)
        last=p
    m.face(p,wood(1,.3,.42))
    def lean(x,z,d=0):return (x,-.112+(z-.805)*.124+d,z)
    outline=[(-.329,.809),(.302,.851),(.35,.887),(.35,1.045),(.315,1.05),(.338,1.268),(.266,1.291),(-.35,1.248),(-.334,1.024),(-.302,1.02)]
    p=[lean(*v) for v in outline]
    r=[lean(*v,.094) for v in outline]
    for face in [p,r]:
        m.face(face,[uv('wood',.08+(x+.35)*.81,(4.98-(z-.83-.06*x)*4.6)/8) for x,y,z in face])
    m.sleeve(p,r,[wood(j,.1,.39) for j in [6,4,4,5,4,1,0,3,6,3]])
    # single curled ragged sheet pulled out from the stock
    sheet=[(-.17,1.219,-.024),(.20,1.195,-.025),(.19,1.065,-.038),(.22,.905,-.067),(.094,.918,-.059),(-.063,.88,-.078),(-.19,.91,-.061),(-.157,1.053,-.033)]
    m.face([lean(*a) for a in sheet],[uv('notice',(x+.19)/.41,(1.218-z-.046*x)/.335) for x,z,d in sheet])
    tie=[rect(.252,-.069,1.278,.023,.022),rect(.296,-.118,1.135,.024,.023),rect(.256,-.152,.949,.021,.021)]
    for i in range(2):
        m.sleeve(tie[i],tie[i+1],part('red',i*.3,0,i*.3+.327,1),turn=True)
    m.face(tie[-1],part('red',.52,0,.66,1))
    return m
def weight(m,x,y,z,r,h,n=6,turn=.19):
    a=poly(x,y,z,r,r,n,turn)
    b=poly(x+.003,y+.003,z+h,r*.737,r*.737,n,turn)
    m.sleeve(a,b,[part('iron',.276 if i%2 else .57,.06,.4 if i%2 else .76,.97) for i in range(n)])
    m.face(b,project(b,'seal'))
def counter(far):
    m=Model('counter',far)
    if far:
        a=rect(0,0,0,2.043,.435)
        b=rect(0,0,.95,2.087,.477)
        m.sleeve(a,b,['farstall',part('planks',0,0,.4,1),'planks',part('planks',0,0,.4,1)])
        m.face(a,wood(6,0,1,0,2))
        # Closed six-point ridge catches both piles above the silhouette
        c=[(-.727,-.072,1.07),(.43,-.213,1.041),(1.46,-.085,1.045),(1.39,.18,1.08),(.4,.165,1.04),(-.692,.26,1.09)]
        for face in [[b[0],b[1],c[2],c[1],c[0]],[b[1],b[2],c[3],c[2]],[b[2],b[3],c[5],c[4],c[3]],[b[3],b[0],c[0],c[5]]]:
            m.face(face,[uv(wood(1,0,1,0,3),(x+2.1)/4.2,.5-y) for x,y,z in face])
        m.face(c[:2]+c[4:], 'bundle')
        m.face(c[1:5],wood(2,.14,.36))
        return m
    def ring(h,w,z,j=0):
        return [(x,y,z+d*j) for x,y,d in [(-h,-w+.011,-.009),(-.56,-w+.017,.0),(h,-w,-.014),(h,w,-.004),(.44,w-.016,-.015),(-h,w-.012,.0)]]
    sets=[ring(2.04,.5,0),ring(2.028,.461,.128,1),ring(1.974,.408,.17,1),ring(1.975,.409,.769,1),ring(2.083,.458,.79,1),ring(2.1,.46,.912,1),ring(2.062,.432,.954)]
    for j,(a,b) in enumerate(zip(sets,sets[1:])):
        for i in range(6):
            k=(i+1)%6
            l,r=(a[i][0]+2.1)/4.2,(a[k][0]+2.1)/4.2
            if i in [2,5]:l,r=.1,.38
            if j==2:
                t=part('planks',0,0,1 if i not in [2,5] else .44,1)
                if i in [0,4]:t=part('planks',.7,0,0,1)
            else:t=wood([6,3,4,7,3,0][j],l,r)
            m.face([a[i],a[k],b[k],b[i]],t)
    m.face(sets[0],project(sets[0],wood(5,0,1,0,3)))
    m.face(sets[-1],project(sets[-1],wood(0,0,1,0,3)))
    for i,(x,y,r,h) in enumerate([(-.552,.072,-.188,.107),(-.065,.173,.098,.146),(.421,-.123,.26,.081)]):
        def bundle(z,s,t,shift):
            return [(x+c*cos(r)-d*sin(r)+shift,y+c*sin(r)+d*cos(r),z) for c,d in [(-s,-t),(s,-t),(s,t),(-s,t)]]
        a=bundle(.954,.201,.144,0);b=bundle(.954+h*.64,.212,.157,.009)
        c=bundle(.954+h,.193,.15,-.009)
        m.sleeve(a,b,part('leaves',0,.29,1,1));m.sleeve(b,c,part('leaves',0,0,1,.29));m.face(c,'bundle')
    # folded keeper's cloth. All hems are one surface, visible on both sides
    rows=[(.254,.981),(-.464,.983),(-.486,.858),(-.456,.552),(-.479,.292)]
    for i,(y,z) in enumerate(rows):
        p=[(-1.52+.203*j+.012*sin(i+j),y-(.014 if i>=2 and j%2 else 0),z+([.1,.03,.106,0,.078][j] if i==4 else .019*(j%2))) for j in range(5)]
        if i:
            for j in range(4):
                v=[0,.432,.53,.78,1]
                m.face([last[j],last[j+1],p[j+1],p[j]],part('cloth',j/4,v[i],(j+1)/4,v[i-1]))
        last=p
    weight(m,1.34,.055,.954,.178,.076,5)
    weight(m,1.339,.056,1.03,.129,.07,5,.30)
    return m
def burden(far):
    m=Model('burden',far)
    if far:
        a=[(-.236,-.144,0),(.242,-.17,0),(.154,.114,0),(-.211,.182,0)]
        b=[(-.168,-.084,.416),(.019,-.095,.383),(.036,.096,.431),(-.15,.109,.448)]
        m.face(a,wood(7))
        m.sleeve(a,b,'sack')
        m.face(b,'farspot')
        return m
    # Six gores, asymmetric mouth with a dark fold on one side.
    # A fragment of amber is visible between the lips.
    def bag(x,y,z,w,d,turn,dz):
        return [(x+i*w,y+j*d,z+dz[k]) for k,(i,j) in enumerate(dots(6,turn))]
    loops=[bag(-.071,.007,0,.156,.161,.09,[0]*6),
           bag(-.076,.012,.108,.175,.202,.126,[.023,-.017,.031,.019,-.018,0]),
           bag(-.058,.01,.31,.105,.112,.253,[0,.018,-.01,-.028,0,-.016]),
           bag(-.058,.011,.351,.09,.092,.26,[0,.017,0,-.027,-.021,-.03]),
           bag(-.041,.001,.399,.139,.13,-.038,[.023,.011,.051,-.012,-.031,-.041])]
    # Map a whole fan of painted folds onto each half of the body.
    for i in range(4):
        for j in range(6):
            k=(j+1)%6
            v=[1,.77,.239,.17,0]
            t=part('sack',(j%3)/3,v[i+1],(j%3+1)/3,v[i])
            if i==2:t=part('rope',j*.052,0,(j+1)*.052,1)
            m.face([loops[i][j],loops[i][k],loops[i+1][k],loops[i+1][j]],t)
    m.face(loops[0],project(loops[0],part('sack',0,.78,1,1)))
    inner=bag(-.028,-.014,.345,.065,.062,-.124,[.011,.034,.029,.02,.002,.003])
    m.sleeve(loops[-1],inner,part('sack',.32,.115,.636,.244))
    m.face(inner,project(inner,'amber'))
    weight(m,.174,-.126,0,.079,.119,4,.34)
    weight(m,.166,.045,0,.084,.149,4,.07)
    return m
makers=[gate,pan,ladder,rail,bridge,basket,eaves,sign,chest,counter,burden]
for maker in makers:
    for far in (False,True):maker(far).build()
