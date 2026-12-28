"""Galley lofts. Local construction dimensions in mm. UVs reference named paintings."""
import numpy as np
from math import cos,sin,pi,sqrt,atan2,radians
TAU=pi*2
def unit(v):
    return v/np.linalg.norm(v)
class Form:
    def __init__(self):
        self.points=[]
        self.faces=[]
    def ring(self,xyz):
        st=len(self.points)
        self.points.extend([tuple(x) for x in xyz])
        return list(range(st,len(self.points)))
    def circle(self,n,r,z,offset=0,at=(0,0),deform=None):
        def pt(a):
            x,y,z1=-sin(a)*r,cos(a)*r,z
            if deform: x,y,z1=deform(a,x,y,z1)
            return (at[0]+x,at[1]+y,z1)
        return self.ring([pt(i*TAU/n+offset) for i in range(n)])
    def face(self,idx,pic,uv):
        self.faces.append((list(idx),pic,list(uv)))
    def wrap(self,r1,r2,pic,t,b,skip=(),u=None,closed=True):
        n=len(r1)
        for i in range(n-(not closed)):
            if i in skip: continue
            j=(i+1)%n
            l,h=(u[i],u[i+1]) if u is not None else (i/n,(i+1)/n)
            self.face([r1[i],r1[j],r2[j],r2[i]],pic,[(l,t),(h,t),(h,b),(l,b)])
    def planar(self,rings,pic,w,h=None,x=0,y=0,cap=True,closed=True,uvf=None):
        if not h:h=w
        def project(i):
            p=self.points[i]
            if uvf: return uvf(np.array(p))
            return ((p[0]-x)/w+.5,(p[1]-y)/h+.5)
        for a,b in zip(rings,rings[1:]):
            for k in range(len(a)-(not closed)):
                j=(k+1)%len(a)
                f=[a[k],a[j],b[j],b[k]]
                self.face(f,pic,map(project,f))
        if cap:self.face(rings[-1],pic,map(project,rings[-1]))
    def disk(self,r,pic='dark',sz=1):
        n=len(r)
        self.face(r,pic,[(.5-.48*sz*sin(TAU*i/n),.5+.48*sz*cos(TAU*i/n)) for i in range(n)])
    def fan(self,dz=0):
        idx,tex,uv=self.faces.pop()
        pos=np.mean([self.points[i] for i in idx],axis=0)
        pos[2]+=dz
        mid=self.ring([pos])[0]
        st=np.mean(uv,axis=0)
        for j,k in enumerate(idx):
            self.face([idx[j-1],k,mid],tex,[uv[j-1],uv[j],st])
    def tube(self,items,n,pic,axis=(0,1,0),phase=0,steer=None):
        # path tuples (xyz, width, depth, paint v). Local second axis = tangent x first.
        pts=np.array([it[0] for it in items],float)
        rings=[]
        for i,(p,w,h,t) in enumerate(items):
            z=unit(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]) if steer is None else unit(np.array(steer[i]))
            y=unit(np.cross(z,axis))
            x=np.cross(y,z)
            rings.append(self.ring([p+w*cos(phase+TAU*k/n)*x+h*sin(phase+TAU*k/n)*y for k in range(n)]))
            if i:self.wrap(rings[i-1],rings[i],pic,items[i-1][3],t)
        return rings
    def connect(self,a,b,pic,t,v):
        # choose rotation and winding for a bridge from a cutout
        opts=[np.roll(s,k) for s in (a,a[::-1]) for k in range(len(a))]
        pts=np.array(self.points)
        start=min(opts,key=lambda s:np.sum((pts[s]-pts[b])**2))
        self.wrap(start,b,pic,t,v)
    def subtransform(self,i,fun):
        self.points[i:]=[tuple(fun(np.array(pt))) for pt in self.points[i:]]
    def stats(self):
        return sum(len(f)-2 for f,p,u in self.faces)
    def trim(self,first,loops,pic,w,h=None,x=0,y=0,uvf=None,end=None):
        # Recut a planar panel around its fittings. Weld their boundary loops.
        from mathutils.geometry import delaunay_2d_cdt
        if uvf is None:uvf=lambda pt:((pt[0]-x)/w+.5,(pt[1]-y)/(h or w)+.5)
        self.faces[first:end if end else first+1]=[]
        ids=sum(loops,[])
        coords=[uvf(np.array(self.points[k])) for k in ids]
        vv=[];off=0
        for loop in loops:
            vv.append(list(range(off,off+len(loop))))
            off+=len(loop)
        edges=[(i,j) for loop in vv for i,j in zip(loop,loop[1:]+loop[:1])]
        v,e,tris,ori,*_=delaunay_2d_cdt(coords,edges,[],0,1e-7)
        assert all(len(o)==1 for o in ori), (pic,len(ids),len(v))
        for tri in tris:
            k=[ori[i][0] for i in tri]
            xx,yy=np.mean([coords[i] for i in k],axis=0)
            if sum(1 for i,j in edges if (coords[i][1]>yy)!=(coords[j][1]>yy) and xx<coords[i][0]+(coords[j][0]-coords[i][0])*(yy-coords[i][1])/(coords[j][1]-coords[i][1]))%2==0:continue
            self.face([ids[i] for i in k],pic,[coords[i] for i in k])

