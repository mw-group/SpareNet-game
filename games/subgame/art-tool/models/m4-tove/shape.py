"""Tove. Coordinates here are millimetres, measured up from the sole.
Contiguous lofts use cutouts on the parent surface as the first loop of a branch.
"""
import bpy,bmesh,math
from math import *
import numpy as np
from mathutils import Vector
import rig
P=[]; W=[]; F=[]
def V(x,y,z,w):
    P.append((x,y,z));W.append(w if type(w)==dict else {w:1})
    return len(P)-1
def lin(x,a,b):return min(1,max(0,(x-a)/(b-a)))
def sm(x,a,b):
    q=lin(x,a,b);return q*q*(3-2*q)
def mix(a,b,t):return {a:1-t,b:t}
def point(v):return Vector(P[v])
def sp(x,p):return copysign(abs(x)**p,x)
def length(i,j):return (point(i)-point(j)).length
def face(tag,inds,uv):
    if len(inds)==3:
        F.append((tag,list(inds),list(uv)))
    else:
        a,b,c,d=inds
        if length(a,c)<length(b,d):t=((0,1,2),(0,2,3))
        else:t=((0,1,3),(1,2,3))
        for ix in t:face(tag,[inds[j] for j in ix],[uv[j] for j in ix])

def hoop(n,fn):return [fn(i,2*pi*i/n) for i in range(n)]
def patch(rings,l,r,a,b):
    n=len(rings[a])
    return ([rings[a][i%n] for i in range(l,r)]+[rings[j][r%n] for j in range(a,b)]+
            [rings[b][i%n] for i in range(r,l,-1)]+[rings[j][l%n] for j in range(b,a,-1)])
def bridge(tag,rings,ys=None,slit=.5,holes=(),xs=None):
    if ys is None:ys=list(range(len(rings)))
    drop={'coat':[2], 'wrap':[8], 'tail':[2,6], 'cap':[6,9], 'gusset':[2], 'bangs':[], 'boot':[3,9,15], 'arm':[4,6,7],'thumb':[2],'locks':[], 'ear':[]}
    for j,(A,B) in enumerate(zip(rings,rings[1:])):
        group=tag.rstrip('LR')
        if j+1 in drop.get(group,[]):continue
        while j in drop.get(group,[]):j-=1
        end=rings.index(B)
        A=rings[j]
        n=len(A);m=len(B)
        ia=round(n*slit);ib=round(m*slit)
        s=t=0
        def a(k):return A[(k+ia)%n],(xs[k] if xs is not None and n==len(xs)-1 else k/n,ys[j])
        def b(k):return B[(k+ib)%m],(xs[k] if xs is not None and m==len(xs)-1 else k/m,ys[end])
        while s<n or t<m:
            use=True
            for l,r,h1,h2 in holes:
                if (s+ia-l)%n<r-l and h1<=j<h2:use=False
            if abs((s+1)/n-(t+1)/m)<.49/max(m,n) or n==m:
                p=[a(s),a(s+1),b(t+1),b(t)];s+=1;t+=1
            elif (s+1)/n<(t+1)/m:
                p=[a(s),a(s+1),b(t)];s+=1
            else:
                p=[a(s),b(t+1),b(t)];t+=1
            if use:face(tag,*zip(*p))
def close(tag,A,C,y1,y2,slit=.5):
    n=len(A);ia=round(n*slit)
    for i in range(n):
        face(tag,[A[(i+ia)%n],A[(i+ia+1)%n],C],[(i/n,y1),((i+1)/n,y1),(.5,y2)])
def bodywt(z):
    t=sm(z,421,550);u=sm(z,525,689)
    return {'hips':1-t,'spine':t*(1-u),'chest':u}
