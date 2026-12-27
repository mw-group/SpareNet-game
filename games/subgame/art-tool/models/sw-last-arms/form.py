"""Millimetre patterns in engine axes. Each corner carries an atlas address
and brush coordinates. Sewing and winding are checked before Blender sees it."""
import numpy as np
from math import sin, cos, pi
from collections import defaultdict

class Pattern:
    def __init__(self,name,part):
        self.name,self.part=name,part
        self.v=[]; self.faces=[]
    def point(self,x,y,z):
        self.v.append((x,y,z))
        return len(self.v)-1
    def poly(self,name,*corners):
        # Split the short way on the radiused portions.
        if len(corners)==4:
            p=np.array([self.v[t[0]] for t in corners])
            if np.linalg.norm(p[1]-p[3]) < np.linalg.norm(p[0]-p[2]):
                corners=corners[1:]+corners[:1]
        for i in range(1,len(corners)-1):
            self.faces.append((name,[corners[0],corners[i],corners[i+1]]))
    def span(self,name,a,b):
        assert len(a)==len(b)
        for i in range(len(a)-1):
            self.poly(name,a[i],a[i+1],b[i+1],b[i])
    def finish(self,limit,genus):
        edge=defaultdict(list)
        for i,(k,p) in enumerate(self.faces):
            for a,b in zip(p,p[1:]+p[:1]):
                a,b=a[0],b[0]
                edge[tuple(sorted((a,b)))].append((i,a<b))
        assert all(len(t)==2 for t in edge.values()),[(k,t) for k,t in edge.items() if len(t)!=2][:10]
        links=defaultdict(list)
        for (a,ad),(b,bd) in edge.values():
            links[a].append((b,ad==bd)); links[b].append((a,ad==bd))
        flip={0:False}; todo=[0]
        while todo:
            i=todo.pop()
            for j,f in links[i]:
                if j in flip: assert flip[j]==(flip[i]^f)
                else: flip[j]=flip[i]^f; todo.append(j)
        assert len(flip)==len(self.faces)<=limit
        assert len(self.v)-len(edge)+len(self.faces)==2-2*genus
        for i,f in flip.items():
            if f:self.faces[i][1].reverse()
        self.v=np.asarray(self.v,dtype=float)
        assert np.min(np.linalg.norm(self.v[[a for a,b in edge]]-self.v[[b for a,b in edge]],axis=1))>0.001
        volume=np.linalg.det(self.v[self.indices()]).sum()/6
        if volume<0:
            for _,p in self.faces:p.reverse()
        self.v*=.001
        print(self.name,len(self.v),'points',len(self.faces),'triangles',round(abs(volume)/1000),'cc')
        return self
    def indices(self):
        return np.array([[c[0] for c in p] for k,p in self.faces])
    def uv(self):
        return np.array([[c[1:3] for c in p] for k,p in self.faces])/512.

