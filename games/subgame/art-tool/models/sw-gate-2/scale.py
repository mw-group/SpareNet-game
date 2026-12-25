from form import *
def great():
    rock=plinth(1.43,.77,.5)
    # The leg shoes are inset into holes in the stone. Both meet on one edge below the pivot.
    slots=[];neck=[]
    for sign in [-1,1]:
        last=None
        shape=V([[-1,-1],[.72,-1],[1,-.72],[1,.72],[.72,1],[-1,1]])
        if sign<0:shape=shape[[1,0,5,4,3,2]]*V(-1,1)
        for z,w,d,ofs in [(.5,.582,.652,0),(.815,.509,.599,.008),(2.015,.418,.497,-.029),(3.464,.383,.555,0)]:
            a=(z-.5)/2.964
            l=ring((sign*(.805-.6135*a+ofs),.024*sin(pi*a),z),X,Y,(w,d),shape)
            if last is None:slots.append(l)
            elif z<1:
                bridge(last,l,lambda i:strip('band',.2*((i+2)%4),.398) if norm(l[i]-l[link(i,6)])>.28 else 'iron')
            else:
                def grain(i):
                    k=i if sign>0 else [0,5,4,3,2,1][i]
                    t=['leg','ash','shade','oak','post','shade'][k]
                    a,b=(0,.454) if z<3 else (.454,1)
                    if k==4:a,b=1-a,1-b
                    return strip(t,a,b-a,.0,.99)
                bridge(last,l,grain,[(0,0),(0,1),(1,1),(1,0)])
            last=l
        neck.append(l)
    L,R=slots;s=rock
    # Lay the exposed stone up to each iron socket.
    def pave(loop):
        face(loop,'top',[(.5+x/2.64,.5-y/1.46) for x,y,z in loop])
    for p in [[s[0],s[1],R[0],L[1]],[L[1],R[0],R[5],L[2]],[L[2],R[5],s[5],s[6]]]:pave(p)
    for A,B,rev in [([s[i] for i in [0,9,8,7,6]],[L[i] for i in [1,0,5,4,3,2]],1),
                    (s[1:6],R,0)]:
        for p in [[A[0],B[1],B[0]],[A[0],A[1],B[2],B[1]],[A[1],A[2],B[2]],[A[2],B[3],B[2]],
                  [A[2],A[3],B[3]],[A[3],A[4],B[4],B[3]],[A[4],B[5],B[4]]]:
            pave(p[::-1] if rev else p)
    for i,y in enumerate([-.098,.098]):
        beam((-.585,y,[1.47,.946][i]),(.585,y,[.946,1.47][i]),.173,.158,seed=i+1)
    # The timber axle is a single sculpted log with two bound seats
    theta=radians(6);D=V(cos(theta),0,sin(theta));T=V(-sin(theta),0,cos(theta))
    center=V(0,0,4.09)
    stations=[(-2.37,.33,.312,.036),(-2.255,.474,.427,.017),(-2.0,.502,.435,0),(-1.786,.507,.445,0),
              (-.19,.45,.467,.025),(1.785,.491,.425,0),(1.998,.49,.436,0),(2.258,.445,.401,-.019),(2.356,.309,.327,-.027)]
    last=None
    for idx,(s,h,d,dh) in enumerate(stations):
        # six sided section under broken corners
        shape=V([(-.78,-1),(1,-1),(1,.69),(.76,1),(-1,1),(-1,-.71)])
        section=ring(center+D*s+dh*T,-T,Y,(h,d),shape)
        if last is not None:
            for i in range(6):
                j=link(i,6)
                ps=[last[i],last[j],section[j],section[i]]
                if idx in (3,6):
                    face(ps,'wrap',[(0,0),(1,0),(1,1),(0,1)])
                else:
                    key=['oak','tar','shade','oak','ash','ash'][i]
                    if idx in (1,8):key=['shade','shade','tar','shade','oak','ash'][i]
                    a=(stations[idx-1][0]+2.382)/4.76;b=(s+2.382)/4.76
                    uv=[(a,0),(a,1),(b,1),(b,0)]
                    if i in (3,4,5):uv=[(u,1-v) for u,v in uv]
                    face(ps,key,uv)
        else:cap(section,'shade',True,(-T,Y))
        last=section
    cap(last,'shade',False,(-T,Y))

    # Double cheek of the pivot grows out of the rope collar. Raised square keys.
    L,R=neck
    b=[L[0],L[1],R[1],R[2],R[3],R[4],R[5],L[3],L[4],L[5]]
    l=[V(.333*x,y,3.705) for x,y in [(-1,-.399),(0,-.399),(1,-.399),(1,-.221),(1,.221),(1,.399),(0,.399),(-1,.399),(-1,.221),(-1,-.221)]]
    bridge(b,l,lambda i:strip('wrap',0,.34) if i in [2,4,7,9] else 'wrap')
    face([l[9],l[3],l[4],l[8]],'tar')
    for s in [-1,1]:
        hoof=[l[i] for i in ([0,1,2,3,9] if s<0 else [8,4,5,6,7])]
        shoulder=ring((0,.316*s,4.433),X,Y,(.604,.186),square())
        crest=ring((-.021,.31*s,4.6),X,Y,(.447,.154),square())
        p=hoof[0:1]+hoof[2:] if s<0 else hoof[:3]+hoof[4:]
        for i,(u,v) in enumerate(cycle(p)):
            j=(i+1)%4
            if i==(0 if s<0 else 2):
                face([u,hoof[i+1],shoulder[i]],'plate',[(0,1),(.5,1),(0,0)])
                face([hoof[i+1],v,shoulder[j],shoulder[i]],'plate',[(.5,1),(1,1),(1,0),(0,0)])
            else:face([u,v,shoulder[j],shoulder[i]],'iron' if i%2 else 'shade')
        bridge(shoulder,crest,'shade')
        cap(crest,'oak')
        hub=[V(.088*x,s*(.399+.010*(4.072+.088*z-3.705)/.728),4.072+.088*z) for x,z in ellipse(4,pi*.25)]
        key=[V(.078*x,s*.491,4.072+.078*z) for x,z in ellipse(4,pi*.25)]
        bridge(hub,key,'iron',flip=s==1)
        disc(key,strip('plate',.407,.186,.427,.58),s==1)
    for side in (-1,1):
        x=side*1.9
        z=4.09+tan(theta)*x
        P=V(x,0,1.47+tan(theta)*x)
        edge=pan(P,n=12)
        for k,i in enumerate([0,3,6,9]):
            radial=unit((edge[i]-P)*V(1,1,0))
            cord(P+radial*.798+.328*Z,V(x,0,z-.512)+.075*radial,.066,k,True)
        a=ring((x,0,z-.512),X,Y,(.273,.258),ellipse(6))
        b=ring((x,0,z-.211),X,Y,(.203,.298),ellipse(6))
        for v in b:v[2]=z-.244+(v[0]-x)*tan(theta)
        bridge(a,b,lambda i:strip('wrap',(i%3)*.31,.31))
        cap(a,'shade',True)
