"""Surfaces share their real boundary vertices, even where the trim changes."""
from forge import *

def beampiece(far):
    m=Mesh()
    for a,b in [(-6,0),(0,6)]:
        front=[(x,y,0) for x,y in [(a,-2),(b,-2),(b,2),(a,2)]]
        m.face(front,[(8+108*(6-abs(x)),224-y*108) for x,y,z in front])
        for s in (-1,1):
            pts=[(a,s*2,0),(b,s*2,0),(b,s*1.5,-3),(a+3,s*1.5,-3),(a,s*1.5,-3)]
            m.face(pts,[(8+108*(6-abs(x)),456-328*z/3) for x,y,z in pts])
        for j in (a,a+3):
            ps=[(u,v,-3) for u,v in [(j,-1.5),(j+3,-1.5),(j+3,1.5),(j,1.5)]]
            m.face(ps,[(12+abs((x+3)%6-3)*100.7,224+104*y) for x,y,z in ps])
    return m

def panrim(far):
    m=Mesh()
    profile=[(-.106,0),(-.084,.814),(-.15,.9),(-.123,1.0),(-.061,1.05),(.076,1.05),(.15,.962),(.14,.862),(.085,.806),(.105,0)]
    # Front rises from the foot. Keep the rolled silhouette identical for the distant view.
    def run(p,q,u,v,span=228):
        m.face([(-1,*p),(1,*p),(1,*q),(-1,*q)],[(u,v),(u+span,v),(u+span,v+dist(p,q)*span/2),(u,v+dist(p,q)*span/2)])
    def sub(t):return (-.106+t/.814*.022,t)
    run(profile[0],sub(.62),18,507)
    run(sub(.62),sub(.78),476,882,206)
    run(sub(.78),profile[1],478,904,210)
    for i,(u,v) in enumerate([(716,897),(580,870),(481,873),(501,865),(749,872),(67,633),(474,900),(273,509),(170,565)],1):
        run(profile[i],profile[(i+1)%10],u,v)
    if far:
        # Reuse a painting that includes the smooth inside band.
        k=Mesh()
        run0=m
        m=k
        run(profile[0],profile[1],18,507)
        for f,uv in zip(run0.faces[6:],run0.uv[6:]):
            m.face([run0.v[i] for i in f],uv)
    return m

def pointer(far):
    m=Mesh()
    def ring(z):
        w=.13-.1*z/4.5
        t=.06-.031*z/4.5
        return [(0,-t,z),(w,-.006,z),(.84*w,t,z),(-.84*w,t,z),(-w,-.006,z)]
    a,b=ring(0),ring(4.5)
    for i,(u,v) in enumerate([(482,870),(488,901),(25,681),(480,952),(14,510)]):
        j=(i+1)%5
        q=[a[i],a[j],b[j],b[i]]
        s=112
        front=np.array(a[j][:2])-a[i][:2]
        mid=(np.array(a[j][:2])+a[i][:2])/2
        m.face(q,[(u+z*s,v+dist(a[i],a[j])*s*.5+s*np.dot(unit(front),np.array((x,y))-mid)) for x,y,z in q])
    m.face(a);m.face(b,'lip')
    return m

def doorpaper(far):
    m=Mesh()
    # One folded stair profile, skewed at each course. First exposed leaf turns out.
    L=[(-.50,0,0),(-.472,-.758,0),(-.472,-.758,.04),(-.473,-.632,.04),(-.494,-.601,.084),(-.474,-.47,.086),(-.467,-.46,.13),(-.482,-.337,.137),(-.458,-.321,.185),(-.465,0,.2)]
    R=[(.492,0,0),(.5,-.80,0),(.5,-.80,.04),(.468,-.597,.044),(.464,-.577,.087),(.485,-.502,.089),(.478,-.483,.132),(.441,-.29,.14),(.438,-.27,.178),(.454,0,.199)]
    if far:
        L=[L[i] for i in (0,1,2,8,9)]
        R=[R[i] for i in (0,1,2,8,9)]
    # Start from the closed sole
    for i in range(len(L)-1):
        p=[L[i],R[i],R[i+1],L[i+1]]
        if (not far and i in [1,3,5,7]) or i==1:
            uv=[(570+174*x,822+174*(p[0][2]-z)+10) for x,y,z in p]
        elif i==0:uv=[(379+137*x,820-137*y) for x,y,z in p]
        else:
            uv=[(380+141*x,821-141*y) for x,y,z in p]
            if i>=2 and not far:
                uv=[(u,v+(i%4)*22) for u,v in uv]
        m.face(p,uv)
    for p in [L,R]:
        m.face(p,[(480-212*y,846-z*210) for x,y,z in p])
    return m

