# The crane is dimensioned about the slewing pin at (0,0).
# Both the hook object and the upper assembly use that common local frame.
def crane():
    cx=5.57
    Body('hook')
    # Swivelling travelling block with forged, tapered open crook
    R=block(cx,0,.046,[(3.655,.24,.235),(3.702,.24,.235,dark),
        (3.735,.284,.284,side('band')),(3.842,.48,.305,side('gold',umber)),
        (3.931,.522,.32,side('warning',sun)),(4.105,.522,.32,side('ochre',umber)),
        (4.185,.382,.32,side('bed'))],dark)
    path=[(.0,3.655),(.0,3.569),(-.036,3.510),(-.111,3.449),(-.151,3.38),
          (-.151,3.315),(-.12,3.256),(-.053,3.215),(.024,3.207),(.101,3.236),
          (.15,3.298),(.15,3.354),(.135,3.413)]
    radii=[.062,.061,.067,.075,.078,.08,.079,.076,.068,.058,.046,.031,.015]
    rr=swept([(cx+x,0,z) for x,z in path],0,8,ramp('steel',0,1,2,.135,.889),radii=radii,ends=(None,light))
    socket(R[0],rr[0],trim('steel',2,.79,.5))
    pierce(R[-1],[axring('z',(cx+k*.134,0),4.185,.020,6) for k in [-1,1]])
    hook=M.finish()

    Body('crane')
    def splitplate(p):
        a,b,c,d=p
        x=M.split(a,b);y=M.split(d,c)
        paintquad([a,x,y,d],region('ochre',0,0,.889,1))
        paintquad([x,b,c,y],region('ochre',.889,0,0,1))
    # Deep footing, rolled column and collar plates
    base=[(0,1.81,1.81),(.109,1.81,1.81,black),(.187,1.78,1.78,side('bed',dark)),
          (.482,1.61,1.61,side('panel',dark)),(.51,1.57,1.57,light),
          (.555,1.36,1.36,'bed'),(.653,1.36,1.36,side('band',dark)),
          (.674,1.18,1.18,light),(.804,1.18,1.18,side('warning',umber)),
          (1.08,1.018,1.018,side('ochre',umber))]
    for k in range(6):
        a=1.08+.701*k
        v=1.018-.041*k
        base.extend([(a+.61,v-.041,v-.041,side(splitplate,umber)),
                     (a+.632,v+.014,v+.014,shade),
                     (a+.683,v+.014,v+.014,side('band',dark)),
                     (a+.701,v-.041,v-.041,sun)])
    base.extend([(5.56,.784,.784,side('ochre',umber)),(5.595,.906,.906,light),
                 (5.7,.906,.906,side('bed')),(5.73,.868,.868,dark)])
    B=block(0,0,.064,base)
    P=lathe('z',(0,0),8,[(5.77,.45),(5.81,.568,trim('steel',2,.45,.18)),
        (5.90,.568,trim('band',2)),(5.98,.49,trim('steel',2,.65,.89)),
        (6.082,.49,trim('lip',2)),(6.12,.525,trim('steel',2,.48,.17))],off=.5)
    socket(B[-1],P[0],trim('steel',2,.2,.5))
    # Pin shoe and long tapered web meet the bottom flange of the 7m jib
    shoe=plan(0,0,6.145,1.102,1.102,.183)
    socket(P[-1],shoe,trim('steel',2,.35,.64))
    top=plan(0,0,6.29,1.102,1.102,.183)
    walls(shoe,top,side('bed',dark))
    def station(x,low,h=7.41,d=.428):
        # Box girder in section, inset web, hazard rail, top and lower chords
        return [(x,y,z) for y,z in [(-d+.06,low),(-d,low+.054),(-d,low+.129),
            (-d+.044,low+.157),(-d+.044,low+.293),(-d+.044,h-.121),
            (-d,h-.089),(-d,h-.04),(-d+.046,h),(d-.046,h),
            (d,h-.04),(d,h-.089),(d-.044,h-.121),(d-.044,low+.293),
            (d-.044,low+.157),(d,low+.129),(d,low+.054),(d-.06,low)]]
    rails=[(-1.19,6.545,7.32),(-1.087,6.48,7.5),(-.551,6.29,7.5),(.551,6.29,7.5),
           (1.494,6.596,7.41),(2.204,6.596,7.41),(2.914,6.596,7.41),
           (3.624,6.596,7.41),(4.334,6.596,7.41),(5.044,6.596,7.41),
           (6.096,6.596,7.41),(6.794,6.596,7.41),(7,6.596,7.309)]
    rail=[station(*q) for q in rails]
    flat(rail[0],'panel');flat(rail[-1],'ochre')
    for i,(a,b) in enumerate(zip(rail,rail[1:])):
        for j in range(len(a)):
            k=(j+1)%len(a)
            if j==17 and i in (2,9):continue
            p=[a[j],b[j],b[k],a[k]]
            t=[dark,'bed',light,'warning','ochre' if i!=9 else 'panel',dark,'bed',light,'ochre',
               light,'bed',dark,'ochre' if i!=9 else 'panel','warning',light,'bed',dark,dark][j]
            if j in (4,12) and i in (1,2):t='vent' if i==1 else 'ochre'
            if i in [0,11] and j in [4,12]:t='steel'
            if j==17:t=region('pipe',0,.633,1,.98)
            if t=='ochre' and (j!=8 or i in [2,3,4,5,6,7]) and not (j==4 and i in [2,5,9]):splitplate(p)
            else:paintquad(p,t)
    # Trim top plate around the beam shoe. Front and rear patches meet at side returns.
    for side0 in [-1,1]:
        a,b=rail[2],rail[3]
        j=0 if side0<0 else 17
        edge=[p for p in top if p[1]*side0>0]
        edge.sort(key=lambda p:p[0])
        flat(edge,light)
    # Underslung trolley shares the bottom opening of the rail section
    base0=plan(cx,0,6.596,1.052,.736)
    trolley=block(cx,0,0,[(6.03,.573,.56),(6.103,.802,.74,side('band',dark)),
              (6.20,.961,.79,side('warning',umber)),(6.436,1.172,.88,side('panel',dark)),
              (6.497,1.172,.88,side('bed',light)),(6.539,1.052,.736,shade),(6.596,1.052,.736,dark)],bottom=dark)
    # Twin running ropes
    cables=[]
    for k in [-1,1]:
        wire=lathe('z',(cx+k*.134,0),6,[(4.185,.020),(6.03,.020,trim('steel',2,.26,.88))])
        cables.append(wire[1])
    pierce(trolley[0],cables)
    # Slack of the power feed is suspended in two catenaries
    ends={}
    for a,b,startbay,endbay in [(-.28,2.36,2,5),(2.56,5.57,5,9)]:
        path=[]
        for j in range(11):
            t=j/10
            path.append((lerp(a,b,t),-.506-.128*sin(pi*t),7.103-.80*(1-((t-.5)*2)**2)))
        wire=swept(path,.027,6,ramp('steel',0,1,1,.55,.98))
        for edge,x,bay in [(wire[0],a,startbay),(wire[-1],b,endbay)]:
            q=lathe('y',(x,7.103),6,[(-.384,.077),(-.443,.077,'steel'),(-.47,.047,'gold')])
            socket(edge,q[-1],'steel')
            ends.setdefault(bay,[]).append(q[0])
    for i,rims in ends.items():
        pierce(rimloop(rail,i,i+1,4,5),rims)
    finish(hook)
