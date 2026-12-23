"""Nils. Hand-laid loops in millimetres. Local ordinates run right, forward, up.
The last loop of each feature doubles as the first of the next one.
Junctions at ears, hips, shoulders, fingers and thumbs have shared boundaries.
"""
import bpy, bmesh
import numpy as np
from math import *
V=[];W=[];F=[];U=[];T=[]
boxes={
 'face':(5,5,655,304),'brim':(665,5,1019,195),'puff':(665,205,1019,304),
 'vest':(5,314,563,605),'legL':(573,314,791,605),'legR':(801,314,1019,605),
 'armL':(5,615,165,1019),'armR':(175,615,335,1019),'stick':(345,615,412,1019),
 'crown':(422,615,786,790),'earL':(796,615,902,721),'earR':(912,615,1019,721),
 'locks':(422,800,1019,919),'neck':(796,731,1019,790)}
for k in range(10):
    boxes['digit'+str(k)]=(422+60*k,929,472+60*k,1019)
def add(pt,w):
    V.append(pt);W.append({w:1} if type(w)==str else w)
    return len(V)-1
def interp(a,b,t):
    t=max(0,min(1,t))
    return {a:1-t,b:t}
def ring(n,fn,w):
    return [add(fn(2*pi*i/n),w) for i in range(n)]
def tri(tag,ix,coords):
    F.append(ix);T.append(tag);U.append(coords)
def join(tag,a,b,va,vb,skip=(),cut=.5):
    # Zip two differently sampled circumferences. Match meridians, letting the
    # valence change progressively near bends. Cuts run down the inside or back.
    n,m=len(a),len(b)
    off=round(n*cut);off2=round(m*cut)
    p=q=0
    while p<n or q<m:
        i=(p+off)%n;j=(q+off2)%m
        ia=(i+1)%n;jb=(j+1)%m
        x=(p/n,va);y=(q/m,vb);xx=((p+1)/n,va);yy=((q+1)/m,vb)
        d=(2*p+1)*m-(2*q+1)*n
        if d==0:
            if i not in skip:
                v1=np.subtract(V[a[i]],V[b[jb]])
                v2=np.subtract(V[b[j]],V[a[ia]])
                if v1@v1<v2@v2:
                    tri(tag,[a[i],a[ia],b[jb]],[x,xx,yy])
                    tri(tag,[a[i],b[jb],b[j]],[x,yy,y])
                else:
                    tri(tag,[a[i],a[ia],b[j]],[x,xx,y])
                    tri(tag,[a[ia],b[jb],b[j]],[xx,yy,y])
            p+=1;q+=1
        elif d<0:
            tri(tag,[a[i],a[ia],b[j]],[x,xx,y]);p+=1
        else:
            tri(tag,[a[i],b[jb],b[j]],[x,yy,y]);q+=1
def cap(tag,r,c,v,u,cut=.5):
    n=len(r)
    for k in range(n):
        i=(k+round(n*cut))%n
        tri(tag,[r[i],r[(i+1)%n],c],[(k/n,v),((k+1)/n,v),(.5,u)])
def wrap(tag,rows,values,**kw):
    for k in range(len(rows)-1):
        join(tag,*rows[k:k+2],*values[k:k+2],**kw)

def boots(s,side,top):
    tag='leg'+side
    def sole(t,w,d,y,z,tilt=0):
        a=sin(t);b=cos(t)
        f=y+d*copysign(abs(b)**.77,b)
        u=w*copysign(abs(a)**.81,a)*(1+.13*b)
        return (s*(78+u+.132*f),f-.13*u,z+tilt*b)
    levels=[(70,107,43,0,0),(75,114,43,12,0),(76,115,43,33,2),
        (72,111,43,42,2),(71,108,43,71,-2),(64,87,30,100,-7),
        (56,65,6,119,0),(63,68,4,144,5),(59,65,4,165,5)]
    rows=[]
    for k,(w,d,y,z,tilt) in enumerate(levels):
        weight=interp('foot'+side,'shin'+side,[0,0,.06,.11,.24,.51,.81,1,1][k])
        rows.append(ring(12 if k<6 else 10,lambda t:sole(t,w,d,y,z,tilt),weight))
    cap(tag,rows[0],add((s*84,38,0),'foot'+side),.045,0)
    for k,(z,x,y,w,d,lean,twist,t) in enumerate([
        (170,77,3,54,56,2,0,0),(192,77,3,70,70,-6,.11,0),
        (216,74,7,62,60,9,-.06,.05),(241,80,5,69,69,1,.09,.19),
        (268,75,9,62,68,-8,.03,.45),(302,75,7,65,72,4,-.04,.76),
        (355,76,0,72,82,5,0,.95),(389,75,0,72,83,1,0,1)]):
        wt=interp('shin'+side,'leg'+side,t)
        if k==7:wt=interp('leg'+side,'hips',.17)
        def jeans(a):
            r=1+.027*sin(3*a+.9*k)
            return (s*(x+w*sin(a+twist)*r),y+d*cos(a+twist)*r,
                z+lean*sin(a)+6*cos(a*2+k*.96)-max(0,-sin(a))**4*(14 if k==7 else 0))
        if k!=0:rows.append(ring(10 if k<6 else 12,jeans,wt))
    rows.append(top[2:]+top[:2])
    wrap(tag,rows,[.045,.073,.117,.141,.211,.287,.366,.421,.464,.549,.599,.656,.72,.791,.889,.942,1])

