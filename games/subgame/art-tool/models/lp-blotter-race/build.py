import numpy as np,math
from math import pi,cos,sin
from layout import at
from glb import *
from mathutils import Vector
import bpy, bmesh,mathutils
from collections import Counter
class Body:
    def __init__(s):s.v=[];s.f=[];s.uv=[]
    def p(s,p):s.v.append(tuple(p));return len(s.v)-1
    def ring(s,pts):return [s.p(p) for p in pts]
    def face(s,ids,key,uv):
        assert len(uv)==len(ids)
        s.f.append(ids)
        s.uv.append([at(key,*p) for p in uv])
    def proj(s,ids,key,fn):s.face(ids,key,[fn(*s.v[i]) for i in ids])
    def fan(s,a,c,key,fn):
        for j in range(len(a)):s.proj([a[j-1],a[j],c],key,fn)
    def band(s,a,b,k,v0=0,v1=1,u0=0,u1=1,swap=False,skip=(),closed=True):
        n=len(a) if closed else len(a)-1
        for j in range(n):
            if j in skip:continue
            p,q=u0+(u1-u0)*j/n,u0+(u1-u0)*(j+1)/n
            uv=[(p,v0),(q,v0),(q,v1),(p,v1)]
            s.face([a[j],a[(j+1)%len(a)],b[(j+1)%len(a)],b[j]],k,[(y,x) for x,y in uv] if swap else uv)
    def pb(s,a,b,k,fn,skip=()):
        for i in range(len(a)):
            if i in skip:continue
            j=(i+1)%len(a)
            s.proj([a[i],a[j],b[j],b[i]],k,fn)
    def cap(s,a,k='gold',u=.5,v=.25,r=.095):
        s.face(a,k,[(u+r*cos(i*2*pi/len(a)),v+r*sin(i*2*pi/len(a))) for i in range(len(a))])
    def circle(s,n,fn,phase=0):return s.ring([fn((i+phase)*2*pi/n) for i in range(n)])
    def done(s,name,obj,sample):
        v=np.asarray(s.v)
        a=to_bl(sample)
        v=(v-v.min(0))/np.ptp(v,axis=0)*np.ptp(a,axis=0)+a.min(0)
        m=bpy.data.meshes.new(obj);m.from_pydata(v,[],s.f);m.update()
        uv=m.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv',np.array([p for f in s.uv for p in f],dtype='f').ravel())
        bm=bmesh.new();bm.from_mesh(m)
        assert all(e.is_manifold for e in bm.edges),(name,'boundary',[(tuple(e.verts[0].co),tuple(e.verts[1].co)) for e in bm.edges if not e.is_manifold][:4])
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(m);bm.free()
        m.update()
        for p in m.polygons:p.use_smooth=True
        return m

def rounded(rx,ry,r,div=2):
    return [(a*(rx-r)+r*cos((i+j/div)*pi/2),b*(ry-r)+r*sin((i+j/div)*pi/2)) for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for j in range(div+1)]
