"""Pattern cutting and cross sections. Dimensions in mm in the fitting pose.
X is her right, Y is toward her guest. Each band carries continuous paint coordinates."""
import numpy as np
from math import sin,cos,pi,sqrt,copysign
from rig import v,X,Y,Z,O,I,mix,unit,smooth,axes,sides,pitch,yaw,lean
H=v(0,-322,265)
scale=.88
headBase=H+v(0,43,565)
dishes=[354,198,22,-167,-315,-462,-674]
rowY=[548,544,532,540,550,548,578]
handled=2
B0=v(dishes[handled],rowY[handled],360)
potpos=v(591,656,360)
def weight(a,b,t):return {a:1-t,b:t}
def power(x,n):return copysign(abs(x)**n,x)
class Skin:
    def __init__(self,name):
        self.name=name;self.V=[];self.W=[];self.F=[];self.paint=[];self.seams=set()
    def add(self,p,w):
        if isinstance(w,str):w={w:1}
        self.W.append({n:t for n,t in w.items() if t>1e-6})
        self.V.append(p)
        return len(self.V)-1
    def face(self,tag,verts,st=None):
        self.F.append(list(verts))
        if st is None:st=[(0,0)]*len(verts)
        self.paint.append((tag,dict(zip(verts,st))))
    def cut(self,*a):
        for i,j in zip(a,a[1:]):self.seams.add(tuple(sorted((i,j))))
    def around(self,a):self.cut(*a,a[0])
    def cap(self,tag,a,t=0):
        self.around(a);self.face(tag,a,[(j,t) for j in range(len(a))])
    def band(self,tag,a,b,h,split=(),skip=()):
        n=len(a);assert n==len(b)
        for i in range(n):
            j=(i+1)%n
            if i not in skip:self.face(tag,[a[i],a[j],b[j],b[i]],[(i,h),(i+1,h),(i+1,h+1),(i,h+1)])
            if i in split:self.cut(a[i],b[i])
    def tube(self,tag,rings,split=(),skip=None,caps=(True,True)):
        if caps[0]:self.cap(tag,rings[0])
        for h,(a,b) in enumerate(zip(rings,rings[1:])):
            self.band(tag,a,b,h,split,(skip or {}).get(h,()))
        if caps[1]:self.cap(tag,rings[-1],len(rings)-1)
    def cost(self):
        return sum(len(f)-2 for f in self.F)
def idx(j,s):return (j if s>0 else 12-j)%24
def hole(T,side,bottom,top,r=2):
    return ([T[bottom][idx(j,side)] for j in range(-r,r+1)]+
            [T[h][idx(r,side)] for h in range(bottom+1,top)]+
            [T[top][idx(j,side)] for j in range(r,-r-1,-1)]+
            [T[h][idx(-r,side)] for h in range(top-1,bottom,-1)])
def trunk(m):
    # waist, folds above belt, strongest point of chest, axilla, shoulder shelf, lapels, throat
    T=[]
    for i,(z,w,f,b,offset) in enumerate([
       (392,158,129,122,0),(429,156,128,121,0),(445,176,140,135,1),
       (475,172,164,149,3),(532,176,181,145,6),(575,162,172,140,4),
       (644,177,142,129,4),(702,167,109,110,1),(733,109,88,92,5),
       (763,88,75,82,11),(763,64,60,61,13),(776,57,55,62,25)]):
        a=[]
        for j in range(24):
            t=j*pi/12;x=cos(t);y=sin(t);u=abs(x)
            xx=w*x*(1-.12*u**4 if 1<i<7 else 1); yy=offset+(f if y>0 else b)*y;zz=z
            if 1<i<=7:
                zz+=(6*sin(3*t+i*.68)+4*cos(5*t-i*1.85))
                bump=6*cos(t*9+i*.7)+3*cos(t*12-.8*i)
                xx+=x*bump;yy+=y*bump
                if y>0:yy+= (9*sin(t*2)**2-6*y**14)
            if i in (0,1):zz+=5*x+4*sin(4*t+.3)
            if i==5:zz-=6*u**7
            if i==7:zz+=9*u**5-26*max(0,y)**4
            if 8<=i<=10:
                zz+=(5*max(-y,0)-[38,54,55][i-8]*max(0,y)**3)
                yy+=[27,25,13][i-8]*max(0,y)**4
            if i==11:zz-=18*max(y,0)**5
            if i<4:wt=weight('hips','spine',[.45,.8,.98,1][i])
            elif i<6:wt=weight('spine','chest',[.37,.8][i-4])
            elif i<=8:wt=weight('chest','shoulder'+('R' if x>0 else 'L'),smooth((abs(xx)-87)/85)*[.34,.74,.28][i-6])
            else:wt=weight('chest','neck',[.23,.57,.91][i-9])
            a.append(m.add(v(xx,yy+H[1],zz),wt))
        T.append(a)
    gap=[22,23,0,1,10,11,12,13]
    m.tube('coat',T,[0,12],{5:gap,6:gap},(False,False))
    return T
