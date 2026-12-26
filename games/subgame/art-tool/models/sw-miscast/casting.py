"""Lofted lead castings. Strips carry a cylindrical paint coordinate and an authored
longitudinal coordinate. Most stations are noncircular and not perpendicular to the spine."""
from motion import *
from collections import Counter,defaultdict
class Mesh:
    def __init__(m):
        m.xyz=[];m.weights=[];m.faces=[];m.tiles={};m.names=[]
    def vert(m,x,w):
        m.xyz.append(x);m.weights.append({w:1} if isinstance(w,str) else w)
        return len(m.xyz)-1
    def tile(m,n,w,h,style):
        assert n not in m.tiles,n
        m.tiles[n]=(w,h,style)
    def tri(m,n,vs,uv):
        m.faces.append((n,vs,uv))
    def quad(m,n,vs,uv):
        a,b,c,d=vs
        if np.linalg.norm(m.xyz[a]-m.xyz[c])>np.linalg.norm(m.xyz[b]-m.xyz[d]):
            vs=vs[1:]+vs[:1];uv=uv[1:]+uv[:1]
        m.tri(n,vs[:3],uv[:3]);m.tri(n,[vs[0],*vs[2:]],[uv[0],*uv[2:]])
    def close(m,n,ring,sz=18,tint=52):
        m.tile(n,sz,sz,('end',tint))
        t=np.arange(len(ring))*2*pi/len(ring)
        uv=np.stack([.5+.495*np.cos(t),.5+.495*np.sin(t)],axis=-1)
        i=0;j=len(ring)-1
        while j-i>=2:
            ids=[i,i+1,j] if (i+j)%2 else [i,j-1,j]
            m.tri(n,[ring[g] for g in ids],uv[ids])
            if ids[1]==i+1:i+=1
            else:j-=1
    def tube(m,n,rings,V,w,h,style,skip=set(),cap=(18,18),end=(41,66)):
        m.tile(n,w,h,style)
        N=len(rings[0])
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            for j in range(N):
                if (i,j) in skip:continue
                k=(j+1)%N;u0=j/N;u1=(j+1)/N;y=V[i];z=V[i+1]
                m.quad(n,[a[j],a[k],b[k],b[j]],[(u0,y),(u1,y),(u1,z),(u0,z)])
        for i,r in enumerate([rings[0],rings[-1]]):
            if cap[i]:m.close(n+str(i),r,cap[i],end[i])
    def orient(m):
        # Propagate winding through the continuous skin, then use signed volume per casting.
        edges=defaultdict(list)
        for i,(n,f,uv) in enumerate(m.faces):
            for j,a in enumerate(f):
                b=f[j-1];edges[tuple(sorted((a,b)))].append((i,a<b))
        links=defaultdict(list)
        for e,p in edges.items():
            assert len(p)==2,(e,p)
            (i,r),(j,s)=p
            links[i].append((j,r==s));links[j].append((i,r==s))
        rev={};pts=np.array(m.xyz)
        for i in range(len(m.faces)):
            if i in rev:continue
            q=[i];rev[i]=False
            for j in q:
                for h,b in links[j]:
                    if h not in rev:rev[h]=rev[j]^b;q.append(h)
                    else:assert rev[h]==rev[j]^b
            a,b,c=pts[[m.faces[j][1] for j in q]].transpose(1,0,2)
            vol=np.sum(np.einsum('ij,ij->i',np.cross(b,c),a)*np.array([1-2*rev[j] for j in q]))
            m.names.append((m.faces[i][0],len(q)))
            for j in q:
                if rev[j]^(vol<0):
                    n,f,uv=m.faces[j];m.faces[j]=(n,f[::-1],uv[::-1])
def angles(N,off=0):return np.arange(N)*2*pi/N+off
def soft(a,p=.55):return np.sign(a)*abs(a)**p

def mantle(m,n,rr,V,U,w,h,style,skip=()):
    m.tile(n,w,h,style)
    for i,(a,b) in enumerate(zip(rr,rr[1:])):
        for j in range(len(a)):
            if (i,j) in skip:continue
            k=(j+1)%len(a)
            m.quad(n,[a[j],b[j],b[k],a[k]],[(U[j],V[i]),(U[j],V[i+1]),(U[j+1],V[i+1]),(U[j+1],V[i])])

