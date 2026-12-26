from atelier import *

def facade(u,v):
    x=u*1774;y=v*886
    c=gray(pigment('facade',x,y))*(1.04+.11*np.cos(u*3.3))
    c=rim(c,np.minimum(u,1-u),v,.008)
    return c*(.95-.40*np.exp(-v*10)) + 3
def pane(u,v):
    x=180+397*u;y=6+451*v
    col=pigment('facade',x,y);c=gray(col)
    gold=sat((col[:,:,0]-col[:,:,2]-41)/39)
    amber=blend(tone(c*.88),col, (.74*gold)[...,None])
    return amber*(.86+.09*np.sin(u*pi)-.18*np.exp(-v*6))[...,None]
def panels(u,v):
    c=gray(pigment('timber',u*1253,v*621))
    c*=1.02-.31*np.exp(-v*6)+.07*np.cos(u*3)+.09*noise(7*u,2*v)
    c=rim(c,np.minimum(u,1-u),v,.008)
    return c
def roofline(t,x):
    return 5.061+.132*(x/2.66)**2+.025*sin(3.1*x)-1.76*t**.853+.274*(1-x*x/8.95)*t*t+.038*t*sin(2.74*x)
def front(m):
    # bottom up in each plane, joined through the reveals
    plate=Plate(568,262,facade)
    xp=[0,.49,.716,.946,1.035,2.055,2.239,2.48]
    up=[887,1015,1072,1154,1185,1595,1640,1774]
    grid=list(range(-7,8))
    zz=[1.26,2.266,3.054,3.478,3.69]
    vy=[886,444,192,5,0]
    faces=[];params=[]
    for outer in [True,False]:
        rows=[];uv=[]
        for j,z in enumerate(zz):
            r=[];t=[]
            for a in grid:
                i=abs(a);s=np.sign(a)
                x=xp[i];tx=up[i]
                depth=[2.08,2.214,2.148,2.056,2.015][j]
                width=[2.48,2.626,2.567,2.476,2.432][j]
                if not outer:depth=1.90;width=2.30
                h=z if outer or j>0 else 1.30
                ty=vy[j]
                if i<3:
                    h=[h,h,[3.421,3.355,3.061][i],[3.571,3.508,3.451][i],3.697][j]
                    if j>=2:ty=[[108,133,228],[43,48,58],[0,0,0]][j-2][i]
                    if outer:depth=2.12 if j in (1,2) else (2.08 if j==3 else depth)
                if i==3 and outer:depth+=.048
                if i in (4,5) and outer:
                    if j in (1,2,3):depth=2.115;ty=[462,170,4][j-1]
                if i>=6:
                    x=width-([.23,0][i-6] if outer else [.14,0][i-6])
                    if i==7 and j>0:
                        x=depth+.384
                if j==0:
                    depth=2.08 if outer else 1.90;x=xp[i] if outer else [0,.49,.716,.946,1.035,2.055,2.16,2.30][i]
                    if not outer and i<=4:h=1.26
                if j==4:ty=0 if i<4 else -29
                t.append(((887+s*(tx-887))/1774,(ty+30)/916) if outer else (.5+s*x/4.6,(3.71-h)/2.45))
                r.append(m.point(V(s*x,-depth,h),'wallF' if j else 'house',True))
            rows.append(r);uv.append(t)
        def skip(i,j):return (5<=i<9 and j<2) or (i in (2,11) and 1<=j<3)
        m.patch(rows,plate if outer else Plate(136,60,lining),uv,skip)
        faces.append(rows);params.append(uv)
    a,b=faces
    outline=lambda r:[row[5] for row in r[:2]]+r[2][5:10]+[row[9] for row in r[1::-1]]
    m.rim(outline(a),outline(b),Plate(148,12,beam),False)
    for i,s in [(2,-1),(11,1)]:
        hole=lambda r:perimeter([row[i:i+2] for row in r[1:4]])
        m.rim(hole(a),hole(b),Plate(113,12,beam))
        window(m,s)
    return a,b
