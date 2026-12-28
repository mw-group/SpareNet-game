# All sculpt coordinates in millimetres. Rings start at centre front, increasing towards +X.
from math import pi,cos,sin,exp,sqrt,atan2,copysign
import numpy as np
P=[];W=[];D=[];F=[];G=[];T=[];cuts=set()
def norm(v):return np.array(v)/np.linalg.norm(v)
def sat(t):return min(1.,max(t,0.))
def ramp(a,b,t):
    w=sat((t-a)/(b-a))
    return w*w*(3-2*w)
def blend(a,b,w):
    if isinstance(a,str):a={a:1}
    if isinstance(b,str):b={b:1}
    return {k:q for k in a.keys() | b.keys() if (q:=a.get(k,0)*(1-w)+b.get(k,0)*w)>1e-6}
def pt(p,w,d=(0,0,0)):
    P.append(np.array(p,dtype=float));W.append({w:1} if isinstance(w,str) else w);D.append(d)
    return len(P)-1
def poly(v,g,t=''):
    if len(v)>2:
        F.append(list(v));G.append(str(g));T.append(t or str(g).split('.')[0])
def edge(a,b):return tuple(sorted((a,b)))
def cut(row):
    for a,b in zip(row,row[1:]):cuts.add(edge(a,b))
def ring(n,fn):return [fn(2*pi*i/n,i) for i in range(n)]
def join(a,b,g,t='',skip=(),seam=None):
    # Bridge loops using nearest meridians
    n=len(a);m=len(b)
    if seam is not None:cut([a[round(seam*n)%n],b[round(seam*m)%m]])
    i=j=0
    while i<n or j<m:
        u=(i+.5)/n;v=(j+.5)/m
        x,y=(i+1,j+1) if abs(u-v)<.49/max(n,m) or n==m else ((i+1,j) if u<v else (i,j+1))
        f=[a[i%n]]+([a[x%n]] if x>i else [])+([b[y%m]] if y>j else [])+[b[j%m]]
        if i%n not in skip:poly(f,g(i) if callable(g) else g,t)
        i,j=x,y
def patch(rows,l,r):
    return ([rows[0][a%len(rows[0])] for a in range(l,r)]+[row[r%len(row)] for row in rows[:-1]]+[rows[-1][a%len(rows[-1])] for a in range(r,l,-1)]+[row[l%len(row)] for row in rows[:0:-1]])
def cap(row,g,t='',c=None):
    if c is None:poly(row,g,t)
    else:
        for i,x in enumerate(row):poly([x,row[(i+1)%len(row)],c],g,t)
def rotate(a,k):return a[k:]+a[:k]
def group(s):return 'R' if s==1 else 'L'
def rib(z,rx,ry,cy,i,t):
    # Supple curved bands, compression at the waist, folds coming off the hip.
    a,b=sin(t),-cos(t)
    r=(1+.048*sin(2*t)**2)
    if z in (905,936,973,1011):
        r+=.038*sin(3*t+z*.043)+.023*cos(5*t-z*.025)
        z+=13*sin(2*t+z*.028)+5*sin(3*t)
    elif 820<z<905:z+=6*cos(2*t-.8)+3*sin(3*t)
    elif z<821:z-=13*(b+1) if z<760 else 0
    elif z<1100:z+=6*cos(2*t)
    x=a*rx*r;y=b*ry*r+cy
    if z>1080 and z<1250 and b<0:y+=7*exp(-(x/50)**2)
    k=sat((abs(a)-.72)/.28)
    if z==1112:x*=1-.139*k;y+=9*k;z-=11*k
    elif z==1168:x*=1-.17*k;y+=2*k
    elif z==1230:x*=1-.11*k
    elif z==1283:z-=9*k
    s=group(1 if x>0 else -1)
    w=blend('hips','chest',ramp(800,1038,z))
    if z<800:w=blend(w,'leg'+s,ramp(807,665,z)*ramp(0,110,abs(x)))
    if z>1090:w=blend(w,'arm'+s,ramp(100,224,abs(x))*ramp(1085,1190,z)*.8)
    return pt((x,y,z),w)