def trunk():
    rise=ring(16,lambda t:(155*sin(t),104*cos(t)-5,439-18*abs(cos(t))),'hips')
    crotch=[add((0,y,z),'hips') for y,z in [(-59,390),(-4,376),(51,387)]]
    for s,side in [(-1,'L'),(1,'R')]:
        boots(s,side,[rise[s*i] for i in range(9)]+crotch)
    rows=[rise]
    # hand-shaped fleece bell, waist, full belly, arm scyes, collar
    for k,(z,w,d,cy,ruff) in enumerate([
        (466,158,113,0,0),(451,179,137,0,1),(473,196,153,1,1),
        (513,190,164,3,.6),(551,186,162,6,.9),(588,152,155,6,.5),
        (629,141,152,3,.9),(679,166,141,1,.35),(732,177,144,-2,.72),
        (785,187,136,-5,.9),(819,164,114,-6,.6),(838,110,89,2,.4),
        (841,73,65,4,0)]):
        if k==4:continue
        row=[]
        for i in range(20):
            t=i*pi/10
            f=cos(t);a=sin(t)
            front=max(f,0)**12
            c=sin(9*t+.8*k)+.4*sin(4*t+k)
            dz=0
            if k<=3:dz=front*[43,52,43,27][k]+(16*sin(8*t+.6)+7*cos(3*t))*ruff
            elif k<8:dz=8*sin(t*7-.3*k)*ruff+front*(10 if k==4 else 0)
            elif k>=8:dz=5*sin(t*6+k)-front*max(0,k-9)*5
            if k in (7,8,9,10) and i%10 in (4,5,6):
                dz=[-7,0,0,-2][k-7]+(8 if i%10==5 and k==10 else 0)
            radius=w+ruff*c*11.5-abs(a)**6*(9 if k in (2,3,5,6) else 0)
            if i%10==5 and k in [8,9]:
                row.append(None);continue
            x=radius*a; y=(d+ruff*c*10)*f+cy
            if k in (7,8,9,10) and i%10 in (4,6):
                y=copysign([55,73,72,49][k-7],f)
                x=copysign([139,146,152,151][k-7],a)
            if k==7 and i%10==5:x=copysign(132,a);dz=-27
            
            if 3<=k<=7:
                y+=13*max(0,f)**2
                if i%10 in [2,3,7,8]:
                    x+=copysign([2,0,17,21,6][k-3],a)
                if i%10 in [4,6] and k in [5,6]:
                    y+=copysign(14,f);x+=copysign(3,a)
                if i in [1,2,18,19]:
                    y+=9
            if k in (1,2,3) and i%10 in (3,7):
                dz-=9
                x+=a*(10 if k==2 else 1)
            if i==0:y-=14 if k<10 else 4
            if i in [1,19]:y+=5 if k>=1 else 0
            if k in (6,7,8) and i==2:y+=13
            wt=interp('hips','spine',(z-470)/103) if z<=565 else interp('spine','chest',(z-565)/129)
            if k in (7,8,9,10,11) and i%10 in (4,5,6):
                wt=interp('chest','arm'+('R' if a>0 else 'L'),[.13,.23,.25,.22,.07][k-7])
            row.append(add((x,y,z+dz),wt))
        rows.append(row)
    # The trouser rise and the inside turn of the hem are part of the body.
    uv=[0,.07,.126,.19,.28,.444,.532,.64,.747,.836,.915,.963,1]
    for i in range(len(rows)-1):
        join('vest',rows[i],rows[i+1],uv[i],uv[i+1],skip=[4,5,14,15] if 7<=i<10 else [])
    for s,side in [(-1,'L'),(1,'R')]:
        root=[rows[k][s*4] for k in (7,8,9,10)]+[rows[10][s*5]]+[rows[k][s*6] for k in (10,9,8,7)]+[rows[7][s*5]]
        limb(s,side,root)
    neck=[rows[-1]]
    for k,(z,w,d) in enumerate([(861,71,64),(857,54,52),(891,52,52),(910,60,63)]):
        wt=[interp('chest','neck',.42),'neck',interp('neck','head',.65),'head'][k]
        neck.append(ring(14,lambda t:(w*sin(t),d*cos(t)+4,z-max(0,cos(t))**6*[19,16,10,9][k]),wt))
    wrap('neck',neck,[0,.25,.44,.74,1])
    return neck[-1]

