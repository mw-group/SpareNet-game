"""Patterns in millimetres. x spans the cutting plane, y runs along the haft,
z is the relief on the two faces. Each part shares the boundary of its neighbour.
The unrolled strips store their own surface coordinates for the ink wash."""
from math import sin,cos,pi,sqrt,hypot,asin,acos
import numpy as np
from collections import defaultdict

def cycle(a):return a+[a[0]]

class Form:
    def __init__(self,key,name,budget):
        self.key,self.name,self.budget=key,name,budget
        self.v=[];self.f=[];self.uv=[];self.tags=[];self.pack={}
    def pt(self,x,y,z):
        self.v.append((x,y,z))
        return len(self.v)-1
    def face(self,ids,tag,co=None):
        if co is None:co=[self.v[i][:2] for i in ids]
        for i in range(1,len(ids)-1):
            ix=[0,i,i+1]
            self.f.append([ids[j] for j in ix])
            self.uv.append([co[j] for j in ix])
            self.tags.append(tag)
    def zip(self,a,b,tag,coord=None,fa=None,fb=None):
        # Join two differently sampled open boundaries.
        i=j=0
        if fa is None:fa=np.linspace(0,1,len(a))
        if fb is None:fb=np.linspace(0,1,len(b))
        while i+1<len(a) or j+1<len(b):
            A=fa[i+1] if i+1<len(a) else 100
            B=fb[j+1] if j+1<len(b) else 100
            if A<B or (A==B and i>=j):
                tri=[a[i],a[i+1],b[j]];i+=1
            else:
                tri=[a[i],b[j+1],b[j]];j+=1
            if len(set(tri))==3:
                self.face(tri,tag,None if coord is None else [coord(q) for q in tri])
    def strip(self,a,b,tag,y0=0,y1=1,skip=(),arc=None):
        assert len(a)==len(b)
        u=arc if arc is not None else np.linspace(0,1,len(a))
        for i in range(len(a)-1):
            if i not in skip:self.face([a[i],a[i+1],b[i+1],b[i]],tag,[(u[i],y0),(u[i+1],y0),(u[i+1],y1),(u[i],y1)])
    def ring(self,n,y,w,d,dx=0,offset=0):
        return [self.pt(dx+w*cos((i+offset)*2*pi/n),y,d*sin((i+offset)*2*pi/n)) for i in range(n)]
    def rod(self,rows,n=10,tag='grip',skip={},off=0,cap='foot'):
        rings=[]
        for i,p in enumerate(rows):
            a=self.ring(n,*p,offset=off)
            if i==0:
                self.face(a,cap,[self.xz(v) for v in a])
            else:self.strip(cycle(rings[-1]),cycle(a),tag,rows[i-1][0],p[0],skip.get(i,()))
            rings.append(a)
        return rings
    def xz(self,i):
        x,y,z=self.v[i]
        return x,z
    def seal(self):
        # Orient by edge incidence before handing the manifold over to Blender.
        v=np.array(self.v)
        edges=defaultdict(list)
        for i,(a,b,c) in enumerate(self.f):
            for p,q in ((a,b),(b,c),(c,a)):
                edges[min(p,q),max(p,q)].append((i,p>q))
        adj=defaultdict(list)
        for e,pair in edges.items():
            if len(pair)!=2:raise ValueError((self.key,'unjoined',v[list(e)],pair))
            (i,a),(j,b)=pair
            adj[i].append((j,a==b));adj[j].append((i,a==b))
        seen={0:False};queue=[0]
        for i in queue:
            for j,k in adj[i]:
                flip=k^seen[i]
                if j in seen: assert seen[j]==flip
                else:seen[j]=flip;queue.append(j)
        assert len(seen)==len(self.f)
        f=np.array(self.f);tex=np.array(self.uv,dtype=float)
        neg=np.array([seen[i] for i in range(len(f))])
        f[neg]=f[neg,::-1];tex[neg]=tex[neg,::-1]
        a,b,c=v[f].transpose(1,0,2)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        assert area.min()>0.01,(self.key,np.argmin(area),v[f[area.argmin()]])
        if (np.cross(a,b)*c).sum()<0:
            f=f[:,::-1];tex=tex[:,::-1]
        self.f=f.copy();self.coord=tex.copy();self.v=v
        self.uv=tex.copy()
        assert set(self.tags)==set(self.pack),set(self.tags)^set(self.pack)
        self.tags=np.array(self.tags)
        for t,(x0,y0,x1,y1) in self.pack.items():
            ix=self.tags==t
            s=tex[ix]
            if x1<x0:
                x0,x1=x1,x0
                s=s[:,:,::-1]
            lo=s.min((0,1));hi=s.max((0,1))
            self.uv[ix]=[x0,y0]+(s-lo)/(hi-lo)*[x1-x0,y1-y0]
        a,b,c=self.uv.transpose(1,0,2)
        det=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
        area=det(b-a,c-a)
        print(self.key,len(v),'verts',len(f),'tris;',round(abs(area).sum()/5242.88,1),'% UV fill')
        for t in self.pack:
            idx=self.tags==t
            if abs(area[idx]).min()<1e-6 or area[idx].min()*area[idx].max()<0:
                bad=np.where(idx&(np.sign(np.median(area[idx]))*area<=1.e-6))[0]
                print('UV irregularity',t,bad[:10],self.coord[bad[:1]])
        assert len(f)<=self.budget
        return self