def pencil(m,kind):
    # longitudinal profiles go from the heel through a scalloped paint line to the graphite
    horiz=kind=='yellow'
    dx={'red':-9.1,'blue':9.1}.get(kind,0)
    def pen(t,r,l):return (l,-r*cos(t),10.413+r*sin(t)) if horiz else (dx+r*sin(t),-r*cos(t),l)
    def loop(z,r,serr=0,hex=0):
        return m.ring([pen(i*pi/6,r*(1-hex*(i%2)),z+serr*(i%2)) for i in range(12)])
    if horiz:
        a=loop(-28.65,1.02);m.cap(a,'pink')
        for z,r,k,u,v in [(-28.47,1.21,'pink',.02,.16),(-28.2,1.26,'pink',.16,.29),(-26.1,1.26,'pink',.29,.98),(-26,1.39,'ferrule',0,.06),(-25.8,1.41,'ferrule',.06,.16),(-23.6,1.41,'ferrule',.16,.86),(-23.35,1.39,'ferrule',.86,.98),(-23.25,1.36,'yellow',.001,.01)]:
            b=loop(z,r)
            m.band(a,b,k,u,v,swap=True);a=b
        end,rad,wave,lead,tip=17.34,1.505,.71,24.61,27
    else:
        foot='greenfoot' if dx>0 else 'goldfoot'
        def base(z,r):
            return m.ring([(dx+x,y,z) for x,y in rounded(1.55-r,2.2-r,.45-r*.35,3)])
        a=base(-.75,.31);m.cap(a,'cream')
        u=1
        for z,d,v in [(-.67,.125,.963),(-.46,0,.896),(-.27,.008,.802),(-.22,-.015,.768),(1.23,-.015,.206),(1.29,0,.18),(1.52,.061,.089),(1.69,.2,.035),(1.745,.37,.001)]:
            b=base(z,d)
            for j in range(16):
                l=(j+1)%16
                # four continuous sleeve panels meet on the corner arcs
                e=(j-2)%16; st=e%4
                t=[.012,.059,.9,.961,.988]
                m.face([a[j],a[l],b[l],b[j]],foot,[(t[st],u),(t[st+1],u),(t[st+1],v),(t[st],v)])
            a=b;u=v
        b=m.circle(16,lambda t:(dx+.94*cos(t),.94*sin(t),1.769),.5)
        m.band(a,b,'cream',.31,.99);a=b
        for z,r,u,v in [(1.845,.98,.95,.78),(2.12,.915,.78,.25),(2.22,.82,.25,.04)]:
            b=m.circle(16,lambda t:(dx+r*cos(t),r*sin(t),z),.5)
            m.band(a,b,'gold',u,v);a=b
        # convert 16-point eraser socket to twelve facets
        b=loop(2.25,.784)
        a=a[12:]+a[:12]
        join(m,a,b,'gold')
        a=b;end,rad,wave,lead,tip=14.54,.802,.24,17.05,17.90
    b=loop(end,rad,wave,.093)
    m.band(a,b,kind,.013,1,swap=True)
    a=b;b=loop(lead,rad*.266,.04,.03)
    m.band(a,b,'wood',0,1,swap=True);a=b
    b=loop(tip-.06,rad*.084)
    m.band(a,b,kind,.61,.9,swap=True);a=b
    b=loop(tip,rad*.047)
    m.band(a,b,kind,.9,.95,swap=True)
    u=m.p(pen(0,0,tip+.018))
    m.fan(b,u,kind,lambda x,y,z:(.41+(y if horiz else x-dx),.56+(z-10.413 if horiz else y)))
def join(m,a,b,k):
    i=j=0;u=len(a);v=len(b)
    while i<u or j<v:
        ni,nj=(i+1)/u,(j+1)/v
        f=[a[i%u]];uv=[(i/u,.11)]
        if ni<=nj:f.append(a[(i+1)%u]);uv.append((ni,.11))
        if nj<=ni:f.append(b[(j+1)%v]);uv.append((nj,.34))
        f.append(b[j%v]);uv.append((j/v,.34))
        m.face(f,k,uv)
        i+=ni<=nj;j+=nj<=ni

def arch(m):
    for s in (-1,1):
        for level,(cx,w,h,z,d,theta) in enumerate([(20,13,16.86,0,3.16,-.069),(19.8,12.04,14.99,3.16,2.8,.037),(20.04,11.5,14,5.96,3.04 if s<0 else 3.085,-.107)]):
            ang=(theta*s if level!=1 else theta*s*1.5);c=cos(ang);t=sin(ang)
            idx=str(([0,1,2] if s<0 else [0,3,4])[level])
            def ring(e,r):
                return m.ring([(s*cx+c*x-t*y,t*x+c*y,z+e*d) for x,y in rounded(w/2-r,h/2-r,.47,2)])
            last=None
            for i,(e,r) in enumerate([(.016,.24),(.054,.005),(.119,.02),(.145,.34),(.848,.34),(.88,.018),(.954,0),(.99,.27)]):
                a=ring(e,r)
                if last:
                    for j in range(12):
                        l=(j+1)%12;f=[last[j],last[l],a[l],a[j]]
                        if j in (0,1,2,3,4):
                            # curved, unbroken leather spine
                            us=[1,.975,.951,.049,.025,0]
                            m.face(f,'book'+idx,[(us[k],1-val) for k,val in [(j,e0),(j+1,e0),(j+1,e),(j,e)]])
                        elif i==4:
                            u,v=(0,1) if j in (5,8,11) else (.8,.837)
                            m.face(f,'pages',[(u,1),(v,1),(v,0),(u,0)])
                        else:
                            u,v=(.25,.75) if j in (5,8,11) else (.28,.33)
                            p,q={1:(.99,.918),2:(.918,.84),3:(.84,.993),5:(.013,.147),6:(.147,.078),7:(.078,.01)}[i]
                            m.face(f,'book'+idx,[(u,p),(v,p),(v,q),(u,q)])
                if i in (0,7):
                    mid=m.p((s*cx,0,z+(d if i else 0)))
                    m.fan(a,mid,'cover'+idx,lambda x,y,_:(.5+((x-s*cx)*c+y*t)/w,.5+((x-s*cx)*t-y*c)/h))
                last=a;e0=e
    pencil(m,'yellow')
