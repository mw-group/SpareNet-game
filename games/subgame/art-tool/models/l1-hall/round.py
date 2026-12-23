tau=pi*2
def circle(n,r,h,shift=0,flute=0):
    return [(r*sin((j+shift)*tau/n),-r*cos((j+shift)*tau/n),h+flute*(j%2)) for j in range(n)]
def lathe(A,profile,span=4):
    for line in profile:
        z,r,k,v0,v1,*options=line
        B=circle(len(A),r,z,flute=options[1] if len(options)>1 else 0)
        loopbridge(A,B,k,v0,v1,options[0] if options else span)
        A=B
    return A
def tip(A,peak,k):
    for i in range(len(A)):mapped([A[i-1],A[i],peak],k,[(0,1),(1,1),(.5,0)])
def sill(light,T):
    # Wings of the stair return into the battered plinth
    y=2.72 if light else 3.1
    toe=y+.7
    lower=[T[1][-1],(-.862,-toe+.166,-.124),(-.763,-toe,-.124),(.763,-toe,-.124),(.862,-toe+.166,-.124),T[1][1]]
    cut(lower+[T[1][0]],[],lambda p:p[:2],lambda p:uv('shade',.5+p[0]/3,(-p[1]-y+.22)/.95))
    last=lower
    for j,(w,d,z) in enumerate([(.87,toe,.034),(.811,toe-.074,.122)]):
        B=[(-w,-y-.198,z),(-w,-d+.126,z),(-w+.128,-d,z),(w-.128,-d,z),(w,-d+.126,z),(w,-y-.198,z)]
        for i in range(5):quad([last[i],last[i+1],B[i+1],B[i]],'cap',1 if not j else .42,.42 if not j else 0,.415,.77)
        last=B
        if not j:mid=B
    base=B
    for j,(w,dy) in enumerate([(.739,-.111),(.71,.013),(.638,.108),(.542,.097),(.49,.006)]):
        B=[(x,-y-dy,z) for x,z in [(w,.122)]+[(w*cos(i*pi/10),1.458+w*sin(i*pi/10)) for i in range(11)]+[(-w,.122)]]
        def chart(p):
            x,_,z=p
            return uv('door'+str(int(light)),.5+.486*x/w*([1,.986,.88,.729,.673][j]),
                      1-(z-.122)*.47 if z<1.458 else .372-(z-1.458)/w*[.36,.341,.312,.274,.243][j])
        U=list(map(chart,B))
        if j:
            for i in range(len(B)-1):
                P=[A[i],A[i+1],B[i+1],B[i]]
                if j==1:quad(P,'deep',1,.214)
                elif j==2:quad(P,'oak',.762,.046)
                elif j==4:quad(P,'deep',.14,.951)
                else:face(P,[V[i],V[i+1],U[i+1],U[i]])
        else:outside=B
        if j==0:mount=[B]
        else:mount.append(B)
        A=B;V=U
    face(B,U)
    top=base+[a[0] for a in mount]+[a[-1] for a in mount[::-1]]
    cut(top,[],lambda p:p[:2],lambda p:uv('pave',.5+p[0]*.313,.3+(-p[1]-y)*.504))
    for i,l in [(-1,0),(1,-1)]:
        P=[t[i] for t in T[1:]]+[outside[-1 if i<0 else 0],base[l],mid[l]]
        cut(P,[],lambda p:(abs(p[0]),p[2]),lambda p:uv('foot',.41+(-p[1]-y)*.4,1-(p[2]+.124)/1.057))
    return outside
