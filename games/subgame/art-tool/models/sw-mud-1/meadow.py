from mesh import *
def nest(idx,far):
    x,y,w,d,h=[(1.30,1.30,.85,.85,.35),(.75,1,.475,.725,.32),(.7,.7,.4,.4,.24)][idx]
    m=Body('nest-'+['large','middle','small'][idx],far,(x,y,h),(300,60))
    # The outer edge strays furthest at the shoulders. Keep the floor clear.
    n=15 if far else 32
    offset=idx*1.67
    aa=[-pi+tau*i/n for i in range(n+1)]
    rr=[];tex=[]
    for k,t in enumerate([0,.38,1] if far else [0,.178,.38,.653,1]):
        ring=[];uv=[]
        for j,a in enumerate(aa):
            sn,cs=sin(a),cos(a)
            drift=sin(3*a+.4+offset)*.051+sin(5*a-.5)*.028+.018*sin(9*a+offset)
            outer=1+drift*.62
            slack=(.021 if far else .006)+.013*(1+sin(4*a+offset))
            xi,yi=w*(1+slack),d*(1+slack)
            xo,yo=x*outer,y*(1+.029*sin(a*4+offset)+.014*cos(9*a))
            sw=sin(5*a+offset+.55)+.48*sin(11*a-.32)
            b=.38+.047*sw
            lift=(.045+.955*((1+cos(a-.095*sin(offset+.6)))*.5)**2.58)
            lift*=1+.066*sin(6*a+offset)+.041*sin(11*a-.6)+.021*cos(15*a-.45)
            H=lift*h
            u=lerp(0,b,t/.38) if t<=.38 else lerp(b,1,(t-.38)/.62)
            top=sin(pi*t)**1.42
            # Comb the high locks over their lower neighbours.
            theta=a+(.042*sin(4*a+.2)+.027*cos(9*a+1))*t+.043*top
            sx,sy=sin(theta),cos(theta)
            z=H*({0:0,.178:.68,.38:1,.653:.54,1:0}[t])
            if t in [.178,.653]:z+=H*.083*sin(7*a+offset+6*t)
            if j<n:ring.append(m.add(lerp(xi,xo,u)*sx,lerp(yi,yo,u)*sy,z))
            # Keep the shoulders of the oval moving at near constant texel density.
            U=(a+pi+.105*sin(2*a)*(idx==1))/tau
            W=1000 if idx!=2 else 832
            X=512+W*(U-.5)
            delta=hypot((x-w)*(t-.38),z-H)
            Y=(80 if idx==0 else 232)+delta*[147,188,181][idx]*(1 if t<.38 else -1)
            uv.append((X,Y))
        rr.append(ring);tex.append(uv)
    for i in range(len(rr)-1):m.bridge(rr[i],rr[i+1],tex[i],tex[i+1])
    m.holes=[(rr[0],w,d)]
    if not far:
        # Open a triangular patch at each lock and pull it into the wind.
        for j in range(n):
            if (j*7+idx*3)%16>=11:continue
            seg=2*n*2+j*2
            k=seg if j%2==0 else seg
            face=m.f[k];q=m.q[k]
            b=m.p[rr[2][(j+1)%n]]
            c=m.p[rr[2][j]]
            dr=(b-c).normalized()
            end=b+dr*(.05+.026*cos(j*2.46))*(1-.12*idx)
            end.z=max(b.z,c.z,end.z)+(.023+.011*(.5+.5*sin(j*1.4)))*(.39+.61*(1+cos(aa[j]))/2)
            tip=m.add(end)
            mid=tex[2][j+1]
            uv=np.array([mid[0]+11,mid[1]-7])
            m.f[k]=(face[0],face[1],tip);m.q[k]=A([q[0],q[1],uv])
            m.tri(face[1],face[2],tip,[q[1],q[2],uv])
            m.tri(face[2],face[0],tip,[q[2],q[0],uv])
    return m