def torso():
    rows=[]
    for z,x,y,c in [(719,192,124,10),(766,192,131,8),(810,180,121,5),(846,169,107,3),(855,177,115,3),(893,169,113,1),(905,158,104,0),(936,151,106,0),(973,149,99,0),(1011,150,105,-3),(1050,160,114,-9),(1081,172,125,-12),(1112,182,132,-13),(1168,184,130,-12),(1230,177,110,-5),(1283,162,85,2),(1301,105,70,0),(1316,77,65,-1)]:
        row=ring(24,lambda t,i:rib(z,x,y,c,i,t))
        if rows:
            def chart(i):return ('hip' if len(rows)<4 else 'jersey')+('.f' if i<6 or i>=18 else '.b')
            join(rows[-1],row,chart,'trunk',skip=list(range(4,8))+list(range(16,20)) if 13<=len(rows)<=15 else ())
        rows.append(row)
    for s in [1,-1]:
        # armpit -> front -> acromion -> back
        hole=patch(rows[12:16],s*6-2,s*6+2)
        hole=rotate(hole,2)
        if s==1:hole=[hole[0]]+hole[:0:-1]
        arm(s,hole)
    bridge=[rows[0][0],pt((0,-56,679),'hips'),pt((0,0,667),'hips'),pt((0,55,672),'hips'),rows[0][12]]
    for s in [1,-1]:
        hole=[rows[0][(s*i)%24] for i in range(13)]+bridge[3:0:-1]
        leg(s,rotate(hole,3))
    return rows[-1]
def leg(s,prev):
    side=group(s)
    for k,(z,x,y,rx,ry,n) in enumerate([
        (660,103,7,98,115,16),(599,110,3,102,107,16),(530,114,0,102,103,16),(483,116,-2,105,106,16),(468,116,-2,104,105,16),
        (466,115,0,72,75,12),(438,113,-2,65,67,12),(417,112,-2,62,65,12),(391,112,2,59,59,12),
        (347,115,10,66,69,12),(309,119,14,66,70,12),(276,122,15,60,62,12),(218,124,12,47,51,12),
        (161,122,7,39,41,12),(118,121,4,36,41,12),(91,122,0,40,47,12),(68,122,-14,44,68,12),
        (47,125,-43,52,105,12),(32,128,-54,56,116,12),(14,129,-53,56,115,12),(2,129,-52,49,105,12)]):
        def point(t,i):
            a,b=sin(t),-cos(t);h=z
            if k<6:h+=a*5-5*cos(2*t+.45)
            if k in (0,1):h+=(-12 if k==0 else 1)*max(0,-a)
            q=1+(.068 if k in range(1,5) else .027)*sin(2*t)**2
            if k in range(1,5):q+=.024*sin(5*t+k*.52)
            xx=x+rx*q*a;yy=y+ry*q*b
            if z<=91:
                xx=x+rx*a*(1-.14*b+.27*sin(2*t)**2)-.115*ry*b
                yy=y+ry*b*(1+.16*sin(2*t)**2)+6*a
                if z<=47: h+=-7*max(0,-b)*ramp(3,40,z)+8*max(0,-a)*(1-abs(b))
            if z==417:yy-=2*max(0,-b)**6
            w=blend('leg'+side,'shin'+side,ramp(492,349,z))
            if k==0:w=blend(w,'hips',.115+.12*max(0,-a))
            return pt((s*xx,yy,h),w)
        row=ring(n,point)
        if k==0:g='hipleg.'+side
        elif k<=4:g='shorts.'+side
        elif k<=5:g='hem.'+side
        elif k<=15:g='shin.'+side
        else:g='foot.'+side
        join(prev,row,g,'leg',seam=.75 if k<16 else .5)
        prev=row
    cap(prev,'sole.'+side,'leg',pt((s*127,-44,0),'shin'+side))