def rect(w,h,r,z,c=3,x=0,y=0):
    pts=[]
    for i,(sx,sy) in enumerate([(-1,1),(-1,-1),(1,-1),(1,1)]):
        for j in range(c+1):
            a=pi*.5*(i+j/c)
            pts.append((x+sx*(w/2-r)-r*sin(a),y+sy*(h/2-r)+r*cos(a),z))
    return pts

def pot(m):
    n=24
    specs=[(259,0,0),(272,12,.045),(273,27,.095),(306,44,.16),(336,77,.24),(350,129,.36),(346,167,.46),(337,199,.54),(321,232,.625),(319,256,.69),(333,269,.75),(332,285,.806),(319,295,.855),(302,292,.9),(294,278,.955),(294,247,1)]
    rings=[m.circle(n,r,z) for r,z,v in specs]
    m.disk(rings[0])
    holes=[4,7,16,19]
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        m.wrap(a,b,'enamel',specs[j][2],specs[j+1][2],holes if j in (6,7) else ())
    m.planar([rings[-1]],'soup',588)
    for s,t in [(-1,4),(1,16)]:
        # Short loop ear handles grow from two openings in the shoulder
        pts=[(347,108,213,32,.069),(362,105,229,23,.16),(394,93,244,25,.267),(406,62,250,23,.367),
             (406,-62,250,23,.633),(394,-93,244,25,.733),(362,-105,229,23,.84),(347,-108,213,32,.931)]
        h=m.tube([((x*s,y,z),r,r,v) for x,y,z,r,v in pts],6,'grip',(0,0,-1),pi/6)
        for ix,k in enumerate([t,t+3][::(-s)]):
            base=[rings[6][k],rings[6][k+1],rings[7][k+1],rings[8][k+1],rings[8][k],rings[7][k]]
            for j,id in enumerate(base):
                x,y,z=m.points[id]
                rad=sqrt(x*x+y*y)
                y=np.sign(y)*(109+np.sign(abs(y)-116)*(41 if j in (2,5) else 22))
                m.points[id]=(s*sqrt(rad**2-y*y),y,z+6)
            m.connect(base,h[-1 if ix else 0],'grip',ix,.931 if ix else .069)

def pan(m):
    n=22
    angle=radians(33.3)
    # two pouring lips
    specs=[(273,0,0),(299,10,.075),(305,26,.16),(337,41,.24),(355,63,.36),(366,95,.52),
           (368,111,.60),(350,110,.696),(340,78,.79),(284,35,1)]
    rings=[]
    for j,(r,z,t) in enumerate(specs):
        def shape(a,x,y,z):
            dif=abs(cos(a-angle))
            f=max(0,1-dif/.246)*[0,0,0,0,.15,.72,1,1,.57,.13,0][j]
            return x*(1+.061*f),y*(1+.061*f),z+11*f
        rings.append(m.circle(n,r,z,angle-pi/n,deform=shape))
    m.disk(rings[0])
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        m.wrap(a,b,'ironside',specs[j][2],specs[j+1][2],[11] if j in (3,4) else ())
    m.planar([rings[-1]],'iron',568)
    base=[rings[3][11],rings[3][12],rings[4][12],rings[5][12],rings[5][11],rings[4][11]]
    spec=[(392,89,42,28,.11),(420,99,44,32,.19),(437,104,38,27,.245),(493,119,34,26,.42),(606,130,46,32,.77),(662,130,50,32,.91),(693,129,35,25,.975),(700,129,21,14,1)]
    handle=m.tube([((r*sin(angle),-r*cos(angle),z),w,h,t) for r,z,w,h,t in spec],6,'panhandle',axis=(cos(angle),sin(angle),0),phase=-pi*.5)
    m.connect(base,handle[0],'panhandle',0,.11)
    m.disk(handle[-1],'end')

