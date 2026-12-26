def gable(m,far):
    slope=math.tan(radians(4))
    def pt(x,z):return (x,z+slope*(x+1.1))
    def beam(x):return (x,6.76+slope*x)
    extent=[(-4.2,0),(4.2,0),(4.2,7.4),(.25,9.4),(-4.2,7.4)]
    def P(p,sign):return (p[0],sign*.2,p[1])
    patches={-1:[],1:[]}
    through=[]
    def patch(p,r,grain=False,anchor=.5):
        patches[s].append((p,r,grain,anchor))
    def rect(x,X,y,Y,r,fn=pt,grain=False):
        patch([fn(x,y),fn(X,y),fn(X,Y),fn(x,Y)],r,grain)
    if far:
        # Shared corner positions preserve the footprint in both transverse
        # projections. Each side flares back to full depth at the shutter panel.
        a,b,c,d,e=extent
        for s in (-1,1):
            u,v,w,t=pt(-2.68,2.43),pt(-2.68,4.5),pt(-.26,4.5),pt(-.26,2.43)
            patch([a,b,t,u],(10,451,212,657))
            patch([a,u,v,e],brick if s<0 else paper)
            patch([u,t,w,v],(500,26,617,188))
            patch([t,b,w],(12,455,211,666))
            patch([b,c,w],brick if s<0 else paper)
            patch([v,w,c,d,e],(9,368,215,543))
        def P(p,sign):
            face=-1 if p in (extent[0],extent[2]) else 1 if p in (extent[1],extent[4]) else sign
            return (p[0],.2*face,p[1])
    else:
        for s in (-1,1):
            a,b,c,d,e=extent
            A=(-4.016,.14);B=(4.04,.14);C=(4.017,7.281);D=(.24,9.18);E=(-4.0,7.28)
            L=(-3.884,beam(-3.884)[1]);R=(3.946,beam(3.946)[1])
            U=(L[0]-.008,L[1]+.175);V=(R[0]+.004,R[1]+.175)
            # Tapered oak edging. Each panel is a region of the solid skin.
            patch([a,b,B,A],(760,693,782,1010),True)
            patch([a,A,L,U,E,e],flip(oak2))
            patch([B,b,c,C,V,R],ebony)
            patch([e,E,D,d],coal,True)
            patch([d,D,C,c],oak2,True)
            patch([U,V,C,D,E],(11,452,214,663))
            patch([L,R,V,U],(612,691,634,1011),True)
            x1,x2=-1.965,-.255
            w0,w1=-1.8,-.4
            z0,z1=2.46,4.54
            W,X,Y,Z=pt(x1,z0),pt(x2,z0),pt(x2,z1),pt(x1,z1)
            f0=pt(-3.92,z0);f1=pt(3.997,z0)
            f2=pt(3.962,z1);f3=pt(-3.965,z1)
            if s<0:
                f3=(-3.943,4.88);f2=(3.969,4.47);f0=(-3.923,2.58);f1=(3.99,3.56)
            # Continue raked jambs to the floor.
            patches[s][-6]=([a,A,f0,f3,L,U,E,e],oak2,False,.5)
            patches[s][-5]=([B,b,c,C,V,R,f2,f1],coal,False,.5)
            torn=[(.7,4.98),(.448,4.739),(1.38,4.881),(2.238,5.42),(1.981,5.104),(3.327,4.62),(3.157,4.915)] if s<0 else []
            scab=[(.42,2.324),(.847,2.335),(1.724,2.127),(1.468,2.369),(2.41,2.608),(2.189,2.769),(3.721,3.415)] if s<0 else []
            patch([f3]+([pt(-2.694,z1)] if s<0 else [])+[Z,Y]+torn+[f2,R,L],(9,454,212,659))
            rect(x1,x2,z0,2.6,lip,grain=False)
            rect(x1,w0,2.6,4.4,ebony)
            rect(w1,x2,2.6,4.4,mould)
            rect(x1,x2,4.4,z1,rail)
            rect(-1.49,-1.405,2.6,4.4,coal)
            rect(-1.09,-1.018,2.6,4.4,ebony)
            rect(-1.018,w1,2.6,4.4,door if s<0 else rev(panel))
            if s<0:
                J=pt(-2.694,z0);K=pt(-2.694,z1)
                patch([f0,J,K,f3],brick)
                rect(-2.694,x1,z0,z1,rev(door))
            else:
                patch([f0,W,Z,f3],paper)
            if s<0:
                patch([X]+scab+[f1,f2]+torn[::-1]+[Y],brick)
            else:
                # Unfaded rectangle enclosed by a continuous damask run.
                a0=(.99,2.94);a1=(2.493,2.94);a2=(2.493,4.477);a3=(.99,4.477)
                patch([X,f1,a1,a0],paper);patch([f1,f2,a2,a1],paper)
                patch([Y,a3,a2,f2],paper);patch([X,a0,a3,Y],paper)
                patch([a0,a1,a2,a3],lime)
            # Sundered plaster. Sawtooth silhouette, no decal or overlay.
            crack=[X,(.61,2.072),(.562,1.872),(1.96,1.477),(1.86,1.279),(2.73,.782),(2.84,.849),(3.91,.14)]
            low=[pt(x2-.068,z0),(.519,2.024),(.477,1.824),(1.849,1.444),(1.776,1.24),(2.739,.705),(2.851,.78),(3.833,.14)]
            for i in range(len(low)-1):
                patch([low[i],low[i+1],crack[i+1],crack[i]],coal if i%3 else oak2,True)
            patch([A,low[-1]]+low[-2::-1]+[W]+([J] if s<0 else [])+[f0],(11,463,212,669))
            patch([X]+crack[1:]+[B,f1]+scab[::-1],(12,454,209,654))
        for l,r in [(-1.8,-1.49),(-1.405,-1.09)]:
            through.append([pt(l,2.6),pt(r,2.6),pt(r,4.4),pt(l,4.4)])
    pts=set(tuple(p) for group in patches.values() for face,_,_,_ in group for p in face)
    def expand(poly):
        q=[]
        for a,b in sides(poly):
            d=dist(a,b)
            q.extend(sorted([p for p in pts if p!=b and abs(dist(a,p)+dist(p,b)-d)<1.e-10],key=lambda p:dist(a,p)))
        return q
    for s in (-1,1):
        for face,r,rot,anchor in patches[s]:
            q=expand(face)
            coords=[(x,-z) for x,z in q]
            # A common projection across the exposed wallpaper around the blank.
            uv=None
            if far and r==(9,368,215,543):
                uv=[(112+x*23,428-(z-6.76-slope*x)*23) for x,z in q]
            if r==paper and not far and min(x for x,z in q)>-1:
                uv=[(539+(x+.26)*35,672-(z-2.4)*34) for x,z in q]
            m.poly([P(t,s) for t in q],r,coord=coords,rot=rot,uv=uv,v=anchor)
    for pp in [extent]+through:
        q=expand(pp)
        if far:
            for a,b in sides(q):
                side=list(dict.fromkeys([P(a,-1),P(b,-1),P(b,1),P(a,1)]))
                if len(side)>2:m.poly(side,oak2,rot=True)
            continue
        m.strip([P(t,-1) for t in q],[P(t,1) for t in q],([oak2,oak,ash,ash,oak2] if pp is extent else [ash,ebony,coal,oak2]),rot=True)

