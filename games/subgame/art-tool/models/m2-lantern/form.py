"""Control loops for the lost lamp. Coordinates are in Blender's Z-up metres."""
from math import sin,cos,pi,sqrt
import numpy as np
from collections import defaultdict
P=[]; W=[]; F=[]; boxes={}; meta={}
tau=2*pi
def norm(a):return np.linalg.norm(a)
def unit(a):return np.array(a)/max(norm(a),1e-10)
def v(p,w=None):
    P.append(np.array(p,dtype=float));W.append(w or {'body':1})
    return len(P)-1
def polar(a,r,z):return np.array([r*sin(a),-r*cos(a),z])
def circle(n,r,z,off=0,bend=0):
    return [v(polar(a,r,z+bend*(sin(a-.45)+.4*sin(2*a)))) for a in np.arange(n)*tau/n+off]
def chart(tag,w,h,data=None):
    boxes[tag]=(w,h)
    meta[tag]=data
    return tag
def tri(tag,ids,uv,shine=False):
    F.append([tag,tuple(ids),np.array(uv,float),shine])
def quad(t,q,uv,shine=False,diag=None):
    if diag is None:diag=norm(P[q[0]]-P[q[2]])<=norm(P[q[1]]-P[q[3]])
    for sub in (((0,1,2),(0,2,3)) if diag else ((0,1,3),(1,2,3))):
        tri(t,[q[k] for k in sub],[uv[k] for k in sub],shine)
def strip(tag,a,b,lo,hi,skip=(),shine=False):
    n=len(a);m=len(b);i=j=0
    while i<n or j<m:
        l=(i/n,lo);r=((i+1)/n,lo);s=(j/m,hi);e=((j+1)/m,hi)
        x=a[i%n];y=a[(i+1)%n];z=b[(j+1)%m];w=b[j%m]
        if abs((i+1)/n-(j+1)/m)<.5/max(m,n):
            if i not in skip:quad(tag,[x,y,z,w],[l,r,e,s],shine)
            i+=1;j+=1
        elif (i+1)/n<(j+1)/m:
            tri(tag,[x,y,w],[l,r,s],shine);i+=1
        else:
            tri(tag,[x,z,w],[l,e,s],shine);j+=1
def close(tag,a,p,lo,hi,shine=False):
    n=len(a)
    for i in range(n):
        tri(tag,[a[i],a[(i+1)%n],p],[(i/n,lo),((i+1)/n,lo),((i+.5)/n,hi)],shine)
def fan(t,loop,center,square=False):
    size=len(loop)
    def uv(j):
        a=j*tau/size
        return (.5+.5*cos(a),.5+.5*sin(a)) if not square else [(0,0),(1,0),(1,1),(0,1)][j]
    for k in range(size):
        tri(t,[loop[k-1],loop[k],center],[uv(k-1),uv(k),(.5,.5)])
def bands(t,R,S,holes={},shine=False):
    for i,(a,b) in enumerate(zip(R,R[1:])):
        strip(t,a,b,S[i],S[i+1],holes.get(i,()),shine)
def match(A,B):
    return min([b[k:]+b[:k] for b in [A,A[::-1]] for k in range(len(b))],key=lambda r:sum(norm(P[x]-P[y])**2 for x,y in zip(r,B)))
def sweep(points,n,up=(0,1,0),ang=0,weights=None,flat=1.):
    pts=np.array([p[:3] for p in points]);u=np.array(up)
    rings=[]
    for k,c in enumerate(pts):
        d=unit(unit(c-pts[max(0,k-1)])+unit(pts[min(k+1,len(pts)-1)]-c))
        t=unit(np.cross(d,u));u=np.cross(t,d)
        ring=[v(c+(u*cos(a)*flat+t*sin(a))*points[k][3],weights[k] if weights else None) for a in np.arange(n if type(n)==int else n[k])*tau/(n if type(n)==int else n[k])+ang]
        rings.append(ring)
    return rings
def lengths(R,ends=(0,0)):
    pts=[np.mean([P[x] for x in ring],axis=0) for ring in R]
    L=np.cumsum([ends[0]]+[norm(a-b) for a,b in zip(pts,pts[1:])])
    return L/(L[-1]+ends[1])