def window(light,s,cz,r):
    # The glass is the final inset, split by material at export
    for j,(w,h,y,xp,yp) in enumerate([(.792,.594,-.178,.498,.495),(.744,.552,-.039,.475,.471),(.419,.562,.07,.256,.466),(.324,.449,.094,.193,.372),(.30,.35 if light else .4,0,.177,.327)]):
        L=[side(s,x*w,r+y,cz+z*h) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        A=[uv('sash',.5+x*xp,.5-z*yp) for x,z in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        if j:
            for k in range(4):
                P=[old[k-1],old[k],L[k],L[k-1]]
                if j==1 or j==4:quad(P,'deep',1,.035,.023,.946)
                else:face(P,[B[k-1],B[k],A[k],A[k-1]])
        else:border=L
        old=L;B=A
    face(L,A,1)
    return border
def cylinder(light):
    start('light' if light else 'mill')
    n=24;h=4.659 if light else 7.54
    foot=2.85 if light else 3.25
    ledge=.9 if light else .817
    r=2.70 if light else 3.
    t=2.69 if light else 2.357
    T=[]
    for j,(ht,rr) in enumerate([(-1,foot),(-.124,foot-.045),(.475 if not light else .62,foot-.089),(ledge-.122,foot-.047),(ledge,r)]):
        B=circle(n,rr,ht)
        for l in [-1,1]:
            ang=.367 if light else .322
            B[l]=(rr*sin(ang*l),-rr*cos(ang),ht)
        if T:
            for i in range(n):
                if j>1 and i in (0,n-1):continue
                a=i%4;b=(i+1)%n
                v0,v1,code=[(),(.984,.697,'wall'),(.994,.054,'foot'),(.975,.53,'cap'),(.53,.009,'cap')][j]
                quad([T[-1][i],T[-1][b],B[b],B[i]],code,v0,v1,a/4,(a+1)/4)
        T.append(B)
    # The stone below the step ends here
    door=sill(light,T)
    C=circle(n,t,h)
    for s in range(4):
        ids=[j%n for j in range(s*6-3,s*6+4)]
        a=[B[i] for i in ids]
        if not s:a=a[:3]+door[::-1]+a[-3:]
        b=[C[i] for i in ids]
        holes=[]
        if not s:holes.append(window(light,0,3.6 if light else 4.6,2.745 if light else 2.70))
        if s==1 and not light:holes.append(window(False,s,3,2.823))
        def proj(p):return atan2(un(s,p),un(s-1,p)),p[2]
        def paint(p):
            x,z=proj(p)
            u=.5+x*2/pi
            if not light:
                u=mirror((u-.5)*1.50+.5)
                v=(h-max(ledge,z))/(h-ledge)
                v-=.092*v*(1-v)
            else:v=(h-max(ledge,z))/(h-ledge)
            return uv('plaster',u,v)
        # Curl over the eaves on the evening side
        extra=[]
        if s in (2,3) or s==1 and light:
            az=-.164 if s==3 else .158
            l=(2.161 if light else 3.108)*(.68 if s==3 else 1.)
            def point(x,y,d):
                z=h-.094-y*l
                rr=r+(t-r)*(z-ledge)/(h-ledge)+d
                return side(s,rr*sin(x*.632+az),rr*cos(x*.632+az),z)
            shape=[(-.48,.0),(.49,0),(.451,.28),(.274,.33),(.369,.55),(.235,.72),(.123,.615),(.079,.943),(-.051,1),(-.167,.864),(-.136,.612),(-.28,.504),(-.352,.677),(-.467,.505),(-.359,.338)]
            H=[point(x,y,0) for x,y in shape]
            cut(H,[],proj,lambda p:uv('ivy',.5+(proj(p)[0]-az)/.632,(h-.094-p[2])/l),[point(x,y,.147) for x,y in [(-.23,.115),(.095,.147),(.047,.469),(.019,.786),(.207,.397)]])
            holes.append(H)
        levels=([1.52,2.34,3.03,3.92] if light else [1.52,2.36,3.36,4.4,5.44,6.42])
        def at(ang,z):
            rr=r+(t-r)*(z-ledge)/(h-ledge)+.032*sin(pi*(z-ledge)/(h-ledge))
            return side(s,rr*sin(ang),rr*cos(ang),z)
        left=[at(-pi/4,z) for z in levels]
        right=[at(pi/4,z) for z in levels]
        extra=[]
        for z in levels:
            for u in [-pi/6,-pi/12,0,pi/12,pi/6]:
                if s==0 and (z<2.31 and abs(u)<.4 or abs(z-(3.6 if light else 4.6))<.825 and abs(u)<.424):continue
                if s==1 and not light and abs(z-3)<.956 and abs(u)<.424:continue
                if len(holes) and (s>1 or (s==1 and light)) and z>h-l-.286 and abs(u-az)<.375:continue
                extra.append(at(u,z))
        if not light:
            # Break the chart on meridians that miss the woodwork. This keeps
            # the returns of the two windows free from mirrored brush strokes.
            lft=[at(-pi/6,z) for z in levels];rgt=[at(pi/6,z) for z in levels]
            cut(a[:2]+lft+b[1::-1]+left[::-1],[],proj,paint)
            cut(a[-2:]+right+b[-1:-3:-1]+rgt[::-1],[],proj,paint)
            cut(a[1:-1]+rgt+b[-2:0:-1]+lft[::-1],holes,proj,paint,[p for p in extra if abs(proj(p)[0])<.4])
        else:
            cut(a+right+b[::-1]+left[::-1],holes,proj,paint,extra)
    if light:beacon(C)
    else:bonnet(C)
    end()
def bonnet(C):
    A=lathe(C,[(7.697,2.446,'deep',1,0),(7.848,2.496,'oak',1,0),(7.977,2.703,'deep',1,0),(8.13,2.746,'clay',1,.92,2,-.061)])
    # A collar rising out of the shingle course, on the reference axis
    B=circle(24,2.59,8.96,flute=-.03)
    for i in range(1,23):
        quad([A[i],A[i+1],B[i+1],B[i]],'clay',.923,.585,i%2/2,(i%2+1)/2)
    for j,(r,d) in enumerate([(.342,2.637),(.286,2.824),(.21,2.879),(.192,3.293),(.153,3.4)]):
        M=[(x,-d,z) for x,z in ringrad(10,0,8.6,r)]
        if not j:
            cut([A[-1],A[0],A[1],B[1],B[0],B[-1]],[M],lambda p:(p[0],p[2]),lambda p:uv('clay',.5+p[0]*.676,.923-(p[2]-8.06)*.38))
        else:loopbridge(L,M,['','deep','gold','deep','oak'][j],1,0,2)
        L=M
    planar(M,'deep',(0,2))
    L=lathe(B,[(9.289,2.498,'clay',.585,.452,2,-.045),(9.623,2.315,'clay',.452,.327,2,-.045),
               (9.979,2.002,'clay',.327,.206,2,-.04),(10.286,1.563,'clay',.206,.104,2,-.035),
               (10.533,1.02,'clay',.104,.037,1,-.038),(10.681,.53,'clay',.037,0,1)])
    M=circle(12,.301,10.84)
    for i in range(12):
        j=(i+1)%12
        mapped([L[2*i],L[2*i+1],L[2*j],M[j],M[i]],'oak',[(0,1),(.5,1),(1,1),(1,0),(0,0)])
    M=lathe(M,[(10.958,.327,'gold',1,.2),(11.071,.234,'gold',.2,0)])
    tip(M,(0,0,11.158),'gold')
def beacon(C):
    L=lathe(C,[(4.762,2.694,'deep',1,0),(4.865,2.818,'oak',.91,.22),(5,2.752,'cap',.72,.08),(5,1.711,'walk',1,0,3),(5.155,1.699,'cap',1,0)])
    for j in range(4):
        L=lathe(L,[(6.45+1.45*j,1.65-.05*j,'stripe'+str(1-j%2),1,0,3)])
    L=lathe(L,[(10.86,1.711,'deep',1,0),(10.979,1.81,'oak',1,0),(11.032,1.997,'deep',1,.53),(11.146,2.015,'oak',.85,.09),(11.214,1.939,'gold',.87,.21),(11.214,1.278,'walk',1,0)])
    H=circle(24,1.34,12.785)
    low=[];high=[]
    for s in range(6):
        a=s*pi/3;D=[]
        for j,(w,h,d,z) in enumerate([(.152,.148,.954,11.214),(.163,.139,.954,11.383),(.105,.107,.955,11.497),(.097,.096,.955,12.529),(.15,.144,.951,12.63),(.151,.146,.951,12.785)]):
            G=[(x*cos(a)+(d+y)*sin(a),x*sin(a)-(d+y)*cos(a),z) for x,y in [(-w,-h),(w,-h),(w,h),(-w,h)]]
            if D:loopbridge(D,G,['','deep','gold','oak','gold','deep'][j],1,0)
            else:low.append(G)
            D=G
        high.append(G)
    for A,B,key in [(L,low,'pave'),(H,high,'well')]:
        cut(A,B,lambda p:p[:2],lambda p:uv(key,.5+p[0]/2.7,.5+p[1]/2.7))
    M=lathe(H,[(12.922,1.412,'slate',1,.88),(13.074,1.243,'slate',.88,.679),(13.33,.889,'slate',.679,.368),(13.607,.521,'slate',.368,.062)])
    E=circle(12,.162,13.876)
    for i in range(12):
        k=(i+1)%12
        mapped([M[2*i],M[2*i+1],M[2*k],E[k],E[i]],'slate',[(0,.38),(.25,.38),(.5,.38),(.5,.03),(0,.03)])
    E=lathe(E,[(14.03,.203,'gold',1,.24)])
    tip(E,(0,0,14.208),'gold')
cylinder(False)
cylinder(True)
