# All dimensions in mm, except the head which has its own drawing grid.
from math import *
V=[]; W=[]; F=[]; T=[]; I=[]; A=[]; cuts=set()
def mix(a,b,t): return a*(1-t)+b*t
def sat(v): return min(max(v,0.),1.)
def sm(v):
    v=sat(v); return v*v*(3.-2.*v)
def vert(p,w,attr=()):
    V.append(tuple(p))
    W.append({w:1.} if isinstance(w,str) else {k:v for k,v in w.items() if v>1e-6})
    A.append(tuple(attr)+(0.,)*(6-len(attr)))
    return len(V)-1
def poly(idx,tag,isle=None):
    F.append(tuple(idx)); T.append(tag); I.append(isle or tag)
def cut(i,j): cuts.add(tuple(sorted((i,j))))
def link(a,b,tag,isle=None,skip=(),seam=None):
    n=len(a)
    assert len(b)==n
    for i in range(n):
        if i not in skip:
            j=(i+1)%n
            poly([a[i],a[j],b[j],b[i]],tag,isle)
    if seam is not None: cut(a[seam],b[seam])
def close(a,c,tag,isle=None):
    for i in range(len(a)): poly([a[i-1],a[i],c],tag,isle)
def ziploop(a,b,tag,isle=None,seam=None):
    i=j=0; n=len(a); m=len(b)
    while i<n or j<m:
        u=a[i%n]; v=b[j%m]
        if seam!=None and i==seam[0] and j==seam[1]: cut(u,v)
        d=(i+1)*m-(j+1)*n
        if d==0:
            i+=1; j+=1; poly([u,a[i%n],b[j%m],v],tag,isle)
        elif d<0:
            i+=1; poly([u,a[i%n],v],tag,isle)
        else:
            j+=1; poly([u,b[j%m],v],tag,isle)
def weights(a,b,t):
    return {a:1-sat(t),b:sat(t)}
def signpow(a,p):
    return copysign(abs(a)**p,a)
def pathloop(rows,i,j,k,l):
    return ([rows[k][q%len(rows[k])] for q in range(i,j)] +
        [rows[q][j%len(rows[q])] for q in range(k,l)] +
        [rows[l][q%len(rows[l])] for q in range(j,i,-1)]+
        [rows[q][i%len(rows[q])] for q in range(l,k,-1)])
def oval(z,xr,yr,y,w,n=16,**kw):
    return [vert((xr*sin(i*tau/n),y-yr*cos(i*tau/n),z),w,**kw) for i in range(n)]
def count(s): print(s,len(V),sum(len(f)-2 for f in F))
def hp(x,y,v,w='head',attr=()):
    return vert((x*2.66,(y+2)*2.41,1694.42492-(v-24)*2.38),w,attr)