def sel(r,i,k=0):return r[(i+k)%len(r)]
# A shoot is extruded out of a single face. The inherited weights keep it attached.
def shoot(t,R,S,i,j,vec,kind='thorn',r=.65,bend=(0,0,0)):
    a,b=R[i:i+2];n=len(a)
    q=[sel(a,j),sel(a,j,1),sel(b,j,1),sel(b,j)]
    uv=np.array([[j/n,S[i]],[(j+1)/n,S[i]],[(j+1)/n,S[i+1]],[j/n,S[i+1]]])
    x=np.array([P[k] for k in q]);c=x.mean(0)
    w={g:sum(W[k].get(g,0) for k in q)/4 for g in set().union(*(W[k] for k in q))}
    tip=v(c+vec,w)
    if kind=='leaf':
        u=unit(vec)
        normal=unit(np.array([.06,-1,.55]))
        side=unit(np.cross(normal,u));normal=np.cross(u,side)
        center=c+np.array(vec)*.53+np.array(bend)
        mid=[v(center+d,w) for d in [side*r,normal*.024,-side*r,-normal*.018]]
        mid=match(mid,q)
        leaf=chart(('sepal' if t=='bloom' else 'sprig')+str(tip),31,27,(c,tip,side,r,normal))
        strip(leaf,q,mid,0,.51)
        close(leaf,mid,tip,.51,1)
    else:
        # inset a small round collar within the old UV quad
        mid=[v(c+unit(p-c)*min(norm(p-c)*.8,.042 if t.startswith("cane") else .024)+np.array(vec)*(.17 if t.startswith("cane") else .34)+np.array(bend),w) for p in x]
        cen=uv.mean(0);muv=cen+(uv-cen)*.73
        for k in range(4):
            quad(t,[q[k-1],q[k],mid[k],mid[k-1]],[uv[k-1],uv[k],muv[k],muv[k-1]])
        thorn=chart('barb'+str(tip),22,17)
        fan(thorn,mid,tip,True)
def shoots(t,R,S,spec):
    holes=defaultdict(list)
    for i,j,*args in spec:
        holes[i].append(j)
        shoot(t,R,S,i,j,*args)
    return holes

def lantern():
    # slightly warped iron channel with a rolled gilt lip at either edge
    A=[circle(16,r,z,0,.009) for r,z in [(.258,.864),(.278,.886),(.285,.95),(.273,.966)]]
    bands(chart('band',222,21),A,[0,.18,.84,1])
    B=circle(12,.177,.837,-pi/3)
    # zipper with a stagger at the rear
    B=B[2:]+B[:2]
    skirt=chart('sole',128,17)
    strip(skirt,A[0],B,0,1)
    C=v((0,0,.817))
    feet=[]
    for j in [6,10,2]:
        feet.append([sel(B,j,k) for k in range(-2,3)]+[C])
    # Split the top and bottom spokes into four branch ports
    # use symmetric branch ports with a small inner well
    def wells(outer,z,r,tag):
        ring=circle(8,r,z);cap=v((0,0,z+.004));res=[]
        fan(chart(tag,19,19),ring,cap)
        for j in range(4):
            k=j*4
            tab=chart(tag+str(j),16,16)
            tri(tab,[outer[k-1],outer[k],ring[2*j]],[(0,0),(.5,0),(.5,1)])
            tri(tab,[outer[k],outer[k+1],ring[2*j]],[(.5,0),(1,0),(.5,1)])
            res.append([outer[k+1],outer[k+2],outer[k+3],ring[(2*j+2)%8],ring[2*j+1],ring[2*j]])
        return res
    base=wells(A[-1],1.009,.086,'well')
    crown=circle(16,.239,1.646,0,.016)
    neck=wells(crown,1.663,.064,'neck')
    for j,(s,y) in enumerate([(1,-1),(1,1),(-1,1),(-1,-1)]):
        # Meandering ogees. Front and back have different rhythms.
        path=[(.124,.178,1.015,.064),(.194,.209,1.082,.067),(.28,.177,1.157,.070),(.313,.147,1.266,.072),(.3,.16,1.366,.070),(.257,.181,1.449,.066),(.18,.186,1.534,.068),(.103,.158,1.577,.054)]
        if y>0:path=[(.129,.164,1.018,.070),(.19,.23,1.10,.065),(.252,.247,1.19,.07),(.279,.231,1.29,.074),(.233,.24,1.405,.068),(.166,.236,1.495,.066),(.119,.154,1.577,.056)]
        # local radial 0 out, 1/2 forward, 3 inward
        pts=[(s*x,y*d,z+.017*s*(1 if 3<=i<=6 else 0),r) for i,(x,d,z,r) in enumerate(path)]
        R=sweep(pts,6,(s,0,0),ang=0)
        if s*y<0:
            R=[[rr[0]]+rr[:0:-1] for rr in R]
        R=[match(base[j],R[0])]+R+[match(neck[j],R[-1])]
        S=lengths(R);t=chart('cane'+str(j),58,112)
        if y<0:
            # wrap around the seam at the outside for the arm socket
            armport=[R[3][5],R[3][0],R[3][1],R[4][1],R[4][0],R[4][5]]
            hand(s,armport)
            spec=([(5,0,(.064,-.092,.096))] if s>0 else [(2,1,(-.083,-.108,-.044)),(4,0,(-.05,-.077,.074))])
            holes=shoots(t,R,S,spec)
            holes[3]=[0,5]
        else:
            holes=shoots(t,R,S,[(3 if s>0 else 4,1,(s*.078,.077,.046))])
        bands(t,R,S,holes)
    roots(feet)
    roof(crown)