def limb(s,side,root):
    name='arm'+side
    loops=[root[2:]+root[:2]]
    # along upper arm with a rounded roll at the elbow. tangent = (.6,0,-.8)
    for k,(t,r,d) in enumerate([(56,68,71),(96,61,59),(120,68,66),(134,60,61),
                       (141,68,67),(167,67,65),(177,56,55),(173,45,45),
                       (204,44,42),(260,34,33),(307,27,27)]):
        if k==2:continue
        wt=interp(name,'fore'+side,[0,.02,.1,.21,.28,.51,.64,.7,.9,1,1][k])
        if k<6:
            alpha=[.4,.61,.8,.83,.93,1][k]
            wt={name:wt[name]*alpha,'fore'+side:wt['fore'+side]*alpha,'chest':1-alpha}
        if k>=9:wt=interp('fore'+side,'hand'+side,.04 if k==9 else .42)
        def pt(a):
            a+=.31*max(0,1-k/8)
            h=sin(a)*r
            l=t+(6*sin(2*a+k*.86) if k<7 else 0)
            y=d*cos(a)+max(0,t-155)*.08
            q=max(0,-sin(a))
            off=[17,28,28,22,22,19,16,16,14,16,3][k]-(7 if k in (4,5,6,7,8) and s==1 else 0)
            u=143.5+.6*l+.8*h+off*(.6+.4*q)
            if k<9:u+=q**1.35*[21,9,9,12,18,29,29,24,17][k]
            if s==1 and 6<=k<=9:u-=max(0,sin(a))*[2,6,9,5][k-6]
            return (s*u,y,775-.8*l+.6*h+max(0,off-10)*.25)
        loops.append(ring(10 if k<8 else 8,pt,wt))
    vs=[0,.105,.187,.28,.316,.373,.415,.45,.52,.634,.735]
    wrap(name,loops,vs)
    hand(s,side,loops[-1])

def hand(s,side,wrist):
    # Palm cross sections grow into four distinct finger loops and a thenar branch.
    tag='arm'+side
    def point(t,u,v):
        a=.38+.29*min(1,t/60)
        h=u*cos(a)-v*sin(a); y=v*cos(a)+u*sin(a)
        return (s*(331+.51*t+.86*h+min(10,t*.14)),12+y+.135*t,526-.86*t+.51*h)
    bone='hand'+side
    palm=[wrist]
    for k,(t,w,d) in enumerate([(17,31,39),(43,31,48),(66,25,47)]):
        wt=interp('fore'+side,bone,[.84,1,1][k])
        if k<2:
            row=ring(10,lambda a:point(t,w*sin(a+pi/10),d*cos(a+pi/10)),wt)
        else:
            row=[add(point(t-[9,1,0,4,13][j],u,44-j*22),wt)
                for u,js in [(14,range(5)),(-14,range(4,-1,-1))] for j in js]
        palm.append(row)
    join(tag,palm[0],palm[1],.735,.816)
    join(tag,palm[1],palm[2],.816,.907,skip=[7,8])
    join(tag,palm[2],palm[3],.907,1)
    for j in range(4):
        root=[palm[3][idx] for idx in (j,j+1,8-j,9-j)]
        dig='digit'+str(j+(5 if s>0 else 0))
        l=[115,123,118,104][j];y=33-22*j
        rows=[root]
        for k,(t,u,w,d) in enumerate([(l-28,-1,13,8.6),(l-9,-9,11,7.9)]):
            rows.append([add(point(t-X*.23,u+X,y+(j-1.5)*(.3 if k else .6)+Y),bone)
                         for X,Y in [(w,d),(w,-d),(-w,-d),(-w,d)]])
        wrap(dig,rows,[0,.4,.82])
        cap(dig,rows[-1],add(point(l,-16,y+(j-1.5)*.3),bone),.82,1)
    dig='digit'+('4' if s<0 else '9')
    rows=[[palm[1][7],palm[1][8],palm[1][9],palm[2][9],palm[2][8],palm[2][7]]]
    for t,u,v,r in [(42,-44,34,15),(65,-53,42,13)]:
        rows.append(ring(6,lambda a:point(t-cos(a-.45)*8,u-cos(a-.45)*r,v+sin(a-.45)*r),bone))
    wrap(dig,rows,[0,.45,.85])
    cap(dig,rows[-1],add(point(75,-52,40),bone),.85,1)

