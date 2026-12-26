from motion import *
from collections import Counter
def mix(a,b,w):return a*(1-w)+b*w
def world(m,p):return m[:3,:3]@p+m[:3,3]
def joint(n):return world(base[n],P[n])
def wt(a,b,w):return {a:1-w,b:w}
def powers(q,b):return math.copysign(abs(q)**b,q)
def circle(n):return range(n)
class Clay:
    def __init__(self,name):
        self.name=name; self.V=[];self.W=[];self.T=[]; self.uv=[];self.tag=[];self.chart={}
    def vert(self,v,w):
        if isinstance(w,str):w={w:1}
        self.W.append({n:a for n,a in w.items() if a>1e-7});self.V.append(v);return len(self.V)-1
    def face(self,key,vs,uv):
        for i in range(1,len(vs)-1):
            self.T.append([vs[j] for j in (0,i,i+1)])
            self.uv.append([uv[j] for j in (0,i,i+1)])
            self.tag.append(key)
    def loft(self,key,size,loops,rows=None,skip=None,seam=0):
        self.chart[key]=size
        n=len(loops[0])
        if rows is None:rows=np.linspace(0,1,len(loops))
        for k,(a,b) in enumerate(zip(loops,loops[1:])):
            for i in range(n):
                j=(i+seam)%n;u=i/n;x=(i+1)/n;h=(j+1)%n
                if skip and skip(k,j):continue
                t,r=rows[k:k+2]
                self.face(key,[a[j],a[h],b[h],b[j]],[(u,t),(x,t),(x,r),(u,r)])
    def cap(self,key,size,a):
        self.chart[key]=size
        n=len(a)
        self.face(key,a,[(.5+.5*sin(i*pi*2/n),.5-.5*cos(i*pi*2/n)) for i in range(n)])
    def tris(self):print(self.name,len(self.T),Counter(self.tag))
    def finish(self):
        self.V=np.array(self.V)
        self.T=np.array(self.T);self.uv=np.array(self.uv)
        self.weights=np.array([[w.get(n,0) for n in names] for w in self.W])
        self.bind=np.linalg.solve(np.einsum('vn,nij->vij',self.weights,[base[n] for n in names]),np.c_[self.V,np.ones(len(self.V))][:,:,None])[:,:,0]
    def posed(self,frame):
        return np.einsum('vij,vj->vi',np.einsum('vn,nij->vij',self.weights,[frame[n][:3] for n in names],optimize=True),self.bind)
def match_loop(m,a,b):
    return min(([a[(j*f+i)%len(a)] for j in range(len(a))] for f in [-1,1] for i in range(len(a))),key=lambda t:sum(np.linalg.norm(m.V[i]-m.V[j]) for i,j in zip(t,b)))
def tube(m,key,size,w,n,points,ref=Z,cap=True,M=None,source=None):
    loops=[];pts=[vec(*p[:3]) for p in points]
    for i,(p,args) in enumerate(zip(pts,points)):
        if len(args)==4:a=b=args[3]
        else:a,b=args[3:]
        d=unit(pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)])
        B=unit(np.cross(d,ref));A=np.cross(B,d)
        loop=[]
        for j in range(n):
            t=j*2*pi/n
            q=p+A*cos(t)*a+B*sin(t)*b
            if M is not None:q=world(M,q)
            loop.append(m.vert(q,w if not isinstance(w,list) else w[i]))
        loops.append(loop)
    if source is not None:loops[0]=match_loop(m,source,loops[1])
    point=points[-1][3]<3
    startpoint=points[0][3]<3
    m.loft(key,size,loops,skip=lambda j,k:(point and j==len(loops)-2) or (startpoint and j==0))
    for tip,edge in ((-1,-2),(0,1)):
        if not (point if tip==-1 else startpoint):continue
        vertex=loops[tip][0]
        m.V[vertex]=world(M,pts[tip]) if M is not None else pts[tip]
        for j in range(n):
            h=1 if tip==-1 else 0
            v=1-1/(len(loops)-1) if tip==-1 else 1/(len(loops)-1)
            m.face(key,[loops[edge][j],loops[edge][(j+1)%n],vertex],[(j/n,v),((j+1)/n,v),((j+.5)/n,h)])
    if cap:
        if cap!='end' and not startpoint:m.cap(key+'_a',(11,11),loops[0])
        if not point:m.cap(key+'_b',(11,11),loops[-1])
    return loops
