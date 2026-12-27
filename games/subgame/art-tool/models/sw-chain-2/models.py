from forge import *

def strip(name,ax=None,place=.5,flip=True,rate=220,r=False):
    return uv(name,ax,rate,place,.48,flip,r)
def stairs(high=False,far=False):
    m=Form('brokensteps-'+('high' if high else 'low')+('-far' if far else ''))
    h=lambda y:.6*(1.5+y)
    lean=(0,1,.6)
    # Slots in the inner webs take the ends of the steps.
    A,B=(.67,1.5) if high else (-1.5,.405)
    sockets=[]
    spans=[(.70,.825,1.4),(.892,1.105,1.6),(1.212,1.434,1.8)] if high else [(-1.5+i/3+.047,-1.5+i/3+.225 if i<5 else .382,.2*(i+1)) for i in range(6)]
    for i,(ya,yb,z) in enumerate(spans):
        sockets.append([side(x,ya,yb,z-.055,z) for x in (-.805,.805)])
    def cross(s,y):
        return row(y,*sorted([.805*s,.9*s]),h(y)-(0 if y==-1.5 else .055),h(y)+.20)
    def barsection(s,y,z,w=.078,d=.08):
        return row(y,s*.8525-w*.5,s*.8525+w*.5,z,z+d)
    if far:return stair_proxy(m,high,spans,cross)
    for i,pair in enumerate(sockets):
        ink=uv('ink' if i%3!=1 else 'lip',X,282,[.16,.72,.42][i%3],.02,True,i%2==0)
        m.band(*pair,[strip('black',X,.3,False,127),strip('dark',X,.72,False,214),
                uv(['beam','scar','two','beam','two','scar'][i],X,276,.45,.36,False,i%2!=0,True),ink])
    for index,s in enumerate((-1,1)):
        a=cross(s,A);b=cross(s,B)
        inner,outer=(1,0) if s==-1 else (0,1)
        def panel(k):return [a[k],b[k],b[3-k],a[3-k]]
        m.face(panel(inner),uv('beam',lean,193,.53,.25,True),holes=[p[index] for p in sockets])
        m.face(panel(outer),uv('scar' if s>0 else 'beam',lean,250,.45,.5,True,high,True))
        m.face([a[0],b[0],b[1],a[1]],strip('dark',lean,.42,False,211))
        # Handrail tenons and the matching cuts on the runners.
        posts=([1.306] if high else ([-1.356,-.139] if s==-1 else [-1.356]))
        U,W=((.72 if s<0 else .904),1.5) if high else (-1.5,.21 if s==-1 else -.50)
        up=lambda y:h(y)+.96
        r0=barsection(s,U,up(U));r1=barsection(s,W,up(W))
        root=[];crowns=[]
        for p in posts:
            def hoof(y,w,d,f):
                return [(s*.8525+f1*w,y+f2*d,f(y+f2*d)) for f1,f2 in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            foot=hoof(p,.043,.071,lambda y:h(y)+.2)
            tip=hoof(p,.032,.037,up)
            if not high:foot=foot[:2]+[(s*.8525,p+.071,h(p+.071)+.2)];tip=tip[:2]+[(s*.8525,p+.037,up(p+.037))]
            root.append(foot);crowns.append(tip)
            m.band(foot,tip,[strip('dark',Z,.16,False),strip('pins',Z,.11,True,252),strip('ink',Z,.88),strip('bolts',Z,.88,False,248)])
        m.face([a[3],b[3],b[2],a[2]],uv('steel',lean,210,.56,.1),holes=root)
        m.face([r0[0],r1[0],r1[1],r0[1]],strip('black',lean,.55,False,120),holes=crowns)
        m.band(r0,r1,[None,uv('lip',lean,257,.22,.05,False),uv('pale',lean,116,.85,.44),uv('ink',lean,257,.45,.05,True)],skip=[0])
        m.face(r1 if high else r0,'pale')
        if high:
            # One rail retains its knee and part of the next baluster.
            t=r0
            if s==-1:
                path=[(.48,2.065,-.028),(.24,1.805,-.031),(.145,1.50,.014)]
            else:path=[(.737,2.25,.029),(.604,2.20,.046)]
        else:
            t=r1
            path=[(.50,2.024,-.034)] if s==-1 else []
        for y,z,dx in path:
            u=shifted(barsection(s,y,z), (dx,0,0))
            m.band(t,u,['black','lip','steel','ink'])
            t=u
        m.face(t,'pale')
        if not high:
            # The torn edges fold down and back towards the sixth tread.
            ends=([( .483,1.27),(.491,1.042),(.44,1.096),(.398,.906),(.370,1.005)] if s<0
                  else [(.502,1.261),(.470,1.127),(.472,.958),(.420,1.040)])
            bottom=b
            parts=[]
            for k in (0,1):
                contour=[b[3-k]]+[(b[k][0]+s*(1.305-z)*(.052 if s<0 else -.18),y+(k*.009 if s<0 else -k*.01),z) for y,z in ends]+[b[k]]
                m.face(contour,uv('scar',Y,252,.82,.33,True))
                parts.append(contour)
            for i in range(len(parts[0])-1):
                m.face([parts[0][i],parts[1][i],parts[1][i+1],parts[0][i+1]],['steel','pale','rust','black','edge','dark','rust'][i])
        else:
            # Unequal twists on the two loose stringers. Keep a gap below the surviving deck.
            run=([(.436,1.086,1.352,-.01),(-.24,.621,.837,.006)]
                    if s<0 else [(.415,1.12,1.382,.01),(-.182,.627,.838,-.093)])
            prev=a
            for j,(y,z,top,dx) in enumerate(run):
                r=shifted(row(y,min(s*.805,s*.9),max(s*.805,s*.9),z,top),(dx,0,0))
                r=[(x+(.03*j*s if k>=2 else 0),y+.04*(k%2) if k>=2 else y,z) for k,(x,y,z) in enumerate(r)]
                m.band(prev,r,['black',uv('scar',lean,218,.27*j+.19,.4,False),strip(['steel','lip','rust'][j],lean,.17+j*.28),uv('beam',lean,205,.2+j*.3,.47,True)])
                prev=r
            teeth=[(-.382,.789),(-.303,.696),(-.364,.686),(-.4,.55),(-.316,.591),(-.31,.513)] if s<0 else [(-.279,.803),(-.228,.699),(-.32,.66),(-.348,.5),(-.266,.569)]
            pieces=[]
            for k in (0,1):
                outline=[prev[3-k]]+[(prev[k][0]+.035*s*(z-.5),y+.01*k,z+.015*k) for y,z in teeth]+[prev[k]]
                m.face(outline,uv('scar',Y,302,.74,.38,True))
                pieces.append(outline)
            for j in range(len(pieces[0])-1):
                m.face([pieces[0][j],pieces[1][j],pieces[1][j+1],pieces[0][j+1]],['lip','pale','black','steel','pale','rust','dark'][j])
    return m,260

def chair(far=False):
    m=Form('ropechair'+('-far' if far else ''))
    if far:return chair_proxy(m)
    # Back feet are the continuations of the two stiles. Blind mortises are omitted.
    plank=uv('wood',X,338,.48,.50,False,False,True)
    board=uv('board',X,312,.51,.58,False,False,True)
    timber=uv('grain',Z,344,.31,.54)
    walnut=uv('board',Z,300,.28,.55)
    heart=uv('strap',Z,218,.56,.51)
    rim=uv('board',X,332,.29,.36,False,False,True)
    z=.422; t=.335
    def seat(z):
        return [(x,y,z) for x,y in [(-.383,-.286),(.383,-.286),(.45,-.234),(.396,.198),(.285,.198),(.285,.292),(-.285,.292),(-.285,.198),(-.396,.198),(-.45,-.234)]]
    top=seat(z);under=seat(t)
    m.face(under,uv('strap',X,148,.4,.49))
    m.band(under,top,[rim,'grain',uv('board',Y,322,.9,.55),'bare','bare',rim,'bare','bare',uv('board',Y,322,.14,.55),'grain'],skip=(3,4,6,7))
    def stile(x,y,z):return (x,y+(z-.422)*.1,z)
    # Front and back faces of a single open-backed bentwood frame.
    outline=[(-.396,z),(-.373,.903),(-.32,.961),(-.052,.99),(.31,.965),(.381,.913),(.396,z),(.285,z),(.273,.762),(-.282,.762),(-.285,z)]
    ff,bb=[ [stile(x,y,h) for x,h in outline] for y in (.198,.292)]
    for i in range(11):
        if i in (6,10):continue
        j=(i+1)%11
        m.face([ff[i],ff[j],bb[j],bb[i]],heart if i in (0,5,7,9) else 'grain' if i in (1,2,3,4) else 'black')
    for points in [ff,bb]:
        m.face(points[1:6]+points[8:10],uv('wood',X,448,.49,.15,False,False,True))
        for end in [[0,1,9,10],[5,6,7,8]]:m.face([points[i] for i in end],walnut)
    for s in [-1,1]:
        rear=ring(t,*sorted([s*.396,s*.285]),.198,.292)
        root=ring(z,*sorted([s*.396,s*.285]),.198,.292)
        foot=ring(0,*sorted([s*.417,s*.334]),.269,.35)
        m.band(rear,root,[rim,heart,board,heart],skip=[0,1 if s<0 else 3])
        foot=foot[:2]+[(s*.383,.35,0)]
        m.face(foot,'black')
        m.face([foot[0],foot[1],rear[1],rear[0]],timber)
        m.face([foot[1],foot[2],rear[2],rear[1]],heart)
        m.face([foot[2],rear[3],rear[2]],walnut)
        m.face([foot[2],foot[0],rear[0],rear[3]],heart)
    # Suspender eyes cut directly into the seat and the underside of the yoke.
    slots=[];eyes=[]
    for s in [-1,1]:
        for k in [-1,1]:
            y=-.203 if k==-1 else .119
            a=[(s*x,y+d,z) for x,d in [(.33,-.047),(.399,-.006),(.33,.047)]]
            b=[(s*x,k*.062+d,1.224) for x,d in [(.147,-.036),(.206,0),(.147,.036)]]
            slots.append(a);eyes.append(b)
            strap=uv('binding',Z,288,.29 if k<0 else .73,.19, s*k<0,k<0)
            m.band(a,b,[uv('bolts',Z,279,.19 if k<0 else .77,.58,s<0),strap,uv('leather',Z,268,.37,.65)])
    # An unfastened belt takes a loose diagonal across the planks and tips over the lip.
    a=ring(z,-.31,-.245,-.072,.025)
    a=[a[i] for i in (1,0,3,2)]
    b=[(-.219,-.127,.443),(-.193,-.124,.492),(-.166,-.018,.492),(-.192,-.021,.443)]
    c=[(.063,-.322,.458),(.071,-.351,.483),(.16,-.351,.483),(.152,-.315,.458)]
    d=[(.094,-.315,.311),(.09,-.36,.302),(.2,-.361,.323),(.204,-.322,.329)]
    for i,(r1,r2) in enumerate([(a,b),(b,c),(c,d)]):
        m.band(r1,r2,['black',uv('pin',Z,312,.5,.5,True,False,True) if i==2 else uv('binding',None,399,.25+.234*i,.24),'strap','leather'])
    m.face(d,'rust')
    g=ring(z,.234,.306,-.129,-.022)
    j=[(.172,-.137,.478),(.19,-.13,.536),(.157,-.025,.541),(.139,-.032,.483)]
    g=g[:2]+[(.276,-.022,z)];j=j[:2]+[(.149,-.026,.519)]
    m.band(g,j,['black',uv('stud',X,395,.5,.5,False,False,True),'strap','leather'])
    m.face(j,'steel')
    m.face(top,plank,holes=slots+[a,g])
    # U-shaped iron fork. The hub joins both cheeks, with clear space both sides of the groove.
    base=ring(1.224,-.224,.224,-.114,.114)
    m.face(base,'black',eyes)
    fork=[(-.224,1.224),(-.224,1.53),(-.15,1.53),(-.15,1.275),(.15,1.275),(.15,1.53),(.224,1.53),(.224,1.224)]
    cheeks=[[(x,k*(.114-.142*(h-1.224)),h) for x,h in fork] for k in (-1,1)]
    for i,p in enumerate(cheeks):
        m.face(p,uv('scar',X,224,.77,.51,False,bool(i)))
    m.band(*cheeks,[uv('stud',Z,242,.48,.48,False,False,True),'pale',None,'bare',None,'pale',uv('stud',Z,242,.48,.48,True,True,True),None],skip=[2,4,7])
    wheel=[]
    for x,r in [(-.123,.17),(0,.132),(.123,.17)]:
        wheel.append([(x,r*sin(2*pi*i/10),1.468+r*cos(2*pi*i/10)) for i in range(10)])
    for i,(w1,w2) in enumerate(zip(wheel,wheel[1:])):
        m.band(w1,w2,[uv('pale',X,388,.22+((i+q*3)%6)*.104,(q%3)*.436,False,i==1) if q not in (4,5) else 'steel' for q in range(10)])
    for si,i in [(0,2),(2,4)]:
        x=-.15 if si==0 else .15;hole=[(x,-.051,1.422),(x,.051,1.422),(x,0,1.501)]
        m.face(wheel[si],uv('bare',Y,410,.47,.52),[hole])
        m.face([cheeks[0][i],cheeks[1][i],cheeks[1][i+1],cheeks[0][i+1]],'black',[hole])
    return m,300

def grips(far=False):
    m=Form('grips'+('-far' if far else ''))
    if far:return grip_proxy(m)
    # Broad cut facets leave flat lands for the leather and the two flared keepers.
    a,b=[[(x,y,z) for y,z in [(-.024,-.08),(.024,-.08),(.042,-.041),(.026,0),(-.026,0),(-.042,-.041)]] for x in (-1.5,1.5)]
    m.face(a,'stud');m.face(b,'stud')
    m.band(a,b,[None,uv('dark',X,146,.65,.5),uv('lip',X,148,.32,.28,True),uv('steel',X,150,.57,.44),uv('ink',X,149,.58,.26,False,True),uv('black',X,73,.42,.4)],skip=[0,4])
    keep=[]
    for k in (-1,1):
        x=k*1.0
        base=[(x-.107,-.0268,-.00205),(x+.107,-.0268,-.00205),(x,-.0412,-.03895)]
        lip=[(x-.102,-.087,0),(x+.102,-.087,0),(x,-.078,-.09)]
        keep.append(base)
        m.band(base,lip,[uv('pins',X,341,.5,.47,True,False,True),'black','bare'])
        m.face(lip,uv('stud',X,257,.5,.45,True,False,True))
    m.face([a[4],a[5],b[5],b[4]],uv('lip',X,155,.53,.16,True),keep)
    holes=[]
    for i,(x,skew) in enumerate([(-1.165,.092),(-.409,-.099),(.354,.087),(1.161,-.104)]):
        # Seam pinched into the throat of each loop, the empty opening runs along X.
        tab=[(x-.048,-.016,-.08),(x+.048,-.016,-.08),(x,.022,-.08)]
        holes.append(tab)
        def point(u,v,z):
            a=(.81,.715,.845,.765)[i]
            return (x+u*cos(a)+v*sin(a)+(.012 if i%2 else -.016)*(-z/.4),(v*cos(a)-u*sin(a))*.852,z)
        left=point(-.08,-.12,-.35+(i%2)*.013)
        right=point(.08,-.117,-.389)
        l2=point(-.08,.113,-.352)
        r2=point(.08,.12,-.40+(i%3)*.01)
        p=point(0,0,-.40)
        f=point(0,-.069,-.293)
        h=point(0,.072,-.313)
        # Cross sections at the narrows and the two ends of the palm rest.
        u,v,w=tab
        o=point(0,0,-.129)
        m.band([u,v,o],[left,right,f],[uv('binding',Z,370,.21+.18*i,.13,i%2==1),'strap','strap'])
        m.face([u,w,l2],'leather');m.face([v,r2,w],'leather')
        m.face([w,r2,l2],uv('leather',Z,365,.18*i,.57))
        m.face([u,l2,h,o],'strap');m.face([v,o,h,r2],'strap')
        m.face([left,l2,r2,right],'leather')
        m.face([left,f,h,l2],uv('strap',Y,360,.23,.7))
        m.face([right,r2,h,f],uv('strap',Y,318,.68,.33))
    m.face([a[0],a[1],b[1],b[0]],uv('black',X,70),holes)
    return m,140

def curls(far=False):
    m=Form('scrapings'+('-far' if far else ''))
    flotsam=[(-.7,-.089),(-.489,-.147),(-.571,-.271),(-.305,-.34),(-.235,-.487),(-.106,-.435),(.163,-.50),(.215,-.361),(.549,-.33),(.465,-.216),(.7,-.087),(.568,.038),(.612,.224),(.297,.297),(.246,.452),(.053,.418),(-.146,.5),(-.306,.321),(-.53,.312),(-.472,.18),(-.649,.147)]
    edge=[(x,y,0) for x,y in flotsam]
    inner=[(-.43,-.064),(-.366,-.19),(-.157,-.279),(.089,-.296),(.325,-.19),(.424,-.053),(.356,.159),(.171,.28),(-.069,.324),(-.359,.20)]
    rim=[(x,y,h) for (x,y),h in zip(inner,[.082,.046,.066,.093,.057,.084,.069,.122,.073,.055])]
    oxide=lambda i:uv(['dark','rust','scar','skin','rust','rust','black'][i%7],None,277,.17+(i*3%8)*.095,.65,i%2==0,i%3==1)
    glint=lambda i:uv(['steel','lip','ink','scar','steel','beam'][i%6],None,258,.24+(i%6)*.099,.16,i%2==0,i%3==0)
    if far:
        base=[(x,y,0) for x,y in [(-.7,-.055),(-.518,-.271),(-.229,-.427),(.151,-.5),(.474,-.299),(.7,-.087),(.544,.224),(.233,.393),(-.121,.5),(-.498,.251),(-.649,.121)]]
        crest=[(-.391,-.12,.11),(-.029,-.18,.155),(.21,-.171,.184),(.396,.061,.107),(.168,.21,.267),(-.064,.22,.222),(-.176,-.065,.3)]
        m.face(base,'black')
        mound(m,base,crest,[0,2,4,5,7,8,10,11],oxide,glint)
        for j,ids in enumerate([[0,1,6],[6,1,4],[6,4,5],[1,2,4],[2,3,4]]):m.face([crest[k] for k in ids],glint(j+5))
        return m,32
    m.face(edge,'black')
    mound(m,edge,rim,[0,2,4,6,8,10,12,14,16,18,21],oxide,glint)
    slots=[]
    # Sweep triangular flakes from the same bed; stations are (run, height, roll, half width).
    def peel(x,y,angle,stations,n):
        a=angle*pi/180; ax=np.array((cos(a),sin(a),0));by=np.array((-sin(a),cos(a),0))
        rings=[]
        for j,(s,h,rot,w) in enumerate(stations):
            c=np.array((x,y,h))+ax*s
            d=(ax*cos(rot*pi/180)+np.array(Z)*sin(rot*pi/180))*.048
            rings.append([c-by*w,c+by*w*(.76 if j==len(stations)-1 else 1),c+d+by*w*.17])
        slots.append(rings[0])
        for j,(aa,bb) in enumerate(zip(rings,rings[1:])):
            face=uv(['lip','scar','steel','beam','ink'][(j+n)%5],by,300,.17+((n+j)%6)*.11,.04,True,bool(j%2))
            m.band(aa,bb,[face,uv('rust' if j==0 else 'dark',by,251,.31,.64),'bare'])
        m.face(rings[-1],'pale')
    peel(-.312,.069,14,[(0,.118,0,.103),(.036,.241,-42,.116),(.143,.3,-93,.112),(.245,.255,-148,.075),(.232,.172,-199,.074)],0)
    peel(.227,.112,164,[(0,.118,0,.099),(.018,.239,-33,.105),(.118,.28,-85,.099),(.195,.253,-132,.056)],1)
    peel(.027,-.101,-155,[(0,.118,0,.088),(.064,.192,-60,.091),(.287,.239,-85,.114)],2)
    peel(.184,-.175,46,[(0,.118,0,.061),(.07,.169,-57,.079),(.202,.209,-82,.069)],3)
    peel(-.059,.194,100,[(0,.118,0,.068),(.18,.149,-41,.093)],4)
    n=len(m.fs);m.face(rim,'skin',slots)
    for i in range(n,len(m.fs)):m.ts[i]=list(painted(np.array([m.vs[p] for p in m.fs[i]]),oxide(i) if i%3 else glint(i)))
    return m,160

def mound(m,edge,rim,steps,dark,lit):
    for j,k in enumerate(steps[:-1]):
        u=rim[j];v=rim[(j+1)%len(rim)]
        for i in range(k,steps[j+1]):
            m.face([u,edge[i],edge[(i+1)%len(edge)]],dark(i*3) if i%3 else lit(i))
        m.face([u,v,edge[steps[j+1]%len(edge)]],lit(j) if j%3 else dark(j))

def stair_proxy(m,high,spans,cross):
    # Closed wedge between the original two sockets. Narrow return flanges
    # carry the surviving rail brackets. Do not cap either landing socket.
    ends=[]
    lean=(0,1,.6)
    sign=-1 if high else 1
    def ramp(y):return .6*(1.5+y)
    for s in [-1,1]:
        y=1.5 if high else -1.5
        q=cross(s,y)
        I,O,T,J=[q[i] for i in ([1,0,3,2] if s<0 else [0,1,2,3])]
        w=.70 if high else .493
        a=(s*.869,w,ramp(w)-(.039 if high else .084))
        b=(s*.893,w,ramp(w)+(.219 if high else .147))
        c=(s*.851,y+sign*(.259 if high else .172),ramp(y+sign*(.259 if high else .172))+.219)
        m.face([I,O,a],uv('black',lean,78))
        m.face([O,T,b,a],uv('scar' if s>0 else 'beam',lean,238,.4,.36,True,high,True))
        m.face([T,c,b],uv('steel',lean,196,.33,.35))
        if not high:
            mid=(s*.833,-.53,.767)
            m.face([J,c,mid],uv('steel',lean,199,.63,.25))
            m.face([c,b,mid],uv('steel',lean,199,.63,.25))
        else:m.face([J,c,b],uv('steel',lean,199,.63,.25))
        # The broad plane is broken by the same iron streaks as the individual noses.
        ends.append((I,J,a,b))
        u=1.317 if high else -1.387
        v=(.209 if s<0 else .608) if high else (.415 if s<0 else -.5)
        z=ramp(u)+(.989 if high else .951)
        root=[J,T,c]
        p=(s*.818,u-.041*sign,z+.057)
        r=(s*.889,u-.041*sign,z+.057)
        l=(s*.856,u+.085*sign,z-(.126 if high else .061 if s>0 else .02))
        upper=[p,r,l]
        m.band(root,upper,['ink',uv('bolts',Z,231,.15,.5),'dark'])
        h=ramp(v)+(.914 if s<0 else .956)
        if high or s>0:
            tip=((-.891 if s<0 else .859),v,h+.017)
            for i,t in enumerate(['lip','ink','steel']):m.face([upper[i-1],upper[i],tip],uv(t,lean,223,.5,.04))
        else:
            rr=[(s*.819,v,h+.072),(s*.894,v,h+.072),(s*.855,v,h-.019)]
            m.loft([upper,rr],[uv('lip',lean,227,.41,.03),uv('ink',lean,219,.3,.1,True),uv('lip',lean,205,.71,.13)],None,'pale')
    (i,j,a,b),(ii,jj,aa,bb)=ends
    m.face([i,j,jj,ii],uv('beam',X,258,.44,.3,True,False,True))
    m.face([i,ii,aa,a],uv('plate',X,156,.46,.5,False,False,True))
    if high:
        m.face([j,jj,bb,b],uv('scar',X,100,.36,.15,False,False,True))
    else:
        l0=(-.833,-.53,.767);r0=(.833,-.53,.767)
        m.face([j,jj,r0,l0],uv('scar',X,100,.2,.05,True,False,True))
        m.face([l0,r0,bb,b],uv('beam',X,100,.78,.05,True,True,True))
    if high:
        # Piecewise cut of the front edge; both bent webs descend from this plane.
        pieces=[]
        for s,lo,hi in [(-1,a,b),(1,aa,bb)]:
            v=(s*.71,lo[1],lo[2]+.121)
            p=((-.863 if s<0 else .788),-.4 if s<0 else -.361,.50)
            p=(p[0],p[1],.50)
            pieces.append((v,p))
            m.face([lo,hi,p],uv('scar',lean,238,.42,.45,True))
            m.face([lo,v,p],uv('black',lean,143))
            m.face([hi,v,p],uv('steel',lean,218,.36,.03))
        vl,vr=pieces[0][0],pieces[1][0]
        m.face([a,vl,b,bb,vr,aa],uv('two',X,234,.45,.12,False,False,True))
    else:m.face([a,b,bb,aa],uv('scar',X,260,.32,.27,False,False,True))
    return m,45

def chair_proxy(m):
    # Each end is a small triangular arch. The outer corner of each rear
    # mortise turns straight down into the surviving leg.
    bottom=[(-.45,-.347,.329),(.45,-.347,.329),(.267,.28,.329),(-.267,.28,.329)]
    m.face(bottom,uv('strap',X,148))
    fore=[];aft=[]
    for s in (-1,1):
        front=[(s*.407,-.214,.421),(s*.337,-.262,.421),(s*.401,.081,.421)]
        rear=[(s*.397,.271,.421),(s*.276,.277,.421),(s*.401,.081,.421)]
        fore.append(front);aft.append(rear)
        f,r=(bottom[0],bottom[3]) if s<0 else (bottom[1],bottom[2])
        foot=(s*.391,.345,0)
        m.face([f,front[0],front[2],r],uv('board',Y,279,.51,.37))
        m.face([r,foot,rear[0]],uv('strap',Z,229,.66,.39))
        m.face([rear[2],rear[0],foot],uv('board',Z,333,.63,.43))
        m.face([r,rear[2],foot],uv('strap',Z,254,.66,.39))
    m.face(bottom[:2]+[fore[1][0],fore[1][1],fore[0][1],fore[0][0]],uv('board',X,341,.5,.49,False,False,True))
    m.face(bottom[2:]+[aft[0][0],aft[0][1],aft[1][1],aft[1][0]],uv('board',X,338,.5,.43))
    m.face([fore[0][2],fore[0][1],fore[1][1],fore[1][2],aft[1][1],aft[0][1]],uv('wood',X,343,.5,.5,False,False,True))
    for susp,roots in [(True,fore),(False,aft)]:
        cap=[]
        for s,root in zip((-1,1),roots):
            if susp:
                a=(s*.148,-.094,1.628);b=(s*.134,-.082,1.22);e=(s*.175,.145,1.515)
            else:a=(s*.372,.345,.982);b=(s*.274,.314,.766);e=(s*.361,.223,.941)
            cap.append((a,b,e))
            outer,inside,mid=root
            mat=uv('binding',Z,252,.44,.16) if susp else uv('board',Z,318,.23,.48)
            m.band(root,[a,b,e],[mat,uv('leather',Z,187,.44,.35) if susp else 'grain',uv('binding',Z,243,.39,.14) if susp else uv('strap',Z,216)])
        m.band(*cap,[uv('pale',X,303,.41,.37,True) if susp else uv('wood',X,388,.5,.5,True,False,True),
            'black' if susp else uv('wood',X,335,.5,.5,False,False,True),uv('pale',X,279,.3,.5) if susp else uv('board',X,306,.36,.45)])
    return m,60

def grip_proxy(m):
    ridge=[(-1.5,.021,0),(1.5,.021,0)]
    xs=[-1.165,-.409,.354,1.161]
    front=[(x,-.041,-.08) for x in (-1.054,-.556,-.271,.201,.492,1.045)]
    back=[(x,.041,-.08) for x in (-1.259,-.426,.378,1.254)]
    m.face([ridge[0],*front,ridge[1]],uv('lip',X,147,.46,.09,True))
    m.face([ridge[0],*back,ridge[1]],uv('ink',X,151,.43,.14))
    for i,x in enumerate(xs):
        a,b=[(ridge[0],front[0]),(front[1],front[2]),(front[3],front[4]),(front[5],ridge[1])][i]
        p=back[i]
        tip=(x+[.044,-.012,.022,-.058][i],[-.12,.016,-.053,.12][i],-.4)
        m.face([a,b,tip],uv('binding',Z,293,.19+i*.22,.17))
        m.face([a,tip,p],uv('leather',Z,221,.24,.45))
        m.face([b,tip,p],uv('strap',Z,204,.52,.55))
    for i in range(3):
        m.face([front[2*i],front[2*i+1],back[i+1],back[i]],'black')
    return m,28