def head(neck):
    angles=[0,6.8,14,25.5,38,51,66,81,98,115,131,147,164,180]
    # height, half width, front, receding back, nose profile, bridge width
    profiles=[
        (894,68,111,78,0,0),(907,96,133,108,0,0),(935,120,146,130,0,0),
        (964,131,154,141,0,0),(984,136,147,144,5,25),
        (999,138,148,148,28,32),(1015,139,148,151,31,32),(1035,139,144,155,17,23),
        (1061,138,143,156,7,22),(1093,137,148,153,1,20),(1124,140,146,151,0,0),(1156,141,140,152,0,0)]
    rows=[neck]
    for k,(z,w,d,b,h,r) in enumerate(profiles):
        n=[16,20][k] if k<2 else 26
        row=[]
        for i in range(n):
            j=min(i,n-i)
            t=radians(angles[j]) if k>=2 else j*2*pi/n
            if k in range(3,7) and j==7:
                row.append(None);continue
            s=1 if i<=n//2 else -1
            f=cos(t);a=sin(t)
            x=a*w
            y=11+((d-11)*f**.78 if f>=0 else -(b+11)*(-f)**.92)
            zz=z
            if k==0:
                zz+=14*(1-f*f)
                y+=16*f*f if f<0 else 0
            if k==1:zz+=5*(1-f*f)
            if k>=2:
                if j<=6:
                    if k>=3 and k<=9:
                        y+=h*exp(-(x/r)**2) if r else 0
                        y+=exp(-((x-70)/38)**2)*[1,5,6,4,0,1,-4][k-3]
                    if k==11:zz+=[-11,-8,8,6,-1,-15,-64][j]+s*(5 if j>=2 else 1)
                    if j==6:
                        if k>=8:zz=[1051,1063,1077,1091][k-8]
                        if k in (2,7):y-=7
                if j==6 and k==11:zz=1092
                if j>=7:
                    if k>=7:zz=1030+(k-7)*(17+3*cos(4*t))
                    if k==11:zz+=14+3*sin(t*6)
            if j==8 and k in (2,3,4,5,6,7):
                x+=8
                y+=[28,8,-3,-3,8,28][k-2]
            if t>1.68:
                m=min(1,(t-1.68)*2.7)
                p=sin(10*t+sin(k*.94)+.6*s)
                dr=m*((15+p*12) if k in (2,3,6,7,10) else 3+p*6)
                x+=dr*a;y+=dr*f
                if k in (1,2,3,4,5):
                    x+=m*a*([14,19,16,10,3][k-1]+5*p)
                    y+=m*f*(12 if k in (1,2,3) else 4)
                zz+=m*((-29+10*p) if k in (1,2) else (-12+3*p))
            row.append(add((x*s,y,zz),'head'))
        rows.append(row)
    vals=[0,.062,.122,.209,.29,.35,.403,.464,.527,.626,.739,.859,1]
    for k in range(12):
        join('face',rows[k],rows[k+1],vals[k],vals[k+1],skip=[6,7,18,19] if 3<=k<=7 else [])
    for s,side in [(-1,'L'),(1,'R')]:
        root=[rows[k][6*s] for k in range(3,9)]+[rows[8][7*s]]+[rows[k][8*s] for k in range(8,2,-1)]+[rows[3][7*s]]
        # from bottom front, via top front, behind and down; rim folds back to bowl
        ears=[root]
        for cx,cy,dx,dy,h,n in [(158,17,32,38,47,10),(165,44,32,25,40,10),(159,55,19,15,24,8)]:
            def rim(t):
                a=t-1.05
                return (s*(cx-dx*cos(a)+5*sin(a)),cy+dy*cos(a),984+h*sin(a)+5*cos(a))
            ears.append(ring(n,rim,'head'))
        wrap('ear'+side,ears,[0,.30,.59,.82],cut=0)
        cap('ear'+side,ears[-1],add((s*161,43,985),'head'),.82,1,cut=0)
    locks=[rows[-1]]
    for k in range(3):
        row=[]
        for i in range(26):
            j=min(i,26-i);s=1 if i<14 else -1;t=radians(angles[j])*s
            x,y,z=V[rows[-1][i]]
            a=sin(t);f=cos(t)
            # rolled forelock, swept around the forehead
            zr=1164+37*f+17*a+6*sin(3*t)-12*max(0,-a)*max(0,f)
            rad=169+4*sin(5*t)
            dx=[-13+6*a,7,0][k] if j<=5 else 0
            if j<=5:
                drop=[[-16,-9,-5,-10,-15,-20],[-2,2,0,-4,-5,-8],[0]*6][k][j]
                zz=[z+drop,z+(zr-z)*.28,zr][k]
                u=[x+dx,x*1.08+dx,rad*a][k]
                v=[y+20,y+32,rad*f+8][k]
            elif j<=8:
                u=s*[[131,157,165],[165,189,189],[165,174,164]][k][j-6]
                v=[[91,49,-19],[98,29,-38],[79,32,-25]][k][j-6]
                zz=[[999,1034,1046],[1082,1067,1088],[1168+18*s,1153+16*s,1147+15*s]][k][j-6]
            else:
                rr=rad+[9+3*sin(t*9),4+3*sin(9*t),0][k]
                u=rr*a;v=rr*f
                zz=(1-(k+1)/3)*z+(k+1)/3*zr-2*(2-k)
            row.append(add((u,v,zz),'head'))
        locks.append(row)
    wrap('locks',locks,[0,.23,.6,1])
    return locks[-1]

