"""Continuous contour cage. All forks are cut and bridged in the surface."""
from rig import *
tau=2*pi
def W(a,b,t):return {a:1-t,b:t}
def key(a,b):return (min(a,b),max(a,b))
class Skin:
    def __init__(self):
        self.P=[];self.W=[];self.F=[];self.seams=set();self.tags={};self.info=[]
    def vert(self,p,w,info=(0,0,0,0)):
        self.P.append(np.array(p));self.W.append({w:1} if isinstance(w,str) else {n:t for n,t in w.items() if t>0})
        self.info.append(info)
        return len(self.P)-1
    def face(self,tag,*q):
        self.F.append(q);self.tags[tuple(sorted(q))]=tag
    def cut(self,*q):
        for a,b in zip(q,q[1:]):self.seams.add(key(a,b))
    def seam(self,q):self.cut(*q,q[0])
    def cap(self,tag,q):
        self.face(tag,*q)
        if len(q)>4:self.seam(q)
        else:self.cut(*q)
    def band(self,tag,q,r,cut=(),skip=()):
        assert len(q)==len(r)
        for i in cut:self.cut(q[i],r[i])
        for i in range(len(q)):
            j=(i+1)%len(q)
            if i not in skip:self.face(tag,q[i],q[j],r[j],r[i])
    def bridge(self,tag,a,b,ca=0,cb=0):
        # Zip contours with different numbers of control points.
        a=a[ca:]+a[:ca];b=b[cb:]+b[:cb]
        n,m=len(a),len(b);i=j=0;self.cut(a[0],b[0])
        while i<n or j<m:
            q=[a[i%n],b[j%m]]
            t=(i+1)/n-(j+1)/m
            if t>=-1e-8:j+=1;q.append(b[j%m])
            if t<=1e-8:i+=1;q.append(a[i%n])
            self.face(tag,*q)
    def finish(self):
        self.P=np.array(self.P);self.info=np.array(self.info)
        for i in range(len(self.P)):
            assert abs(sum(self.W[i].values())-1)<.00001
        return self
def patch(grid,i,j,w,h):
    def at(a,b):return grid[a][b%len(grid[a])]
    return ([at(i,j+t) for t in range(w)]+[at(i+t,j+w) for t in range(h)]+
            [at(i+h,j+w-t) for t in range(w)]+[at(i+h-t,j) for t in range(h)])