def frame(m):
    # All four lengths share the same moulding. Measure u around the rebate
    # from the rear arris, v from the top of a stile or the left end of a rail.
    profile=[(71,24),(78,17),(78,-18),(72,-24),(13,-24),(0,-15),(0,14),(12,24)]
    U=np.array([0,10,45,54,113,129,158,174,233])/233.
    for n,s,side in [('barT',1,0),('barB',-1,0),('barL',-1,1),('barR',1,1)]:
        if side:
            if s<0:stations=[0,152,189,618,653,800]
            else:stations=[0,414,451,800]
        elif s>0:stations=[0,600]
        else:stations=[0,56,108,207,246,287,331,375,416,492,544,600]
        rr=[]
        for i,t in enumerate(stations):
            row=[]
            for j,(u,y) in enumerate(profile):
                # The mitred corner facings travel with the rails. Each
                # stile butts against a horizontal sliding joint below them.
                if side:
                    x=s*(224+u)
                    z=-343.5
                    if not i:z=349.8
                    if i and i<len(stations)-1:z=400-t
                else:
                    z=s*(350+u)+(7 if s>0 else 0)
                    x=(-302 if not i else (302 if t==600 else t-300))
                df=sin(pi*t/stations[-1])
                e=(1.4*sin(t*.035+s)+.9*cos(t*.12+j*.52))*df
                row.append(m.vert(Z+v(x+e*side,y+1.28*sin(t*.021+u*.002)*df,z+e*(1-side))*.001,n))
            rr.append(row)
        V=np.array(stations)/stations[-1]
        skip=set()
        if n=='barB':skip={(i,1) for i in (3,5,7)}|{(1,2),(9,2)}
        if n=='barL':skip={(i,1) for i in (1,3)}
        if n=='barR':skip={(1,5)}
        mantle(m,n,rr,V,U,174,525 if side else 408,('frame',n),skip)
        for j in [0,-1]:
            if n=='barT':
                sign=-1 if j==0 else 1
                out=[m.vert(Z+.001*v(sign*(318 if j==0 else 314),.82*y,363+u*.47),n) for u,y in profile]
                m.tube('pin'+str(j),[rr[j],out],[0,1],79,28,('hinge',),cap=(0,22),end=(105,93))
            else:m.close(n+'end'+str(j),rr[j],28,86 if side else 101)
        for i,j in sorted(skip):
            # Integral drips, hinge knuckles, and a bent window catch.
            root=[rr[i][j],rr[i+1][j],rr[i+1][j+1],rr[i][j+1]]
            c=np.mean([m.xyz[id] for id in root],0)
            rows=[root]
            if n=='barB' and j==2:
                for l,w,y in [(12,28,-48),(35,19,-71)]:
                    rows.append([m.vert(v(c[0]+a*w*.001,(y+8*b)*.001,.572-l*.001),n) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]])
                tag='shoe'
            elif n=='barB':
                drop={3:59,5:102,7:33}[i]
                for l,w,dx in [(11,11,0),(drop*.69,6,2),(drop*.88,9,4),(drop,6.5,3)]:
                    rows.append([m.vert(c+.001*v(a*w+dx,b*w,-l),n) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]])
                tag='drip'
            elif n=='barL':
                for z,w,y in [(9,17,0),(24,14,-1)]:
                    rows.append([m.vert(c+.001*v(-z,y+w*a,w*1.24*b),n) for a,b in [(1,1),(1,-1),(-1,-1),(-1,1)]])
                tag='hinge'
            else:
                for x,y,z,w,h in [(18,-6,0,13,14),(50,-11,-1,9,10),(67,-12,-4,13,14),(77,-12,-6,10,9)]:
                    rows.append([m.vert(c+.001*v(-x,y+w*a,z+h*b),n) for a,b in [(-1,1),(-1,-1),(1,-1),(1,1)]])
                tag='catch'
            m.tube(tag+str(i),rows,np.linspace(0,1,len(rows)),56,69,(tag,),cap=(0,12),end=(42,139))
    for k,s in SIDES.items():
        rr=[]
        for i,(x,h) in enumerate([(216,21),(70 if s<0 else 91,20),(32 if s<0 else 54,17)]):
            row=[]
            for j,(u,y) in enumerate([(1,11),(.74,18),(-.73,18),(-1,10),(-1,-10),(-.71,-18),(.72,-18),(1,-11)]):
                p=x+([13,-8,9,-9,11,-3,7,-10][j] if i==2 else 0)
                row.append(m.vert(Z+.001*v(s*p,y,-154+u*h+(216-x)*s*.025),'cross'))
            rr.append(row)
        m.tube('snap'+k,rr,[0,.76,1],94,125,('snap',s),cap=(14,23),end=(67,152))

