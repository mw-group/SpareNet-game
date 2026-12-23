"""Control cage, in metres, built in Blender. UV coordinates here are in paint pixels from the top left."""
import bpy,bmesh,numpy as np
from math import sin,cos,pi,exp,sqrt,atan2,radians
from mathutils import Vector
TAU=2*pi
def sat(t):return max(0,min(1,t))
def smooth(t):
    t=sat(t)
    return t*t*(3-2*t)
def mix(a,b,t):return a*(1-t)+b*t
def wt(*pairs):return {k:v for k,v in pairs if v>1.e-7}
def trans(a,b,t):
    t=smooth(t)
    return wt((a,1-t),(b,t))
def sp(a,p=.8):return np.sign(a)*abs(a)**p
def gauss(x,c,r):return exp(-((x-c)/r)**2)
def cr(t,keys):return np.interp(t,*zip(*keys))
boxes={}
class Studio:
    def __init__(self,obj):
        self.obj=obj
        self.b=bmesh.new()
        self.labels=self.b.faces.layers.int.new('cloth')
        self.tex=self.b.loops.layers.uv.new('Post')
        self.weights=self.b.verts.layers.deform.new()
        self.names={g.name:g.index for g in obj.vertex_groups}
        self.locks=0
    def v(self,p,w='head'):
        v=self.b.verts.new(p)
        if isinstance(w,str):w={w:1}
        for k,val in w.items():v[self.weights][self.names[k]]=val
        return v
    def patch(self,name,box):
        self.box=boxes[name]=box
        self.part=list(boxes).index(name)
    def panel(self,vs,uv):
        face=self.b.faces.new(vs)
        face[self.labels]=self.part
        x,y,w,h=self.box
        for l,(u,v) in zip(face.loops,uv):l[self.tex].uv=((x+w*u)/1024,1-(y+h*v)/1024)
        face.smooth=True
    def grid(self,loops,lo,hi,y=None,skip=None,flip=False,x=None):
        n=len(loops)-1
        if y is None:y=[j/n for j in range(n+1)]
        for j,(a,b) in enumerate(zip(loops,loops[1:])):
            for i in range(lo,hi):
                if skip and skip(i,j):continue
                u=(i-lo)/(hi-lo); v=(i+1-lo)/(hi-lo)
                if x is not None:u,v=x[i-lo:i-lo+2]
                if flip:u,v=1-u,1-v
                self.panel((a[i%len(a)],a[(i+1)%len(a)],b[(i+1)%len(b)],b[i%len(b)]),((u,y[j]),(v,y[j]),(v,y[j+1]),(u,y[j+1])))
    def fan(self,a,k,row,end,offset=0):
        n=len(a)
        for i in range(n):
            self.panel((a[(i+offset)%n],a[(i+1+offset)%n],k),((i/n,row),((i+1)/n,row),((i+.5)/n,end)))
    def cap(self,a,name,box,w):
        self.patch(name,box)
        k=self.v(sum((i.co for i in a),Vector())/len(a),w)
        def uv(i):return .5+.5*sin(TAU*i/len(a)),.5-.5*cos(TAU*i/len(a))
        for i in range(len(a)):
            self.panel((a[i],a[(i+1)%len(a)],k),(uv(i),uv(i+1),(.5,.5)))
    def finish(self):
        b=self.b
        bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS')
        print('CONTROL',len(b.verts),len(b.faces),'tris',sum(len(f.verts)-2 for f in b.faces),'open edges',len([e for e in b.edges if e.is_boundary]))
        assert not [e for e in b.edges if len(e.link_faces)>2]
        bmesh.ops.recalc_face_normals(b,faces=b.faces[:])
        cape=[f for f in b.faces if all(673-.1<=l[self.tex].uv.x*1024 and 317-.1<=(1-l[self.tex].uv.y)*1024<=738.1 for l in f.loops)]
        if sum(f.normal.y*f.calc_area() for f in cape)<0:bmesh.ops.reverse_faces(b,faces=cape)
        for e in b.edges:
            if not e.is_manifold:e.seam=True
            else:
                v=e.verts[0]
                a,d=[next(l[self.tex].uv for l in f.loops if l.vert==v) for f in e.link_faces]
                e.seam=(a-d).length>.0001
        b.to_mesh(self.obj.data)
        b.free()
        self.obj.data.update()
        return self.obj

