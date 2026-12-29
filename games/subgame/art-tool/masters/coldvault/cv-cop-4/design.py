"""Parametric tailoring patterns. Dimensions here in mm, Z up, anterior -Y."""
from math import *
import numpy as np
import random
random.seed(335)
V=[]; W=[]; F=[]; charts=[]; groups={}
def v(pt,w):
    V.append(tuple(pt));W.append({w:1} if isinstance(w,str) else w)
    return len(V)-1
def lerp(a,b,q): return a+(b-a)*q
def sat(x):return max(0,min(1,x))
def smooth(x):
    t=sat(x);return t*t*(3-2*t)
def G(x):return exp(-x*x)
def powr(x,n):return copysign(abs(x)**n,x)
def ramp(z,seq):
    if z<=seq[0][0]:return {seq[0][1]:1.}
    for (a,i),(b,j) in zip(seq,seq[1:]):
        if z<b:
            t=(z-a)/(b-a);return {i:1-t,j:t} if i!=j else {i:1.}
    return {seq[-1][1]:1.}
def side(s):return '.L' if s>0 else '.R'
def trunk(z,x=0):
    return ramp(z,[(962,'hips'),(1065,'spine'),(1178,'chest'),(1328,'chest2'),(1448,'chest2'),(1495,'neck'),(1555,'head')])
def patch(rows,tag,flip=False,loop=True,head=0,skip=None,scale=1.,vspacing=None):
    # A chart stores signed local pattern coordinates as well as its atlas placement.
    rows=[list(row)+([row[0]] if loop else []) for row in rows]
     # Coordinates on irregular outlines are measured along the fabric.
    p=np.array([[V[i] for i in r] for r in rows])
    def span(q,k):return np.r_[0.,np.cumsum(np.maximum(np.linalg.norm(np.diff(q,axis=k),axis=-1).mean(1-k),1.1))]
    us,vs=span(p,1),span(p,0)
    if vspacing is not None:vs=np.array(vspacing)
    ch=len(charts);charts.append((tag,us[-1]*scale,vs[-1]*scale,head))
    arr=np.array(rows)
    for j in range(len(rows)-1):
        for i in range(len(us)-1):
            if skip and skip(i,j):continue
            ids=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
            if flip:ids.reverse()
            face=[];uv=[]
            for b,a in ids:
                idx=int(arr[b,a])
                if idx not in face:face.append(idx);uv.append((us[a]/us[-1],vs[b]/vs[-1]))
            if len(face)>=3:F.append((face,uv,ch))
    groups[tag]=groups.get(tag,0)+sum(len(face)-2 for face,uv,k in F[-(len(rows)-1)*(len(us)-1):] if k==ch)
def cap(row,tag,flip=False,head=0):
    # Separate flat end panel
    p=np.array([V[i] for i in row])
    uv=(p-p.mean(0))@np.linalg.svd(p-p.mean(0),full_matrices=False)[2][:2].T
    uv-=uv.min(0);sz=uv.max(0);uv=uv/np.maximum(sz,.01)
    ch=len(charts);charts.append((tag,*sz,head))
    idx=list(range(len(row)))
    if flip:idx.reverse()
    F.append(([row[i] for i in idx],[uv[i] for i in idx],ch))
def cylrow(n,fn,w,a0=-pi):
    r=[]
    for i in range(n):
        a=a0+tau*i/n
        p=fn(a);r.append(v(p,w(*p) if callable(w) else w))
    return r
def interp(x,arr):
    for p,q in zip(arr,arr[1:]):
        if x<=q[0]:return tuple(lerp(a,b,sat((x-p[0])/(q[0]-p[0]))) for a,b in zip(p[1:],q[1:]))
    return arr[-1][1:]
def strand(points,radii,tag,w,axis=(1,0,0),n=8,head=0,flat=1.,close=False,caps=False):
    rows=[];points=np.array(points,float)
    for j,p in enumerate(points):
        d=points[(j+1)%len(points) if close else min(len(points)-1,j+1)]-points[(j-1)%len(points) if close else max(0,j-1)]
        d/=np.linalg.norm(d);b=np.cross(d,axis);b/=np.linalg.norm(b);axis=np.cross(b,d)
        r=radii[j] if type(radii) in (list,tuple) else radii
        rows.append(cylrow(n,lambda a:p+axis*cos(a)*r+b*sin(a)*r*flat,w))
    patch(rows+([rows[0]] if close else []),tag,head=head)
    if caps and not close:cap(rows[0],tag,True,head);cap(rows[-1],tag,False,head)
    return rows
def stats():
    print('Patterns',len(charts),'points',len(V),'triangles',sum(len(f)-2 for f,uv,ch in F),groups)
def legw(s,x,y,z):
    h=side(s)
    if z>800:
        t=smooth((z-800)/183)*(.88+.12*G(x/75))
        return {'hips':t,'leg1'+h:1-t}
    if z<110:
        t=smooth((-y-55)/90)
        return {'foot'+h:1-t,'toe'+h:t}
    return ramp(z,[(96,'foot'+h),(215,'leg2'+h),(486,'leg2'+h),(605,'leg1'+h)])