def window(m,s):
    # Recessed amber cloth is behind the sculpted swag. A moving shadow crosses between them.
    b='curtainL' if s<0 else 'curtainR'
    mid=1.545*s
    pl=Plate(147,147,pane)
    coords=[];rows=[]
    for j,(v,l,d) in enumerate([(0,.435,.004),(.31,.276,.038),(.507,.153,.048),(.589,.172,.032),(.875,.204,.054),(1,.239,.068)]):
        row=[];uv=[]
        for i,u in enumerate([0,l*.50,l,1-l,1-.5*l,1]):
            x=mid+1.006*(u-.5)
            z=3.463-v*1.189
            y=-2.119-d*(.70 if i in [0,5] else 1.25 if i in [1,4] else .89)
            if j==5:z-=[.01,.096,.012,.006,.081,.023][i]
            if j==0:y=-2.105
            row.append(m.point(V(x,y,z),{'wallF':1-.007*v**2,b:.007*v**2}));uv.append((u,v))
        rows.append(row);coords.append(uv)
    m.patch(rows,pl,coords,lambda i,j:i==2)
    # Lamp behind the curtains. Cross rails follow the light screen.
    def glow(u,v):
        rgb=pigment('facade',260+232*u,12+392*v)
        # Continue the centre-lit fabric under the gathered sides
        g=gray(rgb)
        k=sat((rgb[:,:,0]-rgb[:,:,2]-48)/42)
        c=blend(tone(151+39*noise(u*6,v*4)),rgb,k[...,None])
        c[...,0]+=35*(1-k);c[...,2]-=54*(1-k)
        return blend(tone(gray(c)),c,.72)*(.91-.24*np.exp(-v*4))[...,None]
    screen=Plate(97,123,glow)
    r=[[m.point(V(mid+.983*(u-.5),-1.93,3.42-v*1.132),'wallF') for u in [0,1]] for v in [0,1]]
    m.patch(r,screen,shine=1)
    # two mullions cast into the texture remain in front of the traveller
    for w,h,z in [(.071,1.194,2.872),(.997,.067,2.761)]:
        y=-2.066 if w<.1 else -2.051
        r=[[m.point(V(mid+w*(u-.5),y,z+h*(.5-v)),'wallF') for u in [0,1]] for v in [0,1]]
        m.patch(r,Plate(12,37,beam))
    # Flat ink shadow shaped like an adult in profile on the inside of the scrim
    poly=[(-.24,2.31),(-.193,2.67),(-.15,2.76),(-.044,2.818),(-.072,2.872),(-.08,2.992),(-.022,3.062),(.08,3.05),(.122,2.995),(.133,2.924),(.16,2.88),(.123,2.869),(.111,2.818),(.051,2.814),(.166,2.723),(.198,2.623),(.211,2.31)]
    m.cap([m.point(V(mid+.27*x-.429,-2.007,z),b) for x,z in poly],Plate(20,29,lambda u,v:55+wood(u,v,.25)),[((x+.3)/.6,(3.1-z)/.8) for x,z in poly],)