def head(neck):
    # Face cage, cheek, eye and mouth loops shaped in both elevations.
    # height near mouth, height at side, height at nape, radius, profile front, temple and rear
    spec=[
    (219,210,205,34,-56,-23,26),
    (229,208,198,44,-57,-32,33),
    (223,202,189,53,-81,-25,48),
    (211,193,179,60,-92,-20,62),
    (193,181,166,60,-91,-17,70),
    (180,169,156,58,-84,-14,75),
    (168,155,148,57,-77,-12,77),
    (157,142,144,58,-76,-10,78),
    (145,130,140,59,-76,-9,79),
    (133,120,137,61,-75,-9,79),
    (119,113,135,64,-76,-9,78),
    (105,108,136,66,-75,-8,76),
    (97,107,137,67,-74,-7,75),
    (97,109,140,71,-79,-7,79),
    (92,104,137,74,-80,-6,81),
    (80,92,127,74,-79,-5,80),
    (75,87,121,71,-76,-5,77),
    (76,87,120,67,-71,-5,73)]
    rows=[]
    for r,(v,sv,bv,rx,fy,my,by) in enumerate(spec):
        bv=[208,201,195,187,179,172,165,159,154,149,144,139,134,134,130,120,115,115][r]
        sv=[201,198,193,188,181,170,155,140,133,125,118,111,105,105,100,90,85,85][r]
        if r==10:
            rows.append(rows[-1]);continue
        a=[]
        for i in range(24):
            h=min(i,24-i); s=1 if i<12 else -1
            angle=h*pi/12
            if h<=8:
                t=[0,.17,.34,.55,.73,.875,.956,.992,1][h]
                c=[0,.016,.049,.117,.233,.399,.60,.825,1][h]
                x=rx*t*s
                y=mix(fy,my,c)
                z=mix(v,sv,c)
                if r<5 and h<8:
                    z+=sin(pi*h/8)*[4,4,7,5,3][r]
                    z+= [0,0,-1,-2,-4,-5,-4,-2,0][h]*(1-r*.17)
                if 4<=r<=9:
                    y+=[0,1,1,-1,-3,-4,-2,0,0][h]*sin(pi*(r-4)/5)
                if r==5:
                    z-=[0,0,1,2,1,0,0,0,0][h]
                    y-=[0,1,2,4,3,1,0,0,0][h]
                if r==6: y-=[4,3,0,0,0,0,0,0,0][h]
                if r==7: y-=[8,6,1,0,0,0,0,0,0][h]
                if r==8: y-=[4,3,1,0,0,0,0,0,0][h]
                if 7<=r<=10: y-=[0,0,1,1.7,0,0,0,0,0][h] # eyelid volume
                if r==10: y-=2
            else:
                t=(h-8)*pi/8
                x=s*rx*cos(t); y=mix(my,by,sin(t)); z=mix(sv,bv,sin(t))
                if r<=10:x+=s*sin(r*1.6+h*3.8)*.8
            if r>=12:
                z+=2*sin(angle*s+.3)
            if r in [8,9,11] and h>=7:
                x+=s*(2 if r==9 else 1)
            if h>5 and r<6:
                x+=s*(sin(2*r+h*1.8)*1.3)
            # give beard a curved underside and blend nape into neck
            if r==0:
                x=32*sin(h*pi/12)*s
                y=-10-38*cos(h*pi/12)
                z=[219,220,218,215,213,211,209,207,205,205,206,207,208][h]
            a.append(hp(x,y,z,weights('neck','head',.86 if r==0 and h>=5 else 1), (i if i<=12 else i-24, r)))
        rows.append(a)
        if r==0: ziploop(neck,a,'nape','neck',(8,12))
        else:
            skip=[]
            if r in (7,8): skip+=[22,23,0,1]
            if r in (6,7): skip+=[6,7,16,17]
            if r in (15,16): skip+=[5,6]
            if r>=13: cut(rows[-2][5],a[5])
            tag='face' if r<=12 else 'band'
            link(rows[-2],a,tag, 'face' if r<=12 else 'band',skip,seam=12)
            if r<=12:
                for j in [7,17]: cut(rows[-2][j],a[j])
    # Button nose with eight sides and a broader root at the bridge
    root=pathloop(rows,-2,2,6,8)
    a=root
    for layer in [
        [(-12,-88,166),(0,-93,169),(12,-88,166),(17,-85,157),(12,-85,148),(0,-87,143),(-12,-85,148),(-17,-85,157)],
        [(-9,-98,163),(0,-99,165),(9,-98,163),(14,-95,157),(9,-96,150),(0,-96,147),(-9,-96,150),(-14,-95,157)]]:
        b=[hp(*u) for u in layer]
        if len(a)==12:
            m=[0,0,1,2,2,3,4,4,5,6,6,7,8]
            for j in range(12):poly([a[j],a[(j+1)%12],b[m[j+1]%8]]+([b[m[j]]] if m[j]!=m[j+1] else []),'nose')
        else: link(a,b,'nose','nose')
        a=b
    close(a,hp(0,-102,156),'nose')
    for s in [1,-1]:
        a=pathloop(rows,6,8,5,7) if s>0 else pathloop(rows,16,18,5,7)[2:]+pathloop(rows,16,18,5,7)[:2]
        if s<0:a=[a[-i] for i in range(8)]
        for layer in [
        [(58,-39,168),(61,-20,175),(69,-7,171),(75,-6,165),(76,-8,153),(70,-14,143),(62,-22,142),(59,-30,154)],
        [(61,-34,168),(64,-25,174),(68,-20,170),(73,-18,163),(74,-20,151),(69,-25,144),(62,-28,144),(58,-37,153)],
        [(62,-32,164),(64,-25,168),(65,-21,166),(69,-21,161),(69,-23,154),(66,-24,149),(62,-28,149),(59,-34,154)]]:
            b=[hp(s*x,y,z) for x,y,z in layer]
            link(a,b,'ear','ear'+str(s),seam=1 if layer[0][2]==168 and layer[0][1]==-39 else None);a=b
        close(a,hp(63*s,-23,158),'ear','ear'+str(s))
    # Twisted knot and two cloth tails
    base=pathloop(rows,5,7,14,16)
    knot=[hp(x,y,z,attr=(i,0)) for i,(x,y,z) in enumerate([(71,-47,102),(76,-38,106),(80,-27,103),(83,-24,96),(80,-27,85),(76,-34,82),(71,-46,85),(71,-50,93)])]
    link(base,knot,'knot',seam=0)
    c=hp(81,-37,94)
    # Split knot into two fabric ends
    for n,(start,v0,v1,v2) in enumerate([(0,104,109,113),(4,91,79,68)]):
        a=[knot[(start+i-1)%8] for i in range(5)]+[c]
        if n==1: a=a[3:]+a[:3]
        for j,(x,v,rz,ry) in enumerate([(87,v0,5.5,6),(95,v1,8,6),(104,v2,10,5)]):
            b=[]
            for i in range(6):
                q=(i-1)*pi/3
                dv=rz*cos(q)
                b.append(hp(x+dv*(.45 if n else -.3),-33+(j*3 if not n else -j*2)+ry*sin(q),v+dv,attr=(i,j+1,n)))
            link(a,b,'tail','tail'+str(n),seam=3);a=b
        poly(a,'tail','cut'+str(n))
    # Swept up locks. Control the ridge per meridian, with converging valleys and peaks
    a=rows[-1]
    ridge=[49,38,33,39,59,56,65,76,73,62,51,44,37,42,53,38,41,54,56,65,65,56,46,46]
    for r in [1,2,3,4,5]:
        b=[]
        for i in range(24):
            u=i*tau/24
            x,y,z=V[rows[-1][i]]
            x/=2.66; y=y/2.41-2; z=24+(1694.42492-z)/2.38
            d=ridge[i]; notch=[0,-3,1,2,-6,1,5,2,-6,1,3,-5,0,2,-4,4,1,-5,2,4,-5,1,4,1][i]
            off=[1,4+notch*.45,3+notch,-5+notch,-19+notch,-40+notch*.55][r]
            z=mix(z,d,[.1,.42,.74,1,1,1][r])
            if r==4: z=35+(d-32)*.72+3*sin(u*3)-notch*.7
            if r==5: z=34+6*cos(u*3)+4*sin(u*2)
            if r>=3 and i in (1,2,11,12,15): z=max(24,z-6)
            if r==5:
                z=max(z,26)
                off=-42
                x,y=68*sin(u),-69*cos(u)
            if r in (3,4):off=off-notch*.55
            if r==4:z=max(24,z-6)
            if r==5 and i==9:z-=2.8
            if r==3:
                z+=min(6,max(0,(55-d)*.3))
                off+=1.0
            if r==4 and i in (0,2,23):z=max(24,z-2)
            if r==4 and i in [0,1,2]:z=[27,24,26][i]
            if r==4 and i==15:z=30
            if r==4 and i==18:z=38
            if r==4 and i==19:z=42
            ang=[.0,.035,.10,.17,.27,.38][r]
            x+=off*sin(u); y-=off*cos(u)
            x,y=x*cos(ang)-y*sin(ang),x*sin(ang)+y*cos(ang)
            b.append(hp(x,y,z,attr=(i,r)))
        link(a,b,'crown','crown' if r>=3 else 'fringe',seam=12 if r<3 else None);a=b
    close(a,hp(2,4,31),'crown')
    count('head')