def body():
    # underside into scalloped shearling, then the coat to its raglan shoulders
    coat=[]
    for j,(z,rx,ry) in enumerate([(352,198,123),(324,239,175),(330,264,201),(350,274,206),(374,270,203),(383,260,193),(412,248,185),(493,196,159),(581,174,144),(640,166,137),(680,158,117),(710,144,112)]):
        def ring(i,a):
            f=sin(a);c=cos(a)
            w=(1+.025*sin(7*a+.4)+.022*cos(9*a-.028*j)) if j<8 else 1
            x=rx*f*w*(1-(.03+.086*sm(j,4,6))*sm(j,10,6));y=-ry*c*w-6*c*c-3*max(0,c)
            h=z+(5*sin(4*a+.9)+4*c-6*max(c,0)**18)*sm(j,8,3)
            if j in (8,9,10,11):
                ang=math.asin(abs(c))
                x=rx*f
                h+=[-1,0,5,-4][j-8]*abs(f)**4
                if round(abs(f),2)==.95:
                    y=math.copysign([76,97,90,55][j-8],-c)
                    x=math.copysign([162,159,149,140][j-8],f)
                if abs(f)>.99:x=math.copysign([178,180,188,153][j-8],f)
            return V(x,y,h,bodywt(h))
        coat.append(hoop(16 if not j else 20,ring))
    bridge('coat',coat,[0,1,1.55,2.14,2.84,3.2,4,6,8,9.35,10.65,11.55],holes=[(4,6,8,11),(-6,-4,8,11),(8,12,6,10)])
    bag(patch(coat,8,12,6,10))
    # arch between the trouser legs
    C=V(0,0,346,'hips')
    for s,k in ((-1,'L'),(1,'R')):
        leg([coat[0][(s*i)%16] for i in range(9)]+[C],s,k)
        A=patch(coat,4,6,8,11) if s==1 else patch(coat,-6,-4,8,11)
        if s==-1:A=[A[(2-i)%10] for i in range(10)]
        sleeve(A,s,k)
    wraps=[coat[-1]]
    for j,(z,rx,ry) in enumerate([(694,161,151),(698,182,180),(721,196,198),(750,185,186),(768,207,203),(794,206,209),(804,186,177),(790,142,144),(783,108,120)]):
        def ring(i,a):
            c=cos(a);f=sin(a)
            l=sin(a*2+.6)*10+sin(a+.2)*7
            h=z+l*.94*cos((j-2)*.72)-max(c,0)**4*(6 if j>4 else 10)+4*sin(3*a-.4)+36*abs(f)**4*sm(j,4,0)
            if j==8:h=788-22*max(c,0)**2+6*max(-c,0)
            return V(rx*f*(1+.014*sin(a*3+j*.4))+(9 if j in (2,3,4,5) else 0)*max(-f,0)**6,-ry*c-12,h,{'neck':sm(j,1,8)*.62,'chest':1-sm(j,1,8)*.62})
        wraps.append(hoop(20,ring))
    bridge('wrap',wraps,holes=[(-2,0,1,3)])
    tail(patch(wraps,-2,0,1,3))
    head(wraps[-1])

def leg(A,s,k):
    boot=[A]
    # widen the foot, turn the toe out, fold the upper down over the vamp
    for j,(z,rx,front,back,cx) in enumerate([(312,78,94,77,94),(285,85,101,83,98),(253,78,88,72,96),(240,66,75,68,98),(229,86,92,87,102),(207,96,105,96,104),(177,93,104,99,104),(162,77,84,81,104),(145,76,91,78,104),(130,78,129,80,105),(115,86,190,83,106),(85,92,218,84,106),(48,92,224,88,106),(39,100,231,93,106),(8,100,231,93,106),(0,97,228,91,106)]):
        def ring(i,a):
            f=sin(a);c=cos(a);q=sm(j,7,11)
            y=(back-front)*.5-(front+back)*.5*sp(c,1-.23*q)
            x=cx+rx*sp(f,1-.2*q)*(1+.065*c*q)-.132*y*sm(j,5,11)
            h=z
            if j<4:h+=7*sin(2*a+j*.9)+4*f
            if j in (4,5,6,7):h+=6*sin(a+.6)+3*sin(a*3)
            if j in (8,9,10,11):h-=[0,9,14,13][j-8]*max(c,0)
            if j==12:h+=4*c+4*max(-c,0)
            t=sm(z,325,206);u=sm(z,164,61)
            w={'leg'+k:(1-t),'shin'+k:t-u,'foot'+k:u}
            return V(x*s,y,h,w)
        boot.append(hoop(10,ring))
    bridge('boot'+k,boot,[0,1.3,2,2.7,3.15,3.66,4.28,5,5.56,6.05,6.9,8.15,9,9.8,10.25,11,11.3],slit=.5)
    C=V(s*112,-67,0,'foot'+k)
    close('boot'+k,boot[-1],C,11.3,12.6)