def foot(s):
    rows=[]
    def shoe(x,y,z):return s*(162+x-.118*(y-29)),y,z
    w=lambda x,y,z:legw(s,x,y,z)
    # heel, waist, forefoot and upturned rubber foxing 
    for z,width,front,back in [(0,49,-182,89),(3,54,-188,94),(9,55,-190,95),(13,54,-189,95),(26,54,-188,94),(29,53,-187,93),(31,50,-185,91),(39,49,-183,89),(51,48,-176,87),(59,47,-155,86),(68,46,-117,84),(83,45,-86,82),(99,44,-63,81),(115,41,-44,76),(130,37,-26,70)]:
        def fn(a):
            k=cos(a);u=sin(a);y=lerp(back,front,(1+powr(k,.83))/2)
            x=width*powr(u,.74)*(1+.12*G((y+107)/56)-.115*G((y-28)/52)) - 6*G((y+170)/32)
            return shoe(x,y,z+max(0,-y-122)**2*.0022*sat(1-z/60)+3*G(y/37)*sat(1-z/15))
        rows.append(cylrow(28,fn,w))
    cap(rows[0],'rubber',s>0)
    patch(rows[:7],'sole',s<0);patch(rows[6:],'sneaker',s<0)
    # shoelaces crossing the tongue
    for i in range(5):
        y0=-129+18*i
        def surf(y):return interp(y,[(-150,60),(-117,68),(-86,83),(-63,99),(-44,115)])[0]
        for k in [-1,1]:
            p=[]
            for t in [0,.16,.5,.84,1]:
                y=y0+t*10;x=k*(t-.5)*(48-i*1.4)
                p.append(shoe(x,y,surf(y)+7-6*(x/24)**2+(k==1)*7.4*sin(t*pi)))
            strand(p,3.35,'lace',w,(0,1,.5),6)
            # Circular grommets with an open centre and no underside
            x,y,z=p[0]
            x-=k*s*3
            rr=[]
            for h,r in [(-9,7),(-2,7),(0,6),(-1,3.6)]:
                rr.append(cylrow(8,lambda a:(x+cos(a)*r,y+sin(a)*r*.88,z+h+sin(a)*r*.44),w))
            patch(rr,'brass')
    return rows[-1]
def legs():
    # Inner seam ends at a common crotch gusset. Outer seams flow into waistband.
    both=[]
    for s in [1,-1]:
        w=lambda x,y,z:legw(s,x,y,z)
        rows=[foot(s)]
        pants=[(117,48,56,18),(108,57,69,15),(112,62,72,15),(126,62,71,15),(151,60,69,13),(176,61,70,10),(197,59,65,6),(216,62,65,4),(246,59,65,3),(288,57,65,5),(350,59,68,6),(400,62,73,5),(440,62,72,1),(475,64,71,-3),(505,62,69,-7),(531,64,72,-11),(557,65,75,-12),(583,66,76,-9),(620,68,79,-4),(663,71,82,-1),(702,74,84,0),(750,79,91,1),(795,84,99,3),(837,89,103,5),(870,91,106,5)]
        # Diagonal compression folds on alternating sides with a narrow trough alongside each ridge
        folds=[(142,18,1.0,.15,11,11),(177,-25,-.55,1.7,10,15),(207,26,.7,-1.5,8,12),(246,-30,.4,0,6,17),(444,36,.5,3,6,19),(481,-22,.3,1.3,8,13),(516,19,-.4,2.8,10,10),(555,-26,0,-2.7,7,14),(582,20,.3,.9,6,15),(734,39,.7,-.8,6,17),(803,-35,.4,-.5,7,14)]
        pp=pants
        pants=[]
        for i,row in enumerate(pp):
            if i and 125<row[0]<730:
                old=pp[i-1]
                div=ceil((row[0]-old[0])/(14 if 264<row[0]<429 or row[0]>620 else 9))
                for j in range(1,div):pants.append(tuple(lerp(a,b,j/div) for a,b in zip(old,row)))
            pants.append(row)
        for j,(z0,rx,ry,cy) in enumerate(pants):
            def fn(a):
                xx=sin(a);yy=-cos(a);z=z0
                fade=sat((z-111)/26)*sat((875-z)/42)
                z+=(9*sin(2*a+z*.027+s)+6*cos(a*3-z*.018))*fade+sat((150-z)/26)*(-12*yy+3*sin(a*3))
                cx=interp(z,[(100,162),(535,124),(867,95)])[0]
                f=(1.6*sin(5*a+.008*z)+1.6*cos(4*a-.01*z+s)+2.1*sin(3*a-.015*z))*fade
                for mid,slope,d,az,amp,sz in folds:
                    b=(z-mid-slope*sin(a+d+s*.31)-5*s)/sz
                    f+=1.39*amp*(G(b)-.65*G(b-1.37))*G(1.48*sin((a-az-.4*s)*.5))*fade
                f+=3*G(sin(a)*12)
                x=cx+(rx+f)*powr(xx,.93)
                y=cy+(ry+f)*powr(yy,.94)
                if j==len(pants)-1:
                    # ring from anterior centre to posterior centre over outside, short shared inseam
                    i=round((a+pi)*28/tau);u=((i-12)%28)
                    if u<=18:
                        t=u*pi/18
                        x=183*sin(t);y=6-103*cos(t)-16*G((t-.46)/.32)+14*G((t-2.7)/.35)
                        z=876-40*abs(cos(t))**9
                    else:
                        t=(u-18)/10
                        x=0;y=109-206*t;z=836-22*sin(pi*t)
                elif j>=len(pants)-4:
                    blend=[.12,.35,.62][j-len(pants)+4]
                    i=round((a+pi)*28/tau);u=((i-12)%28)
                    if u<=18:
                        t=u*pi/18;x=lerp(x,183*sin(t),blend);y=lerp(y,6-103*cos(t),blend)
                    else:x=max(x,4)
                    z-=32*blend*max(0,-xx)
                return s*x,y,z
            rows.append(cylrow(28,fn,w))
        both.append(rows)
    L,R=both[0][-1],both[1][-1]
    for k in range(11):
        R[12-k]=L[12-k]
        W[L[12-k]]={'hips':.45,'leg1.L':.275,'leg1.R':.275}
    for j,rows in enumerate(both):patch(rows,'trousers',j==1)
    return [L[(12+i)%28] if i<=18 else R[(12+36-i)%28] for i in range(36)]