def needle():
    m=Pattern('spareneedle','great')
    # Bevels run all around the axle, including the inside of the bore.
    band=[(-13,54),(-7,60),(7,60),(13,54),(12,36),(6,30),(-6,30),(-12,36)]
    eye=[]
    for j in range(20):
        a=j*pi/10
        eye.append([m.point(x,-360+r*cos(a),r*sin(a)) if not (j==0 and i in (1,2)) else None
                    for i,(x,r) in enumerate(band)])
    for j in range(20):
        def side(i,t):
            return (eye[t%20][i%8],354+151*(t-j//10*10)/10,327+(j//10)*94+10*i,t/20,i)
        for i in range(8):
            if j in (0,19) and i<3: continue
            m.poly('eye',side(i,j),side(i,j+1),side(i+1,j+1),side(i+1,j))
    # Start at the crown of the eye, wind towards the thumb. No buried caps.
    cuff=[eye[19][0],eye[19][1],eye[19][2],eye[19][3],eye[0][3],
          eye[1][3],eye[1][2],eye[1][1],eye[1][0],eye[0][0]]
    grip=[cuff]
    for h,r,d in [(-293,19,20),(-280,18.8,19),(-261,17.6,18.2),(-122,17,17.8),(47,17.9,18.2),(60,19.6,19.4),(70,18,18.4)]:
        row=[]
        for i in range(10):
            a=(i-4)*pi/5+pi/10*min(1,(h+293)/175)
            y=h+(0 if h==70 else (cos(a+.5)*1.7 if h in (-280,47,60) else .8*sin(a)))
            row.append(m.point(r*cos(a),y,d*sin(a)/(sin(.4*pi) if h<-265 else 1)))
        grip.append(row)
    def line(row):
        return [(row[i%10],354+15.1*i,6+298*(70-m.v[row[i%10]][1])/379,i/10,0) for i in range(11)]
    for a,b in zip(grip,grip[1:]):m.span('binding',line(a),line(b))
    # Two wide planes on either side of the ridge with iron exposed at the grind.
    blade=[grip[-1][1:]+grip[-1][:1]]
    for h,depth in [(80,9),(80+1480/3,8.25),(80+2960/3,5.8)]:
        w=45*(1560-h)/1480
        blade.append([m.point(x*depth,h,z*w) for x,z in
                      [(0,-1),(.42,-.836),(1,-.078),(1,.078),(.42,.836),
                       (0,1),(-.42,.836),(-1,.078),(-1,-.078),(-.42,-.836)]])
    tip=m.point(0,1560,0)
    for face in range(2):
        for s,(start,wide,narrow) in enumerate([(6,88,59),(175,60,30),(287,44,0)]):
            def address(r):
                out=[]
                for i in range(6):
                    pt=blade[r][(face*5+i)%10]
                    h=m.v[pt][1]
                    u=(m.v[pt][2]/(45*(1560-h)/1480 if r else 45)+1)*.5
                    if face:u=1-u
                    y=495-489*((h-80)/1480*3-s)
                    width=wide if (s==r-1 or r==0) else narrow
                    x=start+width*u
                    if face:x=start+wide+narrow+11-width*u; y=512-y
                    out.append((pt,x,y,face,0))
                return out
            if s==0:m.span('blade',address(0),address(1))
            if s==2:
                top=(tip,start+(wide+11 if face else 0),506 if face else 6,face,0)
                row=address(s+1)
                for p,q in zip(row,row[1:]):m.poly('blade',p,q,top)
            else:m.span('blade',address(s+1),address(s+2))
    return m.finish(520,1)

def axe():
    m=Pattern('glassaxe','axe')
    # 0-3 open onto the blade, 4-7 onto the peen. Rounded butt and
    # cloth welts grow from the same rings as the painted oval haft.
    def section(h,x,z,k=.414214):
        return [m.point(x*a,h,z*b) for a,b in [(1,k),(k,1),(-k,1),(-1,k),(-1,-k),(-k,-1),(k,-1),(1,-k)]]
    rings=[(-356,14,15),(-345,24,25),(-332,24,25),(-319,16,17.8),
           (-309,18,20.6),(-192,18.3,20.3),(-182,16,18),(-115,16,18),(-105,18,20.3),
           (94,18,20.3),(104,16,18),(601,16,18),(646,17,19),
           (664,24,26),(678,24,26),(762,24,26),(776,24,26),
           (786,16,18),(834,16,18),(840,12,13.5)]
    haft=[section(*p) for p in rings]
    def body(row,s,k):
        h= rings[row][0]
        if s==0:x,y,w=6,476-(h+356)*470/460,104
        if s==1:x,y,w=122,506-(h-104)*500/560,104
        if s==2:x,y,w=406,506-(h-664)*128/176,99
        return (haft[row][k%8],x+k*w/8,y,k/8,0)
    for r in range(len(rings)-1):
        s=0 if r<10 else (1 if r<13 else 2)
        for k in range(8):
            if r==14 and k not in (3,7): continue
            m.poly('haft',body(r,s,k),body(r,s,k+1),body(r+1,s,k+1),body(r+1,s,k))
    for r,h,X,Y in [(0,-360,23,496),(-1,840,72,496)]:
        pole=m.point(0,h,0)
        def cap(i):
            p=haft[r][i%8];x,y,z=m.v[p]
            return (p,X+x*.65,Y+z*.65,0,0)
        for i in range(8):m.poly('end',cap(i),cap(i+1),(pole,X,Y,0,0))

    # Both branches are lofted from matching holes in the forged collar.
    # Rows run up and over the spine, down and under the heel.
    def port(k):
        return haft[15][k:k+4]+haft[14][k:k+4][::-1]
    def bevel(zb,b,zt,t,x,k=.45,rounding=0):
        return [m.point(a*x, y, z) for a,y,z in [(1,t-rounding,zt),(k,t,zt),(-k,t,zt),(-1,t-rounding,zt),
                                                    (-1,b+rounding,zb),(-k,b,zb),(k,b,zb),(1,b+rounding,zb)]]
    wing=[port(0),bevel(37,690,37,754,16,.57,4),bevel(64,678,74,760,11,.5,5),
          bevel(89,655,110,778,9.3,.48,4)]
    def outline(v):
        # The belly of the blade is highest a little above its middle.
        return 170- (18*((v-.58)/.42)**2 if v>.58 else 39*((v-.58)/.58)**2)
    # The stone-ground edge runs around the same arc as the silhouette.
    rim=[]
    for side in [1,-1]:
        rim.append([m.point(6.1*side,631+167*i/5,outline(i/5)-22) for i in range(6)])
    edge=[m.point(0,612+200*i/12,outline(i/12)) for i in range(13)]
    def winguv(p,fa):
        x,y,z=m.v[p]
        # Unfold the spine and root into the adjacent empty corners.
        u=z
        v=y
        if p in wing[0]:v=y+(1 if y>720 else -1)*max(0,24-abs(x))*.72
        if p in wing[1] or p in wing[2] or p in wing[3]:
            if p in wing[1]:off=max(0,16-abs(x))
            else:off=max(0,10-abs(x))
            v=y+off*(1 if y>720 else -1)
        return (p,238+(u-9)*.965,6+fa*233+(823-v)*1.02,fa,0)
    def row(loop,fa):
        return [winguv(loop[i],fa) for i in ([6,7,0,1] if not fa else [5,4,3,2])]
    for fa in [0,1]:
        for a,b in zip(wing,wing[1:]):m.span('wing',row(a,fa),row(b,fa))
        a,b,c,d=row(wing[-1],fa)
        r=[winguv(i,fa) for i in rim[fa]]
        m.poly('wing',a,b,r[0])
        m.poly('wing',b,r[0],r[1])
        m.poly('wing',b,r[1],r[2])
        m.poly('wing',b,r[2],r[3],c)
        m.poly('wing',c,r[3],r[4])
        m.poly('wing',c,r[4],r[5])
        m.poly('wing',c,r[5],d)
        e=[winguv(i,fa) for i in edge]
        for i in range(5):
            for j in range(round(i*2.4),round((i+1)*2.4)):
                m.poly('wing',r[i] if j<round(2.4*(i+.5)) else r[i+1],e[j],e[j+1])
            m.poly('wing',r[i],r[i+1],e[round(2.4*(i+.5))])
    # inner junctions of the edge wedge
    for k,j in [(0,6),(-1,1)]:
        ps=[wing[-1][j],wing[-1][j-1 if k==0 else j+1],rim[1][k],rim[0][k]]
        u,v=(252,192) if k==0 else (288,192)
        def grind(i):
            x,y,z=m.v[i]
            return (i,u+x*1.38,v+(z-m.v[ps[0]][2]-20)*.76,0,0)
        m.poly('grind',*[grind(i) for i in ps])
        m.poly('grind',grind(ps[2]),grind(ps[3]),grind(edge[k]))
    for i in (1,5):
        def top(j,k):
            idx=wing[j][k]
            return (idx,241+j*21, (6 if i==1 else 31)+(k-i)*13,0,i)
        for j in range(3):m.span('spine',[top(j,i),top(j,i+1)],[top(j+1,i),top(j+1,i+1)])
    bill=[port(4)]
    for zb,b,zt,t,x in [(36,692,39,755,16),(74,707,78,754,13),(104,704,110,750,12),
                        (124,690,136,740,11),(136,673,152,720,10),(143,651,160,684,9),
                        (147,633,159,637,7.5)]:
        l=bevel(-zb,b,-zt,t,x,.55,min(4,(t-b)*.14))
        for j in range(8):
            p=l[j];a,y,z=m.v[p]
            m.v[p]=(-a,y,z)
        bill.append(l)
    # Full wraps include the undersides of the hook, divided at the centre line.
    for side in range(2):
        def path(j):
            idx=([5,6,7,0,1],[1,2,3,4,5])[side]
            dist=[0,30,60,87,110,132,153,174][j]
            return [(bill[j][k],406+s,6+side*186+dist,side,s/100)
                    for k,s in zip(idx,[0,17,29,87,100])]
        for j in range(len(bill)-1):m.span('bill',path(j),path(j+1))
    def butt(i):
        return (bill[-1][i],100+7*cos((i+.5)*pi/4),496+8*sin((i+.5)*pi/4),0,0)
    for i in range(3):m.poly('peentip',butt(i),butt(i+1),butt(6-i),butt(7-i))
    return m.finish(540,0)
if __name__=='__main__':needle();axe()