def wall(m,side):
    back=side=='B';s=1 if side!='R' else -1
    b='wall'+side
    rows2=[]
    for outer in (True,False):
        rows=[];uv=[]
        for j,z in enumerate([1.26,1.54,2.2,3.08,3.60]+([] if back else [4.77])):
            row=[];t=[]
            dx=[2.48,2.59,2.626,2.555,2.43,2.385][j]
            dy=[2.08,2.16,2.214,2.148,2.015,1.98][j]
            if not outer:dx=2.30;dy=1.90
            for i,f in enumerate([0,.061,.19,.283,.319,.496,.677,.713,.79,.933,1]):
                u=f*2-1
                h=z if j else (1.26 if outer else 1.30)
                if j==4:h=3.68 if back else 3.38
                if not back and j==5:h=roofline(abs(u)*dy/2.46,s*dx)-.19
                if j and i in (0,10):
                    if back:x=u*(dy+.384);y=dy
                    else:x=dx;y=u*(dx-.416)
                else:
                    d=(.037 if i in [1,3,6,9] else -.014) if j and outer else 0
                    if back:x=dx*u;y=dy+d
                    else:x=dx+d;y=dy*u
                row.append(m.point(V(s*x,y,h),b if j else 'house',True))
                t.append((f,(3.69-h)/2.43 if back else (5.03-h)/3.77))
            rows.append(row);uv.append(t)
        if outer:
            def gable(u,v):
                # Each gable is a different pair of wardrobes
                t=1-u if side=='L' else u
                x=np.interp(t,[0,.283,.713,1],[0,.2,.74,1])
                # Tall wardrobes on both gables with a darker tabletop set crosswise under the eaves
                x=np.where((t>.283)&(t<.713),.726+.194*(t-.283)/.43,x)
                x=np.where(t>=.713,(t-.713)*.69,x)
                if side=='R':x=np.where(t<.283,.29+t*1.445,x)
                c=panels(x,np.clip(v*1.24-.22,0,1))
                c=np.where(v<.188,wood(u,v*2.1,.78),c)
                c=np.where((t<.28)|(t>.714),c*.74,c*1.08)
                c=rim(c,np.minimum(u,1-u),v,.011)
                return c*(.76+.24*np.cos(5*t+1)) if side=='R' else c*(1-.31*np.sin(8*t))
            pl=Plate(360,171,panels) if back else Plate(264,202,gable)
        else:pl=Plate(117,78,lining)
        m.patch(rows,pl,uv)
        rows2.append(rows)
    return rows2
def closewall(m,r):
    def path(a):return [row[0] for row in a[:-1]]+a[-1]+[row[-1] for row in a[-2::-1]]
    m.rim(*[path(a) for a in r],Plate(144,10,shadow),False)
def cabin():
    m=Form('house')
    frontwall=front(m);other=[wall(m,k) for k in 'LBR']
    for r in [frontwall]+other:closewall(m,r)
    def cycle(k):
        f,l,b,r=[pair[k][0] for pair in [frontwall]+other]
        return f[:-1]+l[:-1]+b[:0:-1]+r[:0:-1]
    a=cycle(0);inside=cycle(1)
    # The open door, with a solid landing under the removable boards
    m.span(a[5:10],inside[5:10],Plate(64,10,shadow),0,1,loop=False)
    lo=[]
    for q in a:
        x,y,z=m.p[q]
        lo.append(m.point(V(x*.888,y*.878,1.060+.025*cos(x*3)*sin(y*2)-.081*max(0,1-abs(x)/1.35)**2),'house'))
    m.rim(a,lo,Plate(356,21,beam))
    # flat polygon fan avoids long slivers through the corners
    for edge,z,w,d,pl in [(lo,.934,2.22,1.87,Plate(124,96,shadow)),(inside,1.30,2.30,1.9,Plate(224,169,floorpaint))]:
        center=m.point(V(0,0,z),'house')
        for i,q in enumerate(edge):
            f=[edge[i-1],q,center]
            m.face(f,pl,[(.5+m.p[k][0]/(2*w),.5+m.p[k][1]/(2*d)) for k in f])
    return m

def doorleaf():
    m=Form('door')
    # arched knocker side, thick and chamfered
    path=[(-.70,1.311),(-.70,3.052),(-.49,3.333),(0,3.411),(.49,3.333),(.70,3.052),(.70,1.311)]
    def doorpaint(u,v):
        a=gray(pigment('facade',706+352*u,108+v*772))
        return rim(a*1.072,np.minimum(u,1-u),v,.014)
    rings=[]
    for i,(d,y) in enumerate([(.976,-2.153),(1,-2.13),(1,-2.004)]):
        row=[m.point(V(x*d,y,2.34+d*(z-2.34)),'door') for x,z in path]
        if i:m.rim(rings[-1],row,Plate(116,9,beam))
        rings.append(row)
    for i,pl in [(0,Plate(195,277,doorpaint)),(2,Plate(67,87,lambda u,v:panels(u,v)*.4))]:
        m.cap(rings[i],pl,[(.5+x/1.4,(3.411-h)/2.1) for x,h in path])
