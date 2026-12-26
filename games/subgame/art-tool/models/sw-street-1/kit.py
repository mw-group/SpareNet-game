def steps(far):
    m=Part('airsteps'+('-far' if far else ''),16 if far else 60)
    if far:
        qs=[(0,0),(-.35,-.04),(-1.1,-.563),(-.966,-.66),(0,-.285)]
        def sp(x,j):return (x,*qs[j%5])
        for j,k in enumerate(['ash','plain','ash','side','side']):
            m.add([sp(-.8,j),sp(.8,j),sp(.8,j+1),sp(-.8,j+1)],(trim("risers",0,1,1,0) if j==1 else strip(k,.24,.81,.04,.99)),[Z,Z,NY,NZ,Y][j])
        for sign in (-1,1):
            m.add([sp(.8*sign,j) for j in range(5)],[tile('oak',.49+(.64*y-z)*1.65,.15-y*.49) for y,z in qs],(sign,0,0))
    else:
        pts=lambda j:[(-.375*j,-.04-.24*j),(-.375*j-.35,-.04-.24*j),(-.375*j-.35,-.18-.24*j),(-.375*j,-.18-.24*j)]
        for j in range(3):
            seq=pts(j)
            for n,(a,b) in enumerate(zip(seq,turn(seq))):
                key=[['ash','plain','plain'][j],['oak','post','ash'][j],'side','oak'][n]
                v0=[.045,.25,.41][j];w0=[0,.12,.05,.26][n]
                m.add([(-.71,*a),(.71,*a),(.71,*b),(-.71,*b)],(trim('risers',0,j*48/97,1,(j*48+27)/97)[::-1] if n==1 and j<2 else strip(key,v0,v0+.49,w0,w0+[.92,.39,.85,.46][n])),[Z,NY,NZ,Y][n])
        for sign in (-1,1):
            a,b,c,d=[(.71*sign,*p) for p in pts(0)]
            e,f,g,h=[(.71*sign,*p) for p in pts(1)]
            i,j,k,l=[(.71*sign,*p) for p in pts(2)]
            def timber(q,n,wood='side'):
                m.add(q,[tile(wood,.492+(.64*y-z)*1.74,.11-y*.63) for x,y,z in q],n)
            # narrow stringers, the four inside notches are cut around the actual tread edges
            timber([b,f,e,h,d,c],(-sign,0,0))
            timber([f,j,i,l,h,g],(-sign,0,0))
            # outer ridge of each hewn stringer
            u,w=(.8*sign,0,0),(.8*sign,-1.1,-.66)
            def edge(q,n,key='oak'):
                m.add(q,[tile(key,.49+(.64*y-z)*1.74+.35*(abs(x)-.71),.1-y*.66+(.8-abs(x))*.37) for x,y,z in q],n)
            edge([a,b,u],Z,'ash')
            edge([b,f,w,u],(sign,0,1),'oak')
            edge([f,j,w],Z,'oak')
            edge([j,k,w],NY,'post')
            m.add([k,l,w],trim("side",.1,.3,.45,.46)[:3],NZ)
            edge([l,h,d,u,w],(sign,0,-1),'side')
            edge([a,u,d],Y)

    m.save()

