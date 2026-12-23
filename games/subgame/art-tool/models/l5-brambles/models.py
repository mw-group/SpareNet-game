from atelier import *
import atelier as at

# The lip of the corolla has the rhythm of six large petals. The crease follows
# the spiral in the painted centre. Connections are lofted into the host surface.
def bloom(m,base,o,normal,r,n=12,big=False,phase=0,deep=1):
    N=unit(V(normal,float));U=ortho(N,X);W=np.cross(N,U)
    o=V(o)
    def floret(num,rho,z,twist,rwave=0,wave=0):
        t=tau*np.arange(num)/num+phase+twist
        rr=r*rho*(1+rwave*np.sin(t*6+.7)+.027*np.cos(t*3))
        h=r*deep*(z+wave*np.cos(t*5+.2)+.023*np.cos(3*t+1.5))
        row=m.ring(o+col(rr)*polar(U,W,t)+col(h)*N)
        return row,.5+.492*rho*np.c_[np.cos(t),np.sin(t)]
    def join(a,b):
        ia,ua=a;ib,ub=b
        i=j=0;A=len(ia);B=len(ib)
        while i<A or j<B:
            p=(i+1)*B;q=(j+1)*A;f=[ia[i%A]];t=[ua[i%A]];k=j%B
            if p<=q:
                i+=1;f.append(ia[i%A]);t.append(ua[i%A])
            if q<=p:
                j+=1;f.append(ib[j%B]);t.append(ub[j%B])
            f.append(ib[k]);t.append(ub[k])
            m.face(f,'heart',t)
    if not big:
        verts=V([m.v[i] for i in base]);rays=verts-verts.mean(0)
        pivot=np.argmax(dot(rays,U*cos(phase)+W*sin(phase)))
        base=np.roll(base,-pivot).tolist()
    if big:
        lower=floret(12,.776,-.316,-.04,.031,.04)
        bridge(m,base,lower[0],'cup',0,.396)
        base=lower[0]
    outer=floret(n,1,0,0,.05 if not big else .024,.081 if not big else .048)
    bridge(m,base,outer[0],'cup',.396 if big else .03,1)
    top=floret(12 if big else n,.756,.26,.11,.044,.057)
    join(outer,top)
    if big:
        curl=floret(6,.39,.34,.29,.04,.049)
        join(top,curl);top=curl
    center=m.point(o+.012*r*N)
    ids,t=top
    for j,k in enumerate(ids):m.face([ids[j-1],k,center],'heart',[t[j-1],t[j],[.5,.5]])
def bud_on(m,k,center,N,r,n=10,phase=0):
    a,t=m.faces.pop(k);q=V([m.v[j] for j in a]);U=ortho(N,X);W=np.cross(N,U)
    d=q-q.mean(0)
    pivot=np.argmax(dot(d,U*cos(phase)+W*sin(phase)))
    a=np.roll(a,-pivot).tolist()
    bloom(m,a,center,N,r,n,phase=phase)
def blade(m,root,direction,w,lift,roll=0,simple=False):
    D=V(direction);T=unit(D);root=V(root)
    U=unit(np.cross(Z,T));U=polar(U,np.cross(T,U),roll);H=np.cross(T,U)
    def mid(t):
        return root+t*D+Z*(lift*(4*t*(1-t)))
    outline=[m.point(root)];uvs=[[.5,.016]]
    for side in [1,-1]:
        for t in ([.29,.649] if simple else [.24,.48,.753])[::side]:
            a=t*3.14
            level=(.79+.19*sin(a))*(sin(a)**.66)
            outline.append(m.point(mid(t)+side*w*level*U-H*.005-.008*T*side))
            uvs.append([.5+side*.44*level,t])
        if side==1:
            outline.append(m.point(mid(1)));uvs.append([.5,.982])
    for side in [1,-1]:
        center=m.point(mid(.51)+H*(.027 if side==1 else -.021))
        for i,id in enumerate(outline):
            m.face([outline[i-1],id,center],'leaf',[uvs[i-1],uvs[i],[.5,.49]],side>0)
