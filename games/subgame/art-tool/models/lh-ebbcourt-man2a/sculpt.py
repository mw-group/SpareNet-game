"""Control cages in millimetres. Ports are open loops shared by the next patch."""
import numpy as np
from math import sin,cos,pi,exp,sqrt,atan2
layers={}; V=[]; W=[]; F=[]; UV=[]; groups=[]
def point(x,y,z,w):
    i=len(V)
    V.append((x,y,z))
    W.append({k:t for k,t in w.items() if t>1e-6})
    return i
def blend(t,a,b):
    t=min(1,max(0,t))
    return {a:1-t,b:t}
def face(v,uv,g):
    F.append(list(v));UV.append(uv);groups.append(g)
def G(t):return exp(-t*t)
def inter(t,a,b):return min(1,max(0,(t-a)/(b-a)))
def mark(name):print(name,len(V),sum(len(f)-2 for f in F))
def strip(rows,box,g,ys=None,start=0,cut=None,us=None,pad=5):
    # Stitch loops in arc order, including unequal valencies at the poles.
    for i,r in enumerate(rows):
        if g.startswith(("arm","leg","head")):
            for j in r: layers[j]=i
    x,y,r,b=box
    if ys is None:
        ys=[0]
        for a,c in zip(rows,rows[1:]):
            dif=[np.linalg.norm(np.subtract(V[j],V[c[round(i*len(c)/len(a))%len(c)]])) for i,j in enumerate(a)]
            ys.append(ys[-1]+max(np.mean(dif),12))
    for k,(a,c) in enumerate(zip(rows,rows[1:])):
        def v(k):return y+pad+(b-y-2*pad)*ys[k]/ys[-1]
        def u(f):return x+pad+(r-x-2*pad)*(np.interp(f,*us) if us else f)
        n=len(a);m=len(c)
        i=j=0
        def av(i):return a[(i+round(start*n))%n]
        def cv(j):return c[(j+round(start*m))%m]
        while i<n or j<m:
            di=(i+.5)/n;dj=(j+.5)/m
            both=abs(di-dj)<=.49/max(m,n) or n==m
            ii=i+int((both or di<dj) and i<n)
            jj=j+int((both or dj<di) and j<m)
            if not cut or not cut(k,(i+round(start*n))%n):
                f=[av(i)]; uv=[(u(i/n),v(k))]
                if ii!=i:f.append(av(ii));uv.append((u(ii/n),v(k)))
                if jj!=j:f.append(cv(jj));uv.append((u(jj/m),v(k+1)))
                f.append(cv(j));uv.append((u(j/m),v(k+1)))
                face(f,uv,g)
            i,j=ii,jj