def greatrule():
    m=Form('greatrule','great',620)
    rings=m.rod([(-360,12,10),(-354,24,17),(-340,31,20),(-323,31.5,20),
                 (-309,25,18),(-302,18,16),(-286,17.7,18.3),(-121,15.6,16.2),
                 (55,17.7,18.3),(68,20,19),(76,20,19)])
    # Drooping quillons share the upper and lower ledges of the guard.
    def bar(side):
        if side:
            half=[(120,66,0),(114,81,10),(103,97,14),(70,105,17),(24,105,20)]
        else:
            half=[(118,48,0),(108,56,10),(94,70,14),(69,76,17),(24,76,20)]
        half=half+[(-x,y,d) for x,y,d in half[-1::-1]]
        a=[m.pt(x,y,d) for x,y,d in half]
        return a+[m.pt(x,y,-d) for x,y,d in half[-2:0:-1]]
    low,high=bar(0),bar(1)
    for i,s in [(0,'F'),(1,'B')]:
        m.zip(cycle(low)[9*i:9*i+10],cycle(high)[9*i:9*i+10],'guard'+s)
    def ledge(inner,outer,t):
        # pair each boundary in order around the same centre
        for h in [0,1]:
            n=len(inner)//2
            a=cycle(inner)[h*n:h*n+n+1];b=cycle(outer)[h*9:h*9+10]
            m.zip(a,b,t,m.xz,fa=[0,.21,.42,.58,.79,1] if n==5 else [0,.2,.4,.48,.52,.6,.8,1],fb=[0,.1,.18,.32,.47,.53,.68,.82,.9,1])
    ledge(rings[-1],low,'under')
    # Fuller and flats are continuous down both faces. Only the long graduation
    # marks on the surveyor's face interrupt the plane of the right flat.
    def width(y):return 65-.008*(y-100)
    def row(y,w,depth=1):
        line=[(-w,0),(-w+13,7),(-9,8),(-5,6),(5,6),(9,8),(w-13,7),(w,0)]
        a=[m.pt(x,y,z*depth) for x,z in line]
        return a,[a[0]]+[m.pt(x,y,-z*depth) for x,z in line[1:-1]]+[a[-1]]
    rows=[row(y,width(y)) for y in [105,765,1350]]
    ledge(rows[0][0][::-1]+rows[0][1][1:-1],high,'over')
    for i in range(2):
        a,ab=rows[i];b,bb=rows[i+1]
        tag='ruleF'+str(i)
        m.zip(ab[:-1],bb[:-1],'ruleB'+str(i))
        m.zip(a[:5],b[:5],tag)
        left=[a[5]];right=[a[6]];edge=[a[7]]
        for height in (range(200,701,100) if not i else range(800,1301,100)):
            for dy in (-4,0,4):
                y=height+dy
                left.append(m.pt(9,y,8 if dy else 6.55))
                right.append(m.pt(width(y)-13,y,7 if dy else 5.75))
            edge.append(m.pt(width(height),height,0))
        left.append(b[5]);right.append(b[6]);edge.append(b[7])
        m.zip([a[4],b[4]],left,tag,fa=[0,.5])
        m.zip(left,right,tag)
        m.zip([ab[-2],bb[-2]],edge,'ruleB'+str(i),fa=[0,.5])
        m.zip(right,edge,tag,fa=[m.v[p][1]/1500 for p in right],fb=[m.v[p][1]/1500 for p in edge])
    # Short diagonal shear, with one arris carried all the way to the point.
    tip=m.pt(46,1500,0)
    cut=[rows[-1][0][0]]+[m.pt(x,1350+(x+55)*150/101,0) for x in [-27,4,27]]+[tip]
    for side,row0,s in [(1,rows[-1][0],'F'),(-1,rows[-1][1],'B')]:
        q=[m.pt(x,y,z*side) for x,y,z in [(-27,1369,6),(-8,1397,6),(10,1423,5),(34,1458,4)]]
        m.zip(row0,q,'rule'+s+'1',fa=[0,.08,.19,.23,.29,.32,.77,1],fb=[0,.25,.48,.9])
        m.zip([row0[0]]+q+[row0[-1]],cut,'rule'+s+'1',fa=[0,.22,.43,.64,.88,1],fb=[0,.3,.55,.8,.95])
    for i,t in enumerate(['ruleF0','ruleF1','ruleB0','ruleB1']):
        m.pack[t]=(6+i*95,6,91+i*95,506)
    m.pack.update(grip=(386,6,506,286),foot=(390,296,422,324),
                  guardF=(386,388,506,434),guardB=(386,335,506,377))
    m.pack['over']=(386,445,506,470);m.pack['under']=(386,481,506,506)
    return m