def mattress(m,far):
    if far:
        shape=[(-2.56,-1.86),(2.21,-1.952),(2.57,-1.7),(2.53,1.91),(-2.29,1.94),(-2.56,1.62)]
        a=[(x*.99,y*.99,0) for x,y in shape];b=[(x,y,z) for (x,y),z in zip(shape,[.8,.876,.82,.865,.87,.84])]
        m.poly(a,felt);m.strip(a,b,felt,v=.89);m.poly(b,(12,442,214,663))
        return
    # The boxing of the eight layers shares each compressed welt.
    base=[(-2.39,-1.855),(2.195,-1.877),(2.491,-1.62),(2.44,1.68),(2.21,1.893),(-2.36,1.895),(-2.485,1.459)]
    off=[(-.03,.04),(.046,-.035),(-.077,.028),(.055,.064),(-.02,-.066),(.051,.015),(-.056,-.04),(.061,.05),(-.028,-.018)]
    for k,(u,v) in enumerate(off):
        b=[]
        for i,(x,y) in enumerate(base):
            f=(sin(i*27+k*13)*.026 if k else 0)
            z=k*.11 + f*(.6 if k<7 else 0)
            if k==8:z=[.742,.883,.9,.84,.755,.892,.895][i]
            if k==7:z=[.666,.762,.773,.753,.673,.752,.77][i]
            if k==6:z=[.601,.654,.666,.648,.611,.649,.66][i]
            b.append((max(-2.6,min(2.6,x+u+f)),max(-2,min(2,y+v-f)),z))
        if k==0:m.poly(b,flip(felt))
        else:
            for i,(p,q) in enumerate(sides(b)):
                j=(i+1)%len(b)
                w=dist(p,q)
                # A strip from the brush shadow into the inked hem of the fabric.
                rect=(235,364,525,378)
                panel=[a[i],a[j],q,p]
                qxy=np.array(panel)-a[i]
                along=qxy[1]/np.linalg.norm(qxy[1])
                run=qxy@along
                rise=np.linalg.norm(qxy-np.outer(run,along),axis=1)
                x0,x1,y0,scale=(237,521,363.9,56) if k not in (1,3,6,8) else (13,211,795.4,-39)
                if k==8:x0,x1,y0,scale=12,212,427,-41
                dx=min(abs(scale), (x1-x0)/np.ptp(run))
                offset=(x1-x0-dx*np.ptp(run))*(.5+.431*sin(72*k+i))
                U=x0+offset+(run-run.min())*dx
                if (k+i)%2:U=x0+x1-U
                m.poly(panel,uv=list(zip(U,y0+rise*scale)))
        a=b
    # Rolled crown and hollow, continuous diagonal folds.
    c=[(-1.18,-.72,.807),(.92,-.91,.825),(1.36,-.35,.797),(1.19,.59,.80),(.46,.86,.789),(-.86,.81,.825),(-1.39,.27,.812)]
    def top(p):
        m.poly(p,uv=[(113+x*39,552-y*55) for x,y,z in p])
    for i,j in sides(list(range(7))):
        top([b[i],b[j],c[j],c[i]])
    o=(-.13,-.05,.749)
    for p,q in sides(c):top([p,q,o])