def sleeve(A,s,k):
    # From the U-shaped scye to a turned cuff. The mitten thumb is branched from the palm.
    # local index 0 = front, increasing toward upper surface
    A=[A[(9-i)%10] for i in range(10)]
    arm=[A]
    for j,(x,y,z,r,d,t) in enumerate([(207,1,675,69,91,.63),(249,1,649,81,95,.69),(260,-4,613,74,88,.67),(279,-7,598,81,95,.72),(298,-9,580,85,98,.68),(317,-11,556,79,93,.67),(321,-12,546,73,88,.65),(333,-13,535,85,94,.64),(353,-17,512,86,96,.62),(366,-20,499,72,81,.60),(360,-22,489,54,60,.61),(375,-26,473,55,67,.58),(392,-34,445,60,78,.57),(413,-40,416,61,75,.54),(429,-45,389,49,63,.55),(440,-48,373,29,39,.57)]):
        def ring(i,a):
            c=cos(a);f=sin(a)
            a2=a+.18*sm(j,9,14)
            h=z+sin(a2)*r*t+3*sin(3*a+.8*j)
            xx=x+sin(a2)*r*sqrt(1-t*t);yy=y-cos(a2)*d
            xx+=[12,23,39,47,48,46,40,39,34,29,29,28,27,26,25,24][j]+abs(min(0,f))*sm(j,0,1)*sm(j,8,4)*14
            yy-=sm(j,0,6)*32
            if j<=2:
                h+=5*j-6
                if j==0:h+=14*max(0,-f)
            if j>=10:xx+=7
            h-=10*sm(j,3,6)+sm(j,7,11)*12
            elbow=sm(j,1.15,9.25);hand=sm(j,7.5,11.3);
            if s<0:
                elbow-=sm(j,3,7)*sm(j,12.5,7.8)*.29
                hand=min(hand,elbow)
            hand=min(hand,elbow)
            shoulder=.97*sm(j-.3*f,-1.19,3.72)+.03*sm(j,4,9)
            if j<5:
                xx+=[-13,-19,-7,0,1][j]+max(0,-f)*[21,33,14,4,2][j]
                h+=max(f,0)*[4,9,18,0,6][j]-max(0,-f)*[6,8,6,0,0][j]
            if j==7:xx-=4;h+=6
            if j<=4:
                if s<0:
                    f2=max(0,f)**1.2
                    shoulder+=f2*[.04,.155,.115,.06,-.02][j]
                    elbow+=f2*[.0,.125,.12,.055,0][j]
                    xx-=f2*[2,6,5,3,0][j]
                    h-=f2*[5,10,12,6,5][j]
                if j in (1,2):
                    xx+=max(-f,0)*[0,9,12][j]
                    h-=max(-f,0)*[0,9,11][j]
            if j<6:xx+=10*max(0,f);yy+=6*max(0,f)
            if j<=4:
                h-=max(-f,0)*[14,15,16,10,9][j]
                xx+=max(-f,0)*[11,3,1,3,4][j]
                if s<0:
                    xx+=max(-f,0)*[5,2,5,4,5][j]
                    h-=max(-f,0)*[4,6,6,5,2][j]
            if j in (7,8,9):h-=7*max(0,f)
            if j==4:h+=4;xx-=4
            if j>=4:yy-=8
            if j==9:xx-=3
            w={'arm'+k:(1-elbow)*shoulder,'fore'+k:elbow-hand,'hand'+k:hand,'chest':1-shoulder}
            return V(s*xx,yy,h,w)
        arm.append(hoop(10,ring))
    global left
    if s<0:left=arm
    bridge('arm'+k,arm,[0,1.3,2.5,3.5,4.15,4.86,5.65,6,6.5,7.14,7.6,8.22,8.81,9.65,10.56,11.31,11.87],slit=.6,holes=[(-2,0,12,14)])
    end=V(s*477,-83,339,'hand'+k)
    close('arm'+k,arm[-1],end,11.87,12.46,.6)
    th=[patch(arm,-2,0,12,14)]
    # edge 0-2 across palm, edge 2-4 down
    for x,y,z,r in [(353,-108,436,29),(349,-124,415,27),(355,-128,395,20)]:
        def ring(i,a):
            ang=a-3*pi/4
            return V(s*(x+35+cos(ang)*r*.74+sin(ang)*r*.29),y-32-cos(ang)*r*.65+sin(ang)*r*.57,z-22+cos(ang)*r*.18-sin(ang)*r*.77,{'hand'+k:.981,'arm'+k:.019} if s<0 and z>430 else 'hand'+k)
        th.append(hoop(8,ring))
    bridge('thumb'+k,th,slit=0)
    close('thumb'+k,th[-1],V(s*395,-159,364,'hand'+k),3,4,0)

