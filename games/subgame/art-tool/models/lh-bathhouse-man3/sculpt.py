"""Hand-built loop topology. Dimensions in mm. Each grid can omit a rectangular
patch whose perimeter is used as the first ring of a branch."""
from math import *
from collections import defaultdict
import numpy as np
V=[];W=[];F=[]; UV=[]; tags=[]; K=[]; hard=set()
def vert(p,w):
    V.append(tuple(p));W.append(w if type(w)==dict else {w:1});return len(V)-1
def blend(a,b,t):return {a:1-t,b:t}
def at(r,i):return r[i%len(r)]
def crease(r):
    for i,v in enumerate(r):hard.add(tuple(sorted((v,r[i-1]))))
def loop(n,fn,w):
    return [vert(fn(i*2*pi/n,i),w if not callable(w) else w(i*2*pi/n,i)) for i in range(n)]
def sgn(x,p):return copysign(abs(x)**p,x)
def uvface(f,c,b,tag):
    x,y,w,h=b
    F.append(f);UV.append([(x+w*a,y+h*d) for a,d in c]);tags.append(tag);K.append(c)
def grid(rows,vs,b,tag,seam=None,skip=lambda j,i:False,us=None):
    n=len(rows[0]);seam=n//2 if seam==None else seam
    if us is None:us=np.linspace(0,1,n+1)
    for j,(r,t) in enumerate(zip(rows,rows[1:])):
        assert len(r)==len(t)==n
        for i in range(n):
            a=(i+seam)%n
            if skip(j,a): continue
            f=[r[a],at(r,a+1),at(t,a+1),t[a]]
            c=[(us[i],vs[j]),(us[i+1],vs[j]),(us[i+1],vs[j+1]),(us[i],vs[j+1])]
            if f[-1]==f[-2]:c[2]=((us[i]+us[i+1])/2,vs[j+1]);f.pop();c.pop()
            if f[0]==f[1]:c[1]=((us[i]+us[i+1])/2,vs[j]);f.pop(0);c.pop(0)
            uvface(f,c,b,tag)
def hole(R,j0,j1,a,k):
    return ([at(R[j0],i) for i in range(a,a+k)]+[at(R[j],a+k) for j in range(j0,j1)]
      +[at(R[j1],i) for i in range(a+k,a,-1)]+[at(R[j],a) for j in range(j1,j0,-1)])
def cap(p,r,w):return [vert(p,w)]*len(r)
def spin(r,k):return r[k:]+r[:k]
def torso():
    # Flared hem, gathered under a wrapped silk belt. The two armholes
    # each remove 4 x 4 quads. The neck rim is shared with the jaw.
    R=[]
    dims=[ # z, x-radius, depth, offset, cloth
    (382,196,127,0,2),(382,219,146,0,5),(394,220,147,0,5),
    (455,207,142,0,6),(506,185,129,0,4),(523,177,122,0,0),
    (531,188,134,0,0),(552,186,133,0,0),(572,182,130,0,0),(578,169,120,0,0),
    (595,183,134,0,6),(618,177,129,-1,7),(681,171,130,-4,4),
    (726,178,139,-6,3),(765,186,145,-8,1),(825,188,143,-5,0),
    (880,179,127,0,0),(916,154,104,0,0),(934,116,84,0,0),
    (949,88,73,0,0),(952,68,62,0,0),(969,64,59,0,0)]
    for j,(z,rx,ry,off,fold) in enumerate(dims):
        def fn(a,i):
            p=.91
            c=cos(a);ss=sin(a)
            dr=fold*(cos(8*a+.3+j*.35)+.52*sin(5*a-.7*j))
            zz=z
            if j<5:zz+=6*ss**2+4*sin(3*a+.5)+2*cos(6*a)
            if 5<=j<=9:zz+=4*sin(a+.6)+4*ss**2
            if 10<=j<=12:zz+=sin(a*4-j)*6
            if j>=17 and j<20:zz-=(8 if j==17 else 4)*ss**2
            return ((rx+dr)*sgn(ss,p),off-(ry+dr)*sgn(c,p),zz)
        def wt(a,i):
            if j<4:
                t=[.68,.68,.62,.32][j]*(.74+.26*min(1,abs(sin(a))*2.35))
                k=max(-1,min(1,sin(a)*2.9))
                return {'hips':1-t,'legR':t*(k+1)*.5,'legL':t*(1-k)*.5}
            if j<13:return blend('hips','chest',[.025,.072,.11,.15,.20,.226,.275,.339,.71][j-4])
            if 13<=j<=17 and abs(sin(a))>.75:
                return blend('chest','arm'+('R' if sin(a)>0 else 'L'),[.36,.37,.28,.22,.15][j-13]*max(0,1-(abs(cos(a))/.74)**2))
            return blend('chest','head',max(0,[.07,.25,.58,.72,.88][max(0,j-17)]))
        R.append(loop(24,fn,wt))
    for i in [0,1,5,6,8,9,19,20]:crease(R[i])
    grid(R,[0,.022,.044,.137,.226,.241,.26,.292,.327,.346,.372,.418,.514,.594,.66,.745,.829,.886,.928,.956,.98,1],
          (6,239,500,289),'coat',seam=6,skip=lambda j,i:13<=j<17 and (4<=i<8 or 16<=i<20))
    return R