def gate(m):
    for col in ['blue','red']:pencil(m,col)
    # one rounded boxwood ruler, pins painted in relief
    def uv(x,y,z):return (.5+x/20.5,(13.05-z)/2.75)
    for i,(y,r) in enumerate([(.81,.16),(.88,.039),(1.02,0),(1.31,0),(1.44,.053),(1.515,.17)]):
        b=m.ring([(x,y,11.675+z) for x,z in rounded(10.25-r,1.375-r,.46-r,4)])
        if i==0 or i==5:m.proj(b,'ruler',uv)
        if i and i!=3:m.pb(a,b,'ruler',uv)
        if i==3:m.band(a,b,'wood',.65,.77)
        a=b
    for s in (-1,1):
        for j in range(4):
            x=s*(4.95+j*1.066)
            k=['red','yellow','book3','blue'][j]
            t=s*(j-1.5)*.08;h=9.075-.16*sin(j*pi/3)
            a=m.ring([(x+u,1.13+v,10.299-.13*abs(u)) for u,v in [(-.488,-.078),(0,-.157),(.488,-.078),(.488,.078),(0,.02),(-.488,.078)]])
            b=m.ring([(x+t+.096*u,1.16+.62*v,h+abs(u)*.095) for u,v in [(-.488,-.078),(0,-.157),(.488,-.078),(.488,.078),(0,.02),(-.488,.078)]])
            m.cap(a,k);m.cap(b,k)
            m.band(a,b,k,.24,.76,.168,.226) if j==2 else m.band(a,b,k,.24,.78,.04,.47)
def arrow(m,n):
    # front normal at the pin points towards +Y, as on the reference
    sign=1 if n=='arrow-l' else -1
    def pt(x,z,d):
        return x,.1+.155*z+d-.185*max(0,-z-.58)**2*(1+.25*x),1.5+z-.153*d
    def uv(x,y,z):return .5+sign*x/3,1-(z-.01)/2.994
    for i,(d,e) in enumerate([(-.067,.048),(-.047,0),(.047,0),(.067,.048)]):
        a=m.ring([pt(x,z,d) for x,z in rounded(1.5-e,1.49-e,.169,2)])
        if i==0 or i==3:
            c=m.p(pt(0,0,d))
            m.fan(a,c,'arrow' if i else 'side',uv)
        if i==2:m.band(last,a,'edge',.13,.85)
        elif i:m.pb(last,a,'arrow',uv)
        last=a
    def pinuv(x,y,z):return (.5+x/.54,.5-(z-2.797)/.54)
    for i,(d,r) in enumerate([(.068,.21),(.112,.275),(.22,.213),(.261,.137)]):
        a=m.circle(10,lambda t:pt(r*cos(t),1.312+r*sin(t),d))
        if not i:m.cap(a,'rod')
        elif i==1:m.band(last,a,'rod',.15,.91)
        else:m.pb(last,a,'pin',pinuv)
        last=a
    m.fan(last,m.p(pt(0,1.312,.283)),'pin',pinuv)
