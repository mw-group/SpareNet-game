from workshop import *
from joinery import puncture
@model
def gate():
    # A single pierced web with three complete courses of diamond apertures.
    dx=.352;dz=.664
    holes=[]
    for j in range(5):
        z=1.1+dz*.5*(j-2)
        for i in range(4+j%2):
            x=.75+dx*(i-1.5-.5*(j%2))
            a=.146;b=.274
            hole=[(x-a,z),(x,z-b),(x+a,z),(x,z+b)]
            if j%2 and i==0:hole=[(.061,z-.251),(x+a,z),(.061,z+.251)]
            if j%2 and i==4:hole=[(1.439,z-.251),(1.439,z+.251),(x-a,z)]
            holes.append(hole)
    base=[(0,0),(.222,0),(.398,.266),(.574,0),(.75,.266),(.926,0),(1.102,.266),(1.278,0),(1.5,0)]
    outside=base+[(x,2.2-z) for x,z in base[::-1]]
    def path(loop,y):return [(x,y,z) for x,z in loop]
    for y in [-.03,.03]:
        def tint(tri):
            face('lattice',tri,[(v[0]/1.5,v[2]/2.2) for v in tri])
        puncture(path(outside,y),[path(loop,y) for loop in holes],tint)
    for loop in [outside]+holes:
        band(path(loop,-.03),path(loop,.03),('gold',.41,.15,.68,.38),wrap=0)
@model
def cart():
    # Two continuously bent brass bows with carpeted deck between the posts.
    a=roundrect(.932,.549,.163,.069)
    b=roundrect(1,.60,.183,.076)
    c=roundrect(.996,.596,.232,.078)
    d=roundrect(.938,.55,.253,.074)
    skin([a,b,c,d],[B,T,G])
    tops=[];unders=[];bridges=[]
    for sign in [-1,1]:
        y=sign*.214
        coords=[(-.41,.253),(-.41,1.205),(-.38,1.399),(-.292,1.542),(-.101,1.667)]
        coords+=[(-x,z) for x,z in coords[::-1]]
        path=[(x,y,z) for x,z in coords]
        rings=[]
        for i,p in enumerate(path):
            v=(Vector(path[min(9,i+1)])-Vector(path[max(i-1,0)])).normalized()
            q=Vector((0,1,0)).cross(v)
            row=[tuple(Vector(p)+.032*(q*cos(j*pi/3)+Vector((0,1,0))*sin(j*pi/3))) for j in range(6)]
            rings.append(row)
        k=1 if sign==-1 else 4
        for i in range(9):
            void=[k] if i==4 else []
            if i==4 and sign==-1:void.extend([5,0])
            band(rings[i],rings[i+1],B,.04+.102*i,.142+.102*i,skip=void)
        if sign==-1:
            # The hotel's inlaid cart plate descends from the brass arch
            loops=[]
            for j in [5,1]:
                r=[rings[4][j],rings[5][j]]
                sx=r[0][1]
                r+=[(x,sx,z) for x,z in [(.123,1.608),(.183,1.575),(.202,1.525),(-.202,1.525),(-.183,1.575),(-.123,1.608)]]
                face('crown',r,ax=(0,2));loops.append(r)
            band(*loops,[A,A,A,G,G,A,A,A],wrap=0,skip=[0,1,7])
            for n,i in [(4,0),(5,1)]:
                v=7 if i==0 else 2
                for u in [0,1]:
                    face(A,[rings[n][0],loops[u][i],loops[u][v]],uv=[(.4,.6),(.9,.93),(.91,.15)])
                face(A,[rings[n][0],loops[0][v],loops[1][v]],uv=[(.55,.9),(.12,0),(.91,0)])
        bridges.append(sorted([rings[n][j] for n in [4,5] for j in [k,k+1]],key=lambda v:atan2(v[2]-1.667,v[0])))
        tops.extend([rings[0],rings[-1]])
        for k in [-1,1]:
            x=k*.378
            rows=[]
            for t in [-.033,.033]:
                rows.append([(x+.078*cos((i+.5)*pi/4),y+t,.073+.079*sin((i+.5)*pi/4)) for i in range(8)])
            band(*rows,D,wrap=0,skip=[1])
            for p in rows:face('hub',p,ax=(0,2))
            start=[rows[0][1],rows[0][2],rows[1][2],rows[1][1]]
            end=rect(.058,.06,.163,x,y)
            end=[end[1],end[0],end[3],end[2]]
            band(start,end,G,wrap=0)
            unders.append(end)
    puncture(d,tops,lambda p:face(M,p,bounds=(-.47,-.275,.47,.275)),(0,1))
    puncture(a,unders,lambda p:face(D,p,bounds=(-.47,-.275,.47,.275)),(0,1))
    band(*bridges,B)