def arm(s,prev):
    side=group(s)
    for k,(x,z,rx,ry,tilt,dy,n) in enumerate([
        (188,1195,93,90,59,0,14),(204,1187,83,84,33,0,14),(220,1162,72,73,17,0,12),
        (230,1110,63,67,10,-1,12),(240,1056,57,62,9,-3,12),(246,1010,49,51,9,0,12),
        (250,983,48,48,9,1,12),(254,957,52,53,9,-1,12),(262,916,55,58,8,-2,12),
        (269,874,51,54,8,-3,12),(277,808,42,44,7,-2,12),(279,789,39,41,7,-2,12),
        (279,784,46,49,7,-2,12),(284,722,44,46,6,-3,12),(285,716,36,38,6,-3,12),
        (286,695,34,42,5,-5,10)]):
        def point(t,i):
            a,b=-cos(t),-sin(t)
            u=tilt*pi/180
            xx=x+a*rx*cos(u)
            yy=dy+b*ry
            zz=z+a*rx*sin(u)
            if k<3:
                zz+=max(0,a)**2*[10,8,5][k]
                xx+=max(0,a)**2*[8,4,1][k]
                if a<0:xx+=min(0,a)*[-21,-11,-5][k]
            if k in (4,5,6,7,8):zz-=b*5
            if k>10:yy+=a*5
            w=blend('arm'+side,'fore'+side,ramp(1050,910,zz))
            if k<=2:w=blend(w,'chest',[.41,.16,.025][k]*(1-.38*a))
            if k>=12:w=blend(w,'hand'+side,ramp(766,667,zz))
            return pt((s*xx,yy,zz),w)
        row=ring(n,point)
        join(prev,row,'arm.'+side if k<12 else 'band.'+side,'arm',seam=0)
        prev=row
    hand(s,prev)
def hand(s,prev):
    side=group(s);w='hand'+side
    # palm spans from the index at -Y to the little finger at +Y
    def palm(x,y,z,weight=w):
        return pt((s*(292+.88*x+.475*y),.88*y-.475*x-4,z),weight)
    for k,(z,rx,ry) in enumerate([(672,33,50),(648,28,52),(629,22,49)]):
        row=[]
        for i in range(10):
            j=i if i<5 else 9-i
            a=(-1 if i<5 else 1)*(1-.07*(j-2)**2)
            y=(2-j)*ry/2
            row.append(palm(a*rx,y,z+(3*j if k==2 else 0)))
        # orientation order inside little -> inside index -> outside index -> outside little
        row=rotate(row,2)
        join(prev,row,'palm.'+side,'hand',skip=[1,2] if k==1 else [],seam=.8)
        if k==1:thumb=patch([prev,row],1,3)
        prev=row
    row=rotate(row,-2)
    # create four hexagonal openings across knuckles
    line=[pt(np.mean([P[row[i]],P[row[9-i]]],axis=0)+[0,0,(-1 if i in (0,4) else 7)],w) for i in range(5)]
    for i in [0,4]:
        # outside ends of the two outer fingers
        poly([row[i],line[i],row[9-i]],'palm.'+side,'hand')
    for i in range(4):
        a=[row[i],row[i+1],line[i+1],row[8-i],row[9-i],line[i]]
        l=[54,70,79,71][i]
        g='digit.'+side+str(i)
        for k,(f,r) in enumerate([(.24,12.6),(.62,11.6),(.87,10.8),(1,9.4)]):
            def digit(t,j):
                u=t+pi*5/6;xx=cos(u)*r*1.12;yy=sin(u)*r
                return palm(xx+3*f-17*f*f,(1.5-i)*(24.5+5*f)+yy,630+3*i-l*f-xx*.32*f)
            b=ring(6,digit)
            join(a,b,g,'hand',seam=.5);a=b
        cap(a,g+'.end','hand')
    a=thumb
    g='digit.'+side+'4'
    # Thumb follows a curved, abducted arc over the palm
    for k,(x,y,z,r) in enumerate([(-28,-61,662,16),(-35,-75,645,15),(-39,-83,626,13),(-40,-82,615,10)]):
        b=ring(6,lambda t,j:palm(x+r*cos(t+pi),y+r*sin(t+pi)*(.58+.13*k),z-r*sin(t+pi)*(.8-.18*k)))
        join(a,b,g,'hand',seam=.5);a=b
    cap(a,g+'.end','hand')