def step():
    m=Form('sill')
    def rug(u,v):
        c=wood(u,(v*1.72)%1,1.12)
        x,y=(u-.5)/.386,(v-.678)/.278
        r=(x**4+y**4)**.25
        a=85+16*np.sin(81*x+np.sin(43*y)*2)+noise(60*x,80*y)*54
        a=np.where(abs(r-.816)<.042,40,a)
        a=np.where((r>.905)&(r<.968),158+noise(53*x,90*y)*70,a)
        a=np.where((abs(x)>.73)&(abs(x)<.83)&(abs(y)>.57)&(abs(y)<.69),28,a)
        return rim(np.where(r<1,a,c),1-v,u,.025)
    path=[(-.666,-1.435),(.666,-1.435),(.687,-2.092),(.912,-2.218),(.852,-2.398),(.604,-2.478),(-.582,-2.491),(-.847,-2.404),(-.923,-2.211),(-.686,-2.091)]
    rows=[]
    for j in range(2):
        row=[m.point(V(x,y,1.30 if j==0 else 1.211 if y<-2.18 else 1.285),'house') for x,y in path]
        m.cap(row,Plate(154,91,rug) if j==0 else Plate(47,26,shadow),[(.5+x/1.85,(-y-1.43)/1.07) for x,y in path])
        rows.append(row)
    m.rim(*rows,Plate(126,12,beam))
def table(m):
    def place(u,v):
        c=wood(u,v,.39)
        for t in np.arange(6)*pi/3:
            d=np.hypot(u-.5-.34*cos(t),v-.5-.34*sin(t))
            c=np.where(d<.09,62-17*(d<.073)+25*(d<.065)+noise(40*u,40*v)*21,c)
            c=np.where((d>.1)&(d<.116)&(abs(u-.5-.34*cos(t))>.10),64,c)
        return c
    profile=[(.73,2.139,0),(.756,2.108,.16),(.705,2.013,.29),(.224,1.983,.42),(.114,1.695,.56),(.193,1.531,.76),(.34,1.313,1)]
    rows=lathe(m,'house',[(V(.08,.808,z),X*r,Y*r,v) for r,z,v in profile],12,Plate(98,50,lambda u,v:beam(u,v)*.61),False)
    m.cap(rows[0],Plate(104,104,place))
    m.cap(rows[-1],Plate(12,12,shadow))
def roofskin(u,v):
    c=gray(pigment('timber',1252*u,627+v*612))
    # sooty worn doors, dragged highlights on the crown and chipped edges
    c*=.72+.15*np.cos(3.5*u)+noise(u*8,v*3)*.24
    c=np.where(v<.069,gray(pigment('linen',u*1247,866+v*1360))*1.02,c)
    c=rim(c,np.minimum(u,1-u),v,.008)
    c=rim(c,1-v,u,.018)
    c=rim(c,v-.017,u,.013)
    c=rim(c,v-.478,u,.006,.69)
    return c