def leg(R,d):
    suffix='R' if d>0 else 'L';l='leg'+suffix;h='shin'+suffix
    half=[at(R[0],i*d) for i in range(13)]
    half+=gusset
    # transition from common underside to two legs
    start=spin(half,2)
    B=[start]
    for j,(z,xc,rx,ry,yc,sw) in enumerate([
      (358,102,96,111,0,.0),(340,106,98,109,0,.02),(293,112,106,112,-1,.14),
      (259,114,108,106,-3,.39),(239,115,102,97,-3,.59),
      (226,116,94,90,-1,.72),(211,116,92,87,0,.85),
      (200,116,81,78,1,.95),(187,116,74,71,2,.99),
      (184,116,55,54,2,1),(157,117,54,54,4,1),(114,119,46,45,5,1),(94,120,45,44,3,1)]):
        def pt(a,i):
            f=(4*cos(6*a+j*.24)+2*sin(3*a-j*.5)) if j<5 else 0
            return (d*(xc+(rx+f)*sgn(sin(a),.92)),yc-(ry+f)*sgn(cos(a),.94),
                z+(3*sin(3*a+.23)+4*sin(a-.8))*(j<9)+(-11*max(-sin(a),0)**3 if j<=1 else 0))
        def wt(a,i):
            if j<2:return blend('hips',l,(.72 if j==0 else .89)*min(1,max(.07,(xc+sin(a)*rx)/62)))
            return blend(l,h,sw)
        B.append(loop(16,pt,wt))
    for j in (6,7,9,10):crease(B[j])
    grid(B[:8]+B[9:],[0,.07,.17,.315,.427,.499,.555,.61,.712,.755,.84,.946,1],(546 if d==1 else 788,540,230,250),'leg',seam=12)
    foot(B[-1],h,d)
def foot(top,h,d):
    R=[top]
    for j,(z,rx,ry,cy,p) in enumerate([
      (84,49,60,-8,.86),(75,55,92,-33,.8),(66,57,103,-37,.76),(51,57,104,-37,.73),
      (43,55,101,-36,.76),(43,65,114,-35,.63),(35,66,117,-35,.62),
      (23,65,116,-35,.62),(14.28947,61,112,-35,.62)]):
        def fn(a,i):
            x=rx*sgn(sin(a),p)*(1-.085*max(0,-cos(a)))
            y=cy-ry*sgn(cos(a),p)
            if j<5:x-=max(0,cos(a))*3
            return (d*(120+x-y*.06),y+x*.06,z-(2.5*max(0,cos(a)) if j in [1,2] else 0))
        R.append(loop(16,fn,h))
    for k in (5,6,7,8,9):crease(R[k])
    grid(R,[0,.108,.264,.38,.50,.568,.66,.742,.91,1],(6 if d==1 else 224,802,206,216),'foot')
    b=(442 if d==1 else 514,802,60,122)
    for i in range(16):
        face=[R[-1][i-1],R[-1][i],vert((d*122,-35,14.28947),h) if i==0 else c]
        c=face[-1]
        uvface(face,[(.5+sgn(sin(a*pi/8),.62)*.5,.5+sgn(cos(a*pi/8),.62)*.5) for a in (i-1,i)]+[(.5,.5)],b,'sole')