def roof(far):
    m=Part('eave'+('-far' if far else ''),12 if far else 80)
    def q(y,z):return [(-1.5,y,z),(1.5,y,z)]
    def slab(points,row=0,upper=False):
        f=lambda x,y,z:tile('slate',(x+1.5)/3,(.001+y/-.32*.49) if upper else (.503+(-y-.32)*1.77))
        m.add(points,[f(*p) for p in points],Z)
    back=q(0,.40)
    if far:
        edge=q(-.6,.251)
        m.add(back+edge[::-1],[tile('slate',0,0),tile('slate',1,0),tile('slate',1,1),tile('slate',0,1)],Z)
        lower=q(-.511,.108)
        m.add(lower+edge[::-1],trim('lip'),NY)
        # Cut the dark soffit down into a short rafter along the left run
        a,b=lower;c,d=q(0,.108)
        e=(-1.04,0,.108);f=(-.84,0,.0);g=(-.64,0,.108);h=(-.84,-.476,.0)
        i=(.87,0,.098)
        for tri in [[c,e,h],[c,h,a],[e,f,h],[f,g,h],[g,i,h],[i,b,h],[b,i,d],[a,h,b]]:
            m.add(tri,[tile('side',.12-y*1.7-(.108-z)*.88,(x+1.5)/3) for x,y,z in tri],NZ)
    else:
        lip=q(-.32,.356);mid=q(-.32,.302)
        slab(back+lip[::-1],upper=True)
        m.add(lip+mid[::-1],trim('lip',0,1,1,0),NY)
        cuts=[(-1.50,.57),(-.975,.586),(-.91,.55),(-.35,.553),(-.28,.60),(.285,.59),(.34,.55),(.95,.595),(1.5,.57)]
        tops=[(x,-y,.302-(y-.32)*.148) for x,y in cuts]
        faces=[(x,-y,.173) for x,y in cuts]
        toes=[(x,-y+.028,.108) for x,y in cuts]
        slab(mid+tops[::-1])
        for a,b,k in [(tops,faces,'lip'),(faces,toes,'side')]:
            for i in range(len(a)-1):
                u,v=(a[i][0]+1.5)/3,(a[i+1][0]+1.5)/3
                m.add([b[i],b[i+1],a[i+1],a[i]],trim(k,u,0,v,1) if k=='lip' else strip(k,u,v,.21,.39),NY)
        lower=[(-1.5,0,.108)]
        for x in (-.84,.84):
            def edge(y,z):return [(x-.155,y,z),(x+.155,y,z)]
            base=edge(0,.108);end=edge(-.51,.108);nose=edge(-.476,0);heel=edge(0,0)
            lower.extend([base[0],*end,base[1]])
            m.add(nose+end[::-1],trim('oak',.15,.12,.94,.181),NY)
            m.add(nose+heel[::-1],trim('side',.08,.15,.8,.33),NZ)
            for j,sg in enumerate((-1,1)):
                m.add([heel[j],nose[j],end[j],base[j]],strip('oak',.6,.77,.07,.54),(sg,0,0))
        lower.append((1.5,0,.108))
        q1=toes+lower[::-1]
        m.add(q1,[tile('side',.02-y*1.68,(x+1.5)/3) for x,y,z in q1],NZ)
    m.save()

