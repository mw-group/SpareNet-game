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
def frame(m):
    # Arch and sill. Width, upper contour, lower contour, projection.
    for n,profile in [
      ('barT',[(-320,412,359,40),(-302,445,330,77),(-254,461,316,94),(-189,442,318,77),(-138,456,367,70),(-86,503,347,78),(0,486,355,80),(59,461,381,70),(100,448,357,74),(157,432,366,70),(191,413,318,82),(246,425,316,93),(300,420,329,77),(319,400,357,41)]),
      ('barB',[(-311,-347,-413,50),(-283,-317,-451,91),(-237,-315,-454,88),(-187,-316,-446,75),(-42,-360,-414,57),(147,-340,-431,67),(193,-317,-447,74),(245,-316,-454,91),(289,-320,-446,82),(307,-350,-414,45)])]:
        rr=[];vv=[]
        for x,t,b,d in profile:
            ring=[]
            for a in angles(8,pi/8):
                c=soft(cos(a),.38);e=soft(sin(a),.49)
                z=(b+t)*.5+(t-b)*.5*c
                y=e*d+3*sin(x/86)+3*c
                ring.append(m.vert(Z+v(x,y,z)*.001,n))
            rr.append(ring);vv.append((x-profile[0][0])/(profile[-1][0]-profile[0][0]))
        m.tube(n,rr,vv,254,330 if n=='barT' else 270,('rail',n),cap=(40,36),end=(85,69))
    for k,s in SIDES.items():
        n='bar'+k
        rings=[];V=[]
        for z,x,w,d in [(316,237,49,70),(286,234,61,76),(230,229,44,59),(-84,225,43,53),(-170,221,47,62),(-241,223,46,55),(-282,233,65,77),(-314,237,52,69)]:
            ring=[]
            for a in angles(8,pi/8):
                u=soft(cos(a));e=soft(sin(a))
                ring.append(m.vert(Z+v(s*(x+w*u+5*sin(.015*z+s)),d*e+4*sin(z/92+s),z)*.001,n))
            rings.append(ring);V.append((316-z)/630)
        m.tube(n,rings,V,184,345,('stile',s),cap=(20,20))
        # Snapped glazing bar
        rings=[]
        for j,(x,w,d,z) in enumerate([(169,30,33,-164),(148,40,39,-168),(55,28,26,-158),(35,19,18,-159)]):
            r=[]
            for i,a in enumerate(angles(6)):
                xx=x+([10,-9,11,-19,12,-3][i] if j==3 else 0)
                r.append(m.vert(Z+.001*v(s*xx,d*sin(a),z+w*cos(a)+s*(x-153)*.15),'cross'))
            rings.append(r)
        m.tube('snap'+k,rings,[0,.14,.82,1],105,86,('snap',s),cap=(12,20),end=(28,119))
def kettle(m):
    # Deep returned lip and ink well. Rings turn over into the mouth.
    profiles=[(-.232,.097,.382,.063),(-.237,.163,.39,.064),(-.278,.197,.429,.064),(-.341,.171,.484,.059),(-.372,.145,.552,.059),(-.392,.109,.624,.052),(-.437,.078,.677,.054),(-.477,.043,.692,.061),(-.496,.021,.695,.078),(-.511,.006,.697,.078),(-.515,.002,.697,.058),(-.484,.032,.694,.043),(-.452,.056,.684,.035)]
    centers=np.array([i[:3] for i in profiles])
    rr=[]
    for i,(*c,r) in enumerate(profiles):
        d=unit(centers[min(i+1,9)]-centers[min(8,max(0,i-1))])
        if i<1:d=Y
        a=unit(np.cross(d,Y)) if i>=2 else Z
        # Project a common outside direction into each section
        a=unit(np.cross(d,unit(v(-.08,1,.12)))) if i>=2 else -Z
        if i==1:a=unit(-Z+d*d[2])
        if i==2:a=unit(-Z-.35*X-d*(d@(-Z-.35*X)))
        b=np.cross(d,a)
        rr.append([m.vert(Z+c+r*(a*cos(t)*(1.06 if i>6 else 1)+b*sin(t)),'spout') for t in angles(8)])
    m.tube('ewer',rr,[0,.069,.157,.255,.390,.554,.692,.766,.813,.848,.882,.945,1],242,300,('spout',),cap=(40,22),end=(27,12))
    # One continuous foot, flange, dome, stem and button
    rr=[];center=v(.034,.119,1.519);R=ry(15)@rx(-19)
    for z,r in [(-.049,.148),(-.032,.209),(-.024,.27),(.003,.271),(.006,.216),(.032,.204),(.072,.151),(.087,.079),(.092,.046),(.13,.042),(.142,.069),(.173,.067),(.188,.048)]:
        rr.append([m.vert(center+R@v(r*cos(t),r*.92*sin(t),z+.005*sin(3*t)),'spout') for t in angles(11)])
    m.tube('lid',rr,[0,.088,.206,.265,.381,.45,.594,.716,.771,.819,.865,.94,1],495,230,('lid',),cap=(75,56),end=(51,155))