def leaf_on(sh,i,j,d,w,bend,roll=0,simple=False,t=.5):
    f,_=sh.m.faces[sh.faces[i][j]]
    q=V(sh.m.v)[f]
    p=mix(q[0],q[3],t)+.000016*unit(mix(q[0]-sh.p[i],q[3]-sh.p[i+1],t))
    blade(sh.m,p,d,w,bend,roll,simple)
def rose():
    m=Mesh('rose')
    sh=Shoot(m,'stem',[(.004,0,-.053,.032),(-.021,.009,.098,.029),(-.018,.006,.19,.026),
        (.038,-.004,.283,.024),(.032,-.006,.36,.025),(.018,-.006,.435,.036)],6,ref=X,spin=-.42,normal=[Z,Z,Z,Z,Z,[0,-.28,1]])
    leaf_on(sh,1,4,[-.175,-.116,.108],.084,.038,-.63)
    leaf_on(sh,2,1,[.175,.041,.069],.076,.044,.595)
    leaf_on(sh,3,2,[-.159,.186,.028],.077,.028,.13)
    bloom(m,sh.rows[-1],[0,-.026,.542],[.026,-.315,1],.238,18,True,phase=-.21,deep=1.04)
    m.fit([[-.215,-.268,-.052],[.215,.228,.655]])
    return m
def sapling():
    m=Mesh('sapling')
    sh=Shoot(m,'stem',[(0,0,-.104,.043),(.042,-.015,.414,.038),(-.053,.018,.747,.027)],6,spin=-.2,normal=[Z,Z,Z],vspan=(0,.88))
    frond=sh.rows[-1]
    tip=m.point([-.146,.116,.974]);spine=m.point([-.03,.018,.875])
    for j in range(6):
        if j==1:
            m.face([frond[0],frond[1],spine],'leaf',[[.39,.01],[.61,.01],[.70,.48]])
            m.face([frond[1],tip,spine],'leaf',[[.465,.01],[.5,.978],[.803,.48]])
            m.face([spine,tip,frond[0]],'leaf',[[.80,.41],[.5,.979],[.473,.051]])
        else:
            m.face([frond[j-1],frond[j],tip],'leaf',[[.299,.071],[.7,.072],[.5,.982]])
    leaf_on(sh,0,0,[.092,-.273,.153],.099,.056,.23,True,.67)
    leaf_on(sh,1,2,[.141,.25,.133],.105,.055,-.35,True,.19)
    leaf_on(sh,1,5,[-.257,-.072,.142],.126,.042,-.68,True,.48)
    leaf_on(sh,1,1,[.267,-.16,.147],.113,.07,.648,True,.923)
    m.fit([[-.303,-.304,-.104],[.242,.300,.974]])
    return m
def grass():
    m=Mesh('grass')
    for i,(x,y,z,w,fall) in enumerate([(-.211,.064,.368,.074,.092),(.24,-.113,.417,.064,.10),(-.092,.237,.33,.071,.113),(.113,.057,.568,.074,.045),(.057,-.247,.217,.064,.126),(-.26,-.154,.23,.066,.108),(-.046,-.076,.521,.067,.042),(.083,.209,.302,.066,.084)]):
        a=atan2(y,x);D=V([cos(a),sin(a),0]);u=.04+.29*(i%3);du=.238
        for j,t in enumerate([0,.46,.77,1]):
            o=D*(.081+(.027*(i%2)))+Z*(-.059)
            side=np.cross(D,Z)
            mid=mix(o,V([x,y,z]),t)+4*t*(1-t)*(Z*fall-.022*D+.021*side)
            W=polar(side,D,.43*sin(2*i)+t*.79)*w*[.45,.62,.41,0][j]
            if j==3:
                m.face([*last,m.point(mid)],'straw',[(u,t0),(u+du,t0),(u+.45*du,1)])
            else:
                row=m.ring([mid-W,mid+W])
                if j:m.face([*last,*row[::-1]],'straw',[(u,t0),(u+du,t0),(u+du,t),(u,t)])
                t0=t;last=row
    m.fit([[-.256,-.258,-.059],[.262,.231,.569]])
    return m

