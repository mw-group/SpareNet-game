"""Split leather apron. Measurements in millimetres in rest space."""
from tailor import chart, side, blend, mix, clamp, np, sin, cos, pi

belt=1020
bottom=413
def lap(m,g,name,rows):
    # Separate left and right leaves at an inward folded pleat. The long return is
    # the underlap. The sewn upper edge shares the yoke's actual waist vertices.
    for s in [-1,1]:
        outer=s<0
        seam=rows[-1][9]
        if outer:
            a=rows[-1][9::-1]
        else:
            fold=m.p[seam].copy()
            fold[1]-=g*15
            a=[m.pt(fold+[-60,0,0],m.w[seam]), m.pt(fold+[-30,0,0],m.w[seam])]+rows[-1][9:]
        A=[a]
        # The outer arris turns softly towards the sides. Keep the front flat
        # across each thigh; just one broad bend over the knee.
        Z=[1020,944,862,778,675,573,516,457,413]
        for k,z in enumerate(Z[1:]):
            width=[170,172,174,175,175,174,172,169][k]
            y=([127,122,114,114,114,112,107,102] if g<0 else
               [122,123,112,108,99,96,98,104])[k]
            b=[]
            for j in range(10):
                t=j/9
                x=mix(-30,width,t)
                r=x/width
                Y=y-15*max(0,r)**4+(1.6*sin(6*r+g)+1.3*sin(k*.59+s))
                if g>0 and s>0:
                    Y-=clamp((x-38)/57)*[12,4.5,0,0,0,0,0,0][k]
                Y+=clamp((92-x)/56)*(6.5 if outer else -6.5)
                inner=clamp((79-x)/100)
                if g>0:Y+=inner*[7,9,1,0,0,0,0,0][k]
                zz=z+(sin(4*r+s)*2.4+2*s)*clamp((1020-z)/390)
                if k==7:
                    zz+=max(0,t-.83)*78
                    x-=max(0,t-.88)*83
                leg='leg'+side(s);shin='shin'+side(s)
                cross=0
                if g<0:
                    hip=[.58,.24,.08,.012,0,0,0,0][k]
                    skirt=[.23,.18,.082,.042,.025,.018,.014,.012][k]+inner*[.125,.21,.099,.05,.015,0,0,0][k]
                else:
                    hip=[.085,.065,.032,0,0,0,0,0][k]
                    # At the centre, the turned edge takes some weight from
                    # the other leg, so it clears a crossing thigh in a side-step.
                    skirt=mix([.76,.385,.094,.051,.025,.012,.011,.012][k],
                              [.81,.484,.066,.04,.025,.04,.033,.028][k],inner)
                    cross=inner*[.085,.39,.42,.1,.01,0,0,0][k]
                shinpart=([0,0,0,0,.14,.52,.903,.985] if g<0 else [0,0,0,.09,.36,.552,.744,.902])[k]
                thigh=1-hip-skirt-shinpart
                # One apron, not two trouser legs: towards the middle both legs carry the leather alike, so it hangs between them.
                own=.5+.5*max(-1,min(1,x/74)) if g<0 else 1  # the back keeps to its thigh, or a leg swung behind comes through
                if shinpart and g<0:hip=skirt=0
                thigh=1-hip-skirt-shinpart
                if own<1:
                    w={'hips':hip,'skirtF' if g<0 else 'skirtB':skirt,leg:thigh*own,'leg'+side(-s):thigh*(1-own),shin:shinpart*own,'shin'+side(-s):shinpart*(1-own)}
                else:w={'hips':hip,'skirtF' if g<0 else 'skirtB':skirt,leg:thigh-cross,shin:shinpart,'leg'+side(-s):cross}
                b.append(m.pt([s*x,Y*g,zz],w))
            key=chart('lap'+name+side(s),95 if g<0 else 104,265 if g<0 else 289)
            for i in range(9):
                ids=[a[i],a[i+1],b[i+1],b[i]]
                coords=[]
                for id in ids:
                    X,Y,Zz=m.p[id]
                    coords.append((clamp((X*s+30)/205),clamp((1020-Zz)/612)))
                m.face(ids,coords,key,s*g<0)
            a=b;A.append(a)
        # Narrow dark, turned edge and inset lining at the outside split
        edge=chart('edge'+name+side(s),12,223)
        a=[row[-1] for row in A]
        b=[]
        for j,id in enumerate(a):
            p=m.p[id]+[s*(-4 if j else 0),-g*16,0]
            b.append(m.pt(p,m.w[id]))
        m.strip(a,b,edge,0,1,s*g>0,U=[(1390-z)/977 for z in Z])
        rows0=b
        a=b;b=[]
        for j,id in enumerate(a):
            p=m.p[id]+[-s*5,-g*12,3]
            b.append(m.pt(p,m.w[id]))
        m.strip(a,b,chart('facing'+side(s)+str(g),110,10),0,1,g*s>0,U=[(1020-z)/607 for z in Z])
        if not outer:
            # Cloth return at the head of the split, inside the top flap
            m.face([A[0][0],A[0][1],rows[-1][8]],[(0,0),(.5,0),(.5,1)],chart('pleat'+name,25,10),g>0)
            m.face([A[0][1],seam,rows[-1][8]],[(.5,0),(1,1),(.5,1)],'pleat'+name,g>0)
            m.face([A[0][0],rows[-1][8],rows[-1][7]],[(0,0),(.5,1),(0,1)],'pleat'+name,g>0)
        # Lining folds from the inside edge under the leather. It only rolls
        # down on the underleaf so the overlap stays clear.
        if not outer:
            a=[row[0] for row in A]
            b=[]
            for j,id in enumerate(a):
                p=m.p[id]+[14,-g*(9 if j<4 else 17),4]
                b.append(m.pt(p,m.w[id]))
            m.strip(a,b,chart('lining'+name,130,11),0,1,g>0,U=[(1020-z)/607 for z in Z])

            a=b[2:]
            b=[]
            for j,id in enumerate(a):
                p=m.p[id]+[23,-g*(0 if j==0 else 9),-6]
                w=m.w[id].copy()
                # The tucked cloth responds to the skirt bone
                bone=30 if g<0 else 31
                extra=[.015,.034,.025,.024,.019,.013,.01][j]
                if g>0:w*=1-extra;w[bone]+=extra  # in front it goes with the leather it is sewn to
                b.append(m.pt(p,w))
            m.strip(a,b,chart('gusset'+name,98,11),0,1,g>0,U=[(862-z)/449 for z in Z[2:]])