def bag(A):
    rings=[A]
    # Looking at the back, traverse right to left along base
    for j,(w,h,d) in enumerate([(126,108,20),(142,124,50),(141,122,76),(133,115,96),(114,97,103)]):
        def ring(i,a):
            b=a-3*pi/4
            x=-w*sp(cos(b),.39);z=548+h*sp(sin(b),.39)+.054*x
            y=154+d-.22*(z-546)-.0011*x*x
            return V(x,y,z,bodywt(z))
        rings.append(hoop(16,ring))
    bridge('gusset',rings[:5],slit=0)
    C=V(0,259,548,bodywt(548))
    def uv(i):
        x,y,z=P[i];return (.5-x/300,z-.054*x)
    for i in range(16):
        a,b=rings[-2:];t=(i+1)%16
        for inds in [[a[i],a[t],b[t],b[i]],[b[i],b[t],C]]:
            face('bag',inds,list(map(uv,inds)))
def tail(A):
    # bottom edge runs left -> right. rotate into the hanging length
    rings=[A]
    for j,(x,y,z,r,t) in enumerate([(-60,-194,670,50,.31),(-69,-184,619,53,.34),(-80,-193,521,57,.31),(-94,-221,431,62,.24),(-109,-243,354,66,.18),(-127,-255,289,71,.12),(-130,-254,262,72,.105)]):
        def ring(i,a):
            u,v=[(-.91,.67),(0,1),(.91,.67),(1,0),(.91,-.72),(0,-1),(-.91,-.72),(-1,0)][i]
            xx=x+r*u
            yy=y-t*r*u+v*17+u*u*6
            h=z-u*9+4*sin(j+a)*.45
            return V(xx,yy,h,bodywt(z))
        rings.append(hoop(8,ring))
    bridge('tail',rings,[0,.64,1.53,2.88,4.17,5.28,6.21,6.65],slit=.125)
    close('tail',rings[-1],V(-133,-254,248,'hips'),6.65,7,.125)