def hand(s,port):
    g='armR' if s>0 else 'armL'
    guide=[(.414,.138,1.176,.045),(.455,.136,1.147,.042),(.499,.149,1.123,.046),(.556,.161,1.116,.054),(.614,.157,1.137,.05),(.649,.143,1.184,.045),(.648,.126,1.237,.038),(.613,.117,1.269,.033),(.569,.12,1.264,.026),(.549,.134,1.238,.018)]
    def wt(a):a*=.855 if s<0 else .93;return {g:a,'body':1-a}
    w=[wt(x) for x in [.16,.34,.505,.586,.657,.67,.67,.67,.67,.67]]
    path=[(s*x,-d,z,r) for x,d,z,r in guide]
    R=sweep(path,6,(0,-1,0),weights=w)
    if s<0:R=[[rr[0]]+rr[:0:-1] for rr in R]
    R.insert(0,match(port,R[0]))
    S=lengths(R,(0,.021));t=chart(g,45,90)
    holes=shoots(t,R,S,[(3,1,(s*-.038,-.044,-.106),'leaf',.039,(0,-.024,0)),(4,0,(s*.093,-.075,-.094),'leaf',.049,(0,-.028,0)),(5,2,(s*.065,-.014,-.005)),(3,4,(-s*.011,-.034,.064))])
    bands(t,R,S,holes)
    close(t,R[-1],v([s*.552,-.14,1.22],w[-1]),S[-1],1)
def roots(feet):
    for i,(s,port) in enumerate(zip([0,-1,1],feet)):
        if s:
            tail=[(.107,-.055,.778,.057),(.135,-.06,.723,.052),(.199,-.047,.663,.048),(.237,-.05,.599,.043),(.228,-.071,.539,.037),(.172,-.102,.48,.032),(.17,-.116,.425,.027),(.172,-.111,.381,.022),(.204,-.093,.356,.018),(.237,-.08,.363,.014),(.25,-.076,.391,.0105)]
            path=[(s*(x+(.012*sin(k*.7) if s>0 else 0)),y+(.025*sin(k*.85) if s<0 else -.062*min(1,k/5)),z+(.045*min(1,k*.2) if s>0 else 0),r) for k,(x,y,z,r) in enumerate(tail)]
            end=(s*(.254 if s>0 else .244),-.075-(.062 if s>0 else 0),.416+(.045 if s>0 else 0))
        else:
            path=[(0,.101,.762,.054),(.012,.139,.71,.056),(-.011,.164,.636,.053),(-.02,.17,.568,.048),(-.02,.148,.491,.042),(-.027,.093,.422,.034),(-.05,.054,.358,.03),(-.034,.044,.299,.024),(-.002,.071,.274,.019),(.031,.078,.281,.015),(.045,.094,.311,.012)]
            end=(.033,.105,.337)
        def wt(z):
            p=np.clip((.796-z)/.158,0,1)
            q=np.clip((.685-z)/.223,0,1)
            q=q*q*(3-2*q)
            return {'body':1-p,'root'+str(i):p*(1-q),'tip'+str(i):p*q}
        R=sweep(path,[6,6,6,6,5,5,5,5,4,4,4],(0,-1,0),weights=[wt(a[2]) for a in path])
        R.insert(0,match(port,R[0]))
        S=lengths(R,(0,.024));t=chart('tail'+str(i),40,107)
        holes=shoots(t,R,S,[(3,1,(-.069,-.02,-.03))] if s<0 else [])
        bands(t,R,S,holes)
        close(t,R[-1],v(end,wt(.3)),S[-1],1)

