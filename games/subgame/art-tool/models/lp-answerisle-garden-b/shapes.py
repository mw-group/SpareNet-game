"""Control cages. All paths and axes use Blender coordinates, in metres."""
from math import sin,cos,pi,radians,hypot,sqrt
from mathutils import Vector,Matrix
from mathutils.geometry import delaunay_2d_cdt
from layout import atlas
T=2*pi
Z=Vector((0,0,1));X=Vector((1,0,0));Y=Vector((0,1,0))
def uv(key,a,b):
    assert -.0001<=a<=1.0001 and -.0001<=b<=1.0001,(key,a,b)
    x,y,w,h,r=atlas[key]
    return ((x+(.5+(w-1)*(b if r else a)))/1024,1-(y+(.5+(h-1)*(a if r else 1-b)))/1024)
def pt(p):
    vs.append(Vector(p))
    return len(vs)-1
def face(indices,key,tex,rev=False):
    assert len(set(indices))==len(indices)
    fc.append((list(indices)[::-1] if rev else list(indices),[uv(key,*t) for t in (tex[::-1] if rev else tex)]))
def circle(o,n,r,e=X,f=Y,phase=0):
    return [pt(Vector(o)+r*(e*cos(i*T/n+phase)+f*sin(i*T/n+phase))) for i in range(n)]
def section(x,y,z,r,d,n=16):
    return circle((x,y,z),n,1,d*Y,-r*X)
def flat(loop,key,rev=False,off=0,rad=.49):
    tex=[(.5+rad*cos(T*i/len(loop)+off),.5+rad*sin(T*i/len(loop)+off)) for i in range(len(loop))]
    face(loop,key,tex,rev)
def link(a,b,key,low,high,rev=False,swap=False,skip=(),u0=0,u1=1):
    n=len(a);assert n==len(b)
    for i in range(n):
        j=(i+1)%n
        if i in skip:continue
        t=u0+(u1-u0)*i/n;u=u0+(u1-u0)*(i+1)/n
        tex=[(t,low),(u,low),(u,high),(t,high)]
        face([a[i],a[j],b[j],b[i]],key,[(y,x) for x,y in tex] if swap else tex,rev)
def join2(a,b,key,v,w,rev=False):
    # 1:2 transition rings
    n=len(a); assert n*2==len(b)
    for i in range(n):
        j=(i+1)%n
        x,y=i/n,(i+1)/n;k=(x+y)/2
        l,m,h=b[2*i],b[2*i+1],b[2*j]
        face([a[i],a[j],m],key,[(x,v),(y,v),(k,w)],rev)
        face([a[i],m,l],key,[(x,v),(k,w),(x,w)],rev)
        face([a[j],h,m],key,[(y,v),(y,w),(k,w)],rev)
def rings(paths,vals,key,**kw):
    for a,b,l,h in zip(paths,paths[1:],vals,vals[1:]): link(a,b,key,l,h,**kw)