def build():
    return [fn().seal() for fn in (greatrule,minutehand,hookaxe,ropeknife)]

def minutehand():
    m=Form('minutehand','great',520)
    # The circle is clipped at the two necks. Its centre is on the seat of
    # the arbor, its two lips extend past that seat.
    r=75;cy=110
    top=cy+67*sqrt(1-(30/r)**2);bot=cy-57*sqrt(1-(17/r)**2)
    arc=[(r*sin(t),cy+(67 if cos(t)>0 else 57)*cos(t)) for t in np.linspace(asin(30/r),pi-asin(17/r),11)]
    contour=arc+[(6,bot),(-6,bot)]+[(-x,y) for x,y in arc[::-1]]+[(-21,top),(21,top)]
    rims=[];holes=[]
    for s,side in [(1,'F'),(-1,'B')]:
        a=[m.pt(x,y,s*(11.5 if y<bot+.1 else 10)) for x,y in contour]
        b=[m.pt(20*sin(t),100+20*cos(t),s*10) for t in np.arange(16)*pi/8]
        m.zip(cycle(a),cycle(b[1:]+b[:1]),'boss'+side)
        rims.append(a);holes.append(b)
    m.strip(cycle(holes[0]),cycle(holes[1]),'eye')
    for i,t in [(0,'right'),(13,'left')]:m.strip(rims[0][i:i+11],rims[1][i:i+11],t)
    # Flat iron with ground edges and a slow ogee to the swollen leaf
    leaf=[(192,30),(318,29.6),(457,31.2),(552,36),(648,45),(728,54.5),
          (806,63),(878,68),(950,70),(1013,68.5),(1086,63.6),(1164,55),
          (1247,42.1),(1327,25.7),(1392,8.5)]
    prev=[a[-3:]+[a[0]] for a in rims]
    for i,(y,w) in enumerate(leaf):
        L=m.pt(-w,y,0);R=m.pt(w,y,0)
        for j,s in enumerate(['F','B']):
            u=w-min(8.5,w*.38)
            d=(7 if w>10 else 4)*[1,-1][j]
            row=[L,m.pt(-u,y,d),m.pt(u,y,d),R]
            m.zip(prev[j],row,'leaf'+s+str(int(y>806)))
            prev[j]=row
        if not i:
            for q,t,n in [(L,'lr',-3),(R,'rr',0)]:
                m.face([rims[0][n],q,rims[1][n]],t,[(1,0),(.5,1),(0,0)])
    tip=m.pt(0,1420,0)
    for j,s in enumerate(['F','B']):m.zip(prev[j],[tip],'leaf'+s+'1')
    # Counterweight, rag pulled out of one winding
    rings=m.rod([(-340,14,14),(-334,18,18),(-317,18,18),(-299,18.3,18.3),
                 (-96,17.8,17.8),(-72,18.4,18.4),
                 (0,18.4,18.4),(38,19,19)],8,skip={5:(7,)},off=.5)
    bottom=rims[0][10:14]+rims[1][10:14][::-1]
    m.strip(cycle(rings[-1]),cycle(bottom),'neck')
    a,b=rings[4:6]
    last=[a[7],a[0],b[0],b[7]]
    h=0
    for x,y,dx,dy,z,tw in [(29,-174,8,9,2,-2),(41,-198,11,2,8,-3),
                             (41,-227,10,-3,7,2),(50,-247,9,6,0,5),(62,-260,7,9,-2,2)]:
        row=[m.pt(x+dx*i+(5 if k==3 and y==-260 else 0),y+76+dy*i+(8 if k==2 and y==-260 else 0),z+6*j+tw*i)
            for k,(i,j) in enumerate([(-1,-1),(-1,1),(1,1),(1,-1)])]
        m.strip(cycle(last),cycle(row),'rag',h,h+1)
        h+=1;last=row
    m.face(last,'ragend',[(0,0),(0,1),(1,1),(1,0)])
    for i,t in enumerate(['leafF0','leafB0','leafF1','leafB1']):
        u=[6,95,184,280][i]
        m.pack[t]=(u,6,u+(79 if i<2 else 86),506 if i<2 else 419)
    # Keep texel density on the lower stem despite the very narrow waist.
    for i,tag in enumerate(m.tags):
        if tag.startswith('leaf') and tag.endswith('0'):
            m.uv[i]=[(x/np.interp(y,[top]+[p[0] for p in leaf],[30]+[p[1] for p in leaf]),y) for x,y in m.uv[i]]
    m.pack.update(grip=(376,6,506,245),bossF=(376,255,506,375),bossB=(376,385,506,506),
        eye=(184,429,256,442),right=(184,452,256,465),left=(184,475,256,488),
        foot=(266,429,294,457),neck=(266,467,294,480),rag=(366,429,304,506),
        lr=(184,498,196,506),rr=(206,498,218,506),ragend=(266,490,282,506))
    return m

