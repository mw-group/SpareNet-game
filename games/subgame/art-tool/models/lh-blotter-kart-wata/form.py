"""Wata. Lofted by hand in metres. All patches are sewn by shared index,
including the shoulder and ear loops, the steering column and the stamp teeth."""
import math, numpy as np
from math import pi,sin,cos,sqrt
from collections import defaultdict,Counter
V=[];W=[];F=[]
def vert(x,y,z,w=0):
    V.append((x,y,z));W.append({w:1.} if type(w)==int else w)
    return len(V)-1
def blend(a,b,w):return {a:1.-w,b:w}
def face(key,vs,uv):
    if len(vs)==3:
        F.append((key,tuple(vs),tuple(uv)))
    else:
        def dst(a,b):
            return sum((u-v)**2 for u,v in zip(V[vs[a]],V[vs[b]]))
        split=0 if dst(0,2)<1.04*dst(1,3) else 1
        for k in [0,2]:
            idx=[(i+split+k)%4 for i in range(3)]
            face(key,[vs[i] for i in idx],[uv[i] for i in idx])
def wrap(n):return (n+pi)%(2*pi)-pi
def row(key,a,b,y0,y1,x0,x1,skip=(),offset=0,us=None):
    n=len(a)
    if us is None:us=np.linspace(x0,x1,n+1)
    for i in range(n):
        j=(i+offset)%n;k=(j+1)%n
        if j in skip:continue
        face(key,[a[j],a[k],b[k],b[j]],[(us[i],y0),(us[i+1],y0),(us[i+1],y1),(us[i],y1)])
def endrow(key,a,v,y0,y1,x0,x1,offset=0):
    n=len(a)
    for i in range(n):
        j=(i+offset)%n
        face(key,[a[j],a[(j+1)%n],v],[(x0+(x1-x0)*u/n,y) for u,y in [(i,y0),(i+1,y0),(i+.5,y1)]])
def cut(rings,lo,k,n=20):
    return [rings[lo+i][(k+j)%n] for i,j in [(1,1),(2,1),(2,0),(2,-1),(1,-1),(0,-1),(0,0),(0,1)]]
def lobe(t,c,w):
    return math.exp(-.5*(wrap(t-c)/w)**2)
def fleece(t):
    return 1.322+.078*cos(t)-.023*sin(3*t+.35)-.014*sin(5*t-.35)-.009*cos(7*t+.4)