def legs(m):
    for k,s in SIDES.items():
        n='leg'+k;h='shin'+k
        sections=[(.003,17),(.025,41),(.065,42),(.079,28),(.085,48),(.096,48),(.104,32),(.128,24),(.157,31),(.195,49),(.221,46),(.253,27),(L,23),
                 (L+.055,36),(L+.068,37),(L+.078,27),(L+.091,28),(L+.122,27),(L+.144,26),(L+.176,26),(L+.244,24),(L+.254,51),(L+.266,68),(L+.278,61),(L+S,39)]
        rr=[]
        for i,(d,r) in enumerate(sections):
            w=n if d<L else h
            if d==L:w={n:.53,h:.47}
            ctr=at(n,d) if d<L else at(h,d-L)
            R=bind[n][1] if d<L else bind[h][1]
            if d==L:R=(bind[n][1]+bind[h][1])*.52
            a=angles(8,pi/8)
            p=.21 if i in [1,2] else (.56 if i==3 else 1.)
            row=[]
            for j,t in enumerate(a):
                radius=r*(1+.021*sin(3*t+.74*i))
                row.append(m.vert(ctr+.001*R@v(s*radius*soft(cos(t),p),0,radius*soft(sin(t),p)+(28 if i>=21 else 0)),w))
            rr.append(row)
        # A snapped dowel grows out of an open mortise in the turning.
        j=16 if s<0 else 18
        V=[d/(L+S) for d,r in sections]
        m.tube(n,rr,V,203,484,('spindle',s),skip={(j,a) for a in (2,3,4)},cap=(22,39),end=(77,104))
        base=[rr[j][q] for q in (2,3,4,5)]+[rr[j+1][q] for q in (5,4,3,2)]
        c=np.mean([m.xyz[i] for i in base],0)
        rings=[base]
        for i,(l,r) in enumerate([(.026,.014),(.114 if s<0 else .141,.013)]):
            ring=[]
            for a,t in enumerate(angles(8,pi/8)):
                ln=l+([.005,-.006,.011,-.004,-.007,.009,.004,-.009][a] if i==1 else 0.)
                ring.append(m.vert(c+v(-s*ln,r*cos(t),.70*r*sin(t)+(.004 if s<0 else -.004)*l/.15),h))
            rings.append(ring)
        m.tube('rung'+k,rings,[0,.285,1],72,114,('rung',s),cap=(0,16),end=(61,116))