def canopy():
    m=Form('roof')
    crowns=[]
    for side in [-1,1]:
        bone='roofL' if side==-1 else 'roofR'
        rows2=[]
        def gap(i,j):return side==-1 and 6<=i<10 and 3<=j<7
        for top in [1,0]:
            rows=[];uv=[]
            for j,(t,v) in enumerate([(0,0),(.034,.034),(.068,.066),(.155,.148),(.508,.466),(.51,.49),(.536,.526),(.778,.796),(1,1)]):
                row=[];us=[]
                for i in range(17):
                    f=(i-8)/8
                    x=f*(2.53+t*t*.425)+.03*sin(i*3.4+3*t)*t
                    if side==-1 and 6<=i<=10 and 3<=j<=7:x=(i-8)*.377
                    a=sin(i*1.61+side)*.021-.028*cos(i*pi)
                    dy=(a if j==8 else -.012*cos(i*pi) if j in (4,5) else 0)
                    y=(t+dy)*2.394
                    if not top and j in (4,5):y=1.146 if j==4 else 1.242
                    z=roofline(y/2.42,x)+.096*t**3
                    if top:
                        z+=[0,.006,-.043,0,.025,-.062,-.04,0,.042][j]
                        z+=(.024*(i%2)+.014*sin(i*1.8+side))*min(t*5,1)
                        if j==8:z+=.026*sin(i*1.91+side)+.042*(1-i%2)
                    else:
                        z-=.17-.034*t
                        if j==8:y-=.048
                    row.append(m.point(V(x,side*y,z),bone if j else 'roofL',True))
                    us.append((i/16,v))
                rows.append(row);uv.append(us)
            fn=roofskin if side==-1 else lambda u,v:roofskin(1-u,v)*(.81+.22*u)
            def cut(i,j):return gap(i,j) or (top and j==0 and i in [0,15]) or (top and side==-1 and j==3 and i in (2,3))
            m.patch(rows,Plate(461,231,fn) if top else Plate(157,84,lining),uv,cut)
            if top and side==-1:socket=[rows[j][i] for i,j in [(3,3),(2,3),(2,4),(3,4),(4,4),(4,3)]]
            rows2.append(rows)
        a,b=rows2; crowns.append(a)
        for r,k in [(lambda a:[row[0] for row in a],0),(lambda a:a[-1],1),(lambda a:[row[-1] for row in a],2)]:
            m.rim(r(a),r(b),Plate(273 if k==1 else 151,14,beam),False)
        if side==-1:
            edge=lambda r:perimeter([row[6:11] for row in r[3:8]])
            m.rim(edge(a),edge(b),Plate(206,13,beam))
            for k in [-1,1]:shutter(m,k)
    pipe(m,socket)
    # Turned bedpost ends continue the cast ridge rail.
    for i,x in [(0,-2.374),(15,2.374)]:
        a,b=crowns
        base=[a[1][i],a[1][i+1],a[0][i+1],b[1][i+1],b[1][i],a[0][i]]
        pl=Plate(39,44,lambda u,v:rim(20+131*np.maximum(0,np.cos(u*2*pi-.48))*(.26+v)+wood(v,u,.39),1-v,u,.125))
        for j,(z,r) in enumerate([(5.212,.099),(5.249,.058),(5.279,.096),(5.345,.114),(5.417,.081),(5.444,.031)]):
            row=[m.point(V(x+r*cos((k-2)*pi/3),r*sin((k-2)*pi/3),z),'roofL') for k in range(6)]
            m.span(base,row,pl,j/6,(j+1)/6);base=row
        m.cap(base,Plate(8,8,beam))
    return m
def shutter(m,s):
    # half-open leaves rising away from the smoke hole
    def leaf(u,v):return rim(panels(.004+u*.186,.012+v*.764)*1.18,np.minimum(u,1-u),v,.029)
    rows=[]
    for j in [0,1]:
        row=[]
        for u,v in [(0,0),(1,0),(1,1),(0,1)]:
            x=.769+u*.568+j*.043
            y=.386+v*1.482+u*.188
            h=roofline((y-u*.188)/2.42,s*x)+.092+u*.383-.064*j+.092*(y/2.42)**3
            row.append(m.point(V(s*x,-y,h),'roofL'))
        m.cap(row,Plate(61,117,leaf) if not j else Plate(38,79,lining),[(0,0),(1,0),(1,1),(0,1)])
        rows.append(row)
    m.rim(*rows,Plate(123,9,beam))