def head(neck):

    # Skull, ears and lips measured against two views of the face study.
    # front-most y, rear y, width, portrait y, side z. Concentric jaw loops
    # become the raised brow underneath the oblique fur brim.
    rings=[]
    angles=[0,6,13,21,30,40,51,64,78,94,112,132,155,180]
    for j,(front,back,r,v,side) in enumerate([
            (-155,103,100,820,796),(-185,138,137,779,818),(-194,154,159,744,837),
            (-189,169,174,690,865),(-198,181,179,632,902),
            (-210,190,178,609,915),(-219,193,176,582,929),
            (-204,194,175,555,942),(-189,194,174,499,960),
            (-189,190,178,427,975),(-193,186,185,355,989),(-197,185,188,289,1005)]):
        def ring(i,a):
            sg=1 if i<=13 else -1
            k=min(i,26-i);a=radians(angles[k])*sg
            f=sin(a);c=cos(a);b=abs(f)
            x=r*sp(f,.98)
            z=797+(820-v)*.604
            if c>0:
                # full high cheek and shallow eye socket
                y=front*sp(c,.74)
                y-=([0,4,8,14,22,19,14,10,7,5,0,0][j])*exp(-((b-.60)/.24)**2)
                y+=([0,0,0,0,0,12,21,7,0,0,0,0][j])*sm(b,.086,.197)
                if j in (7,8):y-=6*exp(-((b-.39)/.25)**2)
                if j==3:y+=3*exp(-((b-.34)/.17)**2)
                z+=(side+max(0,(8-j)*2.6)-z)*(1-c)**(2 if j<9 else 1.16)
            else:
                y=-back*c
                z=side+max(0,(8-j)*2.6)+(-c)*([6,0,-4,-8,-11,-14,-16,-19,-24,-31,-36,-42][j])
            if j>=9:z+=7*f*max(c,0)*((j-8)/3)
            # ease the jaw and the perimeter of the ear into the temple locks
            if k in (7,8,9):
                m=sm(j,0,2)*sm(j,7,4)
                y+=[-4,-18,-16][k-7]*m
                x+=sg*[2,2,4][k-7]*m
                if k==7:
                    # Keep the temple wisp on the cheek side of the UV seam.
                    y+=23*sm(j,.6,3)*sm(j,9,6)
                    x+=5*sg*sm(j,1,3)*sm(j,9,6)
                    if 4<=j<=8:
                        x=sg*[168,167,165,165,164][j-4]
                        y=[-91,-89,-89,-89,-90][j-4]
                z+=[0,8,10][k-7]*m+12*sm(j,3,5)*sm(j,7,5)
            if j in (2,4) and k<3:y+=3*(1-sm(k,0,3))
            if j==1:y-=3*max(c,0)**4
            if j==6 and k==1:y-=3
            if j==9 and k<=3 and sg<0:z+=7
            if j==9 and i==1:x-=7;z+=12
            if k>=7 and j>=3:
                z+=sin(j*pi/11)*2.3*(j-6)*sm(k,6,10)
            wt=sm(j,-1,3)
            return V(x,y,z,{'head':.45+.55*wt,'neck':.55*(1-wt)})
        rings.append(hoop(26,ring))
    # Reduce the underside, keeping the full resolution around the lips.
    rings[0]=[rings[0][i] for i in (0,2,4,6,8,10,12,13,14,16,18,20,22,24)]
    bridge('chin',[neck,rings[0]])
    coords=[0,.024,.046,.069,.096,.126,.16,.214,.274,.327,.378,.425,.467,.5]
    rows=[0,.72,1.48,2.52,3.57,4.09,4.65,5.22,6.35,7.76,9.2,10.42]
    cols=coords+[1-q for q in coords[-2::-1]]
    bridge('face',rings,rows,
           holes=[(7,9,1,5),(-9,-7,1,5),(9,12,1,4),(-12,-9,1,4),(-3,1,9,11),(7,19,5,11)],xs=cols)
    # The back of the scalp only needs three of the facial contours.
    # Fan out the last three edges of the temple into the longer spans.
    def scalp(*ij):
        shift=13 if ij[0][0]<13 else -13
        face('face',[rings[j][i] for i,j in ij],[(cols[i+shift],rows[j]) for i,j in ij])
    for a in (5,8):
        b=a+3
        for i in (8,10,13,15):
            other=5 if a==5 else 11
            scalp((i,other),(i+1,other),(i,8))
            scalp((i,8),(i+1,other),(i+2,8))
            # The centre back is the join between the two ends of the strip.
            scalp((i+1,other),(i+2,other),(i+2,8))
        for i in (12,17):
            scalp((i,a),(i+1,a),(i+1,b),(i,b))
        for i,k in ((7,8),(19,18)):
            scalp((i,a),(i,a+1),(k,a))
            scalp((i,a+1),(i,a+2),(k,b),(k,a))
            scalp((i,a+2),(i,b),(k,b))
    for s,k in ((-1,'L'),(1,'R')):
        def cut(l,r,lo,hi):
            A=patch(rings,l,r,lo,hi) if s>0 else patch(rings,-r,-l,lo,hi)
            return A if s>0 else [A[(r-l-i)%len(A)] for i in range(len(A))]
        ear=[cut(7,9,1,5)]
        for j,(x,y,z,r) in enumerate([(185,-40,899,36),(201,-70,898,46),(204,-86,898,38)]):
            def ring(i,a):
                t=a-2*pi/3
                u=r*.89*cos(t);v=r*sin(t)
                return V(s*(x+u*(.56 if not j else .84)+v*.08),y+(.784 if not j else .55)*u,z+v,'head')
            ear.append(hoop(8 if not j else 12,ring))
        bridge('ear'+k,ear[:3],slit=0)
        c=V(194*s,-80,896,'head')
        def e_uv(ind):
            x,y,z=P[ind]
            # Give the rolled inner edge some breathing room on the near side.
            inset=5.4 if ind in ear[-1] else 0
            return (.5+(x*s*.8+y*.6-111+inset)/100,z)
        for i in range(12):
            a,b=ear[-2:];t=(i+1)%12
            for inds in [[a[i],a[t],b[t],b[i]],[b[i],b[t],c]]:
                face('shell'+k,inds,list(map(e_uv,inds)))
        plait(cut(9,12,1,4),s,k)
    bangs=[patch(rings,-3,1,9,11)]
    for j,(x,y,z,r,d,t) in enumerate([(-32,-210,1066,47,19,.18),(-60,-222,1047,36,21,.68),(-101,-218,1035,23,23,1.51),(-134,-202,1046,15,16,2.11)]):
        def ring(i,a):
            a-=5*pi/6
            u=r*cos(a);v=d*sin(a)
            return V(x+u*cos(t),y-v*[.42,.88,1,.94][j]-u*.14,z-u*sin(t)+v*[.96,.41,0,0][j],'head')
        bangs.append(hoop([9,9,7,5][j],ring))
    bridge('bangs',bangs,slit=0)
    close('bangs',bangs[-1],V(-145,-183,1069,'head'),4,4.55,0)
    hat(rings[-1])