def dish(m,dirty=False):
    n=28
    under=[(181,0,0),(199,0,.09),(211,11,.17),(320,31,.77),(341,38,.9),(345,48,1)]
    bot=[m.circle(n,r,z) for r,z,t in under]
    m.disk(bot[0],'porcelain')
    m.fan()
    for j,(a,b) in enumerate(zip(bot,bot[1:])):m.wrap(a,b,'plateside',under[j][2],under[j+1][2])
    top=[bot[-1]]+[m.circle(n,r,z) for r,z in [(333,57),(301,55),(245,46),(212,27)]]
    m.planar(top,'leftovers' if dirty else 'plate',690)
    if not dirty:
        m.fan()
        return
    cut=len(m.faces)-1
    patches=[top[-1]]
    from paint import bits
    for ix,(x,y,w,h,rot) in enumerate(bits):
        ns=[16,16,12,8][ix]
        stack=[]
        for j,(rad,z) in enumerate([(1,27),(.9,47),(.61,70)]):
            def crumb(i):
                a=TAU*i/ns
                u=cos(a)*rad
                v=sin(a)*rad
                cr=1+.065*sin(3*a+.55)+.035*cos(5*a)
                q=z
                if ix==0:
                    v+=.14*u*u
                    v*=cr
                    if u<-.68 and abs(v)<.42: u+=.19
                    u*=1-.14*v
                elif ix==1:
                    u*=cr*(1+.10*(-1)**i)
                    v*=cr*(1+.10*(-1)**i)*(.91+.29*u)
                    q-=abs(v)*6 if j else 0
                elif ix==2:
                    v=v*.73+.37*u*u
                else:u*=cr
                q+=((sin(2*a+ix)*2-1) if j else 0)-(ix==3)*j*3
                return (x+cos(rot)*u*w-sin(rot)*v*h,y+sin(rot)*u*w+cos(rot)*v*h,q)
            stack.append(m.ring([crumb(i) for i in range(ns)]))
        def uvf(p):
            ax,ay=p[:2]-[x,y]
            return .5+(cos(rot)*ax+sin(rot)*ay)/(w*2.65),.5+(-sin(rot)*ax+cos(rot)*ay)/(h*2.85)
        patches.append(stack[0])
        m.planar(stack,'crumb'+str(ix),1,uvf=uvf)
        m.fan(2)

    m.trim(cut,patches,'leftovers',690)