def arm(R,d):
    s='R' if d==1 else 'L';A='arm'+s;B='fore'+s;H='hand'+s
    # start at front of armhole. increasing parameter traverses deltoid to back
    r=hole(R,13,17,4 if d==1 else 16,4)
    if d>0:r=spin(r[::-1],-1)
    else:r=spin(r,6)
    # positive: after reverse starts low front then +z. negative: low back then -y then +z
    if d==1:r=spin(r,2)
    S=[r]
    for j,(cx,z,rx,ry,angle) in enumerate([
      (192,818,96,99,60),(218,799,92,98,43),(245,758,91,100,31),
      (265,710,96,104,24),(275,676,103,110,22),(280,655,109,115,22),
      (282,646,109,114,22),(282,649,95,100,22),
      (278,662,56,58,17),(283,630,52,54,15),(294,578,48,48,13),
      (304,532,40,42,12),(313,491,35,37,10)]):
        def fn(a,i):
            # extend sleeve's hanging corner
            fold=(sin(4*a+j*.4)+.35*cos(7*a-j*.2))*(3 if j<8 else 0)
            r=(rx+fold)*sin(a)
            x=cx+cos(radians(angle))*r
            zz=z+sin(radians(angle))*r+(4*sin(a*3) if j in [4,5,6,7] else 0)
            if j<8:
                x+=max(-sin(a),0)**1.45*([45,49,42,35,30,24,24,24][j])
                zz+=max(-sin(a),0)**1.9*([-17,-31,-25,-13,-8,-3,-3,-3][j])
                x-=max(sin(a),0)*[38,24,7,0,0,0,0,0][j]
                zz+=max(sin(a),0)*[-1,9,6,0,0,0,0,0][j]
            return d*x,-(ry+fold)*cos(a),zz
        def wt(a,i):
            # More of the back of the sleeve stays with the body as
            # the humerus rotates. The cuff follows both arm segments.
            if j<11:
                k=j-(j>4)
                rear=max(cos(a-3.537),0)**3.2
                shoulder=max(sin(a),0)
                cc=0
                if k<4:
                    cc=max([.64,.4,.1,0][k]*shoulder,[.569,.36,.14,0][k]+rear*[.173,.363,.242,.124][k])
                    cc=min(.90,cc+[.044,.156,.039,0][k]*max(cos(a+.573),0)**.423)
                fore=[0,.109,.464,.583,.682,.692,.692,.732,.792,.955][k]*(1-cc)
                return {'chest':cc,A:1-cc-fore,B:fore}
            return blend(B,H,[.03,.23][j-11])
        S.append(loop(16,fn,wt))
    for j in [7,8,9]:crease(S[j])
    grid(S[:5]+S[6:],[0,.103,.18,.286,.384,.511,.536,.569,.659,.733,.836,.928,1],(6 if d==1 else 276,540,258,250),'arm',seam=12)
    fist(S[-1],d,B,H)