def plait(A,s,k):
    # Alternate the silhouette above and below the centre of the braid.
    # The two outer rows of the tie flare into a small curved brush.
    rings=[A]
    first=len(P)
    for j,(x,y,z,r,b,t) in enumerate([
            (178,79,878,54,76,-.35),
            (201,84,867,48,54,-.32),(223,90,860,45,42,-.15),
            (245,97,859,43,39,.08),(267,104,863,41,36,.29),
            (288,112,871,38,33,.48),(306,120,883,34,29,.66),
            (324,128,901,22,26,.76),(336,134,913,21,26,.82),
            (353,135,936,35,28,1.10),(357,141,954,24,22,1.42)]):
        def ring(i,a):
            ang=a-(3*pi/4 if j==0 else 5*pi/6)
            u=cos(ang);v=sin(ang)
            h=r*v
            if 1<=j<=6:
                h+=(-1)**(j+1)*r*(.054+.047*v*v)
                u*=1-.105*v*(-1)**j
            if j>8:h+=.13*r*cos(3*ang)
            return V(s*(x-h*sin(t)),y+b*u+(15 if s<0 else 0),z+h*cos(t)+s*(j*.65+2),'head')
        rings.append(hoop(8 if j==0 else 6,ring))
    tag='locks'+k
    bridge(tag,rings,[0,1,2,3,4,5,6,7,8,10,11,12],slit=0,holes=[(0,2,8,9),(3,5,8,9)])
    close(tag,rings[-1],V(s*338,146-s*8,974+s*10,'head'),12,12.72,0)
    # Fold the ribbon out into two loops. Both return to the centre tie
    # within the same UV strip so the gold ribbon stripe can go all round.
    for side,i in [(-1,0),(1,3)]:
        root=[rings[8][i:i+3],rings[9][i:i+3]]
        uv={ind:((i+j)/6,8+t*2) for t,ids in enumerate(root) for j,ind in enumerate(ids)}
        def add(*ids):
            face(tag,ids,[uv[j] for j in ids])
        layers=[]
        for j,(h,w,d) in enumerate([(41,26,19),(62,20,11)]):
            strip=[]
            for t in (-1,1):
                row=[]
                for b in (-1,1):
                    along=w*t+side*[2,6][j]
                    rise=side*(h+t*3+(3 if side<0 else 0))
                    xx=330+.707*(along-rise)
                    zz=907+.707*(along+rise)+s*7
                    yy=131-b*d*side+6*t+(15 if s<0 else 0)+side*9
                    p=V(s*xx,yy,zz,'head')
                    uv[p]=((i+1+b*[.59,.18][j])/6,9+t*[.69,.47][j])
                    row.append(p)
                strip.append(row)
            layers.append(strip)
        a,b=layers
        for t in (0,1):
            p,q,r=root[t]
            add(p,q,a[t][0])
            add(q,r,a[t][1])
            add(q,a[t][0],a[t][1])
            add(a[t][0],a[t][1],b[t][1],b[t][0])
            add(root[0][2*t],root[1][2*t],a[1][t],a[0][t])
            add(a[0][t],a[1][t],b[1][t],b[0][t])
        add(b[0][0],b[0][1],b[1][1],b[1][0])
    # Sweep the pair back so the weaving reads past the ears in profile.
    for ind in range(first,len(P)):
        x,y,z=P[ind]
        q=sm(abs(x),169,235)
        P[ind]=(x-s*q*.115*(y-86), y+q*(abs(x)-174)*.335, z-4*q)

