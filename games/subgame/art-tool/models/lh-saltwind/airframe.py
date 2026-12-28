"""Lofted airframe. All coordinates in Blender metres. The atlas is in pixels."""
import math
from math import sin,cos,pi
import numpy as np
def build():
    verts=[]
    faces=[]
    vi={}
    def pt(*p):
        k=tuple(round(float(a),6) for a in p)
        if k not in vi:
            vi[k]=len(verts)
            verts.append(k)
        return vi[k]
    def face(kind,vs,uv):
        assert len(set(vs))==len(vs)
        faces.append((kind,list(vs),uv))
    def bridge(kind,A,B,ta,tb):
        assert len(A)==len(B)
        for j in range(len(A)-1):
            face(kind,[A[j],A[j+1],B[j+1],B[j]],[ta[j],ta[j+1],tb[j+1],tb[j]])
    def cap(kind,A,uv):
        face(kind,A,uv)
    # Airfoil stations, chord fractions and heights. Index 0 is the leading edge.
    chord=[0,.016,.061,.166,.316,.51,.713,.88,.975,1,.987,.89,.75,.595,.44,.285,.15,.054]
    thick=[0,.064,.114,.158,.169,.148,.109,.067,.033,.002,-.028,-.043,-.06,-.079,-.093,-.098,-.091,-.067]
    # Coordinates at the cabin saddle coincide with the first airfoil rings
    LE=-.977
    def root(k):
        return LE+1.54*chord[k]
    # longitudinal, half beam, keel, widest waterline, crown, cabin fullness
    S=[
        (-2.465,.401,-.528,-.165,.219,0),
        (-2.40,.453,-.565,-.158,.265,0),
        (-2.245,.510,-.610,-.147,.31,0),
        (-1.99,.547,-.652,-.138,.347,.05),
        (-1.77,.57,-.674,-.121,.365,.10),
        (-1.55,.594,-.703,-.10,.382,.19),
        (-1.405,.613,-.722,-.08,.405,.37),
        (-1.306,.624,-.734,-.07,.488,.54),
        (-1.125,.641,-.747,-.055,.708,.83),
        (root(17),.651,-.755,-.042,.883,1),
        (root(16),.66,-.764,-.03,.87,1),
        (root(15),.663,-.766,-.018,.87,1),
        (root(14),.66,-.756,-.003,.87,1),
        (root(13),.651,-.733,.015,.87,1),
        (root(12),.641,-.706,.04,.87,1),
        (root(11),.625,-.669,.072,.87,1),
        (root(10),.61,-.632,.101,.88,1),
        (.733,.586,-.575,.128,.827,.99),
        (.96,.55,-.496,.145,.761,.95),
        (1.167,.514,-.425,.161,.70,.80),
        (1.46,.46,-.332,.18,.646,.52),
        (1.85,.39,-.218,.205,.601,.29),
        (2.38,.303,-.078,.235,.555,.17),
        (2.75,.248,.009,.261,.532,.10),
        (3.035,.211,.068,.31,.517,.03),
        (3.25,.189,.114,.335,.501,0),
        (3.53,.166,.155,.347,.486,0),
        (3.787,.146,.189,.355,.472,0),
        (4.015,.121,.222,.36,.452,0),
        (4.102,.098,.254,.358,.435,0),
        (4.158,.058,.292,.352,.41,0)
    ]
    body={}
    def b(s,j,i): return body[s,j,i]
    def wing(x,k):
        # A little washout, dihedral, swept leading edge and rounded caps
        X=[0,.54,.67,.88,2.65,3.96,4.55,4.78,4.965,5.106,5.175,5.197]
        edge,length,base,scale=np.array([np.interp(abs(x),X,p) for p in (
          [LE,LE,-.968,-.963,-.94,-.904,-.87,-.827,-.764,-.674,-.617,-.593],
          [1.54,1.54,1.52,1.505,1.424,1.34,1.26,1.19,1.074,.87,.68,.548],
          [.953,.953,.972,.979,1.046,1.109,1.132,1.133,1.126,1.102,1.07,1.039],
          [1,1,.993,.985,.91,.845,.791,.75,.675,.59,.495,.42])])
        yy=edge+length*chord[k]
        zz=base+scale*thick[k]+(.002-abs(x)*.007)*chord[k]
        if abs(x) in (2.504,2.734) and k in (11,12,13,14):
            yy={14:-.441,13:-.239,12:.181,11:.377}[k]
            x=math.copysign(2.563 if abs(x)<2.61 else 2.675,x)
        if abs(x)==5.197 and k in (3,4,5,13,14,15):
            yy=[-.51,-.45,-.39][(k if k<=5 else 18-k)-3]
            zz=1.045+{3:.038,4:.055,5:.038,13:-.035,14:-.055,15:-.035}[k]
        return pt(x,yy,zz)
    for s in (-1,1):
        for j,(y,w,bot,side,top,f) in enumerate(S):
            for i in range(13):
                a=i*pi/12
                r=sin(a)*(1-f)+f*[0,.284,.54,.756,.905,.986,1,.998,.972,.926,.84,.50,0][i]
                h=-cos(a)*(1-f)+f*[-1,-.969,-.881,-.722,-.508,-.277,0,.271,.558,.81,.988,.997,1][i]
                # Windscreen leans back over the panel; round the corners in plan
                dy={6:.08,7:.124,8:.111,9:.018}.get(j,0)*[0,0,0,0,0,0,0,.27,.72,1,.73,.21,0][i]
                z=side+h*((side-bot) if i<6 else (top-side))
                x=s*w*r
                if 9<=j<=16 and i==10:
                    idx=wing(s*.54,26-j)
                elif j in (9,16) and i>10:
                    idx=wing(s*(.295 if i==11 else 0),26-j)
                else:
                    if 24<=j<=28:
                        z=[bot,bot+(side-bot)*.055,bot+(side-bot)*.175,bot+(side-bot)*.36,
                            bot+(side-bot)*.59,side-.056,side,side+.061,side+.095,
                            side+.126,side+.151,top-.007,top][i]
                        if j==24: z=[z, z, z, z, z, .263,.344,.419,.461,.49,.508,top-.002,top][i]
                        if j>=27:
                            z=side+(z-side)*([.86,.68][j-27] if i>6 and i<11 else 1)
                        if i==9:z=top-.029
                        if i==8:z=top-.044
                        if i>=10: z=top-[.016,.004,0][i-10]
                    if i in (4,5) and 10<=j<=15:
                        mid=j in (11,14)
                        yc=-.21 if j<=12 else .105
                        dy=yc-y+[0,-.112,0,.112][(j-10)%3+1]
                        z=(-.339 if j<=12 else -.294)+(1 if i==5 else -1)*(.082 if mid else .047)
                        x=s*((.644 if i==5 else .614)-.011*(j>12)+.009*mid)
                    if 12<=j<=14 and 1<=i<=3:
                        t=(j-13)*pi/4
                        dx=(i-2)*cos(t)*.137
                        dy=-.03-y+(j-13)*(.157 if i==2 else .113)
                        x=s*(.367+dx)
                        z=-.653+dx*.625+.019*(i!=2)+.015*(j-13)
                    if 3<=j<=5 and i<=1:
                        dy=-1.765-y+(j-4)*(.126 if i else .177)
                        x=s*i*(.116 if j!=4 else .153)
                        z+=.015*i
                    idx=pt(x,y+dy,z)
                body[s,j,i]=idx
    # Leave actual openings for each appendage
    cuts=[(9,16,10,12),(24,28,5,7),(22,28,10,12),
          (10,12,4,5),(13,15,4,5),(12,14,1,3),(3,5,0,1)]
    for s in (-1,1):
        def buv(j,i):
            y=S[j][0]
            u=np.interp(y,[-2.465,-1.405,-.89,1.167,2.75,4.158],[7,141,243,519,671,799])
            v=np.interp(i,[0,3,6,9,12],[0,54,123,203,269])
            return u,(282 if s==1 else 563)+v
        for j in range(len(S)-1):
            for i in range(12):
                if any(j0<=j<j1 and i0<=i<i1 for j0,j1,i0,i1 in cuts):continue
                corners=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
                face('body',[b(s,*t) for t in corners],[buv(*t) for t in corners])
    def path(j):return [b(1,j,i) for i in range(12)]+[b(-1,j,i) for i in range(12,0,-1)]
    def disk(r,a,u,v):return u+r*sin(a),v-r*cos(a)
    cap('body',path(30),[disk(14,i*pi/12,995,994) for i in range(24)])
    # Rounded cowl lip turning into the propeller mounting recess
    prev=path(0)
    rad=92
    for y,rx,rz,r in [(-2.508,.357,.339,82),(-2.527,.302,.298,69),(-2.533,.238,.237,56),
                        (-2.519,.205,.205,48),(-2.548,.19,.19,43),(-2.614,.155,.155,35),
                        (-2.67,.046,.046,10)]:
        ring=[pt(rx*sin(i*pi/12),y,-.17-rz*cos(i*pi/12)) for i in range(24)]
        def duv(q):return [disk(q,i*pi/12,916,377) for i in range(25)]
        bridge('nose',prev+prev[:1],ring+ring[:1],duv(rad),duv(r))
        prev=ring
        rad=r
    cap('nose',prev,duv(rad)[:-1])
    # main wing
    stations=[0,.295,.54,.67,.88,2.504,2.734,3.54,4.06,4.55,4.78,4.965,5.106,5.175,5.197]
    for s in (-1,1):
        def w(i,k):return wing(s*stations[i],k%18)
        def wuv(i,k):
            u=512+s*np.interp(stations[i],[0,4.55,4.965,5.106,5.175,5.197],[0,430,471,486,496,505])
            if k<=9:return u,np.interp(k,range(10),[7,14,24,40,61,87,114,137,150,156])
            return u,np.interp(k,range(10,19),[264,254,241,225,210,194,182,174,168])
        for i in range(len(stations)-1):
            for k in range(18):
                if i<2 and 10<=k<17:continue
                if i==5 and k in (11,13):continue
                corners=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]
                def ww(l,t):
                    if k>=9 and t==9:return wuv(l,t)[0],270
                    if k<9 and t==9:return wuv(l,t)
                    return wuv(l,t)
                face('wing',[w(*t) for t in corners],[ww(*t) for t in corners])
        # Close outboard profile. Coloured glass takes the place of the central part of the rib
        def we(k):return w(len(stations)-1,k)
        def euv(k):
            x,y,z=verts[we(k)]
            return (627 if s==1 else 732)+(y+.593)*161,981+(z-1.039)*180
        for k in range(9):
            if k in (3,4):continue
            idxs=[k,k+1,17-k,(18-k)%18]
            idxs=list(dict.fromkeys(idxs))
            face('wing',[we(k) for k in idxs],[euv(k) for k in idxs])
        A=[we(k) for k in [3,4,5,13,14,15]]
        u,v= (859 if s==1 else 926),982
        def luv(r):
            return [(u-r*sin(i*pi/3),v+r*cos(i*pi/3)) for i in range(6)]
        for dx,sy,sz,r1,r2 in [(5.23,.059,.051,29,21),(5.252,.039,.030,21,13)]:
            B=[pt(s*dx,-.45+sy*sin((i-1)*pi/3),1.045+sz*cos((i-1)*pi/3)) for i in range(6)]
            bridge('light',A+A[:1],B+B[:1],luv(r1)+luv(r1)[:1],luv(r2)+luv(r2)[:1])
            A=B
        cap('light',B,luv(13))
    def cutring(s,j1,j2,i1,i2):
        return ([b(s,j,i2) for j in range(j1,j2)]+[b(s,j2,i) for i in range(i2,i1,-1)]+
            [b(s,j,i1) for j in range(j2,j1,-1)]+[b(s,j1,i) for i in range(i1,i2)])
    # Horizontal stabilisers
    for s in (-1,1):
        A=cutring(s,24,28,5,7)
        A=A[-1:]+A[:-1]
        tail=[A]
        for x,y,c,z,height in [
            (.265,3.069,.989,.357,.078),(.94,3.236,.836,.385,.066),
            (1.254,3.292,.77,.398,.063),(1.413,3.337,.69,.402,.057),
            (1.534,3.412,.564,.406,.052),(1.602,3.504,.38,.41,.047),(1.623,3.576,.233,.412,.036)]:
            tail.append([pt(s*x,y+c*t,z+height*h) for t,h in zip(
                [0,.049,.225,.53,.825,.972,1,.965,.826,.53,.225,.049],
                [0,.579,1,.936,.67,.427,.018,-.416,-.52,-.71,-.84,-.56])])
        for top in [1,0]:
            def tuv(i,k):
                return (165 if top else 476)+s*[7,18,76,104,120,135,148,158][i]*(1 if top else .88),844+[0,10,25,46,65,79,88][k]
            for i in range(len(tail)-1):
                col=lambda l:[tail[l][k if top else -k] for k in range(7)]
                uv=lambda l:[tuv(l,k) for k in range(7)]
                bridge('tail',col(i),col(i+1),uv(i),uv(i+1))
        def tipuv(k):
            x,y,z=verts[tail[-1][k]]
            return 471+(y-3.57)*226,(1002 if s==1 else 960)+(z-.412)*271
        for k in range(6):
            js=list(dict.fromkeys([k,k+1,11-k,(12-k)%12]))
            face('tail',[tail[-1][i] for i in js],[tipuv(i) for i in js])
    # Fin springs from an opening along the dorsal spine. Rounded swept cap.
    fin=[]
    for s in (-1,1):
        A=[b(s,22,12),b(s,22,11)]+[b(s,j,10) for j in range(22,29)]+[b(s,28,11),b(s,28,12)]
        rows=[A]
        for z,le,te,h in [(.583,2.591,4.116,.107),(.665,2.843,4.16,.097),(.84,3.057,4.197,.091),
               (1.22,3.316,4.25,.08),(1.422,3.461,4.277,.072),(1.541,3.583,4.267,.063),
               (1.613,3.726,4.193,.05),(1.642,3.857,4.096,.032)]:
            rows.append([pt(s*h*x,le+(te-le)*f,z) for f,x in zip(
              [0,.034,.115,.24,.42,.6,.766,.891,.966,.99,1],
              [0,.634,.895,1,.961,.835,.674,.542,.422,.265,0])])
        def fuv(i,k):
            y=verts[rows[i][k]][1]
            return 817+np.interp(k,range(11),[0,10,24,49,79,111,140,165,183,192,200]),(485 if s==1 else 664)+[0,16,31,53,98,122,139,154,165][i]
        for i in range(len(rows)-1):
            bridge('fin',rows[i],rows[i+1],[fuv(i,k) for k in range(11)],[fuv(i+1,k) for k in range(11)])
        fin.append(rows[-1])
    for k in range(10):
        ids=list(dict.fromkeys([fin[0][k],fin[0][k+1],fin[1][k+1],fin[1][k]]))
        cap('fin',ids,[(397+(verts[q][1]-3.85)*212,982+verts[q][0]*295) for q in ids])
    # Paired streamlined cabane braces and the undercarriage are lofts on the actual skin
    def strip(kind,rows,U,V,width,height,steps):
        n=len(rows[0])
        def uv(i):return [(U+steps[i]*width,V+height*k/n) for k in range(n+1)]
        for i in range(len(rows)-1):
            bridge(kind,rows[i]+rows[i][:1],rows[i+1]+rows[i+1][:1],uv(i),uv(i+1))
    for s in (-1,1):
        for l,(j,k,yl,yh) in enumerate([(10,13,-.21,-.34),(13,11,.105,.279)]):
            A=cutring(s,j,j+2,4,5)
            # Leading, middle, trailing on high side, reversed on underside.
            B=[wing(s*stations[i],t) for i,t in [(5,k+1),(5,k),(6,k),(6,k+1)]]
            # Aperture is a quad. Add two mid points along chord to get a 6-sided socket
            for e,g in [(5,0),(6,2)]:
                a=wing(s*stations[e],k)
                c=wing(s*stations[e],k+1)
                d=pt(*np.mean([verts[a],verts[c]],axis=0))
                for nm,ids,uv in faces:
                    if a in ids and c in ids:
                        ii=ids.index(a)
                        if ids[(ii+1)%len(ids)]!=c:ii=ids.index(c)
                        uu=(np.array(uv[ii])+uv[(ii+1)%len(ids)])*.5
                        ids.insert(ii+1,d)
                        uv.insert(ii+1,tuple(uu))
                if e==5:B.insert(1,d)
                else:B.insert(4,d)
            rows=[A]
            for t,r in [(.034,1.206),(.074,1),(.882,.96),(.935,1.16)]:
                x=.643+1.976*t
                y=yl+(yh-yl)*t
                z=(-.339 if l==0 else -.294)*(1-t)+(.951 if l==0 else .969)*t
                rows.append([pt(s*(x-.024*a*r),y+.069*d*r,z+.038*a*r) for a,d in
                    [(.58,-.92),(1,-.16),(.39,.88),(-.39,.88),(-1,-.16),(-.58,-.92)]])
            rows.append(B)
            strip('brace',rows,(628 if s==1 else 828),844+l*50,187,37,[0,.084,.142,.86,.92,1])
        # Main leg fairing, angled then turning down beside the wheel.
        A=cutring(s,12,14,1,3)
        rows=[A]
        for x,y,z,r,ch,tilt in [(.508,-.025,-.727,.10,.149,.76),(.578,-.017,-.782,.076,.11,.76),
            (.855,-.006,-.983,.069,.106,.73),(.92,0,-1.058,.071,.116,.33),
            (.94,.03,-1.137,.066,.129,.105),(.951,.072,-1.233,.058,.095,.086),(.956,.117,-1.304,.041,.05,.041)]:
            rows.append([pt(s*(x+r*cos(a)*cos(tilt)),y+ch*sin(a),z+r*cos(a)*sin(tilt)) for a in [(k-1)*pi/4 for k in range(8)]])
        strip('mainleg',rows,7 if s==1 else 131,944,111,73,[0,.18,.27,.55,.66,.77,.906,1])
        def uv(k):return (288 if s==1 else 351)+24*sin(k*pi/4),982+24*cos(k*pi/4)
        cap('mainleg',rows[-1],[uv(k) for k in range(8)])
    # Short steering head and twin fork, sharing the crown of the arch
    A=[b(1,3,1),b(1,4,1),b(1,5,1),b(1,5,0),b(-1,5,1),b(-1,4,1),b(-1,3,1),b(-1,3,0)]
    B=[pt(.144*cos(a),-1.795+.124*sin(a),-.762) for a in [(k-1)*pi/4 for k in range(8)]]
    def hu(v):return [(378+10*k,v) for k in range(9)]
    bridge('noseleg',A+A[:1],B+B[:1],hu(944),hu(961))
    center=pt(0,-1.795,-.787)
    for s in (-1,1):
        rows=[[B[k] for k in ([0,1,2] if s==1 else [6,5,4])]+[B[3],center,B[7]]]
        for x,y,z,r,ch in [(.118,-1.793,-.819,.077,.099),(.166,-1.788,-.877,.052,.084),
                            (.17,-1.76,-1.005,.048,.072),(.171,-1.75,-1.129,.051,.091),(.17,-1.734,-1.195,.036,.05)]:
            rows.append([pt(s*(x+r*cos(a)),y+ch*sin(a),z) for a in [(k-1)*pi/3 for k in range(6)]])
        strip('noseleg',rows,548,944 if s==1 else 987,67,30,[0,.187,.36,.632,.871,1])
        cap('noseleg',rows[-1],[((1002 if s==1 else 970)+10*sin(k*pi/3),954+10*cos(k*pi/3)) for k in range(6)])
    return np.array(verts),faces