def scarecrow():
    # One topology from the end grain of the stake to the crown of the hat.
    post=[section(.012,0,-.05,.056,.054,8),section(-.007,0,.39,.058,.056,8),section(0,0,.631,.067,.061,8)]
    rings(post,[0,.213,.349],'pole',u0=1,u1=0)
    flat(post[0],'rings',True)
    tunic=[]
    for j,(rx,ry,z) in enumerate([(.353,.226,.607),(.364,.229,.638),(.231,.166,1.018),(.241,.183,1.131),(.239,.155,1.238),(.154,.125,1.268)]):
        row=[]
        for i in range(16):
            t=i*T/16
            a=1+(.054*cos(8*t)+.036*sin(5*t+.6))*[1,1,.39,.12,.06,0][j]
            h=z+[1,1,.15,.05,0,0][j]*(.022*sin(5*t+.5)+.017*sin(3*t-.6))
            row.append(pt((-rx*sin(t)*a,ry*cos(t)*a,h)))
        tunic.append(row)
    join2(post[-1],tunic[0],'dress',.006,.031)
    v=[0,.06,.608,.793,.955,1]
    for j in range(5):link(tunic[j],tunic[j+1],'dress',v[j],v[j+1],skip=[3,4,11,12] if j in (2,3) else [])
    for side in [-1,1]:
        i=4 if side<0 else 12
        hole=[tunic[k][i+side*h] for k,h in [(3,1),(4,1),(4,0),(4,-1),(3,-1),(2,-1),(2,0),(2,1)]]
        # The binding gathers the sleeve just before the flare
        sleeve=[hole]
        for x,r,z,f in [(.336,.146,1.137,.006),(.447,.135,1.126,0),(.5,.089,1.117,0),(.573,.121,1.127,.009)]:
            sleeve.append([pt((side*(x+f*cos(3*i*pi/4)),r*.89*cos(i*pi/4),z+r*sin(i*pi/4))) for i in range(8)])
        rings(sleeve,[0,.277,.506,.633,.956],'sleeve',rev=side<0)
        hay=[sleeve[-1]]
        for x,r,z in [(.589,.069,1.13),(.724,.107,1.146)]:
            hay.append([pt((side*(x+(.036 if i%2==0 else -.017)*int(x>.7)),r*cos(i*pi/4)*.75,z+r*sin(i*pi/4)*(1.08 if i%2==0 else .67))) for i in range(8)])
        link(hay[0],hay[1],'sleeve',.956,1,rev=side<0)
        link(hay[1],hay[2],'hay',0,.93,rev=side<0)
        h=pt((side*.687,0,1.134))
        for i,k in enumerate(hay[2]):
            face([k,hay[2][(i+1)%8],h],'hay',[(i/8,.97),((i+1)/8,.97),((i+.5)/8,.4)],side<0)
    neck=[tunic[-1]]
    for z,r,d in [(1.292,.198,.177),(1.334,.203,.186),(1.35,.152,.148)]:
        neck.append([pt((-r*sin(t),d*cos(t)-.013-.032*max(0,-cos(t))**16,z+.016*sin(2*t+.4)-.033*max(0,cos(t))**6)) for t in [T*i/16 for i in range(16)]])
    rings(neck,[0,.18,.78,1],'scarf')
    skull=[neck[-1]]
    for z,r,d in [(1.379,.231,.208),(1.465,.286,.252),(1.568,.287,.247),(1.651,.247,.207)]:
        skull.append([pt((-.012-r*sin(t),-.009+d*cos(t),z-.019*sin(t)+(.055*cos(t) if z>1.62 else 0)*-1)) for t in [T*i/16 for i in range(16)]])
    rings(skull,[0,.161,.391,.687,1],'face')
    hat=[skull[-1]]
    for j,(r,z) in enumerate([(.427,1.616),(.45,1.639),(.431,1.664),(.262,1.716),(.25,1.789),(.213,1.877),(.134,1.925)]):
        loop=[]
        for i in range(16):
            t=i*T/16
            f=1+(.035*cos(8*t)+.018*sin(5*t))*(j<3)
            h=z-.048*sin(t)*r/.441+(-.109*cos(t)+.012*cos(5*t)-.018*cos(3*t+.34))*(j<3)-.03*cos(t)*(j==3)
            loop.append(pt((-.021-r*f*sin(t)-.006*j,r*f*cos(t)*.984,h)))
        hat.append(loop)
    rings(hat,[0,.262,.292,.335,.63,.785,.896,1],'straw')
    flat(hat[-1],'crown',off=pi*.5)
    return output()
def start():
    global vs,fc
    vs=[];fc=[]
def output():
    used=sorted({i for f,tex in fc for i in f})
    remap={i:k for k,i in enumerate(used)}
    return [([vs[i] for i in used],[([remap[i] for i in f],t) for f,t in fc])]
def panel(loop,holes,project,key,flip=False):
    # Cut sockets out of a planar piece using Blender's constrained triangulation.
    allids=loop+sum(holes,[])
    tex=[project(vs[i]) for i in allids]
    polys=[];k=0
    for l in [loop]+holes:
        polys.append(list(range(k,k+len(l))))
        k+=len(l)
    xyz=[vs[i] for i in allids]
    axes=sorted(range(3),key=lambda i:max(p[i] for p in xyz)-min(p[i] for p in xyz))[1:]
    planar=[Vector([p[ax] for ax in axes]) for p in xyz]
    points,edges,tris,orig,_,_=delaunay_2d_cdt(planar,[],polys,1,1e-7)
    for tri in tris:
        a,b,d=[orig[i][0] for i in tri]
        cx,cy=(planar[a]+planar[b]+planar[d])/3
        included=False
        for loop2d in polys:
            for idx,A in enumerate(loop2d):
                x1,y1=planar[A]
                x2,y2=planar[loop2d[idx-1]]
                if (y1>cy)!=(y2>cy) and x1+(x2-x1)*(cy-y1)/(y2-y1)>cx:included=not included
        if not included:continue
        cross=(tex[b][0]-tex[a][0])*(tex[d][1]-tex[a][1])-(tex[d][0]-tex[a][0])*(tex[b][1]-tex[a][1])
        if abs(cross)>1e-9:
            face([allids[a],allids[b],allids[d]],key,[tex[a],tex[b],tex[d]],flip!=(cross<0))
