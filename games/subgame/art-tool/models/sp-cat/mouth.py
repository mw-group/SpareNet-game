"""Lip rails, inner cheeks, palate and tongue. All sizes here are in 2 mm units.
The loops turn back on themselves at the throat, forming the mobile tongue
without a separate shell, a second surface under it or a cut in the chin."""
def facew(x,j):
    # Distribute motion out from the dimple without tugging on the nose,
    # tear lines or eye aperture. Equal falloff on both lips at rest.
    profile={
        2:(0,0,.03,.085,.075,.015,0),
        3:(0,0,.12,.34,.29,.08,0),
        4:(0,0,.105,.425,1,.38,.038),
        5:(0,0,.105,.425,1,.38,.038),
        6:(0,0,.06,.27,.84,.285,.024),
        7:(0,0,0,.08,.315,.096,0),
    }
    a=abs(x)
    pull=profile[j][a] if j in profile and a<7 else 0
    chin={
        1:(.40,.38,.33,.24,.14,.055,0),
        2:(.84,.82,.71,.52,.295,.105,0),
        3:(.925,.88,.745,.52,.26,.09,0),
        4:(1,.875,.78,.575,0,0,0)
    }
    jaw=chin[j][a] if j in chin and a<7 else 0
    return rigw(x,jaw,pull)
def rigw(x,jaw,pull):
    return {'head':max(0,1-jaw-pull),'jaw':jaw,'mouth.L' if x>0 else 'mouth.R':pull}

def muzzle():
    # Add samples at the cupid's bow and the turn of each corner. The two
    # rails meet at one vertex per dimple. Keep the old face UV landmarks.
    for i in range(-3,4):
        for j in [4,5]:
            idx=front[j][i+12]
            x,y,z=V[idx]
            V[idx]=x,y+(.21 if j==4 else .22),lip(x)+(-1 if j==4 else 1)*(.014 if abs(i)<=2 else .72)
    lower,upper=[],[]
    svals=[-4,-3.55,-3,-2,-1,-.49,0,.49,1,2,3,3.55,4]
    for j,rail in [(4,lower),(5,upper)]:
        for u in svals:
            if int(u)==u:
                rail.append(front[j][12+int(u)])
                continue
            side=1 if u>0 else -1
            k=int(abs(u))
            t=abs(u)-k
            a,b=[P(front[j][12+side*h]) for h in (k,k+1)]
            point=a.lerp(b,t)
            point.y-=.64
            if k==3:
                point.z-=1.05
                weights=rigw(side,.29 if j==4 else 0,.71)
            else:
                point.z-=.1
                weights=wt('head','jaw',.943 if j==4 else 0)
            rail.append(v(point,weights))
        other=j-1 if j==4 else j+1
        def emit(elems):
            poly('face',[idx for idx,_,_ in elems],[((12+u)/24,fy[y]) for _,u,y in elems])
        for i in range(-4,4):
            a=(front[other][i+12],i,other)
            b=(front[other][i+13],i+1,other)
            seg=[(idx,u,j) for u,idx in zip(svals,rail) if i<=u<=i+1]
            if j==4 and i in (-4,3):
                # Run the diagonal towards the dimple to keep the cheek
                # behind the corner when it is pulled below the muzzle.
                if i==3:a,b,seg=b,a,seg[::-1]
                emit([a,b,seg[0]])
                emit([b,seg[1],seg[0]])
                emit([b,seg[2],seg[1]])
            elif len(seg)==3:
                emit([a,b,seg[1]])
                emit([a,seg[1],seg[0]])
                emit([b,seg[2],seg[1]])
            else:emit([a,b,seg[-1],seg[0]])
    # Wrap UV seam underneath. Start at the lower lip centre, travel up
    # the left side of the character, then over the arch of the upper lip.
    portal=lower[6:]+upper[11:0:-1]+lower[:6]
    assert len(set(portal))==24
    cheeks=[];throat=[]
    for i in range(20):
        a=i*pi/10
        s,c=sin(a),cos(a)
        x=43*s
        z=403.6+1.3*s-15.2*c
        y=-149+16*s*s
        strength=abs(s)**4 if abs(s)>.45 else 0
        # The pillars follow the mouth corners less and less towards the back.
        pull=.57*strength
        jaw=(1-pull)*.875*sc(.54+.56*c)
        cheeks.append(v((x,y,z),rigw(x,jaw,pull)))
    for i in range(16):
        a=i*pi/8
        s,c=sin(a),cos(a)
        x=35*s
        throat.append(v((x,-113+5*s*s,404-21*c),wt('head','jaw',.81*sc(.6+.51*c))))
    # A rounded, slightly dished blade. Progressively increasing translation
    # weights allow a single bone both to extend it and to curl the free end.
    blade=[]
    for j,(depth,halfwidth,height,rise,control) in enumerate([
        (112,17.5,7.8,397,0),
        (126,18,7.6,399,.08),
        (139,18,7.5,400.5,.41),
        (145.5,18,7.6,401,.90),
        (151.5,15.9,6.6,401.5,.98),
        (156,9.5,4.2,401.6,1),
    ]):
        ring=[]
        for i in range(12):
            a=i*pi/6
            x=halfwidth*sin(a)
            y=-depth
            z=rise-height*cos(a)-1.35*max(0,-cos(a))**18
            w={'jaw':(1-control)*(.69+.015*j/4),'head':(1-control)*(.31-.015*j/4),'tongue':control}
            ring.append(v((x,y,z),w))
        blade.append(ring)
    strip('mouth',[portal,cheeks,throat,blade[0]],[0,.34,.80,1])
    strip('tongue',blade,[0,.18,.39,.61,.786,.91])
    cap('tongue',blade[-1],v((0,-157.9,401.5),'tongue'),.91,1)