def roof(crown):
    # Seven blades pinwheel out from the ferrule. Each has an upturned tip,
    # a valley on the shadow side, a rounded keel, and a curled lower lip.
    N=35
    top=circle(11,.105,1.813,-.47)
    R=[top]
    for level in range(4):
        row=[]
        for i in range(N):
            j,k=divmod(i,5)
            fret=[-.055,.013,.048,.029,-.017][k]
            a=tau*i/N-.47+.096*min(2,level)+.06*sin(j*11.3)+[0,.012,.036,.028,0][k]
            # uneven hem and some extra lift over the eyes
            tilt=.072*sin(a-.53)+.063*cos(a)+.028*sin(3*a+1.2)
            r=[.22,.362,.489,.475][level]+fret*[.32,.66,1,1][level]+.017*sin(2*a-.5)*level/3
            z=[1.767,1.657,1.563,1.528][level]+tilt*[.42,.75,1,1][level]+[-.004,.029,.042,.021,-.021][k]*[.8,1,1,1][level]+.013*sin(5.9*j)
            z+=max(0,cos(a))**5*.05*level/3
            z+=([0,0,.025,-.011,.008,.017,-.018][j]+.009*cos(2*a))*[.16,.6,1,1][level]
            r*=1-.026*cos(a)**2
            z+=.021*max(-sin(a),0)**6
            if level in (2,3):z+=[-.009,.007,.003,.01,-.006][k]
            if level==3:z-=.004
            row.append(v(polar(a,r,z)+[.018*(1-level/3),0,0]))
        R.append(row)
    bands(chart('mantle',360,96),R,[0,.265,.605,.91,1])
    # start of the inner row nearest the UV seam
    crown=crown[-1:]+crown[:-1]
    strip(chart('lining',230,36),R[-1],crown,0,1)
    # riveted socket and heavy, crooked shepherd's hook
    collars=[circle(8,.102,1.862,-.47),circle(8,.059,1.877,-.47)]
    Q=[(0,.0,1.897,.041),(.01,.003,1.945,.04),(.075,.015,1.982,.04),(.109,.024,2.04,.039),(.088,.023,2.095,.04),(.027,.008,2.124,.041),(-.046,-.006,2.117,.04),(-.105,-.02,2.071,.041),(-.125,-.03,2.021,.034),(-.107,-.027,1.981,.023)]
    Q=[(x*1.12+.12*(z-1.877),y,z,r) for x,y,z,r in Q]
    # Ease the crook around the turn, preserving the broad flat at its broken end.
    Q=np.array([Q[0]]+Q+[Q[-1]])
    def point(t):
        k=int(t);d=t-k
        a,b,c,e=Q[k:k+4]
        return b+.5*d*((c-a)+d*((2*a-5*b+4*c-e)+d*(-a+3*b-3*c+e)))
    Q=[point(t) for t in [0,.94,1.71,2.47,3.16,3.91,4.57,5.20,5.86,6.52,7.25,8.14,8.9999]]
    hook=sweep(Q,[6]*3+[5]*10,(0,-1,0),ang=-.20)
    bands(chart('socket',107,23),[top]+collars+[hook[0]],[0,.56,.84,1])
    s=lengths(hook,(0,.04));t=chart('crook',38,109)
    bands(t,hook,s);close(t,hook[-1],v((-.061,-.019,1.967)),s[-1],1)