# Face profiles below are sections from the chin across the zygoma to the crown.
# Each row has an explicit cheek, nose bridge, ala and brow depth.
faceRows=[
# z     w   rear  y at median,nose wing,inner canthus,eye,temple,lateral,side,       paint row
 (-46, 61, 75,  67,64,59,50,39,26, 7, 902),
 (-41, 63, 78,  98,95,86,70,53,33, 6, 843),
 (-29, 67, 82, 103,101,95,80,58,34, 5, 807),
 (-12, 70, 87, 102,100,96,86,63,37, 4, 750),
 (  0, 71, 90, 107,104,99,88,67,37, 4, 708),
 ( 13, 73, 93, 105,102,99,90,73,40, 3, 667),
 ( 21, 75, 95, 115,111,98,92,77,43, 2, 635),
 ( 30, 78, 98, 122,115,99,94,80,46, 2, 607),
 ( 40, 79,100, 115,104,98,95,82,47, 2, 568),
 ( 51, 79,102, 110,101,95,92,80,49, 1, 530),
 ( 61, 80,103, 106,98,90,88,76,49, 0, 498),
 ( 73, 81,104, 107,103,99,94,81,53, 0, 454),
 ( 87, 84,106, 106,105,100,96,85,59, 2, 405),
 (110, 88,106, 101,100,98,93,82,58, 3, 322),
 (130, 94,104, 103,102,101,91,80,54, 1, 249),
 (153, 91,101,  98,97,92,84,69,45,-4, 174),
 (175, 78, 98,  79,78,75,65,54,28,-9, 110),
 (185, 59, 97,  46,45,42,36,22, 3,-23, 79),
 (207, 58, 91,  24,23,20,10,-3,-15,-33, 40),
 (221, 37, 71,  -1,-2,-5,-11,-23,-32,-39,17)]