def board(m):
    # two perforated panels around the through-hole
    layers=[(736,556,43,0,0),(760,580,52,11,.25),(760,580,52,46,.70),(738,558,45,60,1)]
    rings=[m.ring(rect(w,h,r,z,2,0,-20)) for w,h,r,z,t in layers]
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        m.wrap(a,b,'boardedge',layers[j][4],layers[j+1][4])
    x,y=-284,174
    holes=[m.circle(10,r,z,pi/13,(x,y)) for r,z in [(41,0),(33,10),(33,50),(43,60)]]
    for j in range(3):m.wrap(holes[j],holes[j+1],'hole',j/3,(j+1)/3)
    panel=len(m.faces)
    upper=rings[3]; boardbottom=rings[0]
    # tapered chef's blade and bolster. Handle sits along the spine.
    outline=[(0,48),(276,48),(301,35),(301,-50),(229,-52),(146,-49),(89,-36),(39,-10)]
    a=m.ring([(x,y,60) for x,y in outline])
    b=m.ring([(x,y,75) for x,y in outline])
    m.wrap(a,b,'bladeedge',0,1,[2],u=[0,.1,.211,.435,.54,.64,.74,.84,1])
    m.planar([b],'blade',301,104,150.5,-1)
    m.fan()
    rings=[]
    base=[a[2],a[3],b[3],b[2]]
    # neck narrows down from the blade to shaft
    for i,(x,y,w,h,v) in enumerate([(320,12,33,13,.06),(332,14,35,13,.16),(345,14,29,13,.22),(392,19,25,13,.51),(446,14,35,13,.82),(479,14,20,13,1)]):
        ring=m.ring([(x,yy,zz) for yy,zz,_ in rect(w*2,h*2,8,0,1,y,79)])
        if rings:m.wrap(rings[-1],ring,'knife',last,v)
        else:
            for k,q in enumerate([base[2],base[1],base[0],base[3]]):
                m.face([q,ring[k*2],ring[k*2+1]],'knife',[((k*2+.5)/8,0),(k/4,v),((k*2+1)/8,v)])
                r=[base[2],base[1],base[0],base[3]][(k+1)%4]
                m.face([q,ring[k*2+1],ring[(k*2+2)%8],r],'knife',[((k*2+.5)/8,0),((k*2+1)/8,v),((k*2+2)/8,v),(min(1,(k*2+2.5)/8),0)])
        rings.append(ring)
        last=v
    m.disk(ring,'end')
    m.fan()
    def setknife(p):
        x,y,z=p
        return (-71+x*.994-y*.11,155+x*.11+y*.994,z)
    m.subtransform(a[0],setknife)
    m.trim(panel,[boardbottom,holes[0]],'underwood',760,580,0,-20,end=panel)
    m.trim(panel,[upper,holes[3],a],'board',760,580,0,-20,end=panel)

def rack(m):
    spec=[(806,36,0,0),(820,36,36,.7),(800,32,50,1)]
    tray=[m.ring(rect(w,w,r,z,1)) for w,r,z,v in spec]
    m.planar([tray[0]],'underwood',820)
    for i in range(2): m.wrap(tray[i],tray[i+1],'rackedge',spec[i][-1],spec[i+1][-1])
    m.planar([tray[-1]],'rack',800)
    cut=len(m.faces)-1
    feet=[tray[-1]]
    for y in [334,-334]:
        mount=[]
        for s in [-1,1]:
            n=6
            specs=[(48,50,0),(27,96,.17),(24,180,.436),(24,219,.56),(39,290,.81),(39,330,.936),(21,350,1)]
            rs=[m.circle(n,r,z,pi/6,(s*334,y)) for r,z,v in specs]
            # Cast foot with a square base, turned stem
            sq=[rs[0][k] for k in (0,1,3,4)]
            for i,k in enumerate([0,1,3,4]):
                j=[1,3,4,6][i]
                m.points[sq[i]]=(s*334+[-39,-39,39,39][i],y+[39,-39,-39,39][i],50)
                if j-k==1:
                    m.face([sq[i],sq[(i+1)%4],rs[1][j%6],rs[1][k]],'post',[(k/6,0),(j/6,0),(j/6,.17),(k/6,.17)])
                else:
                    lo=sq[i];hi=sq[(i+1)%4]
                    top=rs[1]+rs[1]
                    for face,uv in [([lo,hi,top[k+1]],[(k,0),(j,0),(k+1,.17)]),([lo,top[k+1],top[k]],[(k,0),(k+1,.17),(k,.17)]),([hi,top[j],top[k+1]],[(j,0),(j,.17),(k+1,.17)])]:
                        m.face(face,'post',[(q/6,z) for q,z in uv])
            feet.append(sq)
            k=4 if s==-1 else 1
            for i,(a,b) in enumerate(zip(rs,rs[1:])):
                if i:m.wrap(a,b,'post',specs[i][2],specs[i+1][2],[k] if i==2 else ())
            m.disk(rs[-1],'brass')
            mount.append([rs[2][k],rs[2][k+1],rs[3][k+1],rs[3][k]])
        m.connect(mount[0],mount[1],'rail',0,1)

    m.trim(cut,feet,'rack',800)

