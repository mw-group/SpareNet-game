from core import *
def cut(S,loops,axes,mat,fn=None):
    p=sum(loops,[]);a,b=axes
    edges=[];offset=0
    for ring0 in loops:
        edges+=[(offset+j,offset+(j+1)%len(ring0)) for j in range(len(ring0))]
        offset+=len(ring0)
    vs,es,ts,oi,_,_=geometry.delaunay_2d_cdt([Vector((q[a],q[b])) for q in p],edges,[],1,1e-6)
    assert len(vs)==len(p)
    if not fn:
        mn,mx=np.min(loops[0],0),np.max(loops[0],0)
        fn=lambda q:uv(mat,(q[a]-mn[a])/(mx[a]-mn[a]),1-(q[b]-mn[b])/(mx[b]-mn[b]))
    for t in ts:
        tri=[oi[j][0] for j in t]
        if min(tri)>=len(loops[0]):
            ends=np.cumsum(list(map(len,loops)))
            if np.searchsorted(ends,min(tri),side='right')==np.searchsorted(ends,max(tri),side='right'):continue
        v=[p[j] for j in tri]
        S.face(v,[fn(q) for q in v])
def leaf(far):
    s=Shell('leaf',far)
    def pane(w,y,z=0,h=2.3):
        return [(-w,y,z),(w,y,z),(w,y,h),(-w,y,h)]
    o,p=[pane(.55,y) for y in [-.08,.08]]
    s.belt(o,p,['ink','>dark','>oak','>dark'])
    if far:
        for b in [o,p]:s.face(b,'farleaf')
    else:
        for f,b in [(-1,o),(1,p)]:
            m=pane(.455,.08*f,.06,2.209)
            d=pane(.428,.02*f,.083,2.178)
            s.belt(b,m,['>dark','-dark','>rim','dark'])
            s.belt(m,d,['>oak','-dark','>dark','dark'])
            def handle(y,r):
                return [(-.369+r*sin(i*2*pi/5),f*y,1.024+r*cos(i*2*pi/5)) for i in range(5)]
            a=handle(.02,.036);c=handle(.08,.049)
            cut(s,[d,a],(0,2),'leaf')
            s.belt(a,c,['ball','dark','ink','dark','ball'])
            s.face(c,'knob',(0,2))
    s.finish()
def feet(s,b,dx,dy,tex='leg',inset=.012):
    # Carved blocks share their upper boundaries with the bottom apron.
    outline=[];inner=[]
    for i,q in enumerate(b):
        x,y,z=q;u=1 if i in (0,3) else -1;v=1 if i<2 else -1
        a=(x+dx*u,y,z);c=(x,y+dy*v,z);d=(a[0],c[1],z)
        t=[q,a,d,c] if i%2==0 else [q,c,d,a]
        foot=[(X+inset*u*(1 if X==x else -.38),Y+inset*v*(1 if Y==y else -.38),0) for X,Y,_ in t]
        s.belt(foot,t,[tex,'dark','dark',tex])
        s.face(foot,'ink',(0,1))
        outline.append((t[1],t[3]));inner.append(d)
    s.face(inner,'ink',(0,1))
    for i in range(4):
        j=(i+1)%4
        s.face([outline[i][0],outline[j][1],inner[j],inner[i]],'ink')
    return outline
def apron(s,b,q,outline,k):
    for i in range(4):
        j=(i+1)%4;a,b0,c,d=bridge(b,q,i)
        ab=outline[i][0]; bc=outline[j][1]
        length=math.dist(a,b0)
        mat=k[i] if isinstance(k,list) else k
        s.patch([a,ab,d],mat,[(0,1),(math.dist(a,ab)/length,1),(0,0)])
        s.patch([ab,bc,c,d],mat,[(math.dist(a,ab)/length,1),(math.dist(a,bc)/length,1),(1,0),(0,0)])
        s.patch([bc,b0,c],mat,[(math.dist(a,bc)/length,1),(1,1),(1,0)])