def signpost():
    # hewn corner posts, flared base, scarf cut for each arrow
    profile=[(.046,.086),(-.046,.086),(-.077,.055),(-.077,-.012),(-.046,-.038),(.046,-.038),(.077,-.012),(.077,.055)]
    rows=[];slots=[]
    levels=[(-.001,1.17,-.018),(.075,1.17,-.014),(.466,1.04,.006)]
    for z in [.9,1.22,1.55]:
        slots.append(len(levels));levels.extend([(z-.083,1,0),(z+.083,1,0)])
    levels.append((1.824,1.04,.006))
    for z,r,x in levels:
        rows.append([pt((x+u*r,w*r,z)) for u,w in profile])
    flat(rows[0],'rings',True)
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        link(a,b,'pole',levels[i][0]*.504+.001,levels[i+1][0]*.504+.001,skip=[4] if i in slots else [])
    lid=[rows[-1]]
    for y,r in [(1.849,.105),(1.895,.123),(1.916,.117),(2,.018)]:
        lid.append(circle((.006,.002,y),8,r,X,Y,pi*3/8))
    rings(lid,[0,.195,.433,.57,.982],'cap')
    flat(lid[-1],'cap',rad=.056)
    border=[(.001,.126),(.016,.035),(.053,.006),(.26,.012),(.35,.034),(.51,.019),(.766,.002),(.815,.022),(.941,.311),(.998,.47),(.994,.548),(.81,.983),(.774,1),(.515,.982),(.169,.999),(.041,.981),(.006,.914),(0,.645),(.034,.58),(.002,.562)]
    for slot,z,slope,side,key in zip(slots,[.9,1.22,1.55],[.053,.09,.115],[1,-1,1],['yellow','red','blue']):
        hole=[rows[slot][4],rows[slot][5],rows[slot+1][5],rows[slot+1][4]]
        mortise=[pt((vs[k].x,-.052,vs[k].z)) for k in hole]
        link(hole,mortise,'back',.067,.214)
        outlines=[]
        def proj(p):
            x=p.x*side
            return ((x+.122)/1.012,(p.z-z-slope*x)/.289+.5)
        for depth,h in [(-.052,.015),(-.066,0),(-.093,0),(-.11,.016)]:
            arr=[]
            for k,(u,v) in enumerate(border):
                if key=='red':v=1-v
                if k in [3,4,5,12,13,14]:v+=.011*sin(k*3+slot)
                v=max(0,min(1,v))
                x=-.122+u*1.012+h*(1-u*2)
                zz=z+slope*x+(v-.5)*(.289-2*h)
                arr.append(pt((side*x,depth,zz)))
            outlines.append(arr)
        a,b,c,d=outlines
        panel(a,[mortise[::-1]],proj,'back',side>0)
        link(a,b,'back',.35,.55)
        link(b,c,'back',.55,.94)
        for i,k in enumerate(c):
            j=(i+1)%len(c)
            f=[k,c[j],d[j],d[i]]
            face(f,key,[proj(vs[v]) for v in f])
        panel(d,[],proj,key,side<0)
    return output()