def pipe(m,socket):
    # swan neck flue, cast mushroom cap
    def metal(u,v):
        c=gray(pigment('linen',143+104*((u*2)%1),566+(v*2.19%1)*284))
        c=rim(c,abs(u-.47),v,.015,.94)
        c=rim(c,abs(u-.03),v,.021,.91)
        return c
    path=[(-1.788,4.595,.259,0),(-1.797,4.676,.219,.085),(-1.90,4.773,.161,.14),(-2.033,5.021,.155,.29),(-2.33,5.283,.162,.46),(-2.39,5.347,.166,.51),(-2.345,5.72,.139,.69),(-2.271,6.048,.143,.865),(-2.255,6.093,.168,1)]
    profile=[]
    for i,(x,z,r,t) in enumerate(path):
        p=path[max(0,i-1)];q=path[min(i+1,len(path)-1)]
        profile.append((V(x,-.841,z),unit(V(q[1]-p[1],0,p[0]-q[0]))*r,Y*r,t))
    profile[0]=(profile[0][0],X*.28,V(0,.238,.155),0)
    profile[1]=(profile[1][0],X*.218,V(0,.192,.09),.085)
    rows=lathe(m,'pipe',profile,9,Plate(91,143,metal),False,pi*.5)
    ids=[0,1,2,3,4,5,6,7,8]
    outer=[socket[i] for i in [0,1,1,2,3,3,4,4,5]]
    pl=Plate(56,62,lambda u,v:wood(u,v,.63))
    def uv(i):
        x,y,z=m.p[i]
        return ((x+2.3)/1.14,(-y-.31)/1.03)
    for i in ids:
        f=[outer[i-1],outer[i],rows[0][i],rows[0][i-1]]
        m.face(f,pl,[uv(k) for k in f])
    def hat(u,v):
        c=wood(v,u,.83)+np.cos(pi*2*u)*22+28
        c=np.where(v<.18,18+c*.17,c)
        return rim(rim(c,v-.24,u,.045),v-.74,u,.035)
    cap=[(-2.24,6.108,.381,.16),(-2.23,6.158,.368,.3),(-2.21,6.211,.238,.47),(-2.177,6.327,.094,.69),(-2.171,6.37,.048,.78),(-2.16,6.417,.067,.91),(-2.149,6.46,.028,1)]
    a=rows[-1];v=0
    pl=Plate(92,47,hat)
    for x,z,r,t in cap:
        b=[m.point(V(x,-.841,z)+r*(V(.98,0,-.2)*cos(i*2*pi/9+pi/2)+Y*sin(i*2*pi/9+pi/2)),'pipe') for i in range(9)]
        m.span(a,b,pl,v,t);a=b;v=t
    m.cap(a,Plate(9,9,beam))

def seating():
    """Fit the two moving joints of the shell to the roof's underside and the belly skin."""
    from mathutils.bvhtree import BVHTree
    def sub(m,fn):
        return BVHTree.FromPolygons(m.p,[f for f in m.f if fn(f)])
    roof=Form.all['roof'];wall=Form.all['house']
    # A six by five metre footprint measured at the eaves and outer folds
    for m in Form.all.values():
        for p in m.p:
            if abs(p[0])>2.7:p[0]=np.sign(p[0])*(2.7+.3*(abs(p[0])-2.7)/.33727388)
            if m is roof and abs(p[1])>2.3:
                p[1]=np.sign(p[1])*(2.3+.2*(abs(p[1])-2.3)/(.205382 if p[1]<0 else .186516))
    # Interpolate the lower envelope of the roof onto both lips of the four wall caps
    top=sub(roof,lambda f:True)
    for i,p in enumerate(wall.p):
        if p[2]<3.6:continue
        a=top.ray_cast((p[0],p[1],2.9),(0,0,1))[0]
        if a:
            p[2]=min(p[2],a.z-.036)
    base=sub(wall,lambda f:max(wall.p[i][2] for i in f)<1.264)
    for n,m in Form.all.items():
        if not n.startswith(('leg','stub')):continue
        for i,p in enumerate(m.p):
            if p[2]<.90:continue
            a=base.ray_cast((p[0],p[1],0),(0,0,1))[0]
            if a:p[2]=min(p[2],a.z-.009)
def clearance(objects):
    """Trim only the bearing surfaces, on the final triangulation including the mitres."""
    from mathutils.bvhtree import BVHTree
    def tree(m,d=0):
        return BVHTree.FromPolygons([(v.co.x,v.co.y,v.co.z+d) for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=True)
    cabin=bpy.data.meshes['house']
    for ob in objects:
        over=ob.name=='roof'
        if not over and not ob.name.startswith(('leg','stub')): continue
        other=ob.data;target=tree(other) if over else tree(cabin)
        m=cabin if over else other
        for _ in range(24):
            hits=tree(m,.013 if over else .007).overlap(target)
            if not hits:break
            indices=set()
            for i,j in hits:
                f=m.polygons[i]
                top=max(m.vertices[q].co.z for q in f.vertices)
                indices.update(q for q in f.vertices if m.vertices[q].co.z>top-.063)
            for q in indices:m.vertices[q].co.z-=.009 if over else .003
        if hits:print('unresolved',ob.name,len(hits))
        m.update()