def fist(wrist,d,B,H):
    R=[]
    # curled four fingers around the y-axis of the paddle. Real open bore.
    for j,(y,r) in enumerate([(-40,14),(-54,22),(-58,33),(-50,45),
                              (-40,51),(-20,53),(-4,51),(13,53),(27,50),(39,47),
                              (48,41),(54,32),(46,22),(35,14),(0,13)]):
        def fn(a,i):
            x=sgn(sin(a),.93)*r;z=sgn(cos(a),.93)*r
            thumb=exp(-((x+36)**2/640+(z-6)**2/700+((y+38)/33)**2)) if 1<=j<=6 else 0
            x+=thumb*5
            y1=-52 if d==1 and j==1 else y
            if d==-1 and j in (0,13):
                return (d*(328+14.4*sin(a)),y,439+14.4*cos(a))
            if 2<=j<=11:
                if i==11:x+=6*exp(-((y+42)/23)**2)
                if i==10:x+=2
                edge=(1+(0.043 if j in (4,6,8,10) else -.016)*max(0,-cos(a))**.6)
                x*=edge;z*=edge
            if 4<=j<=10 and i in (10,11,12):x+=6*exp(-((y+5)/30)**2)
            return (d*(328+x-z*.10),y1-thumb*5,439+z-(max(0,y)*(.10 if i in (5,6,7,8,9,10) else .25)*(1 if d>0 else min(1,max(0,(13-j)*.36)))))
        R.append(loop(16,fn,H))
    R.append(R[0])
    h=hole(R,4,8,14,4)
    # align wrist, y- at a=0
    for i,t in enumerate(h):
        a=2*pi*(i-2)/16
        p=np.array([d*(320+37*sin(a)),-1-43*cos(a),481+6*sin(a)])
        V[t]=tuple(p*.75+np.array(V[t])*.25)
        W[t]=blend(B,H,.51)
    b=(778,239 if d==1 else 386,240,135 if d==1 else 142)
    if d==1:
        # a closed fist on the free hand
        R[0]=cap((328,-47,439),R[0],H)
        R[13]=cap((328,44,439),R[13],H)
    handvs=[0,.067,.135,.211,.273,.365,.44,.515,.59,.658,.724,.792,.852,.917,1]
    grid(R[:14]+([R[0]] if d==-1 else []),handvs,b,'hand',seam=4,
         skip=lambda j,i:(4<=j<8 and (i>=14 or i<2)) or (3<=j<5 and 11<=i<14))
    thumb=[hole(R,3,5,11,3)]
    for j,(cx,cy,cz,ry,rz,bend) in enumerate([(274,-41,447,18,20,3),(262,-43,439,18,18,33),(261,-44,425,15,14,69),(265,-44,416,11,10,100)]):
        def tn(a,i):
            a-=.94
            return (d*(cx-rz*sin(a)*sin(radians(bend))),cy-ry*cos(a),cz+rz*sin(a)*cos(radians(bend)))
        thumb.append(loop(10,tn,H))
    thumb.append(cap((d*270,-44,409),thumb[-1],H))
    grid(thumb,[0,.27,.5,.72,.87,1],(704 if d==1 else 758,930,44,88),'thumb')
    grid([wrist,spin(h,2)],[0,1],(442,936 if d==1 else 983,132,35),'wrist')
def head(neck):
    # chin merges into neck. Round cheeks flatten into a soft plane at the eyes.
    n=32
    # change valence 24 to 32 via zipper, within a single chart
    def profile(i):
        # degrees, height at hairline
        a=[0,10,19,30,40,52,62,72,85,98,108,119,131,143,155,167,180][abs(i)]*copysign(pi/180,i)
        z=[1235,1257,1270,1259,1232,1206,1200,1177,1151,1137,1096,1063,1042,1030,1021,1016,1014][max(i,0)] if i>=0 else [1235,1221,1214,1211,1209,1201,1191,1173,1151,1137,1096,1063,1042,1030,1021,1016,1014][-i]
        return a,z
    R=[]
    for j,(z,rx,ry) in enumerate([(976,91,99),(985,127,137),(1001,155,161),(1022,178,180),
                        (1047,194,190),(1078,204,196),(1108,208,197),(1140,210,196),
                        (1172,210,195),(1190,209,194),(1203,206,191)]):
        def fn(t,i):
            i=(i+16)%32-16;a,end=profile(i)
            zz=z
            if abs(i)>=10:
                zz=976+(end-976)*[0,.09,.205,.313,.43,.55,.675,.79,.88,.949,1][j]
            elif abs(i)>=8:
                zz=976+(end-976)*[0,.057,.151,.264,.39,.535,.68,.817,.884,.944,1][j]
            elif j>=8:
                zz=1140+(end-1140)*[.40,.73,1][j-8]
            if j<=2:zz+=max(0,-cos(a))*[2,2,1][j]
            if abs(i)<=9:
                x=rx*sgn(sin(a),.94)
                y=-ry*sgn(cos(a),.875)-[21,17,13,10,6,4,3,2,1,0,0][j]+max(0,zz-1200)**2*.0029
                # slight cheek planes and a soft brow ridge
                if abs(i)<6:y+=3.8*exp(-((zz-1138)/34)**2-((abs(x)-80)/49)**2)
            else:
                r=sin((zz-951)/217*pi/2)**.53
                r=min(1,max(.3,r))
                k=min(1,(abs(i)-9)*.54)
                x=((1-k)*rx+k*211*r)*sgn(sin(a),.94)
                y=-((1-k)*ry+k*201*r)*sgn(cos(a),.91)
            return (x,y,zz)
        R.append(loop(n,fn,'head'))
    u=np.interp(np.arange(33),[0,7,10,16,22,25,32],[0,.107,.182,.50,.818,.893,1])
    v=[.058,.118,.189,.257,.352,.459,.553,.670,.784,.888,1]
    b=(6,6,536,221)
    grid(R,v,b,'face',skip=lambda j,i:(4<=j<7 and (7<=i<9 or 23<=i<25)) or (5<=j<7 and (i==31 or i==0)),us=u)
    # 4x3 zipper at neckline
    for i in range(8):
        for f in [[(0,0),(1,0),(1,1),(0,1)],[(1,0),(2,0),(2,1),(1,1)],[(2,0),(3,1),(2,1)],[(2,0),(3,0),(4,1),(3,1)]]:
            cc=[(u[i*4+a] if j else (i*3+a)/24,.058*j) for a,j in f]
            uvface([at(R[0],16+i*4+a) if j else at(neck,12+i*3+a) for a,j in f],cc,b,'face')
    for d in (1,-1):
        a=hole(R,4,7,7 if d==1 else 23,2)
        # start at bottom, around toward the back first (mirror)
        a=spin(a,1) if d==1 else spin(a[::-1],-2)
        E=[a]
        for j,(x,y,z,w,h) in enumerate([(220,-15,1082,27,49),(232,-23,1085,31,53),
                                       (244,-34,1088,23,44),(241,-35,1089,12,29),(226,-21,1086,9,19)]):
            def ear(t,i):
                return (d*(x+w*.62*sin(t)-8*cos(t)),y+w*.79*sin(t),z-h*cos(t))
            E.append(loop(10,ear,'head'))
        E.append(cap((d*220,-17,1085),E[-1],'head'))
        grid(E,[0,.19,.39,.55,.69,.85,1],(586 if d==1 else 700,802,102,116),'ear',seam=6)
    # nose, continuous sculpt out of the face
    a=spin(hole(R,5,7,-1,2),1)
    M=[a]
    for w,h,y in [(19,17,-206),(13,12,-216)]:
        M.append(loop(8,lambda t,i:(w*sin(t),y,1101-h*cos(t)),'head'))
    M.append(cap((0,-221,1101),a,'head'))
    grid(M,[0,.41,.78,1],(586,930,108,88),'nose')
    hair(R[-1])