def bonnet(base):
    # Brim doubles back over itself at a soft bound edge. Front rolls up.
    r=[base]
    for k,(w,d,h) in enumerate([(219,208,0),(251,234,4),(257,235,21),(239,222,32),(178,173,32),(172,165,62)]):
        def shape(t):
            a=sin(t);f=cos(t)
            wave=22*sin(3*t+.1)+10*sin(6*t-.1)
            dz=29*f+27*a
            zz=1176+dz+h+13*max(0,-a)*max(0,-f)+(28*f+19*a+1.13*wave+22*max(0,-f))*[.65,1,1,.94,.1,.08][k]
            return ((w+wave*.54-30*max(0,-a)**3)*a-4,d*f-3+wave*f*.48,zz)
        r.append(ring(20,shape,'head'))
    wrap('brim',r,[0,.201,.341,.439,.537,.836,1])
    # Turn the crown through the slouch; binormal stays across the fabric.
    r=[r[-1]]
    for k,(x,y,z,w,d,t,n) in enumerate([
            (-12,-6,1257,154,154,0,16),(-38,-14,1293,129,138,12,16),
            (-91,-27,1314.78921,93,125,50,14),(-168,-50,1304,75,106,100,12),
            (-223,-81,1269,66,83,132,10),(-266,-102,1215,53,59,155,10),
            (-292,-111,1141,24,29,174,8)]):
        def shape(a):
            u=sin(a)*w*(1+.039*sin(4*a+k));v=cos(a)*d
            if k in (1,2,3,4) and u<0:
                u*= [1,1,.38,.46,1][k]
            return x+u*cos(radians(t)),y+v,z+u*sin(radians(t))+v*.12
        r.append(ring(n,shape,'head'))
    wrap('crown',r,[0,.091,.249,.401,.55,.69,.84,1])
    r=[r[-1]]
    for k,(x,z,w,n) in enumerate([(-294,1126,44,9),(-297,1086,57,10),(-297,1047,43,9),(-294,1032,23,7)]):
        def pom(t):
            radius=w+3*sin(4*t+.8*k)
            return x-3-radius*sin(t),-112+radius*cos(t),z+4*sin(3*t-k)
        r.append(ring(n,pom,'head'))
    wrap('puff',r,[0,.2,.48,.76,.925])
    cap('puff',r[-1],add((-299,-112,1025),'head'),.925,1)