def seed():
    # Front loops have extra density to describe two tilted eyes and the mouth.
    aa=np.radians([0,9,24,41,54,74,95,116,137,158,180])
    ang=np.r_[-aa[:0:-1],aa[:-1]]
    n=len(ang)
    pattern=[(1.044,.118),(1.11,.21),(1.166,.251),(1.22,.266),(1.264,.27),(1.34,.26),(1.422,.231),(1.49,.177),(1.56,.105)]
    R=[]
    for z,r in pattern:
        R.append([v(polar(a,r,z)*[1,.955 if cos(a)>0 else .9,1]+[.017*max(0,(z-1.42)/.18)**2,0,0]) for a in ang])
    S=[.063,.197,.31,.40,.495,.606,.73,.851,.94]
    tag=chart('ember',324,151)
    bands(tag,R,S,{2:[9,10],3:[9,10],4:[7,8,11,12],5:[7,8,11,12]},True)
    close(tag,R[0],v((0,0,1.016)),S[0],0,True)
    close(tag,R[-1],v((.024,0,1.61)),S[-1],1,True)
    for s in [-1,0,1]:
        x,z=(10+2*s,5) if s else (10,3)
        dirs=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
        outer=[R[z+j][x+i] for i,j in dirs]
        ouv=np.array([((x+i)/n,S[z+j]) for i,j in dirs])
        center=R[z][x];cuv=np.array([x/n,S[z]])
        inner=[]
        for k in range(8):
            a=k*tau/8
            dx,dz=cos(a),sin(a)
            if s:
                X=s*.102+.044*dx-s*.011*dz
                Z=1.341+.061*dz
                r=np.interp(Z,*np.array(pattern).T)
                Y=-.955*sqrt(r**2-X**2)-.006
            else:
                X=.027*dx;Z=1.218+.029*dz;Y=-.257
            inner.append(v([X,Y,Z],None if s else {'mouth':1}))
        P[center]=np.array([s*.102,-.252,1.341] if s else [0,-.251,1.218])
        if not s:W[center]={'mouth':1}
        # separate UV charts for dark features give room for pin-sharp catchlights
        uv=cuv+(ouv-cuv)*(.65 if s else .45)
        t=chart('eye'+str(s) if s else 'mouth',41 if s else 20,48 if s else 23)
        for k in range(8):
            quad(tag,[outer[k-1],outer[k],inner[k],inner[k-1]],[ouv[k-1],ouv[k],uv[k],uv[k-1]],True)
            def uvp(j):return (.5+.5*cos(j*tau/8),.5+.5*sin(j*tau/8))
            tri(t,[inner[k-1],inner[k],center],[uvp(k-1),uvp(k),(.5,.5)])

def door():
    # The brass sash is a single open arch in a plane tipped away from the hinge.
    hinge=np.array([.195,-.25,1.082])
    U=unit([.76,-.68,-.24]);N=unit([-.68,-.76,-.13]);V=unit(np.cross(N,U));N=np.cross(U,V)
    def pt(x,y,z):return hinge+U*x+V*y+N*z
    tag=chart('sash',136,54,(hinge,U,V,N))
    # Four true openings. Between them the muntins share vertices with the stile.
    grid={}
    for i,x in enumerate([0,.031,.096,.116,.181,.212]):
        for j,y in enumerate([-.136,-.104,-.028,-.009,.066,.098]):
            dy=[0,.011,.048,.048,.011,0][i] if j>=4 else 0
            grid[i,j]=[v(pt(x,y+dy,z)) for z in (-.013,.013)]
    rim={}
    for i in range(5):
        for j in range(5):
            if i%2 and j%2:continue
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            for k in range(2):
                quad(tag,[grid[h][k] for h in q],[(k*.5+(.042+.081*x),.042+.181*y) for x,y in q])
            for a,b in zip(q,q[1:]+q[:1]):
                if (b,a) in rim:del rim[b,a]
                else:rim[a,b]=True
    # One side chart for each reveal, one for outside.
    for a0,b0 in list(rim):
        if (a0,b0) not in rim:continue
        edge=[a0,b0];del rim[a0,b0]
        while edge[-1]!=a0:
            end=next(b for a,b in rim if a==edge[-1])
            del rim[edge[-1],end];edge.append(end)
        outer=len(edge)>6
        t=chart('reveal'+str(grid[a0][0]),96 if outer else 38,8,(outer,))
        for j,(a,b) in enumerate(zip(edge,edge[1:])):
            l=j/(len(edge)-1);r=(j+1)/(len(edge)-1)
            quad(t,grid[a]+grid[b][::-1],[(l,0),(l,1),(r,1),(r,0)])

def letter():
    U=unit([1,.18,-.34]);N=unit([.53,-1,.985]);V=unit(np.cross(N,U));N=np.cross(U,V)
    c=np.array([.272,-.232,1.764])
    R=[]
    for a in (-1,1):
        R.append([v(c+U*x+V*y+N*.010*a) for x,y in [(-.124,-.081),(.124,-.081),(.124,.081),(-.124,.081)]])
    strip(chart('paperedge',65,9),R[0],R[1],0,1)
    for k in (0,1):
        quad(chart(['verso','mail'][k],40 if k==0 else 75,27 if k==0 else 50),R[k],[(0,0),(1,0),(1,1),(0,1)])