axis=np.array([0,.755,.65575]);tang=np.array([0,-.65575,.755])
def hair(border):
    R=[border]; O=np.array([0,0,1168]); X=np.array([1,0,0])
    for j,(v,dr) in enumerate([(0,11),(.026,21),(.093,24),(.189,21),(.294,17),(.4,13),(.51,10),(.622,9),(.723,8),(.81,6),(.877,3),(1,0)]):
        def pt(a,i):
            rel=np.array(V[border[i]])-O
            phi=atan2(rel[0],np.dot(tang,rel))
            theta=acos(np.dot(axis,rel)/np.linalg.norm(rel))
            # Lines converge smoothly to the band
            ang=theta*(1-v)+v*.265
            p=phi+((a-phi+pi)%(2*pi)-pi)*v**1.2
            p+=sin(pi*v)*(.16*cos(phi*2-.5)+.17*cos(phi)+.09)
            normal=axis*cos(ang)+(tang*cos(p)+X*sin(p))*sin(ang)
            r=np.linalg.norm(rel)
            amp=sin(pi*min(1,v*1.45))
            wave=(cos(8*p+1.6*sin(v*6-.6)+.4)+.32*cos(13*p+v*4))
            radius=214+dr+wave*(3+amp*2)
            radius-=11*max(0,normal[2])**3
            radius+=8*max(0,-normal[1])
            radius-=max(0,normal[2])**2*(6*max(0,normal[1]))
            radius+=max(0,normal[1])**3*4
            radius-=(1-v)**2*8*(1-cos(phi))*.5
            radius+=7*exp(-((phi+.55)/.85)**2)*(1-v)
            radius=radius*min(1,.38+v*4)+(r+dr)*max(0,.62-v*4)
            if j==0:radius=r+11
            if j==11:radius=218
            return O+normal*radius
        R.append(loop(32,pt,'head'))
    # the temple wisps branch out of the fringe at the rim
    crease(R[0])
    grid(R[:10]+R[11:],[0,.033,.070,.142,.247,.35,.457,.555,.648,.737,.91,1],(554,6,464,221),'hair',
          skip=lambda j,i:j<2 and (5<=i<7 or 25<=i<27))
    for d in [1,-1]:
        ring=hole(R,0,2,5 if d>0 else 25,2)
        ring=spin(ring,1) if d>0 else spin(ring[::-1],-2)
        Q=[ring]
        for j,(x,y,z,rx,ry) in enumerate([(209,-123,1160,16,34),(211,-119,1115,18,29),
                   (206,-108,1080,18,25),(199,-96,1050,15,19),(188,-86,1023,9,11)]):
            def fn(a,i):
                return (d*(x+rx*.86*(-cos(a))+ry*.50*sin(a)),y+rx*.50*cos(a)+ry*.86*sin(a),z+6*cos(a))
            Q.append(loop(8,fn,'head'))
        Q.append(cap((d*172,-80,1004),ring,'head'))
        grid(Q,[0,.175,.36,.57,.75,.895,1],(814 if d==1 else 922,802,96,216),'lock',seam=0)
    tail(R[-1])
