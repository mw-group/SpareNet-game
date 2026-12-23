# Northern door. The rebate is wide enough to receive the moving slab.
def cabinet():
    def loc(x,z,d):return (x,-4.4+d,z)
    A=None
    for j,(w,b,t,d) in enumerate([(3.695,.23,3.61,0),(3.71,.2,3.62,.27),(3.67,.255,3.53,.4),(3.58,.341,3.43,.4)]):
        profile=outline(w,b,t,.113)
        for i in (5,1):
            profile[i:i]=[(x,b if i==1 else t) for x in ([-1.94,0,1.94] if i==1 else [1.94,0,-1.94])]
        B=[loc(x,z,d) for x,z in profile]
        if A:loopbridge(A,B,['','deep','oak','oak'][j],1,0)
        else:border=B
        A=B
    holes=[]
    for row in range(3):
        for col in range(5):
            x=(col-2)*1.425;z=.85+row*1.015
            for j,(w,h,d) in enumerate([(.636,.421,.4),(.601,.397,.302),(.581,.342,.047)]):
                B=[loc(x+a*w,z+b*h,d) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
                if not j:holes.append(B)
                else:
                    for k in range(4):
                        l=(k+1)%4
                        key='oak' if (j==1 and k!=2) or (j==2 and k==0) else 'deep'
                        quad([C[k],C[l],B[l],B[k]],key,0,1)
                C=B
            k=[0,5,1,8,4,3,0,2,4,7,5,1,8,6,2][5*row+col]
            left=k%3/3;top=k//3/3
            quad(B,'mail',top+.327,top+.006,left+.006,left+.327)
    cut(A,holes,lambda p:(p[0],p[2]),lambda p:uv('oak',.5+p[0]/7.16,1-(p[2]-.341)/3.089))
    return border
def tuft(s,d,c,z,w,h,ivy=False):
    # The roots stitch directly into the host chart.
    shape=[(-.34,0),(.32,.03),(.49,.26),(.35,.33),(.5,.62),(.23,.56),(.28,1),(.035,.79),(-.11,.95),(-.19,.61),(-.44,.78),(-.34,.45),(-.5,.4),(-.34,.27),(-.46,.145)]
    if ivy:shape=[(-.47,.98),(.42,1),(.496,.855),(.29,.68),(.4,.51),(.28,.37),(.12,.53),(.16,.18),(.042,0),(-.13,.13),(-.15,.31),(-.32,.22),(-.28,.53),(-.47,.67)]
    def P(u,v,y):return side(s,c+w*u,d+y,z+h*v)
    outer=[P(u,v,0) for u,v in shape]
    def paint(p):return uv('ivy' if ivy else 'fern',.5+(un(s,p)-c)/w,1-(p[2]-z)/h)
    mid=[P(x,y,b) for x,y,b in [(-.245,.42,.148),(-.08,.64,.23),(.22,.52,.153),(.083,.27,.195),(-.128,.17,.116)]]
    cut(outer,[],lambda p:(un(s,p),p[2]),paint,mid)
    return outer
def crest(front,back):
    # low swept shoulders, a thick tablet carved with the envelope and seal
    def pos(x,d,z):return (-x,d,z)
    L=[front[0],front[-1]];M=back
    for j,(w,b,f,z) in enumerate([(1.79,5.25,5.72,5.16),(1.52,5.31,5.71,5.3),(1.416,5.39,5.73,5.46)]):
        A=[pos(a*w,f,z) for a in (-1,1)]
        B=[pos(a*w,b,z) for a in (-1,1)]
        for a,b in [(L,A),(M,B),([L[0],M[0]],[A[0],B[0]]),([L[1],M[1]],[A[1],B[1]])]:
            if j==0 and a is L:cut(front+b[::-1],[],lambda p:(p[0],p[2]),lambda p:uv("cap",.5+p[0]/3.74,1-(p[2]-5)/.3));continue
            quad(a+b[::-1],'cap' if j!=1 else 'shade',1,0,0,.78)
        L=A;M=B
    # Crown wraps round the back. Carve the front panel without any coplanar backing.
    shape=[(-1.416,5.46),(1.416,5.46),(1.416,6.758),(1.272,6.913),(.18,6.981),(-.18,6.981),(-1.284,6.898),(-1.416,6.758)]
    def tablet(w,b,t):return outline(w,b,t,.117)
    A=[pos(x,5.39,z) for x,z in shape]
    B=[pos(x,5.73,z) for x,z in shape]
    for i in range(1,8):
        k=(i+1)%8;quad([A[i],A[k],B[k],B[i]],'cap',1,.08,.39,.653)
    planar(A,'wall',(0,2),(-2,2,4.1,8.4))
    C=[pos(x,5.824,z) for x,z in tablet(1.33,5.554,6.838)]
    def panel(p):return uv('post',.5-p[0]/2.708,1-(p[2]-5.54)/1.314)
    for i in range(8):
        k=(i+1)%8;quad([B[i],B[k],C[k],C[i]],'cap',.7,.1,.42,.83)
    D=[pos(x,5.824,z) for x,z in ringrad(16,0,6.034,.427)]
    cut(C,[D],lambda p:(-p[0],p[2]),panel)
    for r,d in [(.36,5.934),(.258,5.964)]:
        E=[pos(x,d,z) for x,z in ringrad(16,0,6.034,r)]
        for i in range(16):
            P=[D[i-1],D[i],E[i],E[i-1]]
            face(P,[panel(p) for p in P])
        D=E
    face(D,[panel(p) for p in D])
# Stagger the turns of the wall trim clear of the ferns. The stone runs
# continuously over each chamfer and across the steps beside the door.
courses=[
    ((-4.805,-1.81,1.64,4.805),(.955,.062,.932,.112)),
    ((-5.305,-2.16,.99,5.305),(.034,.925,.026,.891)),
    ((-4.805,-1.01,1.01,4.805),(.965,.019,.972,.041)),
    ((-5.305,-1.48,1.865,5.305),(.135,.981,.042,.864))]
def facade_u(s,x):
    span,key=courses[s]
    j=0 if x<span[1] else 1 if x<span[2] else 2
    t=(x-span[j])/(span[j+1]-span[j])
    return key[j]+(key[j+1]-key[j])*t

def cabinet_wall(frame,wood):
    # Split the actual stone surround along the centre line. No triangle
    # can span a mirror of the painted course above or below the cabinet.
    def half(loop,sg):
        j=next(i for i,p in enumerate(loop) if p[0]==0 and sg*(loop[(i+1)%len(loop)][0])>0)
        return [p for p in loop[j:]+loop[:j] if sg*p[0]>=0]
    for sg in [-1,1]:
        poly=half(frame,sg)+half(wood,sg)[::-1]
        def chart(p):
            # One complete course between the woodwork and the dark string
            # course. Use the divisions of the top rail to space the joints.
            u=np.interp(p[0],[-3.795,-1.92,0,1.92,3.795],[.869,.018,.95,.052,.853])
            return uv('wall',u,np.interp(p[2],[.11,3.61,4.124],[1,.327,.169]))
        cut(poly,[],lambda p:(p[0],p[2]),chart)

def hall():
    start('hall')
    # Outer stone courses and the inner returns have matching mitres. Four sides share every corner.
    zed=[-1.005,.021,.592,.727,4.124,4.251,4.418,4.505,4.869,5.]
    outer=[.056,.081,.082,-.02,-.02,.066,-.005,.084,.084,.002]
    inner=[.052,.052,.065,0,0,.063,0,.04,.04,0]
    floors=[]; jamb={};tops=[];doors={}
    for s in range(4):
        T=[]
        for inside in [False,True]:
            a=(3.9 if inside else 5.1)+.5*(s%2);d=(3.9 if inside else 5.1)+.5*(1-s%2)
            rows=[]
            for i,z in enumerate(zed):
                if inside and i==0:continue
                if inside and i==1:z=.11
                r=(inner if inside else outer)[i]
                f=d+(-r if inside else r)
                w=a-r if inside else a+r
                # Shared bevel across successive faces
                left=[(-w+.21,f),(-a+.53,f)] if inside else [(-w+.275,f),(-a+.864,f),(-a+1.017,f-(.095 if i in (0,1,2,5,7,8) else .036))]
                if inside and s==0:left=left[:1]
                if inside and s==0:left[0]=(-w+.105,f)
                right=[(-x,y) for x,y in left[::-1]]
                if s==2:
                    g=1.29 if inside else 1.01
                    middle=[(-1.84,f),(-1.53,f),(-1.408,f+(.073 if not inside else 0)),(-g,f+(.073 if not inside else 0)),(g,f+(.073 if not inside else 0)),(1.408,f+(.073 if not inside else 0)),(1.53,f),(1.84,f)]
                    if inside:middle=[(-1.84,f),(-g,f),(g,f),(1.84,f)]
                elif inside and s==0:middle=[] if i in (2,3) else [(-1.9,f),(0,f),(1.9,f)]
                else:middle=[(0,f)]
                if i==9 and s==2 and not inside:
                    middle=[(-1.84,f),(-1.53,f),(-1.408,f+.073),(-g,f+.073),(g,f+.073),(1.408,f+.073),(1.53,f),(1.84,f)]
                row=[]
                for j,(x,y) in enumerate(left+middle+right):
                    zz=z
                    if i in (8,9) and s!=2 and not inside:
                        if (s==1 and j in (1,2)) or (s==3 and j==4) or (s==0 and j==3):zz-=.147 if i==9 else .19
                    row.append(side(s,x,y,zz))
                if not inside and s!=2:
                    for j,x in [(3,courses[s][0][2]),(2,courses[s][0][1])]:
                        p,q=row[j:j+2]
                        t=(x-un(s,p))/(un(s,q)-un(s,p))
                        row.insert(j+1,tuple(a+t*(b-a) for a,b in zip(p,q)))
                if s==2:
                    k=len(row)//2
                    for q in (-1,1):jamb[inside,i,q]=row[k-(q<0)]
                if i==9:T.append(row)
                if i==1 and inside:floors.append(row)
                if rows:
                    A=rows[-1];B=row
                    key=['','foot','foot','cap','wall','shade','cap','shade','cap','cap'][i]
                    if inside and s==0 and i in (2,3,4):
                        if i==2:stored=A
                        if i==4:
                            frame=stored+[L[-1] for L in rows[1:]]+B[::-1]+[L[0] for L in rows[:0:-1]]
                            cabinet_wall(frame,cabinet())
                    else:
                        for j in range(len(A)-1):
                            if s==2 and j==len(A)//2-1 and i<=7:continue
                            P=[A[j],A[j+1],B[j+1],B[j]]
                            x0,x1=[un(s,p) for p in P[:2]]
                            if i==4:
                                w=x1-x0
                                if w>2 or (not inside and s!=2 and w>.8):
                                    holes=[]
                                    if not inside:
                                        plants={(0,0):(-2.83,.74,1.69,1.28),(1,1):(2.096,.74,1.842,1.286),(2,1):(3.02,.74,1.72,1.26),(3,0):(-2.79,.74,1.38,1.15),(2,0):(-2.99,2.24,1.74,1.86),(3,1):(3.17,1.88,1.86,2.22),(1,0):(-3.57,1.76,1.72,2.34)}
                                        if (s,int(x0>=0)) in plants and x0*x1>0:
                                            cx,ht,bw,bh=plants[s,int(x0>=0)]
                                            holes=[tuft(s,f,cx,ht,bw,bh,ht>1)]
                                    def chart(p):
                                        u=facade_u(s,un(s,p))
                                        if inside:
                                            u=(un(s,p)-x0)/w
                                            if s%2:u=1-u
                                        return uv('wall',u,(4.124-p[2])/3.397)
                                    cut(P,holes,lambda p:(un(s,p),p[2]),chart)
                                elif not inside:
                                    quad(P,'wall',1,0,facade_u(s,x0),facade_u(s,x1))
                                else:
                                    l=.36 if j%2 else .653
                                    quad(P,'wall',.999,.001,l,l+min(.34,w*.24))
                            elif inside and s==0:
                                u0,u1=([.107,.937,.071,.849,.122] if i in (5,7)
                                      else [.061,1,.374,1,.009] if i in (8,9)
                                      else [.682,.173,.892,.089,.782])[j:j+2]
                                quad(P,key,1 if i!=9 else .24,.24 if i==8 else .024,u0,u1)
                            elif not inside and not(s==2 and x0<0<x1):
                                v0,v1=(.99,.793) if i==1 else (1 if i!=9 else .24,.24 if i==8 else .024)
                                face(P,[uv('wall' if i==1 else key,facade_u(s,un(s,p)),v) for p,v in zip(P,[v0,v0,v1,v1])])
                            else:
                                frac=max(.028,min(1,(x1-x0)*.232))
                                if i==1:quad(P,'wall',.99,.793,.0,frac)
                                else:quad(P,key,1 if i!=9 else .24,.24 if i==8 else .024,0,frac)
                rows.append(row)
            if inside:inners=rows
            else:outers=rows
        tops.append(T);doors[s]=(outers,inners)
    for s in range(4):
        n=(s+1)%4
        for layer in (0,1):
            last=None
            for i,(a,b) in enumerate(zip(doors[s][layer],doors[n][layer])):
                j=i+layer;row=[a[-1],b[0]]
                if last and not layer:
                    key=['','wall','foot','cap','wall','shade','cap','shade','cap','cap'][j]
                    v0,v1=(.99,.793) if j==1 else (1 if j!=9 else .24, .24 if j==8 else 0 if j==4 else .024)
                    face(last+row[::-1],[uv(key,facade_u(k,un(k,p)),v) for p,k,v in zip(last+row[::-1],[s,n,n,s],[v0,v0,v1,v1])])
                elif last:
                    quad(last+row[::-1],'wall' if j in (1,4) else 'cap' if j in (3,6,8,9) else 'foot' if j==2 else 'shade',1,0,.295,.408)
                last=row
        A,B=tops[s];C,D=tops[n]
        # End mitres
        quad([A[-1],C[0],D[0],B[-1]],'pave',.54,.11,.51,.69)
        def pavement(p):return uv('pave',mirror(.5+un(s,p)/3.24),.135+.324*((5.6 if s%2==0 else 5.1)-un(s-1,p)))
        if s!=2:cut(A+B[::-1],[],lambda p:p[:2],pavement)
        else:
            M=[side(2,t,5.26,5) for t in (-1.84,1.84)]
            cut(A[:4]+M+A[-4:]+B[::-1],[],lambda p:p[:2],pavement)
            crest(A[3:-3],M)
    # Door head and reveals
    for sg in (-1,1):
        old=None
        for i in range(8):
            a=jamb[0,i,sg]
            b=jamb[1,i,sg] if i else side(2,sg*1.29,4.348,-1.005)
            P=[a,side(2,sg*1.01,5.44,a[2]),side(2,sg*1.29,5.39,a[2] if i!=7 else 4.793),side(2,sg*1.29,4.6,a[2] if i!=7 else 4.793),b]
            if old:
                u=facade_u(2,sg*1.01)
                for j in range(4):
                    panel=[old[j],old[j+1],P[j+1],P[j]]
                    if i==4:
                        v=u-sg*.242*dist(old[j],old[j+1])
                        quad(panel,'wall',1,0,u,v)
                        u=v
                    else:quad(panel,'shade',1,0,.02,.109)
            if not i:
                if sg<0:L=b
                else:R0=b
            old=P
        if sg<0:head=P
    for j in range(4):quad([head[j],head[j+1],P[j+1],P[j]],'shade',1,0)
    # paved room, mitred into inside walls. Grid follows existing threshold nodes.
    face([L,R0,jamb[1,1,1],jamb[1,1,-1]],[uv('wall',u,v) for u,v in [(0,1),(.49,1),(.49,.8),(0,.8)]])
    rim=sum(floors,[])
    # fill a three by three carpet and triangulate the return along the edges
    def room_uv(p):return uv('pave',mirror(1.5+p[0]/2.64),mirror(1.5-p[1]/2.98))
    grid=[[(x,y,.11) for x in [-3.46,-1.32,1.32,3.46]] for y in [-3.96,-1.49,1.49,3.96]]
    for a,b in zip(grid,grid[1:]):
        for i in range(3):
            X=[a[i],a[i+1],b[i+1],b[i]];face(X,list(map(room_uv,X)))
    strip=grid[0]+[grid[1][-1],grid[2][-1]]+grid[-1][::-1]+[grid[2][0],grid[1][0]]
    cut(rim,[strip],lambda p:p[:2],lambda p:uv('walk',mirror(.5+p[0]*.442),mirror(.5+p[1]*1.055)))
    end()
hall()

def gate():
    start('door-hall')
    # Leaves of weathered blue pine, metal passes through routed seats
    def section(w,d,z,be):
        return [(x,y,z) for x,y in outline(w,-d,d,be)]
    levels=[-.95,.44,.54,.65,.75,2.045,2.14,2.25,2.35,3.645,3.745,3.85,3.95,4.645,4.745]
    prev=None
    edges=[]
    for j,z in enumerate(levels):
        B=section(1.242 if j!=14 else 1.174,.25 if j!=14 else .173,z,.092)
        edges.append(B)
        if prev:
            if j==14:
                for i in range(8):
                    l=(i+1)%8
                    quad([prev[i],prev[l],B[l],B[i]],'oak',.42,.07)
                break
            if j in (2,3,4,6,7,8,10,11,12):
                # three raised riveted straps, integrated into the slab
                a=[0,.21,.79,1];t=(j-2)%4
                C=[(x,.25+[.084,.09,0][t],z) for x,_,z in B[4:6]]
                quad(rail+C[::-1],'band',1-a[t],1-a[t+1],.0,1.)
                for k in [0,1]:quad([prev[4+k],B[4+k],C[k],rail[k]],'deep',1,0,0,.2)
                rail=C
            else:
                left=prev[5];right=prev[4]
                panel=[left,right,B[4],B[5]]
                def paint(p):
                    u=.5-p[0]/2.302
                    v=(4.58-p[2])/4.30 if p[2]>.42 else .561
                    return uv('boards',max(0,min(1,u)),max(0,min(1,v)))
                if j==9:
                    holes=[]
                    for x in [-.70,0,.70]:
                        for k,(r,d) in enumerate([(.306,.25),(.289,.355),(.209,.4)]):
                            E=[(-a,d,b) for a,b in ringrad(14,x,3,r)]
                            def horn(p):return uv('horn',.5+(-p[0]-x)/.653,.5-(p[2]-3)/.653)
                            if not k:holes.append(E)
                            else:
                                for q in range(14):
                                    P=[F[q-1],F[q],E[q],E[q-1]]
                                    if k==1:quad(P,'gold',1,.37,.03,.4)
                                    else:face(P,list(map(horn,P)))
                            F=E
                        face(E,list(map(horn,E)))
                    cut(panel,holes,lambda p:(p[0],p[2]),paint)
                elif j==14:quad(panel,'oak')
                else:face(panel,list(map(paint,panel)))
                rail=B[4:6]
        prev=B
    for j,k in [(0,1),(1,5),(5,8),(8,13)]:
        aa,bb=edges[j],edges[k]
        quad([aa[0],aa[1],bb[1],bb[0]],'boards',.994,.445 if j==0 or j==5 else .464)
        for i,l in [(1,2),(2,3),(6,7),(7,0)]:
            mapped([aa[i],aa[l],bb[l],bb[i]],'deep',[(0,0),(0,1),(1,1),(1,0)])
        for i,l in [(3,4),(6,5)]:
            pts=[aa[i]]+[row[l] for row in edges[j:k+1]]+[bb[i]]
            cut(pts,[],lambda p:p[1:],lambda p:uv('deep',(p[2]-levels[j])/(levels[k]-levels[j]),(.25-p[1])/.092))
    planar(B,'oak');end()
gate()

def timber_ceiling():
    # Three shallow recesses in one continuous skin. The underside of the
    # two joists and the entire outside contour sit on the 5 m spring line.
    # Match even the narrower chamfers behind the pigeonholes.
    previous=None
    for k in range(3):
        y0,y1=[(-4.4,-1.53),(-1.34,1.34),(1.53,4.4)][k]
        lo,hi=(.105 if k==0 else 0),(.21 if k==2 else 0)
        bottom=[(x,y0,5) for x in (-3.9+lo,0,3.9-lo)]
        top=[(x,y1,5) for x in (-3.9+hi,0,3.9-hi)]
        if previous:
            for s in (-1,1):
                i=1+s
                quad([previous[i],previous[1],bottom[1],bottom[i]],'oak',.03,.975)
        previous=top
        bays=[[(x,y,5.149) for x in (-3.762,0,3.762)]
              for y in (y0+.126,(y0+y1)/2,y1-.126)]
        for s in (-1,1):
            i=1+s
            for rim,row in [(bottom,bays[0]),(top,bays[2])]:
                quad([rim[i],rim[1],row[1],row[i]],'deep',.0,1)
                quad([row[i],row[1],bays[1][1],bays[1][i]],'ceiling',0,1)
            # Return the short ends down to the walls without filling any
            # part of the bearing strip. Timber grain follows the return.
            a,b,c=[r[i] for r in bays]
            p=(3.9*s,y0+(.21 if lo else 0),5)
            q=(3.9*s,y1-(.21 if hi else 0),5)
            mapped([p,a,b],'deep',[(0,.18),(0,1),(.5,1)])
            mapped([p,b,q],'deep',[(0,.18),(.5,1),(1,.18)])
            mapped([q,b,c],'deep',[(1,.18),(.5,1),(1,1)])
            if lo:mapped([bottom[i],p,a],'deep',[(.12,.17),(.36,.17),(.24,1)])
            if hi:mapped([top[i],q,c],'deep',[(.58,.17),(.83,.17),(.71,1)])

def roof():
    start('hall-roof')
    # Outer bevel of the slabs, grass lip, clipped setback behind the crest
    # Four spans a side for a continuous carpet across the walkable surface
    def loop(x,y,z,c,bow):
        L=[]
        for s in range(4):
            w,d=(x,y) if s%2==0 else (y,x)
            for i,t in enumerate([-w+c,-w*.5,0,w*.5,w-c]):
                f=d
                if s==2 and i in (1,2,3):f=min(d,[5.137,5.197,5.228,5.143,5.063,4.968][loop.index])
                zv=0 if s==2 else (sin(i*5.23+s*7)*bow)
                L.append(side(s,t,f,z+zv))
        return L
    A=None
    for j,(x,y,h,c,b) in enumerate([(5.098,5.604,5,.31,0),(5.205,5.693,5.108,.279,.027),(5.184,5.689,5.379,.285,.044),(5.061,5.549,5.493,.308,.033),(4.78,5.26,5.51,.264,.04),(4.625,5.102,5.638,.272,.016)]):
        loop.index=j;B=loop(x,y,h,c,b)
        if A:
            for i in range(20):
                P=[A[i-1],A[i],B[i],B[i-1]]
                t=i%5
                if j==5:
                    quad(P,'moss',.43,.31,.11,.187 if t==0 else .912)
                else:
                    v0,v1,key=[(),(1,.781,'shade'),(.82,.21,'cap'),(.21,.012,'cap'),(.9,.35,'walk')][j]
                    quad(P,key,v0,v1,0,.124 if t==0 else (.65 if j!=4 else 1))
        A=B
    def pavegrid(G,k):
        for j in range(len(G)-1):
            for i in range(len(G[0])-1):
                a,b=G[j],G[j+1]
                P=[a[i],a[i+1],b[i+1],b[i]]
                quad(P,k,j%2,1-j%2,i%2,1-i%2)
    G=[A[:5]]
    for i in range(1,4):
        a,b=A[19-i],A[5+i]
        G.append([a]+[(A[j][0],b[1],5.648+.013*sin(i*12+j*17)) for j in (1,2,3)]+[b])
    G.append(A[10:15][::-1])
    pavegrid(G,'moss')
    for i,j,l in [(0,19,18),(4,5,6),(10,9,8),(14,15,16)]:
        mapped([A[i],A[j],A[l]],'moss',[(.07,.022),(.0,.129),(.056,.94)])
    timber_ceiling()
    end()
roof()
