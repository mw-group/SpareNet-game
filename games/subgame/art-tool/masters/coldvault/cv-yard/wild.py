def sandstone(nm,outline,profile,breaks,seed):
    rng=random.Random(seed)
    n=len(outline)
    begin(nm)
    # Map two rock faces around the long way. The cuts are at sharp
    # arrises. The profile includes bedding ledges and their eroded returns.
    rings=[];us=[];vs0=[]
    for j,(h,scale,dx,dy,v) in enumerate(profile):
        row=[];vals=[]
        for i,(x,y,top) in enumerate(outline):
            joint=breaks.get(i,0)
            a=scale+rng.uniform(-.033,.033)-joint*(.52+sin(h*6+.2)*.43)
            X=x*a+dx+rng.uniform(-.024,.024);Y=y*a+dy+rng.uniform(-.023,.023)
            z=h*((.67*top+.33)+.02*x-.019*y)+rng.uniform(-.011,.011)
            if not j:z=0
            row.append((X,Y,z))
            vals.append(min(.99,max(0,v+.012*x-.025*y+joint*.08+rng.uniform(-.008,.008))))
        rings.append(row);vs0.append(vals)

    # Adaptive tessellation across strata and vertical joints. The master
    # samples the same relief at a much tighter spacing, including small spalls.
    cuts=[0,n//2,n];lens=[0]
    for i in range(n):
        a,b=outline[i],outline[(i+1)%n]
        lens.append(lens[-1]+hypot(a[0]-b[0],a[1]-b[1]))
    columns=[]
    for i in range(n):
        steps=max(1,round((lens[i+1]-lens[i])*9.7))*(4 if HIGH else 1)
        for j in range(steps):
            t=j/steps;d=lens[i]*(1-t)+lens[i+1]*t
            l,r=cuts[0:2] if i<n//2 else cuts[1:]
            columns.append((i,t,(d-lens[l])/(lens[r]-lens[l])))
    dense=[];mapped=[]
    x0,y0,w,h,_=tiles['rock']
    for j in range(len(rings)):
        rep=([2,4,2,1,5,2,2,4,2] if seed==86 else [2,4,2,2,4,2,3])
        if j<len(rep):count=rep[j]*(4 if HIGH else 1)
        else:count=1
        for r in range(count):
            row=[];st=[]
            for i,t,u in columns:
                def station(j):
                    v=interp(rings[j][i],rings[j][(i+1)%n],t)
                    return (*v,(1-t)*vs0[j][i]+t*vs0[j][(i+1)%n])
                x,y,z,v=interp(station(j),station(min(j+1,len(rings)-1)),r/count)
                if seed==121:u=1-u
                ly=min(.999,max(.001,v))
                U=u if u<=.5 else 1-u
                dZ=heightmap[int(y0+ly*(h-1)),int(x0+u*(w-1))]
                # restrained discontinuities in the escarpment
                flake=(sin(x*19+y*13+z*37)+.62*sin(x*29-y*23-z*23)+.4*sin(z*138+x*25))*.011
                return_edge=1-.016*abs(cos(31*x+29*y))
                relief=return_edge+flake+min(.018,max(-.019,dZ*.00112))*min(1,U*9)
                row.append((x*relief,y*relief,z+min(1,z*19)*(.0032*sin(x*31+y*18)+.004*sin(y*27-z*3))))
                st.append((u,ly))
            dense.append(row);mapped.append(st)
    N=len(columns)
    face(dense[0],'tar')
    for j,(a,b) in enumerate(zip(dense,dense[1:])):
        for i in range(N):
            k=(i+1)%N;f=[a[i],a[k],b[k],b[i]]
            def mapat(s,r):
                u,v=mapped[r][s]
                if s==k and abs(mapped[r][i][0]-u)>.5:u=1-u
                return uv('rock',u,v)
            face(f,'rock',[mapat(i,j),mapat(k,j),mapat(k,j+1),mapat(i,j+1)])
    edge=dense[-1];mx=max(abs(p[0]) for p in edge);my=max(abs(p[1]) for p in edge)
    def top(f,i=0):proj(f,'sand',lambda p:(.5+.485*p[0]/mx,.5+.482*p[1]/my))
    prev=edge
    for r in np.linspace(.94,.14,18 if HIGH else 5):
        crown=[]
        for x,y,z in edge:
            X,Y=x*r-.034*(1-r),y*r+.046*(1-r)
            bed=.931+.084*X-.041*Y-.028*abs(sin(X*7+Y*2))+.013*sin(Y*16+X*4)+.004*cos(X*44+Y*17)
            crown.append((X,Y,bed+(z-bed)*r**3))
        band(prev,crown,top);prev=crown
    top(prev)
    finish()
heightmap=np.load('tmp/sculpt.npy',mmap_mode='r')
sandstone('rock-a',
    [(-1,.04,.91),(-.94,-.26,.97),(-.7,-.65,1),(-.48,-.74,.99),(-.22,-.77,.94),(-.157,-.76,.79),(-.08,-.8,.82),
     (.43,-.78,.8),(.54,-.71,.75),(.79,-.61,.73),(.97,-.35,.61),(1,.06,.63),(.83,.34,.65),(.74,.57,.76),
     (.31,.74,.78),(.23,.69,.74),(.12,.73,.81),(-.07,.8,.92),(-.43,.76,1),(-.71,.69,.97),(-.91,.41,.95),(-.94,.33,.87)],
    [(0,.91,0,0,1),(.07,1,0,0,.89),(.25,.96,.005,.015,.756),(.297,.864,.012,.02,.685),(.33,.932,.01,.017,.64),
     (.58,.868,-.042,.024,.421),(.646,.782,-.058,.023,.36),(.696,.805,-.03,.032,.294),(.87,.706,-.062,.08,.171),
     (.94,.587,-.068,.09,.03)],{5:.235,8:.115,15:.158,21:.08},86)
sandstone('rock-b',
    [(-1,-.026,.73),(-.87,-.32,.74),(-.57,-.6,.67),(-.415,-.62,.85),(-.347,-.57,.9),(-.236,-.7,.95),
     (.14,-.81,.947),(.55,-.71,.98),(.79,-.42,.96),(.817,-.27,.88),(.94,-.19,.94),(.98,.17,.98),
     (.91,.42,.98),(.62,.67,.89),(.09,.68,.83),(-.16,.58,.73),(-.45,.6,.61),(-.67,.492,.53),(-.84,.34,.65),(-.9,.24,.67)],
    [(0,.89,0,0,1),(.1,1,0,0,.89),(.355,.94,-.035,-.005,.749),(.47,.866,-.03,.01,.68),(.54,.893,.023,0,.588),
     (.739,.866,.046,0,.393),(.82,.81,.049,.01,.274),(.935,.69,.058,.024,.112)],{4:.146,9:.19,15:.074},121)
def scrub():
    begin('scrub')
    rng=random.Random(18)
    # a dozen curved sprays, not a flat cross. Narrow ends meet at the root.
    # Root and primary branches form one open-work manifold. Each
    # branch grows out of one sector of the trunk.
    trunk=[[(r*cos(t),r*sin(t),z) for t in [tau*i/12-.178 for i in range(12)]] for r,z in [(.053,0),(.054,.027),(.047,.067),(.029,.102)]]
    band(trunk[0],trunk[1],'tar');band(trunk[2],trunk[3],'leather')
    face(trunk[0],'tar');face(trunk[3],'patina')
    for i in range(12):
        a=tau*i/12+.09+rng.uniform(-.089,.089)
        radius=rng.uniform(.55,.694);h=rng.uniform(.60,.81)
        if i%3==0:radius*=.675;h*=1.33
        lean=rng.uniform(-.22,.22)
        def spray(u,v):
            t=u*radius*(.63+.37*v)+.008-.123*v
            q=(v**2)*lean+.104*u*v
            return (cos(a)*t+sin(a)*q,sin(a)*t-cos(a)*q,h*v+u*.045)
        # curved branch emerging from the woody root, for near silhouettes
        pp=[(cos(a)*t+sin(a)*r,sin(a)*t-cos(a)*r,z*h) for t,r,z in [(0,0,.034),(.053,.016,.125),(.108,.003,.26),(.166,lean*.07,.384),(.226,lean*.17,.50)]]
        j=(i+1)%12;old=[trunk[1][i],trunk[1][j],trunk[2][j],trunk[2][i]]
        pp[1]=(.082*cos(a),.082*sin(a),.116*h+.005)
        for m,(p,rad) in enumerate(zip(pp[1:],[.012,.011,.009,.007])):
            d=(Vector(p)-Vector(pp[m])).normalized();U=Vector((-sin(a),cos(a),0));U=(U-d*U.dot(d)).normalized()
            V=d.cross(U)
            rs=[Vector(p)+rad*(U*x+V*y) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            band(old,rs,'leather',split=True);old=rs
        face(old,'patina')
        for l,r in [(0,.23),(.23,.45),(.45,.72),(.72,1)]:
            for d,b in [(0,.16),(.16,.31),(.31,.46),(.46,.61),(.61,.76),(.76,.91),(.91,1)]:
                g=[(l,d),(r,d),(r,b),(l,b)]
                face([spray(u,v) for u,v in g],'bush',[uv('bush',(.447+.544*u if i%2 else .567-.56*u),1-v) for u,v in g],1)

    finish()
scrub()