def hat(A):
    rings=[A]
    for j,(n,z,rx,ry,dx,dy,t,roll) in enumerate([
        (16,1006,219,221,0,0,81,2),(24,1022,243,245,2,1,83,4),(24,1047,254,251,2,4,82,7),
        (24,1081,246,243,1,6,79,9),(24,1097,218,219,0,6,75,10),
        (24,1124,217,211,-4,8,67,15),(22,1168,196,191,-12,16,51,24),(18,1200,154,151,-25,24,44,53),
        (16,1215,107,110,-45,36,24,31),(12,1199,49,63,-115,60,18,49)]):
        def ring(i,a):
            if j<3:
                angles=[0,6,13,21,30,40,51,64,78,94,112,132,155,180]
                d=min(i,n-i)*26/n
                orig=radians(np.interp(d,range(14),angles))*(1 if i<=n/2 else -1)
                a=orig+(a-(2*pi if i>n/2 else 0)-orig)*[.08,.48,.79][j]
            f=sin(a);c=cos(a);v=1+.015*cos(7*a-.1*j)+.012*sin(a*5+.4)
            # arch of the brim lifts over the forehead
            return V(dx+rx*f*v,dy-ry*c*v,z+t*c+roll*f-(16*max(f,0)**2 if j==7 else 0)+max(c,0)**2*18*sm(j,8,2)+3*sin(4*a+.3),'head')
        rings.append(hoop(n,ring))
    bridge('cap',rings,[0,1,1.82,2.68,3.5,4.26,5,6.18,7.26,8.16,8.96])
    pom=[rings[-1]]
    # Staggered latitudes for an evenly rounded ball of cut wool.
    for j,(n,d) in enumerate([(11,-78),(13,-40),(14,8),(13,55),(9,92)]):
        def ring(i,a):
            a+=.085*(-1)**j
            r=sqrt(111**2-d*d)
            u=sin(a)*r;v=-cos(a)*r
            g=1+.008*sin(a*5+j*1.18)+.007*cos(3*a-j)
            return V(-211+(.521*u+.269*v)*g-d*.81,98+.946*v*g+d*.32,1231+(.852*u-.167*v)*g+.49*d,'head')
        pom.append(hoop(n,ring))
    closev=V(-297,132,1284,'head')
    bridge('pom',pom,[0,1,2.1,3.4,4.7,6])
    # Planar projection on the end grain of the wool keeps the fibres
    # the same length up to the last vertex, without a pinched pole.
    def pole(i):
        a=2*pi*i/9
        return sin(a),cos(a)
    for i in range(9):
        face('crown',[pom[-1][i],pom[-1][(i+1)%9],closev],[pole(i),pole((i+1)%9),(0,0)])
    ids=sum(pom[1:],[])+[closev]
    top=max(P[i][2] for i in ids)
    for i in ids:
        x,y,z=P[i]
        z-=max(0,z-1225)*(top-1340)/(top-1225)
        z+=max(0,1340-z)*sm(z,1295,1334)*.21
        P[i]=(x,y,z)