def wardrobe(far):
    s=Shell('wardrobe',far)
    k=['cup','boards','-boards','boards']
    if far:
        s.loft([ring(.512,.278,0),ring(.535,.294,2.1)],[k])
    else:
        b=ring(.506,.272,.117);a=ring(.522,.285,.205)
        apron(s,b,a,feet(s,b,.123,.113,('lathe',0,.67,1,1),.021),'rail')
        rs=[a,ring(.481,.252,.243),ring(.481,.252,1.877),ring(.506,.27,1.913),ring(.509,.27,1.957),ring(.55,.30,2.025),ring(.55,.30,2.1)]
        s.loft(rs,['>oak',k,'>dark','band','>dark','rail'],None,'wide')
    s.finish()
def clock(far):
    s=Shell('clock',far)
    if far:
        s.loft([ring(.285,.285,0),ring(.285,.285,1.947)],[['farclock','boards','boards','boards']])
    else:
        rs=[ring(*d) for d in [(.284,.28,0),(.284,.28,.094),(.262,.257,.137),(.262,.257,.225),(.242,.241,.267),(.242,.241,1.191),(.277,.271,1.233),(.277,.271,1.274),(.256,.253,1.309),(.256,.253,1.804),(.30,.30,1.815),(.30,.30,1.864)]]
        s.loft(rs,['band','>rim','rail','>oak',['case','dark','boards','dark'],'>dark','rail','>rim',['dial','side','-side','side'],'>dark','rail'],'dark',None)
        a,b,c,d=rs[-1]
        e=(0,-.3,2);f=(0,.3,2)
        s.face([a,b,e],'dark',(0,2));s.face([d,c,f],'dark',(0,2))
        s.face([b,c,f,e],'>oak');s.face([d,a,e,f],'>rim')
    s.finish()