def telescope():
    tilt=radians(25)
    axis=-cos(tilt)*Y+sin(tilt)*Z
    top=sin(tilt)*Y+cos(tilt)*Z
    o=1.163*Z
    # Shared shoulder indices on the underside carry the brass tilt cradle
    tube=[circle(o+axis*t,10,r,top,-X) for t,r in [(-.545,.081),(-.487,.081),(-.474,.056),(-.166,.061),(-.135,.099),(.002,.106),(.116,.113),(.65,.139),(.674,.163),(.741,.155)]]
    vals=[0,.061,.09,.241,.269,.413,.547,.91,.94,1]
    flat(tube[0],'lens',True,pi/2)
    for k in range(9):link(tube[k],tube[k+1],'scope',vals[k],vals[k+1],skip=[4,5] if k in (4,5) else [])
    flat(tube[-1],'lens',False,pi/2)
    hole=[tube[j][i] for i,j in [(4,4),(4,5),(4,6),(5,6),(6,6),(6,5),(6,4),(5,4)]]
    swivel=[circle((0,0,z),8,r,X,Y,3*pi/4) for z,r in [(.921,.126),(.981,.116),(.999,.063)]]
    for k in swivel[-1]:vs[k].z-=vs[k].y*.28
    rings(swivel+[hole],[0,.615,.744,1],'mount')
    mounts=[]
    for i in range(3):
        t=T/3*i+pi
        e=X*cos(t)+Y*sin(t)
        f=Z.cross(e)
        bars=[]
        for r,h,w,d in [(.417,-.014,.039,.043),(.367,.117,.04,.043),(.35,.143,.034,.034),(.064,.921,.032,.038)]:
            bars.append([pt(Z*h+e*(r+a*w)+f*d*b) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]])
        rings(bars,[0,.134,.151,1],'leg')
        flat(bars[0],'rings',True)
        mounts.append(bars[-1][::-1])
    panel(swivel[0],mounts,lambda p:(.5+p.x/.26,.5+p.y/.26),'rings',True)
    return output()
def swing():
    # mortised bottom face with four feet and two suspension sockets
    loops=[]
    prof=[(.125,.056),(.086,.095),(-.086,.095),(-.125,.056),(-.125,-.056),(-.098,-.095),(.098,-.095),(.125,-.056)]
    for x,r in [(-1.184,.78),(-1.148,1),(1.148,1),(1.184,.78)]:
        loops.append([pt((x,y*r,2.13+z*r)) for y,z in prof])
    for i,(a,b) in enumerate(zip([0,.025,.975],[.025,.975,1])):
        link(loops[i],loops[i+1],'beam',a,b,swap=True,skip=[2,3,4,5] if i==1 else [])
    flat(loops[0],'rings',True)
    flat(loops[-1],'rings')
    holes=[];ties=[]
    for ex in [-1,1]:
        for ey in [-1,1]:
            leg=[]
            for x,y,z,w,h in [(1.117,.468,-.014,.095,.101),(.991,.048,2.035,.074,.041)]:
                leg.append(circle((x*ex,y*ey,z),6,1,X*w,Y*h))
            rings(leg,[0,1],'post')
            flat(leg[0],'rings',True)
            holes.append(leg[-1][::-1])
        lines=[circle((ex*x,y,z),4,r*1.09,X,Y,-pi*.275+ex*.2) for x,y,z,r in [(.42,0,.63,.042),(.423,-.017,.776,.026),(.432,-.007,1.918,.026),(.432,0,2.035,.042)]]
        rings(lines,[0,.148,.875,1],'rope')
        holes.append(lines[-1][::-1])
        ties.append(lines[0][::-1])
    panel([loops[1][5],loops[2][5],loops[2][6],loops[1][6]],holes,lambda p:(.5+.95*p.x/2.296,.625+.125*(p.y+.098)/.196),'beam',True)
    board=[]
    for z,w,h in [(.536,.518,.185),(.554,.538,.209),(.607,.538,.209),(.63,.517,.187)]:
        board.append([pt((w*x,h*y,z)) for x,y in [(-.916,-.98),(.927,-.975),(1,-.78),(.99,.812),(.914,1),(-.906,.988),(-1,.767),(-.996,-.75)]])
    flat(board[0],'back',True)
    for j,(v,w) in enumerate([(0,.193),(.193,1)]):
        for i in range(8):
            u=[0,1,0,.11,.5,0,1,.11][i]
            f=[board[j][i],board[j][(i+1)%8],board[j+1][(i+1)%8],board[j+1][i]]
            b=[1,.94,.407,.198,1,.917,.588,.04][i]
            face(f,'rail',[(u,v),(b,v),(b,w),(u,w)])
    def seatUV(p):return (.5+p.x/1.076,.5+p.y/.418)
    for i in range(8):
        j=(i+1)%8
        f=[board[2][i],board[2][j],board[3][j],board[3][i]]
        face(f,'seat',[seatUV(vs[k]) for k in f])
    panel(board[3],ties,seatUV,'seat')
    # folded wooden flowers with a slightly domed face
    sockets=[]
    for i in range(7):
        o=Vector(((i-3)*.3,-.125,2.13))
        phase=pi*.5+.32*sin(i*4)
        root=circle(o,3,.028,X,Z,phase)
        sockets.append(root[::-1])
        b=pt(o-Y*.079)
        ids=[];coord=[]
        for j in range(10):
            t=j*T/10+phase
            r=.109 if j%2==0 else .079
            ids.append(pt(o+(X*cos(t)+Z*sin(t))*r-Y*(.044 if j%2==0 else .052)))
            coord.append((.5+4.48*r*cos(j*T/10),.5+4.48*r*sin(j*T/10)))
        key='flower'+str(i%3)
        for j,k in enumerate(ids):
            l=(j+1)%10
            face([k,ids[l],b],key,[coord[j],coord[l],(.5,.5)])
            m=round(j*3/10);n=round((j+1)*3/10)
            def tc(i):return .5+.18*cos(i*T/3),.5+.18*sin(i*T/3)
            face([ids[l],k,root[m%3]],key,[coord[l],coord[j],tc(m)])
            if n!=m:face([ids[l],root[m%3],root[n%3]],key,[coord[l],tc(m),tc(n)])
    a,b=loops[1:3]
    def beamEdge(j):return [a[j]]+[pt((x,vs[a[j]].y,vs[a[j]].z)) for x in (-.797,-.278,.278,.797)]+[b[j]]
    upper,lower=beamEdge(3),beamEdge(4)
    for j,strip in [(2,[a[2]]+upper+[b[2]]),(5,[b[5]]+lower[::-1]+[a[5]])]:
        for l in range(1,len(strip)-1):
            tri=[strip[0],strip[l],strip[l+1]] if l<=3 else [strip[-1],strip[l-1],strip[l]]
            if l==4:tri=[strip[0],strip[4],strip[-1]]
            face(tri,'beam',[(.5+.95*vs[v].x/2.296,(j if v in (strip[0],strip[-1]) else (3 if j==2 else 4))/8) for v in tri])
    panel(lower+upper[::-1],sockets,lambda p:(.5+.95*p.x/2.296,.4375-(p.z-2.13)*.125/.112),'beam',True)
    return output()