def handw(s,x,y,z):
    a=side(s)
    return ramp(z,[(877,'hand'+a),(923,'hand'+a),(983,'arm2'+a),(1128,'arm2'+a),(1234,'arm1'+a),(1330,'arm1'+a),(1435,'clavicle'+a)])
def arms(s,join):
    h=side(s)
    w=lambda x,y,z:handw(s,x,y,z)
    rows=[]
    # MCP line, metacarpal arch, carpal hollow, radius, ulna
    for j,(x,y,z,rx,ry) in enumerate([(371,-72,851,15,42),(371,-72,864,17,45),(369,-72,884,19,46),(366,-71,902,20,42),(363,-68,921,18,34),(359,-62,940,18,28),(356,-58,956,21,29),(351,-53,972,21,28),(344,-47,988,21,29),(337,-41,1005,22,30),(329,-36,1023,25,33),(320,-29,1044,29,37),(310,-20,1067,34,41),(301,-13,1088,39,44),(295,-7,1102,41,45)]):
        def fn(a):
            t=sin(a);u=-cos(a)
            if j<2:
                k=round(a*24/tau)
                f=min(k,24-k)
                u=-cos(pi*f/12) if j else f/6-1
                t=(1 if k<=12 else -1)*min(1,f*.92,(12-f)*.92)
                return s*(x+rx*t-6*u+1.3*cos(4*pi*u)),y+ry*u,z+(5*u*u-3*cos(4*pi*u)+5*u)*(1-j*.75)
            return s*(x+rx*powr(t,.89)-ry*u*.13),y+ry*powr(u,.94),z+max(0,(z-945)*.10)*t-u*min(12,max(1,(z-949)*.078))
        rows.append(cylrow(24,fn,w,0))
    patch(rows[:7],'hand',s<0,skip=lambda i,j:19<=i<23 and 1<=j<3)
    if s==1:patch(rows[6:9],'watchband',False)
    else:patch(rows[6:9],'arm',s<0)
    patch(rows[8:],'arm',s<0)
    # join split interdigital webbing
    first=rows[0];web=[first[0]]
    for k in [3,6,9]:
        web.append(v([s*(370-(k-6)), -72+7*(k-6),856], 'hand'+h))
    web.append(first[12])
    for i in range(4):
        name='index' if i==0 else 'fingers'
        base=[first[3*i+k] for k in range(4)]
        if i<3:base.append(web[i+1])
        base.extend(first[(-k)%24] for k in range(3*i+3,3*i-1,-1) if k not in (0,12))
        if i>0:base.append(web[i])
        rr=[base]
        for j,(t,r) in enumerate([(.10,10.8),(.32,9.4),(.45,9.9),(.55,9.5),(.69,8.5),(.78,8.9),(.91,8.2),(.982,6.2),(1,3.4)]):
            x=376-i*3-10*t-24*max(0,t-.44)*1.72-2*i*t
            y=-104+21*i+(i-1.6)*2*t-6*t*t
            z=[853,849,849,856][i]-t*[76,83,79,66][i]
            def fw(*p):return ramp(t,[(0,'hand'+h),(.2,name+'1'+h),(.34,name+'1'+h),(.62,name+'2'+h)])
            r*=[.95,1,.94,.84][i]
            rr.append(cylrow(len(base),lambda a:(s*(x+sin(a)*r),y-r*.95*cos(a),z-sin(a)*r*(.15+.53*smooth((t-.32)*4))),fw,0 if i==0 else .66))
        patch(rr,'finger',s>0);cap(rr[-1],'finger',s>0)
    r=[rows[1][k] for k in range(19,24)]+[rows[2][23]]+[rows[3][k] for k in range(23,18,-1)]+[rows[2][19]]
    rings=[r]
    for j,(x,y,z,rad) in enumerate([(342,-108,883,15),(335,-115,879,14),(326,-123,871,12),(319,-132,862,12),(318,-136,853,11),(320,-139,838,10),(325,-140,826,10),(329,-140,819,8),(331,-140,816,5)]):
        wt=ramp(j,[(-1,'hand'+h),(1,'thumb1'+h),(2,'thumb1'+h),(5,'thumb2'+h)])
        bend=smooth((j-1)/5)
        d=np.array([-.61+.95*bend,-.66+.58*bend,-.53-.47*bend])
        d/=np.linalg.norm(d)
        e=np.array([.76,-.65,.03]);e-=d*e.dot(d);e/=np.linalg.norm(e)
        f=np.cross(d,e)
        def thumb(a):
            a,b,c=rad*(cos(a)*e+sin(a)*f)
            return s*(x+a),y+b,z+c
        rings.append(cylrow(12,thumb,wt,-2.63))
    patch(rings,'finger',s<0);cap(rings[-1],'finger',s<0)
    # Turned-back cuffs rise into a pitched sleeve. Fabric gathers towards elbow.
    folds=[(1150,-14,0,3,9,8),(1181,18,.7,0,11,10),(1208,-17,.1,-1.1,9,9),(1230,28,-.3,2.6,7,13),(1272,-24,.7,0,8,16),(1320,27,.8,-2,5,19)]
    rr=[rows[-1]]
    for j,(z0,r,d) in enumerate([(1096,49,51),(1093,56,58),(1099,59,61),(1112,60,61),(1119,58,60),(1125,61,64),(1133,62,64),(1142,59,60),(1146,52,54),(1153,51,56),(1162,54,59),(1172,55,59),(1185,52,57),(1198,52,56),(1210,49,57),(1224,51,57),(1242,50,57),(1266,52,59),(1291,54,62),(1319,56,64),(1347,57,66),(1368,56,65)]):
        def fn(a):
            u=sin(a);q=-cos(a)
            x,y=interp(z0,[(1080,302,-11),(1155,269,15),(1180,258,20),(1300,215,5),(1370,192,1)])
            z=z0+(.35*u-.20*q*sat((1190-z0)/65))*r+6*s*sat((1210-z0)/75)+4*sin(3*a+z0*.06+s)
            f=2*sin(5*a+s+.012*z)+1.6*cos(4*a-z*.028)
            for mid,slope,b,az,amp,sz in folds:
                b=(z-mid-slope*sin(a+b+s*.41)-3*s)/sz
                f+=1.59*amp*(G(b)-.63*G(b-1.25))*G(1.6*sin((a-az)*.5))*sat((z0-1142)/20)
            xyz=(s*(x+u*(r+f)),y+q*(d+f),z)
            if z0>1290:
                target=V[join[round(24*a/tau)%24]]
                # Blend toward the sewn armhole; pull outer deltoid into the shoulder.
                blend=sat((z0-1290)/92)**1.8
                xyz=tuple(lerp(k,m,blend) for k,m in zip(xyz,target))
                xyz=(xyz[0]+s*25*blend,xyz[1]+q*7*blend,xyz[2]+blend*(6*u+4))
            return xyz
        rr.append(cylrow(24,fn,w,0))
    patch(rr[:10],'cuff',s<0);patch(rr[9:]+[join],'shirt',s<0)