def sticky(m):
    # corners biased to the lifted lower edge, with a creased dog-ear
    corners=[(0,.035),(.033,.002),(.31,.002),(.647,.003),(.976,.011),(.994,.032),(1,.326),(.994,.672),(.973,.767),(.884,.858),(.744,.984),(.687,.992),(.305,1),(.038,.987),(.009,.957),(.006,.694),(.002,.32)]
    def pt(u,v,d):
        w=.014*max(0,v-.61)**2*6+.009*sin(pi*u)*v*v-.03*max(0,u+v-1.58)*5
        return .8*(u-.5),d+w,.8*(.5-v)
    def uv(x,y,z):return .5+x/.8,.5-z/.8
    for i,(e,d) in enumerate([(.042,-.011),(.019,-.011),(0,-.008),(0,.008),(.019,.011),(.042,.011)]):
        a=m.ring([pt(u*(1-2*e)+e,v*(1-2*e)+e,d) for u,v in corners])
        if i==0 or i==5:
            b=m.ring([pt(.24+.52*u,.24+.52*v,d) for u,v in corners])
            m.pb(a,b,'sticky',uv)
            m.fan(b,m.p(pt(.5,.5,d)),'sticky',uv)
        if i==3:m.band(last,a,'edge',.24,.9)
        elif i:m.pb(last,a,'sticky',uv)
        last=a
def star(m):
    path=[]
    for j in range(10):
        def p(i):
            r=.32 if i%2 else .625
            return np.array([r*sin(i*pi*.2),r*cos(i*pi*.2)])
        a,b,c=p(j-1),p(j),p(j+1)
        for k in ([0,.5,1] if j%2==0 else [0,1]):
            path.append(b+.185*((a-b)*(1-k)**2+(c-b)*k**2))
    def uv(x,y,z):return .5+x/1.155,.553-z/1.155
    for i,(d,e) in enumerate([(-.069,.924),(-.039,1),(.039,1),(.069,.924)]):
        a=m.ring([(x*e,d,z*e) for x,z in path])
        if i==0 or i==3:m.fan(a,m.p((0,.08 if i else -.08,0)),'star',uv)
        if i==2:m.band(last,a,'gold',0,1)
        elif i:m.band(last,a,'gold',.05 if i==1 else .76,.43 if i==1 else .42)
        last=a
def stamp(m):
    path=[]
    for k in range(4):
        a=np.array([(-2.2,2.7),(2.2,2.7),(2.2,-2.7),(-2.2,-2.7)][k])
        b=np.array([2.2,2.7]) if not k else np.array([(0,0),(2.2,-2.7),(-2.2,-2.7),(-2.2,2.7)][k])
        n=4+k%2
        path.append(.96*a)
        for j in range(n):
            path.append((a+(b-a)*(j+.5)/n)*.933)
            if j<n-1:path.append(a+(b-a)*(j+1)/n)
    def uv(x,y,z):return .5-x/4.4,.5+y/5.4
    for i,d in enumerate([0,.145]):
        a=m.ring([(x,y,d+.022*x+.093*(max(0,x+.484*y-2.12))**2) for x,y in path])
        m.fan(a,m.p((0,0,d)),'stamp' if i else 'cream',uv)
        if i:m.band(last,a,'cream',.83,.16)
        last=a
def pan(m,n):
    # profiled ceramic with raised rim, blended paint meniscus
    def uv(x,y,z):return .5+x/6.74,.5-y/6.74
    for i,(r,z,t) in enumerate([(3.47,0,0),(3.79,.19,.093),(4.1,1.528,.415),(4.034,1.734,.55),(3.78,1.8,.65),(3.464,1.687,.765),(3.36,1.245,1),(2.64,1.37,1)]):
        a=m.circle(20,lambda f:(r*cos(f),r*sin(f),z))
        if i==0:m.cap(a,'cream',.51,.64,.2)
        elif i<=6:
            for phase in (0,10):
                m.band((last+last)[phase:phase+11],(a+a)[phase:phase+11],'ceramic',tv,t,closed=False)
        else:
            key={'pan':'redpan','pan2':'bluepan','pan3':'goldpan'}[n]
            m.pb(last,a,key,uv)
            m.fan(a,m.p((0,0,1.452)),key,uv)
        last=a;tv=t