def streamer(m,root,path,kind,index):
    """Loft a tapered, rolling strip from a polygon in the skirt.
    Stations are x,y,z, half width, half depth and axial turn, in mm/degrees."""
    first='shift1';last='shift2';l0='hips'
    p=np.array([q[:3] for q in path])*.001
    base=np.mean([m.P[i] for i in root],0)
    n=len(root);m.seam(root)
    prev=root;side=X
    for j,(_,_,_,a,b,tw) in enumerate(path[:-1]):
        D=unit(p[j+1]-(p[j-1] if j else base))
        side=unit(side-D*(side@D))
        U=rot(D,tw)@side; V=np.cross(D,U)
        d=length(p[j]-bones[first][1])
        f=ease((d-.025)/.115);t=ease((d-.155)/.223)
        if j==0:
            f=.28
            t=0
        wt={l0:1-f,first:f*(1-t),last:t}
        if j==1: n=4
        q=[]
        for k in range(n):
            phi=tau*k/n
            q.append(m.vert(p[j]+.001*(a*cos(phi)*U+b*sin(phi)*V),wt,(cos(phi),sin(phi),d,index)))
        if not j:
            def score(r):return sum(length(m.P[i]-m.P[k])**2 for i,k in zip(r,q))
            branches=[r[h:]+r[:h] for r in [prev,prev[::-1]] for h in range(n)]
            prev=min(branches,key=score)
        if len(prev)!=n:
            for a0,b0 in [(prev[:len(prev)//2+1],q[:3]),(prev[len(prev)//2:]+[prev[0]],q[2:]+[q[0]])]:
                if len(a0)==4:
                    m.face(kind,a0[0],b0[0],b0[1],a0[1]);m.face(kind,a0[1],b0[1],a0[2]);m.face(kind,a0[2],b0[1],b0[2],a0[3])
                else:
                    m.face(kind,a0[0],b0[0],a0[1]);m.face(kind,a0[1],b0[0],b0[1],a0[2]);m.face(kind,a0[2],b0[1],b0[2],a0[3]);m.face(kind,a0[3],b0[2],a0[4])
                m.cut(a0[0],b0[0])
        else:m.band(kind if j else kind+'base',prev,q,[0,n//2])
        prev=q
    i=m.vert(p[-1],last,(0,0,d+.094,index))
    for j in range(n):m.face(kind,prev[j-1],prev[j],i)
    m.cut(prev[0],i,prev[n//2])

# The face rings turn obliquely at the nape. The last one is the base of
# the entire train of hair. No hidden cap or cards behind the forehead.
def scalp(i,j,x,y,z):
    k=abs(j)
    if i==21:
        if k>=4:z-=14*(k-4)/4;y-=11*((k-4)/4)**2
        return x,y,z
    if k<4 and i<=23:
        if i==23:
            y-=[3,2,1,0][k]
            z+=[-2,1,1,-3][k]
        return x,y,z
    rows={
        22:[(95,-2,1700),(90,-46,1694),(69,-85,1684),(36,-123,1677),(0,-135,1674)],
        23:[(101,-4,1727),(95,-57,1711),(73,-101,1697),(41,-137,1688),(0,-150,1683)],
        24:[(0,95,1764),(35,89,1766),(67,67,1761),(91,36,1756),(101,-13,1747),
            (99,-73,1721),(77,-117,1704),(43,-151,1700),(0,-167,1694)],
        25:[(0,56,1794),(35,52,1796),(69,36,1787),(95,3,1778),(102,-37,1768),
            (96,-93,1742),(78,-138,1717),(42,-167,1716),(0,-184,1710)]}
    a,b,c=rows[i][k+len(rows[i])-9]
    return a*np.sign(j),b,c+(2 if j>0 else -1)*sin(pi*k/8)

def plume(m,T):
    m.maps=[];m.flow={}
    def strands(q,along):
        for k,pt in enumerate(q):
            phi=tau*k/len(q)
            m.flow[pt]=(sin(phi),cos(phi),along,0)
    def half(q):
        i=len(q)//4
        return q[-i:]+q[:i+1],q[i:3*i+1]
    def chart(q,r,wide,y):
        for j,row in enumerate(half(q)):
            for u,k in enumerate(row):
                r[j][k]=(wide*(u/(len(row)-1)-.5),y)
    # Front and back halves have independent UVs and share their painted flow field.
    maps=[{},{}];m.maps.extend(maps)
    for i,row in enumerate(T[21:26]):
        strands(row,[-.153,-.124,-.083,-.041,0][i])
        if i<4:
            for u,k in enumerate(half(row)[1]):
                maps[1][k]=((u/8-.5)*[137,141,145,147][i],[-52,-39,-26,-12][i])
    prev=T[-1];m.cut(*half(prev)[0]);chart(prev,maps,147,0)
    # x, y, z, transverse radii, roll, section tilt and longitudinal UV.
    # X crosses the head, the initial upper half of each section faces the viewer.
    stations=[
        (-1, -94,1770,101,114,  0,69, 22),
        (-4,-121,1784, 94, 99,  3,70, 43),
        (-7,-146,1801, 86, 89,  7,66, 63),
        (-4,-174,1828, 81, 78, 14,60, 83),
        ( 8,-206,1861, 77, 64, 21,53,102),
        (30,-242,1887, 73, 52, 29,46,122),
        (45,-281,1901, 68, 45, 35,43,143),
        (50,-321,1910, 60, 37, 42,45,164),
        (47,-360,1925, 51, 32, 47,48,182),
        (39,-391,1950, 44, 26, 53,50,201)]
    def weight(d):
        a=ease((d-.022)/.133);b=ease((d-.158)/.205)
        return {'head':1-a,'hair1':a*(1-b),'hair2':b}
    for i,(x,y,z,rx,rz,tw,tilt,h) in enumerate(stations):
        c=.001*v(x,y,z)
        d=length(c-bones['hair1'][1])
        A=pitch(tilt)@roll(-tw)
        row=[]
        n=16 if i<3 else 12
        for k in range(n):
            phi=k*tau/n
            ripple=1+.033*sin(3*phi+i*.47)+.02*cos(5*phi-i*.26)
            pos=A@v(rx*sin(phi),0,rz*cos(phi))*ripple
            row.append(m.vert(c+.001*pos,weight(d)))
        strands(row,d)
        if len(prev)==n:
            m.band('hair',prev,row,[n//4,3*n//4])
        else:
            for a,b in zip(half(prev),half(row)):
                m.cut(a[0],b[0])
                for q in range(2):
                    l,r=a[q*4:],b[q*3:]
                    m.face('hair',l[0],l[1],r[1],r[0]);m.face('hair',l[1],l[2],r[1])
                    m.face('hair',l[2],l[3],r[2],r[1]);m.face('hair',l[3],l[4],r[3],r[2])
        chart(row,maps,1.03*(rx+rz)*.62,h)
        prev=row
    m.seam(row)
    # Separate only the last handspan. Each end is grown from a shared
    # fold across the section, with the middle ribbon running the furthest.
    fans=[
        ([11,0,1,5,6,7],[(32,-422,1981,21,17),(28,-448,2013,18,15),(31,-479,2033,14,12),(42,-512,2042,10,9),(76,-556,2028)]),
        ([1,2,3,4,5],[(62,-397,2006,19,15),(67,-419,2040,15,13),(72,-446,2064,13,11),(88,-479,2077,10,9),(123,-520,2069)]),
        ([7,8,9,10,11],[(4,-440,1957,16,16),(-5,-465,1981,13,12),(-3,-495,1999,11,9),(23,-534,1996)])]
    for j,(part,path) in enumerate(fans):
        root=[prev[k] for k in part]
        stream_end(m,root,path,j)
    # Short, flat cheek wisps, rooted in the temple, sweeping down and back.
    for k,s in enumerate([1,-1]):
        root=patch(T,22,3 if s>0 else 12,1,1)
        m.seam(root)
        path=[(101,44,1688,19,10),(101,36,1657,15,9),(94,14,1634,13,9),(76,-35,1604)]
        if s<0:path=[(99,47,1682,17,10),(100,40,1652,14,9),(93,22,1628,12,9),(78,-27,1596)]
        stream_end(m,root,[(s*x,y,z,*rest) for x,y,z,*rest in path],3+k)

def stream_end(m,root,path,j):
    # A pair of unfolding strips with a common end point.
    charts=[{},{}];m.maps.extend(charts)
    pts=[np.mean([m.P[i] for i in root],0)]+[.001*v(*q[:3]) for q in path]
    axis=Y if j>=3 else roll(-46)@X
    prev=root
    off=0.
    for i,(_,_,_,a,b) in enumerate(path[:-1]):
        D=unit(pts[i+2]-pts[i])
        axis=unit(axis-D*(axis@D))
        normal=np.cross(D,axis)
        q=[]
        for t in range(4):
            ph=t*pi/2
            p=pts[i+1]+.001*(a*cos(ph)*axis+b*sin(ph)*normal)
            q.append(m.vert(p,'hair2' if j<3 else 'head',(cos(ph),sin(ph),i+1,j)))
        if not i:
            # Map the root polygon to four rails, allowing a fifth or sixth
            # point at the fork. Choose the shortest untwisted correspondence.
            def score(r):
                return sum(length(m.P[r[u]]-m.P[v])**2 for u,v in zip(rails,q))
            n=len(root)
            rails={4:[0,1,2,3],5:[0,1,3,4],6:[0,1,3,4]}[n]
            # The three forks inherit the winding of the parent loop.
            rings=[root[::-1]] if j<3 else [root,root[::-1]]
            prev=min([r[h:]+r[:h] for r in rings for h in range(n)],key=score)
        else:rails=[0,1,2,3]
        for k in range(4):
            start=rails[k];end=rails[k+1] if k<3 else len(prev)
            p=prev[start:end]+[prev[end%len(prev)]]
            m.face('wisp',*p,q[(k+1)%4],q[k])
            if k%2==0:m.cut(p[0],q[k])
            if not i:
                for u,t in enumerate(p):
                    longitude=k%2-1+u/(len(p)-1)
                    charts[k//2][t]=(longitude*24,8*longitude**2-5)
        off+=length(pts[i+1]-pts[i])*565
        for k in range(2):
            for u in range(3):charts[k][q[(2*k+u)%4]]=((u-1)*a*.92,off)
        prev=q
    tip=m.vert(pts[-1],'hair2' if j<3 else 'head',(0,0,len(path),j))
    for k in range(4):m.face('wisp',prev[k],prev[(k+1)%4],tip)
    m.cut(prev[0],tip,prev[2])
    for ch in charts:ch[tip]=(0,off+length(pts[-1]-pts[-2])*565)

def body():
    m=Skin();T=[]
    # z, width, sternum and back depth, fore-aft offset
    levels=[(616,194,151,182,-12),(707,189,138,163,-10),(805,166,121,148,-6),
        (882,163,117,134,0),(963,139,105,104,0),(1032,119,92,86,0),
        (1109,117,94,85,0),(1183,134,110,90,0),(1251,149,134,99,0),
        (1312,152,139,101,0),(1361,162,118,92,0),(1416,169,94,83,0),
        (1455,157,68,67,0),(1472,88,54,59,0),(1499,54,46,54,0),(1540,47,46,49,1),
        (1565,55,79,63,2),(1591,69,100,75,0),(1618,77,103,91,0),(1636,82,101,97,0),
        (1655,88,100,103,0),(1680,90,96,108,0),(1700,95,104,112,-2),
        (1733,102,106,113,-4),(1769,99,96,105,-8),(1797,77,69,80,-14)]
    omit=set()
    tails=[(1,4,2,1),(2,6,2,1),(1,8,2,1),(2,10,2,1)]
    locks=[(22,3,1,1),(22,12,1,1)]
    for a,b,w,h in tails+locks+[(9,3,2,3),(9,11,2,3)]:
        for i in range(a,a+h):
            for j in range(b,b+w):omit.add((i,j))
    for i,(z,rx,rf,rb,y) in enumerate(levels):
        q=[]
        for j in range(16):
            js=j if j<=8 else j-16
            t=js*pi/8
            if 16<=i<=23 and abs(js)<4:t=np.sign(js)*radians([0,12,29,54][abs(js)])
            u,l=sin(t),cos(t)
            x=rx*u;yy=y+(rf if l>0 else rb)*l;zz=z
            k='L' if js>0 else 'R'
            if i<=8:
                pleat=sin(5*t-z*.003)+.5*sin(9*t+z*.006)
                f=1+pleat*[.14,.10,.072,.053,.03,.016,.013,.016,.014][i]
                x*=f;yy*=f
                if i<3:zz+=[-125,18,-82,32,-133,-14,55,-114,10,-64,28,-32,-157,38,-37,17][j]*[1,.28,.11][i]
                if i<4:yy-=max(-l,0)**4*[42,30,12,7][i]
            if i<5:
                weight=.84*ease((.929-zz*.001)/.339)
                wt={'hips':1-weight,'legL':weight*(.5+.5*np.clip(x/73,-1,1)),'legR':weight*(.5-.5*np.clip(x/73,-1,1))}
            elif i<=7:wt=W('hips','spine',ease((z-954)/158))
            elif i<10:wt=W('spine','chest',ease((z-1168)/155))
            elif i<14:wt=W('chest','neck',ease((z-1450)/70))
            elif i<=15:wt=W('neck','head',ease((z-1522)/54))
            else:wt='head'
            if 8<=i<=10 and l>0:yy+=11*sin(2*t)**2-4*l**12
            if 9<=i<=12:
                if i in (9,10):x*=1-.115*abs(u)**6
                zz-=abs(u)**6*[2,0,0,1][i-9]
                wt=W('chest','shoulder'+k,ease((abs(x)-49)/115)*[.31,.64,.89,.81][i-9])
            if i==23 and l>0:yy+=6*l;zz+=3*sin(4*t)
            if i==24 and l>0:yy+=9*l
            if i==16:zz-=23*max(l,0)**5;yy+=19*max(l,0)**5
            if 17<=i<=22 and l>0:
                yy+=([2,3,22,12,4,3][i-17]*l**97+4*sin(2*t)**2)
                if abs(js)==1 and i in (19,20):yy+=4
                if i==17:zz-=6*l**6
                if i==19:zz-=6*(1-l**38)*l
                x*=1+.092*l*l
            if i>=21:
                x,yy,zz=scalp(i,js,x,yy,zz)
            q.append(m.vert(.001*v(x,yy,zz),wt,(u,l,z*.001,0)))
        if i:
            tag='dress' if i<=14 else 'neck' if i<=16 else 'head'
            m.band(tag,T[-1],q,[4,12] if i not in [10,11,12] else [],[j for j in range(16) if (i-1,j) in omit])
        T.append(q)
    m.seam(T[14]);m.seam(T[16])
    plume(m,T)
    m.tail_start=len(m.P)
    print('head/torso',len(m.P))
    trails=[
    [(230,-145,740,77,19,75),(271,-274,642,88,18,68),(313,-389,571,71,14,51),(362,-532,576,52,13,29),(386,-638,615,41,12,2),(446,-720,621,24,10,-8),(506,-777,577,0,0,0)],
    [(78,-222,844,72,24,18),(82,-341,892,78,23,27),(50,-443,945,64,18,40),(62,-553,947,49,14,23),(113,-671,897,25,10,34),(144,-768,917,0,0,0)],
    [(-81,-292,772,59,23,-15),(-134,-390,698,70,20,-28),(-165,-518,634,60,17,-44),(-175,-624,665,48,13,-42),(-170,-706,710,28,12,-32),(-114,-792,716,0,0,0)],
    [(-208,-137,852,66,21,-68),(-254,-253,800,84,18,-64),(-261,-381,813,71,18,-43),(-247,-479,875,52,15,-20),(-203,-561,944,36,13,-24),(-158,-641,955,22,11,-21),(-106,-736,904,0,0,0)]]
    for j,(r,path) in enumerate(zip(tails,trails)):streamer(m,patch(T,*r),path,'tail',j)
    m.seam(T[0])
    # Inside of hem, then shared gusset and legs
    inner=[]
    for j,h in enumerate(T[0]):
        p=m.P[h];inner.append(m.vert(v(p[0]*.84,p[1]*.67,.676+(p[2]-.6)*.13),m.W[h]))
    m.band('inside',T[0],inner,[0,4,8,12]);m.seam(inner)
    crotch=m.vert(v(0,0,.688),'hips')
    print('tails',len(m.P))
    for k,s in sides.items():
        leg(m,k,s,[inner[(s*j)%16] for j in range(9)]+[crotch])
        print('leg',len(m.P))
        arm(m,k,s,patch(T,9,3 if s>0 else 11,2,3))
        print('arm',len(m.P))
    return m.finish()

def leg(m,k,s,prev):
    U='leg'+k;L='shin'+k;F='foot'+k
    m.seam(prev)
    for i,(z,x,y,w,a,b) in enumerate([
        (575,76,9,59,70,73),(479,70,13,52,55,57),(420,68,14,49,56,48),(375,68,6,46,48,49),
        (291,68,-2,53,46,69),(231,64,-5,48,40,60),(119,50,-3,32,33,36),
        (48,40,0,27,28,29),(0,39,0,31,36,36),(-39,40,1,32,31,43),
        (-91,43,14,32,34,34),(-144,49,37,43,29,31),(-178,51,47,42,26,26),(-191,48,50,32,18,18)]):
        q=[]
        for j in range(8):
            t=(j-1)*pi/4;u,l=sin(t),cos(t)
            zz=z
            if i>=11:zz+=max(u,0)**1.3*(i-10)*6
            if i<8:wt=W(U,L,ease((535-z)/230))
            else:wt=W(L,F,ease((38-z)/72))
            q.append(m.vert(.001*v((x+u*w*(.87 if i>=9 else 1))*s,y+l*(a if l>0 else b),zz),wt,(u,l,zz*.001,s)))
        if not i:m.bridge('leg',prev,q,9,7);m.seam(q)
        else:m.band('leg',prev,q,[3,7])
        prev=q
    m.cap('leg',q)

def arm(m,k,s,prev):
    U='arm'+k;L='fore'+k;H='hand'+k;G='fingers'+k
    A,E=bones[U][1:];B=bones[L][2]
    m.seam(prev)
    # 10 edge socket round shoulder to eight edge sleeve opening.
    if s<0:prev=[prev[(2-i)%10] for i in range(10)]
    # order in socket: underarm front, underarm, back, posterior, top back, top, top front
    down=unit(E-A);forward=unit(B-E); D,T,N=handframe(s)
    for i,(t,w,d) in enumerate([(28,73,72),(91,63,65),(146,66,63),(130,41,40),(192,38,41),(274,31,34),(316,32,35),(345,33,32),(395,40,40),(452,36,36),(542,27,25),(620,29,20),(656,33,20)]):
        pt=A+(E-A)*t/336 if t<=336 else E+(B-E)*(t-336)/320
        axis=unit(mix(down,forward,ease((t-270)/130)))
        w0=unit(s*X-axis*(s*X@axis)); r0=s*np.cross(w0,axis)
        if i>=9:
            f=ease((t-450)/225);w0=unit(mix(w0,T,f));r0=unit(mix(r0,N,f))
        q=[]
        for j in range(8):
            phi=(j-5)*pi/4;u,l=cos(phi),sin(phi)
            p=pt+.001*(u*w*w0+l*d*r0)
            if i<3:
                p+=Z*.001*(u*[43,20,8][i])+s*X*.001*[5,5,1][i]
                if i==2:p+=down*.001*[0,-25,7,-24,16,-25,56,-11][j]
                if i==0:
                    p[2]+= .014*max(u,0)
                    if j in (0,1,2):
                        p=m.P[prev[j]]+v(s*.017,.005,-.010)
                        p[2]+=.007*abs(l)
                        p[1]+=.013*l
                        p[0]+=.008*s
                if i in [1,2] and u<0:
                    p[0]=s*max(.154+.005*i,abs(p[0]))
                    if j==1:p[2]-=.010
            if 3<=i<=5 and u<0:p[0]+=s*max(0,.177-abs(p[0]))
            wt=W('shoulder'+k,U, [(.56 if j in (0,1,2) else .32),.84,1.][i] if i<3 else 1.)
            if i==0 and j in [4,5,6]:p[0]-=.018*s
            if i==1 and j in (0,1,2):p[0]+=.013*s
            if i==0 and j==5:p[2]+=.013
            if i==2 and j in (4,6):p+=s*.012*X
            if i==2 and j==6:p-=.005*Z
            if t>190:wt=W(U,L,ease((t-273)/124))
            if t>500:wt=W(L,H,ease((t-601)/108))
            q.append(m.vert(p,wt,(u,l,t*.001,s)))
        if not i:m.bridge('sleeve',prev,q,1,1);m.seam(q)
        else:m.band('sleeve' if i<=3 else 'arm',prev,q,[1,5])
        if i==3:m.seam(q)
        prev=q
    # Palm seen from fingertips, from thumb side toward pinkie, then back.
    # Arm ring j1=-T, j3=-N, j5=T, j7=N
    def palm(x,y,z,w):
        return m.vert(B+.001*(x*T+y*N+z*D),w,(x*.001,y*.001,z*.001,s))
    def row(h,rx,ry,curve):
        q=[]
        for j in range(10):
            u=(j if j<5 else 9-j)*.5-1;l=-1 if j<5 else 1
            q.append(palm(rx*u+(.9 if h>80 else -5),ry*l*(1-.23*u*u)+5*u*u,h-curve*u*u,W(H,G,ease((h-94)/62))))
        return q
    q=row(43,47,19,5);m.seam(prev);m.bridge('hand',prev,q,1,0);m.seam(q)
    r=row(82,56,17,7);m.band('hand',q,r,[0,5],[9])
    h=row(118,57,14,14);m.band('hand',r,h,[0,5])
    roots=[[q[0],q[9],r[9],r[0]]]+[[h[j],h[j+1],h[8-j],h[9-j]] for j in range(4)]
    # Two knuckle sections and a clipped fingertip. Each web is shared.
    for j,(base,points) in enumerate(zip(roots,[
        [(-73,16,75,16),(-96,26,106,13),(-111,38,124,9)],
        [(-60,1,160,13),(-73,7,199,11),(-82,17,220,8)],
        [(-21,-5,172,13),(-26,0,222,11),(-25,11,241,9)],
        [(21,-4,168,12),(33,1,213,10),(37,12,232,8)],
        [(60,2,146,11),(80,6,179,9),(90,14,197,8)]])):
        m.seam(base)
        for a,(x,y,z,rad) in enumerate(points):
            q=[]
            for l1,l2 in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                x0,z0=(.69, .73) if j==0 else (1,.28-.11*j)
                q.append(palm(x+rad*x0*l1,y+rad*l2,z+rad*z0*l1,W(H,G,([.04,.17,.24] if j==0 else [.91,1,1])[a])))
            if a==0:
                rr=[p[h:]+p[:h] for p in [base,base[::-1]] for h in range(4)]
                base=min(rr,key=lambda r:sum(length(m.P[u]-m.P[t])**2 for u,t in zip(q,r)))
            m.band('digit',base,q,[2]);base=q
        m.cap('digit',base)

groove=yaw(-24)
def quarry(m,rock):
    # Quarry cuts in the coordinate system of the rope. Stations 3 to 7
    # retain the groove. Keep contact points from the animation unchanged.
    cuts={
    0:[(-212,-34,369),(-217,77,346),(-213,127,316),(-218,125,257),
       (-215,130,189),(-206,110,118),(-205,6,71),(-220,-67,79),
       (-211,-109,140),(-232,-129,201),(-205,-161,303),(-213,-107,370)],
    1:[(-137,-16,425),(-136,121,405),(-146,200,365),(-157,192,296),
       (-168,205,158),(-166,143,71),(-163,-9,36),(-178,-108,53),
       (-155,-173,88),(-182,-190,191),(-179,-181,317),(-163,-141,384)],
    2:[(-98,16,431),(-90,123,416),(-77,227,342),(-109,225,292),
       (-80,201,84),(-81,132,38),None,(-70,-129,29),
       (-87,-211,78),(-96,-221,195),(-108,-214,301),(-87,-127,422)],
    8:[(92,12,438),(78,106,421),(106,198,348),(84,217,278),
       (114,211,98),(91,179,57),(125,6,19),(108,-151,36),
       (86,-198,116),(91,-215,249),(89,-208,355),(115,-121,409)],
    9:[(152,8,396),(146,91,365),(169,149,318),(201,163,207),
       (178,192,80),(165,138,32),(186,-3,31),(184,-99,46),
       (159,-192,83),(162,-203,196),(143,-204,328),(163,-101,377)],
    10:[(182,35,349),(183,101,325),(238,114,251),(216,151,234),
        (218,142,123),(241,74,72),(237,-5,64),(223,-73,62),
        (211,-108,98),(219,-120,201),(207,-114,279),(186,-93,344)]}
    for section,points in cuts.items():
        for i,coords in zip(rock[section],points):
            if coords:m.P[i]=groove@v(*coords)*.001
    m.P[12]=groove@v(-.237,-.022,.224)
    m.P[133]=groove@v(.236,.004,.231)

def stone():
    m=Skin();rng=np.random.default_rng(760)
    N=12; rock=[]
    for i,(x,r) in enumerate([(-218,113),(-151,191),(-74,226),(-31,232),(-19,212),(0,244),(19,212),(31,229),(98,221),(176,170),(225,97)]):
        q=[]
        for j in range(N):
            a=tau*j/N
            n=1 if 3<=i<=7 else 9
            rx=x+n*rng.uniform(-.85,.85)
            a+=n*rng.uniform(-.014,.014)
            rr=r+rng.uniform(-n,n)+4*cos(a*3)
            z=222+rr*cos(a)
            if j==6 and 2<=i<=8:z=0 if i in [2,3,7] else 10
            z=max(0,z)
            p=groove@v(rx,rr*sin(a),z)*.001
            q.append(m.vert(p,'stone',(sin(a),cos(a),x*.001,i)))
        if i:m.band('lash' if i in (5,6) else 'rock',prev,q,[0,6],[11,0] if i in (5,6) else [])
        if i in (0,10):
            m.seam(q); pole=m.vert(groove@v(-.25 if i==0 else .25,0,.226),'stone')
            for j in range(N):m.face('rock',q[j-1],q[j],pole)
        rock.append(q);prev=q
    quarry(m,rock)
    m.rock=len(m.P)
    # One continuous toroidal binding with two openings for the knot and lead.
    cuff=[]
    for i in range(12):
        a=tau*i/12;q=[]
        for j,(x,y,z) in enumerate([(.102,.07,-.042),(.114,.079,-.029),(.115,.079,.027),(.104,.071,.046),(.097,.066,.035),(.094,.063,-.025)]):
            pt=pitch(27)@v(x*cos(a),y*sin(a),z+.005*sin(a*2))+v(0,.02,.024)
            q.append(m.vert(pt-v(.104,.005,.018),'cord1',(cos(a),sin(a),z,j)))
        cuff.append(q)
    for i,q in enumerate(cuff):
        m.band('cuff',q,cuff[(i+1)%12],[4], [1] if i in [1,2] else [0] if i in [0,11] else [])
    m.seam(cuff[0])
    def orient(base,q):
        rr=[p[h:]+p[:h] for p in [base,base[::-1]] for h in range(len(base))]
        return min(rr,key=lambda r:sum(length(m.P[u]-m.P[t])**2 for u,t in zip(q,r)))
    prev=patch(cuff,1,1,1,2);m.seam(prev)
    for i,(y,w,h) in enumerate([(.122,.051,.054),(.149,.036,.032)]):
        q=[]
        for j in range(6):
            a=tau*j/6
            p=v(.047+w*cos(a),y,.004+h*sin(a))
            q.append(m.vert(p-v(.104,.005,.018),'cord1',(cos(a),sin(a),y,i)))
        if i==0:prev=orient(prev,q)
        m.band('knot',prev,q,[0,3]);prev=q
    m.cap('knot',q)
    m.cord=len(m.P)
    f=rest()
    prev=patch(cuff+[cuff[0],cuff[1]],11,0,1,2);m.seam(prev)
    for i,pt in enumerate(f.path):
        q=[]
        diff=unit(f.path[min(i+1,5)]-f.path[max(i-1,0)])
        if i in (0,5):diff=-Z
        U=unit(np.cross(diff,Y));V=np.cross(diff,U)
        n='cord'+str(i+1) if i<5 else 'stone'
        for j in range(6):
            a=tau*j/6
            p=pt+.021*(cos(a)*U+sin(a)*V)
            if i==0:p+=v(.023,-.002,-.066)
            if i==5:p+=v(0,0,.044)
            q.append(m.vert(bones[n][1]+f.mat(n).T@(p-f.pos(n)),n,(cos(a),sin(a),i*.147,j)))
        if i==0:prev=orient(prev,q)
        m.band('cord' if i else 'tie',prev,q,[3])
        if i==0:m.seam(q)
        prev=q
    end=patch(rock,4,11,2,2);m.seam(end);m.seam(prev)
    pp=f.skin(m)
    rr=[p[h:]+p[:h] for p in [end,end[::-1]] for h in range(8)]
    end=min(rr,key=lambda r:sum(length(pp[q[j]]-pp[r[round(j*8/6)]])**2 for j in range(6)))
    m.bridge('tie',prev,end)
    return m.finish()
