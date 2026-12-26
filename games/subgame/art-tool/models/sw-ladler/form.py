"""Control cage of the Ladler. Coordinates here are left, forward, up in metres.
Every junction is a shared ring, including the two bifurcations and bowl socket.
The same ring parameters are used for the brushwork and the unwrap.
"""
import numpy as np
from math import sin,cos,pi,sqrt
from collections import defaultdict,Counter
X,Y,Z=np.eye(3)
I=np.eye(3)
def v(*x):return np.array(x,float)
def unit(a):return a/np.linalg.norm(a)
def sat(x):return min(1,max(x,0))
def mix(a,b,f):return a+(b-a)*f
def wt(**kw):
    w=sorted([(a,x) for a,x in kw.items() if x>.00001],key=lambda pair:-pair[1])[:4]
    return {a:x/sum(z for b,z in w) for a,x in w}
def blend(a,b,f):return wt(**{a:1-f,b:f})
def side(s):return 'L' if s>0 else 'R'
sides={'L':1,'R':-1}
Hip=v(0,-.088,.954)
Spine=v(0,-.060,1.129)
Chest=v(0,.132,1.402)
Neck=v(.008,.334,1.538)
Head=v(.017,.493,1.455)
def joint(k,n):
    s=sides[k]
    return {'leg':v(s*.151,-.088,.954),'shin':v(s*.225,.145,.541),'foot':v(s*.233,0,.12),
            'shoulder':v(s*.072,.208,1.502),'arm':v(s*.275,.265,1.49+.016*s),'elbow':v(s*.304,.534,1.172+.012*s)}[n]
H=v(0,.821,.956)
D=unit(v(0,1,-.387))
UP=unit(v(0,.387,1))
L=1.65-np.linalg.norm(H-(joint('R','elbow')+joint('L','elbow'))/2)
B=H+L*D+v(0,.218,.054)
J=H+.050*D
Liquid=B-.018*Z

class Skin:
    def __init__(self):
        self.P=[];self.W=[];self.T=[];self.U=[];self.labels=[];self.loops={}
    def add(self,p,w):
        i=len(self.P);self.P.append(p);self.W.append(w if isinstance(w,dict) else {w:1});return i
    def tri(self,patch,a,b,c,uv):
        self.T.append([a,b,c]);self.U.append(uv);self.labels.append(patch)
    def band(self,key,b,t,i,skip=(),seam=0):
        # Walk two periodic contours, dropping edges where the girth decreases.
        for p in [b,t]:
            self.loops.setdefault(key,{})[i+(p is t)]=p
        def shift(p):
            r=round(len(p)*seam)
            return p[r:]+p[:r]+[p[r%len(p)]]
        a,c=shift(b),shift(t)
        n,m=len(b),len(t)
        j=k=0
        while j<n or k<m:
            left=(j+1)*m;right=(k+1)*n
            uv=[[j/n,i],[k/m,i+1]]
            if j not in skip:
                if left==right:
                    x,y,r,s=a[j],a[j+1],c[k],c[k+1]
                    u0,u1=uv;u2=[(j+1)/n,i];u3=[(k+1)/m,i+1]
                    if np.linalg.norm(self.P[x]-self.P[s])<np.linalg.norm(self.P[y]-self.P[r]):
                        self.tri(key,x,y,s,[u0,u2,u3]);self.tri(key,x,s,r,[u0,u3,u1])
                    else:
                        self.tri(key,x,y,r,[u0,u2,u1]);self.tri(key,y,s,r,[u2,u3,u1])
                elif left<right:self.tri(key,a[j],a[j+1],c[k],[uv[0],[(j+1)/n,i],uv[1]])
                else:self.tri(key,a[j],c[k+1],c[k],[uv[0],[(k+1)/m,i+1],uv[1]])
            j+=int(left<=right);k+=int(left>=right)
    def cap(self,key,loop,pt,w):
        n=len(loop)
        def uv(j):return [.5+.5*sin(2*pi*j/n),.5+.5*cos(2*pi*j/n)]
        if key.startswith('sole'):
            i,j=0,n-1
            while j-i>1:
                k=i+1 if (j-i)%2 else j-1
                self.tri(key,loop[i],loop[k],loop[j],[uv(i),uv(k),uv(j)])
                if k==i+1:i=k
                else:j=k
            return
        mid=self.add(pt,w)
        for j in range(n):self.tri(key,mid,loop[j-1],loop[j],[[.5,.5],uv(j-1),uv(j)])
    def finish(self):
        use=sorted(set(np.ravel(self.T)))
        self.P=np.array(self.P)[use];self.W=[self.W[i] for i in use]
        lookup={p:i for i,p in enumerate(use)}
        self.loops={k:{i:[lookup[j] for j in ids if j in lookup] for i,ids in d.items()} for k,d in self.loops.items()}
        self.T=np.array([[lookup[i] for i in t] for t in self.T])
        self.U=np.array(self.U); self.labels=np.array(self.labels)
        edges=defaultdict(list)
        for i,(a,b,c) in enumerate(self.T):
            for x,y in [(a,b),(b,c),(c,a)]:edges[min(x,y),max(x,y)].append((i,x<y))
        adj=defaultdict(list)
        for e,l in edges.items():
            if len(l)==1 and self.labels[0]=='milk':continue
            assert len(l)==2,(e,l,self.P[list(e)])
            (a,f),(b,g)=l
            adj[a].append((b,f==g));adj[b].append((a,f==g))
        flip={0:False};order=[0]
        for f in order:
            for i,s in adj[f]:
                q=flip[f]^s
                if i not in flip:flip[i]=q;order.append(i)
                else:assert flip[i]==q
        inv=np.array([flip[i] for i in range(len(self.T))])
        def orient(idx):
            self.T[idx]=self.T[idx,::-1];self.U[idx]=self.U[idx,::-1]
        orient(inv)
        a,b,c=self.P[self.T].transpose(1,0,2)
        n=np.cross(b-a,c-a)
        if (n[:,2].sum() if self.labels[0]=='milk' else (n*a).sum())<0:orient(slice(None));n=-n
        self.N=np.zeros_like(self.P)
        for i in range(3):np.add.at(self.N,self.T[:,i],n/np.linalg.norm(n,axis=1,keepdims=True)**.63)
        self.N/=np.linalg.norm(self.N,axis=1,keepdims=True)
        return self