def rose():
    c=np.array([-.235,-.264,1.725])
    N=unit([-.53,-.85,.61]);U=unit(np.cross([0,0,1],N));V=np.cross(N,U)
    R=[]
    for n,r,h,spin in [(12,.069,-.045,0),(12,.129,.016,.12),(12,.11,.067,.26),(12,.069,.08,.34),(8,.038,.095,.56)]:
        row=[]
        for i in range(n):
            a=i*tau/n+spin
            rd=r*(1+.087*sin(5*a-6*spin))
            row.append(v(c+U*(rd*cos(a))+V*(rd*sin(a))+N*(h+.013*sin(4*a-7*spin)+.008*cos(3*a))))
        R.append(row)
    t=chart('bloom',130,64,(c,U,V,N));s=[.101,.335,.532,.712,.881]
    fan(chart("calyx",22,22),R[0],v(c-N*.056))
    holes=shoots(t,R,s,[(0,6,(-.166,.001,.008),'leaf',.047,(0,-.009,.01)),(0,7,(-.112,-.065,-.066),'leaf',.044,(0,-.034,.005))])
    bands(t,R,s,holes)
    close(t,R[-1],v(c+N*.078),s[-1],1)
def seat():
    # Tuck pins and the broken hinge down against their support. Test with
    # expanded triangle bounds to leave a fine non-intersecting clearance.
    from mathutils.bvhtree import BVHTree
    def fit(parts,support,axis,center):
        q=[f[1] for f in F if f[0].startswith(parts)]
        ids=sorted({i for p in q for i in p})
        surface=[f[1] for f in F if f[0].startswith(support)]
        tree=BVHTree.FromPolygons(P,surface,all_triangles=True,epsilon=.0006)
        ini=np.array([P[i] for i in ids]);d=unit(axis)
        def move(h):
            for i,x in zip(ids,ini+h*d):P[i]=x
            return bool(tree.overlap(BVHTree.FromPolygons(P,q,all_triangles=True,epsilon=.0006)))
        lo=0;hi=.12
        assert not move(hi)
        while not move(lo):
            lo-=.002
            if lo<-.14:raise ValueError(parts)
        for _ in range(14):
            mid=(lo+hi)/2
            if move(mid):lo=mid
            else:hi=mid
        assert not move(hi+.0007)
        if center:
            meta[center][0][:]+=d*(hi+.0007)
        print('fitting',parts,round(hi,4))
    fit(('bloom','calyx','sepal'),'mantle',[-.2,-.35,1],'bloom')
    fit(('mail','verso','paperedge'),'mantle',[.13,-.24,1],None)
    fit(('sash','reveal'),('band','cane0','well'),[0,-1,.28],'sash')

def build():
    lantern()
    seed();door();letter();rose()
    seat()
    print('triangles',len(F),'charts',len(boxes),'chart area',sum((x+8)*(y+8) for x,y in boxes.values()))
    orient()
def orient():
    # Propagate consistent winding and verify every edge has two uses.
    edge=defaultdict(list)
    for k,(_,q,uv,sh) in enumerate(F):
        for i,a in enumerate(q):
            b=q[i-1];edge[min(a,b),max(a,b)].append((k,a<b))
    assert all(len(links)==2 for links in edge.values())
    seen={};shells=[]
    for k in range(len(F)):
        if k in seen:continue
        chunk=[k];seen[k]=False
        for j in chunk:
            q=F[j][1]
            for i,a in enumerate(q):
                b=q[i-1]
                for z,f in edge[min(a,b),max(a,b)]:
                    if z==j:continue
                    flip=seen[j]^(f==(a<b))
                    if z in seen:assert seen[z]==flip
                    else:chunk.append(z);seen[z]=flip
        def vol(j):
            a,b,c=[P[x] for x in F[j][1]]
            return np.dot(a,np.cross(b,c))*(-1 if seen[j] else 1)
        sign=sum(map(vol,chunk))<0
        for j in chunk:
            if sign!=seen[j]:F[j][1]=F[j][1][::-1];F[j][2]=F[j][2][::-1]
        shells.append(len(chunk))
    print('shells',shells)
    assert len(shells)==5
    assert set(range(len(P)))=={x for _,q,_,_ in F for x in q}
if __name__=='__main__':build()