def legs(m):
    for k,s in SIDES.items():
        # Turned on a crooked lathe. Shallow valleys between arrises at the foot.
        n='leg'+k;h='shin'+k
        sections=[(.009,18),(.028,40),(.061,51),(.095,37),(.172,29),(.204,37),(.215,50),(.237,55),(.263,30),(L,34),
            (L+.081,40),(L+.101,43),(L+.115,30),(L+.13,25),(L+.157,31),(L+.171,44),(L+.187,45),(L+.197,36),(L+.216,44),(L+.252,79),(L+.27,91),(L+S,87)]
        rings=[];vv=[]
        for i,(d,r) in enumerate(sections):
            w={n:1} if d<L else {h:1}
            if i==9:w={n:.53,h:.47}
            ctr=at(n,d) if d<L else at(h,d-L)
            r*=.001;R=bind[n][1] if i<9 else bind[h][1]
            if i==9:R=(bind[n][1]+bind[h][1])*.51
            ring=[]
            for j,t in enumerate(angles(8,pi/8)):
                f=1+(.096*(-1)**j if i>=18 else .036*sin(t*3+1.2*d))
                point=ctr+R@v(s*(r*f*cos(t)+.004*sin(24*d)),0,r*f*sin(t))
                if i>=19:point[0]=ctr[0]+(point[0]-ctr[0])*1.21
                ring.append(m.vert(point,w))
            rings.append(ring);vv.append(d/(L+S))
        j=12 if s<0 else 15
        m.tube(n,rings,vv,181,410,('spindle',s),skip={(j,3)},cap=(22,67),end=(29,40))
        # The broken chair stretcher grows from an opening in the turned section
        root=[rings[j][3],rings[j+1][3],rings[j+1][4],rings[j][4]]
        ls=[root]
        c=np.mean([m.xyz[r] for r in root],axis=0)
        for ii,(q,rad) in enumerate([(.024,.015),(.057,.008),(.157,.0065)]):
            ls.append([m.vert(c+v(-s*(q+([.018,-.008,.01,-.011][a] if ii==2 else 0)),u*rad,-b*rad+.014*ii/3),h) for a,(u,b) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)])])
        m.tube('rung'+k,ls,[0,.14,.30,1],70,95,('rung',s),cap=(0,12),end=(24,98))