def kneelstone(far):
    m=Mesh()
    # A broad dressed edge wears into an irregular broken lower arris
    low=[(-.7,-.365),(-.57,-.5),(.573,-.493),(.7,-.39),(.68,.42),(.55,.5),(-.603,.494),(-.691,.36)]
    rim=[(-.652,-.34),(-.566,-.446),(.525,-.44),(.634,-.327),(.623,.374),(.53,.456),(-.547,.44),(-.641,.35)]
    if far:
        low=[(-.7,-.401),(-.57,-.5),(.573,-.493),(.7,-.39),(.675,.5),(-.674,.494)]
        rim=[(-.652,-.34),(-.566,-.446),(.525,-.44),(.634,-.327),(.61,.456),(-.605,.435)]
    a=[(x,y,0) for x,y in low]
    b=[(x,y,.20) for x,y in rim]
    def uv(p):return [(149+x*200,908-200*y) for x,y,z in p]
    m.face(a,[(59.5+101*y,877-101*x) for x,y,z in a])
    belt=[(x*.84+u*.16,y*.84+v*.16,[.131,.146,.122,.126,.149,.125,.14,.139][i]) for i,((x,y),(u,v)) in enumerate(zip(low,rim))]
    for i in range(len(a)):
        start=698+(i*57)%70
        for h,k in ([(a,b)] if far else [(a,belt),(belt,b)]):
            q=[h[i-1],h[i],k[i],k[i-1]]
            along=unit(np.subtract(a[i],a[i-1]))
            m.face(q,[(start+np.dot(np.subtract(r,a[i-1]),along)*184,845-r[2]*195) for r in q])
    if far:
        m.face(b,uv(b))
        return m
    def ring(cx,cy,wx,wy,n,h):
        return [(cx+wx*cos(i*tau/n),cy+wy*sin(i*tau/n),h) for i in range(n)]
    loops=[b]
    def top(q):m.face(q,uv(q))
    for x in (-.17,.17,0):
        if x:
            p=ring(x,-.112,.11,.122,8,.2)
            t=ring(x,-.112,.063,.070,6,.156)
            t0=t+ [t[0]]; p0=p+[p[0]]
            i=j=0
            while i<8 or j<6:
                if (i+1)/8<(j+1)/6:
                    top([p0[i],p0[i+1],t0[j]]);i+=1
                else:
                    top([p0[i],t0[j+1],t0[j]]);j+=1
            for i in range(6):top([t[i-1],t[i],(x,-.112,.14)])
        else:
            p=ring(0,.243,.125,.082,7,.2)
            for i in range(7):top([p[i-1],p[i],(0,.243,.179)])
        loops.append(p)
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    xy=[];ed=[]
    for loop in loops:
        n=len(xy)
        ed.extend((n+i,n+(i+1)%len(loop)) for i in range(len(loop)))
        xy.extend(Vector(u[:2]) for u in loop)
    co,_,ts,*_=delaunay_2d_cdt(xy,ed,[],0,1e-6)
    for tri in ts:
        if all(any((sum(co[i][0] for i in tri)/3-u[0])*(v[1]-u[1])>(sum(co[i][1] for i in tri)/3-u[1])*(v[0]-u[0]) for u,v in zip(loop,loop[1:]+loop[:1])) for loop in loops[1:]):
            top([(co[i].x,co[i].y,.2) for i in tri])
    return m
assets=dict(beampiece=beampiece,panrim=panrim,pointer=pointer,doorpaper=doorpaper,kneelstone=kneelstone)

