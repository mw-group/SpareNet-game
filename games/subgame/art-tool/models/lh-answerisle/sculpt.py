# All dimensions and joint centres here in mm. Ring index zero faces the camera.
from math import *
import numpy as np
from collections import Counter
V=[]; W=[]; F=[]; UV=[]; P=[]; tag=[]
def v(p,w):
    V.append(np.array(p,dtype=float))
    if type(w)==str:w={w:1}
    W.append({k:a for k,a in w.items() if a>0.00001})
    return len(V)-1
def blend(a,b,t):
    return {a:1-t,b:t}
def face(ids,attr,part):
    F.append(list(ids));UV.append([a[:2] for a in attr]);P.append([a[2:] for a in attr]);tag.append(part)
def ring(n,fn,w):
    return [v(fn(i,2*pi*i/n),w(i,2*pi*i/n) if callable(w) else w) for i in range(n)]
def quadrow(a,b,j,uv,part,skip=(),open=False):
    n=len(a)
    for i in range(n-int(open)):
        if i in skip:continue
        k=(i+1)%n
        face([a[i],a[k],b[k],b[i]],[uv(i,j),uv(i+1,j),uv(i+1,j+1),uv(i,j+1)],part)
def fan(a,b,j,uv,part):
    for i in range(len(a)):
        face([a[i],a[(i+1)%len(a)],b],[uv(i,j),uv(i+1,j),uv(i+.5,j+1)],part)
def stitch(a,b,j,uv,part):
    # change resolution while maintaining common angular parametrisation
    n=len(a);m=len(b)
    i=k=0
    while i<n or k<m:
        l=(i+1)*m;r=(k+1)*n
        faceids=[a[i%n]];attr=[uv(i,j)]
        if l<=r:
            faceids+=[a[(i+1)%n]];attr+=[uv(i+1,j)]
        if r<=l:
            faceids+=[b[(k+1)%m]];attr+=[uv((k+1)*n/m,j+1)]
        faceids+=[b[k%m]];attr+=[uv(k*n/m,j+1)]
        face(faceids,attr,part)
        i+=l<=r;k+=r<=l
def patch(rows,l,r,b,t):
    return ([rows[b][i%len(rows[b])] for i in range(l,r)] +
            [rows[j][r%len(rows[j])] for j in range(b,t)] +
            [rows[t][i%len(rows[t])] for i in range(r,l,-1)] +
            [rows[j][l%len(rows[j])] for j in range(t,b,-1)])
def arc(a,h):return copysign(abs(a)**h,a)
def body():
    # Curve of the skirt funnels into waist of breeches on the inside of the hem.
    # rx, ry, z, gathering depth, hip weight, atlas
    profile=[
        (210,160,479,0,.96,560),
        (253,197,465,10,.94,576),
        (280,235,485,26,.91,584),
        (272,226,515,27,.82,596),
        (245,202,558,19,.62,619),
        (220,184,621,11,.36,646),
        (208,177,681,3,.22,672),
        (214,176,734,1,.08,696),
        (222,171,787,0,0,717),
        (207,152,831,0,0,737),
        (176,129,851,0,0,751),
        (121,101,877,0,0,773),
        (92,79,889,0,0,782),
        (89,75,921,0,0,793)]
    rows=[]
    for j,(rx,ry,z,f,w,ay) in enumerate(profile):
        def coord(i,a):
            r=f*(cos(8*a+.45*sin(3*a)+.17*j)+.26*cos(5*a))
            zz=z+f*(.53*cos(8*a+.6*sin(3*a))+.12*sin(3*a))
            if j==10:zz-=10*cos(a)**4
            if j==9:zz-=10*sin(a)**4
            if j==7:zz-=12*sin(a)**4
            return ((rx+r-([7,11,19,19,17,24,24,12,0,0,0,0,0,0][j])*sin(a)**6)*sin(a),-(ry+r)*cos(a),zz)
        def weight(i,a):
            if j==13:return blend('chest','head',.42)
            if j==12:return blend('chest','head',.13)
            if j in [7,8,9,10] and abs(sin(a))>.88:
                return blend('chest','armR' if i<16 else 'armL',[.16,.27,.25,.11][j-7]*min(1,(abs(sin(a))-.87)*9))
            return blend('chest','hips',w)
        rows.append(ring(32,coord,weight))
    def uv(i,j):return (10+(i+16 if i<0 else i)*554/32,profile[j][-1],i/32,j)
    for j in range(len(rows)-1):
        skip=[6,7,8,9,22,23,24,25] if 7<=j<10 else []
        # cut at back
        quadrow(rows[j][16:]+rows[j][:16],rows[j+1][16:]+rows[j+1][:16],j,uv,'coat',skip)
    for side in (1,-1):
        l=side*8-2
        hole=patch(rows,l,l+4,7,10)
        if side<0:hole=[hole[(4-i)%14] for i in range(14)]
        arm(hole,side)
    pants(rows[0])
    head(rows[-1])