def gown(m):
    # Starting under the folded edge. The same warp threads continue from lap to breast.
    T=[]
    for i,(z,w,front,rear,powr,fold) in enumerate([
        (173,164,449,-248,.73,10),(142,193,470,-225,.72,20),(233,175,478,-224,.75,18),
        (322,182,490,-222,.67,12),(417,173,483,-190,.71,18),(469,168,477,86,.69,8),
        (512,160,460,139,.70,7),(540,153,415,145,.71,5),(538,165,291,132,.78,9),
        (531,167,152,116,.88,8),(554,135,111,94,.95,3),(567,139,108,97,1,2),
        (638,130,100,88,.94,2),(651,133,107,93,.91,4),(666,129,100,92,1,4),
        (705,142,122,105,.98,4),(762,162,148,101,1,6),(800,167,151,97,1,5),
        (853,161,124,92,1,4),(895,154,94,70,1,3),(919,120,88,65,1,1)]):
        a=[]
        for j in range(24):
            t=pi*j/12;sn,cs=sin(t),cos(t);f=max(0,cs);bk=max(0,-cs)
            rip=(sin(7*t+.3*i)+.58*cos(11*t-.41*i)+.3*sin(5*t-1.0*i))*fold
            d=(front+rear)/2
            x=w*powers(sn,powr)+sn*rip
            y=(rear-front)/2-d*powers(cs,powr)-cs*rip
            zz=z
            if i<=4:
                y+=29*f**18-17*sn*f
                if i<2:zz+=12*f**4
                x+=8*sin(5*t+.3*i)*f
                if i>0:x+=16*sn*(1-i*.32)*abs(sn)**5
                zz+=([46,48,34,10,3][i])*sin(t+.35)+[0,1,.62,.5,0][i]*(15*sin(t*5)+10*cos(t*8))
                zz-=max(0,-cs)*[47,53,40,0,0][i]
                zz=max(27,zz)
                y+=30*f**6-15*sn*f
                y=min(y,-216) if cs<0 else y
                if i==4:zz=max(351,zz-57*bk**.6)
            if 5<=i<=9:
                zz=mix(z,[343,345,365,432,500][i-5],bk**.78)
                zz-=([50,75,94,62,18][i-5])*abs(sn)**3
                if i<9:zz+=f**2*(10-25*cs**24)-10
                if i in (6,7,8):zz=min(zz,540)
                if i in (5,6,7):y+=48*f**14-5*sn
                if i in (4,5,6,7):zz+=4*f**6
                if y>-207:zz=max(340.2,zz)
            if i in range(10,15):zz+=6*sin(t*2-.7*i)
            if i>13:
                y-=max(0,zz-650)*.064
                y+=max(0,cs)**12*7
                x-=(zz-650)*.015
                if i==18:zz-=31*f**4
                if i==19:zz-=15*abs(sn)**3+60*f**4;y-=26*f**4
                if i==20:zz-=4*abs(sn)**4+84*f**4;y-=62*f**4
            if i<10:
                fall=1 if i<5 else min(1,max(0,(-y-114*cs)/361))
                wts=wt('hips','skirtF',fall)
            elif i<=15:wts=wt('hips','spine',smooth((z-540)/118))
            else:wts=wt('spine','chest',smooth((z-710)/95))
            if 16<=i<=20 and abs(sn)>.68:wts=wt('chest','shoulder'+('L' if sn>0 else 'R'),.55*smooth((abs(sn)-.68)/.3))
            a.append(m.vert(vec(x,y,zz),wts))
        T.append(a)
    m.loft('skirts',(510,270),T[:11],[0,.035,.138,.29,.415,.54,.62,.7,.81,.92,1],seam=12)
    m.loft('sash',(325,53),T[10:15],[0,.095,.83,.936,1],seam=12)
    m.loft('robe',(380,136),T[14:],skip=lambda i,j:i>=2 and j%12 in (4,5,6,7),seam=6)
    for sign,k in [(1,'L'),(-1,'R')]:
        j=lambda i:(6*sign+i*sign)%24
        armhole=[T[16][j(i)] for i in (0,-1,-2)]+[T[h][j(-2)] for h in (17,18,19,20)]+[T[20][j(i)] for i in (-1,0,1,2)]+[T[h][j(2)] for h in (19,18,17,16)]+[T[16][j(1)]]
        sleeve(m,k,sign,armhole)
    a=[m.vert(vec(0,y,z),'skirtF') for y,z in [(-289,150),(-348,155),(-404,151)]]
    for s,k in [(1,'L'),(-1,'R')]:
        foot(m,k,s,[T[0][(s*i)%24] for i in range(13)]+a)
    # Fold the scarf out of the high collar
    cowl=[T[-1]]
    for i,(z,w,d,h) in enumerate([(924,151,120,104),(936,154,136,94),(964,143,133,99),(956,124,122,83),(978,109,119,57),(970,83,88,52),(936,59,61,23),(952,49,51,13),(978,46,47,4)]):
        a=[]
        for j in range(24):
            t=j*pi/12;sn,cs=sin(t),cos(t)
            q=t+.04*i
            dep=6*sin(3*q)+5*cos(5*q+i*.45)
            x=-7+(w+dep)*sn
            y=-23-(d+dep)*cs-14*max(0,-cs)
            zz=z-h*max(0,cs)**3-13*max(-cs,0)**5+sn*12*sin(i*.83-.6)+6*cos(3*t+i*.5)-10*sn*max(0,cs)
            if i<4:y-=max(0,cs)**4*([44,37,27,22][i])
            if i>=6:
                x-=i-4;zz=z-h*max(0,cs)
            wts='chest' if i<6 else wt('chest','neck',[.26,.57,.96][i-6])
            
            a.append(m.vert(vec(x,y,zz),wts))
        cowl.append(a)
    m.loft('cowl',(376,111),cowl[:7],seam=8)
    m.loft('throat',(161,46),cowl[6:],seam=12)
    skull(m,cowl[-1])