@model
def linen():
    # Three rebated shelf bays in a continuous case.
    outline=[(-.6,.122),(.6,.122),(.594,.205),(.563,.244),(.55,.668),(.561,.705),(.539,1.166),(.548,1.22),(.544,1.686),(.572,1.735),(.557,1.778),(.323,1.784),(.252,1.825),(.137,1.842),(.071,1.89),(0,1.9)]
    outline+=[(-x,z) for x,z in outline[2:-1][::-1]]
    def row(y):return [(x,y,z) for x,z in outline]
    front=row(-.225);back=row(.225)
    band(front,back,[T,A,A,P,A,P,A,P,A,A]+[W]*10+[A,A,P,A,P,A,P,A,T],wrap=0,skip=[0])
    for j in [0,1]:
        p=front if j==0 else back
        face('crown' if j==0 else A,p[8:23],ax=(0,2))
    def legpoints(x,y,k):return [(x+dx,y+dy,.122) for dx,dy,z in rect(.095,.094,0)]
    feet=[]
    for s in (-1,1):
        for t in (-1,1):
            x=.505*s;y=.157*t
            q=legpoints(x,y,0);feet.append(q)
            skin([q,rect(.065,.061,.052,x,y),rect(.075,.074,0,x+.016*s,y+.01*t)],[U,B],(None,D),1)
    puncture([front[0],front[1],back[1],back[0]],feet,lambda p:face(D,p,bounds=(-.6,-.225,.6,.225)),(0,1))
    face(W,back[:9]+back[22:],ax=(0,2))
    for j,(h,H) in enumerate([(.214,.658),(.733,1.154),(1.23,1.627)]):
        q=xz(.944,H-h,-.225,0,(h+H)/2)
        r=xz(.944,H-h,.177,0,(h+H)/2)
        band(q,r,[None,W,D,W],wrap=0)
        face(D,r,ax=(0,2))
        if j==0:face(T,[front[0],front[1],front[2],q[1],q[0],front[-1]],ax=(0,2))
        else:face(T,[lo[3],lo[2],q[1],q[0]],ax=(0,2))
        right=[[2,3,4],[4,5,6],[6,7,8]][j]
        for s in [-1,1]:
            lr=[front[k if s==1 else 30-k] for k in right]
            if j:lr.insert(0,lo[2] if s==1 else lo[3])
            face(P,lr+[q[2],q[1]] if s==1 else lr+[q[3],q[0]],ax=(0,2))
        if j==2:face(T,[q[3],q[2],front[8],front[22]],ax=(0,2))
        lo=q
        holes=[]
        piles=[(-.007,.759,.359)] if j==0 else [(-.227,.421,.324-j*.021),(.229,.406,.193+j*.059)]
        for n,(x,w,height) in enumerate(piles):
            center=-.025+.013*((j+n)%2)
            base=rect(w-.085,.272,h,x,center)
            holes.append(base)
            middle=roundrect(w,.342,h+.038,.035,x,center)
            upper=roundrect(w-.008,.335,h+height-.036,.044,x-.012,center+.007)
            lid=rect(w-.081,.258,h+height,x-.012,center+.005)
            band(middle,upper,'towel',.115,.931,wrap=0)
            for i in range(4):
                quad(('towel',0,0,1,.115),base[i],base[(i+1)%4],middle[2*i+1],middle[2*i])
                face(C,[middle[2*i-1],middle[2*i],base[i]],uv=[(0,1),(1,1),(.5,0)])
            for i in range(4):
                quad(('towel',0,.931,1,1),upper[2*i],upper[2*i+1],lid[(i+1)%4],lid[i])
                face(C,[upper[2*i-1],upper[2*i],lid[i]],uv=[(0,0),(1,0),(.5,1)])
            face(C,lid)
        puncture([q[0],q[1],r[1],r[0]],holes,lambda p:face(W,p,bounds=(-.472,-.225,.472,.177)),(0,1))
@model
def easel():
    def at(x,z,rear=0):return (x,-.25+.17*z+rear,z)
    def curve(pts,rear=0):return [at(x,z,rear) for x,z in pts]
    pts=[(-.275,0),(-.217,0),(-.162,.315),(.162,.315),(.217,0),(.275,0),(.241,.335),(.216,1.062),(.205,1.104),(.128,1.129),(.082,1.168),(0,1.2),(-.082,1.168),(-.128,1.129),(-.205,1.104),(-.216,1.062),(-.241,.335)]
    a=curve(pts);b=curve(pts,.056)
    band(a,b,[D,U,T,U,D,W,W,W,W,W,W,W,W,W,W,W,W],wrap=0)
    def board(shift,inset=0):
        return curve([(-.185+inset,.386+inset),(.185-inset,.386+inset),(.16-inset,1.043-inset),(-.16+inset,1.043-inset)],shift)
    q=board(0);r=board(.017,.019)
    for s in [a,b]:
        face(U,[s[0],s[1],s[2],s[16]],ax=(0,2))
        face(U,[s[3],s[4],s[5],s[6]],ax=(0,2))
        face('crown' if s==a else A,s[7:16],ax=(0,2))
    face(T,[a[7],a[15],q[3],q[2]],ax=(0,2))
    face(P,[a[6],a[7],q[2],q[1]],ax=(0,2))
    face(P,[a[15],a[16],q[0],q[3]],ax=(0,2))
    shelf=curve([(-.183,.337),(.183,.337),(.183,.371),(-.183,.371)])
    puncture([a[16],a[2],a[3],a[6],q[1],q[0]],[shelf],lambda p:face(A,p,ax=(0,2),bounds=(-.24,.315,.24,.386)))
    skin([shelf,xz(.447,.034,-.23,0,.352),xz(.431,.043,-.248,0,.357)],[A,T],(None,T),ax=(0,2))
    reliefwall(q,r,'slate',ed=A)
    # cut the roots of the two hinged rear legs from the back
    lower=[b[16],b[2],b[3],b[6],b[7],b[15]]
    holes=[]
    for s in [-1,1]:
        root=curve([(s*.131,.932),(s*.19,.932),(s*.19,1.035),(s*.131,1.035)],.056)
        holes.append(root)
        loops=[root]
        for z,x,y,w in [(.848,.17,.011,.057),(.076,.219,.205,.048),(0,.222,.222,.056)]:
            loops.append([(s*(x+i*w*.5),y+j*.028,z) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        skin(loops,[U,U,B],(None,D),1)
    puncture(lower,holes,lambda p:face(F,p,ax=(0,2),bounds=(-.24,.315,.24,1.062)))