def pants(waist):
    rows=[waist]
    for j,(z,rx,ry,hip) in enumerate([(441,218,169,.81),(388,236,175,.61),(337,239,157,.46)]):
        def weight(i,a):
            w=(1-hip)*min(1,abs(sin(a))*3)
            if cos(a)>0:
                if i==0:return {'hips':hip+.03,'legR':(1-hip-.03)*.5,'legL':(1-hip-.03)*.5}
                w=1-hip
            return blend('hips','legR' if i<16 else 'legL',w)
        rows.append(ring(32,lambda i,a:(rx*sin(a),6-ry*cos(a)+[42,56,48][j]*max(0,cos(a)),z+([0,11,28][j])*cos(a)**4),weight))
    # saddle from fly to seat
    mid=[v((0,y,z),'hips') for y,z in [(-53,317),(0,305),(90,314)]]
    for side in (1,-1):
        bone='legR' if side>0 else 'legL'
        # join 16 outer + 4 saddle edges to 16 loops
        xoff=10 if side>0 else 258
        rr=[[r[(side*i)%32] for i in range(17)] for r in rows]
        ys=[1014,998,982,967,950,937,924,915,900,894,884,877,868,852,834,827,817,811,805]
        ys=[1014-(1014-y)*.865 for y in ys]
        def uv(i,j):return (xoff+25+i*185/16,ys[j],i/16,j)
        for j in range(3):quadrow(rr[j],rr[j+1],j,uv,'jeans',open=True)
        seam=rr[-1]+mid[::-1]
        # from thigh through roll, ankle, shoe vamp and rubber sole
        prof=[ # x,y,z, width,depth,weight,squareness
            (122,3,302,113,149,.63,.91),
            (123,0,264,106,125,.82,.92),
            (124,-4,227,96,105,.95,.95),
            (124,-4,219,105,112,1,.94),
            (125,-4,188,103,108,1,.94),
            (125,-3,182,87,93,1,.95),
            (126,-4,174,73,80,1,1),
            (127,-6,151,73,78,1,1),
            (128,-14,140,87,94,1,.9),
            (128,-32,119,98,119,1,.87),
            (129,-39,87,106,140,1,.84),
            (129,-39,48,109,145,1,.82),
            (129,-39,41,113,149,1,.8),
            (129,-39,12,112,147,1,.80),
            (129,-39,0,99,134,1,.82)]
        prev=seam[-2:]+seam[:-2]
        for j,(x,y,z,rx,ry,w,h) in enumerate(prof):
            def point(i,a):
                a-=pi/2
                xx=rx*arc(sin(a),h);yy=ry*arc(-cos(a),h)
                zz=z+([21,8,0][j] if j<3 else 0)*cos(a)**2
                if 2<=j<=5:zz+=5*sin(a+.3)+3*cos(a)
                if 8<=j<=10:zz-=max(0,cos(a))*[2,13,8][j-8]
                if j>7:xx-=.09*yy
                if j<3 and yy<0:yy*=[.74,.87,.95][j]
                return (side*(x+xx),y+yy,zz)
            r=ring(16,point,blend('hips',bone,w))
            def tuv(i,k):
                t=i/(20 if k==3 else 16)
                return (xoff+235*t,ys[k],t,k)
            if not j:
                # map outer edges exactly to preceding band, use space at sides for saddle
                def change(i,k):return (xoff+((i-2)*185/16+25 if k==3 else i/20*235),ys[k],i/20,k)
                stitch(prev,r,3,change,'jeans')
            else:quadrow(prev,r,3+j,tuv,'jeans')
            prev=r
        # sole fan mapped in separate space
        def flat(i,j):
            return (xoff+105+39*cos(i*pi/8)*(j==18),814+9*sin(i*pi/8)*(j==18),0,19)
        fan(prev,v((side*129,-39,0),bone),18,flat,'sole')