def face(prev):
    for k,(z,x,y,c) in enumerate([(1323,68,60,0),(1352,66,60,0),(1372,78,80,-7)]):
        row=ring(16,lambda t,i:pt((x*sin(t),c-y*cos(t),z-(16 if k==2 else 0)*max(0,cos(t))),blend('chest','head',[.29,.73,.94][k])))
        join(prev,row,'neck','skin',seam=.5);prev=row
    # The jaw turns onto a round underside before meeting the neck.
    jaw=ring(24,lambda t,i:pt((91*sin(t),-5-99*cos(t),1376-31*max(0,cos(t))**2),'head'))
    join(prev,jaw,'jaw','skin',seam=.5)
    prev=jaw
    rows=[]
    # front surface profile from underneath jaw around forehead to crown
    for k,(z,w,f,b) in enumerate([
        (1378,106,140,94),(1388,118,157,110),(1403,134,167,122),
        (1419,145,168,132),(1436,153,171,140),(1451,159,168,146),
        (1466,163,165,151),(1481,165,163,155),(1496,165,161,158),
        (1516,165,160,163),(1536,165,159,166),(1556,164,159,165),(1580,163,157,162),
        (1605,167,154,157),(1638,169,150,154),(1677,159,129,149),(1704,130,92,141),
        (1719,102,39,133)]):
        def profile(t,i):
            a=t-.245*sin(t)
            u=sin(a);v=cos(a);q=max(0,v)
            x=w*u;y=(b-f)/2-(b+f)*v/2;h=z
            h-=max(0,v)**2*[32,26,18,10,4,1,0,0,0,0,0,0,0,0,0,0,0,0][k]
            if k<14:
                # flatter cheeks, raised muzzle, broad wings of nose
                y-=q*19*u*u
                if q>0:
                    e=exp(-((abs(x)-70)/39)**2)
                    y+=e*(6*exp(-((h-1543)/14)**2)-7*exp(-((h-1509)/23)**2)-6*exp(-((h-1472)/22)**2))
                    y-=[0,0,1,1,2,11,27,20,10,5,3,2,0,0][k]*exp(-(x/28)**2)
                    y+=8*exp(-((h-1418)/18)**2)*exp(-(x/46)**4)
                y-=v*(1-q)*8
                if k<5:h+=max(0,-v)*(4-k)*2
            # swept high at the back
            puff=ramp(1582,1650,h)*ramp(1730,1670,h)+ramp(1510,1590,h)*max(0,-v)*.55
            x+=u*puff*(8+4*cos(11*t+.03*h))
            y-=v*puff*(6+4*cos(11*t+.03*h))
            if v<0:
                h-=(-v)**1.3*[0,0,0,0,2,5,8,12,15,20,28,36,48,64,91,124,152,165][k]
                if k>=11:y-=(-v)**2*[0,3,8,11,14,15,9][k-11]
            if k in (0,1):y+=q*[16,6][k]
            if k<6:x*=1-(1-k/6)*.065
            return pt((x,y,h),'head')
        row=ring(32,profile)
        skip=[]
        if 4<=k<=8:skip+=[7,8,23,24]
        if 14<=k<=15:skip+=list(range(23,32))+list(range(7))
        join(prev,row,(lambda i:'face' if i<9 or i>=23 else 'occiput') if k else 'jaw','skin',skip=skip,seam=None if k else .5)
        prev=row;rows.append(row)
    for s in [-1,1]:
        hole=patch(rows[3:9],s*8-1,s*8+1)
        origin=np.array([s*155,-36,1463])
        g='ear.'+group(s)
        for k,(x,rx,rz) in enumerate([(14,33,44),(26,29,40),(32,18,27)]):
            def point(t,i):
                u=t-pi*.64
                if s<0:u=-pi*.64+pi*2/7-t
                c=cos(u)+.18*sin(u)
                return pt(origin+[s*(x+rx*c*.64+sin(u)*4),rx*c*.78-x*.49,rz*sin(u)],'head')
            row=ring(len(hole),point)
            join(hole,row,g,'ear',seam=None);hole=row
        cap(row,g,'ear',pt(origin+[s*24,-10,1],'head'))
    print('base',len(P))
    for idx,(l,r,drop,hv) in enumerate([(-9,-5,36,49),(-5,-2,5,65),(-2,3,38,63),(3,7,-4,41)]):
        # Each hair roll grows from an open patch of the skull.
        hole=patch(rows[13:16],l,r)
        a=(l+r)*pi/32;a-=.245*sin(a)
        out=np.array([sin(a),-cos(a),0]);right=np.array([cos(a),sin(a),0]);up=np.array([0,0,1])
        g='roll.'+str(idx)
        base=np.mean([P[i] for i in hole],axis=0)
        rz=40+(hv+drop)*.5
        rx=13.8*(r-l)
        for j,(amount,factor) in enumerate([(.47,1),(.82,.87),(1,.52)]):
            def point(t,i):
                u=t-pi*.5-(r-l)*pi/len(hole)
                v=cos(u);q=sin(u)
                p=base+out*(amount*hv+q*6)+right*(rx*(v+.34*q)+[0,2,-6,5][idx]*amount)*factor+up*((q*rz-v*6)*factor+(hv-drop)*.59)
                if j==0:p=p*.59+P[hole[i]]*.41
                return pt(p,'head')
            row=ring(len(hole),point)
            join(hole,row,g,'bang');hole=row
        cap(row,g,'bang',pt(base+out*(hv+6)+up*((hv-drop)*.59),'head'))
    print('curl',len(P))
    # Coiled puff, the top loop of the hair faces up and back
    for k,(z,y,rx,ry,n) in enumerate([(1639,118,84,79,24),(1650,143,122,113,32),(1654,176,141,124,32),(1652,219,140,122,32),(1649,251,119,103,32),(1649,275,88,73,32),(1649,287,49,44,20)]):
        def puff(t,i):
            a=t+.074*k
            h=sin(7*a+.22*k+.4)+.56*cos(5*a-k)
            q=1+[.025,.061,.082,.078,.096,.09,.05][k]*h
            x=rx*sin(a)*q;v=-ry*cos(a)*q
            yy=y+v*[.64,.42,.24,.13,.08,.05,.05][k]
            zz=z-v*[.98,.98,1,1,1,1,1][k]
            if k>=2:yy+=h*7
            return pt((x,yy,zz),blend('head','tail',[0,.04,.14,.22,.25,.25,.25][k]))
        row=ring(n,puff)
        join(prev,row,'bunbase' if k<=2 else 'bun','puff',seam=.5 if k<=2 else None);prev=row
    cap(row,'bun','puff',pt((0,297,1649),blend('head','tail',.25)))
    print('puff',len(P))