def little():
    z=1
    surface=plinth(.538,.462,z,3)
    line=[(0,.171),(.076,.143),(.103,.062),(.468,.043),(.558,.078),(.65,.029)]
    last=None
    for i,(h,r) in enumerate(line):
        l=[V(r*x,r*y,z+h) for x,y in ellipse(5,radians(-108))]
        if last is None:
            # Insert the cast iron foot into the tabletop.
            ind=[0,1,1,2,3,3,4,4]
            for q,(v,w) in enumerate(cycle(surface)):
                a,b=ind[q],ind[(q+1)%8]
                ps=[v,w,l[b]]+([l[a]] if a!=b else [])
                face(ps,'table',[(.5+x/1.03,.5-y/.88) for x,y,z in ps])
        else:bridge(last,l,sides(['','band','iron','iron','band','iron','lip'][i]))
        last=l
    cap(last,'iron')
    for s in [-1,1]:
        t=V(.356*s,0,1.506+.016*s)
        beam((s*.045,0,1.506),t,.061,.062,kind='iron',ends=(0,'iron'))
        P=V(.341*s,0,1.132+.015*s)
        edge=pan(P,.159,6,.078,True)
        for i in [0,3]:
            origin=lerp(edge[i],P+Z*.061,.11)-Z*.004
            cord(origin,t-X*.024*s-Z*.028+X*.021*(1 if i==0 else -1),.04,seat=True)
    for x,y,an,tilt,h,w in [(-.219,-.666,-12,49,.387,.268),(.285,-.592,19,53,.331,.249),(-.404,-1.067,-19,0,.292,.249),(.13,-1.048,11,0,.276,.246),]:
        along=V(cos(radians(an)),sin(radians(an)),0)
        up=np.cross(Z,along)*cos(radians(tilt))+Z*sin(radians(tilt))
        base=V(x,y,.002)
        delta=.04*np.cross(along,up)
        a=[base+along*(i*w/2)+up*(j*h/2) for i,j in [(-1,0),(1,0),(.94,2),(-1,1.936)]]
        if tilt>0:
            # Lay the upper corner of each leaning sheet against the first rock plane.
            import form
            planes=V(form.vertices)[form.tris[:30]]
            def front(p):
                ys=[]
                for tri in planes:
                    v=tri[:,[0,2]].T
                    if abs(np.linalg.det(v[:,1:]-v[:,:1]))<1e-9:continue
                    u,w=np.linalg.solve(v[:,1:]-v[:,:1],p[[0,2]]-v[:,0])
                    if min(1-u-w,u,w)>=-.00001:ys.append(V(1-u-w,u,w).dot(tri[:,1]))
                return min(ys) if ys else 1
            tests=[lerp(a[2],a[3],t) for t in np.linspace(0,1,25)]
            dy=min(front(p)-p[1] for p in tests)
            for v in a:v[1]+=dy
        b=[v+delta for v in a]
        face(a,'paper',rev=True);face(b,'paper');bridge(a,b,strip('rag',.11,.61,.28,.408))