def ziprings(m,outer,inner,u,v):
    a,b=len(outer),len(inner)
    i=j=0
    while i<a or j<b:
        p=i%a;q=j%b
        if (i+.5)/a<(j+.5)/b:
            m.tri(outer[p],outer[(p+1)%a],inner[q],[u[p],u[(p+1)%a],v[q]])
            i+=1
        else:
            m.tri(outer[p],inner[(q+1)%b],inner[q],[u[p],v[(q+1)%b],v[q]])
            j+=1

def mound(far):
    m=Body('mound',far,(.8,1.1,.6),(180,30))
    rings=[];maps=[]
    for n,r,z in ([(8,1,0),(5,.655,.334)] if far else [(15,1,0),(15,.836,.13),(15,.635,.311),(15,.414,.41),(12,.197,.452)]):
        ring=[];uv=[]
        for a in arc(n,.12):
            rad=r*(1+.042*sin(3*a+.74)+.026*sin(5*a-.4))
            x=.8*rad*cos(a)-.108*(1-r)
            y=1.1*rad*sin(a)+.155*(1-r)
            Z=z*(1+r*(.16*sin(a+.3)+.061*sin(3*a+.6)+.048*cos(5*a)))
            if z>.40:Z=min(.459,Z)
            ring.append(m.add(x,y,Z))
            f=1+.14*(1-r)
            uv.append((167+144*rad*cos(a)*f,532-204*rad*sin(a)*f))
        if rings:ziprings(m,rings[-1],ring,maps[-1],uv)
        else:m.cap(ring,uv)
        rings.append(ring);maps.append(uv)
    if far:
        stem=[m.add(-.11+.054*cos(a),.16+.052*sin(a),.456) for a in arc(3,.42)]
        ziprings(m,ring,stem,uv,[(166+11*cos(a),532-11*sin(a)) for a in arc(3,.42)])
        m.cap(stem,[(944,1008),(980,1008),(1000,1007)],m.add(-.078,.168,.60),(961,897))
        return m
    # Grow one stem from the off-centre square at the crown. The two leaves
    # share their basal edge. Each has a folded upper surface and a hollow keel.
    def spr(x,y,z):return m.add(-.11+x+.16*y,.15+y-.16*x,z)
    neck=[spr(a,b,.46) for a,b in [(.022,.02),(-.022,.02),(-.022,-.02),(.022,-.02)]]
    ziprings(m,ring,neck,uv,[(171,528),(163,528),(163,536),(171,536)])
    fork=[spr(a+.009,b,.528) for a,b in [(.021,.02),(-.021,.02),(-.021,-.02),(.021,-.02)]]
    m.bridge(neck,fork,[(940+16*i,1010) for i in range(5)],[(940+16*i,971) for i in range(5)])
    n0=spr(.009,.02,.546);n1=spr(.009,-.02,.546)
    for i,j,k in [(0,1,n0),(2,3,n1)]:m.tri(fork[i],fork[j],k,[(955,971),(974,971),(965,957)])
    for sign,root in [(1,[fork[0],fork[3],n1,n0]),(-1,[fork[1],fork[2],n1,n0])]:
        leaf=[spr(sign*x+.009,y,z-(.012 if sign<0 else 0)) for x,y,z in [(.062,.026,.546),(.062,-.026,.546),(.056,-.036,.577),(.056,.036,.58)]]
        a=[(948+13*i,977) for i in range(5)]
        b=[(946+13*i,937) for i in range(5)]
        tip=spr(sign*(.115 if sign>0 else .09)+.009,.012 if sign<0 else -.009,.6 if sign>0 else .585)
        m.bridge(root,leaf,a,b)
        m.cap(leaf,b,tip,(977,897))
    return m