def sculpt(obj):
    m=Studio(obj)
    # Belt, bloused upper tunic, draped mantle and neck. Shoulder sockets are open.
    T=[]
    profiles=[ # z, half width, front to centre, back to centre
    (.557,.166,.125,.121),(.54,.202,.155,.149),(.564,.202,.156,.15),
    (.657,.165,.122,.119),(.716,.147,.111,.105),(.726,.158,.121,.115),
    (.779,.154,.118,.115),(.787,.145,.109,.109),(.81,.165,.128,.123),
    (.856,.154,.119,.115),(.906,.167,.126,.118),(.997,.207,.135,.125),
    (1.057,.219,.134,.128),(1.064,.23,.146,.139),(1.092,.23,.163,.153),
    (1.115,.195,.145,.137),(1.124,.184,.168,.155),(1.166,.161,.147,.139),
    (1.155,.111,.102,.097),(1.141,.071,.068,.069),(1.217,.063,.067,.068)]
    for j,(z,rx,rf,rb) in enumerate(profiles):
        loop=[]
        for i in range(16):
            t=TAU*i/16;sn=sin(t);co=cos(t)
            fold=sin(6*t+.6*j)*.006+sin(9*t-j*.31)*.003
            dz=dr=0
            if j<5:
                dr=fold*(1-j*.2)
                dz=(.008*cos(3*t)+.026*gauss(t,0,.18))*(1-j*.24)
            if 8<=j<12:dr=fold
            if j>=12 and j<=18:
                v=j-12
                dz=([-.075,-.079,-.057,-.041,-.037,-.018,-.022][v]*abs(co)**2+
                    [-.04,-.04,-.037,.025,.03,.025,.018][v]*sin(2*t) +.007*sin(t*3+.7*j))
                dr=.005*sin(3*t+j*.5)
            if j==11:dz=-.035*sn**4-.041*co**2-.018*sin(t*2)
            x=(rx+dr)*sn; y=-((rf if co>0 else rb)+dr)*co
            if j>=18:y-=.008
            if j<9:w=trans('hips','spine',(z-.665)/.15)
            elif j<13:w=trans('spine','chest',(z-.795)/.14)
            else:w={'chest':1}
            if j in (10,11,12,13,14,15):
                r=[.14,.38,.52,.42,.28,.15][j-10]*smooth((abs(sn)-.42)/.55)
                if r:w={k:v*(1-r) for k,v in w.items()};w['arm'+('R' if sn>0 else 'L')]=r
            if j>17:w=trans('chest','neck',(j-17)/2)
            if j==20:w={'neck':.52,'head':.48}
            loop.append(m.v((x,y,z+dz),w))
        T.append(loop)
    m.patch('coat',(6,317,313,329))
    m.grid(T,-8,8,[0,.025,.048,.195,.29,.308,.40,.418,.456,.53,.64,.723,.79,.807,.841,.874,.89,.937,.956,.975,1],lambda i,j:10<=j<12 and 2<=abs(i+.5)<6)
    # Four-edge saddle from front to back, shared by both thigh openings.
    bridge=[m.v((0,y,z),{'hips':1}) for y,z in [(.052,.546),(0,.54),(-.054,.552)]]
    for side in (-1,1):
        h=int(side>0);s='R' if h else 'L'
        L=[[T[0][(side*(i+2))%16] if i<=6 else bridge[i-7] if i<=9 else T[0][side*(i-10)] for i in range(12)]]
        # Leg to shoe through a flared, pointed turned cuff. Toe springs up at its end.
        for j,(z,x,y,rx,ry) in enumerate([
            (.515,.089,-.003,.078,.094),(.457,.093,-.007,.078,.087),
            (.392,.094,-.012,.071,.079),(.362,.094,-.019,.07,.074),
            (.334,.096,-.007,.063,.069),(.305,.096,.004,.076,.077),
            (.278,.094,.004,.061,.067),(.282,.095,.005,.088,.096),
            (.272,.105,.004,.099,.106),(.19,.11,.003,.104,.11),
            (.167,.111,.002,.105,.111),(.181,.105,.001,.074,.076),
            (.156,.106,.002,.078,.082),(.147,.112,-.016,.085,.103),
            (.132,.116,-.073,.096,.157),(.092,.116,-.076,.102,.17),
            (.047,.116,-.074,.103,.17),(.043,.116,-.074,.108,.173),
            (.012,.116,-.074,.108,.174),(0,.116,-.074,.104,.169)]):
            ring=[]
            for i in range(12):
                a=i*pi/6; c=cos(a);ss=sin(a);dz=0
                if j in (2,4,5):dz=.012*sin(a*2+j*2)
                if 8<=j<=11:dz=.042*max(0,c)**3-.013*ss
                if j>=14:dz=(.013*max(c,0)**4-.016*max(0,c) if j<16 else .013*max(c,0)**4+.009*max(0,-cos(2*a))**4*(j>17))
                if j==14:dz-=.012*(1-c)
                u=rx*sp(ss,.78 if j>=14 else 1)*(1+(.11*c if j>=14 else 0))
                v=y-ry*sp(c,.78 if j>=14 else 1)
                if j<2:w=trans('hips','leg'+s,(.633-z)/.144)
                elif j<7:w=trans('leg'+s,'shin'+s,(.425-z)/.134)
                else:w=trans('shin'+s,'foot'+s,(.179-z)/.087)
                ring.append(m.v((side*(x+u-.14*v),v,z+dz),w))
            L.append(ring)
        m.patch('leg'+s,(331+h*171,317,159,329))
        m.grid(L,-6,6,[0,.076,.17,.268,.316,.36,.41,.46,.481,.502,.59,.61,.637,.7,.74,.80,.845,.911,.922,.984,1])
        m.cap(L[-1],'sole'+s,(907+h*61,750,50,128),'foot'+s)
        arm(m,T,s,side,h)
    head(m,T[-1])
    cloak(m,T)
    bag(m)
    return m.finish()