def driver():
    # Puffed fleece tunic. The upper four rings are the folded kerchief.
    n=20;ts=np.arange(n)*(2*pi/n)
    body=[]
    for i,(rx,ry,y,z,p) in enumerate([
        (.168,.125,.232,.536,886),(.242,.18,.231,.566,870),(.293,.214,.231,.642,850),
        (.303,.226,.230,.712,833),(.293,.213,.227,.778,817),
        (.276,.219,.226,.820,806),(.287,.196,.226,.882,793),(.252,.174,.221,.930,778),
        (.202,.146,.215,.965,761),(.161,.124,.207,.983,748),(.171,.139,.207,.997,736),
        (.169,.142,.205,1.022,721),(.143,.12,.203,1.034,705)]):
        r=[]
        for j,t in enumerate(ts):
            if (i==6 and j in (4,16)) or (i==10 and j==10):r.append(None);continue
            a=t+.06*sin(i*1.57) if 2<=i<=4 else t
            d=(.029*sin(t*5+i*.85)+.027*cos(t*7-i*.5))*(1 if 2<=i<=7 else .14)
            x=rx*(1+d)*sin(a);h=y-ry*(1+d)*cos(a)
            dz=(.009*sin(4*a+i*1.2)+.008*cos(6*a-i)) if i in [3,4,5,6,7,8] else 0
            if 5<=i<=7 and j in (3,4,5,15,16,17):
                l=(abs(j if j<=10 else j-20)-4)
                x=(1 if j<=10 else -1)*([.258,.274,.248][i-5]+.025*l-.011*abs(l))
                h=.154+l*(.06 if i!=6 else .077)
                dz=-.011*abs(l)*(i-6)+(.007 if i==7 else 0)
            if i==7:dz-=lobe(t,0,.56)*.023
            if i>=8:
                dz-=lobe(t,-.06,.35)*[.045,.078,.064,.025,.007][i-8]
                dz+=.005*sin(3*t+i)
                h-=lobe(t,0,.48)*[.032,.082,.071,.042,0][i-8]
            wt=blend(0,1,[.10,.43,.86][i]) if i<=2 else 1 if i<=8 else blend(1,2,[.11,.26,.47,.68][i-9])
            if 5<=i<=7 and j in (3,4,5,15,16,17):
                wt=blend(1,4 if j<10 else 3,.08)
                h+=.022
            r.append(vert(x,h,z+dz,wt))
        body.append(r)
        if i:row('body',body[-2],r,prev,p,6,410,([3,4,15,16] if i in (6,7) else [9,10] if i in (10,11) else []),10)
        prev=p
    endrow('body',body[0],vert(0,.235,.529,blend(0,1,.08)),886,891,6,410)
    for s in [1,-1]:
        # The plane of each loop turns through the crook at the elbow.
        k=4*s;arm=2+(1 if s<0 else 2)
        last=cut(body,5,k)
        if s<0:last=[last[(4-l)%8] for l in range(8)]
        x0=420 if s>0 else 676
        prev=0
        for i,(x,y,z,ang,rx,rz,weight,u) in enumerate([
            (.289,.173,.883,80,.067,.067,.26,17),
            (.32,.155,.877,69,.052,.053,.56,29),
            (.349,.102,.853,30,.049,.049,.92,49),
            (.362,.042,.811,16,.048,.051,1.,78),
            (.364,.006,.795,-7,.049,.049,1.,98),
            (.350,-.031,.794,-35,.048,.049,1.,111),
            (.316,-.063,.801,-56,.044,.045,1.,134),
            (.258,-.093,.817,-61,.039,.041,1.,165),
            (.24,-.101,.823,-54,.047,.049,1.,174),
            (.222,-.115,.828,-44,.053,.060,1.,187),
            (.201,-.136,.837,-32,.051,.064,1.,205),
            (.192,-.154,.841,-21,.041,.052,1.,223),
            (.185,-.165,.842,-16,.027,.037,1.,235)]):
            r=[]
            for a in range(8):
                t=a*pi/4;angle=ang*pi/180
                b=cos(t)*rx
                # little paired lobes on the gripping end
                q=.009*abs(sin(t))**.5 if i>=11 else 0
                xx=x+cos(angle)*b;yy=y+sin(angle)*b-q;zz=z+sin(t)*rz
                if i>=10:
                    # Thumb side passes over the top of the rim. Recess underneath.
                    reach=[.010,.023,.036][i-10]
                    yy-=reach*(.56+.43*sin(t)+.09*cos(t))
                if i<3:
                    zz-=[.008,.002,.002][i]*max(0,sin(t))
                r.append(vert(s*xx,yy,zz,blend(1,arm,weight)))
            row('arm',last,r,x0+prev,x0+u,704,820,offset=6)
            last=r;prev=u
        endrow('arm',r,vert(s*.181,-.203,.846,arm),x0+235,x0+246,704,820,offset=6)
    # Continuous neck and dark pear-shaped muzzle
    head=[body[-1]]
    for i,(rx,ry,y,z,p,we) in enumerate([
        (.137,.126,.182,1.049,264,.86),(.166,.175,.173,1.068,241,.96),
        (.194,.202,.172,1.104,210,1),(.203,.215,.174,1.158,175,1),
        (.201,.206,.176,1.221,134,1),(.191,.193,.181,1.283,93,1),
        (.179,.177,.188,1.338,54,1),(.161,.163,.198,1.39,6,1)]):
        r=[]
        for j,t in enumerate(ts):
            if i==4 and j in (5,15):r.append(None);continue
            he=fleece(t)
            zz=z
            if i==7:zz=he
            if i==6:zz=he-.021
            if i in [4,5]:zz=min(zz,he-(.069 if i==4 else .042))
            if j in [4,5,6,14,15,16] and i in [3,5]:
                zz+=(.013 if i==3 else -.009)*int(j not in (5,15))
            if i<=1:zz-=lobe(t,0,.5)*.005
            yy=y-ry*cos(t)-(.006 if i in (1,4) else .020 if i in (2,3) else 0)*lobe(t,0,.37)
            r.append(vert(rx*sin(t),yy,zz,blend(1,2,we)))
        head.append(r)
        u=[562,574,588,604,620,640,662,692,724,757,790,823,856,888,918,940,960,976,992,1006,1018]
        row('face',head[-2],r,273 if i==0 else prev,p,562,1018,([4,5,14,15] if i in (4,5) else []),10,u)
        prev=p
    for s in [1,-1]:
        last=cut(head,4,5*s)
        if s<0:last=[last[(4-l)%8] for l in range(8)]
        prev=0
        x0=420 if s==1 else 554
        for i,(x,y,z,ry,rz,u) in enumerate([
            (.224,.181,1.205,.040,.046,17),(.251,.142,1.188,.034,.055,42),
            (.29,.120,1.155,.034,.058,71),(.325,.114,1.136,.028,.047,97),
            (.347,.112,1.13,.021,.026,113)]):
            r=[]
            for a in range(8):
                t=a*pi/4
                r.append(vert(s*(x+(.017 if i in (1,2,3) else .009)*sin(t)+.006*cos(t)),y+ry*cos(t)+.012*sin(t)+(.007 if a==4 else 0),z+rz*sin(t),2))
            row('ear',last,r,x0+prev,x0+u,830,920,offset=0)
            last=r;prev=u
        endrow('ear',r,vert(.355*s,.111,1.129,2),x0+113,x0+124,830,920)
    # Overhanging lobes of the swept crown. Off-axis pole, staggered valleys
    # and a curling lower lip, sweeping back and to the left.
    last=head[-1]
    prev=277
    for i,(rx,ry,y,z,frac,turn,bulge,p) in enumerate([
        (.216,.218,.213,1.298,.99,0,.48,250),
        (.247,.252,.219,1.306,.96,.015,.76,221),
        (.272,.276,.223,1.35,.82,.07,1.,188),
        (.289,.273,.23,1.403,.65,.137,1.,151),
        (.273,.232,.245,1.45,.51,.171,.92,114),
        (.227,.199,.245,1.511,.27,.137,.72,81),
        (.17,.147,.24,1.552,.1,.042,.50,50),
        (.087,.082,.24,1.585,0,-.098,.25,23)]):
        r=[]
        for j,t in enumerate(ts):
            a=t+turn
            w=wrap(t)
            scallop=.090*cos(5*t-.78)+.056*sin(3*t+.5)+.028*cos(8*t+.35)-.035*lobe(t,-.63,.24)
            d=bulge*scallop-.15*lobe(abs(t if t<pi else t-2*pi),2.18,.28)*max(0,1-abs(i-2.4)*.34)
            zz=z+frac*(fleece(t)-1.298)+(.017*sin(4*t-.5)+.01*cos(5*t-.72))*bulge*(i/6)
            # Pinch low between puffs and throw the central curl over the brow.
            wave=(.038*lobe(t,-.37,.155)-.021*lobe(t,.31,.32)+.019*lobe(t,.98,.19)-.017*lobe(t,-1.28,.24))
            zz+=wave*[.29,.67,.78,.42,.14,0,0,0][i]
            zz+=.016*lobe(t,2.83,.26)*frac
            d+=(-.099*lobe(t,-.32,.17)+.038*lobe(t,.22,.34)-.056*lobe(t,.96,.13)+.065*lobe(t,-.96,.29)+.032*lobe(t,1.37,.23))*bulge
            d+=(-.058*lobe(t,-2.84,.14)+.045*lobe(t,3.03,.22))*(1 if 1<=i<=6 else .4)
            zz+=(-.023*lobe(t,.99,.32)+.01*cos(4*t-.7))*(1 if 4<=i<=6 else 0)
            if i==0:zz+=.002
            if i==1:zz-=.016
            if i>=6:zz=min(1.595,zz)
            x=rx*(1+d)*sin(a)-.042*(i/7)**1.8
            yy=y-ry*(1+d)*cos(a)-.028*lobe(t,.25,.7)*bulge
            r.append(vert(x,yy,zz,2))
        row('wool',last,r,prev,p,6,552,offset=10)
        last=r;prev=p
    endrow('wool',r,vert(-.045,.24,1.60107421875,2),prev,6,6,552,offset=10)
    scarf(body)