def fair():
    # Local fairing of the loft transitions and short edges. Work in model
    # space before rasterizing so neither the atlas nor the join can drift.
    ids=np.array([ind for _,ind,uv in F])
    tags=np.array([tag.rstrip('RL') for tag,ind,uv in F])
    a,b=np.unique(np.sort(np.vstack([ids[:,[0,1]],ids[:,[1,2]],ids[:,[2,0]]]),axis=1),axis=0).T
    xyz=np.array(P,dtype=float)
    k=np.zeros(len(xyz))
    for group,f in [('arm',.13),('ear',.17),('cap',.16),('bangs',.24),('locks',.13),('pom',.13),('wrap',.125),('gusset',.095)]:
        k[ids[tags==group]]=f
    k[xyz[:,2]>1314]=.054
    k[xyz[:,2]>=1338]=0
    dist=np.linalg.norm(xyz[a]-xyz[b],axis=1)
    weight=1/(dist+3)**1.3
    tw=np.bincount(a,weight,minlength=len(xyz))+np.bincount(b,weight,minlength=len(xyz))
    for _ in range(2):
        off=(xyz[b]-xyz[a])*weight[:,None]
        delta=np.zeros_like(xyz)
        np.add.at(delta,a,off);np.add.at(delta,b,-off)
        xyz+=delta*(k/(tw+1.e-8))[:,None]
    for _ in range(38):
        vec=xyz[b]-xyz[a]
        dist=np.linalg.norm(vec,axis=1)
        short=dist<10.45
        if not short.any():break
        off=vec[short]*(.43*(10.45/dist[short]-1))[:,None]
        np.add.at(xyz,b[short],off);np.add.at(xyz,a[short],-off)
    P[:]=map(tuple,xyz)
def build(arm,layout):
    fair()
    me=bpy.data.meshes.new('Tove')
    me.from_pydata((np.array(P)*.001).tolist(),[],[v for t,v,uv in F])
    me.validate();me.update()
    obj=bpy.data.objects.new('Tove',me);bpy.context.scene.collection.objects.link(obj)
    for b in arm.data.bones:obj.vertex_groups.new(name=b.name)
    for i,w in enumerate(W):
        for k,v in w.items():
            if v>.0001:obj.vertex_groups[k].add([i],v,'REPLACE')
    tex=me.uv_layers.new()
    region=me.attributes.new('cloth','INT','FACE')
    a=np.array([list(layout).index(t) for t,v,uv in F],dtype='i')
    region.data.foreach_set('value',a)
    tagidx=np.array([i for i in a for _ in range(3)])
    raw=np.array([p for _,_,uv in F for p in uv])
    uvbox={}
    for j,(name,box) in enumerate(layout.items()):
        sel=tagidx==j
        val=raw[sel,:]
        if name=='chin':val=val[:,::-1]
        lo=val.min(0);hi=val.max(0)
        xx,yy,w,h=box
        uvbox[name]=(lo,hi)
        raw[sel]=[xx+5,yy+5]+(val-lo)/(hi-lo)*[w-10,h-10]
    tex=me.uv_layers.active
    tex.data.foreach_set('uv',np.ascontiguousarray((raw-[0,1024])/[1024,-1024],dtype='f').ravel())
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('nonmanifold',sum(not e.is_manifold for e in bm.edges),sum(not v.is_manifold for v in bm.verts),'vol',bm.calc_volume(signed=True))
    bm.to_mesh(me);bm.free()
    me.update()
    for p in me.polygons:p.use_smooth=True
    rig.bind(obj,arm)
    return obj,uvbox