def windup(m):
    # Single forged bow, the central web opens into the turned stem
    sides=[]
    for s in [-1,1]:
        loops=[]
        def uv(x,y,z):return .5+(x-.331*s)/.632,.5-z/.655
        for i,(r,y) in enumerate([(.189,-.084),(.272,-.086),(.314,-.042),(.314,.042),(.272,.086),(.189,.084),(.154,.048),(.154,-.048)]):
            path=[]
            for j in range(12):
                t=2*pi*j/12
                x=.331-r*cos(t);z=r*sin(t)*1.042
                if i in (1,2,3,4) and j in (11,0,1):
                    x=.092 if i in (1,4) else .066
                    z=0 if j==0 else (.125 if j==1 else -.125)
                path.append((x*s,y,z))
            loops.append(m.ring(path))
        for i in range(8):
            a=loops[i];b=loops[(i+1)%8]
            if i in (0,4,5,7):m.pb(a,b,'key',uv)
            elif i==6:m.band(a,b,'gold',.92,.29)
            else:
                p,q=[(.19,.52),(.51,.91),(.71,.2)][i-1]
                m.band(a,b,'gold',p,q,skip=[11,0])
        sides.append(loops)
    l,r=sides
    for j in (1,11):
        for i in (1,2,3):
            m.face([l[i][j],r[i][j],r[i+1][j],l[i+1][j]],'gold',[(.12,.13),(.64,.13),(.64,.84),(.12,.84)])
    def web(i):return [l[i][1],l[i][0],l[i][-1],r[i][-1],r[i][0],r[i][1]]
    a=web(1)
    m.fan(a,m.p((0,-.103,0)),'axle',lambda x,y,z:(.5+x*1.71,.5-z*1.44))
    a=web(4)
    for y,r,p,q in [(.133,.082,.12,.63),(.185,.069,.63,.87),(.439,.069,.08,.87),(.495,.059,.82,.99)]:
        b=m.circle(6,lambda t:(r*cos(t),y,r*sin(t)),2)
        m.band(a,b,'gold',p,q,swap=True)
        a=b
    m.cap(a,'gold',.6,.56)
def axle(m):
    # turned from end cap to end cap with shared axle and tyre profiles
    insides=[]
    for s in [-1,1]:
        def uv(x,y,z):return .5+s*y/.647,.5-z/.647
        for i,(x,r) in enumerate([(.64,.114),(.614,.201),(.634,.27),(.594,.313),(.546,.32),(.482,.32),(.443,.305),(.419,.265),(.443,.166),(.414,.088),(.368,.069)]):
            a=m.circle(16,lambda t:(s*x,r*cos(t),r*sin(t)))
            if i==0:m.fan(a,m.p((s*.635,0,0)),'axle',uv)
            elif i in (1,2,8,9):m.pb(last,a,'axle',uv)
            elif i in (3,4,5,6,7):
                v=[0,.136,.357,.63,.833,1]
                m.band(last,a,'tire',v[i-3],v[i-2])
            else:m.band(last,a,'rod',.76,.11)
            last=a
        insides.append(last)
    m.band(*insides,'rod',.24,.73,swap=True)
def lens(m,obj):
    def rim(r,z):return m.circle(18,lambda t:(r*.9898*sin(t),-4+r*cos(t)/cos(pi/18),z),-.5)
    if obj=='hard-light':
        uv=lambda x,y,z:(.5+x/14.45,.5-(y+4)/14.45)
        a=rim(7.2,1.02);b=rim(7.2,1.18)
        m.fan(a,m.p((0,-4,.9)),'glass',uv)
        m.band(a,b,'rim',.9,.99)
        m.fan(b,m.p((0,-4,1.3)),'glass',uv)
        return
    loops=[rim(r,z) for r,z in [(7.211,.548),(7.76,.312),(8,.52),(8,1.45),(7.67,1.64),(7.211,1.434)]]
    for i in range(6):
        m.band(loops[i],loops[(i+1)%6],'rim',1-i/6,1-(i+1)/6,skip=[0] if i==2 else [])
    a=[loops[2][0],loops[2][1],loops[3][1],loops[3][0]]
    for i,(y,r) in enumerate([(4.466,.702),(5.85,.68),(6.348,1.191),(6.88,1.263),(9.37,1.041),(13.99,1.518),(15,1.094)]):
        b=m.circle(8,lambda t:(r*cos(t),y,1+r*sin(t)),5)
        if not i:join(m,a,b,'gold')
        elif i<3:m.band(a,b,'gold',.13,.86)
        else:
            u=[0,.095,.39,.893,1]
            m.band(a[-1:]+a[:-1],b[-1:]+b[:-1],'handle',u[i-3],u[i-2],swap=True)
        a=b
    m.cap(a,'handle',.75,.4,.1)