def skull(m,prev):
    M=base['face'].copy();M[:3,3]+=vec(-2,-9,-9)
    skull=[prev]
    # z, face at bridge, width of jaw, occiput, tip offset, arch of jaw
    for i,(z,y,w,back,tip,lift) in enumerate([
        (-28,-85,43,39,0,23),(-24,-97,53,60,0,27),(-12,-101,58,73,0,27),
        (-3,-100,62,81,2,25),(7,-105,64,89,3,22),(14,-102,65,95,3,24),
        (23,-99,66,100,1,20),(29,-99,67,100,13,16),(36,-100,68,100,22,12),
        (48,-100,69,102,15,7),(65,-99,70,108,9,2),(78,-100,71,111,7,0),
        (91,-105,73,112,4,0),(111,-102,79,111,1,0),(137,-94,88,102,0,0),
        (158,-78,85,93,0,0),(177,-55,65,74,0,0),(187,-31,39,52,0,0)]):
        a=[]
        for j in range(24):
            u=j if j<=12 else j-24
            h=abs(u);t=u*pi/12;f=max(cos(t),0)
            x=w*sin(t);yy=-(abs(y) if h<6 else back)*cos(t);zz=z+lift*(1-f**3)
            if h<6 and i<15:
                x=w*(1 if u>=0 else -1)*[0,.143,.295,.515,.766,.925][h]
                yy=y*[1,.986,.953,.904,.771,.51][h]-tip*[1,.36,.04,0,0,0][h]
                if i in (8,9,10,11,12):
                    yy+=[-4,-4,1,3,-3][i-8]*[0,0,.56,1,1,0][h]
                if h==4:zz+=2
                if i<=3:zz-=max(0,(1-cos(t))*cos(t))*29
            if h>=6:
                yy+=6
                if i>=10:x+=4*sin(5*t+.72*i)
            q=world(M,vec(x,yy,zz))
            a.append(m.vert(q,wt('neck','head',.84 if i==0 and h>4 else 1)))
        skull.append(a)
    m.loft('jaw',(166,29),skull[:2],seam=12)
    for key,indices,size in [('face',range(-5,6),(218,263)),('hair',range(5,20),(230,150))]:
        m.chart[key]=size
        for i,(a,b) in enumerate(zip(skull[1:],skull[2:])):
            rows=[0,.029,.076,.119,.16,.197,.239,.27,.305,.359,.44,.506,.575,.666,.767,.866,.943,1]
            for j,u in enumerate(indices[:-1]):
                h,k=u%24,(u+1)%24
                if h in (5,6,17,18) and 6<=i<11:continue
                x=j/(len(indices)-1);q=(j+1)/(len(indices)-1)
                m.face(key,[a[h],a[k],b[k],b[h]],[(x,rows[i]),(q,rows[i]),(q,rows[i+1]),(x,rows[i+1])])
    m.cap('top',(44,42),skull[-1])
    for k,s in [('L',1),('R',-1)]:
        loops=[]
        for x,y,z,w,h in [(78,-4,52,18,28),(84,-5,54,13,22)]:
            loops.append([m.vert(world(M,vec(s*(x+4*cos(t)),y+w*sin(t)+5*cos(t),z+h*cos(t))),'head') for t in np.arange(14)*pi/7])
        def at(i,j):return skull[1+i][s*j%24]
        edge=[at(6,j) for j in [5,6,7]]+[at(i,7) for i in range(7,12)]+[at(11,j) for j in [6,5]]+[at(i,5) for i in range(10,6,-1)]
        loops.insert(0,match_loop(m,edge,loops[0]))
        m.loft('ear'+k,(54,17),loops)
        m.cap('shell'+k,(33,43),loops[-1])
    # Crown knot, comb and side locks
    tube(m,'bun',(166,87),'head',12,[(0,56,149,33,34),(-9,79,165,63,53),(-5,105,187,66,60),(6,133,203,58,47),(14,154,211,36,31),(16,158,212,14,11)],X,'end',M)
    tube(m,'pin',(33,106),'head',6,[(-155,110,168,6),(-141,110,171,7),(100,110,207,7),(115,110,210,9),(135,109,214,7),(163,106,223,1)],Z,True,M)
    for i,points in enumerate([
       [(12,-73,165,13,9),(-20,-90,152,29,14),(-53,-88,123,28,16),(-79,-75,86,17,11),(-92,-61,65,12,8),(-112,-57,28,1,1)],
       [(-5,-79,160,11,8),(34,-90,146,24,11),(64,-64,112,22,12),(78,-23,94,17,9),(87,33,77,2,1)],
       [(-76,-40,111,9,8),(-89,-15,82,23,10),(-92,19,57,16,9),(-74,59,18,2,1)],
       [(65,-52,89,7,6),(80,-47,62,10,7),(78,-57,39,7,6),(84,-37,15,6,5),(79,-25,-9,1,1)],
       [(-70,-65,94,8,7),(-77,-59,54,8,6),(-86,-44,24,7,6),(-80,-43,-5,1,1)],
       [(48,63,151,14,9),(72,61,129,17,10),(95,32,98,2,2)]
    ]):
        tube(m,'lock'+str(i),(54 if i<3 else 30,93 if i<2 else 63),'head',5,points,Y if i not in [1,2] else Z,'end',M)