def flower():
    # fluted, cupped five-petal corolla with a raised eye
    normal=norm([.69,-.72,.38])
    side=norm(np.cross([0,0,1],normal));up=np.cross(normal,side)
    center=np.array([148,-101,1559])
    def point(r,d,a):return pt(center+normal*d+r*(side*cos(a)+up*sin(a)),'head')
    for k in range(4):
        def fn(t,i):
            q=(1-cos(5*t))*.5
            return point([16,38+24*q,37+24*q,16][k],[-5,8+q*9,19+q*9,10][k],t+.45+.06*k)
        row=ring(20 if k in (1,2) else 10,fn)
        if k:join(prev,row,'bloom' if k==3 else 'calyx','flower',seam=.5 if k<3 else None)
        else:cap(row,'calyx.end','flower',point(0,-13,0))
        prev=row
    cap(row,'bloom','flower',point(0,20,0))
def forms():
    face(torso())
    flower()
    relax()
    print('count' ,len(P),sum(len(f)-2 for f in F),np.min(P,axis=0),np.max(P,axis=0))

def relax():
    adjacency=[set() for p in P];region=[set() for p in P]
    for f,t in zip(F,T):
        for i,k in enumerate(f):
            adjacency[k].update((f[i-1],f[(i+1)%len(f)]))
            region[k].add(t)
    for it in range(5):
        old=np.array(P)
        for i,(x,y,z) in enumerate(old):
            r=region[i]
            a=0
            if 'arm' in r and z>1080:a=.46 if it<3 else .2
            if 'hand' in r:a=.28 if it<2 else 0
            if 'ear' in r:a=.34 if it<2 else 0
            if 'bang' in r:a=.33 if it<2 else .06
            if 'skin' in r and y>0 and z>1380:a=.58*ramp(0,88,y)
            if 'puff' in r and y<135:a=.33
            if a:P[i]=old[i]*(1-a)+a*old[list(adjacency[i])].mean(axis=0)
    for i,p in enumerate(P):
        x,y,z=p;h=abs(x)
        if z>1100 and z<1314 and 'arm' in region[i]:
            p[2]+=16*ramp(126,174,h)*ramp(1140,1261,z)
            p[0]-=np.sign(x)*8*ramp(185,148,h)*ramp(1060,1135,z)
            p[2]+=10*exp(-((h-258)/25)**2)*ramp(1160,1245,z)
            p[0]-=np.sign(x)*13*exp(-((h-221)/40)**2)*ramp(1165,1260,z)
        if 'arm' in region[i] and 900<z<1080:
            p[0]+=np.sign(x)*exp(-((z-1001)/28)**2)*(3.8 if h>245 else -3.8)
        if 'skin' in region[i] and y>45 and z<1390:
            p[2]+=7*ramp(55,106,y)
            p[1]-=8*exp(-((z-1376)/9)**2)*ramp(65,97,y)
        if 'skin' in region[i] and 1344<z<1394 and y<-95:
            p[1]+=7*exp(-((z-1347)/15)**2)
            p[2]+=6*exp(-((z-1345)/10)**2)*exp(-((y+97)/21)**2)
        if 'puff' in region[i]:
            p[2]+=8*ramp(1546,1739,z)
            p[1]-=28*ramp(78,249,y)+21*ramp(1650,1770,z)*ramp(90,150,y)
            p[0]*=1+.055*ramp(88,174,y)
            if adjacency[i]:
                p[2]+=.32*(np.mean([old[j,2] for j in adjacency[i]])-p[2])
            p[1]-=10*exp(-((z-1650)/87)**2)*ramp(195,279,y)
        if 'ear' in region[i] and len(region[i])==1:
            p[2]-=ramp(158,197,h)*2
            p[0]+=np.sign(x)*max(-7,-.006*(z-1460)**2)
        if 'leg' in region[i] and 400<z<431 and y<0:
            p[1]+=2*ramp(0,-55,y)
        if 'leg' in region[i] and z<65:
            p[1]+=(6*cos((h-129)*.29)+1)*ramp(-96,-152,y)
    # Keep supporting loops well separated even around concave junctions.
    for it in range(6):
        for i,nb in enumerate(adjacency):
            for j in sorted(nb):
                e=P[j]-P[i];d=np.linalg.norm(e)
                if d<8.15:
                    a=.50*(8.2-d)*e/d
                    P[i]-=a;P[j]+=a