hookpath=[(0,-2,-1,.62),(1.48,-1.06,-.05,.60),(1.555,.535,.89,.54),(.43,1.40,1.85,.485),(-.80,1.05,2.79,.44),(-1.115,-.045,3.76,.39),(-.54,-.794,4.69,.35),(.29,-.744,5.63,.307),(.603,-.15,6.57,.29),(.34,.354,7.56,.256),(-.217,.32,8.22,.207),(-.759,.035,8.364,.154),(-1.064,-.24,8.056,.119)]
def hook():
    m=Mesh('root-b')
    p=hermite(hookpath,[0,.68,1.29,1.91,2.51,3.15,3.86,4.58,5.3,6.05,6.85,7.68,8.55,9.38,10.13,10.87,11.47,12.0])
    sh=Shoot(m,'spiral',p,6,ref=Z,spin=.21,ushift=.68,vspan=(0,.965),flute=.055)
    sh.end([-.968,-.422,7.677],'spiral')
    for i,D,s,l in [(2,X,.51,1),(4,-F,.51,1),(7,-X,.64,1),(9,F,.54,1),(12,X,.466,1)]:
        j=best(sh,i,D)
        sh.thorn(i,j,s,l,width=.79)
    m.fit([[-1.505,-2.525,-1.53],[2.05,1.877,8.527]])
    # Recenter the foot of the coil under the old collision volume
    for a in m.v:
        x,y,z=a
        a[0]+=np.interp(z,[-.3,.67,1.251,1.89,2.55,3.1,3.7,4.7,5.3],[0,.115,.104,0,-.082,-.084,-.064,-.031,0])*(1-smooth((abs(x)-1.48)/.51))
        a[1]+=np.interp(z,[-.1,.87,1.76,2.56,3.2,3.78,4.68,5.73,6.42,7.3],[0,.069,.109,.141,.176,.097,.075,.102,.042,0])*(1-smooth((abs(y)-1.337)/.535))
    def brush(x,y):
        return lightwood(sh,x,np.minimum(1,y/.965),1.16,2.45,.1)
    return m,brush
def best(sh,i,d):
    a=(np.arange(len(sh.rows[i]))+.5)*tau/len(sh.rows[i])
    return np.argmax(dot(polar(sh.u[i]+sh.u[i+1],sh.w[i]+sh.w[i+1],a),d))