def foot(m,k,s,prev):
    F=joint('foot'+k)
    A=rz(s*7)
    rings=[prev]
    for i,(z,w,d,cy) in enumerate([(114,31,35,3),(73,33,46,0),(54,37,72,-21),(39,48,115,-60),(22,48,122,-66),(18,53,127,-66),(4,52,127,-66),(0,48,122,-66)]):
        loop=[]
        for j in range(16):
            t=pi*j/8;f=cos(t)
            x=w*powers(sin(t),.82)*(1+.14*f)-6*max(0,f)
            y=cy-d*powers(f,.76)
            zz=z+(7*sin(t*2) if i==1 else 0)
            if i==3:zz+=12*(1-f*f)
            p=F+A@vec(s*x,y,zz-74)
            wts=wt('foot'+k,'toe'+k,smooth((-y-100)/54)) if i>1 else wt('shin'+k,'foot'+k,.42 if i==0 else .89)
            # repeat opening with inside subdivision
            loop.append(m.vert(p,wts))
        rings.append(loop)
    m.loft('feet'+k,(185,109),rings,[0,.21,.34,.49,.73,.83,.87,.97,1],seam=8)
    m.cap('sole'+k,(32,68),rings[-1])
def sleeve(m,k,s,prev):
    a,b,c=[joint(n+k) for n in ('arm','fore','hand')]
    u,f=unit(b-a),unit(c-b)
    e=unit(np.cross(-Y,u))*s
    # ring radii at the deltoid, stay, elbow, hanging cuff and exposed forearm
    loops=[prev]
    for i,(t,w,d,drop,g) in enumerate([
        (.19,71,82,0,0),(.406,74,85,8,0),(.60,86,86,7,.03),(.66,61,62,0,.07),(.74,58,61,0,.14),
        (.82,73,76,23,.21),(.99,75,72,91,.46),(1.22,80,67,154,.75),(1.48,81,63,163,.91),
        (1.57,68,52,108,.96),(1.47,44,41,6,1),(1.69,35,36,0,1),(1.91,24,27,0,1),(1.98,23,23,0,1)]):
        ctr=mix(a,b,t) if t<1 else mix(b,c,t-1)
        r=unit(mix(u,f,g))
        A=unit(s*X-r*r[0]*s)
        B=unit(np.cross(r,A))*s
        loop=[]
        for j in range(16):
            h=pi*j/8; sn,cs=sin(h),cos(h)
            wave=1+(.076*cos(5*h+i*.58)+.047*sin(7*h-i*.2))*(1 if i<9 else .22)
            down=max(0,-sn)**1.5
            p=ctr+wave*(-A*cs*w+B*sn*d)
            p+=vec(s*drop*.36,drop*.22,-drop)*down
            if i<2:p+=Z*max(-cs,0)**2*(7 if i==0 else 4)
            if i==0:p-=X*s*9*max(-cs,0)**2
            if i<=1:p=mix(m.V[prev[j]],p,(.56 if cs>.3 else .92) if i==0 else 1)
            if i in [6,7,8,9]:p+=r*(sn*29+14*cos(3*h+i*.14))
            if cs>0 and i<5:
                p+=X*s*cs*([27,22,19,12,9][i])
            if i==0:wts=wt('shoulder'+k,'arm'+k,.54)
            elif i<11:wts=wt('arm'+k,'fore'+k,g)
            else:wts=wt('fore'+k,'hand'+k,[.02,.32,.67][i-11])
            if 5<=i<=9:
                grain=smooth((.46-sn)/.84)*[.3,.79,.93,.92,.76][i-5]
                wts={n:weight*(1-grain) for n,weight in wts.items()}
                wts['cape1' if k=='R' else 'cape2']=grain
            loop.append(m.vert(p,wts))
        loops.append(loop)
    m.loft('sleeve'+k,(232,253),loops[:12],[0,.114,.248,.354,.384,.438,.503,.639,.745,.865,.91,1])
    m.loft('wrist'+k,(107,75),loops[11:],seam=1)
    hand(m,k,loops[-1])