def torso():
    first=legs()
    # Start torso chart on anterior axis. Necks of the vest and shirt are cut down in front.
    rr=[first]
    for j,(z,wx,df,db) in enumerate([
        (902,182,104,123),(931,177,104,119),(965,166,103,109),(987,156,99,102),(992,161,105,107),(1002,160,104,106),(1028,155,101,102),(1034,154,99,100),(1036,145,94,93),
        (1045,149,98,96),(1054,151,98,95),(1066,142,95,93),(1072,149,103,99),(1078,156,109,105),(1088,158,111,105),(1100,158,110,105),(1132,155,110,103),(1170,158,116,102),(1206,161,126,102),(1234,164,139,102),(1258,166,147,101),(1277,161,149,100),(1301,157,145,98),(1327,154,134,96),(1356,154,120,93),(1384,150,101,84),(1410,140,81,72),(1421,111,72,69),(1431,89,65,61),(1440,68,59,55),(1448,59,54,51),(1458,55,52,48),(1478,51,49,45),(1498,49,49,45),(1518,48,50,47)]):
        def fn(a):
            c=cos(a);t=sin(a)
            f=0
            if 1037<=z<=1066:f=4*sin(11*a+z*.08)+2*cos(16*a-z*.08)
            if z<990:f=1.8*sin(8*a+z*.04)+1.7*sin(12*a-z*.026)
            if 1086<z<1410:f=1.2*sin(7*a+.03*z)+.8*cos(9*a-.04*z)
            p=lerp(.94,.72,smooth((z-1060)/40)*smooth((1440-z)/100))
            x=(wx+f)*powr(t,p)
            y=-(f+(df if c>0 else db))*powr(c,p)-12*smooth((z-1405)/83)
            zz=z
            if z>=1258:
                zz-=smooth((z-1258)/95)*sat((1444-z)/38)*max(0,abs(t)-.58)*43
                if z>=1327:zz-=max(0,c)**9*min(40,(z-1327)*.46,46*sat((1490-z)/64))
            if z>1430:
                y-=4*G((abs(t)-.56)/.21)*max(0,c)*sat((z-1420)/45)
            zz+=12*smooth((z-1310)/88)*smooth((1518-z)/88)
            if z>1440:
                y+=3*G(x/14)*max(0,c)
                x*=1-.065*G((z-1480)/35)
            return x,y,zz
        def wt(x,y,z):
            ww=trunk(z)
            k=smooth((abs(x)-72)/118)*smooth((z-1260)/116)
            if k>0:
                ww={b:a*(1-k) for b,a in ww.items()};ww['clavicle'+side(x)]=k
            return ww
        rr.append(cylrow(36,fn,wt,0))
    for a,b,tag in [(0,4,'waist'),(4,9,'belt'),(9,12,'tuck'),(12,27,'vest'),(27,30,'yoke'),(30,35,'neck')]:
        patch(rr[a:b+1],tag,head=int(tag=='neck'),skip=lambda i,j:21<=j+a<27 and (6<=i<12 or 24<=i<30))
    for s in [1,-1]:
        def ix(i,j):return rr[j][i*s%36]
        join=[ix(6,j) for j in range(24,27)]+[ix(i,27) for i in range(6,12)]+[ix(12,j) for j in range(27,21,-1)]+[ix(i,21) for i in range(12,6,-1)]+[ix(6,j) for j in range(21,24)]
        arms(s,join)
    return rr[-1]