def makechair(s,x,w,H,Y,D,kind,solo=False,far=False):
    # The seat is cut at 20 degrees. The front feet are raised by the same rise.
    yf=-.262;yr=.174
    def chairz(y):return .622-(y-yf)*.364
    def point(i,y,dx=0,dz=0):return (x+i*(w-dx),y,chairz(y)+dz)
    wood=['crest',('arch',.1,.03,.84,.98),('wide',.01,.01,.972,.987),'-crest'][kind]
    splay=[-.013,.052,-.026,.011][kind] if not solo else 0
    def crown(i,back):
        return (x+i*(w-splay),Y-(0 if back else .083),H-(.073 if solo else 0))
    if far:
        E,F=[(x+i*(w-splay),Y,H) for i in (-1,1)]
        if solo:
            G,I=[(x+i*(w-.06),D,0) for i in (-1,1)]
            A,B=[(x+i*w,-.274,.62) for i in (-1,1)]
            P,Q=[point(i,.09,.009,.007) for i in [-1,1]]
            T=(x,.071,.432)
            J=(x+.269,.064,0)
            s.face([P,Q,F,E],wood)
            s.face([E,F,T],wood,(0,2))
            s.face([P,E,T],'leg',(1,2))
            s.face([Q,F,J],'leg',(1,2))
            s.face([F,T,J],'leg',(0,2))
            s.face([T,Q,J],'dark',(0,2))
            s.face([A,B,Q,P],'seat')
            s.face([A,B,T],'ink',(0,1))
            for foot,f,m in [(G,A,P),(I,B,Q)]:
                s.face([foot,f,m],'step',(1,2))
                s.face([foot,m,T],'dark',(1,2))
                s.face([foot,T,f],'step',(0,2))
        else:
            G,I=[(x+i*(w-.021),D,0) for i in (-1,1)]
            K=(x,.155,.427)
            A,B=[point(i,-.272,.001,-.075) for i in (-1,1)]
            s.face([A,B,F,E],wood)
            s.face([E,F,K],wood,(0,2))
            for foot,l,t in [(G,A,E),(I,B,F)]:
                s.patch([l,t,foot],'leg',[(.04,.51),(.46,0),(.99,1)])
                s.face([foot,l,K],'step',(1,2))
                s.patch([foot,K,t],'leg',[(.5,1),(.98,.47),(.03,0)])
            s.face([A,B,K],'ink',(0,1))
        return
    Af=[];Ar=[];P=[];Q=[];R=[];bottom=[];bf=[];br=[];slab=[]
    for i in [-1,1]:
        a=point(i,yf);b=point(i,yr,.018)
        p=point(i,yr-.082,.018)
        q=crown(i,False);r=crown(i,True)
        fa=point(i,yf,.114,-.078)
        ra=point(i,yr,.124,-.079)
        if solo or kind in [0,2,3]:
            fc=point(i,yf+.124,.012,-.081);rc=point(i,yr-.117,.019,-.08)
        else:
            fc=rc=point(i,-.035,.041,-.078)
        Af.append(a);Ar.append(b);bf.append(fa);br.append(ra);P.append(p);Q.append(q);R.append(r)
        s.face([p,b,r,q],('lathe',0,.07,1,1))
        if rc!=fc:
            s.patch([a,p,rc,fc],'rail',[(0,0),(.8,0),(.72,1),(.27,1)])
            s.patch([p,b,rc],'rail',[(.8,0),(1,0),(.72,1)])
        else:s.patch([p,b,fc,a],'rail',[(.78,0),(1,0),(.52,1),(0,0)])
        bot=[fa,fc]+([rc] if rc!=fc else [])+[ra]
        bottom=bottom+bot if i==-1 else bottom+bot[::-1]
        def sole(i,y,dz,wide,dep,taper=0):
            return [(x+i*(w-taper),y,dz),(x+i*(w-taper-wide),y,dz),(x+i*(w-taper),y+dep,dz)]
        rear=sole(i,.136,0,.084,-.094,.032)
        def toe(f,top,ks):
            # The shoe is cut obliquely to a narrow bearing edge.
            l,r,t=top
            m,o=f[0],f[1]
            o=(o[0],f[2][1]*.78+o[1]*.22,o[2])
            s.face([m,o,r,l],ks[0])
            s.patch([o,t,r],ks[1],[(.48,1),(1,0),(0,0)])
            s.patch([m,l,t],ks[2],[(.5,1),(1,0),(0,0)])
            s.patch([o,m,t],ks[2],[(1,1),(0,1),(0,0)])
        if solo:
            s.face(rear,'ink',(0,1));s.belt(rear,[b,ra,rc],['leg','dark','leg'])
        else:toe(rear,[b,ra,rc],['leg','dark','leg'])
        foot=sole(i,D+.029,.168,.097,.117,.035) if solo else sole(i,D,0,.11,.138,.014)
        if solo:
            s.belt(foot,[a,fa,fc],['post','dark','post'])
            slab.append(foot)
        else:toe(foot,[a,fa,fc],['step']*3)
    if solo:
        # A single slab. The two corner triangles belong to the legs.
        (a0,a1,a2),(b0,b1,b2)=slab
        c=(x-.123,Y-.083,H);d=(x+.123,Y-.083,H)
        e=(x-.123,Y,H);f=(x+.123,Y,H)
        s.face([P[0],P[1],Q[1],d,c,Q[0]],wood,(0,2))
        s.face([Ar[0],Ar[1],R[1],f,e,R[0]],'-crest',(0,2))
        s.face([Q[0],c,e,R[0]],'>rim')
        s.face([c,d,f,e],'>oak')
        s.face([d,Q[1],R[1],f],'>rim')
        s.face([a1,b1,b2,a2],'stone',(0,1))
        base=ring(.298,.097,0,D+.097,x)
        s.face(base,'ink',(0,1))
        rim=[a0,b0,b2,a2]
        s.belt(base,rim,'rock',skip=[0])
        s.patch([base[0],a1,a0],'rock',[(0,1),(.2,0),(0,0)]);s.patch([base[1],b0,b1],'rock',[(1,1),(1,0),(.8,0)]);s.patch([base[0],base[1],b1,a1],'rock',[(0,1),(1,1),(.8,0),(.2,0)])
    else:
        s.face(P+Q[::-1],wood);s.face(Ar+R[::-1],wood);s.face(Q+R[::-1],'>rim')
    s.face(bf+Af[::-1],'seatlip')
    s.face(br+Ar[::-1],'rail')
    s.face(Af+P[::-1],'seat' if kind!=2 else 'oak')
    s.face(bottom,'ink',(0,1))

def chair(far):
    s=Shell('chair',far)
    makechair(s,0,.3,1.1,.42,-.42,0,True,far)
    s.finish()
def chairs(far):
    s=Shell('chairs',far)
    for i,row in enumerate([(-1.627,.31,1.065,.408,-.417),(-.523,.32,.98,.373,-.435),(.425,.282,1.1,.45,-.45),(1.619,.315,1.022,.39,-.408)]):
        makechair(s,*row,i,False,far)
    s.finish()