def cord_section(z=0):
    # Valley, leading shoulder and trailing shoulder of each of three plies.
    return [(r*cos(radians(40*i+10)),r*sin(radians(40*i+10)),z)
            for i in range(9) for r in [(1.89,2.38,2.36)[i%3]]]

def rope(m,far):
    a=cord_section()
    if far:
        b=cord_section(10)
        for i,j in sides(list(range(9))):
            u=879+(i%3)*12
            v=484+(i%3)*10.90+(i//3-1)*49
            # Rotated unwrapping holds the pitch of the near helix.
            m.poly([a[i],a[j],b[j],b[i]],uv=[(u,v),(u+12,v+10.9),(u+82,v-69.6),(u+70,v-80.5)])
        return
    def sample_uv(j,k,strand):
        t=j
        # One continuous diagonal ribbon from the rope engraving.
        q=t*16.3
        x=[868,871,868][strand]+[28,27,28][strand]*k+14*t
        return (x,[427,379,477][strand]-(x-942)*.45+q)
    for k in range(3):
        t=radians(40*(k+1))
        b=[(x*cos(t)-y*sin(t),x*sin(t)+y*cos(t),(k+1)*10/3) for x,y,z in cord_section()]
        if k==2:b=turn(cord_section(10),3)
        for i,j in sides(list(range(9))):
            def uv(o,l):
                return sample_uv(o,l,i//3)
            m.poly([a[i],a[j],b[j],b[i]],uv=[uv(i%3,k),uv(i%3+1,k),uv(i%3+1,k+1),uv(i%3,k+1)])
        a=b

def join_rings(m,a,b,palette,phase=0):
    # Zipper two annuli with coincident angular origins.
    i=j=0
    while i<len(a) or j<len(b):
        p=[a[i%len(a)],b[j%len(b)]]
        index=i
        if (i+1)*len(b)<=(j+1)*len(a):
            i+=1;p.append(a[i%len(a)])
        else:
            j+=1;p.append(b[j%len(b)])
        m.poly(p,palette[(index+phase)%len(palette)])

def knot(m,far):
    if far:
        a=ring(0,0,0,3.125,3.125,8,radians(10))
        b=ring(0,0,3.82,3.39,3.39,8,radians(10))
        m.poly(a,coal)
        for i,j in sides(list(range(8))):
            v=391+(i%3)*73
            m.poly([a[i],a[j],b[j],b[i]],uv=[(1001,v),(1001,v+73),(888,v+73),(888,v)])
        join_rings(m,b,cord_section(5),[light,ash,slate,oak])
        return
    # Compressed, asymmetric turns. The dark stake shows below the first wrap.
    # The facing section changes height and angle under the tucked end.
    N=12
    form=[
        (.0,1.41),(.565,1.34),(.49,2.74),(.884,3.235),(1.55,3.37),
        (2.041,3.122),(2.166,2.698),(2.37,3.18),(2.931,3.354),
        (3.53,3.203),(3.994,2.67),(4.047,1.919),(4.49,2.022)]
    # 13 rings + 9 throat points, 319 triangles
    for j,(z,r) in enumerate(form):
        b=[]
        for i in range(N):
            t=radians(30*i)
            front=cos(t+pi/2)
            lock=max(0.,front)**14
            u=t+.046*sin(2*t+j*.35)+(.065 if j in (3,4,5) else 0)
            # Diagonal cinch across both courses.
            zz=z
            if 2<=j<=11:
                zz+=.205*sin(t*2-.82)+.084*sin(t+2.3)+lock*(.038 if j<5 else .147)
            if j==1:zz+=.085*sin(t)
            R=r+(.045*sin(3*t+.4*j)+.04*cos(t*5))*(1 if j>1 else .72)
            if 3<=j<=10 and i in [8,9]:
                R={3:3.08,4:3.364,5:3.33,6:3.372,7:3.38,8:3.37,9:3.238,10:2.89}[j]
                zz={3:.89,4:1.38,5:1.80,6:2.248,7:2.648,8:3.07,9:3.51,10:3.95}[j]+.13*(i-8)
                u=t+(.075*(j-6) if i==8 else .058*(j-5))
            b.append((max(-3.4,min(3.4,R*cos(u))),max(-3.4,min(3.4,R*sin(u))),zz))
        if j==0:m.poly(b,coal)
        elif j==1:m.strip(a,b,[coal,ebony,coal,oak2])
        elif j==2:m.strip(a,b,ebony,rot=True)
        else:
            for i,k in sides(list(range(N))):
                f=[a[i],a[k],b[k],b[i]]
                if i==8 and j<=10:
                    # A continuous pale tongue pulled across the lower coil.
                    u=[878,895,910,922,934,946,958,972,988]
                    p,q=u[j-3:j-1]
                    m.poly(f,uv=[(886,394+p-878),(930,394+p-878),(930,394+q-878),(886,394+q-878)])
                elif i in (7,9) and j in (5,6,7,8):
                    m.poly(f,[oak,ebony,ebony,ash][j-5],rot=True)
                elif j==12:
                    m.poly(f,[(880,418,945,463),(914,537,974,582),(884,517,958,568)][i%3])
                else:
                    # Running along the rope's axis. Wrap at the recurring ink
                    # lines in the painting instead of restarting each face.
                    U=[996,978,954,932,915,996,972,951,933,909]
                    x,y=U[j-3:j-1]
                    if j==7:x,y=1001,987
                    if j==8:x=987
                    v=404+49*((i+(2 if j>6 else 0))%4)
                    m.poly(f,uv=[(x,v),(x,v+49),(y,v+49),(y,v)])
        a=b
    join_rings(m,a,cord_section(5),[(878,432,935,482),(905,442,952,494),(923,490,987,533)])

def line(m,far):
    if far:course=[(-2,0,.065,.12),(-.84,.103,.065,.12),(.374,-.105,.092,.143),(2,0,.065,.12)]
    else:course=[(-2,0,.065,.12),(-1.39,.055,.064,.123),(-.84,.105,.064,.121),
          (-.198,.002,.064,.116),(.087,-.053,.065,.104),(.178,-.075,.139,.179),
          (.338,-.057,.152,.207),(.457,-.097,.111,.158),(.53,-.094,.065,.118),
          (1.213,-.044,.063,.124),(2,0,.065,.12)]
    for i,(x,y,d,z) in enumerate(course):
        b=[(x,y-d,0),(x,y,z),(x,y+d,0)]
        if i and not far and i in (5,6,7,8):
            b[1]=(x-.035,y-.048,z)
        if i:
            for j in range(2):
                f=[a[j],a[j+1],b[j+1],b[j]]
                w=dist(a[j],b[j])
                m.poly(f,(879,382,996,659),coord=[(0,.125),(0,0),(w,0),(w,.125)],rot=True,v=.21+(i*11%7)*.09,h=.25+j*.44)
        a=b

def table(m,far):
    z=.70
    top=box(-1.50,1.5,-1.8,1.8,z)
    # Broad board of worn chestnut.
    m.poly(top,trio,axis=(0,1))
    if far:
        # Two diagonally opposed supports give a pair in both principal views.
        A,B,C,D=top
        q=[(-1.5,-1.8,.56),(1.5,1.8,.56)]
        E,F,G,H=[(-1.50,-1.403,.55),(-1.101,-1.80,.55),(1.5,1.403,.55),(1.101,1.80,.55)]
        L,R=(-1.432,-1.727,0),(1.432,1.727,0)
        for a,b,c,d,e in [(A,q[0],E,F,L),(C,q[1],G,H,R)]:
            m.poly([a,b,c],oak);m.poly([a,d,b],ash)
            m.poly([e,c,b],leg);m.poly([e,d,b],newel);m.poly([e,d,c],coal)
        for a,b,c,d,e in [(A,B,F,G,C),(C,D,H,E,A)]:
            m.poly([a,b,c],oak);m.poly([b,d,e],ash)
            m.poly([c,b,d],coal)
        m.poly([E,F,G,H],ebony)
        return
    under=box(-1.5,1.5,-1.8,1.8,.56)
    corners=[]
    for i,p in enumerate(under):
        a=mix(p,under[i-1],.303/dist(p,under[i-1]))
        b=mix(p,under[(i+1)%4],.294/dist(p,under[(i+1)%4]))
        corners.append((a,p,b))
        root=[a,p,b]
        foot=[mix((x,y,0),((1.322 if x>0 else -1.322),(1.624 if y>0 else -1.624),0),.31) for x,y,z0 in root]
        m.strip(foot,root,[newel,leg,ebony])
        m.poly(foot,coal)
    fifth=[(1.50,-.158,.56),(1.5,.16,.56),(1.262,.029,.56)]
    foot=[(1.468,-.106,0),(1.446,.132,0),(1.247,.077,0)]
    m.strip(foot,fifth,[ash,oak,oak2]);m.poly(foot,ebony)
    base=[]
    for i,j in sides(list(range(4))):
        c=corners[i]
        a,b=top[i],top[j]
        q=[c[1],c[2]]+(fifth[:2] if i==1 else [])+[corners[j][0],corners[j][1]]
        base.extend([c[0],c[2]])
        if i==1:base+=[fifth[0],fifth[2],fifth[1]]
        side=q+[b,a]
        m.poly(side,oak2,coord=[(dist(a,(x,y,.70)),.70-h) for x,y,h in side],rot=True)
    m.poly(base,coal,axis=(0,1))
    # Six shallow pieces of cream earthenware with rolled edges.
    for side in (-1,1):
        for k,Y in enumerate([-1.117,.024,1.153]):
            X=side*(.991+.027*cos(4*k+side))
            Y+=.029*sin(side*4+k)
            d=.248+.007*sin(k+side)
            p=ring(X,Y,.745,d,d,6,radians(16+side*5+k*18))
            m.poly(p,uv=[(190+26*(x-X)/d,972-21*(y-Y)/d) for x,y,z in p])
            for a,b in sides(p):m.poly([a,b,(X,Y,.70)],oak2)
    # Pinched lip, narrow mouth and a full belly.
    x,y=-.144,.182
    a=ring(x,y,.757,.089,.085,5,-2.17)
    b=ring(x,y,.795,.048,.047,4,-2.22)
    c=[(x-.052,y-.051,.828),(x+.047,y-.051,.828),(x+.093,y+.04,.839),(x-.049,y+.05,.825)]
    for i,j in sides(a):m.poly([i,j,(x,y,.70)],slate)
    join_rings(m,a,b,[lime,lime,lime,slate,lime])
    m.strip(b,c,lime)
    for i,j in sides(c):m.poly([i,j,(x,y,.787)],coal)

def mat(m,far):
    a=[(-.579,-.5,0),(.592,-.47,0),(.6,.484,0),(-.6,.5,0)]
    b=[(x*.995,y*.989,.045) for x,y,z in a]
    def top(p):
        m.poly(p,uv=[(113+x*172,741-y*105) for x,y,z in p])
    if far:top(b);return
    m.strip(a,b,[(236,838,375,913),oak2,ebony,oak])
    # Two frayed heel tears. Their openings reach all the way to the ground.
    A,B,C,D=b
    k,l,n=(-.275,-.199,.045),(-.134,-.135,.045),(-.215,.123,.045)
    p,q,r=(.144,-.128,.045),(.314,-.163,.045),(.231,.172,.045)
    for f in [[A,B,q,p,l,k],[A,k,n,D],[n,l,p,r],[q,B,C,r],[D,n,r,C]]:
        top(f)

def deck(m,far):
    base=box(-1,1,-1,1,-.2)
    m.poly(base,trio)
    if far:
        m.poly(box(-1,1,-1,1,0),trio)
        return
    # Mitred tiles leave a completely flush outer rim on all four sides.
    a=box(-1,1,-1,1,0)
    b=box(-.972,.972,-.972,.972,-.018)
    # Hard boundary on the top. The slight differences in height all occur
    # inside the inlay, independent of orientation of the next panel.
    c=[(-.972,-.972,-.018),(-.388,-.972,-.018),(.042,-.972,-.018),(.498,-.972,-.018),(.972,-.972,-.018)]
    d=[(x,.972,z) for x,y,z in c]
    m.poly([a[0],a[1]]+c[::-1],ebony)
    m.poly([a[2],a[3]]+d,coal)
    m.poly([a[0],c[0],d[0],a[3]],oak2)
    m.poly([a[1],a[2],d[-1],c[-1]],oak2)
    for i,r in enumerate([trio,panel,rev(panel),ash]):
        x,X=c[i][0],c[i+1][0];z=[-.004,.009,-.001,.012][i]
        rim=box(x+.016,X-.016,-.943,.943,z)
        m.strip([c[i],c[i+1],d[i+1],d[i]],rim,[oak,coal,ash,ebony])
        m.poly(rim,r,axis=(0,1))

def mirror(m,far):
    # Triangle-section moulding swept round an open arch, with a lower stretcher.
    def section(x,z,ix,iz,d=.055):
        return [(x,-d,z),(ix,0,iz),(x,d,z)]
    if far:
        c=[section(-.35,.067,-.243,.272,.078),section(-.349,1.718,-.243,1.598,.05),
            section(.349,1.718,.243,1.598,.05),section(.35,.067,.243,.272,.078)]
        for i,j in sides(list(range(4))):
            m.strip(c[i],c[j],[leg,newel,coal] if i%2==0 else [oak2,oak,ebony])
        return
    c=[section(-.35,.134,-.243,.272,.073)]
    for k in range(7):
        t=k*pi/6
        c.append(section(-.35*cos(t),1.425+.325*sin(t),-.244*cos(t),1.405+.24*sin(t)))
    c.append(section(.35,.134,.243,.272,.073))
    for i in range(8):
        m.strip(c[i],c[i+1],[leg if i==0 else flip(leg),newel,coal] if i in (0,7) else [mould,oak2,coal])
    e=[]
    for k in range(2):
        d=2*k-1
        a,b,h=c[-1 if k else 0]
        pivot=(.196*d,0,.134)
        e.append(pivot)
        foot=[(.296*d,-.25,0),(.296*d,.25,0),(.176*d,.022,0)]
        m.strip(foot,[a,h,pivot],[leg,ebony,oak2])
        m.poly(foot,ebony)
    left,right=c[0],c[-1]
    m.poly([left[0],right[0],right[1],left[1]],lip)
    m.poly([left[2],right[2],right[1],left[1]],edge)
    m.poly([left[0],right[0],e[1],right[2],left[2],e[0]],coal)

def marks(m,far):
    if far:
        a=[(-1,.104,0),(-.756,-.077,0)]
        b=[(-1,-.12,2.65),(-.78,-.12,2.41),(-1,.12,2.65)]
        c=[(1,-.12,2.65),(.78,-.12,2.41),(1,.12,2.65)]
        d=[(1,.104,0),(.756,-.077,0)]
        m.strip(b,c,[oak,coal,oak2])
        for j,r in [(a,b),(d,c)]:
            m.poly([j[0],r[0],r[1],j[1]],ash if j==a else oak,axis=(0,2))
            m.poly([j[0],j[1],r[2]],oak2)
            m.poly([j[0],r[2],r[0]],ebony);m.poly([j[1],r[2],r[1]],coal)
        return
    # Mitred opening. The growth records are pieces of the jamb face itself.
    contour=[(-1,0),(-.78,0),(-.78,2.41),(.78,2.41),(.78,0),(1,0),(1,2.65),(-1,2.65)]
    a=[(x,-.12,z) for x,z in contour];b=[(x,.12,z) for x,z in contour]
    m.strip(a,b,[ebony,oak,ebony,oak,ebony,oak2,oak2],loop=False,rot=True)
    m.poly([b[0],b[1],b[2],b[7]],oak2,axis=(0,2))
    m.poly([b[2],b[3],b[6],b[7]],lip,axis=(0,2))
    m.poly([b[3],b[4],b[5],b[6]],oak,axis=(0,2))
    m.poly([a[3],a[4],a[5],a[6]],mould,axis=(0,2))
    defs=[(.8,.138), (1.29,.191),(1.698,.166),(2.034,.188),(2.291,.157),(2.481,.231),(2.598,.294)]
    lows=[];highs=[];points=[]
    for i,(z,w) in enumerate(defs):
        u=(-1,-.12,z-.021);v=(-1,-.12,z+.021)
        p=(-1+w,-.12,z+.011*sin(i*7))
        lows.append(u);highs.append(v);points.append(p)
        m.poly([u,v,p],ink)
    m.poly([a[0],b[0],b[7],a[7]]+[v for p in zip(highs[::-1],lows[::-1]) for v in p],coal,axis=(1,2))
    def wood(patch,r):
        m.poly(patch,uv=[(r[0]+(x+1)/.22*(r[2]-r[0]),r[3]-z/2.65*(r[3]-r[1])) for x,y,z in patch])
    q=[a[0],a[1],a[2],lows[5]]
    for k in reversed(range(5)):q.extend([highs[k],points[k],lows[k]])
    wood(q,(931,690,958,1012))
    q=[a[2],a[3],a[6],a[7]]
    for k in (6,5):q.extend([highs[k],points[k],lows[k]])
    m.poly(q,(932,723,1012,994),axis=(0,2),rot=True)

def plot(m,far):
    # A hand-tied perimeter with a gap on the approach.
    xy=[(-.61,-2.924),(-2.917,-2.913),(-2.895,-.021),(-2.921,2.925),(-1.011,2.91),
        (.981,2.914),(2.923,2.917),(2.919,.069),(2.925,-2.93),(.61,-2.918)]
    prev=None
    if far:
        # A continuous triangular cord. Chisel the two ends to ridges down to the ground.
        for i in [0,1,3,6,8,9]:
            x,y=xy[i]
            if i in (0,9):
                # One chiseled end post and a narrow return.
                b=[(x,y,.698),(x,y+.041,.619),(x,y-.021,.618)]
            else:
                b=[(x,y,.698),(x*.985,y*.985,.624),(x*1.005,y*1.005,.628)]
            if i==9:
                tip=(x,y,.656)
                for u,v in sides(prev):m.poly([u,v,tip],ash)
                return
            if prev:m.strip(prev,b,[(879,399,993,604),(879,391,988,655),(878,405,992,650)])
            else:
                for u,v in sides(b):m.poly([u,v,(x+.055,y+.003,0)],leg)
            prev=b
        return
    for i,(x,y) in enumerate(xy):
        dx=.043*sin(6.9*i);dy=.045*cos(4*i)
        z=.7-(i%4)*.009
        # One side of each post's point is continuous with the string.
        a=np.array(xy[i-1] if i else (-.61,-4.2))-[x,y]
        b=np.array(xy[i+1] if i<9 else (.61,-4.2))-[x,y]
        a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
        normal=(a+b)
        if np.linalg.norm(normal)<.5:normal=np.array([-a[1],a[0]])
        normal/=np.linalg.norm(normal)
        def pt(v,h):return (x+v[0],y+v[1],h)
        h=z-.068
        mid=pt(.066*normal,h)
        l=pt(.056*a-.028*normal,h)
        r=pt(.056*b-.028*normal,h)
        top=pt(.004*normal,z)
        u=(x+dx-.039*normal[0],y+dy-.039*normal[1],0)
        v=(x+dx+.055*normal[0],y+dy+.055*normal[1],0)
        m.poly([l,mid,v],newel,axis=(0,2) if abs(l[0]-mid[0])>.055 else (1,2))
        m.poly([mid,r,v],leg,axis=(0,2) if abs(r[0]-mid[0])>.055 else (1,2))
        m.poly([l,v,u],oak2);m.poly([u,v,r],oak)
        m.poly([l,u,r],ebony);m.poly([r,top,l],oak2)
        if not i:m.poly([l,mid,top],ash)
        else:
            m.strip(prev,[l,mid,top],[(879,399,993,604),(879,391,988,655),(878,405,992,650)])
        prev=[r,mid,top]
        if i==9:m.poly(prev,ash)
    # A pointed blade, shoulders and a narrow worn shaft.
    toe=(.61,.26,0)
    L=(.444,.268,.24);R=(.785,.316,.24)
    a=ring(.614,.297,.335,.045,.048,3,-pi/2)
    b=ring(.66,.246,1.1,.05,.05,3,-pi/2)
    m.strip(a,b,[oak2,newel,ash]);m.poly(b,ash)
    m.poly([toe,L,a[0]],ash);m.poly([toe,R,a[0]],slate)
    m.poly([L,R,toe],ebony)
    m.poly([L,a[0],a[2]],oak2);m.poly([R,a[0],a[1]],oak2)
    m.poly([R,L,a[2],a[1]],coal)

def crate_open(m,far):
    # U-shaped carcass. The fallen front leaf shares its hinge line with the floor.
    if far:
        outer=box(-1.7,1.69,-1.4,1.4,1.5)
        floor=box(-1.7,1.48,-1.219,1.219,.073)
        sole=box(-1.7,1.69,-1.4,1.4,0)
        e=(-3.10,-1.38,.036);f=(-3.10,1.38,.036)
        m.strip(sole,outer,trio,loop=False,rot=True)
        m.strip(floor,outer,[trio,oak2,trio],loop=False,rot=True)
        m.poly(floor,oak);m.poly(sole,ebony)
        m.poly([sole[0],sole[3],f,e],ebony)
        m.poly([floor[0],floor[3],f,e],trio)
        for i,p in [(0,e),(3,f)]:
            m.poly([sole[i],p,floor[i]],coal)
            m.poly([sole[i],floor[i],outer[i]],oak2)
        return
    X=1.61
    sole=box(-1.7,X,-1.4,1.4,0)
    floor=box(-1.7,1.443,-1.222,1.222,.05)
    outer=box(-1.7,X,-1.4,1.4,1.5)
    inner=box(-1.7,1.443,-1.222,1.222,1.5)
    lip0=(-1.7,-1.4,.05);lip1=(-1.7,1.4,.05)
    m.strip(floor,inner,[trio,oak2,rev(trio)],loop=False,rot=True)
    # Straps from the dark, riveted edge of the travelling chest painting.
    bottom=[];up=[]
    for i in range(3):
        a,b=sole[i],sole[i+1];c,d=outer[i],outer[i+1]
        U=[0,.078,.923,1]
        l=[mix(a,b,x) for x in U];h=[mix(c,d,x) for x in U]
        bottom.extend(l[:-1]);up.extend(h[:-1])
        for j in range(3):
            pts=[l[j],l[j+1],h[j+1],h[j]]
            if i==0 and j==0:pts.append(lip0)
            if i==2 and j==2:pts.insert(2,lip1)
            coords=[(dist(a,(x,y,0)),1.5-z) for x,y,z in pts]
            if j==1:m.poly(pts,trio,coord=coords,rot=True)
            else:
                x0=coords[0][0]
                uv=[(450-87*z+2.48*(x-x0),311-16*z-85*(x-x0)) for x,z in coords]
                m.poly(pts,uv=uv)
    # Insert strap boundaries on the exposed top lips as well.
    # Reconstruct the three top quads with every point of the perimeter.
    for i in range(3):
        m.poly(up[i*3:i*3+3]+[outer[i+1],inner[i+1],inner[i]],lip if i!=1 else edge)
    m.poly(bottom+[sole[3]],ebony)
    for i,p in [(0,lip0),(3,lip1)]:
        m.poly([p,floor[i],inner[i],outer[i]],oak2,axis=(1,2))
    # Fallen planks, shoe-worn inside face.
    q=[sole[0],(-3.1,-1.396,0),(-3.072,1.367,0),sole[3]]
    w=[(x,y,.05) for x,y,z in q]
    m.poly(q,coal)
    m.strip(q,w,ebony,loop=False)
    m.poly(w+[floor[3],floor[0]],trio,axis=(0,1))
    # Slipped lid, leaning against the rear.
    p=box(1.718,1.789,-1.36,1.343,0);q=box(1.633,1.704,-1.299,1.382,1.462)
    m.strip(p,q,[ebony,trio,oak,trio],rot=True);m.poly(p,coal);m.poly(q,oak,rot=True)
    # Folded felt, hem turned back over a deep crease.
    p=[(-.679,-.722,.05),(.85,-.801,.05),(1.038,.51,.05),(-.619,.655,.05)]
    q=[(-.767,-.748,.219),(.97,-.872,.244),(1.119,.543,.211),(-.66,.714,.237)]
    U=[(-.698,-.71,.346),(.913,-.784,.373),(1.064,.49,.354),(-.633,.662,.35)]
    m.strip(floor,p,oak2);m.strip(p,q,felt,v=1)
    m.strip(q,U,tick,v=.84);m.poly(U,(235,367,524,443),axis=(0,1))