# Skull, jaw and periorbital relief
profile=[
 (1518,27,86,24,-41),(1523,35,100,29,-35),(1529,41,107,36,-29),(1536,47,109,44,-22),
 (1545,53,107,55,-15),(1553,58,104,62,-10),(1560,62,105,68,-6),(1568,64,106,73,-4),
 (1577,65,106,79,-4),(1586,66,105,83,-3),(1598,68,103,88,-3),(1610,71,100,92,-3),
 (1621,72,100,94,-3),(1632,71,98,96,-3),(1640,70,98,97,-3),(1649,70,102,98,-4),
 (1657,71,104,97,-4),(1670,73,103,96,-3),(1686,74,100,93,-2),(1700,74,95,89,0),
 (1713,71,85,84,1),(1726,65,70,76,3),(1737,56,54,62,4),(1746,41,38,48,7),(1752,28,23,34,8),(1755,14,9,19,8),(1756,4,-4,10,8)]
def facepoint(a,z):
    # Anatomical sections include jaw angle, temporal plane and cranial vault
    if a>pi:a-=tau
    q=abs(a)
    t=a*pi/2/(2*pi/3) if q<2*pi/3 else copysign(pi/2+(q-2*pi/3)*1.5,a)
    k=cos(t);u=sin(t)
    zi=z
    z+=smooth((1608-z)/89)*(1-max(k,0)**2)*29
    rx,df,db,yc=interp(z,profile)
    if zi<1578:
        b=smooth((1578-zi)/59)
        rx*=1-.235*b*(1-max(k,0)**2)
        db*=1-.24*b
        z-=9*b*max(0,-k)
    # slightly squared jaw, flatter face plane
    x=rx*u
    y=yc-(df+yc if k>0 else db-yc)*powr(k,lerp(.70,.97,smooth((z-1650)/65)) if k>0 else .97)
    if k>0:
        X=abs(x-.7)
        # nose: bony dorsum, lateral cartilage, rounded tip, alae, columella
        ht,width=interp(z,[(1578,0,6),(1584,3,6),(1588,10,6),(1591,17,9),(1596,24,10),(1600,25,10),(1605,22,10),(1615,16,9),(1631,10,9),(1644,6,11),(1660,0,14)])
        d=ht*G(X/width)+9*G((X-11.4)/5)*G((z-1594)/6.8)-3.7*G((X-8.5)/3.4)*G((z-1590)/2.2)
        d-=2*G((X-17)/2.5)*G((z-1592)/6)
        d+=1.8*G((X-4)/2.2)*G((z-1580)/8)
        # mouth planes with double crest and lower vermilion
        m=z-1567.9+.8*G(X/3)-.5*G((X-10)/5)+1.8*(X/23)**4
        d+=(4.8*G((m-3.3-.8*G((X-6)/4))/3.7)+6*G((m+4)/4.8)-2.9*G(m/1.22)-2.3*G((m+10)/3.6))*G((X/20)**2)
        d-=2.8*G((X-23.4)/3.5)*G((z-1567)/3.7)
        d+=3.7*G(X/19)*G((z-1539)/9)
        d-=1.5*G((X-(17+.36*(1591-z)))/2.8)*G((z-1580)/15)
        # infraorbital depression and malar volume 
        d+=5.9*G((X-42)/18)*G((z-1612)/14)-3.7*G((X-47)/17)*G((z-1583)/18)
        e=X-31.2;dy=z-1636-.095*e
        d-=8.4*G(e/22)*G((dy-2)/13)
        d+=8.1*G(e/14)*G(dy/8.2)
        s=max(0,1-(e/15)**2)**.62
        d+=G((e/15)**3)*(2.2*G((dy-5.1*s)/1.7)+1.55*G((dy+4.6*s)/1.55)-1.55*G((dy-8*s)/1.35))
        d-=1.6*G((dy+9)/2.4)*G((e+2)/15)
        d+=4.7*G((dy-15-.15*e)/5.8)*G(e/23)+1.8*G((X-6)/3)*G((z-1655)/10)
        y-=d*min(1,k*3)
    # slicked up hair sweeps from nape and temples toward knot
    border=interp(abs(t),[(0,1706),(.45,1709),(.8,1694),(1.06,1673),(1.24,1644),(1.48,1628),(1.68,1602),(1.92,1574),(2.35,1553),(3.15,1547)])[0]+2*sin(a*10)
    hair=smooth((z-border+2)/9)*sat((1758-z)/15)
    phase=t+.14*sin(z*.051+2*t)*sin(t)+.08*sin(t*4+z*.016)
    comb=sin(18*phase+.02*z)+.64*sin(31*phase-z*.02)+.38*cos(44*phase+.051*z)
    lift=G((zi-1709)/26)*G((q-1.12)/1.18)
    rr=hair*(6+1.45*comb+lift*7.1+1.6*sin(7*t+z*.085))
    x+=rr*u
    y-=rr*k
    z+=hair*(2.8+smooth((zi-1680)/50)*(3.4+comb*1.43)+lift*3.2)
    # continuous temples and jaw, angled neckline
    jaw=smooth((1570-zi)/50)
    x+=jaw*2.8*u
    y-=2.3*jaw*max(k,0)
    z-=8*sat((1730-zi)/68)
    z-=jaw*4.8*abs(u)
    return x,y,z