def fans(m):
    for k,s in SIDES.items():
        n='arm'+k;g='fore'+k;h='tip'+k
        def limb(d,x,y):
            j,l=(n,0) if d<=A else ((g,A) if d<=A+F else (h,A+F))
            w={j:1}
            if abs(d-A)<.006:w={n:.5,g:.5}
            if x<-.023 and abs(d-A)<1.75*abs(x)+.06:
                f=.5+(d-A)/(3.5*abs(x)+.12)
                w={n:1-f,g:f}
            if abs(d-A-F)<.004:w={g:.5,h:.5}
            return m.vert(at(j,d-l,s*x,y),w)
        rings=[];vv=[]
        # Rib with integral sculpted web along its trailing facet.
        path=[(.001,.0,.017),(.041,.0,.037),(.073,.002,.026),(.132,.013,.017),(.236,.027,.016),(.348,.036,.016),(.482,.037,.017),(.556,.025,.018),(.62,.009,.024),(A,0,.033),(.702,.009,.021),(.757,.017,.017),(.85,.024,.016),(.947,.023,.016),(1.043,.019,.017),(1.109,.016,.016),(1.172,.012,.017),(1.238,.006,.019),(A+F,0,.027),(1.304,0,.019),(1.409,-.006,.011),(A+F+T,-.007,.008)]
        for d,x,r in path:
            row=[limb(d,x+r*cos(t),r*sin(t)) for t in angles(6,pi/6)]
            if d<.05:
                for idx in row:
                    p=m.xyz[idx];p[0]=s*max(s*p[0],.321 if d<.02 else .328)
            rings.append(row)
            vv.append(d/(A+F+T))
        m.tube(n,rings,vv,77,487,('rib',s),skip={(i,2) for i in range(2,18)}|{(0,5)},cap=(16,12))
        # Concave bays and snapped streamers, pulled along folds in the sheet
        cuts=[(.079,.062),(.192,.109),(.317,.171),(.531,.323),(.473,.176),(.52,.17),(.58,.078),(.665,.059),(.795,.134),(.981,.301),(.937,.18),(1.03,.149),(1.126,.169),(1.261,.289),(1.192,.118),(1.225,.091),(1.252,.065)]
        rows=[]
        for j,(d,w) in enumerate(cuts):
            i=j+2;a,x,r=path[i];D=(a+d)*.5
            if s==1:
                w*=.9+sin(j*4.1)*.06
                if j in (2,8,12):w*=1.10
                if j==9:w*=.81
                if j==3:d-=.068
                if j==13:d-=.037
                if j==16:w=.073
            if j==7:d=A
            if j in (8,9):D=.5*(d+a)
            cy=.008+.021*sin(j*.85+s)+.13*w
            edge=.014*sin(j*1.22+s)+.31*w
            rows.append([rings[i][2],limb(D,(x-r*.866-w)*.50,cy+.012),limb(d,-w,edge+.0085),limb(d,-w,edge-.0085),limb(D,(x-r*.866-w)*.50,cy-.012),rings[i][3]])
        for j in [0,-1]:
            row=rows[j]
            m.close('tear'+k+str(j),row,14,76)
        name='web'+k
        m.tile(name,275,458,('web',s))
        uvx=[0,.23,.468,.532,.77,1]
        for i in range(16):
            for j in range(5):
                a=rows[i];b=rows[i+1]
                vs=[a[j],b[j],b[j+1],a[j+1]]
                u0,u1=uvx[j:j+2]
                uv=[(u0,i/16),(u0,(i+1)/16),(u1,(i+1)/16),(u1,i/16)]
                if j>=3:vs=vs[1:]+vs[:1];uv=uv[1:]+uv[:1]
                m.tri(name,vs[:3],uv[:3]);m.tri(name,[vs[0],*vs[2:]],[uv[0],*uv[2:]])
        # Free outer stay, bends together with the main spar
        strips=[[rings[0][5],rings[1][5],rings[1][0],rings[0][0]]]
        coords=[(.024,.058,.021),(.34,.13,.021),(.38,.139,.014),(.596,.168,.012),(A,.166,.023),(.741,.157,.013),(1.034,.121,.012),(1.077,.117,.02),(1.113,.111,.012),(1.285,.064,.009)]
        for d,x,w in coords:
            strips.append([limb(d+w*.86*cos(t),x,-.011-.047*d+sin(t)*w) if d<.1 else limb(d+w*.15*cos(t),x-w*cos(t),-.011-.047*d+sin(t)*w) for t in angles(4,-3*pi/4)])
        m.tube('stay'+k,strips,[0]+[d/1.3 for d,x,r in coords],55,392,('stay',s),cap=(0,12))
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