def head(m,T):
    rings=[T[-1]];m.around(T[-1])
    for i,(z,w,b,*row) in enumerate(faceRows):
        a=[]
        for j in range(24):
            t=j*pi/12;u=cos(t);l=sin(t);k=abs(j-6)
            if k<=6:
                xx=np.sign(u)*w*[0,.117,.231,.415,.67,.885,1][k]
                yy=row[k]
            else:
                xx=w*u;yy=row[6]+(-b-row[6])*(-l)
            zz=z
            if i<3:zz+=max(-l,0)*9+u*u*(4-i)
            if i>=13:
                zz-=(max(0,-l)*.85+u*u*.65)*[12,32,33,26,8,2,0][i-13]
                zz+=4*sin(3*t+i*.6)
                xx-=max(i-15,0)*2
                xx+=u*3*sin(t*6+i)
                yy+=l*3*sin(t*6+i)
            if 6<=i<=10 and k==1:xx*=1.13
            a.append(m.add(headBase+v(xx,yy,zz),weight('neck','head',[.36,.82,.97][i] if i<3 else 1)))
        rings.append(a)
    gap=[23,0,11,12]
    m.tube('face',rings,[0,12],{**{h:gap for h in range(6,11)},15:[11,12],16:[11,12]},(False,True))
    for s in [1,-1]:
        r=hole(rings,s,6,11,1)
        m.around(r);R=[r]
        for j,(rx,ry) in enumerate([(84,15),(90,10)]):
            a=[]
            for i in range(len(r)):
                t=(i-1)*2*pi/len(r)
                y=10+ry*sin(t)+5*cos(t)
                z=39-(29-j*4)*cos(t)
                a.append(m.add(headBase+v(s*(rx-5*cos(t)-6*sin(t)),y,z),'head'))
            R.append(a)
        m.tube('ear',R,[1,8],caps=(False,True))
    # Handkerchief tied asymmetrically. Pinched root and two flattened, folded tails.
    r=hole(rings,-1,15,17,1)
    m.around(r)
    K=[r]
    for x0,y0,z0,d,w in [(-101,2,131,24,26),(-118,1,136,16,20)]:
        K.append([m.add(headBase+v(x0,y0+d*sin((i-1)*pi/4),z0-w*cos((i-1)*pi/4)),'head') for i in range(8)])
    m.tube('knot0',K,[1,5],caps=(False,False))
    e=m.add(headBase+v(-120,1,136),'head')
    for k,(r,coords) in enumerate([
        ([K[-1][i] for i in (3,4,5,6,7)]+[e],[(-127,-3,164,13,19),(-144,-8,194,11,19),(-159,-18,220,6,7)]),
        ([K[-1][i] for i in (7,0,1,2,3)]+[e],[(-143,-3,121,12,18),(-169,-6,106,10,20),(-191,-16,82,6,7)])]):
        m.around(r);R=[r]
        for x0,y0,z0,d,w in coords:
            a=[]
            for i in range(6):
                t=(i-2)*pi/3
                u=w*cos(t)
                p=v(x0+u*.86,y0-d*sin(t),z0+u*.5) if k==0 else v(x0+.45*u,y0+d*sin(t),z0-u)
                a.append(m.add(headBase+p,'head'))
            R.append(a)
        m.tube('knot'+str(k+1),R,[2,5],caps=(False,True))
def armBasis(s):
    D=unit(v(.61*s,0,-.793))
    return H+v(170*s,0,436),D,Y,s*np.cross(D,Y)