def scarf(body):
    # Gather the cloth in a knot, then split into two pointed silk ends.
    last=cut(body,9,10)
    last=[last[(4-l)%8] for l in range(8)]
    rs=[last];p=949
    for i,(wid,y,z,h,q) in enumerate([(.042,.379,1.002,.036,936),(.046,.414,1.002,.039,917),(.032,.430,1.002,.029,906)]):
        r=[vert(wid*cos(t),y,z+h*sin(t),1) for t in np.arange(8)*pi/4]
        row('knot',last,r,p,q,320,410,[7,0,3,4] if i==1 else [])
        rs.append(r);last=r;p=q
    endrow('knot',last,vert(0,.436,1.002,1),p,901,320,410)
    for s in [-1,1]:
        x0=690 if s==-1 else 755
        u=0 if s==1 else 4
        last=[rs[i][(u+j*s)%8] for i,j in [(1,1),(2,1),(2,0),(2,-1),(1,-1),(1,0)]]
        prev=966
        for x,y,z,w,d,p in [(.067,.42,.986,.036,.015,977),(.104,.45,.939,.045,.016,996),(.144,.460,.912,.024,.012,1010)]:
            f=(x/.14)**2 if s==-1 else 0
            r=[]
            for k in range(6):
                a=k*pi/3-.41
                r.append(vert(s*(x+cos(a)*w*(.65-.35*f)),y+sin(a)*d-.011*cos(a)-f*.008,z+w*cos(a)*(.7+.25*f)+.04*f,1))
            row('tie',last,r,prev,p,x0,x0+55)
            last=r;prev=p
        endrow('tie',r,vert(s*.172,.454-.01*f,.896+.044*f,1),p,1018,x0,x0+55)