def paperwall(far):
    m=Mesh()
    # Coordinate of a page column edge in the painting
    def u(i):return 672+78*(4-abs(4-i))
    def crown(q):
        off=321-min(t[0] for t in q)*168
        if max(t[0] for t in q)-min(t[0] for t in q)>.7:off=314-min(t[0] for t in q)*117
        scale=117 if max(t[0] for t in q)-min(t[0] for t in q)>.7 else 168
        m.face(q,[(off+scale*x,850-y*scale) for x,y,z in q])
    if far:
        curve=[(-2,-.262,2.9),(-1.25,-.30,3.2),(-.67,-.208,2.646),(0,-.28,2.97),(.828,-.296,3.15),(1.32,-.215,2.67),(2,-.262,2.9)]
        bottom=[(-2,-.262,0),(-1.25,-.294,0),(0,-.273,0),(1.32,-.211,0),(2,-.262,0)]
        for i,j in [(0,0),(1,1),(3,2),(5,3)]:
            end={0:1,1:3,3:5,5:6}[i]
            f=[bottom[j],bottom[j+1]]+curve[i:end+1][::-1]
            m.face(f,[(u(4+2*x),(778 if i<3 else 751)-119*z) for x,y,z in f])
        for i,k in [(0,1),(1,3),(3,5),(5,6)]:
            p,q=curve[i],curve[k]
            a,b,h=p;c,d,z=q
            t=(a,0,h);r=(c,0,z)
            if k==i+1:m.face([p,q,r,t],'paper',d=138)
            else:
                e=curve[i+1]
                for ps in [[p,e,t],[e,r,t],[e,q,r]]:m.face(ps,'paper',d=139)
        return m
    xs=[-2,-1.49,-.965,-.475,0,.513,1.015,1.48,2]
    dx=[0,.032,.046,.021,-.009,-.042,-.026,.019,0]
    heights=[(2.9,2.842),(3.15,3.2),(2.645,2.704),(3.107,3.055),(2.788,2.737),(3.12,3.151),(2.62,2.67),(2.954,2.9)]
    depths=[
        [.247,.232,.216,.242,.224],
        [.286,.278,.300,.29,.286],
        [.223,.212,.235,.222,.192],
        [.28,.293,.281,.273,.29],
        [.238,.241,.213,.229,.23],
        [.29,.277,.294,.287,.286],
        [.216,.224,.237,.20,.222],
        [.281,.288,.285,.275,.29]]
    allrows=[]
    for i in range(8):
        pair=[]
        for j in (0,1):
            l=i+j
            row=[]
            for r in range(5):
                z=[0,.658,1.405,2.081,heights[i][j]][r]
                if r==4 and l not in (0,8):z=min(z,heights[l-1][1],heights[l][0])
                if r not in (0,4) and l not in (0,8):z+=.055*sin(l*1.7+r*.56)
                x=xs[l]+dx[l]*[0,.62,.18,.76,1][r]
                d=depths[i][r]-(.007 if (i+r+j)%2 else 0)
                if l in (0,8):d=.262
                row.append((x,-d,z))
            if z<heights[i][j]-.02:row.append((x,-depths[i][4],heights[i][j]))
            pair.append(row)
        allrows.append(pair)
    def pages(q,i):
        m.face(q,[(u(i)+ (x-xs[i]-dx[i]*min(1,z/3))*(u(i+1)-u(i))/(xs[i+1]-xs[i]),[778,781,729,760,724,774,753,723][i]-119*z) for x,y,z in q])
    def lip(q,i):
        # The exposed projecting corners replace a patch of the stack face.
        p=np.array(q);a,b,c,d=p
        def at(s,t):return (1-t)*(a*(1-s)+b*s)+t*(d*(1-s)+c*s)
        e,f,g=at(.07,.5),at(.89,.53),at(.89,.62)
        tip=at(.86,.605);tip[1]=-.30
        for tri in ([a,b,f],[a,f,e],[a,e,d],[b,c,g],[b,g,f],[c,d,g],[d,e,g]):pages(tri,i)
        m.face([e,f,tip],'pages');m.face([e,tip,g],'paper');m.face([f,g,tip],'pages')
    for i,(a,b) in enumerate(allrows):
        for r in range(4):
            q=[a[r],b[r],b[r+1],a[r+1]]
            if (i,r) in [(0,1),(4,2),(6,0)]:lip(q,i)
            else:pages(q,i)
        if len(a)+len(b)>10:
            q=[a[4],b[4]]
            if len(b)==6:q.append(b[5])
            if len(a)==6:q.append(a[5])
            pages(q,i)
        x,y,z=a[-1];t,r,k=b[-1]
        crown([a[-1],b[-1],(t,0,k),(x,0,z)])
        if not i:continue
        l=allrows[i-1][1]
        def edge(q):
            m.face(q,[(985-101*y,778-126*z) for x,y,z in q])
        for j in range(4):edge([l[j],a[j],a[j+1],l[j+1]])
        tall,short=(l,a) if len(l)>5 else (a,l)
        p=tall[4];t=tall[5]
        edge([p,short[4],t])
        edge([short[4],(p[0],0,p[2]),(t[0],0,t[2]),t])
    return m