archpath=[(-4.92,-.015,-1.17,1.08),(-4.70,-.295,2.395,.914),(-3.594,-.102,5.194,.892),(-.799,.29,6.985,.84),(2.39,0,6.292,.817),(4.397,-.39,3.61,.796),(4.996,-.194,.61,.78),(5.16,.002,-1.17,.855)]
archts=V([0,.36,.69,1,1.34,1.68,2,2.38,2.74,3.08,3.45,3.82,4.21,4.62,5.04,5.54,6.08,7])
def arch():
    m=Mesh('root-a')
    # Keep the clear edges of the aperture close to the original chords
    p=hermite(archpath,archts)
    p[1:4,0]+=[-.1,-.11,0];p[1,3]=1.055
    p[5:8,0]+=[.074,.06,.10];p[7:12,2]-=[.068,.074,0,.078,.064]
    p[12:16,0]-=[.06,.079,0,.044]
    sh=Shoot(m,'gate',p,8,ref=F,spin=-.403,flute=.047)
    def winding(y):
        return tau*(-.34+1.87*y-.04*np.sin(y*14))+.405
    sy=np.linspace(0,1,22)
    q,u,w,r=sh.frame(sy)
    srad=.156+.045*(1-sy)+.012*np.sin(sy*18)
    d=polar(u,w,winding(sy))
    for i,j,s,b in [(1,0,1.01,1),(4,6,1.19,1),(7,2,1.052,-1),(7,6,.855,1),(13,6,1.06,-1),(15,7,.839,-1)]:
        sh.thorn(i,j,s,b,detail=(2 if i in [1,15] else 1 if j!=2 else 0),width=.827)
        if j==2:
            hook_neck=len(m.v)-5
    for i,j,o,d1,sz,n in [(9,0,[.011,-.907,7.365],[.03,-1,.489],.803,12),(8,0,[-1.448,-.972,6.951],[-.19,-1,.38],.517,9),(10,0,[1.31,-1.027,6.835],[.18,-1,.22],.528,9)]:
        bud_on(m,sh.faces[i][j],o,unit(V(d1)),sz,n,.143*(i%3))
    q+=col(r+.239)*d
    q[0,2]=q[-1,2]=-1.082
    host=[t for t,uv in m.tri()]
    runner=Shoot(m,'runner',np.c_[q,srad],6,ref=d[0],spin=.12,ushift=-1,flute=.045)
    # Fit the runner like a taut cord, touching at intervals on the helical path.
    # Include the spans between rings in the clearance test.
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bvh=BVHTree.FromPolygons(m.v,host,all_triangles=True)
    def clearance(p):
        a,b,i,r=bvh.find_nearest(Vector(p))
        return r if (Vector(p)-a).dot(b)>0 else -r
    for it in range(7):
        v=V(m.v)[runner.rows]
        adjust=np.ones(len(q))*-10.
        for i in range(len(q)-1):
            gap=min(clearance(p1) for f in np.linspace(0,1,9) for p1 in mix(v[i],v[i+1],f))
            adjust[i:i+2]=np.maximum(adjust[i:i+2],.027-gap)
        for j,row in enumerate(runner.rows):
            shift=adjust[j]*.87*d[j]
            for idx in row:m.v[idx]+=shift
            runner.p[j]+=shift
    print("gate bounds",V(m.v).min(0),V(m.v).max(0))
    m.fit([[-6.536,-1.737,-1.244],[5.933,1.662,7.821]],(1,2))
    def barkpaint(x,y):
        return lightwood(sh,x,y,1.02,1.82,-.048,winding)
    def wrap(x,y):
        return lightwood(runner,x,y,2.86,5.16,1.095)
    # Preserve the original free span through the height of the passage
    for idx,a in enumerate(m.v):
        x,y,z=a
        if x>2.52:
            a[0]+=np.interp(z,[-.55,0,.44,1.18,1.85,2.86,3.7,4.4,5],[-.04,-.055,.096,.35,.491,.408,-.06,-.055,0])*smooth((5.794-x)/1.055)
            if idx>=runner.rows[0][0]:
                a[0]-=.126*max(0.,1-abs(z-2.52)/.994)
            a[0]+=.062*max(0,1-abs(z-3.14)/.539)*smooth((5.765-x)/1.055)
        elif x< -1.7:
            a[0]+=np.interp(z,[.1,.7,1.39,2.23,3.06,3.53,3.91,4.31,4.98],[.038,.103,.133,.046,.13,-.052,-.391,-.608,0])*smooth((6+x)/1.45)
            a[0]+=.061*max(0,1-abs(z-3.135)/.415)*smooth((6+x)/1.45)
    for k in sh.rows[15]:
        pt=m.v[k]
        pt[0]-=.097*smooth((pt[0]-4.43)/.711)
    for i in [7,8]:
        for j in [2,3]:
            m.v[sh.rows[i][j]]+=V([-.26 if i==7 else -.46,0,-.092 if i==7 else -.265])
    m.v[hook_neck:hook_neck+5]=[V(q) for q in [(-2.225,.017,4.827),(-2.249,.382,4.819),(-1.955,.386,4.923),(-1.914,.046,4.944),(-1.747,.178,4.267)]]
    return m,barkpaint,wrap

def crown_form(m,base,center,radii,profile,phase,shift=0):
    c=V(center);R=V(radii)
    # Asymmetric fan of plump, overlapping leaf clusters in a single skin
    def points(n,z,r,t):
        a=tau*np.arange(n)/n+phase
        scallop=np.cos(4*a+phase+z*.9)+.45*np.sin(3*a+phase-z)
        rr=r*(1+.123*scallop+.042*np.sin(7*a+z))
        dz=.118*np.sin(3*a-1+z)+.073*np.sin(5*a-.5)+.08*np.cos(a+.4)
        return c+R*np.c_[rr*np.cos(a)-.15*z,rr*np.sin(a),z+dz]+[shift*z,0,0]
    prev=base;y=0
    for n,z,r,h in profile:
        row=m.ring(points(n,z,r,h))
        bridge(m,prev,row,'cloud',y,h)
        prev=row;y=h
    cone(m,prev,m.point(c+R*[-.22,.07,1.03]),'cloud',y,1)