def kart():
    n=36
    rings=[]
    # Underlip, fluted dial, rolled shoulder, inside lip and cockpit.
    for m,(r,z,v) in enumerate([
        (.809,.365,198),(.842,.383,186),(.859,.510,143),(.853,.57,125),(.824,.625,108),
        (.748,.674,88),(.641,.69,63),(.532,.685,39),(.487,.654,25),(.465,.541,7),(.432,.518,0)]):
        a=[]
        for i in range(n):
            if m in (5,6) and i in (0,1):a.append(None);continue
            t=2*pi*(i-.5)/n
            a.append(vert(r*sin(t),-r*cos(t)+max(0,-cos(t))**2*max(0,m-6)*(.020 if m<9 else .012),z))
        rings.append(a)
        if m:
            for j in range(36):
                k=(j+1)%36
                off=(j+9)%36
                y0=288 if off<18 else 496
                x0=6+1012*(off%18)/18
                x1=x0+1012/18
                if m==2 and j%2==0:
                    # Individual hard candy keys. The side reveal is folded into
                    # the UV border so all 18 grow out of the shell itself.
                    t=2*pi*j/n;prev=[rings[1][j],rings[1][k],a[k],a[j]]
                    for ll,(rd,w,z0,z1) in enumerate([(.893,.069,.365,.515),(.907,.055,.381,.502)]):
                        ids=[vert(rd*sin(t)+h*cos(t),-rd*cos(t)+h*sin(t),zz) for h,zz in [(-w,z0),(w,z0),(w,z1),(-w,z1)]]
                        def u(i):
                            dx=[0,7,11][i]
                            return [(x0+dx,y0+186-dx),(x1-dx,y0+186-dx),(x1-dx,y0+143+dx),(x0+dx,y0+143+dx)]
                        for g in range(4):
                            h=(g+1)%4
                            face('key',[prev[g],prev[h],ids[h],ids[g]],[u(ll)[g],u(ll)[h],u(ll+1)[h],u(ll+1)[g]])
                        prev=ids
                    face('key',ids,u(2))
                elif not (m in (5,6,7) and j in (35,0,1)):
                    face('case',[rings[m-1][j],rings[m-1][k],a[k],a[j]],[(x0,y0+pv),(x1,y0+pv),(x1,y0+v),(x0,y0+v)])
        pv=v
    # Brass bezel and cut-in headlight. A shared rim where materials meet.
    last=[rings[m][i] for m,i in [(4,35),(4,0),(4,1),(4,2),(5,2),(6,2),(7,2),(7,1),(7,0),(7,35),(6,35),(5,35)]]
    def disk(r):return [(751+sin((i-1.5)*pi/6)*r,893+cos((i-1.5)*pi/6)*r) for i in range(12)]
    for radius,height,uv,mat in [(.129,.001,48,'bezel'),(.122,.027,42,'bezel'),(.102,.040,34,'bezel'),(.079,.059,26,'light')]:
        a=[]
        for i in range(12):
            t=(i-1.5)*pi/6
            q=cos(t)*radius
            a.append(vert(sin(t)*radius,-.644-.83*q-.50*height,.692-.426*q+.866*height))
        for j in range(12):
            k=(j+1)%12
            face(mat,[last[j],last[k],a[k],a[j]],[up[j],up[k],disk(uv)[k],disk(uv)[j]] if radius!=.129 else [disk(63)[j],disk(63)[k],disk(uv)[k],disk(uv)[j]])
        last=a;up=disk(uv)
    center=vert(0,-.682,.764)
    for j in range(12):
        k=(j+1)%12
        face('light',[a[j],a[k],center],[up[j],up[k],(751,893)])
    base(rings[0])
    steering(rings[-1])