assets['paperwall']=paperwall

def axle(far):
    m=Mesh()
    def shaft(x,r=1.10):return [(x,r*cos(i*pi/8),1.5+r*sin(i*pi/8)) for i in range(16)]
    def drum(a,b,indices):
        for i in indices:
            j=(i+1)%16
            p=[a[i],a[j],b[j],b[i]]
            # developed along each half of the drum, with strokes running across its girth
            k=i%8 if i<8 else 15-i
            u=49+k*68
            if i<8:uv=[(u,510),(u+68,510),(u+68,731),(u,731)]
            else:uv=[(u+68,510),(u,510),(u,731),(u+68,731)]
            sy=110.5*abs(b[0][0]-a[0][0])
            uv=[(x if i<8 else x+32,511+(y-510)*sy/221) for x,y in uv]
            m.face(p,uv)
    if far:
        left,right=shaft(-2.5),shaft(2.5)
        # Corresponding angular stations on the sixteen-sided openings.
        # The two crests and both throat lines keep the shape of the journals.
        def pad(x,z):
            return {0:(x,1.50,1.806),2:(x,1.073,2.566),4:(x,0,z),
                    6:(x,-1.073,2.566),8:(x,-1.50,1.806),10:(x,-1.339,0),14:(x,1.339,0)}
        a=pad(-1.325,3);b=pad(.83,2.787)
        del b[2],b[6]
        b[0]=(.45,1.367,1.672)
        b[8]=(.45,-1.367,1.672)
        b[10]=(1.3,-1.445,0);b[14]=(1.3,1.445,0)
        mid={10:(0,-.325,.49),14:(0,.325,.49)}
        for i in range(16):
            if i not in a:continue
            j=(i+1)%16
            ids=[i]
            while j not in a:ids.append(j);j=(j+1)%16
            ids.append(j)
            for k,id in enumerate(ids[:-1]):
                m.face([left[id],left[ids[k+1]],a[i if k<len(ids)//2 else j]])
            m.face([a[i],a[j],left[ids[len(ids)//2]]])
        for i in b:
            j=(i+1)%16
            ids=[i]
            while j not in b:ids.append(j);j=(j+1)%16
            ids.append(j)
            for k,id in enumerate(ids[:-1]):
                m.face([right[id],right[ids[k+1]],b[i if k<len(ids)//2 else j]])
            m.face([b[i],b[j],right[ids[len(ids)//2]]])
        for ids in [(0,2,4),(4,6,8)]:
            i,j,k=ids
            start=0 if i==0 else 8
            m.face([a[start],b[start],a[2 if i==0 else 6]])
            m.face([b[start],b[4],a[j]])
            m.face([a[j],b[4],a[4]])
        for i,j in [(8,10),(0,14)]:
            m.face([a[i],b[i],mid[j]])
            m.face([a[i],mid[j],a[j]])
            m.face([b[i],mid[j],b[j]])
        for p in (a,b):m.face([p[10],p[14],mid[14],mid[10]])
        # Develop each triangle in its tangent plane. Place the contact patina
        # across both bearing stations, continuous with the main shaft.
        for j,f in enumerate(m.faces):
            ps=np.array(m.v)[f]
            norm=unit(np.cross(ps[2]-ps[0],ps[1]-ps[0]))
            across=unit(np.cross(norm,[1,0,0]))
            ss=ps@across
            ll=ps@np.cross(across,norm)
            if np.ptp(ll)>3.15:continue
            x=ps[:,0]
            # Two station marks. UV length follows the real distance travelled
            # around the cylinder, even on the steeply tapered return facets.
            u=925+100.25*(ss-(ss.max()+ss.min())*.5)
            if x.max()<=0:
                v=122+(-x-1.325)*103 if x.min()<-2 else 122+(x+1.325)*103
            elif x.min()>=0:
                v=122+(x-1.30)*103 if x.min()>.21 else 122+(1.30-x)*103
            else:
                v=122+(x+1.325)*103
            if v.min()<9:v+=9-v.min()
            if v.max()>351:v-=v.max()-351
            if u.min()<834 or u.max()>1016:continue
            # Correct for fore-shortening in the angular stations
            if np.ptp(v)<np.ptp(ll)*100.5:
                v=v.mean()+(v-v.mean())*(np.ptp(ll)*100.5/np.ptp(v))
                if v.max()>351:v-=v.max()-351
                if v.min()<9:v+=9-v.min()
            m.uv[j]=list(zip(u,v))
        return m
    for a,b in [(-2.5,-1.78),(-.82,.82),(1.78,2.5)]:drum(shaft(a),shaft(b),range(16))
    def bearing(x,cut=0):
        p=shaft(x,1.5-cut)[:9]
        return p+[(x,y,z) for y,z in [(-1.426+cut,1.04),(-1.387+cut,.51),(-1.5+cut,0),(0,0),(1.5-cut,0),(1.387-cut,.51),(1.426-cut,1.04)]]
    for ax in (-1.3,1.3):
        for side in [-1,1]:
            x=round(ax+side*.3,3)
            a,b=shaft(x+side*.18),shaft(x,1.235)
            c=bearing(x,.05 if side*ax>0 else 0);d=bearing(x-side*.048)
            for i in range(16):
                j=(i+1)%16
                u=480+(i*61)%410
                m.face([a[i],a[j],b[j],b[i]],[(u,958),(u+63,958),(u+68,930),(u-5,930)])
                q=[b[i],b[j],c[j],c[i]]
                if 8<=i<16:m.face(q,[(673+101*z,180+102*y) for _,y,z in q])
                else:m.face(q,[(u,894),(u+61,894),(u+70,865),(u-9,865)])
                if side*ax<0:continue
                q=[c[i],c[j],d[j],d[i]]
                w=dist(c[i],c[j])*161
                m.face(q,[(487,864),(487+w,864),(487+w,877),(487,877)] if i not in (11,12) else 'iron')
        a=bearing(ax-(.252 if ax<0 else .3));b=bearing(ax+(.252 if ax>0 else .3))
        for i in range(16):
            j=(i+1)%16
            p=[a[i],a[j],b[j],b[i]]
            if i<8:
                u=19+74*i
                m.face(p,[(u,460),(u+74,460),(u+74,520),(u,520)])
            elif i in (8,9,10,13,14,15):m.face(p,[(672+102.65*z,180+(x-ax)*109) for x,y,z in p])
            else:m.face(p,'iron')
    return m
assets['axle']=axle

def panpin(far):
    m=Mesh()
    if far:
        # Two short triangular end projections grown out of the sides of the post
        profile=[(-.35,0),(.35,0),(.35,1.6),(-.35,1.6)]
        a,b=[[(x,y,z) for y,z in profile] for x in (-.35,.35)]
        m.bridge(a,b)
        for side,q in [(-1,a),(1,b)]:
            u,v,w=[(side*.35,y,z) for y,z in [(-.132,.994),(.132,.994),(0,1.221)]]
            for p in [[q[0],q[1],v,u],[q[1],q[2],v],[q[2],q[3],w],[q[3],q[0],u],[v,q[2],w],[w,q[3],u]]:m.face(p)
            cap=[(side*.55,y,z) for y,z in [(-.117,.807 if side==1 else 1.016),(.117,.807 if side==1 else 1.016),(0,1.202)]]
            m.bridge([u,v,w],cap,'satin',d=119)
            m.face(cap)
        return m
    def perimeter(x,d):
        return [(x,y,z) for y,z in [(.35-d,1.14),(.35-d,1.60-d),(0,1.60-d),(-.35+d,1.60-d),(-.35+d,1.14),(-.35+d,0),(0,0),(.35-d,0)]]
    def hole(x):return [(x,.169*cos(i*pi/4),1.1+.169*sin(i*pi/4)) for i in range(8)]
    a,b=perimeter(-.296,0),perimeter(.296,0)
    for i in range(8):
        j=(i+1)%8
        if i in (4,7):
            ps=[a[i],a[j],b[j],b[i]]
            m.face(ps,[(265+x*166,710-z*166) for x,y,z in ps])
        else:m.face([a[i],a[j],b[j],b[i]],'iron' if i not in (1,2) else 'satin')
    for s,loop in [(-1,a),(1,b)]:
        c=perimeter(s*.35,.055);d=hole(s*.35)
        for i in range(8):
            p=[c[i-1],c[i],loop[i],loop[i-1]]
            if i in (6,7):m.face(p)
            else:
                h=dist(c[i-1],c[i])*131
                m.face(p,'lip',134)
            q=[c[i-1],c[i],d[i],d[i-1]]
            m.face(q,[(478+152*y,719-z*129) for x,y,z in q])
    m.bridge(hole(-.35),hole(.35),'iron')
    # Captive pull, with a rectangular rolled section forged out of the right tip
    def pin(x):return [(x,.1*cos(i*pi/3),1.1+.1*sin(i*pi/3)) for i in range(6)]
    a,b=pin(-.55),pin(.55)
    m.face(a);m.face(b)
    base=pin(.463)
    for i in range(6):
        j=(i+1)%6
        if i==4:continue
        if i==3:m.face([a[i],a[j],base[j],b[j],b[i]])
        elif i==5:m.face([a[i],base[i],b[i],b[j],a[j]])
        else:m.face([a[i],a[j],b[j],b[i]],'satin' if i==1 else 'iron')
    m.face([a[4],base[4],base[5],a[5]])
    def lug(x):
        return [(x,y,z) for y,z in [(-.05,1.1-.1*sin(pi/3)),(.05,1.1-.1*sin(pi/3)),(.193,.895),(.184,.749),(.079,.64),(-.08,.64),(-.184,.749),(-.193,.895)]]
    def ring(x):return [(x,.110*sin((i-.5)*pi/4),.823+.111*cos((i-.5)*pi/4)) for i in range(8)]
    for x in (.463,.55):
        m.bridge(lug(x),ring(x),'lip' if x>.5 else 'satin',d=131)
    m.bridge(ring(.463),ring(.55),'iron')
    l,r=lug(.463),lug(.55)
    for i in range(1,8):m.face([l[i],l[(i+1)%8],r[(i+1)%8],r[i]],'satin' if i in (1,7) else 'iron')
    return m

def beamend(far):
    m=Mesh()
    def rect(x1,x2,y,z):return [(x1,-y,z),(x2,-y,z),(x2,y,z),(x1,y,z)]
    def octagon(x,y,h,z):return [(a,b,z) for a,b in [(-x+h,-y),(x-h,-y),(x,-y+h),(x,y-h),(x-h,y),(-x+h,y),(-x,y-h),(-x,-y+h)]]
    if far:
        a=rect(-.4,.4,.4,0);b=rect(-.316,.316,.315,.5)
        b=[(x,copysign(.299 if x<0 else .271,y),z) for x,y,z in b]
        c=rect(-.125,.122,.108,.50);e=rect(-.132,.128,.107,2.5)
        m.face(a);m.bridge(a,b)
        m.bridge(b,c,'satin',d=119);m.face(e,'satin',d=112)
        for i in (1,3):m.face([c[i],c[(i+1)%4],e[(i+1)%4],e[i]],'satin',d=108)
    else:
        a=octagon(.40,.4,.08,0)
        b=octagon(.347,.347,.084,.344)
        c=octagon(.284,.284,.064,.50)
        p=rect(-.125,.125,.116,.5)
        m.face(a)
        for i in range(8):
            j=(i+1)%8
            q=[a[i],a[j],b[j],b[i]]
            if i%2:m.face(q,'iron')
            else:m.face(q,[(515,1015),(581,1015),(575,978),(521,978)])
            m.face([b[i],b[j],c[j],c[i]],'lip')
        for i in range(4):
            j=(i+1)%4
            m.face([c[2*i],c[2*i+1],p[j],p[i]])
            m.face([c[2*i+1],c[(2*i+2)%8],p[j]],'satin')
        q=rect(-.125,.125,.116,.739)
        r=rect(-.125,.001,.104,.968)
        t=rect(-.125,.125,.092,1.20)
        def stem(a,b,scar=False):
            for i in range(4):
                j=(i+1)%4
                ps=[a[i],a[j],b[j],b[i]]
                if scar and i==1:
                    w=dist(a[1],a[2])*105;h=dist(a[1],b[1])*106
                    m.face(ps,[(508,928),(508,928+w),(508+h,928+w),(508+h,928)])
                elif i in (0,2):
                    m.face(ps,'iron',seed=2 if i==0 else 14)
                else:m.face(ps,'satin' if i==1 else 'iron')
        stem(p,q);stem(q,r,True);stem(r,t,True)
        # Eye is part of the stock. Both faces and its through bore share one boundary.
        u=rect(-.125,.125,.122,1.80)
        outer=[(.254,1.5),(.208,1.69),(.125,1.8),(-.125,1.8),(-.208,1.69),(-.254,1.5),(-.208,1.31),(-.125,1.2),(.125,1.2),(.208,1.31)]
        def eye(s,inner=False):
            return [(x,(.122 if z>1.64 else .092)*s,z) for x,z in outer] if not inner else [(.118*cos(i*tau/10),.092*s,1.5+.142*sin(i*tau/10)) for i in range(10)]
        for s in [-1,1]:
            a,b=eye(s),eye(s,True)
            for i in range(10):
                m.face([a[i-1],a[i],b[i],b[i-1]],'satin',d=127)
        m.bridge(eye(-1,True),eye(1,True),'iron')
        a,b=eye(-1),eye(1)
        for i in range(10):
            if i in (3,8):continue
            m.face([a[i-1],a[i],b[i],b[i-1]],'satin' if i in (2,4,10) else 'iron')
        v=rect(-.121,.121,.113,2.315)
        w=rect(-.162,.162,.146,2.421)
        z=rect(-.128,.128,.105,2.50)
        stem(u,v);m.bridge(v,w);m.bridge(w,z,'lip');m.face(z,'satin')
    # One taut chain link. Local longitudinal coordinate slopes toward +X.
    start=np.array([-.014,0,1.548])
    end=np.array([.842,0,-.549])
    tangent=unit(end-start);length=dist(start,end)
    along=np.array([0,1,0]);across=unit(np.cross(tangent,along))
    def world(u,v,w):return start+tangent*u+along*v+across*w
    if far:
        for s in [-1,1]:
            ids=(0,1) if s<0 else (3,2)
            L,R=c[ids[0]],c[ids[1]]
            U,V=e[ids[0]],e[ids[1]]
            A,B,C=(-.050,.158*s,1.505),(.075,.138*s,1.503),(.048,.242*s,1.246)
            for q in ([L,R,B,A],[R,V,B],[V,C,B],[V,U,C],[U,A,C],[L,A,U]):m.face(q)
            a=[A,C,B]
            b=[(.797,.122*s,-.577),(.826,.246*s,-.536),(.903,.204*s,-.532)]
            for j in range(3):m.face([a[j-1],a[j],b[j],b[j-1]],'satin' if j==0 else 'iron',d=126)
            m.face(b)
        return m
    path=[(0,-.093),(.083,-.187),(length-.091,-.187),(length,-.093),
          (length,.093),(length-.091,.187),(.083,.187),(0,.093)]
    rings=[]
    for i,(x,y) in enumerate(path):
        v=unit(np.subtract(path[(i+1)%8],(x,y)))+unit(np.subtract((x,y),path[i-1]))
        a,b=unit(v)
        rings.append([world(x+b*.063*sin(j*tau/5),y-a*.063*sin(j*tau/5),.063*cos(j*tau/5)) for j in range(5)])
    for i in range(8):
        for j in range(5):
            q=[rings[i-1][j-1],rings[i-1][j],rings[i][j],rings[i][j-1]]
            m.face(q,'satin' if j in [0,1] else ('iron' if j in [2,5] else 'deep'),d=125)
    return m
assets.update(beamend=beamend,panpin=panpin)