def split(sh,i,j,center,n,r,dir):
    m=sh.m;ids,_=m.faces.pop(sh.faces[i][j]);q=V([m.v[j] for j in ids]);o=q.mean(0)
    D=unit(V(dir,float));U=ortho(D,q[0]-o);W=np.cross(D,U)
    row=m.ring(center+r*polar(U,W,tau*np.arange(n)/n))
    bridge(m,ids,row,'stem',.1,.9)
    return row
def tree():
    m=Mesh('tree')
    sh=Shoot(m,'trunk',[(0,.015,-.43,.393),(.061,0,.438,.329),(.189,-.061,1.45,.263),(-.148,-.124,2.234,.212),(-.081,-.053,2.945,.18),(.062,.0,3.73,.127)],6,ref=F,spin=-.43,flute=.105,normal=[Z]*6)
    phase=atan2(sh.u[-1,1],sh.u[-1,0])
    crown_form(m,sh.rows[-1],[-.135,.182,4.513],[1.186,1.204,.861],[(9,-.767,.66,.22),(11,-.29,.97,.413),(10,.23,.932,.612),(7,.725,.696,.82)],phase)
    for i,j,c,r,o,d in [(2,4,[-1.034,.427,3.023],[.80,.74,.61],[-.862,.331,2.49],[-.34,.17,1]),(3,1,[1.378,-.642,3.643],[.714,.706,.514],[.854,-.349,3.215],[.68,-.31,1])]:
        base=split(sh,i,j,V(o),6,.112,d)
        a=V(m.v)[base[0]]-o
        crown_form(m,base,c,r,[(7,-.375,.984,.35),(7,.458,.957,.693)],atan2(a[1],a[0]))
    for i,j in [(1,1),(0,4)]:sh.thorn(i,j,.368,1,width=.77)
    m.fit([[-1.766,-1.35,-.431],[1.972,1.35,5.403]])
    return m
def treetrunk(x,y):
    c=trunk(x,y)*[.882,1.05,1.025]
    a=(x-2.28*y-.234+.043*np.sin(14*y+.6))%1
    d=((a+.5)%1-.5)
    w=.107+.015*np.sin(23*y)
    bark=c.copy()
    c=light(c,-.51*np.exp(-((d-.036)/(.158))**2))
    strand=tint(wood(y*2.28+.49*d+.05*np.sin(y*16),y*1.72+d*.095),1.73)
    strand=light(strand,-.08-.35*(d/w)**2-.245*d/w+.2*np.cos(tau*x-.41))
    return mix(mix(c,strand,col(smooth((w-np.abs(d))/.018))),bark,col(smooth((y-.605)/.15)))

def weave(u,v):
    h1=.421+.092*np.sin(u*7.9-.56)+.115*u
    h2=.792+.068*np.cos(u*9.8+.12)-.071*u
    w1=.135-.03*u;w2=.093+.02*u
    return [(v-h1)/w1,(v-h2)/w2]
def slab(x,y,sgn):
    a=x*4;r=a%1
    c=.027*np.sin(5*a+4*y)
    z=-1.20+y*(4.383+.174*np.cos((a+.45)*pi)-.27*np.cos(a*tau))
    z+=.066*np.sin(a*3.4+y*7.3)*y
    # The four leading shoots all flare out of the same sinuous curtain.
    p=-3.515+6.88*x-.192*np.cos(7.51*y+.01)+.115*np.sin(4.7*y+a*1.5)*np.sin(x*pi)
    p+=.149*np.sin(10*y-1)*np.sin(pi*x)**.41
    D=(.43+.253*np.sin(pi*r)**.68)*(.97+c)
    D*=1-smooth((y-.78)/.22)*(1-np.sin(pi*r)**.6)
    band=np.maximum(*[np.sqrt(sat(1-t*t)) for t in weave(x,y)])
    D+=band*.162;D*=min(1,a*2,(4-a)*2)
    if y==1 and (a%1)==0:D=0
    return [p,sgn*D,z]