def arms(m,T):
    for k,s in sides.items():
        U,F,G,J=['arm'+k,'fore'+k,'hand'+k,'fingers'+k]
        A,D,B,N=armBasis(s)
        r=hole(T,s,5,7);m.around(r)
        rings=[r]
        # wide gathered upper sleeve, rolled hem, elbow and bare forearm
        for i,(d,w,dorsal,inner) in enumerate([
            (57,87,76,62),(112,94,85,63),(154,96,88,63),(180,82,78,58),
            (191,89,83,65),(213,91,82,66),(238,80,74,62),
            (244,50,51,48),(272,46,49,45),(310,48,46,43),(358,46,44,40),
            (423,38,36,32),(472,31,28,26),(512,29,23,21)]):
            a=[]
            for j in range(12):
                t=(j-2)*pi/6;u=-cos(t);l=sin(t)
                fl=0 if i>6 else (5*sin(t*4+.3*i)+4*cos(t*5+i*1.42))
                depth=d+ (7*sin(2*t+i*.78)+9*l if i<7 else 0)
                if 2<=i<=8:
                    depth-=[11,25,32,42,48,46,22][i-2]*max(l,0)**1.25
                    w0=w-(13 if i in (4,5,6) else 0)*max(l,0)
                else:w0=w
                p=A+D*depth+N*(u*((dorsal if u>=0 else inner)+fl))+B*(l*(w0+fl))
                if i<2:
                    p=mix(p,mix(m.V[r[j]],A+D*151+N*(u*85)+B*(l*102),[.37,.71][i]),smooth((-u+.6)/1.14))
                    if i==0:p=mix(p,m.V[r[j]],.19)
                    p-=Z*(max(u,0)**2*(12 if i==0 else 8))
                if i<4:
                    lift=smooth((.30-u)/.86)*[34,48,32,22][i]
                    p+=lift*N
                if i in [8,9]:p-=Y*(max(-l,0)**4*10)
                if i<=2:wt=weight('shoulder'+k,U,[.55,.93,1][i])
                elif i<=10:wt=weight(U,F,[0,0,.03,.12,.19,.45,.9,1][i-3])
                else:wt=weight(F,G,[0,.18,.79][i-11])
                a.append(m.add(p,wt))
            rings.append(a)
        m.tube('sleeve'+k,rings,[2,8],caps=(False,False))
        wrist=A+D*512
        m.around(a);rings=[a]
        # Flat palm with two rows of knuckles, four web openings and a thenar opening
        for i,(d,w,t) in enumerate([(27,38,23),(56,44,19),(83,40,15)]):
            a=[]
            for j in range(12):
                q=(j-2)*pi/6
                l=power(sin(q),.7);u=power(-cos(q),.7)
                length=d
                if i==2:
                    l=[-.5,0,.5,1,1,1,.5,0,-.5,-1,-1,-1][j]
                    u=[-1,-1,-1,-.89,0,.92,1,1,1,.89,0,-.89][j]
                    length+=3*(1-l*l)+5*l
                p=wrist+D*length+N*(u*t-5*l*l)+B*l*w
                a.append(m.add(p,weight(G,J,[0,.025,.31][i])))
            rings.append(a)
        m.tube('palm'+k,rings,[4,10],{0:[3,4],1:[3,4]},(False,False))
        def point(x,y,z):return wrist+D*x+B*y+N*z
        r=[rings[0][j] for j in [3,4,5]]+[rings[1][5]]+[rings[2][j] for j in [5,4,3]]+[rings[1][3]]
        # Thumb leaves the radial edge and arcs toward the index finger
        m.around(r);thumb=[r]
        for h,(x,l,u,t) in enumerate([(44,52,-9,14),(73,64,-17,12),(98,63,-23,9)]):
            a=[]
            for j in range(8):
                q=(j-1)*pi/4
                a.append(m.add(point(x-t*cos(q)*(1.6 if h==0 else .45),l+t*cos(q)*(.25 if h==0 else 1),u+t*sin(q)),G))
            thumb.append(a)
        m.tube('thumb'+k,thumb,[1,5],caps=(False,True))
        r=rings[-1];edges=[r[10]]+[m.add(point(84+4*l,l*40,-3),weight(G,J,.3)) for l in [-.5,0,.5]]+[r[4]]
        for i in range(4):
            start=[r[(i-1)%12],r[i],edges[i+1],r[8-i],r[9-i],edges[i]]
            m.around(start);rings=[start]
            l=(i-1.5)*20;length=[133,151,159,152][i]
            for h,(d,w,t) in enumerate([(103,9.6,11),(length-13,8.6,9),(length,6.8,6.7)]):
                a=[]
                for j in range(6):
                    q=(j-2)*pi/3
                    a.append(m.add(point(d+(2 if h==2 else 0)*sin(q),l*(1.09+h*.035)+w*cos(q),-4-6*(l/30)**2-[2,7,13][h]+t*sin(q)),weight(G,J,[.8,1,1][h])))
                rings.append(a)
            m.tube('digit'+str(i)+k,rings,[2,5],caps=(False,True))