# A blade is an open brush stroke. Measurements in millimetres, local to the
# little foot. Each row specifies foot, tip, bow at half length, basal width,
# heading of the basal edge, roll along the blade then trim coordinates (root U, point U, root V).
# Stagger the emergence and height of neighbours across the four depth planes.
_UPRIGHT = [
    (-23,-22,  25, -91,126,  -14,  9, 7,  16,  33, -8, 791,774, 982),
    ( -6,-29, 103,-153,195,  -22, 12,16,  16,  30,-36, 874,890, 996),
    ( 12,-28, 185,-127,143,  -19, 14,24,  16,  56,  5, 795,808,1002),
    ( 26,-19, 118, -60, 60,   -9,  5,10,  16,  56,-25, 787,805, 990),

    (-30, -6,  13, -34,237,  -17,  4, 7,  16, -26, 11, 804,795, 981),
    (-11,-10, 147, -46,350,  -32, 10,12,  17,  37,-12, 869,882,1004),
    (  7, -9, 215, -67,233,  -31, 12,27,  17,  60,-31, 864,878, 992),
    ( 28, -6, 305, -20,161,  -18,  8,30,  17,  61,-26, 881,870, 998),

    (-29, 10,  71,  43,268,  -22, -7, 5,  16, -39,-22, 799,787, 994),
    ( -9,  7, 220,   8,290,  -31, -7,26,  18, -29, 12, 807,796, 989),
    (  9, 11, 265,  54,201,  -26, -7,33,  16, -58, 13, 787,804,1005),
    ( 31, 14, 195,  46, 87,  -13, -4,19,  16, -68, 22, 883,857, 986),

    (-19, 25,  47, 133,189,  -13,-10,12,  16, -25, 30, 879,860,1008),
    ( -2, 27,  92,  89,261,  -21,-14,16,  17, -57,-11, 874,880,1006),
    ( 11, 31, 226, 148,180,  -18, -7,32,  17, -45, 18, 795,808,1002),
    ( 24, 28, 167,  93,121,  -15, -5,18,  16, -68,-29, 879,892, 990),
    (-33, 19,   9,  62,110,  -11,-10, 5,  16, -44,  7, 785,811, 969),
    ( 34, 25,  99,  62, 65,   -6, -4,12,  16, -69, 22, 791,774, 982),
]
_PRESSED = [
    (-21,-24, 198,-121, 40,  -12,  5,32,  16,  54, 21, 787,805, 990),
    ( -5,-30, 349,-146, 57,  -10,  7,46,  19,  65,-32, 881,870, 998),
    ( 13,-28, 347,-102, 13,   -9,  5,26,  17,  74, 34, 795,808,1002),
    ( 24,-23, 194, -85,  9,   -4,  0,14,  16,  74,  5, 791,774, 982),

    (-34, -9, 169, -44, 87,  -13,  5,30,  16,  60,-40, 799,787, 994),
    (-13,-14, 292, -61, 65,  -15,  0,45,  18,  79, 42, 864,878, 992),
    ( 10, -9, 413, -25, 34,  -13,  1,47,  19,  81, 34, 795,808,1002),
    ( 25, -4, 327, -29,  8,   -6,  4,28,  16,  78,-24, 883,857, 986),

    (-30, 15, 286,  20,106,  -19, -2,42,  17, -77, 44, 869,882,1004),
    (-14,  9, 413,  82, 64,  -18,  1,50,  19, -83,-36, 801,788, 995),
    (  7, 10, 361, 104, 17,  -11, -4,42,  17, -82, 24, 799,787, 994),
    ( 34, 12, 223,  43,  8,   -5, -2,13,  16, -76,-37, 792,775, 995),

    (-21, 25, 109,  89, 76,  -12, -9,21,  16, -62, 32, 791,774, 982),
    ( -3, 31, 244, 120, 76,  -17, -6,36,  18, -67,-27, 807,796, 989),
    ( 12, 31, 361, 145, 27,  -10,  3,43,  17, -74, 20, 865,879,1009),
    ( 28, 31, 231,  83, 15,   -7, -2,18,  16, -72,-16, 878,860,1002),
    (-32,-23,  87, -73, 51,   -9,  5,16,  16,  52, 34, 880,863, 986),
    ( 39, -7, 164, -21,  5,   -6, -1, 8,  16,  84, 30, 787,805, 990),
]