def hand(m,k,prev):
    right=k=='R'
    M=base[k];H='hand'+k
    # dorsal arch and knuckles
    loops=[]
    for i,(p,w,d) in enumerate([(vec(-85,46,-18),23,21),(vec(-72,31,-14),33,24),(vec(-49,4,-2),38,20),(vec(-28,-14,0),36,12)] if right else
        [(vec(52,73,24),24,20),(vec(48,55,21),31,22),(vec(42,30,12),37,17),(vec(40,1,6),37,11)]):
        loop=[]
        for j in range(16):
            h=j*pi/8;cs,sn=cos(h),sin(h)
            if i==3:
                cs=[1,.99,1,.5,0,-.5,-1,-.99,-1,-.99,-1,-.5,0,.5,1,.99][j]
                sn=max(-1,min(1,2*sn))
            if right:
                # side toward the viewer
                q=p+vec(-.57,-.82,0)*sn*d+Z*cs*w
            else:q=p+vec(-1,0,0)*cs*w+Z*sn*d
            loop.append(m.vert(world(M,q),H))
        loops.append(loop)
    def attach(a,b):
        # choose wrist seam and winding with minimum strain
        best=min(([a[(j*f+i)%16] for j in range(16)] for f in [-1,1] for i in range(16)),key=lambda t:sum(np.linalg.norm(m.V[i]-m.V[j]) for i,j in zip(t,b)))
        return best
    loops.insert(0,attach(prev,loops[0]))
    slot=11 if right else 15
    hole=[loops[2][(slot+i)%16] for i in range(4)]+[loops[3][(slot+i)%16] for i in (3,2,1,0)]
    m.loft('palm'+k,(102,73),loops,skip=lambda i,j:i==2 and (j-slot)%16<3)
    top=loops[-1]
    for j in range(4):
        old=[top[2+j],top[3+j]]
        if j==3:old+=[top[8]]
        old+=[top[13-j],top[14-j]]
        if j==0:old+=[top[0]]
        # unused vertices along ends are removed by reducing the end polygons
        if j==0:old=old[:-1]+[top[15],top[0],top[1]]
        if j==3:old=old[:2]+[top[7],top[8],top[9]]+old[3:]
        a=27-j*18
        if right:
            path=[(-28,-14,a),(-5,-21,a+2),(16,-14,a),(30,2,18) if j==0 else (15,4,a-2)]
            if j>=2:path=[(-28,-14,a),(-11,-27,a-2),(6-j,-21,a-4),(27-5*j,-11,a-6)]
        else:
            path=[(38-a,1,6),(42-a,-23,1),(43-a,-41,-9),(40-a,-50+max(0,j-1)*6,-19)]
        rings=[old]
        for i in range(1,4):
            loop=[]
            tangent=unit(vec(*path[min(i+1,3)])-vec(*path[i-1]))
            U=Z if right else -X;V=unit(np.cross(tangent,U))
            if not right:V=-V
            for h in range(len(old)):
                ang=pi/4+(h if j!=3 else [0,1,1.25,1.5,1.75,2,3][h])*pi/2
                if j==0:ang=pi/4+[0,1,2,3,3.25,3.5,3.75][h]*pi/2
                q=vec(*path[i])+(U*cos(ang)+V*sin(ang))*[11.9,10.6,8.5][i-1]
                if j==0 and not right:q[0]-=1.7
                if j==0 and right and i==3:q+=vec(1.7,-3.1,0)
                wts='fingersR' if j==0 and right else H
                loop.append(m.vert(world(M,q),wts))
            rings.append(loop)
        key='digit'+k+str(j)
        m.loft(key,(38,51),rings)
        m.cap(key+'_b',(12,12),rings[-1])
    tube(m,'thumb'+k,(39,49),H,8,([(-61,33,2,17),(-33,38,10,15),(-14,21,9,13),(-4,9.7,5,9)] if right else [(27,43,19,15),(-2,33,26,14),(-7,12,18,12),(-16,3,4.6,8)]),Z,'end',M,hole)