def painted_wall(x,y,sgn):
    # Woven under/over pattern, softly curved occlusion masks and cylindrical light
    a=4*x
    r=a%1
    t=(.5-r)*pi
    b=wood(x*1.85+y*.45*sgn+.029*np.sin(y*10+2*x),y*1.0+.17*sgn)
    result=light(tint(b,.17*np.sin(3*a)),.172*np.sin(t)*sgn-.365*(1-np.cos(t))**2-.31*(1-smooth((y-.204)*3)))
    for i,d in enumerate(weave(x,y)):
        over=smooth(.5+(.5-i)*sgn*4*np.cos(a*pi-1.43))
        # The backs of the crossings disappear into dark clefts
        da=np.abs(d)
        dip=.44*np.exp(-((d+.24)/1.26)**2)
        shadow=smooth((.61-np.abs(r-.5))*3.)*(1-over)
        l=light(result,-dip*over-.094*shadow*sat(1.64-da))
        b=tint(wood(.26*d-.942*x+.037*np.sin(x*15.7),x*1.45+i*.5),.47+i*.22)
        skin=light(b,.29*np.sin(d*pi*.5)-.27*d*d-.39*(1-over))
        result=mix(l,skin,col(smooth((.975-da)/.056)*smooth(over*1.9)))
    return result
def wall():
    m=Mesh('root-c')
    yy=[0,.235,.408,.552,.705,.862,1]
    rows=[];faces=[]
    for i,y in enumerate(yy):
        q=[slab(x/16,y,-1) for x in range(17)]+[slab(x/16,y,1) for x in range(15,0,-1)]
        row=[]
        for j,p in enumerate(q):
            if i==6 and j>=17 and j%4==0:row.append(row[32-j])
            else:row.append(m.point(p))
        if i:
            seg=[]
            for j,a in enumerate(row):
                k=(j+1)%32;u=j/16;v=(j+1)/16
                if j>=16:u,v=2-u,2-v
                ids=[rows[-1][j],rows[-1][k],row[k],a]
                tx=[(x,t if t==0 or t==1 else mix(t,(m.v[b][2]+1.2)/4.38,.81)) for x,t,b in zip((u,v,v,u),(yy[i-1],yy[i-1],y,y),ids)]
                seg.append(m.face(ids,'wall' if j<16 else 'wallback',tx))
            faces.append(seg)
        rows.append(row)
    sh=Shoot.__new__(Shoot);sh.m=m;sh.rows=rows;sh.faces=faces;sh.uv=yy;sh.horns=[]
    for i,j,s,b in [(2,6,.591,1),(3,14,.627,1),(4,3,.598,1),(3,21,.602,-1),(4,30,.629,1)]:
        sh.thorn(i,j,s,b,(2 if j==14 else 1 if j<16 else 0),.75,.37*(1 if j%2==0 else -1))
    for i,(tx,ty,tz) in enumerate([(-2.03,-.03,3.84),(-.317,-.08,4.47),(.62,.09,4.01),(3.46,.035,4.692)]):
        base=row[i*4:i*4+5]+[row[32-j] for j in (i*4+3,i*4+2,i*4+1)]
        o=V([m.v[j] for j in base]).mean(0)
        a=tau*np.arange(6)/6+pi
        for j,(t,r,dx) in enumerate([(.23,.64,-.242),(.61,.411,-.281),(.875,.216,-.079)]):
            center=mix(o,V([tx,ty,tz]),t)+[dx*(-.68 if i==2 else 1),(-1)**i*.146*sin(t*pi),.104*sin(pi*t)]
            norm=unit(V([-.31+.94*t,.03,1]));U=ortho(norm,X);W=np.cross(norm,U)
            sec=m.ring(center+r*polar(U,W,a+.18*j))
            bridge(m,base,sec,'stem',j*.273,(j+1)*.273)
            base=sec
        cone(m,base,m.point([tx,ty,tz]),'stem',.819,1)
    m.fit([[-3.769,-.848,-1.202],[3.538,.788,4.693]])
    return m