def body():
    m=Skin()
    # Front and back poles of bent sections. The upper pole sweeps up and
    # over and becomes the crown. The lower pole turns under into the cowl.
    sections=[
    #  half width    front y,z   back y,z     shift
    (417,313,480,-382,327,-7),
    (431,320,521,-396,377,-9),
    (405,313,620,-368,490,-4),
    (357,283,758,-323,650,6),
    (318,204,908,-304,828,4),
    (263,130,1030,-297,996,2),
    (258,141,1088,-311,1102,0),
    (292,194,1128,-315,1237,-10),
    (304,267,1164,-286,1394,-12),
    (318,323,1189,-218,1532,-8),
    (332,380,1210,-103,1660,4),
    (311,426,1228,46,1754,10),
    (264,452,1231,186,1800,18),
    (216,471,1205,311,1779,25),
    (191,477,1158,430,1734,23),
    ]
    trunk=[]
    for i,(r,fy,fz,by,bz,dx) in enumerate(sections):
        loop=[]
        for j in range(24):
            a=pi*j/12;u=sin(a);d=cos(a)
            s=1 if u>0 else -1;k=side(s)
            # Vary depth of box pleats from top to bottom. One hem is hitched up.
            f=[.2,.55,-.15,.25,-.7,.74,-.23,.6,-.74,.73,-.54,.9,-.06,-.57,.94,-.74,.5,-.76,.74,-.6,.82,-.16,.25,-.55][j]
            hem=[-24,-18,4,47,56,38,-8,46,25,0,-26,22,0,31,61,8,45,67,83,102,33,10,-25,-39][j]
            dr=f*[51,52,46,33,27,15,9,17,8,10,7,8,5,5,6][i]
            t=a+.043*sin(2*a+i*.56)+.021*sin(i*.88+a*5)
            x=(r+dr)*sin(t)+dx
            y=mix(by,fy,(cos(t)+1)/2)+dr*d
            z=mix(bz,fz,(cos(t)+1)/2)+hem*max(0,1-i*.24)
            if i<=5:
                y+=26*max(0,d)**4*sin(i*.83)
                z+=21*sin(a*2-i*.7)
            else:
                z+=13*sin(2*a+.58*i)+8*sin(a*4+i*.4)
                if i>=9:
                    x+=u*(11*s+12*sin(a*3+i))
                    z+=u*16
                if i in (7,8,9,10,11):
                    z+=max(0,-d)**2*[0,-13,7,11,8][i-7]
            if i<6:
                l=sat((5-i)*.27)
                leg=sat(abs(u)*1.52)*.76*l
                w=wt(**{'hips':1-l,'leg'+k:leg,'smockF':(l-leg)*(.5+.5*d),'smockB':(l-leg)*(.5-.5*d)})
            elif i<=8:w=blend('hips','spine',[.5,.87,1][i-6])
            else:
                q=sat((abs(u)-.43)*1.75)*[.29,.59,.76,.74,.39,.06][i-9]
                h=[0,0,0,.09,.32,.78][i-9]
                l=[.62,.30,.06,0,0,0][i-9]
                w=wt(**{'spine':l,'chest':(1-l)*(1-q-h),'shoulder'+k:q*(1-l),'neck':h*(1-l)})
            loop.append(m.add(v(x,y,z)*.001,w))
        if i:
            m.band('coat' if i<=6 else 'back',trunk[-1],loop,i-1 if i<=6 else i-7,
                   [*range(4,8),*range(16,20)] if 10<=i<=12 else [],0 if i>6 else .5)
        trunk.append(loop)
    # Hem return. Divide the inside edge to grow two trouser legs.
    inset=[]
    for j,o in enumerate(trunk[0]):
        a=j*pi/12
        p=m.P[o]*[.91,.88,1]+v(0,0,.015)
        inset.append(m.add(p,m.W[o]))
    m.band('lining',trunk[0],inset,0)
    bridge=[m.add(v(0,y,z),{'smockF':q,'smockB':1-q}) for y,z,q in [(.125,.501,.80),(-.115,.486,.14)]]
    for k,s in sides.items():
        prev=[inset[(s*j)%24] for j in range(13)]+bridge[::-1]
        # inside of the smock up toward the knee, then the fabric above the crust
        for i,(x,y,z,r,f,b) in enumerate([
        (208,52,527,115,127,176),(218,84,474,110,113,138),
        (222,85,416,99,99,110),(228,86,360,92,90,98),
        (228,77,345,118,111,121),(229,57,294,112,115,116),
        (233,24,190,123,119,130),(235,14,109,142,158,139),
        (237,23,70,177,181,164),(236,21,33,190,190,177),(236,21,0,181,181,169)
        ]):
            loop=[]
            for j in range(14):
                a=2*pi*(j-3)/14
                u=sin(a);d=cos(a)
                grain=sin(j*17.67+s*4+i*.85)+.54*cos(j*7+s)
                dr=grain*(9 if i not in (4,5) else 6)
                zz=z+(grain*9+11*sin(a*2+.6*s) if i<10 else 0)
                if i in [3,4,5]:zz+=15*u+13*d
                if i==0:
                    # continue from the skirt toward each of the two knees
                    zz-=74*max(0,-d)
                if i==1:zz-=49*max(0,-d)
                ang=a+.054*sin(4*a+i*.75)
                p=v(s*(x+(r+dr)*sin(ang)),y+((f if d>0 else b)+dr)*cos(ang),zz)*.001
                w=blend('leg'+k,'shin'+k,[.36,.64,.91,1][i]) if i<4 else blend('shin'+k,'foot'+k,[.08,.23,.68,.96,1,1,1][i-4])
                loop.append(m.add(p,w))
            m.band('leg'+k,prev,loop,i,seam=10/14)
            prev=loop
        m.cap('sole'+k,prev,v(.235*s,.021,0),'foot'+k)
    # Peaked cowl. Lip rolls in to the dark, narrowing into the single wax chin.
    prev=trunk[-1]
    for i,(r,fy,fz,by,bz,dx) in enumerate([
        (172,520,1102,552,1681,16),(146,563,1059,670,1602,10),
        (134,583,1077,738,1548,7),(116,576,1106,722,1533,7),
        (104,553,1158,622,1510,9),(68,549,1223,576,1398,12),
        (44,581,1220,609,1333,13),(34,631,1211,635,1290,13),(23,650,1210,651,1260,11)
        ]):
        loop=[];n=16 if i<=4 else 10
        for j in range(n):
            a=2*pi*j/n;u=sin(a);d=cos(a)
            t=.5+.5*d
            w=(1-.34*max(d,0)**1.25) if i<6 else (1-.21*d)
            x=dx+u*r*w+sin(3*a+i)*(6 if i<5 else 2)
            y=mix(by,fy,t)+sin(a*2+i*.65)*(13 if i<4 else 4)
            z=mix(bz,fz,t)+u*(22 if i<5 else 5)
            if i<5:
                z+=cos(a*3-.36)*11
                y-=max(d,0)**4*16
                if i in (2,3):y+=.03*(z-1300)
            loop.append(m.add(v(x,y,z)/1000,blend('neck','head',min(1,.51+.27*i))))
        m.band('hood',prev,loop,i,seam=0)
        prev=loop
    m.cap('chin',prev,v(.012,.659,1.232),'head')
    # The crotch in the iron Y is common to both forearm contours.
    crotch=[m.add(H-.092*D+a*UP+abs(a)*D*.72,'handle1') for a in [-.041,0,.041]]
    fork=[m.add(H+.004*D+.051*cos(a*pi/6)*UP+.080*sin(a*pi/6)*X,'handle1') for a in range(12)]
    for k,s in sides.items():
        def port(i,j):return trunk[i][s*j%24]
        # 14 edges between corresponding bicep and shoulder landmarks
        prev=[port(9,j) for j in [6,5,4]]+[port(i,4) for i in [10,11,12]]+[port(12,j) for j in [5,6,7,8]]+[port(i,8) for i in [11,10,9]]+[port(9,7)]
        def hoop(pts):
            return [v(x*s,y,z+16*s)*.001 for x,y,z in pts]
        # ease the armhole edge out of the curvature of the trunk
        p0=hoop([(257,157,1261),(234,220,1264),(203,276,1280),
                 (201,356,1347),(204,386,1433),(214,382,1521),
                 (259,337,1617),(282,245,1676),(282,155,1673),(278,76,1635),
                 (297,-12,1551),(309,-21,1441),(298,14,1358),(282,87,1293)])
        for j,l in enumerate(prev):m.P[l]=mix(m.P[l],p0[j],.80)
        ring1=hoop([(285,211,1240),(247,284,1264),(225,358,1350),(223,416,1455),
                    (264,407,1551),(318,340,1620),(362,227,1640),(372,123,1596),
                    (374,79,1510),(377,74,1416),(354,101,1332),(331,139,1275)])
        ring2=hoop([(265,287,1234),(232,370,1274),(227,437,1363),(265,476,1463),
                    (338,437,1537),(411,368,1550),(442,307,1519),(461,233,1472),
                    (455,181,1390),(427,162,1328),(383,185,1268),(331,230,1236)])
        for i,(x,y,z,r,b,tilt,turn) in enumerate([
         (288,278,1469,165,180,.98,-.46),
         (328,339,1424,154,163,.90,-.27),
         (367,391,1344,134,139,.79,-.09),
         (361,422,1321,153,158,.75,.03),
         (352,468,1269,142,148,.70,.18),
         (325,476,1243,121,123,.69,.2),
         (325,500,1230,137,131,.70,.32),
         (312,525,1191,124,111,.72,.48),
         (300,538,1169,83,81,.75,.60),
         (274,572,1136,74,72,.80,.77),
         (220,628,1080,73,65,.83,.89),
         (144,696,1034,55,51,.85,.98),
         (86,754,992,48,46,.89,.85)
        ]):
            loop=[];n=12 if i<9 else 10
            center=v(x*s,y,z+14*s)*.001
            # lower arc of armhole rolls from armpit toward the inside of wrist
            F=v(0,cos(tilt),sin(tilt))
            U=v(-s*cos(turn),-sin(turn)*sin(tilt),sin(turn)*cos(tilt))
            for j in range(n):
                a=2*pi*j/n;u=cos(a);d=sin(a)
                jitter=(sin(a*3+s*1.8+i*.83)+.32*sin(j*4+i))*(.082 if i<8 else .038)
                p=center+.001*(r*u*U+b*d*F)*(1+jitter)
                if i<2:p=[ring1,ring2][i][j]
                if i in (2,3,4,5,6,7):p+=v(0,.009,-.015)*sin(a*2+i*.45+s)
                if i>=9:p-=Z*(s*.014*sat((i-9)/3))
                if i<=8:w=blend('shoulder'+k,'arm'+k,[.32,.57,.84,.94,1,1,1,1,1][i])
                else:w=blend('arm'+k,'handle1',[.16,.42,.70,.91][i-9])
                loop.append(m.add(p,w))
            m.band('arm'+k,prev,loop,i)
            prev=loop
        end=[crotch[1],crotch[2]]+[fork[s*i%12] for i in range(7)]+[crotch[0]]
        m.band('arm'+k,prev,end,13)
    prev=fork
    for i,(t,r,d,sk) in enumerate([(.057,.050,.043,.54),(.136,.037,.036,.98),(.229,.031,.032,1),(.685,.025,.027,1),(L-.156,.029,.029,1),(L-.062,.040,.038,1)]):
        loop=[]
        for j in range(8):
            a=j*pi/4
            p=H+t*D+sin(a)*r*X+cos(a)*d*UP
            loop.append(m.add(p,blend('handle1','handle2',sk)))
        m.band('iron',prev,loop,i)
        prev=loop
    cup=[]
    for i,(r,h) in enumerate([(99,-187),(166,-151),(205,-104),(224,-34),(230,0),(211,-1),(202,-58),(168,-118),(105,-158)]):
        loop=[]
        for j in range(20):
            a=pi*j/10
            p=B+.001*(r*(X*sin(a)-Y*cos(a))+Z*h)
            w=blend('handle2','bowl',.62 if i in (2,3) and j in [0,1,19] else 1)
            loop.append(m.add(p,w))
        if i:m.band('cup',cup[-1],loop,i-1,[0,19] if i==3 else [])
        cup.append(loop)
    m.cap('base',cup[0],B-Z*.199,'bowl')
    m.cap('well',cup[-1],B-Z*.172,'bowl')
    port=[cup[3][0],cup[3][1],cup[2][1],cup[2][0],cup[2][-1],cup[3][-1]]
    m.band('iron',prev,port,6)
    # Relax tight fabric around the armholes and inside returns.
    m.finish()
    adj=defaultdict(set)
    for tri in m.T:
        for a,b,c in (tri,tri[[1,2,0]],tri[[2,0,1]]):adj[a].update([b,c])
    strength=np.zeros(len(m.P))
    for k in sides:
        for name,amt in [('leg'+k,[.14,.67,.34,.07]),('arm'+k,[.48,.46,.38,.24,.17,.08,.08,.08,.1,.09]),('back',[0,.07,.32,.27,.21,.21,.17,.19,.12])]:
            for i,t in enumerate(amt):
                ids=m.loops[name][i]; strength[ids]=np.maximum(strength[ids],t)
    for rep in range(6):
        P=m.P.copy()
        for i in np.where(strength>0)[0]:
            p=P[list(adj[i])].mean(0);m.P[i]=mix(P[i],p,strength[i])
    # Weighted cloth from below the knee up into the waist gathers.
    # Share a continuous blend across the hem, its inside and each trouser.
    for k,s in sides.items():
        for i in range(1,5):
            for idx in m.loops['leg'+k][i]:
                m.W[idx]=blend('leg'+k,'shin'+k,[0,.69,.78,.85,.93][i])
        for i in range(1,10):
            for j,idx in enumerate(m.loops['arm'+k][i]):
                m.P[idx,0]+=s*(.029 if k=='L' else .024)*sin(pi*i/11)*(.72+.28*cos(j*pi/6))
    for key,count in [('coat',6),('lining',2)]:
        for i in range(count):
            for idx in m.loops[key][i]:
                x,y,z=m.P[idx];s=1 if x>0 else -1;k=side(s)
                a=i if key=='coat' else 0
                follow=min(1,abs(x)/.17)*[.98,.97,.89,.75,.36,.04][a]
                sh=[.69,.64,.48,.23,.06,.0][a]*(1-(.19 if s>0 else .31)*sat((-y-.12)/.21))
                m.W[idx]=wt(**{'leg'+k:follow*(1-sh),'shin'+k:follow*sh,'smockF' if y>0 else 'smockB':(1-follow)*[1,1,1,.83,.47,.06][a],'hips':(1-follow)*[0,0,0,.17,.53,.94][a]})
    # Break the shoulder silhouette with the heavy lip of four old pours.
    x,y,z=m.P.T.copy()
    mass=np.exp(-((x-.32)/.23)**2-((y-.21)/.35)**2-((z-1.56)/.24)**2)
    m.P+=mass[:,None]*v(.054,-.023,.064)
    m.P[:,2]*=1.80/m.P[:,2].max()
    for k in sides:
        # stagger, scallop and compress the crust around the instep
        for i in range(6,12):
            for j,a in enumerate(m.loops['leg'+k][i]):
                l=sin(j*4.5+sides[k])+.46*cos(j*7+i)
                u=unit((m.P[a]-joint(k,'foot'))*[1,1,0])
                m.P[a]+=u*l*(.011 if i>=8 else .005)
                if i in (7,8,9):m.P[a,2]+=.013*l
    toes=[
        # face, extension from face centre in mm, length of taper in mm
        (1619,(70,-24,-20),172),(1622,(50,-39,-12),90),
        (402,(23,-112,-21),167),(400,(43,-78,-35),105)]
    cuts=[]
    m.T=m.T.tolist();m.U=m.U.tolist();m.P=list(m.P);m.labels=m.labels.tolist()
    for j,(idx,shift,length) in enumerate(toes):
        key='run'+str(j)
        ring=m.T[idx];cuts.append(idx)
        c=np.mean([m.P[i] for i in ring],0)
        dir=unit(np.array(shift)*[1.,1.,0])
        lat=np.cross(Z,dir)
        w={}
        for a in ring:
            for n,q in m.W[a].items():w[n]=w.get(n,0)+q/3
        w=wt(**w)
        p=c+np.array(shift)*.001
        def coords(a):return np.dot(m.P[a]-c,lat)
        # Three triangular hems, tapering to a solid bead
        mid=[]
        for a in ring:
            gap=m.P[a]-c
            mid.append(m.add(c+gap*.56+v(*shift)*.00074,w))
        m.band(key,ring,mid,0)
        idx0=np.argmax([m.P[a][2] for a in ring])
        sign=np.sign(coords(ring[(idx0+1)%3])-coords(ring[(idx0-1)%3]))
        prev=mid
        for step,(width,down) in enumerate([(.020,.43),(.009,.90)]):
            loop=[]
            for f,a in enumerate(ring):
                r=(f-idx0)*2*pi/3
                pos=p+width*(dir*cos(r)+lat*sign*sin(r))-down*length*.001*Z
                loop.append(m.add(pos,w))
            m.band(key,prev,loop,1+step);prev=loop
        m.tri(key,*prev,[[0,3],[1/3,3],[1/6,3.4]])
    for i in sorted(cuts,reverse=True):
        for ar in (m.T,m.U,m.labels):del ar[i]
    return m.finish()
def milk():
    m=Skin()
    # Twenty rim samples resolve the rolled meniscus around a ten-sided flat centre.
    a=[m.add(Liquid+.206*(sin(j*pi/10)*X+cos(j*pi/10)*Y),'lead') for j in range(20)]
    b=[m.add(Liquid-.007*Z+.182*(sin(j*pi/5)*X+cos(j*pi/5)*Y),'lead') for j in range(10)]
    m.band('milk',a,b,0);m.cap('milkTop',b,Liquid-.007*Z,'lead')
    return m.finish()
if __name__=='__main__':
    for m in [body(),milk()]:
        print(len(m.P),len(m.T),m.P.min(0),m.P.max(0),Counter(m.labels.tolist()))