def sink(m):
    # one rolled rim, filled to near the brim
    shape=[(871,810,88,0,0,0),(900,840,103,0,16,.27),(896,836,102,0,37,.56),(869,808,92,0,48,1),
           (734,665,83,-29,48,0),(709,643,79,-29,36,.48),(700,632,77,-29,20,1)]
    rs=[m.ring(rect(w,h,r,z,2,0,y)) for w,h,r,y,z,v in shape]
    m.disk(rs[0],'porcelain')
    for i in [0,1,2,4,5]:m.wrap(rs[i],rs[i+1],'china' if i<3 else 'chinain',shape[i][-1],shape[i+1][-1])
    cut=len(m.faces)
    deck=rs[3:5]
    m.planar(rs[3:5],'basin',900,840,cap=False)
    m.planar([rs[-1]],'water',700,632,0,-29)
    sheet=len(m.faces)-1
    surface=[rs[-1]]
    # swan neck
    path=[(355,48,37,0),(355,72,50,.035),(355,85,32,.09),(355,239,30,.309),(343,300,29,.399),
          (310,341,29,.484),(264,361,29,.57),(213,355,29,.653),(174,320,28,.741),(157,279,28,.827),
          (157,255,36,.892),(157,227,35,.957),(157,227,23,1)]
    tube=m.tube([((0,y,z),w,w,t) for y,z,w,t in path],8,'tap',axis=(1,0,0),phase=pi/2,
        steer=[(0,0,1)]*4+[(0,-.46,.85),(0,-.82,.58),(0,-1,.1),(0,-.88,-.43),(0,-.57,-.82)]+[(0,0,-1)]*4)
    m.disk(tube[-1])
    deck.append(tube[0])
    for s in [-1,1]:
        specs=[(32,48,0),(36,64,.24),(26,79,.406),(56,99,.59),(56,125,.87),(40,139,1)]
        rs=[m.circle(8,r,z,0,(s*146,354),lambda a,x,y,z:(x*(1+.18*cos(a*4)),y*(1+.18*cos(a*4)),z)) for r,z,t in specs]
        for i in range(5):m.wrap(rs[i],rs[i+1],'valver' if s>0 else 'valveb',specs[i][2],specs[i+1][2])
        deck.append(rs[0])
        m.planar([rs[-1]],'hot' if s>0 else 'cold',95,95,s*146,354)
    from paint import foam
    for x,y,r in foam[:2]+foam[3:4]:
        rs=[m.circle(8,r*f,20+r*z,0,(x,y)) for f,z in [(1,0),(.77,.53),(.44,.72)]]
        surface.append(rs[0])
        m.planar(rs,'bubble',r*2,x=x,y=y)
        m.fan(3)

    m.trim(sheet,surface,'water',700,632,0,-29)
    m.trim(cut,deck,'basin',900,840,end=sheet)

def bin(m):
    # hinge clearance behind the coaming. The lid pivots through deck level in this game.
    def flat(a,x,y,z):
        return x,min(y,291-.055*abs(x)),z
    n=18
    specs=[(380,0,0),(380,50,.28),(366,65,.405),(293,65,.612),(277,52,.74),(271,14,1)]
    rs=[m.circle(n,r,z,deform=flat if j<3 else lambda a,x,y,z:(x,min(y,213-.038*abs(x)),z)) for j,(r,z,v) in enumerate(specs)]
    m.disk(rs[0])
    for j in range(5):
        if j==2:
            flange=len(m.faces)
            m.planar(rs[2:4],'coaming',732,cap=False)
        else:m.wrap(rs[j],rs[j+1],'pewter',specs[j][2],specs[j+1][2])
    floor=rs[-1]
    # cut from a low point on the front lip toward the hinge
    k=n//2
    for i in range(1,n-1):
        m.planar([[floor[k],floor[(k+i)%n],floor[(k+i+1)%n]]],'chute',542)
    st=len(m.points)
    lid=[(302,-14,0),(323,-20,.21),(330,-7,.45),(329,13,.7),(313,23,1)]
    ls=[m.circle(n,r,z) for r,z,t in lid]
    for j in range(4):m.wrap(ls[j],ls[j+1],'lidtrim',lid[j][2],lid[j+1][2])
    lpanel=len(m.faces)
    m.planar([ls[0]],'lid',604)
    m.planar([ls[-1]],'lidback',626)
    m.subtransform(st,lambda p:(60+p[0],313.5-.47*p[1]+.883*p[2],97+.883*p[1]+.47*p[2]))
    deck=rs[2:4]; cover=[ls[0]]
    for x in [-51,123]:
        a=m.ring([(x+q,y,65) for q,y in [(-33,222),(33,222),(33,265),(-33,265)]])
        b=m.ring([(x+q,y,z) for q,y,z in [(-34,227,92),(34,227,92),(34,271,74),(-34,271,74)]])
        c=m.ring([(x+q,y,z) for q,y,z in [(-33,253,122),(33,253,122),(33,280,84),(-33,280,84)]])
        d=m.ring([(x+q,313.5-.47*y-.883*14,97+.883*y-.47*14) for q,y in [(-30,38),(30,38),(30,-10),(-30,-10)]])
        for r1,r2,i,j in [(a,b,0,.31),(b,c,.31,.68),(c,d,.68,1)]:m.wrap(r1,r2,'hinge',i,j)
        deck.append(a)
        cover.append(d)
    m.trim(lpanel,cover,'lid',604,uvf=lambda p:((p[0]-60)/606+.5,(-.47*(p[1]-313.5)+.883*(p[2]-97))/606+.5))
    m.trim(flange,deck,'coaming',732,end=flange+n)