def kettle(m):
    # A rolled dome, half belly, returned spout and a drooping swing handle.
    # The latter two grow from holes in the turning. All one watertight surface.
    rr=[];center=v(.027,.111,1.454);R=ry(9)@rx(-8)
    sections=[(-.033,.143),(-.011,.208),(.036,.243),(.087,.242),(.116,.208),(.124,.227),(.144,.225),(.151,.195),(.186,.149),(.201,.060),(.231,.048),(.241,.067),(.263,.060),(.269,.039)]
    for i,(z,r) in enumerate(sections):
        row=[]
        for j,t in enumerate(angles(12)):
            p=center+R@v(r*cos(t),r*(.804 if sin(t)>0 else 1.000)*sin(t),z+.003*sin(3*t))
            if i<3:
                p[2]=max(1.451+.061*max(0.,p[0])+.0155*i,p[2])
            row.append(None if (i,j)==(2,7) else m.vert(p,'spout'))
        rr.append(row)
    m.tube('lid',rr,[0,.108,.192,.273,.341,.375,.417,.466,.568,.715,.766,.807,.872,1],510,246,('lid',),
           skip={(i,j) for i in [1,2] for j in [6,7]}|{(3,0),(3,5)},cap=(86,52),end=(92,160))
    base=[rr[1][7],rr[1][6],rr[2][6],rr[3][6],rr[3][7],rr[3][8],rr[2][8],rr[1][8]]
    # Mouth at the same extremity as the approved casting. Cut the lip on a bias.
    centers=np.array([(-.204,.017,.529),(-.255,.025,.539),(-.303,.044,.577),(-.337,.063,.643),(-.375,.06,.691),(-.437,.039,.7228),(-.482,.017,.710),(-.496,.008,.708)])
    rings=[base]
    for i,r in enumerate([.073,.063,.053,.045,.042,.047,.064,.061,.045,.033]):
        j=min(i,7)
        d=unit(centers[min(j+1,7)]-centers[max(j-1,0)])
        if i==0:d=unit(v(-1,-.34,.045))
        if i>=6:d=unit(v(-.77,-.53,.36))
        a=unit(-Z+d*d[2]);b=unit(np.cross(d,a))
        ctr=centers[j] if i<9 else centers[7]-.036*d
        ring=[m.vert(Z+ctr+r*(a*cos(t)-b*sin(t)),'spout') for t in angles(8)]
        rings.append(ring)
    m.tube('ewer',rings,[0,.105,.217,.331,.493,.659,.77,.822,.857,.897,1],222,297,('spout',),cap=(0,18),end=(65,21))
    # The bail hangs low behind the lid. A slender iron arch open in silhouette.
    def end(j):return [rr[3][j],rr[4][j],rr[4][j+1],rr[3][j+1]]
    row=end(0);other=end(5)
    start,finish=[np.mean([m.xyz[q] for q in a],axis=0) for a in [row,other]]
    through=np.array([start,start+v(.055,.012,.004),v(.336,.227,1.463),v(.327,.277,1.387),v(.273,.312,1.356),v(.188,.325,1.341),v(.085,.327,1.353),v(-.044,.301,1.381),v(-.157,.27,1.427),v(-.255,.232,1.516),finish+v(-.062,.011,.005),finish])
    handle=[row]
    for i,p in enumerate(through[1:-1],1):
        d=unit(through[i+1]-through[i-1]);b=unit(Y-d*d[1]);a=np.cross(d,b)
        h=.017 if i in [1,len(through)-2] else .012
        handle.append([m.vert(p+h*(x*a+y*b),'spout') for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
    handle.append(other[::-1])
    m.tube('bail',handle,np.linspace(0,1,len(handle)),68,403,('bail',),cap=(0,0))

def fans(m):
    for k,s in SIDES.items():
        n='arm'+k;g='fore'+k;h='tip'+k
        def limb(d,x,y):
            j,l=(n,0) if d<=A else ((g,A) if d<=A+F else (h,A+F))
            w=j
            if abs(d-A)<.005:w={n:.5,g:.5}
            if abs(d-A-F)<.004:w={g:.5,h:.5}
            return m.vert(at(j,d-l,s*x,y),w)
        # d along bone, half-width. The inner and outer facets of each
        # rib are cut open only where the stays and fabric actually attach.
        path=[(0,.017),(.038,.023),(.059,.014),(.218,.014),(.292,.014),(.355,.014),(.39,.014),(.456,.014),(.529,.014),(.617,.014),(A,.023),(.712,.014),(.738,.014),(.782,.014),(.85,.014),(.931,.014),(.996,.014),(1.064,.014),(1.112,.014),(1.158,.014),(1.197,.014),(1.24,.014),(A+F,.021),(1.301,.013),(1.388,.010),(1.399,.018),(1.416,.023),(1.433,.018),(A+F+T,.008)]
        q=[(1,1),(-1,1),(-1,-1),(1,-1)]
        rings=[]
        for i,(d,r) in enumerate(path):
            offset=([.014,.027,.021][i] if i<3 and s<0 else (.015 if i<2 else 0.))
            row=[limb(d,r*x+offset,r*y) for x,y in q]
            if i>=24: # rolled button
                for a,(x,y) in zip(row,q):
                    m.xyz[a]=at(h,d-A-F-(.0012 if i==28 else 0.),s*(r*(x+y)*.635-.0163),r*(y-x)*.635)
            rings.append(row)
        panels=[(13 if s<0 else 12,20 if s<0 else 19)]
        if s<0:panels.append((3,8))
        skip={(0,3),(5,3)}|{(i,1) for a,b in panels for i in range(a,b)}
        V=[t/(A+F+T) for t,r in path]
        m.tube(n,rings,V,63,593,('rib',s),skip=skip,cap=(17,13),end=(131,106))
        def port(i):return [rings[i][3],rings[i+1][3],rings[i+1][0],rings[i][0]]
        # The outer stay maintains the span through the change of form.
        coords=[(.025,.067,.012),(.352,.125,.013),(.639,.166,.014),(A,.16555,.016),(1.072,.1326 if s<0 else .121,.011),(1.123,.116 if s<0 else .110,.011),(1.25,.074,.009),(1.265,.071,.018),(1.285,.065,.011)]
        strips=[port(0)]
        for i,(d,x,w) in enumerate(coords):
            if i==0:strips.append([limb(d-a*w,x,-.004+b*w) for a,b in q[::-1]])
            else:strips.append([limb(d,x+a*w,-.011-.047*d+b*w+(.0048 if d>1.23 else (-.0177 if s<0 and d>1 else 0.))) for a,b in q[::-1]])
        m.tube('stay'+k,strips,[0]+[d/1.30 for d,x,r in coords],52,428,('stay',s),skip={(3,1)},cap=(0,11))
        support=[port(5),[strips[3][1],strips[4][1],strips[4][2],strips[3][2]]]
        m.tube('brace'+k,support,[0,1],51,134,('brace',s),cap=(0,0))
        # Loosely hanging remnants. Cut one edge into blunt tears, with
        # a folded lip and a changing camber across the back of each rag.
        for first,last in panels:
            small=first<10
            if small:
                pts=[(.31,.06),(.517,.152),(.57,.156),(.526,.118),(.573,.104),(.601,.067)]
            elif s<0:
                pts=[(.857,.113),(.999,.186),(1.119,.209),(1.195,.192),(1.161,.146),(1.248,.127),(1.258,.098),(1.226,.062)]
            else:
                pts=[(.835,.067),(.938,.109),(.98,.126),(1.085,.131),(1.106,.123),(1.104,.095),(1.217,.093),(1.232,.061)]
            rows=[]
            for i,(d,w) in enumerate(pts):
                j=first+i
                t,r=path[j]
                mid=.5*(t+d)
                fold=.021*sin(2.84*i+.52)+.012
                edge=.017*sin(i*1.29+s)+.4*w
                rows.append([rings[j][1],limb(mid,-.48*w-r*.59,fold+.011),limb(d,-w,edge+.009),limb(d,-w,edge-.009),limb(mid,-.48*w-r*.59,fold-.011),rings[j][2]])
            tag='web'+k+str(first)
            m.tile(tag,155 if small else 235,186 if small else 313,('web',s,small))
            U=[0,.21,.477,.523,.79,1]
            for i,(a,b) in enumerate(zip(rows,rows[1:])):
                for j in range(5):
                    u0,u1=U[j:j+2]
                    y=i/(last-first);z=(i+1)/(last-first)
                    vs=[a[j],b[j],b[j+1],a[j+1]]
                    uv=[(u0,y),(u0,z),(u1,z),(u1,y)]
                    if j>=3:vs=vs[1:]+vs[:1];uv=uv[1:]+uv[:1]
                    m.tri(tag,vs[:3],uv[:3]);m.tri(tag,[vs[0],*vs[2:]],[uv[0],*uv[2:]])
            for i in [0,-1]:m.close(tag+'e'+str(i),rows[i],14,94)

def jewel(m,g):
    r=[]
    for d,w in [(0,.009),(.27,.009),(.294,.015)]:
        r.append([m.vert(at('seed',d,w*cos(t),w*sin(t)),'seed') for t in angles(4,pi/4)])
    m.tube('cord',r,[0,.90,1],27,150,('cord',),cap=(12,12))
    rings=[]
    for j,(d,w) in enumerate([(.295,.012),(.333,.032),(.374,.059),(.407,.063),(.434,.043),(.448,.021)]):
        rings.append([g.vert(at('seed',d,w*cos(t)+.004*sin(j),w*sin(t)),'seed') for t in angles(7,j*.16)])
    g.tube('milk',rings,[0,.21,.48,.69,.89,1],116,108,('milk',),cap=(14,23),end=(212,246))
def model():
    m=Mesh();g=Mesh()
    frame(m);kettle(m);legs(m);fans(m);jewel(m,g)
    m.orient();g.orient()
    return m,g
if __name__=='__main__':
    for m in model():
        print(len(m.faces),m.names,sum((w+10)*(h+10) for w,h,st in m.tiles.values()))