def bed(far):
    s=Shell('bed',far)
    if far:
        # Profile runs from the foot rail to the back, up and back over the covers.
        def profile(x):
            return [(x,-1.5,.28),(x*.837,1.245,.274),(x*.987,1.5,0),(x,1.5,1.137),(x,1.177,.619),(x,-1.5,.619)]
        a=profile(-1);b=profile(1)
        s.face([a[0],b[0],b[1],a[1]],'boards')
        s.face([a[1],b[1],b[3],a[3]],'arch')
        s.face([a[4],b[4],b[3],a[3]],'arch')
        s.face([a[5],b[5],b[4],a[4]],'blanket')
        s.face([a[0],b[0],b[5],a[5]],'rail')
        for l in [a,b]:
            s.face([l[0],l[1],l[4],l[5]],'hang')
            s.face([l[1],l[2],l[3]],'lathe',(0,2))
            s.face([l[2],l[4],l[3]],'lathe',(1,2))
            s.face([l[1],l[2],l[4]],'ink',(1,2))
        s.finish();return
    # 4 integral triangular bun feet. C is the lower corner of the drape,
    # J its shoulder, K the arris of the turned-down blanket.
    col={};under=[]
    for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]:
        A=(i*.986,j*1.5,.28); B=(i*.836,j*1.5,.28); C=(i*1,j*1.328,.28)
        H=(i*.985,j*1.5,.62); I=(i*.835,j*1.5,.62); J=(i*.99,j*1.328,.526);K=(i*.84,j*1.328,.62)
        foot=[(.963*i,j*1.486,0),(.85*i,j*1.486,0),(.969*i,j*1.363,0)]
        s.belt(foot,[A,B,C],[('leg',0,.5,1,1),'dark',('leg',0,.5,1,1)])
        s.face(foot,'ink',(0,1))
        s.face([A,B,I,H],('lathe',0,.11,1,.64))
        s.face([A,C,J,H],('lathe',0,.11,1,.64))
        col[i,j]=[A,B,C,H,I,J,K]
        under.extend([C,B] if i*j==1 else [B,C])
        if j<0:s.face([H,I,K,J],'rim',(0,1))
    s.face(under,'boards',(0,1))
    for j in [-1,1]:
        l,r=col[-1,j],col[1,j]
        s.face([l[1],r[1],r[4],l[4]],'rail' if j<0 else ('wide',0,.38,1,.98))
    blade=[]
    for i in [-1,1]:
        a,b=col[i,-1],col[i,1]
        s.face([a[2],b[2],b[5],a[5]],(('hang',0,.27,1,.98) if i==1 else ('hang',1,.27,0,.98)))
        s.face([a[5],b[5],b[6],a[6]],('hang',0,.012,1,.27) if i==1 else ('hang',1,.012,0,.27))
        # The two posts and the curved central head share their edges.
        low=[b[5],b[3],b[4],b[6]]
        top=[(i*abs(x),y,1.062 if k<2 else 1.026) for k,(x,y,z) in enumerate(low)]
        s.belt(low,top,[('lathe',0,.09,1,.85),('post',0,.04,1,.86),'dark',('post',0,.04,1,.86)],skip=[2])
        peak=(.915*i,1.414,1.15)
        for q in range(4):
            s.patch([top[q],top[(q+1)%4],peak],'ball',[(0,1),(1,1),(.5,.0)])
        blade.append(top)
    for k,y in [(3,1.328),(2,1.5)]:
        a,b=blade[0][k],blade[1][k]
        c,d=(-.335,y,1.093),(.335,y,1.093)
        K=6 if k==3 else 4
        s.patch([col[-1,1][K],col[1,1][K],b,d,c,a],'arch',[(.0,.913),(1,.86),(1,.26),(.7,.035),(.3,.015),(0,.27)])
        if k==3:L=[a,c,d,b]
        else:R=[a,c,d,b]
    for q in range(3):s.face([L[q],L[q+1],R[q+1],R[q]],'>rim')
    s.face([col[-1,-1][4],col[1,-1][4],col[1,-1][6],col[-1,-1][6]],'rail')
    # Pillow sewn into its contact loop, with no hidden bottom or coplanar cover.
    field=[col[p][6] for p in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    pillow=[(-.61,.734,.62),(.55,.762,.62),(.676,.901,.62),(.616,1.252,.62),(-.583,1.255,.62),(-.687,1.12,.62)]
    crown=[(x*.93,1+(y-1)*.81,.716 if y<1 else .779) for x,y,_ in pillow]
    cut(s,[field,pillow],(0,1),'blanket')
    s.belt(pillow,crown,[('pillow',.03,.76,.97,.99),('hang',.4,.3,.64,.86),('hang',.62,.3,.87,.92),('pillow',.05,0,.97,.18),('hang',.1,.3,.4,.74),('hang',.66,.2,.84,.8)])
    mid=(0,1.033,.821)
    for q in range(6):
        v=[crown[q],crown[(q+1)%6],mid]
        s.patch(v,'pillow',[(.5+x/1.29,(1.275-y)/.54) for x,y,z in v])
    s.finish()

def heap(far):
    s=Shell('heap',far)
    # Register the wood arrises against the 960 x 720 layout of the painting.
    paths=[[(0,0,0),(960,0,0),(960,720,0),(0,720,0)]]
    if far:
        paths+=[[(21,20,.31),(938,20,.31),(938,700,.31),(21,700,.31)]]
    else:
        paths += [
        [(20,15,.29),(64,18,.25),(35,196,.26),(13,194,.27)],
        [(89,12,.197),(213,12,.226),(443,61,.268),(385,255,.251),(212,316,.207),(92,283,.181),(52,199,.177)],
        [(465,18,.174),(941,16,.192),(913,169,.181),(632,237,.132),(525,189,.159),(441,212,.135)],
        [(14,226,.179),(48,213,.205),(251,602,.245),(46,565,.195),(13,508,.177)],
        [(159,350,.316),(540,207,.336),(555,228,.324),(165,375,.304)],
        [(178,376,.276),(546,236,.301),(634,488,.278),(580,548,.267),(477,582,.26),(488,651,.248),(275,609,.245)],
        [(588,311,.282),(684,235,.3),(821,193,.321),(922,202,.337),(935,255,.321),(784,269,.304),(616,354,.26)],
        [(612,532,.315),(656,489,.334),(942,539,.292),(945,641,.26),(602,575,.299)],
        [(615,581,.231),(943,647,.199),(948,705,.19),(598,704,.217)],
        [(24,566,.325),(519,678,.283),(503,705,.276),(89,705,.302),(14,693,.311)],
        [(497,584,.337),(568,558,.35),(587,589,.347),(558,608,.33),(588,706,.316),(554,705,.306),(522,616,.326),(498,614,.332)]]
    pts=[];edges=[]
    for path in paths:
        n=len(pts);edges.extend((n+i,n+(i+1)%len(path)) for i in range(len(path)));pts+=path
    vs,es,faces,vi,ei,fi=geometry.delaunay_2d_cdt([Vector(p[:2]) for p in pts],edges,[],1,1e-5)
    assert len(vs)==len(pts),(len(vs),len(pts),[tuple(map(round,m)) for m,n in zip(vs,vi) if not n])
    for f in faces:
        ps=[pts[vi[j][0]] for j in f]
        v=[(x/240-2,-dep,3-y/240) for x,y,dep in ps]
        nx,ny,nz=(Vector(v[1])-Vector(v[0])).cross(Vector(v[2])-Vector(v[0])).normalized()
        if abs(ny)<.34:
            s.face(v,'boards' if abs(nx)>abs(nz) else '>boards',(1,2) if abs(nx)>abs(nz) else (0,1))
        else:s.patch(v,'fall',[(x/960,y/720) for x,y,d in ps])
    s.finish()

def heap_top(far):
    s=Shell('heap-top',far)
    edge=[(0.,0.),(-.35,.144),(-.282,.637),(.085,.9),(1.2,.9)]
    a,b=[[(x,y,z) for y,z in edge] for x in (-2,2)]
    def front(p):
        x,y,z=p
        return uv('fall',1-(x+2)/4,.68-(z-.144)/2.7)
    if far:
        # End profiles are identical to the near model. A central section
        # describes the volume of the bent timbers and rolled bed.
        p=(-.37,-.274,.238);q=(-.31,-.13,.824)
        r=(.32,.358,1.2);t=(.22,.59,.901)
        for e in [a,b]:
            v=e+[p,q,r,t]
            for face in [(0,1,5),(1,2,6),(1,6,5),(2,3,6),(3,6,7),(3,7,8),(3,8,4)]:
                f=[v[j] for j in face]
                if face[0]==0:s.face(f,'>boards',(0,2))
                elif face[1]==7:s.face(f,[uv('mattress',.5+.24*x,1-(z-.9)/.3) for x,y,z in f])
                elif face[1]==8:s.face(f,[uv('fall',.5-.24*x,.42-.32*y) for x,y,z in f])
                else:s.face(f,[front(p0) for p0 in f])
        s.face([a[0],b[0],p],'>oak',(0,2))
        s.face([a[4],b[4],t],[uv('fall',.5-.24*x,.42-.32*y) for x,y,z in [a[4],b[4],t]])
        s.finish();return
    # Three broken contours folded toward the upper deck
    line=[a[2],(-1.48,-.225,.572),(-1.04,-.287,.663),(-.36,-.128,.813),(.35,-.26,.615),(1.24,-.225,.637),(1.84,-.165,.708),b[2]]
    bottom=[a[1],(-1.25,-.302,.195),(-.404,-.28,.237),(.46,-.35,.141),(1.58,-.272,.236),b[1]]
    # Split the lower bevel along the frontal strip.
    for i in range(len(bottom)-1):
        s.face([[a,b][int(i>2)][0],bottom[i],bottom[i+1]],'>boards',(0,2))
    s.face([a[0],b[0],bottom[3]],'>oak',(0,2))
    def zipband(near,high):
        i=j=0
        while i<len(near)-1 or j<len(high)-1:
            f=[near[i],high[j]]
            if j==len(high)-1 or (i<len(near)-1 and near[i+1][0]<high[j+1][0]):
                i+=1;f.append(near[i])
            else:j+=1;f.append(high[j])
            s.face(f,[front(p) for p in f])
    crest=[a[3],(-1.52,-.064,.9),(-.68,.005,.9),(.13,-.004,.9),(1.33,-.043,.9),b[3]]
    zipband(bottom,line);zipband(line,crest)
    # Each protrusion grows from the cut perimeter of the deck.
    back=[(-1.62,.142,.9),(-.76,.135,.9),(-.76,.245,.9),(-1.62,.252,.9)]
    roll=[(.342,.065,.9),(1.718,.065,.9),(1.718,.57,.9),(.342,.57,.9)]
    leg=ring(.088,.084,.9,.328,-.248)
    deck=crest+[b[4],a[4]]
    cut(s,[deck,back,roll,leg],(0,1),'wide',lambda p:uv('fall',(.994-(p[0]+2)*.245),.05+.31*p[1]))
    c=[(-1.758,.298,1.124),(-.84,.294,1.024),(-.84,.402,1.024),(-1.758,.406,1.124)]
    s.belt(back,c,[('crest',0,.34,1,.871),'leg',('-crest',0,.34,1,.871),'leg'],skip=(0,2))
    f=(-1.418,.296,1.2);g=(-1.418,.404,1.2)
    for i,j,t in [(0,1,f),(3,2,g)]:
        s.patch([back[i],back[j],c[j],t,c[i]],'crest',[(0,.827),(1,.533),(1,.16),(.39,.0),(0,.151)])
    s.face([c[0],f,g,c[3]],'>rim');s.face([f,c[1],c[2],g],'>rim')
    def end(x):
        return [(x,y,z) for y,z in [(.065,.9),(.142,1.003),(.249,1.125),(.349,1.187),(.442,1.121),(.526,1.052),(.57,.9)]]
    e,h=end(.342),end(1.718)
    for part in [e,h]:s.face(part,'roll',(1,2))
    for i in range(6):
        s.patch([e[i],h[i],h[i+1],e[i+1]],'mattress',[(0,1-i/6),(1,1-i/6),(1,1-(i+1)/6),(0,1-(i+1)/6)])
    l=ring(.061,.062,1.043,.347,-.112)
    r=ring(.078,.059,1.145,.365,.025)
    s.belt(leg,l,('leg',0,.48,1,.96))
    s.belt(l,r,('leg',0,.02,1,.48));s.face(r,'rim',(0,1))
    s.finish()