def apron(m,T):
    rings=[T[0]];m.around(T[0])
    # hem line turns from the lap, over two distinct knees, down to the tucked shins
    for i,(w,f,b,zf,zs,zb) in enumerate([
        (178,-139,-465,337,357,350),(192,-85,-489,291,317,311),
        (210,-26,-503,252,264,270),(229,36,-512,221,203,222),
        (234,81,-511,190,151,180),(239,104,-496,142,105,152),
        (228,114,-479,88,63,127),(206,94,-452,84,61,115)]):
        a=[]
        for j in range(24):
            t=j*pi/12;u=cos(t);l=sin(t)
            x=power(u,.81);y=power(l,.87)
            h=sin(t*7+i*.48)+.78*cos(t*11-.32*i)
            r=h*(6+i/2)
            xx=x*(w+r)
            mid=mix(-302,(f+b)/2,[0,.15,.44,.78,.9,1,1,1][i])
            yy=mid+((f-mid if l>=0 else mid-b)+r)*y
            zz=zs+((zf if l>=0 else zb)-zs)*abs(y)+h*(4+i*.5)
            if l>0:
                strength=[.23,.55,.88,1,1,1,1,.84][i]
                zz+=strength*(21*sin(2*t)**2-28*l**17+6*u)
                yy+=strength*(23*sin(2*t)**2-19*l**18)
                if i>=5:zz+=(1-abs(x))*(18 if j==5 else 0)
            wt=weight('hips','skirtF' if l>0 else 'skirtB',min(1,(.18+.82*abs(l)**.5)*[.16,.4,.56,.72,.88,.95,1,1][i]))
            if i>2 and abs(l)<.6:
                fraction=smooth((l+.6)/1.2);r=[0,0,.35,.49,.67,.78,.87,.94][i]
                wt={'hips':1-r,'skirtB':(1-fraction)*r,'skirtF':fraction*r}
            a.append(m.add(v(xx,yy,zz),wt))
        rings.append(a)
    m.tube('apron',rings,[0,12],caps=(False,False));m.around(a)
    hem=a
    bridge=[m.add(v(0,y,z),weight('skirtB','skirtF',smooth((y+360)/375))) for y,z in [(-373,89),(-160,67),(1,55)]]
    m.cut(hem[18],*bridge,hem[6])
    for k,s in sides.items():
        r=[hem[idx(j,s)] for j in range(6,-7,-1)]+bridge
        rings=[r]
        for h in range(3):
            a=[]
            for j in range(16):
                t=j*pi/8
                x=101+94*power(sin(t-.755),.70)
                y=-164+249*power(cos(t-.755),.67)
                z=[52,19,0][h]+max(0,-cos(t-.755))**4*[42,12,0][h]
                p=mix(v(s*x,y,z),m.V[r[j]]*v(1,1,0)+z*Z,[.57,.3,.16][h])
                p[0]=s*max(7,abs(p[0]))
                if j==13:p[1]-=[52,59,55][h]
                if j==12:p[1]+=12
                if h==0 and j in (0,1,2,3,4):p[1]-=10
                if h==1 and j in (0,1,2,3,4):p[1]-=32
                if h==2 and j in (0,1,2,3,4):p[1]-=35
                if h==0:p[2]=min(p[2],m.V[r[j]][2]-14)
                if h==2:p[:2]=mix(p[:2],v(s*102,-185),.12)
                a.append(m.add(p,weight('shin'+k,'leg'+k,.10*smooth((p[1]+85)/170))))
            rings.append(a)
        gap=[9,10,11,12]
        m.tube('pant'+k,rings,[2,9,13],{0:gap,1:gap},(False,True))
        r=rings[0][9:14]+[rings[1][13]]+rings[2][13:8:-1]+[rings[1][9]]
        m.around(r);rings=[r]
        for h,(y,z,rx,rz,x0) in enumerate([(-468,60,58,53,86),(-504,52,55,47,78),(-556,40,52,39,66),(-596,35,44,30,58),(-614,37,31,19,56)]):
            a=[]
            for j in range(12):
                t=(j-2)*pi/6
                p=v(s*(x0-rx*power(sin(t),.85)),y,max(0,z+rz*power(cos(t),.81)))
                a.append(m.add(p,weight('foot'+k,'toe'+k,[0,.2,.64,.95,1][h])))
            rings.append(a)
        m.tube('straw'+k,rings,[5,11],caps=(False,True))