def tune():
    for i,(x,y,z) in enumerate(P):
        s=group(np.sign(x));h=abs(x)
        if 'arm'+s in W[i] and z>1060:
            w=ramp(146,282,h + max(0,1235-z)*.24)
            if i>=432:
                shoulder=(i-(432 if s=='R' else 781))
                k=np.searchsorted([14,28,40,52],shoulder,side='right')
                w=[.33,.51,.73,.93,1][k]+[.12,.09,.06,.025,0][k]*((h-210)/58)
            else:w*=.64
            W[i]=blend('chest','arm'+s,sat(w))
        if ('shin'+s in W[i] or 'leg'+s in W[i]) and 300<z<590:
            fac=ramp(-62,64,y)
            W[i]=blend('leg'+s,'shin'+s,ramp(495+fac*116,344-fac*44,z))
        if ('leg'+s in W[i] or 'hips' in W[i]) and 548<z<850:
            f=ramp(71,-82,y)
            v=ramp(843+f*46,625-90*f,z)
            W[i]=blend('hips','leg'+s,v*ramp(-5,68,h))
    for s in [-1,1]:
        bone='arm'+group(s)
        nearby=[i for i,(x,y,z) in enumerate(P) if 1045<z<1310 and s*x>65]
        nb={i:[] for i in nearby}
        for f in F:
            for i,j in zip(f,f[1:]+f[:1]):
                if i in nb:nb[i].append(j)
                if j in nb:nb[j].append(i)
        for step in range(8):
            vtx=np.array([w.get(bone,0) for w in W])
            for i in nearby:
                if not nb[i]:continue
                x,y,z=P[i]
                if abs(x)>175 and z<1080:continue
                L=np.array([np.linalg.norm(P[j]-P[i]) for j in nb[i]])
                avg=np.average(vtx[nb[i]],weights=1/L**1.5)
                W[i]=blend('chest',bone,avg*.6+vtx[i]*.4)
        for i in nearby:
            x,y,z=P[i]
            h=abs(x)
            if not nb[i] or (h>175 and z<1080):continue
            w=W[i].get(bone,0)
            a=.112*ramp(201,150,h)*ramp(1030,1110,z)*ramp(1230,1110,z)
            w-=a*ramp(.8,.45,w)
            w+=.25*ramp(160,232,h)*ramp(1120,1260,z)
            W[i]=blend('chest',bone,sat(w))
        start=432 if s==1 else 781
        ring_weights=[
            [.37,.33,.29,.25,.21,.22,.31,.37],
            [.47,.45,.43,.5,.64,.78,.86,.90],
            [.63,.68,.74,.81,.88,.93,.96],
            [.86,.87,.90,.94,.97,.98,.99]]
        for k,v in enumerate(ring_weights):
            for j in range(2*len(v)-2):
                i=start+j
                W[i]=blend('chest',bone,v[min(j,2*len(v)-2-j)]*.69+W[i].get(bone,0)*.31)
            start+=2*len(v)-2

    # soften the distribution around the shorts and collar
    nb=[set() for _ in W]
    for f in F:
        for u,v in zip(f,f[1:]+f[:1]):nb[u].add(v);nb[v].add(u)
    for _ in range(3):
        source=W.copy()
        for i,(x,y,z) in enumerate(P):
            if not nb[i]:continue
            s=group(1 if x>0 else -1)
            if 330<z<530 and abs(x)<238:bone='shin'+s;parent='leg'+s
            elif 570<z<827 and abs(x)<231 and abs(x)>1:bone='leg'+s;parent='hips'
            elif 1290<z<1361 and abs(x)<88 and abs(y)<90:bone='head';parent='chest'
            else:continue
            if any(key not in [parent,bone] for key in W[i]):continue
            avg=np.average([source[j].get(bone,0) for j in nb[i]],weights=[1/max(10,np.linalg.norm(P[i]-P[j])) for j in nb[i]])
            W[i]=blend(parent,bone,.46*avg+.54*source[i].get(bone,0))