def torso():
    # z, span, front and back depths, apron halfwidth, apron depth at edge
    specs=[
        (655,198,152,149,161,126),
        (714,192,157,151,152,129),
        (751,186,160,139,145,132),
        (768,183,161,149,137,137),
        (782,188,177,154,132,150),
        (808,190,176,153,131,150),
        (824,181,175,143,131,148),
        (847,193,178,157,128,145),
        (887,179,167,142,125,146),
        (947,175,160,138,120,142),
        (998,182,163,145,116,143),
        (1058,178,160,144,113,140),
        (1071,178,154,142,112,132),
        (1103,173,137,134,108,115),
        (1161,173,102,102,107,86),
        (1183,93,85,85,69,63)]
    rows=[]
    for r,(z,rx,fr,bk,p,py) in enumerate(specs):
        a=[]
        for i in range(16):
            h=min(i,16-i);s=1 if i<=8 else -1
            x,y=[(0,-fr),(p*.53,-fr*.97),(p,-py),(.927*rx,-.49*fr),(rx,0),(.942*rx,.5*bk),(.75*rx,.813*bk),(.417*rx,.956*bk),(0,bk)][h]
            zz=z
            if 3<=r<=5 and h>=7: y+=14 if h==7 else 21
            if 3<=r<=7:zz+=3*sin(2.3*i+.45)
            if r==0: zz-= [20,6,0,0,-3,-5,-9,-10,-11][h];x*=.99
            if r==1:zz+=3*cos(3*i)
            if r in (7,8,9) and h>=3:
                x+=5*sin(2*i+1.4*r)-14*(r==9 and h<=5);y+=6*cos(i*3+r*.8);zz+=9*cos(i+r*.6)
            if r in (11,12) and h in [3,4,5]: continue
            if r==13 and h in [3,4,5]:continue
            if r==10 and h in [3,4,5]:zz+=(11 if h!=4 else 4);x-=19
            if r==14:
                zz+=[-3,3,8,11,10,10,5,4,8][h]
                if h==4:x+=15
            if r==15:
                zz-=12*max(0,cos(i*tau/16))
            a.append((i,vert((s*x,y,zz),trunkweights(zz,s*x))))
        row=[dict(a).get(i,None) for i in range(16)]
        if r:
            skip=([2,3,4,5,10,11,12,13] if 11<=r<=14 else [])
            for i in range(16):
                if i in skip: continue
                j=(i+1)%16
                t='shirt' if r>=6 else 'belt' if r>=3 else 'pants'
                if 5<=r<=11 and i in [14,15,0,1]:t='bib'
                if r<=4 and i in [14,15,0,1]:t='lap'
                poly([rows[-1][i],rows[-1][j],row[j],row[i]],t,'body'+('front' if i<=3 or i>=12 else 'back'))
        rows.append(row)
    neck=oval(1196,74,72,-4,weights('chest','neck',.55))
    link(rows[-1],neck,'collar','neck',seam=8)
    b=oval(1222,69,68,-7,weights('neck','head',.19))
    link(neck,b,'neck','neck',seam=8)
    count('torso')
    head(b)
    bridge=[vert((0,y,z),'hips') for y,z in [(-84,604),(0,589),(78,603)]]
    for s in [1,-1]:
        # armholes, upper sleeve
        a=pathloop(rows,2,6,10,14)
        if s<0:
            a=[rows[r][(-i)%16] for r,i in [(10,2),(10,3),(10,4),(10,5),(10,6),(11,6),(12,6),(13,6),(14,6),(14,5),(14,4),(14,3),(14,2),(13,2),(12,2),(11,2)]]
        arm(s,a)
        a=[rows[0][s*i] for i in range(9)]+bridge[::-1]
        leg(s,a)

        count('side')