def tuft(kind,far):
    # Keep the same painted strands at distance. Adjust the bends and points
    # to carry the outline of neighbouring blades when they fall below a pixel.
    down=kind=='b'
    m=Body('tuft-'+kind,far,None,(90,14),blades=True)
    design=_PRESSED if down else _UPRIGHT
    if down:
        lod={
            1:((153,-93, 59),(346,-151, 57)),
            6:((192,-16, 57),(413, -23, 43)),
            8:(( 82, -5,102),(310,  35,107)),
           14:((158, 92, 64),(393, 152, 30)),
            2:(None,         (350, -94,  9)),
           12:(None,         (117,  90, 86))}
    else:
        lod={
            1:(( 34,-94,131),(127,-154,180)),
            5:(( 46,-12,179),(151, -43,350)),
            7:((145, -4,106),(305, -35,151)),
           14:(( 84, 97,111),(245, 147,185)),
            4:(None,         (  3, -42,229)),
           12:(None,         ( 49, 134,217))}
    offset=V((-.19 if down else -.055,0,0))
    for i in (lod if far else range(len(design))):
        x,y,X,Y,Z,ax,ay,az,width,heading,roll,u,tip_u,bottom=design[i]
        start=V((x,y,0))
        if far:
            knee,end=lod[i]
            path=[start,V(knee),V(end)] if knee else [start,V(end)]
            bottom+=4
        else:
            start*=.79
            chord=V((X,Y,Z))-start
            bow=V((ax,ay,az))
            ts=[0,.32+.042*sin(i*5),.655+.055*cos(i*4),1]
            path=[start+t*chord+4*t*(1-t)*bow for t in ts]
        steps=len(path)-1
        points=[offset+.001*p for p in path]
        seg=[b-a for a,b in zip(points,points[1:])]
        length=sum(d.length for d in seg)
        dirs=[d.normalized() for d in seg]
        # Transport a slim cross-section along the centreline, with a little
        # roll so that the broadside and end-on silhouettes both have air.
        span=V((cos(radians(heading)),sin(radians(heading)),0))
        frame=dirs[0]
        rows=[];uv=[]
        # Red/green crossover on this painted trim is at row 927.
        run=np.array([tip_u-u,(927-bottom)/.8])/length
        across=np.array([-run[1],run[0]])
        for j in range(steps):
            tangent=(dirs[j]+dirs[max(0,j-1)]).normalized()
            if j:
                span=frame.rotation_difference(tangent)@span
                span=mathutils.Quaternion(tangent,radians(roll*seg[j-1].length/length))@span
            frame=tangent
            along=sum(d.length for d in seg[:j])
            w=(.0249 if far else .001*width)*(1-along/length)**(.75 if far else 1.28)
            rows.append([m.add(points[j]+span*(s*w)) for s in [-.5,.5]])
            slant=span.dot(tangent)
            stroke=across*sqrt(1-slant**2)+run*slant
            uv.append([(u,bottom)+run*along+stroke*(s*w) for s in [-.5,.5]])
        for j in range(steps-1):
            m.quad(rows[j]+rows[j+1][::-1],uv[j]+uv[j+1][::-1],(i+j)%2)
        tip=m.add(points[-1])
        m.tri(*rows[-1],tip,uv[-1]+[(u,bottom)+run*length])
    return m