def under(far):
    m=Part('under'+('-far' if far else ''),24 if far else 70)
    # Upper rails sit directly on the transverse bearer. Cut away both contact patches.
    w=.135
    z=-.258
    for cy in (-1,1):
        a=cy-.19;b=cy+.19
        for y,sg in [(a,-1),(b,1)]:
            q=[(x,y,z) for x in ([-2,2] if far else [-2,-w,w,2])]+[(2,y,0),(-2,y,0)]
            if not far and y==-.81:
                q=q[:2]+[(-w,y,-.095),(w,y,-.095)]+q[2:]
            m.add(q,[tile('oak' if cy<0 else 'post',-v*3.25,(2-x)/4) for x,y,v in q],(0,sg,0))
        for x1,x2 in ([(-2,2)] if far else [(-2,-w),(w,2)]):
            q=[(x1,a,z),(x2,a,z),(x2,b,z),(x1,b,z)]
            m.add(q,[tile('post' if cy<0 else 'oak',(y-a)*2.56,(x+2)/4) for x,y,v in q],NZ)
    if far:
        for s in (-1,1):
            m.add([(s*w,y,v) for y,v in [(-2,-.45),(2,-.45),(2,z),(-2,z)]],strip('ash',0,1,.05,.73),(s,0,0))
        m.add([(-w,-2,-.45),(w,-2,-.45),(w,2,-.45),(-w,2,-.45)],trim('oak'),NZ)
    else:
        # paint an iron hoop over the join. A wedge tapers into a stopped housing by the floor.
        sta=[-2,-1.19,-.81,-.61,.81,1.19,2]
        for a,b in [(-2,-.81),(-.81,-.61),(-.61,2)]:
            for s in [-1,1]:
                q=[(s*w,a,-.45),(s*w,b,-.45)]+[(s*w,y,z) for y in reversed(sta) if a<=y<=b]
                m.add(q,trim('rivet',.26,.02,.74,.98) if a==-.81 else [tile('ash',.09+(zz+.45)*3.42,(y+2)/4) for x,y,zz in q],(s,0,0))
        for a,b in zip(sta,sta[1:]):
            band=a==-.81
            if a not in [-1.19,.81,-.81]:
                m.add([(-w,a,z),(w,a,z),(w,b,z),(-w,b,z)],trim('iron',.02,0,.28,1) if band else trim('side',.12,(a+2)/4,.94,(b+2)/4),Z)
            if a in (-1.19,.81,1.19):continue
            b=2 if a==-.61 else -.81 if a==-2 else b
            m.add([(-w,a,-.45),(w,a,-.45),(w,b,-.45),(-w,b,-.45)],trim('rivet',.12,0,.88,1) if band else trim('oak',.02,(a+2)/4,.91,(b+2)/4),NZ)
        # The cotter is let into a slot in the joist immediately above the iron band.
        def co(x):return [(x,-.81,z),(x,-.61,z),(x,-.81,-.095)]
        m.add([co(-w)[1],co(w)[1],co(w)[2],co(-w)[2]],strip('plain',.32,.42,.06,.53),Z)
        for x in (-w,w):
            m.add(co(x),trim('ash',.14,.19,.88,.26)[:3],(x,0,0))
    m.save()
def ropes(far):
    for slack in [False,True]:
        m=Part('rope-'+('slack' if slack else 'taut')+('-far' if far else ''),(10 if slack else 6) if far else (60 if slack else 36))
        q0=[(.08252,.09),(-.09,.06289),(.09,-.09)]
        bent=[(.213,.04381),(.03225,.06723)]
        if far:
            q=q0
            if slack:
                mid=bent
                lo=[(*x,0) for x in q];hi=[(*x,4) for x in q]
                t,u=[(*x,2) for x in mid]
                def span(j,pts):
                    uv=[tile('rope',a/3,1-v[2]/4) for a,v in pts]
                    m.add([p[1] for p in pts],uv)
                span(0,[(0,lo[0]),(1,lo[1]),(1,u),(0,t)])
                span(0,[(0,t),(1,u),(1,hi[1]),(0,hi[0])])
                for a,b,c,d,e in [(lo[1],lo[2],hi[2],hi[1],u),(hi[0],hi[2],lo[2],lo[0],t)]:
                    j,k=(1,2) if e==u else (3,2)
                    span(j,[(j,a),(k,b),(j,e)])
                    span(j,[(k,b),(k,c),(j,e)])
                    span(j,[(j,e),(k,c),(j,d)])
                m.save()
                continue
        else:
            q=[(.08335,.07301),(.06335,.09),(-.09,.06590),(-.08917,.0459),(.07083,-.09),(.09,-.08699)]
        offsets=[(0,0),(.065,1),(.114,1.85),(.114,2.15),(.065,3),(0,4)] if slack else [(0,0),(0,4)]
        runs=[0,.342,.666,1] if far else [0,.047,.327,.373,.641,.684,1]
        def section(i,dx,z):
            x,y=q[i%len(q)]
            if not slack:return (x,y,z)
            # The loose load line rolls across the inside of the bend.
            a,b=q0[i%6//2]
            u,v=(bent+[q0[2]])[i%6//2]
            t=min(1,dx/.114)
            return (x+dx+.55*t*(u-a-.114),y+.55*t*(v-b),z)
        for (dx,z),(ox,h) in zip(offsets,offsets[1:]):
            for i in range(len(q)):
                m.add([section(i,dx,z),section(i+1,dx,z),section(i+1,ox,h),section(i,ox,h)],trim('rope',runs[i],1-h/4,runs[i+1],1-z/4))
        m.save()