def staff():
    # Reference centreline incl. the slight backward lean, stationary on root.
    rows=[]
    for k,(x,y,z,r) in enumerate([(311,98,0,19),(308,96,35,19),(299,91,171,15),(302,87,277,19),
                                  (299,81,313,15),(300,75,539,17),(297,74,676,16),(304,72,716,21),
                                  (298,70,749,15),(290,69,911,17),(293,68,964,23),(304,67,991,21)]):
        rows.append(ring(6,lambda t:(x+r*sin(t+.16*k),y+r*cos(t+.16*k),z+(0 if k==0 else sin(t)*6)),'root'))
    wrap('stick',rows,[.016,.051,.18,.28,.32,.529,.65,.695,.74,.888,.938,.977])
    cap('stick',rows[0],add((311,98,0),'root'),.016,0)
    cap('stick',rows[-1],add((310,67,1005),'root'),.977,1)

def build(ar):
    neck=trunk();print('torso+limbs',len(V))
    base=head(neck);print('with head',len(V))
    # Broader, rounder skull and a full pad of cheek on either side.
    for i,(x,y,z) in enumerate(V):
        if W[i].get('head',0)>.9:
            side=exp(-((z-989)/53)**2-((abs(x)-95)/35)**2-((y-100)/55)**2)
            V[i]=(x*(1.059+.063*side),y+5*side,z)
    bonnet(base);staff()
    # Redistribute short edges without changing the loop count or landmarks.
    edges=set()
    for face in F:
        for i,j in zip(face,face[1:]+face[:1]):edges.add(tuple(sorted((i,j))))
    a,b=np.array(sorted(edges)).T
    co=np.array(V,float)
    for it in range(12):
        offset=co[b]-co[a]
        length=np.linalg.norm(offset,axis=1)
        delta=offset*np.clip(10.25/length-1,0,1)[:,None]*.45
        np.add.at(co,b,delta);np.add.at(co,a,-delta)
    V[:]=co.tolist()
    print('total',len(V),len(F),'height',max(p[2] for p in V))
    me=bpy.data.meshes.new('body')
    me.from_pydata([(x/1000,-y/1000,z/1000) for x,y,z in V],[],F)
    uv=me.uv_layers.new()
    values=[]
    for t,u in zip(T,U):
        x,y,xx,yy=boxes[t]
        values.extend(((x+s*(xx-x))/1024,1-(yy-v*(yy-y))/1024) for s,v in u)
    uv.data.foreach_set('uv',np.array(values,dtype='f').ravel())
    tags=me.attributes.new('cloth','INT','FACE')
    tags.data.foreach_set('value',np.array([list(boxes).index(t) for t in T],dtype='i'))
    bm=bmesh.new();bm.from_mesh(me)
    assert all(v.is_manifold for v in bm.verts)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    for f in bm.faces:f.smooth=True
    bm.to_mesh(me);bm.free();me.update()
    ob=bpy.data.objects.new('body',me)
    bpy.context.collection.objects.link(ob)
    for b in ar.data.bones:ob.vertex_groups.new(name=b.name)
    for i,w in enumerate(W):
        for bone,weight in w.items():
            if weight>.001:ob.vertex_groups[bone].add([i],weight,'REPLACE')
    import rig
    rig.bind(ob,ar)
    # Local harmonic relaxation over bend loops.
    edge=np.array([e.vertices[:] for e in me.edges])
    a,b=edge.T
    co=np.array(V)
    length=np.linalg.norm(co[a]-co[b],axis=1)
    d=1/(length+3)**1.75
    norm=np.bincount(a,d,len(V))+np.bincount(b,d,len(V))
    x,y,z=co.T
    S=np.clip((z-455)/140,0,1)*np.clip((870-z)/65,0,1)*np.clip((abs(x)-70)/55,0,1)*np.clip((338-abs(x))/52,0,1)
    S+=np.clip((z-310)/55,0,1)*np.clip((515-z)/50,0,1)*np.clip((175-abs(x))/40,0,1)
    weights=np.array([[w.get(g.name,0) for g in ob.vertex_groups] for w in W],dtype=float)
    for it in range(5):
        delta=np.zeros_like(weights)
        off=(weights[a]-weights[b])*d[:,None]
        np.add.at(delta,b,off);np.add.at(delta,a,-off)
        weights+=delta*(.66*S/norm)[:,None]
    for i in np.where(S>0)[0]:
        for j,w in enumerate(weights[i]):ob.vertex_groups[j].add([int(i)],float(w),'REPLACE')
    rig.weights(ob)
    return ob