def tray(m,openfront):
    # s = outside edge, inset corner distance, height, texture V
    w,h=(850,845) if openfront else (980,950)
    if openfront:
        # U-shaped gunwale. Separate contours meet at the open threshold.
        spec=[(11,39,0,0),(0,40,12,.062),(0,40,151,.37),(10,38,170,.46),(47,35,167,.56),(59,32,154,.633),(59,32,52,.95),(72,24,38,1)]
        loops=[]
        for j,(d,r,z,t) in enumerate(spec):
            pts=rect(w-2*d,h-2*d,r,z,2)
            pts=pts[9:]+pts[:3]
            # right back corner starts on the right. add sides
            pts=[(w/2-d,-h/2+(12 if j in [0,3,4,7] else 0),z)]+pts+[(-w/2+d,-h/2+(12 if j in [0,3,4,7] else 0),z)]
            loops.append(m.ring(pts))
        us=[0,.315,.328,.339,.661,.672,.685,1]
        for i in range(7):m.wrap(loops[i],loops[i+1],'backwall',spec[i][3],spec[i+1][3],u=us,closed=False)
        m.planar([loops[0]],'underwood',w,h)
        m.planar([loops[-1]],'backfloor',w-144,h-84,0,-30)
        for ix in [0,-1]:
            f=[r[ix] for r in loops]+m.ring([((w/2-72)*(1 if ix==0 else -1),-h/2+12,0)])
            m.face(f,'endpost',[(.13,0),(.01,.10),(.01,.89),(.15,1),(.74,1),(.88,.9),(.88,.31),(1,.228),(1,0)])
        # connect threshold into the ends without a T-junction
        a,b=len(m.points)-2,len(m.points)-1
        k,tex,uv=m.faces[-4]
        for v in [b,a]:
            k.append(v)
            p=m.points[v]
            uv.append((p[0]/w+.5,p[1]/h+.5))
        m.face([a,b,loops[-1][-1],loops[-1][0]],'boardedge',[(0,0),(1,0),(1,1),(0,1)])
    else:
        spec=[(13,37,0,0),(0,42,14,.06),(0,42,132,.365),(11,39,148,.43),(58,30,148,.565),(72,29,134,.635),(72,29,40,.955),(85,22,26,1)]
        rings=[]
        for j,(d,r,z,t) in enumerate(spec):
            pts=rect(w-2*d,h-2*d,r,z,2)
            ps=[]
            for k in range(4):
                group=pts[k*3:k*3+3]
                for x,y,_ in group:
                    ps.append((x,y,z+[-5,-3,9,17,17,8,0,0][j]))
                x,y,_=group[-1]
                xx,yy,_=pts[((k+1)%4)*3]
                for f in [.09,.13,.87,.91]:
                    ps.append((x+(xx-x)*f,y+(yy-y)*f,z+([-5,-3,9,17,17,8,0,0][j] if f in [.09,.91] else 0)))
            rings.append(m.ring(ps))
        u=[k/4+v/4 for k in range(4) for v in [0,.038,.076,.162,.199,.877,.914]]+[1]
        for i in range(7):
            for k in range(4):
                a=rings[i]+rings[i]
                b=rings[i+1]+rings[i+1]
                m.wrap(a[k*7:k*7+8],b[k*7:k*7+8],'wall',spec[i][-1],spec[i+1][-1],closed=False,u=[j*4 for j in u[:8]])
        m.planar([rings[0]],'underwood',w,h)
        m.fan()
        m.planar([rings[-1]],'floor',w-170,h-170)
        m.fan()