def arm(hole,side):
    bone='armR' if side>0 else 'armL'
    # sleeve frame. Start at inner arm, sweep from underside to front
    D=np.array([.585,-.065,-.8084]);D/=np.linalg.norm(D)
    B=np.array([.81,0,.586]);B/=np.linalg.norm(B)
    C=np.cross(B,D)
    base=np.array([220,0,800])
    def put(t,u,y):
        # slight wrist turnout
        tw=min(1,max(0,(t-248)/95))*-.49
        return (base+t*D+min(1,(t/294)**1.3)*np.array([11,-36,-17])+(u*cos(tw)-y*sin(tw))*B+(y*cos(tw)+u*sin(tw))*C)*[side,1,1]
    profile=[(51,82,94,.44,586),(87,88,88,.72,608),(147,90,87,.96,640),(215,99,94,1,671),
             (249,96,91,1,688),(276,80,78,1,701),(287,74,71,1,710),
             (310,72,68,1,722),(317,56,54,1,731)]
    # hole order underarm -> back -> top -> front
    prev=hole[-2:]+hole[:-2]
    x0=578 if side>0 else 802
    def uv(i,j):return (x0+211*i/14,560 if j==0 else profile[j-1][-1]+(j-1)*4,i/14,j)
    for j,(t,rx,ry,w,ay) in enumerate(profile):
        def xyz(i,a):
            a+=2*pi*(-4)/14
            r=(2+4*exp(-((t-248)/54)**2))*cos(a*6+.02*t)
            u=-(rx+r)*cos(a)-max(0,-cos(a))*12*exp(-((t-206)/107)**2)+[22,20,9,5,6,5,4,2,0][j]+[25,20,13,10,12,9,10,6,0][j]*cos(a);y=(ry+r)*sin(a)*(.92+.08*max(0,(t-250)/67))
            p=put(t,u,y)
            if j<2:
                p=p*(.57+.25*j)+V[prev[i]]*(.43-.25*j)
                p[2]+=(18-10*j)*(-cos(a))
            return p
        r=ring(14,xyz,blend('chest',bone,w))
        quadrow(prev,r,j,uv,'sleeve')
        prev=r
    # palm and four softly bent fingers, separate opposing thumb
    hand(prev,put,bone,side)