def bridge(key,a,b,au,bu,start):
    m=len(a);n=len(b);i=0
    for j in range(n):
        end=start[j+1]-start[0] if j<n-1 else m
        def A(q):return (start[0]+q)%m
        while i<end:
            face(key,[a[A(i)],a[A(i+1)],b[j]],[au[A(i)],au[A(i+1)],bu[j]])
            i+=1
        k=(j+1)%n
        face(key,[b[j],b[k],a[A(i)]],[bu[j],bu[k],au[A(i)]])
def base(top):
    # Chrome ends and rubber shoe lofted directly into the dial.
    path=[(.475,-.858),(.508,-.829),(.508,-.771),(.48,-.737),(.411,-.72),(.411,.72),(.48,.737),(.508,.771),(.508,.829),(.475,.858)]
    path+= [(-x,y) for x,y in path[::-1]]
    n=len(path)
    m=np.array([0,6,14,20,27,155,162,168,176,182,279,285,293,299,306,434,441,447,455,461,558])+6
    for i,(z,b,v) in enumerate([(.351,.017,966),(.332,0,977),(.253,0,1007),(.22998046875,.021,1018)]):
        a=[vert(x-np.sign(x)*b,y-np.sign(y)*b,z) for x,y in path]
        if i:row('shoe',last,a,p,v,0,0,us=m)
        else:
            # Radiating reveal between stamp and rectangular platen.
            # Flattened strip, allowing the concave plan of the base.
            starts=[2,4,5,6,7,12,13,14,15,16,20,22,23,24,25,30,31,32,33,34,38]
            for j in range(n):
                k=(j+1)%n
                u=420+j*143/n;w=u+143/n
                for g in range(starts[j],starts[j+1]):
                    face('reveal',[top[g%36],top[(g+1)%36],a[j]],[(420+(g-2)*143/36,930),(420+(g-1)*143/36,930),(u,955)])
                face('reveal',[a[j],a[k],top[starts[j+1]%36]],[(u,955),(w,955),(420+(starts[j+1]-2)*143/36,930)])
        last=a;p=v

    def uv(id):
        x,y,z=V[id]
        return (975+x*80,762+y*67)
    for j in range(9):
        tri=[a[j],a[j+1],a[18-j],a[19-j]]
        face('bottom',tri,list(map(uv,tri)))