def arm(m,T,s,side,h):
    def t(j,i):return T[j][side*i]
    A=[[t(j,i) for j,i in [(11,2),(12,2),(12,3),(12,4),(12,5),(12,6),(11,6),(10,6),(10,5),(10,4),(10,3),(10,2)]]]
    # Along the humerus and radius; step out at the rolled sleeve and glove cuff.
    profile=[(.07,.114,.119),(.104,.117,.121),(.159,.094,.097),(.192,.079,.078),
             (.201,.061,.061),(.215,.066,.067),(.255,.062,.064),(.261,.046,.047),
             (.282,.042,.046),(.344,.037,.039),(.394,.032,.035),(.416,.035,.041),
             (.45,.05,.069),(.49,.041,.067)]
    if s=='L':profile[5:]=[(.213,.062,.063),(.223,.098,.102),(.24,.105,.106),(.31,.096,.099),(.332,.093,.095),(.327,.055,.059),(.375,.052,.054),(.399,.055,.053),(.421,.048,.058),(.455,.065,.078),(.495,.063,.072),(.526,.052,.058),(.539,.028,.039)]
    for j,(d,r,depth) in enumerate(profile):
        loop=[]
        for i in range(12):
            a=i*pi/6;c=cos(a);q=sin(a)
            off=.008*sin(3*a+j) if j<4 else 0
            if j<=2:off+=(.019*q+.008*c)*[.5,1,.6][j]
            l=d+off
            x=.175+.5736*l;z=1.02-.81915*l;y=-max(0,l-.21)*.079
            if s=='L' and j>=13:
                x=mix(x,.438,smooth((l-.4)/.096)); z+=.012*smooth((l-.43)/.09)
                y-=.009; q=sp(q,.79); c=sp(c,.76)
            if s=='R' and j>=12:
                x-=.01*smooth((l-.45)/.058)
                z+=(.021*(1-c)-.008)*smooth((l-.461)/.105)
                y-=.013
                if j==13:q=sp(q,.65);z-=.017*q
            if j<4:r1=r+.009*sin(4*a+j)
            else:r1=r
            if l<.14:w=trans('chest','arm'+s,(l+.038)/.147)
            elif l<.31:w=trans('arm'+s,'fore'+s,(l-.146)/.135)
            else:w=trans('fore'+s,'hand'+s,(l-.348)/.088)
            loop.append(m.v((side*(x+.819*q*r1),y-depth*c,z+.574*q*r1),w))
        A.append(loop)
    m.patch('arm'+s,(6+h*172,658,160,360 if not h else 302))
    yy=[0,.105,.21,.29,.33,.351,.38,.401,.428,.55,.583,.61,.683,.728,.767,.82,.888,.935,.96] if not h else [0,.105,.21,.29,.33,.351,.38,.452,.473,.512,.617,.699,.737,.805,.862]
    if h:yy=np.array(yy)*350/302
    b=len(A)-(4 if h else 6)
    m.grid(A,-4,8,yy,lambda i,j: b<=j<b+2 and -1<=i<1)
    if h:
        fingers(m,A[-1])
    else:
        k=m.v(np.mean([i.co for i in A[-1]],0)+np.array([-.008*side,-.003,-.014]),{'hand'+s:1})
        for i in range(-4,8):
            m.panel((A[-1][i],A[-1][i+1],k),(((i+4)/12,.96),((i+5)/12,.96),((i+4.5)/12,1)))
    # Thumb web, proximal knuckle and tapered pad.
    H=[[A[j][i] for j,i in [(b,-1),(b,0),(b,1),(b+1,1),(b+2,1),(b+2,0),(b+2,-1),(b+1,-1)]]]
    if not h:
        track=[(.417,-.106,.653,.032),(.393,-.125,.635,.027),(.382,-.125,.609,.022)]
    else:
        track=[(.416,-.092,.641,.025),(.397,-.117,.613,.022),(.39,-.121,.583,.016)]
    for j,(x,y,z,r) in enumerate(track):
        ring=[]
        t=Vector([( -.41,-.85,-.34),(-.46,-.44,-.8),(-.18,.075,-.98)][j]).normalized()
        upper=Vector((-.52,0,.85))
        sideway=t.cross(upper).normalized()*-1
        upper=sideway.cross(t).normalized()*-1
        for i in range(8):
            a=(i-1)*pi/4
            X,Y,Z=Vector((x,y,z))+r*(sin(a)*sideway+cos(a)*upper)
            ring.append(m.v((side*X,Y,Z),'hand'+s))
        H.append(ring)
    m.patch('thumb'+s,(673+h*65,949,53,69))
    m.grid(H,0,8,[0,.45,.72,.87])
    k=m.v((side*(x+.003),y+.004,z-.014),{'hand'+s:1})
    for i in range(8):
        m.panel((H[-1][i],H[-1][(i+1)%8],k),((i/8,.87),((i+1)/8,.87),((i+.5)/8,1)))