def trunkweights(z,x):
    if z<=722:
        if abs(x)>12 and z<700:
            return weights('hips','leg'+('R' if x>0 else 'L'),.28*sm((706-z)/61))
        return {'hips':1}
    if z<838:return weights('hips','spine',sm((z-722)/116))
    if z<980:return weights('spine','chest',sm((z-838)/142))
    s='R' if x>0 else 'L'
    return weights('chest','arm'+s,.08*sm((abs(x)-115)/69)*sm((z-933)/73))
def legw(s,z,behind=0):
    d='R' if s==1 else 'L'
    if z>=472:
        return weights('hips','leg'+d,sm((722-z)/(211-66*behind)))
    
    if z>=190:return weights('leg'+d,'shin'+d,sat(.5+(389-z+behind*.3)/183))
    return weights('shin'+d,'foot'+d,sm((164-z)/114))
def leg(s,base):
    # The apron is cut into the front topology of the breeches down to mid thigh.
    # The last 14 cm have a free return underneath and hang forward over the knee.
    a=base
    for r,(z,inner,width,yy) in enumerate([(595,6,161,-144),(527,11,158,-145)]):
        b=[]
        points=[(inner,yy+10),(54,yy-2),(110,yy),(width,yy+19),
                (width-4,-87),(187,-53),(195,4),(183,67),(151,104),(105,120),(53,105),(21,63),(8,0),(13,-83)]
        for i,(x,y) in enumerate(points):
            zz=z
            if r==0 and i>=11: zz-=20
            amount=[.22,.44,.47,.5,.54,.58,.64,.70,.68,.65,.54,.38,.34,.29][i] if r==0 else [.68,.76,.76,.78,.88,.92,.96,.97,.97,.94,.93,.85,.81,.76][i]
            b.append(vert((x*s,y,zz),weights('hips','leg'+('R' if s>0 else 'L'),amount),(i/3 if i<=3 else 1 if i==4 else 0,float(i>3),2)))
        if r==0:
            for j,(ids,ks) in enumerate([([0,1],[0,1]),([1],[1,2]),([1,2],[2,3]),([2],[3,4]),([2,3],[4,5]),([3,4],[5,6]),([4,5],[6,7]),([5,6],[7,8]),([6,7],[8,9]),([7,8],[9,10]),([8,9],[10,11]),([9,10],[11,12]),([10,11],[12,13]),([11,0],[13,0])]):
                poly([a[i] for i in ids]+[b[i] for i in ks[::-1]],'lap' if j in [0,1,2] else 'pants','pants'+str(s))
            cut(a[10],b[12])
        else:
            for i in range(14):
                j=(i+1)%14
                poly([a[i],a[j],b[j],b[i]],'lap' if i<3 else 'pants','pants'+str(s))
            cut(a[12],b[12])
        a=b
    # The reverse face of the loose hem grows out from the knee.
    back=[a[-1],vert((s*61,-108,526),legw(s,526,-.9),(1/3,1,2)),vert((s*114,-111,526),legw(s,526,-.96),(2/3,1,2)),a[4]]
    root=a[:4]+back[::-1]
    for j,(z,inner,outer,depth) in enumerate([(482,13,165,-145),(404,16,172,-142),(387,19,173,-141)]):
        edge=[]
        for i in range(8):
            d=i if i<=3 else 7-i
            u=d/3
            x=mix(inner,outer,u)
            y=depth+u*u*24+sin(u*7+j*.6+s)*4+(14 if i>=4 else 0)
            zz=z+u*j*5+(i>=4)*2
            w=weights('hips','leg'+('R' if s>0 else 'L'),[.993,1,1][j])
            edge.append(vert((x*s,y,zz),w,(u,1 if i>=4 else 0,3+j)))
        link(root,edge,'flap','skirt'+str(s),seam=7)
        root=edge
    for i in range(3):poly([edge[i],edge[i+1],edge[6-i],edge[7-i]],'flap','hem'+str(s))
    a=back+a[5:13]
    # boot toes are broader than the ankle, sole has a dipped heel and raised toe
    for r,(z,cx,rx,cy,front,back,powr) in enumerate([
        (589,100,94,-2,126,134,.78),
        (533,100,94,-6,114,113,.84),
        (455,103,86,-10,98,94,.92),
        (405,104,82,-12,95,88,.94),
        (378,105,90,-8,94,90,.94),
        (347,105,84,-9,84,83,.91),
        (316,105,74,-8,76,81,.92),
        (314,105,91,-7,89,89,.94),
        (299,105,94,-6,93,93,.94),
        (256,105,89,-6,88,88,.94),
        (244,105,83,-5,83,84,.94),
        (238,105,73,-5,73,74,.91),
        (169,105,65,-3,68,71,.91),
        (123,105,69,-11,86,83,.84),
        (102,106,76,-36,125,113,.76),
        (78,106,84,-55,142,133,.73),
        (45,106,85,-58,148,139,.68),
        (34,106,82,-59,147,138,.69),
        (27,106,87,-59,150,142,.68),
        (9,106,87,-59,150,142,.68),
        (0,106,81,-59,146,139,.7)]):
        if r in [0,1,17]: continue
        b=[]
        for i in range(12):
            q=(i-2)*tau/12
            dx=signpow(sin(q),powr);dy=-signpow(cos(q),powr)
            if r==0:
                q=[-.83,-.42,.12,.62,1.09,1.57,2.04,2.58,3.17,3.77,4.39,4.98][i]
                dx=signpow(sin(q),powr);dy=-signpow(cos(q),powr)
            x=cx+rx*dx; y=cy+dy*(front if dy<0 else back);zz=z
            if r==0 and i>=9:zz-=14
            if r in (3,4,5):
                zz+=11*sin(2*q+.89*r+s*.45);x+=4*cos(3*q+1.8*r)
            if 6<=r<=11:zz+=3.5*dx
            if r>=13:
                x+=max(0,-y-60)*.05
                x+=dx*max(0,min(y+35,90))*(-.14)
                if r in (13,14,15): zz+= (5 if dy>0 else -7)*abs(dy)
                if r>=16:zz+=max(0,(-y-147)*.11)+7*max(0,1-abs((y+4)/57))
            b.append(vert((s*x,y,zz),legw(s,zz,dy if r<3 else dy*10 if r<7 else 0),(dx,dy,r)))
        typ='pants' if r<7 else 'boot'
        link(a,b,typ,typ+str(s),seam=10 if r<=13 else 9)
        if r==2:cut(a[10],a[11])
        if r==14: cut(a[10],a[9])
        a=b
    close(a,vert((105*s,-70,0),'foot'+('R' if s>0 else 'L')),'sole')