def oldest():
    m=Mesh('oldest')
    # Three ancient leaders turn together, divide at uneven heights and curl away
    # from the core. The central blossom stands where the old clock once was.
    paths=[
        [(2.6,2.7,20,2.81),(1.3,4.11,25,2.5),(.9,5.42,29,2.28),(-.29,7.4,33.6,2.31),(-1.,7.47,37.4,2.14),(-1.32,6.7,40.8,1.74),(-.5,5.9,42.4,1.38)],
        [(-3.8,.56,20,2.74),(-3.05,-1.115,24.7,2.72),(-1.67,-2.89,29.1,2.86),(1.28,-4.086,32.68,2.45),(4.4,-3.36,35.37,2.16),(6.83,-.53,37.38,1.95),(8.42,1.64,38.72,1.3)],
        [(1.31,-3.56,20,2.68),(3.13,-1.99,24.2,2.47),(3.91,.57,27.9,2.23),(3,2.99,32,2.18),(.52,2.51,34.34,1.84),(-3.34,1.56,35.91,1.58),(-8.19,1.42,37.41,1.25)]]
    stalks=[]
    for i in range(3):
        path=[]
        for z in [-4.3,.5,4.49,8.0,11.03,14.4,17.37]:
            t=(z+3)/6
            a=t*.774-1.93+i*tau/3
            d=5.71-.55*t+.145*np.cos(2*t+i)
            path.append([d*cos(a),d*sin(a),z,4.41-.426*t+.12*sin(i+t)])
        path+=paths[i]
        path=V(path)
        path[:,3]*=.95
        sh=Shoot(m,['spiral','runner','spiral'][i],path,6,ref=F,spin=.6,flute=.116,ushift=.95)
        stalks.append(sh)
        for at_i,size,drift in [(2,4.3,.52),(4,3.82,-.25),(6,3.88,.33)]:
            if (i,at_i) in [(1,6),(2,6)]:continue
            normal=unit(sh.p[at_i]*[1,1,0])
            sh.thorn(at_i,best(sh,at_i,normal),size,1,detail=True,width=.87,turn=drift)
        end=path[-1,:3]
        direction=[[-.08,-.66,.811],[.36,-.44,.776],[-.46,-.48,.8]][i]
        bloom(m,sh.rows[-1],end+unit(V(direction))*2.191,direction,[5.536,4.83,4.893][i],12,phase=.11+2*i,deep=1.39)
    def fork(sh,i,points,n,extent,N):
        a=V(points)
        j=best(sh,i,unit(a[0,:3]-.5*(sh.p[i]+sh.p[i+1])))
        if sh is stalks[2]:j=best(sh,i,X)
        if sh.faces[i][j] not in m.faces:j=(j+1)%6
        ids,tex=m.faces.pop(sh.faces[i][j])
        q=V([m.v[k] for k in ids])
        o=q.mean(0)
        sub=Shoot(m,'stem',np.vstack([np.r_[o,a[0,3]],a]),6,ref=q[0]-o,base=ids,ushift=.46,flute=.12,vspan=(0,.91))
        if extent:
            bloom(m,sub.rows[-1],a[-1,:3]+unit(V(N))*2.12,N,extent,n,phase=.215,deep=1.3)
        else:sub.end(N)
        return sub
    l=fork(stalks[1],6,[(-7.8,.74,22.4,2.32),(-10.46,.33,26.1,2.12),(-10.49,-.55,28.87,1.55)],9,4.64,[-.29,-.76,.746])
    r=fork(stalks[2],7,[(7.56,-3.41,22.71,1.878),(9.71,-2.28,26.71,2.12),(10.27,-.61,30.39,1.54)],9,4.63,[.24,-.61,.81])
    l.thorn(1,best(l,1,-X),3.1,detail=True)
    r.thorn(1,best(r,1,X),3.06,detail=True)
    fork(stalks[0],8,[(-.987,9.68,27.21,1.841),(-2.49,11.34,28.11,1.69)],9,4.57,[.25,.84,.67])
    # A clock-sized rose looking out of the front of the tower
    for sh,i,s,d,center in [(stalks[1],9,5.17,[0,-1,.16],[-.39,-8.06,35.86])]:
        j=best(sh,i,F)
        base=split(sh,i,j,V([.34,-7.383,31.923]),6,1.43,d)
        bloom(m,base,center,d,s,12,phase=.18)
    print('oldest budget',m.count())
    m.fit([[-17.06,-9.647,-5.348],[16.94,14.672,47.26]])
    return m