def quad(m,key,size,p0,U,V,w,steps=1,bend=0):
    m.chart[key]=size
    prev=None
    for i in range(steps+1):
        t=i/steps
        p=p0+t*V+unit(np.cross(U,V))*bend*sin(pi*t)
        a=[m.vert(p+U*q,w) for q in (0,1)]
        if prev:m.face(key,prev+a[::-1],[(0,t-1/steps),(1,t-1/steps),(1,t),(0,t)])
        prev=a
def props(m,d,b):
    # low chest, eased corners
    a=[]
    for i,(w,r,z) in enumerate([(248,180,0),(255,187,13),(255,187,324),(248,180,340)]):
        loop=[]
        for x,y in [(-w,-r+10),(-w+10,-r),(w-10,-r),(w,-r+10),(w,r-10),(w-10,r),(-w+10,r),(-w,r-10)]:
            loop.append(d.vert(vec(x,y,z),'root'))
        a.append(loop)
    d.loft('chest',(674,125),a,[0,.044,.956,1])
    d.cap('chestlid',(135,90),a[-1]);d.cap('base',(38,26),a[0])
    loops=[]
    for w,r,z in [(181,121,541),(187,125,545),(185,124,560)]:
        loops.append([d.vert(vec(x,y-355,z),'hips') for x,y in [(-w,-r),(w,-r),(w,r),(-w,r)]])
    d.loft('boardedge',(368,15),loops)
    for i,a in enumerate([loops[-1],loops[0]]):
        key=['board','boardback'][i]
        d.chart[key]=[(178,115),(84,54)][i]
        d.face(key,a,[(0,0),(1,0),(1,1),(0,1)])
    # folded leaf, writer holds it at its outer edge
    quad(m,'page',(184,116),vec(-80,-471,569),vec(289,0,0),vec(0,203,0),'gripL',3,0)
    for i,(x,y,t) in enumerate([(-281,-333,-21),(226,-474,26),(338,-222,-13),(-245,-554,29)]):
        R=rz(t);U=R@X*108;V=R@Y*(148+8*i)
        quad(d,'slip'+str(i),(58,84),vec(x,y,3)-.5*(U+V),U,V,'root',3,[6,10,14,4][i])
    for i in range(2):
        quad(m,'tuck'+str(i),(47,76),vec(23+35*i,-105+10*i,642),vec(31,11,-3),vec(11+16*i,-61+i,56+15*i),'spine',3,10)
    tube(m,'cord',(26,120),'belt',5,[(112,-86,623,7),(148,-102,564,7),(187,-196,484,7),(219,-238,358,7),(220,-233,311,7)],X,False)
    tube(m,'inkstone',(99,72),'belt',8,[(220,-233,311,19,12),(220,-239,297,39,17),(220,-246,222,39,16),(220,-247,206,25,12)],X,True)
    tube(b,'reed',(45,182),'handR',7,[(0,0,-110,1),(0,0,-94,7),(0,0,-75,9),(0,0,-67,8.1),(0,0,100,8.1),(0,0,137,8)],X,True,base['R'])
def model():
    m,d,b=[Clay(n) for n in ['body','desk','brush']]
    gown(m);props(m,d,b)
    from details import hanging
    hanging(m)
    return m,d,b