def hand(wrist,put,bone,side):
    x0=506 if side>0 else 687
    rows=[wrist]
    for j,(t,rx,ry) in enumerate([(332,50,54),(362,53,69),(393,46,71)]):
        def pt(i,a):
            a-=2*pi*4/14
            return put(t-6*cos(a),-rx*arc(cos(a),.73)-j*4,ry*arc(sin(a),.76))
        r=ring(14,pt,bone)
        rows.append(r)
    def uv(i,j):return (x0+i*168/14,805+j*21,i/14,j)
    # thumb carved from front
    for j in range(3):quadrow(rows[j],rows[j+1],j,uv,'palm',[0,1] if j in [1,2] else [])
    prev=patch(rows,0,2,1,3)
    for j,(t,y,u,r) in enumerate([(357,-85,-13,25),(379,-104,-25,23),(396,-107,-33,16)]):
        def point(i,a):
            a=-a-.255*pi
            return put(t+(.95-.22*j)*r*sin(a)+.12*r*cos(a),u+1.18*r*cos(a),y+(.35+.24*j)*r*sin(a))
        nex=ring(8,point,bone)
        def uvthumb(i,k):return (x0+11+145*i/8,877+12*k,i/8,k)
        quadrow(prev,nex,j,uvthumb,'finger')
        prev=nex
    fan(prev,v(put(405,-37,-104),bone),3,uvthumb,'finger')
    # re-space palm perimeter, web the fingers
    edge=rows[-1]
    # index 4 inner (-u), 11 outer(+u). start i0 near front, i8 near back.
    # front = 0,1, back=7,8. Inner boundary 1..7, outer 8..14
    # cut into 4 fingers across palm, one intermediate point between each
    for i in range(7):
        y=[-63,-49,-32,0,32,49,63][i]
        for k,sign in [((1+i)%14,-1),((14-i)%14,1)]:
            V[edge[k]]=put(391+5*sign-abs(y)*.10,-11+sign*(28 if i in (0,6) else 39),y)
    # ease the web across the metacarpals
    for k in [0,1,2]:
        V[edge[k]]=.71*V[edge[k]]+.29*(V[edge[(k-1)%14]]+V[edge[k+1]])*.5
    idx=[0,2,3,4,6]
    # strips of pentagons/hexagons along hand rim
    div=[None]+[v(put(391,-12,y),bone) for y in (-32,0,32)]+[None]
    for k,(f,g) in enumerate(zip(idx,idx[1:])):
        path=[edge[i+1] for i in range(f,g+1)]+([div[k+1]] if k<3 else [])+[edge[(14-i)%14] for i in range(g,f-1,-1)]+([div[k]] if k else [])
        y0=[-50,-16,16,50][k];length=[46,55,49,35][k]
        def uvf(i,j):return (x0+k*44+36*i/len(path),936+j*25,i/len(path),j)
        prev=path
        for j in range(2):
            def pt(i,a):
                if k==0:a-=.20
                if k==3:a-=.60
                else:
                    if k>0:a-=.52
                return put(393+length*(.35+.51*j)+6*(-cos(a)),-14-j*9-(31-10*j)*cos(a),y0+(15-3*j)*sin(a))
            r=ring(len(path),pt,bone)
            quadrow(prev,r,j,uvf,'finger')
            prev=r
        fan(prev,v(put(394+length,-28,y0),bone),2,uvf,'finger')