def parcel(m):
    for i,(z,d) in enumerate([(.05,.079),(.144,0),(.999,0),(1.187,.079)]):
        a=m.ring([(x,y,z) for x,y in rounded(.595-d,.595-d,.112-d*.54,2)])
        if i in (0,3):m.proj(a,'parcelTop',lambda x,y,z:(.5+x/(1.19-d*2),.5-y/(1.19-d*2)))
        if i:
            for j in range(12):
                l=(j+1)%12
                k=(j-1)%3
                p,q=[.006,.071,.929,.994][k:k+2]
                r,t=[.995,.919,.164,.002][i-1:i+1]
                m.face([last[j],last[l],a[l],a[j]],'parcel',[(p,r),(q,r),(q,t),(p,t)])
        last=a
    # The top and bottom runs of each loop leave different openings in the knot.
    def cinch(x,ry,rz):
        return m.circle(8,lambda t:(x,ry*cos(t),1.296+rz*sin(t)),.5)
    mid=cinch(0,.147,.117)
    for s in (-1,1):
        end=cinch(.087*s,.123,.099)
        m.band(mid,end,'ribbon',.5,.95 if s>0 else .05,swap=True)
        m.face([end[i] for i in (0,3,4,7)],'ribbon',[(.26,.14),(.29,.89),(.8,.89),(.79,.14)])
        path=[(.087,1.365,0),(.235,1.478,-.033),(.365,1.514,-.065),(.458,1.472,-.042),(.464,1.344,-.01),(.361,1.25,.016),(.217,1.225,.025),(.087,1.23,0)]
        loops=[[end[i] for i in (3,0,1,2)]]
        for j in range(1,7):
            x,z,y=path[j]
            d=np.subtract(path[j+1][:2],path[j-1][:2])
            u,v=d/np.linalg.norm(d)
            loops.append(m.ring([(s*(x-v*r),y+b*.109,z+u*r) for r,b in [(-.032,-1),(-.032,1),(.032,1),(.032,-1)]]))
        loops.append([end[i] for i in (4,7,6,5)])
        for j,(a,b) in enumerate(zip(loops,loops[1:])):
            for k in range(4):
                l=(k+1)%4
                p,q=[(.24,.76),(.78,.99),(.01,.99),(.005,.154)][k]
                m.face([a[k],a[l],b[l],b[k]],'ribbon',[(j/7,p),(j/7,q),((j+1)/7,q),((j+1)/7,p)])
def flyer(m):
    def plane(x,y,z):return abs(x)/.95,(y+1.106)/1.9
    def fold(x,y,z):return (y+1.13)/1.98,.2-z/.52
    for j,(y,w,h) in enumerate([(-1.10,.057,-.047),(-.783,.19,-.093),(.15,.641,-.269),(.634,.89,-.38),(.735,.947,-.3)]):
        r=.02+.135*(w-.046)
        q=min(.059,.011+w*.065)
        p=.011+w*.021
        pts=[(0,y,.02),(q,y,.037),(.67*w,y,.025+.075*w),(w,y,r*.73+.025),(w-.012,y,r*.73-.015),(.62*w,y,-.016+.067*w),(p,y,-.022),(p*.71,y,h)]
        if j==0:pts[0]=(0,y,.005)
        if j==4:
            pts=[(u,v+(.065 if i in [3,4] else -.067 if i in (0,1,6,7) else .036),z) for i,(u,v,z) in enumerate(pts)]
        # folded keel with two separated plies, tips turned up
        pts=pts+[(-u,v,z) for u,v,z in pts[:0:-1]]
        a=m.ring(pts)
        if j in (0,4):m.proj(a,'fold',lambda x,y,z:(.5+x/(2*w),.25-z/.55))
        if j:
            for i in range(len(a)):
                l=(i+1)%len(a)
                ids=[last[i],last[l],a[l],a[i]]
                if i in [0,14]:
                    p,q=(.055,.53) if i==0 else (.53,.055)
                    m.face(ids,'fold', [((j-1)/4,p),((j-1)/4,q),(j/4,q),(j/4,p)])
                elif i in (3,11):m.band([last[i],last[l]],[a[i],a[l]],'cream',.05,.9,closed=False)
                elif i==7:m.band([last[i],last[l]],[a[i],a[l]],'fold',.67,.92,closed=False)
                elif i in (6,8):m.proj(ids,'fold',fold)
                else:m.proj(ids,'plane',plane)
        last=a