def pinwheels():
    # A bent bamboo stalk, axle and six curled vanes share one perimeter per toy.
    configs=[(-.76,.934,-2,[0,1,2,3,4,5]),(-.245,1.275,6,[1,3,5,1,3,5]),(.285,.952,-11,[2,3,4,5,0,1]),(.8,1.218,17,[3,5,1,3,5,1])]
    for k,(x,z,angle,colours) in enumerate(configs):
        stick=[circle((x,0,0),5,.026),circle((x,0,z-.046),5,.023),circle((x,-.012,z-.009),5,.023,X,.7071*(Y+Z)),circle((x,-.059,z),5,.022,X,Z)]
        rings(stick,[0,.93,.966,1],'bamboo')
        flat(stick[0],'rings',True)
        hub=pt((x,-.122,z))
        edge=[[],[]]
        def polar(a,r,y):return (x+r*sin(radians(a+angle)),y,z+r*cos(radians(a+angle)))
        for j in range(18):
            for f in [0,1]:edge[f].append(pt(polar(j*20-20,.058,[-.096,-.059][f])))
        def proj(p):return (.5+(p.x-x)/.119,.5+(p.z-z)/.119)
        for i in range(18):
            j=(i+1)%18
            tri=[edge[0][j],edge[0][i],hub]
            face(tri,'hub',[proj(vs[t]) for t in tri])
            if j%3==0:
                face([edge[0][i],edge[0][j],edge[1][j],edge[1][i]],'mount',[(0,.23),(.25,.23),(.25,.77),(0,.77)])
        panel(edge[1][::-1],[stick[-1][::-1]],proj,'hub',True)
        profile=[
            [(-16,.116,-.094),(8,.108,-.103),(32,.097,-.071)],
            [(-7,.208,-.084),(16,.185,-.111),(39,.143,-.055)],
            [(3,.279,-.071),(24,.253,-.102),(44,.189,-.049)],
            [(12,.322,-.046),(30,.285,-.077),(48,.205,-.046)]]
        for i,col in enumerate(colours):
            key='fan'+str(col)
            V=[0,.19,.503,.793,1]
            U=[0,.46,1]
            fb=[]
            for f in [0,1]:
                rows=[edge[f][i*3:i*3+3]]
                for row in profile:
                    rows.append([pt(polar(i*60+a,r*.923,y+.017*f)) for a,r,y in row])
                fb.append(rows)
                for j in range(4):
                    for q in range(2):
                        grid=[(j,q),(j,q+1),(j+1,q+1),(j+1,q)]
                        face([rows[J][Q] for J,Q in grid],key,[(U[Q],V[J]) for J,Q in grid],f==1)
            for side in [0,2]:
                for j in range(4):
                    face([fb[0][j][side],fb[0][j+1][side],fb[1][j+1][side],fb[1][j][side]],key,[(.707,V[j]),(.707,V[j+1]),(.774,V[j+1]),(.774,V[j])],side==2)
            for q in range(2):
                face([fb[0][4][q],fb[0][4][q+1],fb[1][4][q+1],fb[1][4][q]],key,[(U[q],1),(U[q+1],1),(U[q+1],.94),(U[q],.94)])
    return output()