def hookaxe():
    m=Form('hookaxe','axe',560)
    # Eight-sided elliptical ash. The last octagons turn into the socket.
    rows=[(-160,17,15,11),(-155,25,22,11),(-137,24,21,9),
          (-121,20,18,8),(0,18.4,17.4,0),
          (93,18,16,-3.5),(181,18,16,-12),(256,19.5,17,-15),
          (331,20,18,-11),(410,21.5,19.5,-2),(435,25,23,0),
          (450,26,25,0),(522,26,25,0),(565,26,25,0),(580,23,22,0),(600,19,18,0)]
    rs=m.rod(rows,8,off=.5,skip={12:(7,),13:(7,3)})
    m.face(rs[-1],'endgrain',[m.xz(i) for i in rs[-1]])
    # Flared bearded cheek. The heel of the cutting arc is drawn down
    # below the socket, with a generous hollow behind it.
    edge=[]
    for i in range(15):
        a=-1.149+2.298*i/14
        edge.append(m.pt(22+148*cos(a),495+135*sin(a)/sin(1.149),0))
    bevel=[]
    for i in range(11):
        a=-1.003+2.006*i/10
        bevel.append((23+110*cos(a),495+100*sin(a)/sin(1.003)))
    for side,j,sign in [('F',0,1),('B',7,-1)]:
        a=[r[j] for r in rs[11:14]]
        cols=[a]
        for x,y0,y1,d in [(48,448,566,12),(68,437,572,10),(79,418,589,9)]:
            b=[m.pt(x-1,y0,sign*d),m.pt(x,506,sign*(d+3)),m.pt(x-1,y1,sign*d)]
            m.zip(a,b,'cheek'+side)
            a=b;cols.append(a)
        b=[m.pt(x,y,sign*(7.5+2*sin(i*pi/10))) for i,(x,y) in enumerate(bevel)]
        m.zip(a,b,'cheek'+side,fa=[0,.48,1])
        m.zip(b,edge,'cheek'+side)
        if side=='F':
            bottom=[c[0] for c in cols]+[b[0]];top=[c[-1] for c in cols]+[b[-1]]
        else:
            for line,line2,t,k in [(bottom,[c[0] for c in cols]+[b[0]],'heel',0),(top,[c[-1] for c in cols]+[b[-1]],'poll',-1)]:
                m.strip(line,line2,t)
                m.face([line[-1],edge[k],line2[-1]],t,[(1,0),(1.42,.5),(1,1)])
    # Hook grows directly out of the rear opening of the socket. Successive
    # hoops turn perpendicular to the drawing tangent, narrowing to a point.
    prev=[rs[12][3],rs[13][3],rs[13][4],rs[12][4]]
    path=[(-24,543,20),(-40,555,16),(-58,565,14),(-76,568,13),
          (-94,564,12),(-108,553,12),(-116,538,12),(-118,521,12),
          (-115,505,12),(-107,491,11),(-95,481,10),(-82,474,8.4),(-70,467,6.5),(-59,454,0)]
    for i in range(1,len(path)-1):
        x,y,r=path[i]
        dx=path[i+1][0]-path[i-1][0];dy=path[i+1][1]-path[i-1][1];L=hypot(dx,dy)
        b=[]
        for j in range(8):
            a=2*pi*(j-1)/8
            b.append(m.pt(x+dy*r*sin(a)/L,y-dx*r*sin(a)/L,cos(a)*min(13,r)))
        if i==1:
            # open up seam at the inside of the bow
            for k in range(4):
                lo,hi=prev[k],prev[(k+1)%4]
                r0,r1,r2=b[2*k],b[2*k+1],b[(2*k+2)%8]
                u=k/4
                for ids,uv in [([lo,r0,r1],[(u,0),(u,1),(u+.125,1)]),
                               ([lo,r1,hi],[(u,0),(u+.125,1),(u+.25,0)]),
                               ([hi,r1,r2],[(u+.25,0),(u+.125,1),(u+.25,1)])]:
                    m.face(ids,'bow',uv)
        else:m.strip(cycle(prev),cycle(b),'bow',i-1,i)
        prev=b
    tip=m.pt(*path[-1])
    for j in range(8):m.face([prev[j],prev[(j+1)%8],tip],'bow',[(j/8,i),((j+1)/8,i),((j+.5)/8,i+1)])
    m.pack.update(cheekF=(6,6,200,251),cheekB=(6,261,200,506),
        grip=(210,6,340,506),bow=(350,6,506,343),heel=(350,353,506,395),
        poll=(350,405,506,447),endgrain=(350,457,393,506),foot=(403,457,458,506))
    return m

