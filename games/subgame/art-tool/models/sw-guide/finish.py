from rig import *
def relax(m):
    # Tangential polish, including the silhouette the player actually sees.
    n=len(m.p)
    p0=np.array(m.p)
    neighbours=[set() for i in range(n)]
    labels=['']*n
    for tag,face in zip(m.tags,m.f):
        for i in face:
            neighbours[i].update(j for j in face if j!=i)
            if not labels[i]:labels[i]=tag
    label=np.array(labels)
    groups=[(i,j) for i,row in enumerate(neighbours) for j in row]
    a,b=np.array(groups).T
    count=np.maximum(1.,np.bincount(a,minlength=n))[:,None]
    def avg(pts,a=a,b=b):
        q=np.zeros_like(p0)
        np.add.at(q,a,pts[b])
        return q/count
    p=p0.copy()
    x,y,z=p.T
    if m.name=='body':
        t=label=='sleeve'
        wt=np.where(t,.62,0)
        wt[(label=='robe')&(z>1280)&(z<1435)]=.56
        wt[(label=='hands')]=.175
        for k in sides:
            for i,*_ in m.wrist[k]:wt[i]=0
            for i,*_ in m.sleeves[k][-1]:wt[i]=.18
        wt[(label=='skirt')]=.095
        wt[(label=='feet')&(z>80)&(z<210)]=.16
        wt[(label=='skin')&(z>1505)]=.18
        wt=wt[:,None]
        frames=[]
        for name in ('lamp','rest','give'):
            f=pose(name)
            R=np.array([sum(f.d[n][1]*w for n,w in ws.items()) for ws in m.w])
            frames.append((R,f.skin(m)-np.einsum('ijk,ik->ij',R,p)))
        for it in range(5):
            grad=0
            for (R,d),factor in zip(frames,[.56,.29,.15]):
                posed=np.einsum('ijk,ik->ij',R,p)+d
                grad+=factor*np.einsum('ijk,ij->ik',R,avg(posed)-posed)
            p+=wt*(grad+.122*(p0-p))
        # keep inside elbow clear of ribs
        for i,(x,y,z) in enumerate(p):
            if t[i]:
                dist=np.linalg.norm(p0[i]-bones['armL' if x>0 else 'armR'][1])
                if dist<314:
                    p[i,0]+=np.sign(x)*smooth((dist-55)/85)*smooth((330-dist)/68)*smooth((265-abs(x))/65)*40
        # Round the bottom of each armhole, tuck the little-finger side of the cuff
        for i in (m.bodice[6][5][0],m.bodice[6][15][0]):
            p[i]=mix(p[i],(p[i-1]+p[i+1])*.5,.88)-Z*12
        for k in sides:
            for i,*_ in m.sleeves[k][-1][5:8]:p[i]-=13*Z
        for i in range(m.ears["L"][0][0],m.ears["R"][0][0]+23):
            s=np.sign(p[i,0])
            p[i,1]+=1
            p[i,0]+=s*1.5
        for i in np.where(label=='face')[0]:
            x,y,z=p[i]
            p[i,0]+=np.sign(x)*(.48+.36*gauss((z-1515)/12))*smooth((1548-z)/32)*smooth((abs(x)-2)/11)
            # Roll the corner of the mouth back into the cheek as seen in profile.
            p[i,1]+=3.85*gauss((abs(x)-19.5)/7.8)*gauss((z-1541)/6.6)
        R,d=frames[0]
        for k in sides:
            for row,target in enumerate([-89,-102,-120,-137,-153,-177,-213]):
                for j,(i,*_) in enumerate(m.sleeves[k][row]):
                    q=R[i]@p[i]+d[i]
                    ang=j*2*pi/len(m.sleeves[k][row])
                    fade=smooth((sin(ang)+.44)/.64)
                    if row in (2,3,4):
                        fade=max(fade,.55*smooth((cos(ang)-.13)/.47))
                    dy=(target+6*max(cos(ang),0)-q[1])*fade*smooth((row+1)/3)
                    dx=max(0,(141-abs(q[0])))*smooth((1260-q[2])/75)*smooth((q[1]+104)/70)
                    if row==0 and 6<=j<=9:dx+=15
                    p[i]+=np.linalg.solve(R[i],v(np.sign(q[0])*dx,dy,0))
            for j in (0,1,2):
                for ix,(i,*_) in enumerate(m.sleeves[k][j]):
                    x,y,z=p[i]
                    a=ix*2*pi/14
                    if j==0:
                        p[i,2]+=19*max(0,cos(a))
                    p[i,0]-=np.sign(x)*[0,11,4][j]*(.81+.19*cos(a))
        # Shape the sleeve as a whole in each of its working frames.
        # This pass moves the fit near the elbow more freely than the hem.
        base=p.copy()
        blend=np.zeros((n,1))
        for k in sides:
            for j,row in enumerate(m.sleeves[k]):
                for ix,(i,*_) in enumerate(row):
                    blend[i]=.60 if j<6 else .32 if j<9 else .12
                    if j==10 and 5<=ix<=9:
                        p[i,2]-=16
                        p[i,1]-=17
        for step in range(9):
            grad=0
            for (R,d),factor in zip(frames,[.47,.39,.14]):
                posed=np.einsum('ijk,ik->ij',R,p)+d
                grad+=factor*np.einsum('ijk,ij->ik',R,avg(posed)-posed)
            p+=blend*(grad+.076*(base-p))
    m.p=list(p)
    for step in range(3):
        ws=m.w.copy()
        for k in sides:
            for j,row in enumerate(m.sleeves[k]):
                for i,*_ in row:
                    w={}
                    for ix in neighbours[i]:
                        for bone,value in ws[ix].items():w[bone]=w.get(bone,0)+value
                    m.w[i]=lerpw(ws[i],w,.68 if 1<=j<=5 else .05 if j==10 else .18)
    for k,s in sides.items():
        for ix,(i,*_) in enumerate(m.sleeves[k][-1]):
            p[i]+=s*X*gauss((ix-10.4)/3.2)*32
            p[i]+=Y*gauss((ix-7.3)/2.4)*-14
            if k=="R":p[i]+=gauss((ix-14)/1.29)*7*Z
    # Give the windward sleeve a broad curve and let the lighter one fall
    # closer to the hip. The displacement is expressed in the free cuff frame.
    main=pose('lamp')
    mapped=main.skin(m)
    for k,s in sides.items():
        R=main.d['sleeve'+k+'2'][1]
        for j,row in enumerate(m.sleeves[k]):
            for ix,(i,*_) in enumerate(row):
                x,y,z=mapped[i]
                amount=smooth((1000-z)/161)
                u=cos(2*pi*ix/len(row))
                dx=(68 if s<0 else 19)*amount*smooth((z-674)/151)
                dz=-amount*(27-17*gauss((j-8.5)/1.9))
                p[i]+=R.T@v(dx*s,0,dz)
    # Soften the ridges along the warp while retaining the turned edge.
    for step in range(3):
        old=p.copy()
        for j,row in enumerate(m.skirt):
            if j<2:continue
            ids=[a[0] for a in row]
            a=old[ids]
            around=.5*(np.roll(a,1,axis=0)+np.roll(a,-1,axis=0))
            p[ids]=mix(a,around,.21 if j<9 else .14)
            if j<9:
                def adjacent(n):
                    A=old[[q[0] for q in m.skirt[n]]]
                    return np.array([spline(A,i*len(A)/len(ids),True) for i in range(len(ids))])
                p[ids]+=((adjacent(j-1)+adjacent(j+1))*.5-a)*(.31 if j<8 else .11)
    # Let the shoulder round over, then take the weight of the hanging cloth.
    for j in [2,3]:
        for i,*_ in m.bodice[j]:
            p[i,2]+=(12 if j==2 else 19)*smooth((abs(p[i,0])-38)/78)
    for k,s in sides.items():
        for j,row in enumerate(m.sleeves[k]):
            for ix,(i,*_) in enumerate(row):
                a=2*pi*ix/len(row)
                if j<3:
                    dz=[25,13,4][j]*smooth((cos(a)+.25)/.98)
                    p[i]+=Z*dz
                if j>=5:
                    R=main.d['sleeve'+k+'2'][1]
                    z=mapped[i,2]
                    crown=smooth((1150-z)/200)*smooth((z-707)/143)
                    bend=smooth((j-4)/3)*smooth((10-j)/2)
                    dx=(34 if s<0 else 21)*crown*bend*(-sin(a)+.30)
                    p[i]+=R.T@(s*X*dx)
    # Round the inside of the windward cuff just above the lowest fold.
    mapped=main.skin(m)
    for k,s in sides.items():
        for j,row in enumerate(m.sleeves[k]):
            for ix,(i,*_) in enumerate(row):
                x,y,z=mapped[i]
                if z>1010 or j<4:continue
                u=2*pi*ix/len(row)
                inner=smooth((sin(u)+.25)/.68)
                curl=smooth((1010-z)/183)*smooth((j-4)/3)
                roll=gauss((z-752)/51)
                width=(61 if s<0 else 22)*inner*(1-.29*roll)
                dx=(width+(17 if s<0 else 6)*roll)*curl
                dz=(-14*inner+12*roll*inner-16*roll*(1-inner))*curl
                p[i]+=main.d['sleeve'+k+'2'][1].T@v(-s*dx,0,dz)
    # Carry the front-facing inside fold of each sleeve around the ribs.
    # Solve in the lamp frame so the overlap survives perspective foreshortening.
    Q=main.skin(m)
    for k,s in sides.items():
        for j,row in enumerate(m.sleeves[k][:4]):
            for n,(i,*_) in enumerate(row):
                x,y,z=Q[i]
                amount=gauss((n-[5.8,5.7,5.9,6][j])/[1.22,1.7,1.9,1.7][j])
                w=m.w[i]
                R=sum(a*main.d[b][1] for b,a in w.items())
                push=amount*v(-s*[4,38,33,12][j],-[7,23,22,8][j],0)
                p[i]+=np.linalg.solve(R,push)
        for n,dx,dy,dz in [(4,-10,-6,6),(5,-15,-4,14),(6,0,0,5)]:
            i=m.sleeves[k][1][n][0]
            p[i]+=np.linalg.solve(sum(a*main.d[b][1] for b,a in m.w[i].items()),v(s*dx,dy,dz))