def fingers(m,A):
    # Continue the palm topology over the interdigital webs into four curled fingers.
    mid=[m.v(A[i].co.lerp(A[-i].co,.5)+Vector((0,0,-.006)),'handR') for i in (2,3,4)]
    loops=[[A[0],A[1],A[2],mid[0],A[-2],A[-1]],
           [mid[0],A[2],A[3],mid[1],A[-3],A[-2]],
           [mid[1],A[3],A[4],mid[2],A[-4],A[-3]],
           [mid[2],A[4],A[5],A[6],A[-5],A[-4]]]
    for k,base in enumerate(loops):
        y=-.083+k*.033
        x=.456-k*.002
        extent=[.082,.093,.085,.067][k]
        r=[.0167,.017,.0162,.0145][k]
        rings=[base]
        for j,t in enumerate([.26,.59,.86]):
            row=[];a=t*.88-.18
            for i in range(6):
                ang=TAU*i/6
                X=x+.012*sin(pi*t)-.016*t*t+sin(ang)*cos(a)*r*1.37
                Y=y-cos(ang)*r*(1.05-j*.075)+(k-1.5)*t*.0024
                Z=.619-extent*t-sin(a)*sin(ang)*r+.004*k
                row.append(m.v((X,Y,Z),'handR'))
            rings.append(row)
        m.patch('finger'+str(k),(178+k*43,973,31,45))
        m.grid(rings,0,6,[0,.27,.59,.86])
        m.fan(rings[-1],m.v((x-.022,y+(k-1.5)*.0024,.619-extent+.004*k),'handR'),.86,1)