def steering(floor):
    # Open a hole in the footwell and sweep the stalk up into the rim.
    xf=np.array((1.,0,0));up=np.array((0,-.592,.806));normal=np.cross(xf,up)
    center=np.array((0,-.200,.821))
    rim=[]
    for i in range(18):
        t=i*pi/9
        out=sin(t)*xf-cos(t)*up
        r=[]
        for j in range(6):
            if i==0 and j==3:r.append(None);continue
            a=j*pi/3
            r.append(vert(*(center+(.146+.025*cos(a))*out+.026*sin(a)*normal)))
        rim.append(r)
    for i in range(18):
        row('rim',rim[i],rim[(i+1)%18],6+i*304/18,6+(i+1)*304/18,900,948,[2,3] if i in (0,17) else [])
    hole=[rim[i][j] for i,j in [(-1,3),(-1,4),(0,4),(1,4),(1,3),(1,2),(0,2),(-1,2)]]
    lo=None
    for p,(y,z,ang,w) in enumerate([(-.355,.518,0,.052),(-.355,.562,15,.043),(-.33,.606,40,.03),(-.218,.724,44,.027),(-.183,.771,20,.025),(-.165,.771,0,.024)]):
        # arc over the column into the lower spoke
        if p==4:y,z,ang=-.182,.759,70
        if p==5:y,z,ang=-.149,.759,119
        a=np.radians(ang)
        ring=[vert(-w*cos(t),y-sin(t)*w*cos(a),z+sin(t)*w*sin(a)) for t in np.arange(8)*pi/4]
        if p:row('shaft',lo,ring,575+(p-1)*16,575+p*16,930,987)
        else:
            def uv(id):
                x,y,z=V[id]
                return (921+x*220,921+y*199)
            bridge('floor',floor,ring,[uv(q) for q in floor],[uv(q) for q in ring],[30,35,36,37,38,42,52,64])
        lo=ring
    row('shaft',lo,hole,655,671,930,987)
def orient():
    global F
    used=defaultdict(list)
    for i,(_,ids,_) in enumerate(F):
        for u,v in zip(ids,ids[1:]+ids[:1]):used[tuple(sorted([u,v]))].append((i,u<v))
    bad=[(e,a) for e,a in used.items() if len(a)!=2]
    if bad:print('edges',bad[:10])
    adj=defaultdict(list)
    for e,items in used.items():
        if len(items)!=2:continue
        (i,a),(j,b)=items
        adj[i].append((j,a==b));adj[j].append((i,a==b))
    marked=set();vp=np.array(V)
    for i in range(len(F)):
        if i in marked:continue
        stack=[i];flips={i:False}
        while stack:
            q=stack.pop()
            for j,inv in adj[q]:
                if j in flips:
                    assert flips[j]==flips[q]^inv
                    continue
                stack.append(j);flips[j]=flips[q]^inv
        marked.update(flips)
        a,b,c=vp[np.array([F[j][1] for j in flips])].transpose((1,0,2))
        vol=(np.einsum('ij,ij->i',a,np.cross(b,c))*np.where(list(flips.values()),-1,1)).sum()/6
        print('shell',F[i][0],len(flips),vol)
        for j in flips:
            if flips[j]^(vol<0):
                key,v,uv=F[j]
                F[j]=(key,v[::-1],uv[::-1])
    print('vertices',len(V),'triangles',len(F),Counter(q[0] for q in F))
def make():
    driver()
    kart()
    F[:]=[(k,vs,tuple((y,x) for x,y in uv) if k in ("ear","arm","shaft","rim") else uv) for k,vs,uv in F]
    F[:]=[(k,vs,tuple((751+(x-751)*.70,893+(y-893)*.70) for x,y in uv) if k=="light" else uv) for k,vs,uv in F]
    orient()
