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

    face(rings[0],'tar')
    lens=[0]
    for i in range(n):
        a,b=outline[i],outline[(i+1)%n]
        lens.append(lens[-1]+hypot(a[0]-b[0],a[1]-b[1]))
    k=n//2
    cuts=([0,11,22] if seed==86 else [0,10,20])
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        for i in range(n):
            ix=(i+1)%n
            f=[a[i],a[ix],b[ix],b[i]]
            m=next(ii for ii in range(2) if cuts[ii]<=i<cuts[ii+1])
            l,r=cuts[m:m+2]
            start,end=(0,1)
            def texcoord(t,v):
                u=start+(end-start)*(lens[t]-lens[l])/(lens[r]-lens[l])
                if seed==121:u=1-u
                return uv('rock',u,vs0[v][t%n])
            face(f,'rock',[texcoord(t,r0) for t,r0 in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]])
    # fracture planes run across the crown
    edge=rings[-1];mx=max(abs(p[0]) for p in edge);my=max(abs(p[1]) for p in edge)
    crown=[(p[0]*.57,p[1]*.57+.018,(.931+.63*(p[2]-.877)+rng.uniform(-.009,.009))) for p in edge]
    def top(f,i=0):
        proj(f,'rock',lambda p:(.5+.473*p[0]/mx,.183+.167*p[1]/my))
    band(edge,crown,top);top(crown)
    finish()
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
    for i in range(12):
        a=tau*i/12+.09+rng.uniform(-.089,.089)
        radius=rng.uniform(.55,.694);h=rng.uniform(.60,.81)
        if i%3==0:radius*=.675;h*=1.33
        lean=rng.uniform(-.22,.22)
        def spray(u,v):
            t=u*radius*(.63+.37*v)+.008-.123*v
            q=(v**2)*lean+.104*u*v
            return (cos(a)*t+sin(a)*q,sin(a)*t-cos(a)*q,h*v+u*.045)
        for l,r in [(0,.38),(.38,1)]:
            for d,b in [(0,.279),(.279,.62),(.62,1)]:
                g=[(l,d),(r,d),(r,b),(l,b)]
                face([spray(u,v) for u,v in g],'bush',[uv('bush',(.447+.544*u if i%2 else .567-.56*u),1-v) for u,v in g],1)
    lathe([(.025,0),(.021,.067),(.014,.144)],6,['tar','iron'],True)
    finish()
scrub()