def ropeknife():
    m=Form('ropeknife','knife',360)
    # Knuckle bow is returned to the grip at both ends. The finger clearance
    # on the inside of the heel is deliberately round.
    rs=m.rod([(-70,18,16),(-50,18,17),(-28,16.5,15),
             (15,16.5,15),(45,18,17),(60,19,17)],8,skip={1:(7,),5:(7,)},off=.5)
    prev=[rs[0][7],rs[0][0],rs[1][0],rs[1][7]]
    path=[(17,-57),(34,-58.5),(51,-53),(64,-42),(72,-25),(75,-3),
          (72,17),(65,35),(52,47),(36,52.5),(17,52)]
    for i,(x,y) in enumerate(path[1:-1],1):
        dx=path[i+1][0]-path[i-1][0];dy=path[i+1][1]-path[i-1][1];L=hypot(dx,dy)
        row=[]
        for w,z in [(-.55,-1),(-1,0),(-.55,1),(.55,1),(1,0),(.55,-1)]:
            r=7.6 if i in (1,9) else 6.5
            row.append(m.pt(x-dy*r*w/L,y+dx*r*w/L,z*6.5))
        if i==1:
            def join(a,b,y0,y1):
                for k in range(4):
                    p,q=[0,2,3,5,6][k:k+2]
                    lo=a[k];hi=a[(k+1)%4]
                    for j in range(p,q):
                        m.face([lo,b[j],b[(j+1)%6]],'loop',[(k/4,y0),(j/6,y1),((j+1)/6,y1)])
                    m.face([lo,hi,b[q%6]],'loop',[(k/4,y0),((k+1)/4,y0),(q/6,y1)])
            join(prev,row,0,1)
        else:m.strip(cycle(prev),cycle(row),'loop',i-1,i)
        prev=row
    join([rs[5][7],rs[5][0],rs[4][0],rs[4][7]],row,10,9)
    # The shear's old hinge. Faced annulus and a genuine through bore.
    outlines=[];holes=[];root=[]
    for side,sign in [('F',1),('B',-1)]:
        a=[m.pt(x,y,sign*d) for x,y,d in
          [(-21,71,9),(-23,99,8),(-23,126,7.5),(16,126,7),(32,126,6),
           (32,99,7),(32,78,8),(24,71,9)]]
        b=[m.pt(4-8*cos(j*pi/6),98+8*sin(j*pi/6),sign*8) for j in range(12)]
        m.zip(cycle(a[1:]+a[:1]),cycle(b),'pin'+side,fa=[0,.115,.31,.38,.5,.605,.68,.88,1])
        outlines.append(a);holes.append(b)
        root.append(a[2:5])
    m.strip(cycle(holes[0]),cycle(holes[1]),'pinwall')
    m.strip(outlines[0][:3],outlines[1][:3],'hingeL')
    m.strip(outlines[0][4:],outlines[1][4:],'hingeR')
    a=outlines[0];b=outlines[1]
    lower=[a[7],a[0],b[0],b[7]]
    for i in range(4):
        p=i*2;u=i*.25
        m.face([rs[-1][p],rs[-1][p+1],lower[i]],'throat',[(u,0),(u+.125,0),(u,1)])
        m.face([rs[-1][p+1],rs[-1][(p+2)%8],lower[(i+1)%4],lower[i]],'throat',
               [(u+.125,0),(u+.25,0),(u+.25,1),(u,1)])
    prev=root
    for i,(y,x) in enumerate([(143,-23.2),(274,-23.6),(328,-21.5),
                               (376,-16.5),(414,-9.5),(447,0),(475,14)]):
        edge=m.pt(32,y,0)
        rows=[]
        for j,sign in enumerate([1,-1]):
            row=[m.pt(x,y,7.5*sign),m.pt(max(16,x+(32-x)*.34),y,6.5*sign),edge]
            m.zip(prev[j],row,'shear'+'FB'[j])
            rows.append(row)
        m.strip([a[0] for a in (prev[0],rows[0])],[a[0] for a in (prev[1],rows[1])],'spine',arc=[m.v[prev[0][0]][1],y])
        if not i:m.face([root[0][-1],root[1][-1],edge],'start',[(0,0),(1,0),(.5,1)])
        prev=rows
    tip=m.pt(32,500,0)
    for j in range(2):m.zip(prev[j],[tip],'shear'+'FB'[j])
    m.face([prev[0][0],prev[1][0],tip],'spine',[(475,0),(475,1),(500,.5)])
    m.pack.update(shearF=(6,6,100,506),shearB=(110,6,204,506),
                  spine=(251,6,214,506),grip=(261,6,394,169),pinF=(261,179,394,309),
                  pinB=(261,319,394,449),loop=(404,6,506,309),
                  foot=(405,319,452,365),hingeR=(405,375,506,401),hingeL=(405,411,506,437),
                  pinwall=(261,459,370,496),start=(464,319,506,365),throat=(380,459,506,496))
    return m