def lid(r,box,g,center=None,pad=5):
    x,y,x1,y1=box
    uv=[((x+x1)/2+((x1-x)/2-pad)*sin(i*2*pi/len(r)),(y+y1)/2+((y1-y)/2-pad)*cos(i*2*pi/len(r))) for i in range(len(r))]
    if center is None:
        # triangulate across the short way
        for i in range(len(r)//2):
            L=list(dict.fromkeys([i,i+1,(-i-1)%len(r),(-i)%len(r)]))
            face([r[t] for t in L],[uv[t] for t in L],g)
    else:
        for i in range(len(r)):face([r[i-1],r[i],center],[uv[i-1],uv[i],((x+x1)/2,(y+y1)/2)],g)
def port(rows,i,j,k,l):
    return ([rows[k][s] for s in range(i,j)]+[rows[s][j] for s in range(k,l)]
           +[rows[l][s] for s in range(j,i,-1)]+[rows[s][i] for s in range(l,k,-1)])
def orb(n):return [2*pi*i/n for i in range(n)]
def neck(z):return blend((z-1270)/78,'chest','head')
def core(z):return blend((z-814)/211,'hips','chest')
# From the lower edge of the jersey through scapulae and trapezius
tr=[]
for k,(z,rx,ry,cy) in enumerate([
 (842,189,145,0),(852,195,150,0),(884,187,143,0),(902,176,132,1),
 (935,180,135,2),(971,172,130,3),(1011,173,132,2),(1054,178,142,1),(1106,199,149,0),
 (1166,207,152,0),(1221,211,142,4),(1263,209,116,6),
 (1289,150,99,5),(1304,108,88,4),(1325,93,86,5)]):
    if k==3:continue
    r=[]
    for i,t in enumerate(orb(24)):
        a=abs(sin(t));f=cos(t);side=min(i,24-i)
        h=z+ (4*cos(2*t)+4*sin(3*t+.8))*inter(k,6,2)
        d=(7*sin(4*t+.6*k)+4*sin(3*k+2*t))*G((k-4.6)/2.2)
        h+=sin(4*t+1.8*k)*12*G((k-4.5)/2.3)
        x=(rx+d)*sin(t); y=cy-(ry+d)*f
        y-= (6*G((abs(x)-89)/64)-5*G(x/21))*G((z-1152)/84)*f
        if k>=8 and 4<=side<=8:
            u=(side-6)/2
            x=np.sign(x)*[158-7*u*u,183-26*u*u,197-40*u*u,200-47*u*u][k-8] if k<=11 else x
            if k<=11:
                y=3+u*[68,98,96,63][k-8]
                h=[1130+8*u*u,1165,1224,1291-23*u*u][k-8]
        if k==11 and side in (3,9):h-=10
        if k==12:h+=10*a
        r.append(point(x,y,h,neck(h) if k>=12 else core(h)))
    tr.append(r)
strip(tr,(0,338,530,666),'body',start=.5,cut=lambda k,i:7<=k<10 and (4<=i<8 or 16<=i<20))
mark('torso')
# A fitted, sculpted face. More meridians at the centre for the nose and lip.
angles=[0,5.1,10.6,16,22.6,30,38,47,57,68,79,90,102,115,128,141,154,167,180]
angles=np.radians(angles+[-a for a in angles[-2:0:-1]])
hr=[tr[-1]]
# z,x radius, front depth, back depth, central nose width and projection
prof=[
 (1340,102,139,100,0,0),(1359,129,174,121,0,0),
 (1382,152,181,140,0,0),(1399,162,175,151,0,0),
 (1417,168,167,164,0,0),(1436,176,176,174,0,0),
 (1452,177,180,181,21,8),(1461,178,176,184,31,36),
 (1475,179,172,189,32,44),(1488,178,169,192,26,36),
 (1504,176,166,194,20,19),(1524,174,166,196,17,10),
 (1544,175,169,196,18,4),(1561,177,174,195,0,0),
 (1579,178,173,194,0,0),
 (1585,189,183,204,0,0),(1596,192,186,207,0,0),
 (1627,190,183,205,0,0),(1634,184,177,201,0,0)]
for k,(z,rx,front,back,nw,nd) in enumerate(prof):
    if k==16:continue
    r=[]
    for i,t in enumerate(angles):
        c=cos(t);s=sin(t); x=rx*s; a=abs(x)
        y= -c*(front if c>0 else back)
        h=z
        if c>0:
            # cheeks and squared jaw, tucked eye sockets, philtrum and raised moustache
            y-=c*s*s*(51+21*G((z-1394)/50))
            h+= (1-c)*(13*G((z-1360)/56))
            y+=c*(7*G((a-65)/46)*G((z-1514)/26)-11*G((a-96)/43)*G((z-1473)/29))
            y-=c*G((z-1438)/16)*(11*G((a-43)/38)+5*G((a-97)/19))
            h+=c*(12*G((a-82)/34)*G((z-1418)/26)-4*G((a-28)/32)*G((z-1421)/31))
            if nd:
                y-=nd*exp(-(a/nw)**2.6)+G((z-1464)/11)*G((a-34)/8)*11
                h-=4*G(a/20)*G((z-1460)/9)
            y-=5*G((z-1375)/25)*cos(.14*a)*c
        h-=inter(k,7,14)*(1-c)*30
        if k<=3:h+=G((c+.2)/.6)*k*1.6
        r.append(point(x,y,h,neck(z)))
    hr.append(r)
# asymmetric, wind-swept waves. flow along a spiral over the crown
def wave(t,k):
    a=t+[0,0,.07,.23,.46,.75,.95][k]
    b=sin(8*a+.6*sin(3*a)+.6)
    c=cos(5*a+.7)
    return (b*.63+.37*c)
for k,(z,rx,dep,drift) in enumerate([(1643,181,188,0),(1658,194,200,-3),(1682,194,200,-6),
                                         (1704,168,174,-6),(1719,119,127,-2),(1725,69,78,1)]):
    r=[]
    for t in angles:
        c=cos(t);s=sin(t);m=wave(t,k)
        fo=G((t+.51)/.38)*G((k-1.6)/1.24)
        tuft=G((t+1.28)/.38)*G((k-2.5)/.84)
        d=m*[3,10,16,12,8,4,1][k]+fo*22+tuft*20
        h=z-(1-c)*[30,28,25,18,10,4,1][k]+m*[0,4,10,15,14,10,5][k]
        h+=c*s*19*G((k-2.7)/2)-fo*21+tuft*18
        h+=G((t-.44)/.54)*G((k-3)/1.4)*17-G((t+.57)/.39)*G((k-4.2)/1.35)*19
        h+=G((t+1.19)/.29)*G((k-2.3)/.9)*15
        h+=G((t+1.66)/.29)*G((k-1.7)/.9)*9
        h+=6*sin(6*t+.6*k)*G((k-4.6)/1.12)
        d+=10*m*G((k-2.75)/1.74)
        r.append(point((rx+d)*s+drift,7-(dep+d)*c,h,{'head':1}))
    hr.append(r)
ys=[0,10,20,34,48,63,78,93,105,119,133,151,171,191,208,222,229,253,260,266,277,293,309,324,338]
strip(hr,(0,0,1024,338),'head',start=.5,ys=ys,cut=lambda k,i:6<=k<12 and (10<=i<12 or 24<=i<26),
      us=([0,7/36,.5,29/36,1],[0,.134,.5,.866,1]))
lid(hr[-1],(942,932,1024,1024),'head',point(3,5,1728,{'head':1}))
for mir in range(2):
    s=1-2*mir
    L=port(hr,10,12,6,12) if s==1 else port([r[::-1][-1:]+r[::-1][:-1] for r in hr],10,12,6,12)
    # conform oval ear bowl opening toward camera
    er=[L]
    for k in range(3):
        r=[]
        for i in range(16):
            t=(i-1)*2*pi/16
            f=sin(t);u=-cos(t)
            x=[195,203,203][k]+f*[18,24,13][k]*(1+.15*u)+u*6
            y=[6,-26,-31][k]+f*[27,18,10][k]+u*4
            h=1480+u*[51,48,29][k]
            r.append(point(s*x,y,h,{'head':1}))
        er.append(r)
    l=600+mir*120
    strip(er,(l,932,l+85,1024),'ear',ys=[0,1,2,3])
    lid(er[-1],(l+85,932,l+120,1024),'ear',point(s*195,-14,1481,{'head':1}))
mark('head')
# shorts yoke and shared gusset
pr=[tr[0]]
for k,(h,rx,ry) in enumerate([(832,179,135),(792,192,146),(742,201,149),(702,201,142)]):
    r=[]
    for i,t in enumerate(orb(24)):
        a=abs(sin(t)); c=cos(t)
        z=h+5*sin(2*t+.4)-k*4*(1-a)
        x=rx*sin(t)
        y=4-ry*c+c*G(a/.19)*[0,2,9,24][k]
        y-=k*c*G((a-.53)/.31)*4
        if abs(x)<1:x=0
        r.append(point(x,y,z,{'hips':1} if k<2 or a<.01 else blend((.24 if k==2 else .65)*min(1,a*2.4),'hips','leg'+('R' if x>0 else 'L'))))
    pr.append(r)
strip(pr,(600,666,1024,753),'shorts',start=.5)
bridge=[point(0,y,z,{'hips':1}) for y,z in [(69,666),(-4,656),(-69,665)]]
for side,s in enumerate([1,-1]):
    let='LR'[int(s>0)]
    lr=[[pr[-1][s*i] for i in range(13)]+bridge]
    for k,(z,x0,y0,rx,ry) in enumerate([
         (637,109,3,101,137),(579,115,0,101,129),(537,118,1,105,128),
         (518,119,1,105,127),(514,119,1,79,90),(479,117,-2,74,76),(442,117,-6,65,69),
         (412,117,-9,65,70),(385,118,-1,63,66),(347,119,9,69,72),(301,121,17,72,75),
         (254,121,17,65,65),(192,122,10,51,53),(143,123,5,43,46),(104,124,4,44,47),
         (79,125,-4,48,61),(54,129,-29,57,93),(36,131,-51,64,121),
         (16,131,-54,65,125),(3,131,-52,62,119),(0,131,-51,55,111)]):
        if k==19:continue
        r=[]
        for i,ang in enumerate(orb(16)):
            t=ang-pi/4;c=cos(t);a=sin(t)
            x=x0+a*rx;y=y0-ry*c;h=z
            if k<5:
                h-=4*a+4*cos(2*t+.7)
                h+=G(k/1.6)*(-13*c*c+21*max(0,-a))
                x+=3*cos(t*5+.34*k)*a
                y-=6*cos(t*5+.34*k)*c
            if k>=15:
                x+=max(c,0)*19+a*c*8
                h+=c*[-5,-8,-6,-1,0,0][k-15]+(1-c*c)*max(0,-a)*[0,0,0,4,8,7][k-15]
                if c>0 and k>=17:
                    # square the toe block and turn the feet slightly out
                    y-=c*(a*a)*78+max(0,-a)*10
                    x-=5*c*c
            w=blend((k+1)*.34,'hips','leg'+let) if k<2 else blend((485-z)/137,'leg'+let,'shin'+let)
            r.append(point(s*x,y,h,w))
        lr.append(r)
    strip(lr,(side*300,666,300+side*300,1024),'leg'+let,ys=[0,34,63,84,96,109,123,139,153,166,185,205,225,249,268,285,298,313,328,339,358])
    lid(lr[-1],(840+51*side,932,891+51*side,1024),'foot',point(s*131,-54,0,{'shin'+let:1}))
mark('legs')
for side,s in enumerate([1,-1]):
    let='LR'[int(s>0)]
    L=port([[r[s*i] for i in range(24)] for r in tr],4,8,7,10)
    L=L[2::-1]+L[:2:-1]
    for i,p in enumerate(L):
        x,y,z=V[p]
        W[p]=blend(.18+.22*(z-1100)/180,'chest','arm'+let)
    ar=[L]
    for k,(z,x0,y0,rx,ry,dz,sw) in enumerate([
        (1197,213,2,40,100,74,.58),(1173,237,3,54,97,64,.82),
        (1135,248,4,56,82,44,.98),(1091,253,1,64,76,20,1),(1051,257,0,65,78,6,1),
        (1007,262,2,54,60,6,1),(980,265,2,53,59,6,1),
        (955,270,-3,56,63,5,1),(910,280,-4,58,66,8,1),(849,291,-3,49,56,7,1),
        (798,299,-2,39,44,5,1),(793,300,-2,46,50,6,1),
        (741,307,-3,43,46,6,1),(734,307,-3,36,39,5,1),
        (710,310,-4,35,39,4,1)]):
        if k==5:continue
        r=[]
        for i,t in enumerate(orb(14)):
            a=-cos(t);c=sin(t)
            h=z+dz*a
            x=x0+rx*a;y=y0-ry*c
            if k<3:x+=6*c*c
            if k==0:
                x-=2*max(0,a)
                h+=3*max(0,a)
            if k==1:h+=6*max(0,a)
            if k==1:x+=2*max(0,a)
            if k==6:y+=5*max(0,-c)**4
            w=blend(sw,'chest','arm'+let) if k<4 else (blend((1040-z)/119,'arm'+let,'fore'+let) if k<10 else blend((756-z)/78,'fore'+let,'hand'+let))
            r.append(point(x*s,y,h,w))
        ar.append(r)
    strip(ar,(530+side*247,338,777+side*247,666),'arm'+let)
    # hand in local coordinates across palm, along front to little-finger edge
    def hp(x,y,z):
        return point(s*(313+.927*x+.375*y),-6+.927*y-.375*x,z,blend((756-z)/78,'fore'+let,'hand'+let))
    palm=[ar[-1]]
    for k,(h,rx,ry) in enumerate([(687,38,49),(656,35,54),(627,30,54)]):
        r=[]
        for i,t in enumerate(orb(20)):
            a=-cos(t);c=-sin(t)
            x=rx*a-6*c*c
            y=ry*c
            if k==2 or k==1:
                y=ry*np.clip((i-10 if i>5 and i<15 else (20-i if i>=15 else -i))/4,-1,1)
                x=(1 if 5<i<15 else -1)*rx*(.86-.24*c*c) if i not in (5,15) else -5
            r.append(hp(x,y,h-6*max(c,0)**2))
        palm.append(r)
    base=600+212*side
    strip(palm,(base,753,base+151,826),'hand'+let,cut=lambda k,i:k==1 and 3<=i<6)
    thumb=[port(palm,3,6,1,2)]
    for j,(x,y,z) in enumerate([(-24,-72,662),(-34,-85,641),(-39,-92,622),(-36,-91,611)]):
        thumb.append([hp(x-cos(t+.4)*[21,18,16,11][j],y-sin(t+.4)*[15,15,16,10][j],z+cos(t+.4)*[9,7,3,1][j]+sin(t+.4)*[17,9,2,0][j]) for t in orb(8)])
    strip(thumb,(base+151,753,base+212,826),'hand'+let)
    lid(thumb[-1],(base+170,901,base+212,932),'hand'+let,hp(-34,-90,605))
    last=palm[-1]
    across=[last[5]]+[hp(-3,y,624) for y in (-27,0,27)]+[last[15]]
    for finger in range(4):
        i=2*finger
        r=[last[(4-i)%20],across[finger],last[6+i],last[7+i],last[8+i],across[finger+1],last[(2-i)%20],last[(3-i)%20]]
        fr=[r]
        for j,(x,z) in enumerate([(1,606),(-4,580),(-13,562),(-18,558)]):
            if j==2:continue
            h=z+[6,0,8,20][finger]*[.34,.73,1,1][j]
            y=(finger-1.5)*[28,29.5,31,32][j]
            f=1-finger*.038
            fr.append([hp(x+[0,0,-4,-8][finger]-cos(t)*[15,14,12,10][j]*f,y-sin(t)*[12.2,12,11,9][j]*f,h+cos(t)*[0,4,6,4][j]) for t in orb(8)])
        a=base+finger*53
        strip(fr,(a,826,a+53,901),'hand'+let,start=.125)
        lid(fr[-1],(base+42*finger,901,base+42*finger+42,932),'hand'+let,hp(x+[0,0,-4,-8][finger]-2.6,y,h-5.5))
    mark(let)
# compact out vertices in cutouts and set exact reference height at ground level
used=sorted(set(i for f in F for i in f))
idx={v:i for i,v in enumerate(used)}
U=np.array([layers.get(i,25 if V[i][2]>1700 else 0) for i in used])
V=np.array([V[i] for i in used])
V[:,2]=V[:,2]*1.002
crown=V[:,2]>1640
V[crown,2]=1640+(V[crown,2]-1640)*97.3046875/(V[:,2].max()-1640)
W=[W[i] for i in used]
F=[[idx[i] for i in f] for f in F]
from collections import Counter
edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
print('topology',len(V),len(edges),len(F),len(V)-len(edges)+len(F),'nonmanifold',len([1 for x in edges.values() if x!=2]))
# Soften ear roots, crown, and the webs between the fingers.
links=[[] for v in V]
for i,j in edges:links[i].append(j);links[j].append(i)
for it in range(2):
    cage=V.copy()
    for i,(x,y,z) in enumerate(cage):
        r=abs(x)
        strength=0
        if 1430<z<1530 and r>169 and -52<y<54:strength=.27 if r<204 else .13
        if z>1628:strength=.11
        if 552<z<707 and r>222:strength=.075 if z<612 else .20
        if 1110<z<1303 and r>142:strength=.085 if z>1170 else .015
        if 630<z<762 and r<204:strength=.10
        V[i]+=strength*(np.mean(cage[links[i]],0)-cage[i])
# Keep the short edges of bevels and fingertip loops above 8 mm as well.
edgearr=np.array(list(edges))
for _ in range(48):
    I,J=edgearr.T
    diff=V[I]-V[J]
    lengths=np.linalg.norm(diff,axis=1)
    dv=(.41*np.maximum(8.15/lengths-1,0))[:,None]*diff
    np.add.at(V,I,dv)
    np.add.at(V,J,-dv)
crest=V[:,2]>1615
V[crest,2]=1615+(V[crest,2]-1615)*122.3046875/(V[:,2].max()-1615)
# Spread the influence through the shirt, then around each socket.
for i,(x,y,z) in enumerate(V):
    a=abs(x);side='R' if x>0 else 'L'
    if 506<z<840 and a<230 and 'hand'+side not in W[i] and 'fore'+side not in W[i]:
        alpha=np.interp(z,[506,563,626,688,745,800,840],[1,.97,.80,.58,.33,.10,0])
        t=inter(a,0,55)
        W[i]={'leg'+side:alpha*(.5+.5*t),'leg'+('L' if side=='R' else 'R'):alpha*(.5-.5*t),'hips':1-alpha}
    if 950<z<1310 and 'arm'+side in W[i] and 'fore'+side not in W[i]:
        u=U[i]
        # The raised-arm motions rotate predominantly around X or Y.
        t=np.interp(u,[0,1,2,3,4,5],[.13,.25,.44,.83,.99,1])
        t=max(t,.80*inter(a,195,269)*inter(z,1100,1240))
        t=max(t,inter(abs(y),79,14)*inter(u,0,2)*.83)
        blendin=inter(a,215,170)
        t=t*(1-blendin)+blendin*np.interp(u,[0,1,2,3,4,5],[.23,.54,.81,.96,1,1])
        t+=.195*inter(u,2,0)*inter(abs(y),22,71)*inter(z,1220,1140)
        W[i]=blend(t,'chest','arm'+side)
    if 846<z<1115 and a>191 and ('arm'+side in W[i] or 'fore'+side in W[i]):
        width=83+max(-y,0)*.81
        w=inter(z,980+width,980-width)
        if 'chest' in W[i]:w*=1-W[i]['chest']
        W[i]={'fore'+side:w,'arm'+side:1-W[i].get('chest',0)-w,'chest':W[i].get('chest',0)}
    if 284<z<510:
        w=inter(z,502+max(y,0)*.48,337-max(y,0)*.5)
        W[i]=blend(w,'leg'+side,'shin'+side)
# Averaging on the surface further eases across the joint rings.
nei=[set() for _ in V]
for a,b in edges:
    nei[a].add(b);nei[b].add(a)
for loop in range(3):
    sm=[]
    for i,w in enumerate(W):
        z=V[i,2]
        t=.46 if (560<z<845 or 880<z<1050) else .19 if 316<z<=560 or 1050<z<1310 else .075
        new={b:a*(1-t) for b,a in w.items()}
        for j in nei[i]:
            for b,a in W[j].items():new[b]=new.get(b,0)+a*t/len(nei[i])
        new=dict(sorted([(k,v) for k,v in new.items() if v>.002],key=lambda p:-p[1])[:4])
        total=sum(new.values())
        sm.append({b:float(wt/total) for b,wt in new.items()})
    W=sm