def pond():
    import random
    rng=random.Random(74)
    # Radial courses share the recessed edges between neighbouring river stones.
    n=16
    order=[1,0,2,3,2,0,1,3,0,2,1,3,2,0,2,3]
    bounds=[(i-.5+rng.uniform(-.13,.13))*T/n for i in range(n)]
    bounds.append(bounds[0]+T)
    bank=[];H=.1201
    for i in range(n):
        rise=rng.uniform(-.043,.046)
        if i==6:rise=-.013
        size=rng.uniform(-.035,.038)
        for k,f in enumerate([0,.176,.51,.824]):
            t=bounds[i]*(1-f)+bounds[i+1]*f
            d=[.99,.242,0,.175][k]
            col=[]
            slope=rng.uniform(-.017,.017)
            for j,(x,y,z,p,q) in enumerate([(.84,.686,H,.038,0),(.863,.71,.201,.037,-.063),(.971,.793,.264,.014,-.108),(1.156,.888,.268,-.024,-.109),(1.289,.985,.16,-.081,-.077),(1.251,.966,-.0454,-.048,0)]):
                a=t+(rng.uniform(-.013,.013) if j else 0)
                r=p*d+(size+rng.uniform(-.012,.012) if j>0 else 0)
                h=z+q*d
                if j in (1,2,3,4):h+=(rise+slope+rng.uniform(-.01,.01))*(1-d)
                col.append(pt(((x+r)*cos(a),(y+r)*sin(a),h)))
            bank.append(col)
    sockets=[]
    for i,a in enumerate(bank):
        b=bank[(i+1)%len(bank)]
        k=i%4
        for j in range(5):
            f=[a[j],a[j+1],b[j+1],b[j]]
            if j==2 and i in [25,26]:
                sockets.append(f);continue
            key='stone'+str(order[i//4])
            u=[0,.17,.496,.834,1]
            w=[0,.166,.356,.556,.756,1]
            face(f,key,[(u[k],w[j]),(u[k],w[j+1]),(u[k+1],w[j+1]),(u[k+1],w[j])])
    for h,base in enumerate(sockets):
        p=sum([vs[k] for k in base],Vector())/4
        x,y=p.x,p.y
        rot=-.69+pi
        stalk=[]
        ex=1 if h==0 else -1
        for xx,yy,z,r in [(0,0,.275,.028),(.004,.004,.346,.022),(.022,.002,.578-.074*h,.018),(.025,0,.619-.074*h,.048),(.052,-.006,.792-.074*h,.047),(.057,-.009,.84-.074*h,.026)]:
            stalk.append(circle((x+ex*xx,y+yy,z),4,r,X,Y,rot-pi/4))
        link(base,stalk[0],'stone1',.445,.263)
        link(stalk[0],stalk[1],'reed',0,.164,skip=[0,1,2] if h else [0,2,3])
        rings(stalk[1:],[.164,.572,.647,.93,1],'reed')
        face(stalk[-1],'reed',[(.24,.89),(.49,.89),(.49,.994),(.24,.994)])
        for j in ([0,1,2] if h else [0,2,3]):
            k=(j+1)%4
            root=[stalk[0][j],stalk[0][k],stalk[1][k],stalk[1][j]]
            a=rot+j*pi/2
            e=X*cos(a)+Y*sin(a)
            width=Z.cross(e)
            o=Vector((x,y,.304))
            length=[.327,.24,.192,.292][j]-.03*h
            M=[root]
            for v,r,s,l,w in [(.41,.083,.37,.042,.016),(.793,.145,.71,.029,.013)]:
                c=o+Z*length*s+e*r
                M.append(circle(c,4,1,width*l,(.59*Z-.807*e)*w,-pi/4))
            rings(M,[0,.38,.716],'leaf')
            tip=pt(o+Z*length*.89+e*.246)
            for m,t in enumerate(M[-1]):
                face([t,M[-1][(m+1)%4],tip],'leaf',[(m/4,.716),((m+1)/4,.716),((m+.5)/4,1)])
    holes=[]
    for i,(x,y,r,t) in enumerate([(.4,-.2,.206,-.704),(.1,.35,.17,1.76),(-.42,-.1,.19,.09)]):
        # Heart-shaped cleft remains visible when viewed at island scale
        L=[];U=[];coords=[]
        for j in range(14):
            a=t+.246+(T-.492)*j/12
            if j==13:a=t
            d=.373 if j==13 else 1+.034*cos(5*a)
            e=X*cos(a)+Y*sin(a)
            p=Vector((x,y,H))+e*r*d
            L.append(pt(p))
            U.append(pt(p-e*.006+Z*(.033+.007*sin(3*a))))
            coords.append((.5+.443*d*cos(a),.5+.443*d*sin(a)))
        holes.append(L[::-1])
        for j in range(14):
            k=(j+1)%14
            def edgeuv(j,r):
                a,b=coords[j];return (.5+(a-.5)*r,.5+(b-.5)*r)
            face([L[j],L[k],U[k],U[j]],'pad',[edgeuv(j,1.09),edgeuv(k,1.09),coords[k],coords[j]])
        if i:
            c=pt((x,y,.14))
            for j in range(14):face([U[j],U[(j+1)%14],c],'pad',[coords[j],coords[(j+1)%14],(.5,.5)])
        else:
            core=circle((x,y,.153),8,.036)
            panel(U,[core[::-1]],lambda p:(.5+(p.x-x)*2.17,.5+(p.y-y)*2.17),'pad')
            blossom(x,y,core)
    hard=output()
    fc.clear()
    panel([a[0] for a in bank],holes,lambda p:(.5+p.x/1.76,.5+p.y/1.46),'pond')
    return hard+output()
def blossom(x,y,core):
    out=[];rim=[];inside=[]
    for i in range(32):
        t=i*T/32
        m=min(i%4,4-i%4)
        e=X*cos(t)+Y*sin(t)
        high=(round(i/4))%2
        def v(r,z):return pt(Vector((x,y,z))+e*r)
        out.append(v([.117,.111,.081][m],[.199,.193,.184][m]))
        rim.append(v([.167-.029*high,.144-.021*high,.098][m],[.261+.041*high,.243+.037*high,.203][m]))
        inside.append(v([.143-.029*high,.124-.021*high,.077][m],[.259+.036*high,.238+.031*high,.205][m]))
    inn=circle((x,y,.214),8,.052)
    for j in range(8):
        k=(j+1)%8
        for small,big,v,w,flip in [(core,out,0,.418,False),(inn,inside,.193,.889,True)]:
            for l in range(4):
                m=j*4+l;n=(m+1)%32
                u=[.5,.785,1,0,.215,.5]
                a=l+(l>1)
                face([small[j if l<2 else k],big[n],big[m]],'petal',[(.5,v),(u[a+1],w),(u[a],w)],flip)
            face([small[j],small[k],big[j*4+2]],'petal',[(0,v),(1,v),(.5,w)],flip)
    for a,b,h,v in [(out,rim,.418,1),(rim,inside,1,.889)]:
        for j in range(32):
            k=(j+1)%32
            f=[a[j],a[k],b[k],b[j]]
            u=[.5,.785,1,0,.215,.5]
            q=j%4+(j%4>1)
            face(f,'petal',[(u[q],h),(u[q+1],h),(u[q+1],v),(u[q],v)])
    c=pt((x,y,.244))
    for i in range(8):
        f=[inn[i],inn[(i+1)%8],c]
        face(f,'pollen',[(.5+(vs[v].x-x)*9.43,.5+(vs[v].y-y)*9.43) for v in f])