def tableware():
    m=Skin('table')
    rings=[]
    for i,(dx,dy,z) in enumerate([(13,14,278),(0,0,290),(0,0,344),(13,12,360)]):
        a=[]
        for j,(x,y) in enumerate([(730,218),(579,225),(105,221),(-277,225),(-694,219),(-750,192),(-747,-195),(-722,-217),(-244,-225),(146,-219),(694,-225),(748,-198),(750,149)]):
            a.append(m.add(v(x-np.sign(x)*dx*(abs(x)/750)**4,620+y-np.sign(y)*dy,z+(.4 if i==0 else -.4 if i==3 else 0)+(4*sin(j*4.55+i) if i in (1,2) else 0)),'root'))
        rings.append(a)
    m.tube('wood',rings,[0,5,7,11])
    for s in [-1,1]:
        rings=[]
        for i,(z,w,d,x0,y0) in enumerate([(0,160,185,-10,-8),(80,170,192,3,3),(219,149,181,-6,0),(278,118,132,8,-4)]):
            a=[]
            for j in range(9):
                t=j*pi*2/9+.31*s+.1*sin(i*32+j*13)
                a.append(m.add(v(s*(482+x0+w*power(cos(t),.8)+11*sin(j*11+i*35)),620+y0+d*power(sin(t),.8),z+(32*cos(t*5+i+2*s) if i in (1,2) else 0)),'root'))
            rings.append(a)
        m.tube('stone',rings,[0,5])
    for n,(x,y) in enumerate(zip(dishes,rowY)):
        rings=[]
        for i,(r,z) in enumerate([(29,0),(54,21),(70,73),(58,73),(37,24)]):
            a=[m.add(v(x+r*cos(t*pi/5),y+r*sin(t*pi/5),360+z),'belt' if n==handled else 'root') for t in range(10)]
            rings.append(a)
        m.tube('bowl',rings,[0,5]);m.around(rings[3])
    rings=[]
    for i,(r,z) in enumerate([(83,0),(118,34),(135,98),(124,143),(95,176),(106,206),(91,206),(78,154)]):
        a=[m.add(potpos+v(r*cos(t*pi/6),r*sin(t*pi/6),z),'root') for t in range(12)]
        rings.append(a)
    m.tube('iron',rings,[0,6],{1:[0,6],3:[0,6]});m.around(rings[6])
    for j in [0,6]:
        t=(j+.5)*pi/6;A=X*cos(t)+Y*sin(t);B=Y*cos(t)-X*sin(t)
        def window(i):return [rings[i][j],rings[i][j+1],rings[i+1][j+1],rings[i+1][j]]
        R=[window(1)]
        for x,z,theta in [(144,86,42),(162,113,77),(164,145,113),(149,168,147),(126,173,192)]:
            up=Z*cos(theta*pi/180)-A*sin(theta*pi/180)
            R.append([m.add(potpos+A*x+Z*z+B*b*11+up*q*10,'root') for b,q in [(-1,-1),(1,-1),(1,1),(-1,1)]])
        R.append(window(3)[::-1])
        m.around(R[0]);m.around(R[-1]);m.tube('handle',R,[0,2],caps=(False,False))
    return m
def corner(m):
    R=[]
    for i,(l,w,z) in enumerate([(-65,41,3),(-38,36,5),(0,29,0),(30,24,-4),(57,33,-14),(75,29,-21)]):
        a=[]
        for j,(u,h) in enumerate([(-1,0),(-.51,1),(.45,1),(1,0),(.48,-1),(-.49,-1)]):
            a.append(m.add(v(w*u*.8,l*.68+u*(11 if i==5 else 5),z*.6+8*h+3*sin(6*u+i*.44)),weight('cape1','cape2',smooth((l+20)/55))))
        R.append(a)
    m.tube('corner',R,[0,3])
def build():
    m=Skin('body');T=trunk(m);head(m,T);arms(m,T);apron(m,T);corner(m)
    t=tableware()
    print('Costs',m.cost(),t.cost(),m.cost()+t.cost())
    return m,t
if __name__=='__main__':build()