def root(far):
    m=Body('root-thick',far,(.3,(-.5,0),3),(220,40))
    # z, lateral drift, release from wall, girth
    stations=[(0,-.094,-.093,.115),(.18,-.099,-.156,.125),(.46,-.129,-.243,.146),(.86,-.09,-.31,.133),(1.19,.011,-.331,.153),(1.41,.093,-.322,.169),(1.63,.095,-.287,.157),(1.94,.027,-.225,.158),(2.34,-.06,-.227,.196),(2.72,-.081,-.194,.20),(3,-.049,-.14,.208)]
    if far: stations=[stations[i] for i in [0,2,5,8,10]]
    rings=[];maps=[]
    for j,(z,x,y,r) in enumerate(stations):
        n=8 if not far else (5 if j in (2,3) else 4)
        rr=[];uv=[]
        for i,a in enumerate(arc(n,.21*sin(z*3)+.08+(.42 if far else 0))):
            f=(1+.054*cos(i*3+z*1.42))*(1.105 if far else 1)
            X=x+r*cos(a)*f
            Y=min(-.004,y+r*sin(a)*f)
            rr.append(m.add(X,Y,z))
            uv.append((346+176*i/n,767-443*z/3))
        uv.append((522,uv[-1][1]))
        rings.append(rr);maps.append(uv)
    for j in range(len(rings)-1):
        if far:
            def unwrap(r):return r+r[:1]
            a,b=rings[j],rings[j+1];i=k=0
            while i<len(a) or k<len(b):
                low=(i+.5)/len(a)<(k+.5)/len(b)
                ids=(a[i%len(a)],b[k%len(b)],a[(i+1)%len(a)] if low else b[(k+1)%len(b)])
                m.tri(*ids,[maps[j][i],maps[j+1][k],maps[j][i+1] if low else maps[j+1][k+1]])
                if low:i+=1
                else:k+=1
        else:m.bridge(rings[j],rings[j+1],maps[j],maps[j+1],{7:[4],3:[7]}.get(j,()))
    for j in [0,-1]:
        rr=rings[j]
        m.cap(rr,[(438+130*(m.p[v].x+.03),450+130*m.p[v].y) for v in rr])
    if far:return m
    for j,i,side in [(7,4,-1),(3,7,1)]:
        a,b=rings[j],rings[j+1]
        base=[a[i],a[(i+1)%8],b[(i+1)%8],b[i]]
        p=m.center(base)
        last=base
        for k,(d,f,dz,r) in enumerate([(.104,.05,-.083,.081),(.139,.091,-.226,.061),(.16,.083,-.386,.047)]):
            if k==2 and side>0:break
            c=p+V((d*side,-f,dz))
            new=[]
            for ii,ang in enumerate(arc(4,-pi*.75)):
                # Cross-section turns downward once the lateral clears the trunk.
                e=V([side*(.6+.19*k),0,.8-.36*k]).normalized()
                q=e*cos(ang)+V([0,-side,0])*sin(ang)
                new.append(m.add(c+q*r))
            if k==0:
                choices=[]
                for s in (new,new[::-1]):
                    for n in range(4):
                        a1=s[n:]+s[:n]
                        choices.append((sum((m.p[u]-m.p[v]).length for u,v in zip(a1,last)),a1))
                _,sel=min(choices)
                order=[new.index(ix) for ix in sel]
            new=[new[ii] for ii in order]
            U=377 if side<0 else 434
            strip=lambda K:[(U+18*a,546+K*45) for a in range(5)]
            m.bridge(last,new,strip(k),strip(k+1))
            last=new
        end=m.add(p+V((.146*side,-.029,-.527)))
        m.cap(last,strip(3),end,(U+35,765))
    return m

def fine(far):
    m=Body('root-fine',far,(.4,.4,(-1.5,0)),(120,24))
    for j,(x,y,l,r,dx,dy) in enumerate([(-.35,.007,1.02,.03,-.051,.026),(-.196,-.237,.676,.024,.056,-.052),(-.097,.293,1.346,.031,-.031,.09),(.032,-.321,1.5,.029,-.047,-.09),(.188,.161,.866,.023,.082,.014),(.361,-.131,1.234,.027,.039,-.112),(.091,.34,.192,.022,-.046,-.017)]):
        if j==6 and far:break
        rings=[];maps=[]
        for k,t in enumerate(([0] if far else [0,.304,.65])):
            R=r*(1-.966*t)*(1.014 if far else 1)
            X=x+dx*t+.004*sin(6*t)*sin(j+1)
            Y=y+dy*t+.003*sin(7*t)*cos(j*3)
            ring=[m.add(X+cos(a)*R,Y+sin(a)*R,-l*t) for a in arc(3,j*1.5+k*.038)]
            mid=354+j*22
            uv=[(mid+11*i,759-272*l*(1-t)) for i in range(4)]
            if k:m.bridge(rings[-1],ring,maps[-1],uv)
            else:m.cap(ring,[(mid+6*cos(a),uv[0][1]+6*sin(a)) for a in arc(3)])
            rings.append(ring);maps.append(uv)
        tip=m.add(x+dx,y+dy,-l)
        m.cap(ring,uv,tip,(mid+13,764))
    return m