def tail(start):
    # transition to 16 around the scrunchie
    P=[]
    for j,(x,y,z,ang,rx,ry,w) in enumerate([
       (0,171,1316,48,65,63,.08),(0,188,1330,55,67,64,.16),(0,198,1336,59,61,59,.24),
       (1,211,1341,65,62,60,.33),(3,234,1342,82,78,71.163066,.48),
       (7,262,1336,108,88,74,.66),(11,291,1318,130,91,77,.81),
       (15,317,1287,150,90,73,.93),(16,333,1248,166,83,70,1),
       (13,339,1202,177,74,63,1),(6,337,1150,187,63,52,1),
       (-3,333,1104,180,53,44,1),(-12,340,1065,158,43,36,1),
       (-19,358,1038,127,34,29,1),(-27,382,1028,91,27,21,1),
       (-34,406,1033,65,18,14,1),(-38,423,1047,35,10,9,1)]):
        def fn(a,i):
            t=radians(ang)
            f=1+(0 if j<=3 else .038*sin(5*a+j*.6))
            return (x+rx*sin(a)*f,y-ry*cos(a)*cos(t)*f,z+ry*cos(a)*sin(t)*f)
        P.append(loop(16,fn,blend('head','tail',w)))
    P.append(cap((-39,432,1064),P[-1],'tail'))
    b=(518,239,248,289)
    for i in range(16):
        a=8+i;u=i/16
        f=[at(start,2*a),at(start,2*a+1),at(start,2*a+2),at(P[0],a+1),at(P[0],a)]
        uv=[(u,0),(u+1/32,0),(u+1/16,0),(u+1/16,.027),(u,.027)]
        for inds in ((0,1,4),(1,3,4),(1,2,3)):
            uvface([f[j] for j in inds],[uv[j] for j in inds],b,'tail')
    crease(start);crease(P[2])
    grid(P,[.027,.062,.087,.113,.158,.22,.29,.37,.45,.534,.613,.689,.762,.826,.878,.926,.966,1],b,'tail')