def head(neck):
    levels=[1519,1523,1528,1533,1539,1546,1551,1555,1559,1562,1565,1567,1568.5,1570,1573,1576,1580,1584,1587,1589,1591,1593,1596,1599,1602,1606,1611,1616,1620,1624,1627,1629,1631,1633,1635,1637,1639,1641,1643,1645,1648,1652,1656,1661,1666,1672,1679,1686,1693,1699,1705,1710,1716,1722,1728,1734,1739,1744,1748,1752,1755,1756]
    rr=[]
    for z in levels:
        n=72 if z<1686 else 144
        r=cylrow(n,lambda a:facepoint(a,z),lambda x,y,z:'head' if z>1535 or y<-65 else {'head':.76,'neck':.24},0)
        rr.append(r[n//2:]+r[:n//2])
    # roll underside of mandible into throat
    top=neck[18:]+neck[:18]
    bridge=[]
    for i in range(72):
        p=np.array(V[top[i//2]]) if not i%2 else .5*(np.array(V[top[i//2]])+V[top[(i//2+1)%36]])
        q=np.array(V[rr[0][i]])
        bridge.append(v(.52*p+.48*q+[0,0,-4*max(0,cos(tau*i/72-pi))],{'neck':.42,'head':.58}))
    patch([[i for i in top for _ in range(2)],bridge,rr[0]],'jaw',head=1)
    j=levels.index(1686)
    patch(rr[:j],'face',head=1,scale=1.17,vspacing=[z-1519 for z in levels[:j]])
    patch([[i for i in rr[j-1] for _ in range(2)]]+rr[j:],'crown',head=1,scale=1.24,vspacing=[(z-levels[j-1])*1.44 for z in levels[j-1:]])
    cap(rr[-1],'hair',head=1)
    for s in (-1,1):
        # ear with rolled helix, conchal bowl and earlobe
        rows=[]
        for r,b in [(1,65),(.97,74),(.86,82),(.72,81),(.6,77),(.44,79),(.29,77),(.12,76)]:
            def fn(a):
                z=1611+29*r*sin(a)
                y=-6+r*16*cos(a)*(1+.19*sin(a))+.19*(z-1619)
                return s*(b+(.055*(z-1610)+1.7*cos(a))*r),y,z
            rows.append(cylrow(20,fn,'head'))
        patch(rows,'ear',s<0,head=1);cap(rows[-1],'ear',s<0,1)
    # asymmetric tucked knot with scalloped strands wrapped around its axis
    rr=[]
    for j,(z,r,cy) in enumerate([(1722,34,59),(1732,32,61),(1738,37,60),(1746,45,58),(1755,47,56),(1764,43,54),(1772,35,53),(1777,26,54),(1778,16,55),(1772,7,56)]):
        def fn(a):
            b=a-.112*j
            R=r+3.2*sin(5*a)+1.2*cos(9*a)
            return 4+R*sin(b),cy-R*.9*cos(b),z+(2*sin(a*4)+1.1*sin(7*a))*sat((1781-z)/8)
        rr.append(cylrow(32,fn,'head'))
    patch(rr,'bun',head=1);cap(rr[-1],'hair',head=1)
    for s in (1,-1):
        for k in range(2):
            pts=[(s*x,y,z+3*s*k) for x,y,z in ([(61,-43,1689),(75,-47,1671),(78,-46,1645),(73,-49,1629),(68,-56,1619),(70,-56,1608),(62,-39,1600)] if not k else [(64,37,1675),(84,28,1660),(85,8,1653),(86,14,1639),(81,32,1624),(81,32,1608),(67,18,1592)])]
            for _ in range(2):
                pts=[pts[0]]+[tuple(lerp(a,b,t) for a,b in zip(u,v)) for u,v in zip(pts,pts[1:]) for t in (.25,.75)]+[pts[-1]]
            strand(pts,[3.05+2.5*(1-i/len(pts))**4 for i in range(len(pts))],'lock','head',(1,0,0),6,1)
    # Folded tail swept around the knot
    for k in range(3):
        points=[]
        for i in range(15):
            a=-.88+k*2.09+i*.181
            z=1732+2.8*i+6*sin(i*.29)
            r=interp(z,[(1732,31),(1746,44),(1755,47),(1764,43),(1772,33),(1779,13)])[0]
            points.append((4+sin(a)*(r+3),55-cos(a)*(r+3)*.91,z+1.5))
        strand(points,[7+3*sin(i*pi/14) for i in range(15)],'lock','head',(0,0,1),8,1,.67)
def tailor():
    # pattern fitting to the actual outside of the double-curved vest
    from mathutils.bvhtree import BVHTree
    shell=BVHTree.FromPolygons(V,[f for f,u,ch in F if charts[ch][0] in ('tuck','vest','yoke','neck','waist','trousers','belt')])
    def depth(x,z,b=-1):
        a=shell.ray_cast((x,b*300,z),(0,-b,0))[0]
        return a.y if a else b*91
    def weight(x,y,z):return trunk(min(z,1438))
    # Padded perimeter of a sewn-on panel; the open underside follows the garment
    def panel(tag,fn,w=weight,flip=False,n=9,m=1):
        ux=[0,.015]+[.03+.94*i/(n-1) for i in range(n)]+[.985,1.]
        vy=[0,.05]+[.13+.74*i/m for i in range(m+1)]+[.95,1]
        rows=[]
        for j,b in enumerate(vy):
            row=[]
            for i,a in enumerate(ux):
                d=min(j,i,len(vy)-1-j,len(ux)-1-i)
                p=fn(a,b,[0,.79,1][min(2,d)])
                row.append(v(p,w(*p) if callable(w) else w))
            rows.append(row)
        patch(rows,tag,flip,False)
    for b in [-1,1]:
        for k in range(4):
            def fn(a,h,d):
                x=(a-.5)*(242 if not k else 216)
                z=(1249+54*h+4*G(x/80)) if not k else 1079+44*(k-1)+13+23*h
                y=depth(x,z,b)+b*(d*(6.8 if not k else 8+2*cos(x*.12))-1.2*(1-d))
                return x,y,z
            panel('band' if not k else 'web',fn,flip=b>0,n=13,m=2 if not k else 1)
        if b==1:
            for s in [1,-1]:
                def fn(a,h,d):
                    x=s*(38+a*104-7*h);z=864+85*h+14*abs(2*a-1)*(1-h)-8*a
                    return x,depth(x,z,1)+d*7,z
                panel('pocket',fn,lambda x,y,z:legw(s,x,y,z),s>0,n=6,m=4)
    # Over-shoulder harness, stitched return ends
    armor=BVHTree.FromPolygons(V,[f for f,u,ch in F if charts[ch][0] in ('vest','yoke','shirt')])
    for s in [1,-1]:
        path=[(-127,1319),(-124,1332),(-117,1347),(-100,1372),(-84,1394),(-61,1413),(-39,1425),(-14,1430),(16,1430),(45,1424),(67,1410),(83,1392),(95,1362),(98,1346),(101,1320)]
        def harness(x,y,z):
            q=smooth((abs(x)-72)/118)*smooth((z-1260)/116)
            return {'chest2':1-q,'clavicle'+side(x):q}
        rr=[]
        for j,(y,z) in enumerate(path):
            t=pi*j/(len(path)-1);r=[]
            for u,d in [(-1,-5),(-1,4),(-.86,7),(0,9),(.86,7),(1,4),(1,-5)]:
                x=s*(100+9*sin(t)+u*25)
                yy=y-cos(t)*d+u*9*cos(t)
                zz=z+sin(t)*(d-10*u)+9
                dr=(0,-cos(t),sin(t))
                hit=armor.ray_cast((x,yy+dr[1]*115,zz+dr[2]*115),(0,-dr[1],-dr[2]))[0]
                if hit:
                    gap=1+d if d>0 else -1
                    yy=hit.y+gap*dr[1]
                    zz=hit.z+gap*dr[2]
                r.append(v((x,yy,zz),harness(x,yy,zz)))
            rr.append(r)
        patch(rr,'strap',s<0,False)
        for j in [0,-1]:
            cap(rr[j],'web',flip=(s==1)^(j==-1))
        pts=[]
        for cx,cz,a0 in [(20,8,0),(-20,8,90),(-20,-8,180),(20,-8,270)]:
            for a in range(a0,a0+91,45):
                x=cx+6*cos(radians(a));z=cz+5*sin(radians(a))
                X=s*(101+x);Z=1349+z
                pts.append((X,depth(X,Z)-14,Z))
        strand(pts,4.2,'blued',harness,(0,-1,.5),7,close=True)
        # Side closure
        for i in range(2):
            def fn(a,h,d):
                y=80*(a-.5);z=1094+i*51+40*h
                hit=shell.ray_cast((s*250,y,z),(-s,0,0))[0]
                return (hit.x if hit else 150*s)+s*d*8,y,z
            panel('sideweb',fn,flip=s<0,n=4)
    # Open collar, crest and points
    for s in [1,-1]:
        rr=[]
        for k,(x,y,z,X,Y,Z) in enumerate([(16,-74,1424,67,-117,1364),(24,-74,1438,77,-109,1379),(36,-66,1456,86,-91,1392),(50,-48,1471,91,-69,1403),(57,-26,1476,92,-41,1412),(58,0,1479,89,-9,1418),(50,24,1480,77,24,1423),(32,39,1480,49,55,1427),(0,45,1480,0,66,1429)]):
            r=[]
            for u,d in [(.03,-6),(0,0),(.05,2),(.21,4),(.57,5),(.94,3),(1,0),(.97,-7)]:
                a=k*.355
                r.append(v((s*(lerp(x,X,u)+d*sin(a)),lerp(y,Y,u)-d*cos(a),lerp(z,Z,u)+d*.6+10),'chest2'))
            rr.append(r)
        patch(rr,'collar',s<0,False)
        cap(rr[0],'shirt',flip=s>0)
        strand([(s*8,-108,1380),(s*16,-103,1390),(s*31,-95,1406),(s*42,-86,1419),(s*46,-70,1433),(s*52,-49,1457)],[11,12,13,12,11,9],'tie',weight,(1,0,-.7),8,flat=.63)
    rr=[]
    for z,x,y,w in [(1030,25,-128,3.2),(1039,25,-129,13),(1056,24,-131,27),(1062,24,-132,28),(1098,21,-135,27),(1130,20,-138,26),(1178,16,-144,25),(1229,12,-167,24),(1263,11,-171,23),(1295,9,-167,22),(1327,6,-155,20),(1348,4,-142,16),(1365,4,-129,11)]:
        rr.append(cylrow(16,lambda a:(x+w*.94*powr(sin(a),.65),y-5*powr(cos(a),.6)+3*sin(a)*sin(z*.024)+3*cos(2*pi*sin(a))*G((z-1345)/40),z-2*sin(a)),weight))
    patch(rr,'tie');cap(rr[0],'tie',True)
    rr=[]
    for z,x,y,w,d in [(1357,4,-130,12,8),(1361,4,-131,14,11),(1381,1,-113,21,14),(1388,0,-108,19,12),(1390,0,-107,14,8)]:
        rr.append(cylrow(14,lambda a:(x+w*powr(sin(a),.77),y-d*powr(cos(a),.77),z),weight))
    patch(rr,'knot');cap(rr[-1],'knot')
    # belt hardware and keepers
    pts=[]
    for cx,cz,a0 in [(26,16,0),(-26,16,90),(-26,-16,180),(26,-16,270)]:
        for a in range(a0,a0+91,30):pts.append((cx+7*cos(radians(a)),-112,1011+cz+7*sin(radians(a))))
    strand(pts,4.6,'brass',weight,(0,1,0),8,close=True)
    strand([(-33,-112,1011),(-24,-115,1011),(10,-114,1011),(13,-103,1011)],3.6,'brass',weight,(0,1,0),8)
    for x,b in [(-91,-1),(46,-1),(94,-1),(122,1),(-122,1),(0,1)]:
        def fn(a,h,d):
            z=983+55*h;X=x+(a-.5)*16
            return X,depth(X,z,b)+b*(d*13-2),z
        panel('keeper',fn,n=2,m=2,flip=b==1)
    # Belt cases with gussets and scalloped snap flaps
    for a,w,h in [(-1.24,40,120),(-2.17,46,75),(1.86,31,85)]:
        u=np.array([cos(a),sin(a),0]);n=np.array([sin(a),-cos(a),0])
        o=np.array([153*sin(a),-104*cos(a),1028])
        def local(x,y,z):return o+x*u+y*n+np.array([0,0,z+.07*x])
        rr=[]
        for z,sz,d in [(-h,.82,14),(-h+4,.95,20),(-h+12,1,23),(-h*.45,1,21),(-14,.96,20),(-3,.93,18),(1,.84,13)]:
            rr.append(cylrow(16,lambda t:local(w*sz*powr(sin(t),.48),29-d*powr(cos(t),.45)-z*.11,z),weight))
        patch(rr,'pouch');cap(rr[-1],'leather');cap(rr[0],'leather',True)
        def flap(t,g,d):
            x=(t-.5)*w*2
            z=-56+14*(2*t-1)**2
            y,Z=interp(g,[(0,54,z),(.47,54,-15),(.68,46,2),(.83,28,6),(1,6,0)])
            return local(x,y+(d*8-4)*(1-g),Z+d*6*g)
        panel('flap',flap,weight,False,6,5)
        strand([local(0,55,-39),local(0,62,-39),local(0,64,-39)],[8,8,6],'brass',weight,(1,0,0),12,caps=True)
    # wristwatch, recessed enamel dial
    ww=lambda x,y,z:handw(1,x,y,z)
    p=np.array([371,-52,981]);n=np.array([.92,.1,.37]);u=np.array([-.10,1,0]);q=np.cross(n,u)
    rows=[]
    for d,r in [(-5,17),(0,21),(7,21),(10,20),(10,17),(8,16)]:
        rows.append(cylrow(32,lambda a:p+d*n+r*(cos(a)*u+sin(a)*q),ww))
    patch(rows,'steel');cap(rows[-1],'dial')
    strand([p+19*u+4*n,p+25*u+4*n],4,'steel',ww,(0,0,1),10,caps=True)