def edgepatch(F,x0,x1,y0,y1):
    # A loop around a rectangular opening in the cage.
    return ([F[y0][x%len(F[y0])] for x in range(x0,x1)]+[F[y][x1%len(F[y])] for y in range(y0,y1)]+
            [F[y1][x%len(F[y1])] for x in range(x1,x0,-1)]+[F[y][x0%len(F[y])] for y in range(y1,y0,-1)])

def tuft(m,root,path,axis,swivel=0):
    # Pull the hair out of the scalp itself, rotate the ridge along a curved spine.
    base=sum((p.co for p in root),Vector())/len(root)
    dirs=[p.co-base for p in root]
    pts=[base]+[Vector(r[:3]) for r in path]
    rings=[root];n=len(root)
    for j,(_,_,_,w,d) in enumerate(path[:-1]):
        P=pts[j+1]
        t=(pts[j+2]-pts[j]).normalized()
        a=Vector(axis).cross(t).normalized()
        b=t.cross(a)
        if j==0:
            # Fit the first cross section to the opening, in either winding.
            _,sign,angle=max((sum(dirs[i].normalized().dot(a*cos(q+s*i*TAU/n)+b*sin(q+s*i*TAU/n)) for i in range(n)),s,q) for s in [-1,1] for q in [TAU*k/(n*2) for k in range(n*2)])
        ring=[]
        for i in range(n):
            q=angle+sign*i*TAU/n+j*swivel
            ring.append(m.v(P+w*cos(q)*a+d*sin(q)*b))
        rings.append(ring)
    k=m.locks;m.locks+=1
    m.patch('wave'+str(k),(350+k%4*81,658+k//4*93,69,81))
    m.grid(rings,0,n,np.linspace(0,.84,len(rings)))
    m.fan(rings[-1],m.v(pts[-1]),.84,1)

def head(m,neck):
    F=[];N=28
    # The middle columns crowd together over the bridge and spread at the cheeks.
    levels=[ # z,halfwidth,chin to hairline profile,back
    (1.216,.098,.171,.122),(1.23,.132,.198,.159),(1.267,.167,.209,.181),
    (1.30,.179,.221,.197),(1.325,.191,.21,.208),(1.346,.197,.211,.215),
    (1.364,.20,.208,.219),(1.388,.204,.203,.221),(1.42,.206,.194,.221),
    (1.461,.209,.207,.22),(1.504,.212,.218,.218),(1.552,.21,.215,.215),(1.601,.207,.209,.206)]
    for j,(z,rx,front,rear) in enumerate(levels):
        row=[]
        for i in range(N):
            ix=i if i<=N//2 else i-N;side=1 if ix>=0 else -1
            a=abs(ix)
            if a<=8:
                u=[0,.065,.145,.27,.43,.60,.75,.90,1][a]
                x=rx*u*side
                y=-.012-(front-.012)*sqrt(max(0,1-u**2))**.82
                y+=.015*gauss(u,.45,.24)*gauss(j,8,1.5)-.009*gauss(u,.41,.19)*gauss(j,8,.58)
                y-=.008*gauss(u,.55,.29)*gauss(j,5,1.5)
                y-=[0,0,0,0,.008,.037,.028,.014,.008,.004,0,0,0][j]*gauss(x,0,.023)
                y-=.005*gauss(x,0,.029)*gauss(j,3,.65)
                dz=.042*u**1.94*gauss(j,0,2.5)+.012*u*u*gauss(j,2,1.55)
            else:
                t=(a-8)*pi/12
                ridge=.018*sin(ix*2.85+j*.58+.7)+.009*sin(ix*1.6+j*.4)
                x=(rx+ridge+.026)*cos(t)*side
                y=-.012+(rear+ridge+.013)*sin(t)
                dz=.046*gauss(j,0,2)+.012*sin(3.4*ix)*gauss(j,0,2)
            dz+=smooth((j-7)/5)*(.39*x-.27*y-.054)
            if a>=7:dz-=.01*smooth((j-7)/5)
            row.append(m.v((x,y,z+dz),{'head':.82,'neck':.18} if j==0 else 'head'))
        F.append(row)
    # Jaw to neck transition
    m.patch('jaw',(803,949,215,69))
    a=b=0
    while a<16 or b<N:
        va=(a+1)/16;vb=(b+1)/N
        ps=[neck[(a+8)%16]];uv=[(a/16,0)]
        if va<=vb:
            a+=1;ps.append(neck[(a+8)%16]);uv.append((a/16,0))
        if vb<=va:ps.append(F[0][(b+1+14)%N]);uv.append((vb,1))
        ps.append(F[0][(b+14)%N]);uv.append((b/N,1))
        if vb<=va:b+=1
        m.panel(ps,uv)
    holes=[]
    def lock(x0,x1,y0,y1,path,axis=(0,-1,0),swivel=.07):
        holes.extend([(i%N,j) for i in range(x0,x1) for j in range(y0,y1)])
        tuft(m,edgepatch(F,x0,x1,y0,y1),path,axis,swivel)
    # Long swept forelock, reverse curl, and flyaway ends
    lock(-5,1,10,12,[(-.062,-.226,1.552,.04,.034),(-.128,-.225,1.526,.044,.035),(-.189,-.203,1.509,.032,.032),(-.254,-.143,1.547,0,0)])
    lock(1,4,10,12,[(.074,-.238,1.603,.045,.04),(.046,-.268,1.585,.049,.044),(.009,-.282,1.556,.045,.036),(-.003,-.274,1.5,.026,.022),(.014,-.247,1.444,0,0)],swivel=-.1)
    lock(4,6,10,12,[(.147,-.193,1.61,.042,.032),(.212,-.162,1.665,.041,.034),(.234,-.125,1.721,.025,.023),(.214,-.115,1.782,0,0)])
    lock(6,8,10,12,[(.217,-.126,1.579,.058,.05),(.282,-.11,1.54,.054,.05),(.334,-.085,1.558,.033,.032),(.36,-.052,1.618,0,0)])
    lock(6,8,7,10,[(.231,-.138,1.48,.06,.048),(.267,-.128,1.41,.057,.045),(.321,-.104,1.385,.037,.034),(.39,-.081,1.44,0,0)])
    lock(-8,-5,9,12,[(-.192,-.123,1.46,.033,.033),(-.245,-.105,1.419,.037,.035),(-.277,-.07,1.409,.02,.027),(-.303,-.021,1.419,0,0)])
    for s in (-1,1):
        def paired(i,k,j,l,path,axis):
            lock(*sorted([s*i,s*k]),j,l,[(s*x,y,z,w,d) for x,y,z,w,d in path],(s*axis[0],axis[1],axis[2]))
        paired(6,8,5,7,[(.176,-.154,1.385,.028,.025),(.164,-.155,1.34,.022,.019),(.178,-.133,1.311,0,0)],(.8,-.5,0))
        paired(9,11,3,7,[(.244,.087,1.388,.065,.056),(.276,.084,1.33,.058,.045),(.28,.053,1.277,.035,.03),(.25,.008,1.258,0,0)],(1,0,0))
        paired(9,11,0,3,[(.192,.083,1.257,.051,.043),(.222,.068,1.214,.045,.033),(.268,.042,1.21,.025,.023),(.302,.014,1.24,0,0)],(.6,1,0))
        paired(11,14,0,3,[(.111,.21,1.27,.061,.056),(.119,.199,1.212,.056,.047),(.153,.163,1.177,.035,.026),(.206,.129,1.184,0,0)],(0,1,0))
        # ear bowl, helix
        i0,i1=sorted([s*7,s*9])
        holes.extend([(i%N,j) for i in range(i0,i1) for j in range(2,5)])
        loop=edgepatch(F,i0,i1,2,5)
        E=[loop]
        for dx,y,z,rx,rz in [( .21,-.041,1.355,.049,.058),(.215,-.072,1.354,.05,.057),(.213,-.085,1.353,.033,.039),(.208,-.068,1.35,.021,.027)]:
            row=[]
            for i in range(10):
                q=(i-1)*TAU/10*s
                row.append(m.v((s*(dx+rx*sin(q)-.009*cos(q)),y+.5*rx*sin(q),z-rz*cos(q))))
            E.append(row)
        m.patch('ear'+str(s),(907+61*(s>0),890,50,47))
        m.grid(E,0,10,[0,.22,.47,.67,.85])
        m.fan(E[-1],m.v((s*.204,-.064,1.348)),.85,1)
    def skip(i,j):return (i%N,j) in holes
    m.patch('face',(6,6,301,299))
    us=[0,.05,.125,.2,.285,.365,.4275,.4675,.5,.5325,.5725,.635,.715,.8,.875,.95,1]
    m.grid(F,-8,8,[1,.951,.858,.782,.72,.662,.61,.56,.476,.368,.26,.127,0],skip,x=us)
    m.patch('mane',(319,6,219,299))
    m.grid(F,8,20,np.linspace(1,0,13),skip)
    beret(m,F[-1])

def beret(m,edge):
    B=[edge]
    # tilted band under the rolled crown, soft drooping left side
    for j,(x,y,z,rx,ry,slope,bias) in enumerate([
    (0,0,1.551,.216,.219,.395,-.26),(-.002,0,1.566,.232,.227,.40,-.26),
    (-.006,.001,1.594,.235,.233,.40,-.26),(-.024,.007,1.593,.251,.253,.415,-.23),
    (-.093,.015,1.571,.307,.289,.43,-.185),(-.116,.014,1.59,.327,.304,.45,-.162),
    (-.123,.013,1.645,.317,.295,.455,-.13),(-.114,.014,1.705,.272,.26,.437,-.097),
    (-.104,.018,1.746,.208,.2,.414,-.061),(-.095,.014,1.77,.121,.129,.365,-.048),
    (-.091,.015,1.775,.037,.04,.29,-.04),
    (-.1,.015,1.787,.014,.015,.39,0),(-.127,.017,1.818,.016,.017,.47,0),(-.148,.018,1.826,.016,.016,.68,0)]):
        R=[]
        for i in range(28):
            t=TAU*i/28
            # spread the angles toward sides gradually from facial loops
            if j<4:
                t0=atan2(edge[i].co.x,-edge[i].co.y)
                t+=atan2(sin(t0-t),cos(t0-t))*(1-j*.25)
            q=sin(t);c=cos(t)
            puff=gauss(j,6.8,2.4)
            dr=puff*(.013*sin(t*5+j*.38)+.008*cos(7*t-j*.32))
            X=x+(rx+dr)*q
            Y=y-(ry+dr)*c
            Z=z+slope*(X-x)+bias*(Y-y)+.007*puff*sin(4*t+.3*j)
            if 3<=j<=7:
                # tuck right temple up, sag over left ear
                f=gauss(j,4,1.9)*smooth((q+.65)/1.4)
                X+=.018*f
                Z+=.054*f
            R.append(m.v((X,Y,Z)))
        B.append(R)
    m.patch('beret',(550,6,468,299))
    m.grid(B,-14,14,[1,.976,.954,.9,.87,.695,.601,.486,.365,.255,.147,.066,.05,.021,.01])
    m.fan(B[-1],m.v((-.159,.018,1.835)),.01,0,-14)

def cloak(m,T):
    P=[]
    # Above the shoulder blades, the deep cowl transitions to a fan of folds.
    levels=[(1.092,.158,.163,.061),(1.045,.208,.179,.078),(1.024,.227,.176,.104),(.986,.246,.164,.09),(.942,.266,.18,.082),
       (.871,.284,.194,.072),(.798,.30,.211,.074),(.69,.33,.235,.084),(.562,.369,.264,.109),
       (.461,.387,.285,.137),(.41,.393,.293,.15),(.395,.393,.294,.149),(.388,.391,.286,.149),(.396,.386,.277,.149)]
    for j,(z,rx,y,curve) in enumerate(levels):
        row=[]
        for i in range(33):
            t=(i-16)/16;a=abs(t);f=smooth((j-2)/8)
            k=min(j,10);angle=pi*(t*4.7+.17*sin(t*5+k*.37)+.06*k)
            ripple=(.012+.037*f)*cos(angle)+.01*sin(t*22-k*.55)*f
            depth=y-curve*a**3+ripple*(.36+.64*smooth((a-.26)/.5)+.51*f)+.037*gauss(a,.78,.18)
            if j<5:depth+=.01*(1-j/5)
            dz=(a**2-.5)*[.043,.085,.093,.073,.054,.034,.015,.016,.032,.058,.092,.1,.1,.1][j]
            dz+=f*(.019*cos(angle-.34)+.016*sin(8*t))
            x=rx*t+(.004+.021*f)*sin(angle)*a**3
            if j>=11:depth-=(j-11)*.006*(1-a)
            if j==0:
                u=8-3*t;ii=int(u);f0=u-ii
                x,depth,z0=T[16][ii].co.lerp(T[16][ii+1].co,f0)
                depth+=.016
                dz=z0-z-.015
            if j<3:w=trans('chest','cape',j/2)
            elif z>.715:w=trans('cape','hem',(.954-(z+dz*.88))/.238)
            else:w=trans('hem','tip',(.718-(z+dz*.88))/.255)
            row.append(m.v((x,depth,z+dz),w))
        P.append(row)
    m.patch('cape',(673,317,345,421))
    m.grid(P,0,32,[0,.062,.115,.159,.224,.317,.437,.605,.764,.87,.916,.942,.964,1])

def bag(m):
    A=[]
    # Cross-section around the satchel from bottom to foldover flap.
    for j,(z,w,d,dy) in enumerate([(-.103,.085,.031,0),(-.095,.102,.05,0),(-.071,.106,.051,0),
            (.034,.104,.047,0),(.044,.11,.06,-.009),(.059,.111,.06,-.011),(.098,.107,.055,-.01),(.112,.094,.044,-.003),(.117,.079,.025,0)]):
        loop=[]
        for i in range(16):
            a=TAU*i/16;c=cos(a);s=sin(a)
            x=w*sp(s,.45);y=-d*sp(c,.48)+dy
            h=z-.071*(1-abs(x/w))*max(0,c) if 3<=j<=5 else z
            X=.167+x*.86-y*.49-h*.23
            Y=-.16+y*.86+x*.49+h*.123
            Z=.617+h+x*.17
            loop.append(m.v((X,Y,Z),{'hips':.9,'spine':.1}))
        A.append(loop)
    m.patch('bag',(673,750,222,187))
    m.grid(A,-8,8,[.89,.846,.782,.417,.366,.313,.201,.141,.108],lambda i,j:j>=6 and i in (-8,7))
    D=[edgepatch(A,7,9,6,8)]
    for j,(x,y,z,w,h) in enumerate([(.116,-.119,.738,.036,.019),(.094,-.114,.749,.03,.018)]):
        R=[]
        for i in range(8):
            a=(i-1)*pi/4
            R.append(m.v((x-w*sin(a),y-w*.45*sin(a),z-h*cos(a)),{'hips':.5,'spine':.5}))
        D.append(R)
    m.patch('loop',(350+2*81,658+3*93,69,81))
    m.grid(D,0,8,[0,.38,.84])
    m.fan(D[-1],m.v((.087,-.104,.749),{'hips':.45,'spine':.55}),.84,1)
    for J,y,z in [(0,.89,1),(-1,.108,0)]:
        m.fan(A[J],m.v(sum((v.co for v in A[J]),Vector())/16,{'hips':.9,'spine':.1}),y,z,-8)