def arm(s,hole):
    d='R' if s==1 else 'L'
    def point(t,u,y,w=None):
        if w==None:
            if t<340:w=weights('arm'+d,'fore'+d,sm((t-143)/154))
            else:w=weights('fore'+d,'hand'+d,sm((t-390)/103))
        bend=max(0,t-445)
        x=199.5+.594*t+.804*u+bend*.035
        z=1101.6-.804*t+.594*u-bend*.02
        y-=.08*max(t-231,0)+bend*.14
        return vert((x*s,y,z),w,(t,u,y))
    # sleeve, turnover, bare forearm and leather gauntlet
    rows=[]
    for r,(t,rx,ry) in enumerate([(41,94,98),(97,100,104),(154,83,86),(196,77,78),(225,68,73),(232,85,88),(246,92,92),(287,86,84),(300,76,77),(300,61,62),(333,57,59),(387,45,47),(393,54,56),(407,59,60),(443,55,58),(452,49,53),(494,39,65)]):
        if r in (6,10,13):continue
        b=[]
        for i in range(10):
            q=(i-2)*tau/10+(.24 if r==1 else 0)
            u=-cos(q);y=sin(q)
            tt=t
            if r==0:tt+=-u*25+6
            if r<=1 and u<0:
                u*=.70 if r==0 else .71
                if r==1:tt+=18
            if r in [2,3,4]:
                tt+=10*sin(2*q+r*1.4+s)
                u*=1+.088*cos(3*q+r)
                if r==2:u*=.90
                if r==3:u*=1.064
            if 5<=r<=9:
                tt+=4*y+2*sin(q*3+r*.2)
            if r in [12,13,14,15]: tt+=6*y+1.5*sin(q*2+r)
            # Stagger the diagonal flow of the sleeve across the high-twist shoulder.
            w = weights('chest','arm'+d,[.135,.826][r]) if r<=1 else None
            b.append(point(tt,rx*u,ry*y,w))
        if r==0:
            a=hole
            # map armpit, shoulder crown, front and back
            m=[0,1,2,3,4,4,5,5,6,7,7,8,9,9,10,10,10]
            for j in range(16):
                p=[hole[j],hole[(j+1)%16],b[m[j+1]%10]]
                if m[j+1]!=m[j]:p+=[b[m[j]%10]]
                poly(p,'sleeve','arm'+d)
            cut(a[2],b[2])
        else:
            tag='sleeve' if r<5 else 'roll' if r<10 else 'forearm' if r<12 else 'glove'
            if r==1:
                for i in range(10):
                    j=(i+1)%10
                    a=rows[-1]
                    poly([a[i],a[j],b[(i+2)%10]],tag,'arm'+d)
                    poly([a[i],b[(i+2)%10],b[(i+1)%10]],tag,'arm'+d)
                cut(a[2],b[3])
                cut(b[3],b[2])
            else:link(rows[-1],b,tag,'arm'+d if r<=11 else 'hand'+d,seam=2,skip=[9,0] if r==16 else [])
        rows.append(b)
    a=b
    # Palm flows into four digit webs
    b=[]
    for i in range(10):
        f=i-2 if i<=4 else 7-i
        y=(f)*31
        u=(-1 if i<=4 else 1)*(31-2.7*f*f)
        b.append(point(533-3*f*f,u,y))
    # i0..4 = -2,-1,0,1,2 (inside), i5..9 outside
    link(a,b,'glove','hand'+d,seam=2,skip=[9,0])
    # Thumb base
    a=pathloop(rows+[b],9,11,len(rows)-2,len(rows))
    for j,(t,u,y,ru,ry) in enumerate([(489,-40,-71,23,22),(521,-53,-76,23,20),(542,-61,-74,16,15)]):
        new=[]
        for i in range(8):
            q=(i-1)*tau/8
            new.append(point(t-ry*.36*cos(q),u-ru*sin(q),y-ry*cos(q)))
        link(a,new,'glove','thumb'+d,seam=5)
        a=new
    poly(a,'glove','thumb'+d)
    for k in range(4):
        a=[b[k],b[k+1],b[8-k],b[9-k]]
        for j in range(3):
            v=(k-1.5)
            new=[]
            for i in range(4):
                side=(-1 if i<2 else 1)
                t=[555,585,599][j]-[5,1,7,24][k]
                u=[-2,-16,-28][j]+side*([19,16,10][j]-(k==3)*2)
                y=v*(34+j*1.65)+(1 if i in (1,2) else -1)*[12.35,12.8,9][j]
                new.append(point(t+side*j*3,u,y))
            link(a,new,'digit',d+str(k),seam=0)
            a=new
        poly(a,'digit',d+str(k))
torso()