def barrel(m):
    n=20
    section=[(281,20,0),(302,34,.024),(323,123,.134),(340,133,.153),(347,151,.177),(354,196,.232),(342,212,.25),(360,384,.47),(357,492,.602),(344,608,.744),(356,619,.762),(353,673,.83),(340,690,.851),(328,692,.867),(300,786,.98),(286,800,1)]
    rs=[]
    for i,(r,z,t) in enumerate(section):
        rs.append(m.circle(n,r,z,deform=lambda a,x,y,z:(x,y,z+((cos(3*a+.55)+sin(a*7))*3 if i>=14 else 0))))
    m.disk(rs[0],'underwood')
    for i in range(len(rs)-1):m.wrap(rs[i],rs[i+1],'staves',section[i][2],section[i+1][2])
    m.planar([rs[-1],m.circle(n,248,799),m.circle(n,243,764)],'head',572)

def bollard(m):
    n=16
    profile=[(179,0,0),(200,50,.117),(184,64,.152),(131,70,.243),(117,94,.3),(116,268,.61),(168,302,.704),(187,322,.757),(192,351,.832),(181,380,.913),(151,400,1)]
    rs=[]
    for j,(r,z,v) in enumerate(profile):
        def shape(a,x,y,z):
            f=1 if j>2 else 1/(abs(sin(a))**5+abs(cos(a))**5)**.2
            return x*f,y*f,z
        rs.append(m.circle(n,r,z,deform=shape))
    m.disk(rs[0])
    m.fan()
    for j in range(len(rs)-1):
        if j==2:m.planar(rs[2:4],'foot',368,cap=False)
        elif j!=4:m.wrap(rs[j],rs[j+1],'bitts',profile[j][2],profile[j+1][2])
    m.planar([rs[-1]],'crown',302)
    # two compressed turns, rising and falling gently around the post
    lower=rs[4]
    knot=[(116,121,.084),(151,114,.258),(178,129,.385),(186,151,.5),(173,174,.64),(149,181,.771),(178,191,.35),(184,215,.5),(170,238,.62),(143,245,.78),(116,235,.92)]
    for i,(r,z,v) in enumerate(knot):
        def rope(a,x,y,z):
            f=1+.017*cos(5*a+i*.22)
            return x*f,y*f,z+10*sin(a-.64)+2*cos(2*a)
        ring=m.circle(n,r,z,deform=rope)
        if i==0:m.wrap(lower,ring,'bitts',.3,.39)
        else:m.wrap(lower,ring,'rope',.227 if i==6 else knot[i-1][-1],v)
        lower=ring
    m.wrap(lower,rs[5],'bitts',.531,.61)

def buoy(m):
    n=32
    rings=[]
    for i in range(9):
        a=i*TAU/9
        def shape(t,x,y,z):
            b=(t/TAU*4+.5)%1
            mult=1.043 if .349<b<.651 else 1
            rad=224-81*mult*cos(a)
            return x*rad,y*rad,-88.4*mult*sin(a)
        rings.append(m.circle(n,1,0,deform=shape))
    for i in range(9):
        m.wrap(rings[i],rings[(i+1)%9],'canvas',i/9,(i+1)/9,[j for j in range(n) if j%8 in (0,7) and i==4])
    rope=[]
    for i in range(6):
        a=(i-.5)*TAU/6
        rope.append(m.circle(24,336-15*cos(a),-15*sin(a)))
    for i in range(6):
        m.wrap(rope[i],rope[(i+1)%6],'lifeline',i/6,(i+1)/6,[j for j in range(24) if j%6 in (0,5) and i==0])
    for j in range(4):
        k,h=8*j,6*j
        a=[rings[4][k-1],rings[4][k],rings[4][k+1],rings[5][k+1],rings[5][k],rings[5][k-1]]
        b=[rope[1][h-1],rope[1][h],rope[1][h+1],rope[0][h+1],rope[0][h],rope[0][h-1]]
        m.wrap(a,b,'hinge',0,1)
    m.subtransform(0,lambda p:(p[0],-p[2],p[1]))