def simplify():
    # Reduce valence gradually where loops converge on the nape,
    # grip and taper of the ponytail. All remapped corners retain the chart.
    maps={}
    for i,(f,t) in enumerate(zip(F,tags)):
        for j,p in enumerate(f):
            u,v=K[i][j]
            if (t=='face' and (u<=.081 or u>=.919) and min(abs(v-a) for a in [.118,.257,.459,.670,.888])<.001):
                for l in range(len(f)):
                    if K[i][l][0]==u and K[i][l][1]>v:
                        maps[t,p,u,v]=(f[l],UV[i][l],K[i][l])
            if t=='hand' and V[p][0]<0 and (v==.917 or v==0 or v==1) and round(u*16)%2==1:
                for l in range(len(f)):
                    if K[i][l][1]==v and K[i][l][0]<u:maps[t,p,u,v]=(f[l],UV[i][l],K[i][l])
            if t=='tail' and v in (.926,.966) and round(u*16)%2==1:
                for l in range(len(f)):
                    if K[i][l][1]==v and K[i][l][0]<u:maps[t,p,u,v]=(f[l],UV[i][l],K[i][l])
    for i in reversed(range(len(F))):
        t=tags[i]
        for j,p in enumerate(F[i]):
            u,v=K[i][j]
            if (t,p,u,v) in maps:F[i][j],UV[i][j],K[i][j]=maps[t,p,u,v]
        if len(set(F[i]))<3:
            for a in (F,UV,K,tags):a.pop(i)
        elif len(set(F[i]))<len(F[i]):
            j=next(j for j,v in enumerate(F[i]) if v==F[i][j-1])
            for a in (F,UV,K):a[i].pop(j)
    # Relax densely spaced edges, maintaining the silhouette and rigid soles.
    edges=np.array(sorted({tuple(sorted((a,b)))for f in F for a,b in zip(f,f[1:]+f[:1])}))
    pts=np.array(V)
    for _ in range(24):
        a,b=edges.T
        vec=pts[a]-pts[b]
        dist=np.linalg.norm(vec,axis=1)
        tiny=dist<8.1
        correction=(vec[tiny]*(.5*(8.1/dist[tiny]-1))[:,None])
        np.add.at(pts,a[tiny],correction)
        np.add.at(pts,b[tiny],-correction)
    V[:]=[tuple(p)for p in pts]
    quads=np.asarray([i for i,x in enumerate(F) if len(x)==4])
    q=pts[np.array([F[i] for i in quads])]
    def score(q):
        a,b,c,d=np.moveaxis(q,1,0)
        u=np.cross(b-a,c-a);v=np.cross(c-a,d-a)
        lu=np.linalg.norm(u,axis=1);lv=np.linalg.norm(v,axis=1)
        def dot(a,b):return (a*b).sum(1)
        quality=np.minimum(lu/(dot(a-c,a-c)+dot(a-b,a-b)+dot(b-c,b-c)),
                           lv/(dot(a-c,a-c)+dot(a-d,a-d)+dot(c-d,c-d)))
        return quality*(1.03+dot(u,v)/(lu*lv))
    other=score(q)<score(np.roll(q,-1,axis=1))
    for i in quads[other]:
        for a in (F,UV,K):a[i]=spin(a[i],1)

def build():
    global gusset
    R=torso()
    gusset=[vert((0,y,z),'hips') for y,z in [(63,345),(0,348),(-63,345)]]
    for d in (1,-1):
        leg(R,d);arm(R,d)
    head(R[-1])
    simplify()
    # remove points from inside sockets, ensure two incident faces on every edge
    edges=defaultdict(list)
    for i,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):
            edges[min(a,b),max(a,b)].append((i,int(a<b)))
    bad=[e for e in edges if len(edges[e])!=2]
    assert not bad,bad
    adj=defaultdict(list)
    for (a,b),((i,d),(j,e)) in edges.items():
        adj[i].append((j,d==e));adj[j].append((i,d==e))
    signs={0:False};search=[0]
    for i in search:
        for j,k in adj[i]:
            s=signs[i]^k
            if j in signs:assert s==signs[j]
            else:signs[j]=s;search.append(j)
    assert len(signs)==len(F)
    for i,k in signs.items():
        if k:
            for li in (F[i],UV[i],K[i]):li[1:]=li[:0:-1]
    used=sorted(set(t for f in F for t in f));remap={t:i for i,t in enumerate(used)}
    for f in F:f[:]=[remap[t] for t in f]
    V[:]=[V[t] for t in used];W[:]=[W[t] for t in used]
    edges=[(remap[i],remap[j]) for i,j in hard];hard.clear();hard.update(edges)
    V[:]=[(x,y,z-1.116255*(max(z-1340,0)/74.27932)) for x,y,z in V]
    # Final triangle diagonals at tight turns, including curled thumbs
    e=np.array(sorted({tuple(sorted((a,b))) for f in F for tri in [[f[0],f[k],f[k+1]] for k in range(1,len(f)-1)] for a,b in zip(tri,tri[1:]+tri[:1])}))
    p=np.array(V)
    threshold=np.where(p[e[:,0],2]>1140,8.59,8.10)
    for _ in range(40):
        a,b=e.T
        axis=p[a]-p[b]
        lengths=np.linalg.norm(axis,axis=1)
        short=lengths<threshold-.01
        if not short.any():break
        change=axis[short]*(.38*(threshold[short]/lengths[short]-1))[:,None]
        np.add.at(p,a[short],change)
        np.add.at(p,b[short],-change)
    V[:]=[tuple(x)for x in p]
    print('mesh' ,len(V),sum(len(f)-2 for f in F),'tris',np.min(V,0),np.max(V,0))
if __name__=='__main__':build()