def head(neck):
    # Each course follows the cheek up to the hairline and sweeps around the bob.
    # z, rx, ry, hair rx, depth, z, ridge, tex y
    pr=[(921,89,75,88,75,921,0,10),
        (936,154,176,220,226,930,5,25),
        (963,215,241,302,303,937,13,43),
        (1008,267,288,357,357,965,21,66),
        (1060,295,308,391,386,1006,22,95),
        (1113,306,317,403,393,1059,21,121),
        (1152,306,320,403,393,1114,20,143),
        (1190,303,320,397,390,1173,16,163),
        (1249,301,314,380,383,1237,14,195),
        (1302,301,300,359,367,1300,12,225),
        (1341,300,295,354,355,1326,12,244),
        (1351,322,328,348,350,1342,11,255),
        (1373,331,343,344,347,1353,10,266),
        (1406,331,345,336,341,1365,8,279),
        (1439,319,335,325,330,1375,7,290),
        (1464,302,313,314,320,1384,5,303),
        (1489,286,293,303,306,1393,3,319)]
    def coords(i,a):
        k=min(i,40-i)
        sign=1 if i<=20 else -1
        z,rx,ry,hx,hy,hz,g,y=pr[j]
        if k<=7:
            q=k*pi/18
            # broad cheek plane and curved fringe
            x=rx*sin(q)
            yy=-ry*cos(q)-10+(.05*ry if j==1 else 0)
            if j>=8:
                lobe=sin(k*pi/7)**.66
                zz=[0,23,51,48,44,35,21,10,0][j-8]
                z-=zz*lobe
                if j>9:
                    z+= [12,23,32,32,26,13,0][j-10]*exp(-k*k/1.1)
                    yy+= [0,26,34,34,22,11,4][j-10]*exp(-k*k/1.4)
                if j>=12:
                    h=(j-12)/4
                    z=(1-h)*z+h*(1445-.18*(yy-20))
            if k>5:
                kf=(k-5)/2
                z+=(hz-z)*kf*(.36 if j<=9 else .46)
                if j>9: z+=kf*7
                if j<10:yy-=15*sin((j-1)*pi/9)
            if j in (4,5,6):
                yy-=9*exp(-((k-4)/2)**2)
            if j in (7,8) and k in (2,3):yy+=6
            if j in (12,13,14,15) and k<6:
                yy+=[5,0,-5,-4][j-12]
            return (sign*x,yy,z)
        if k==8:
            return(sign*(.64*rx+.36*hx),-82-(13 if j>8 else 0),.31*z+.69*hz)
        # ridges curl under the nape
        q=(20-k)*pi/22
        phase=(k-9)*pi*2/3.65
        wave=g*(.90*cos(phase-2.3)+.15*cos(phase*2-2))
        bend=(.12*sin((j-5)*.53)-.06)*sin(q)
        t=q+bend
        xx=(hx+wave)*sin(t)
        yy=20+(hy+wave)*cos(t)
        if k==9:yy=-10-46*sin((j-1)*pi/14)
        if k in (9,10):xx-=22*exp(-((j-5)/2.8)**2)
        if k==10:yy=22+22*sin((j-4)*.6)
        if k==11:yy=max(yy,79)
        if j==1 and k in (9,10,11):yy+=13
        if j>9:hz=1298+(j-9)/7*(1431-.18*(yy-20)-1298)
        if j<8:
            hz-=g*(.40*cos(phase-2.3)+.65)
            if k in (9,10,11):
                xx+=[0,4,19,48,9,-6,-9,-9][j]
                hz+= [0,24,28,31,12,0,0,0][j]
        if j<6:
            hz-=(13+20*cos((k-10)*pi*.55))*sin(pi*j/6)
            if k==10 and j==3:xx+=22;hz+=17
            if k==9 and j==3:xx+=10;hz+=16
        if k>=11:
            # scallop the hair volume into grouped locks
            hz+=8*sin(phase-2.2)*exp(-((j-3)/2.1)**2)
            yy-=13*exp(-((j-5)/2.5)**2)*sin(phase-1.9)*cos(t)
        return (sign*xx,yy,hz)
    rows=[neck]
    for j in range(1,len(pr)):
        rows.append(ring(40,coords,blend('chest','head',.89) if j==1 else 'head'))
    # ease the outline where the side locks curve out into the back
    old=np.array(V)
    for j in range(1,9):
        for k in range(9,21):
            for side in [1,-1]:
                i=rows[j][side*k]
                near=[rows[j][(side*k+d)%40] for d in (-1,1)]
                V[i]=.79*old[i]+.21*old[near].mean(0)
                if j>=2:
                    near=[rows[j+d][side*k] for d in (-1,1)]
                    V[i]=.81*V[i]+.19*old[near].mean(0)
    for side in [1,-1]:
        for k in [9,11]:
            V[rows[3][k*side]][0]-=side*22
        for k in [9,10,11]:
            V[rows[4][k*side]][0]-=side*16
            V[rows[4][k*side]][2]+=20
    def uv(i,j):
        f=i-20
        x=512+copysign(34*min(abs(f),7)+max(0,abs(f)-7)*268/13,f)
        return(x,pr[j][-1],f,j)
    for j in range(len(pr)-1):
        prev=rows[j];nex=rows[j+1]
        prev=prev[len(prev)//2:]+prev[:len(prev)//2]
        nex=nex[20:]+nex[:20]
        if not j:
            stitch(prev,nex,0,lambda i,j:uv(i*1.25,j),'head')
            continue
        skip=([19,20] if 5<=j<7 else [])+([11,12,27,28] if 4<=j<7 else [])
        if 2<=j<4:skip+=[9,10,29,30]
        quadrow(prev,nex,j,uv,'head',skip)
    # small integrated nose
    prev=patch(rows,-1,1,5,7)
    def uvn(i,j):
        a=i*pi/4-3*pi/4
        if j==0:
            u,v=uv(20+round(1.1*cos(a)),6+round(1.1*sin(a)))[:2]
            return u,v,cos(a),j
        return (512+(30,19,11,0)[j]*cos(a),142+(19,14,9,0)[j]*sin(a),cos(a),j)
    for j in range(2):
        r=ring(8,lambda i,a: ((41-12*j)*cos(a-3*pi/4),-340-19*j-4*j*cos(2*a),1146-3*j+(32-11*j)*sin(a-3*pi/4)),'head')
        quadrow(prev,r,j,uvn,'nose')
        prev=r
    fan(prev,v((0,-366,1144),'head'),2,uvn,'nose')
    for side in (1,-1):
        # small ears
        prev=patch(rows,side*8-1,side*8+1,4,7)
        ew=blend("head","armR" if side==1 else "armL",.060)
        if side<0:prev=[prev[(2-i)%10] for i in range(10)]
        def uvEar(i,j):
            a=i*pi/5-2.2
            if j==0:
                u,v=uv(20+side*(8+[-1,0,1,1,1,1,0,-1,-1,-1][i%10]),[4,4,4,5,6,7,7,7,6,5][i%10])[:2]
                return u,v,side*(8+[-1,0,1,1,1,1,0,-1,-1,-1][i%10]),[4,4,4,5,6,7,7,7,6,5][i%10]
            return (512+side*(258+(18,13,9,0)[j]*cos(a)),129+(31,24,17,0)[j]*sin(a),side*(8+.57*cos(a)*(3-j)*.5),5.5+.96*sin(a)*(3-j)*.5)
        for j in range(2):
            def ear(i,a):
                a-=2.2
                return(side*(321+8*j+(39-j*14)*cos(a)), -112-19*j+13*cos(a),1116+(52-18*j)*sin(a)+5*cos(a))
            r=ring(10,ear,ew)
            quadrow(prev,r,j,uvEar,'ear')
            prev=r
        fan(prev,v((side*324,-110,1116),ew),2,uvEar,'ear')
    for jj in range(1,10):
        for kk in range(7,14):
            a=.095*exp(-((jj-4)/3.5)**2-((kk-9.5)/2.6)**2)
            if 7<=kk<=9 and 4<=jj<=7:a=.060
            for side in (-1,1):
                W[rows[jj][kk*side]]=blend('head','armR' if side==1 else 'armL',a)
    # two curled-under, flicked-outside locks
    for side in [1,-1]:
        prev=patch(rows,side*10-1,side*10+1,2,4)
        if side<0:prev=[prev[(2-i)%8] for i in range(8)]
        def curluv(i,j):
            a=i*pi/4-.75*pi
            if j==0:
                k=round(1.1*cos(a))
                t=round(1.1*sin(a))
                return uv(20+side*(10+k),3+t)
            k=10+[0,.65,.28,0][j]*cos(a)
            t=3+[0,.62,.3,0][j]*sin(a)
            return (512+side*(238+(k-7)*268/13),66+t*23-69,side*k,t)
        for j in (1,2):
            def pt(i,a):
                a-=.75*pi
                return (side*([0,369,413][j]-[0,6,15][j]*sin(a)),[0,59,54][j]+[0,68,39][j]*cos(a),[0,956,982][j]+[0,32,19][j]*sin(a))
            r=ring(8 if j==1 else 4,pt,blend('head','armR' if side>0 else 'armL',.08))
            stitch(prev,r,j-1,curluv,'head')
            prev=r
        fan(prev,v((side*434,37,1019),blend('head','armR' if side>0 else 'armL',.08)),2,lambda i,j:curluv(2*i,j),'head')
    hat(rows[-1])
def hat(hair):
    # crown, turned straw edge, and grosgrain
    def coord(i,a):
        rad,z,_,n=prof[j]
        flex=.5*cos(5*a+.3)+.5*sin(3*a+.6)
        m=max(0,(rad-320)/155)
        r=rad+m*5*flex
        y=20-r*cos(a)
        return (r*sin(a),y,z-.18*(y-20)+m*13*flex)
    prof=[(0,0,332,40),(461,1437,379,40),(474,1444,383,40),
          (473,1462,390,40),(462,1468,394,40),(390,1477,416,40),(324,1482,437,40),
          (319,1491,442,40),(307,1540,462,40),(288,1578,479,40),(249,1605,493,40),
          (187,1629.8,511,20),(107,1644.8,528,20),(0,1660,547,1)]
    rows=[hair]
    for j in range(1,len(prof)-1):rows.append(ring(prof[j][-1],coord,'head'))
    def uv(i,j):return(10+1004*i/40,prof[j][2],i/40,j)
    for j in range(len(rows)-1):
        a,b=rows[j:j+2]
        if len(a)!=len(b):stitch(a,b,j,uv,'hat')
        else:quadrow(a,b,j,lambda i,j:uv(i*40/len(a),j),'hat',skip=range(19,21) if j==7 else [])
    fan(rows[-1],v((0,20,1660),'head'),len(rows)-1,lambda i,j:uv(i*2,j),'hat')
    bow(patch(rows,19,21,7,8))
def bow(base):
    # back bow grows out of the band. bridge to two flared loops
    # bottom right, centre, left, then up and back
    a=[v((x,395,1453),'head') for x in (37,0,-37)]+[v((x,388,1531),'head') for x in (-40,0,40)]
    def uv(i,j):return(872+i*23,788+j*26,i/6,j)
    for i in [0,1,3,4]:
        face([base[i],base[(i+1)%6],a[(i+1)%6],a[i]],[uv(i,0),uv(i+1,0),uv(i+1,1),uv(i,1)],'knot')
    for i in (0,1):
        face([a[i],a[i+1],a[4-i],a[5-i]],[(872+70*k,826+26*h,k/2,h+2) for k,h in ((i,0),(i+1,0),(i+1,1),(i,1))],'knot')
    for side in (1,-1):
        k=0 if side==1 else 2
        prev=[base[k],a[k],a[5-k],base[5-k]]
        for j,(x,y,z,d,h) in enumerate([(63,370,1490,18,31),(136,350,1504,24,46),(175,329,1512,27,53),(188,320,1515,16,46)]):
            def p(i,t):return (side*(x+sin(t-pi*.75)*4+.28*d*cos(t-pi*.75)),y+d*cos(t-pi*.75)*1.22,z+h*sin(t-pi*.75)*1.24)
            r=ring(8,p,'head')
            def loop(i,j):return (871+142*i/8,(862 if side==1 else 943)+14*j,i/8,j)
            if not j:stitch(prev,r,0,lambda i,j:loop(2*i,j),'bow')
            else:quadrow(prev,r,j,loop,'bow')
            prev=r
        fan(prev,v((side*182,316,1515),'head'),4,loop,'bow')