def crane(m):
    # Origami pockets. Narrow four-sided head sections blend to six through the torso
    def ring4(y,z,w,ay,az):
        return m.ring([(-w,y-ay,z+az),(w,y-ay,z+az),(w,y+ay,z-az),(-w,y+ay,z-az)])
    head=[ring4(-4.5,4.53,.048,.0,.048),ring4(-3.604,5.406,.174,.076,.284),ring4(-3.108,5.39,.22,-.301,.41),ring4(-2.484,2.871,.128,-.458,.148)]
    m.cap(head[0],'ribbon')
    for i in range(3):
        a,b=head[i],head[i+1]
        for j in range(4):
            l=(j+1)%4;f=[a[j],a[l],b[l],b[j]]
            if i==1 and j in (1,3):
                m.proj(f,'neck',lambda x,y,z:((y+3.721)/.934,(5.8-z)/1.18))
            else:
                c='red' if i==0 else 'fold'
                m.face(f,c,[(.063,.27),(.063,.72),(.96,.78),(.95,.39)])
    a=head[-1]
    for i,(y,w,z,h,b,t) in enumerate([(-1.504,.281,1.52,2.29,1.036,1.987),(-.69,.648,1.746,3.407,.307,2.533),(.511,.749,1.68,3.706,0,2.484),(1.56,.312,1.606,2.543,.861,1.975)]):
        ring=m.ring([(-w,y,t),(0,y,h),(w,y,t),(.91*w,y,z-.56),(0,y,b),(-.91*w,y,z-.56)])
        if i==0:
            # stitch the folded neck to the collar
            for f in [[a[0],a[1],ring[1]],[a[1],ring[2],ring[1]],[a[1],a[2],ring[3],ring[2]],[a[2],ring[4],ring[3]],[a[2],a[3],ring[4]],[a[3],ring[5],ring[4]],[a[3],a[0],ring[0],ring[5]],[a[0],ring[1],ring[0]]]:
                m.proj(f,'fold',lambda x,y,z:(.5+x,.19+(3.2-z)*.31))
        else:
            for j in range(6):
                if i==2 and j in (2,5):continue
                l=(j+1)%6
                p,q=[.744,.43,.62,.944,.778,.964,.744][j:j+2]
                m.face([a[j],a[l],ring[l],ring[j]],'crane',[(.823,p),(.823,q),(.964,q),(.964,p)])
        if i==2:
            for s,root in [(1,[a[2],ring[2],ring[3],a[3]]),(-1,[a[0],ring[0],ring[5],a[5]])]:
                def wing(x,y,z):return (abs(x)-.594)/4.253,(4.64-z)/3.61
                prev=root
                for p in [[(1.125,-.633,3.804),(1.128,.412,3.66),(1.34,.919,1.977),(1.32,.637,1.95)],[(2.293,-.361,4.029),(2.36,.018,3.897),(2.791,.686,2.984),(2.742,.504,2.949)],[(4.785,-.054,4.6),(4.8,.087,4.58),(4.756,.136,4.457),(4.72,.008,4.421)]]:
                    q=m.ring([(s*x,y,z) for x,y,z in p])
                    for j in range(4):
                        l=(j+1)%4
                        face=[prev[j],prev[l],q[l],q[j]]
                        if j in (1,3):m.proj(face,'crane',wing)
                        else:
                            p0,p1=(.087,.412) if j==0 else (.482,.789)
                            m.face(face,'fold',[(.072,p0),(.074,p1),(.91,p1),(.94,p0)])
                    prev=q
                m.cap(prev,'cream')
        a=ring
    b=ring4(2.144,2.488,.164,.381,.186)
    for f in [[a[0],a[1],b[0]],[a[1],a[2],b[1],b[0]],[a[2],a[3],b[2],b[1]],[a[3],a[4],b[2]],[a[4],a[5],b[3],b[2]],[a[5],a[0],b[0],b[3]]]:
        m.proj(f,'fold',lambda x,y,z:(.5+x,.13+(z-.66)/3))
    c=ring4(3.7,5.605,.042,.05,.008)
    m.band(b,c,'fold',.083,.838,swap=True)
    m.cap(c,'cream')
