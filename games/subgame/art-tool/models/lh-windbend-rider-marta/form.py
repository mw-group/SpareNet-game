import numpy as np
from math import *
from collections import defaultdict
verts=[];weights=[];faces=[];charts=[]
X=np.array((1.,0,0));Y=np.array((0.,1,0));Z=np.array((0.,0,1))
def unit(v):return v/np.linalg.norm(v)
def mix(a,b,t):
    if t<=0:return a
    if t>=1:return b
    return {a:1-t,b:t}
def add(p,b):
    verts.append(np.array(p,dtype=float))
    weights.append({b:1.} if type(b)==str else b)
    return len(verts)-1
def sp(x,a):return copysign(abs(x)**a,x)
def ring(p,h,v,n,b,phase=0,pow=1,mod=None):
    r=[]
    for i in range(n):
        t=(i+phase)*2*pi/n
        pt=np.array(p)+h*sp(sin(t),pow)-v*sp(cos(t),pow)
        r.append(add(pt if mod==None else mod(pt,i),b))
    return r
def chart(name,w,h,extent):
    c=len(charts);charts.append((name,int(w),int(h),extent))
    return c
def poly(f,c,uv,light=False):
    if len(f)==4 and len(set(f))==3:
        keep=[i for i,a in enumerate(f) if f.index(a)==i]
        poly([f[i] for i in keep],c,[uv[i] for i in keep],light);return
    if len(f)==4:
        a,b,d,e=(verts[i] for i in f)
        # choose the smoother diagonal
        def score(a,b,d,e):
            n=np.cross(b-a,d-a);m=np.cross(d-a,e-a)
            return n@m/max(1e-7,np.linalg.norm(n)*np.linalg.norm(m))-.00014*np.linalg.norm(a-d)
        ids=[(0,1,2),(2,3,0)] if score(a,b,d,e)>=score(b,d,e,a) else [(1,2,3),(3,0,1)]
        for t in ids:poly([f[i] for i in t],c,[uv[i] for i in t],light)
    elif len(set(f))==3:faces.append((list(f),c,np.array(uv,dtype=float),light))
def grid(name,rs,w,h,close=True,skip=None,start=False,end=False,light=False):
    n=len(rs[0])-(not close)
    c=chart(name,w,h,(n,len(rs)-1+int(start)+int(bool(end))))
    for j,(a,b) in enumerate(zip(rs,rs[1:])):
        v=j+int(start)
        for i in range(n):
            if skip and skip(i,j):continue
            l=(i+1)%len(a)
            poly([a[i],a[l],b[l],b[i]],c,[(i,v),(i+1,v),(i+1,v+1),(i,v+1)],light)
    for yes,r,v,d in [(start,rs[0],1,-1),(end,rs[-1],len(rs)-1+int(start),1)]:
        if yes:
            p=np.mean([verts[i] for i in r],axis=0)
            if type(yes)==tuple:p+=yes
            k=add(p,weights[r[0]])
            for i in range(n):poly([r[i],r[(i+1)%n],k],c,[(i,v),(i+1,v),(i+.5,v+d)],light)
    return c
def fan(name,r,w,h,light=False):
    c=chart(name,w,h,(1,1))
    p=np.array([verts[i] for i in r])
    # convex caps
    k=add(p.mean(0),weights[r[0]])
    for i in range(len(r)):
        t=i*2*pi/len(r);s=(i+1)*2*pi/len(r)
        poly([r[i],r[(i+1)%len(r)],k],c,[(.5+.49*sin(t),.5-.49*cos(t)),(.5+.49*sin(s),.5-.49*cos(s)),(.5,.5)],light)
def rider():
    # torso, a single continuous suit from the crotch to the helmet gasket
    tor=[]
    for j,(y,z,rx,ry,ang,w) in enumerate([
      (370,968,198,151,0,0),(335,1037,181,155,19,.09),(308,1089,150,116,40,.38),
      (249,1129,130,91,49,.72),(181,1183,135,107,52,.95),(111,1239,170,142,52,1),
      (61,1282,190,140,51,1),(-4,1327,192,115,49,1),(-54,1367,164,97,45,1),
      (-78,1389,96,79,42,1),(-91,1400,85,77,39,1),(-118,1431,80,71,29,1),(-133,1455,72,65,21,1)]):
        a=radians(ang)
        def mod(p,i):
            k=min(i,12-i)
            if j==0:
                p[1]+= [ -14,-18,-17,0,2,-6,-9][k]
                p[2]=[972,1003,986,955,926,896,889][k]
                if k in (1,2):p[1]+=36
            if j==1:
                p[2]-=[-56,-51,-33,-6,0,0,2][k]
                if k<=2:p[1]+=13
            if j==2 and k<=2:p[2]+=44;p[1]-=22
            if j in (5,6) and k==1:p+=np.array((0,-9,-9))
            if j==7 and k==3:p+=np.array((0,4,-6))
            if 5<=j<=8 and k in (5,6):
                p+=(cos(a)*Y+sin(a)*Z)*([0,17,23,12][j-5] if k==5 else [7,32,36,28][j-5])
            if j>=9:
                back=[0,0,0,.12,.52,.87,1][k]
                p[1]-=back*[28,32,30,22][j-9]
                p[2]-=back*[25,16,14,7][j-9]
                if j==12:p[2]-=8
            if j in (7,8) and k>=5:
                p[2]-=[8,26][j-7]
                p[1]-=[0,9][j-7]
            if j==8 and 2<=k<=4:p[2]-=12
            if j==0 and k in (4,5,6):p[1]-=[5,14,25][k-4]
            if j==1 and k in (4,5,6):p[1]-=[4,21,29][k-4]
            return p
        tor.append(ring([0,y,z],rx*X,ry*(cos(a)*Y+sin(a)*Z),12,mix('hips','spine',w) if j<9 else mix('spine','head',[.075,.24,.55,.79][j-9]),pow=.89,mod=mod))
    midring=[]
    for i,(a,b) in enumerate(zip(tor[0],tor[1])):
        k=min(i,12-i)
        p=(verts[a]+verts[b])*.5
        if k>=3:
            p+=np.array((copysign([10,10,6,0][k-3],p[0]),[5,15,24,29][k-3],0))
        midring.append(add(p,mix('hips','spine',.035)))
    grid('torso',[tor[0],midring]+tor[1:],388,285,skip=lambda i,j:7<=j<9 and i in (2,3,8,9))
    mid=add([0,364,879],'hips')
    for s in (1,-1):
        side='R' if s==1 else 'L'
        arm='arm'+side;fore='fore'+side;th='thigh'+side;shin='shin'+side
        # upper sleeve, u0 in front/below arm, u2 towards neck, u4 up/back 
        op=[tor[j][s*i] for i,j in [(2,6),(2,7),(2,8),(3,8),(4,8),(4,7),(4,6),(3,6)]]
        for i in op: weights[i]=mix('spine',arm,.27)
        for j in [7,8]: weights[tor[j][s]]=mix('spine',arm,.08)
        sleeve=[op]
        for j,(x,y,z,r,d,a,b,w) in enumerate([
          (212,-33,1300,84,91,39,39,.62),(245,-58,1274,82,88,47,42,.94),
          (269,-79,1241,71,73,50,39,1),(285,-93,1208,61,63,51,35,1),
          (313,-117,1166,62,61,51,34,1.05),(348,-148,1121,54,58,62,21,1.22),
          (365,-174,1095,56,57,67,12,1.50),(366,-201,1077,54,57,68,3,1.78),
          (359,-247,1054,54,56,68,-7,1.97),(357,-262,1047,58,59,68,-8,2),
          (354,-281,1040,56,56,68,-9,2),(340,-353,1009,40,42,68,-9,2),
          (338,-368,1004,42,43,68,-9,2),(337,-380,999,37,38,68,-9,2)]):
            a,b=map(radians,(a,b))
            # outwards normal on right, u2 front/up, u4 outside 
            h=-sin(a)*Y+cos(a)*Z
            v=cos(b)*s*X+sin(b)*(cos(a)*Y+sin(a)*Z)
            if j<3:
                q=[.25,.15,.09][j];h,v=h*cos(q)-v*sin(q),v*cos(q)+h*sin(q)
            if j==0:
                coords=[(182,-12,1218),(169,-79,1250),(179,-111,1326),(210,-82,1382),(258,-25,1382),(282,30,1340),(258,57,1287),(215,45,1241)]
                sleeve.append([add((s*x,y,z),mix('spine',arm,.59)) for x,y,z in coords])
                continue
            sleeve.append(ring([x*s,y,z],r*h,d*v,8,mix('spine',arm,w) if w<=1 else mix(arm,fore,w-1),pow=.91))
        grid('sleeve',sleeve,170,276)
        # glove. Join wrist to palm. loop 0 inboard,2 dorsal,4 outboard,6 underside
        palm=[]
        for x,y,z in [(273,-407,990),(292,-406,1021),(337,-408,1036),(384,-403,1019),(397,-407,987),(382,-408,947),(337,-407,943),(290,-406,949)]:
            palm.append(add([s*x,y,z],fore))
        grid('glove',[sleeve[-1],palm],111,29,skip=lambda i,j:i==7)
        # thumb folded under the grip, contiguous with the palm
        thumb=[[sleeve[-1][7],sleeve[-1][0],palm[0],palm[7]]]
        for profile in [[(300,-358,956),(275,-351,963),(259,-384,953),(285,-391,937)],[(294,-381,925),(273,-379,928),(268,-400,931),(289,-407,922)]]:
            thumb.append([add((x*s,y,z),fore) for x,y,z in profile])
        grid('thumb',thumb,53,38,end=(0,-7,-7))
        digits=[]
        for j,(y,z) in enumerate([(-439,1032),(-469,1011),(-479,981),(-468,952),(-439,939)]):
            r=[]
            for i in range(9):
                d=[1,0,.87,0,.87,0,.87,0,1][i]
                p=(i-4)/4
                ly=y+d*[5,9,10,8,5][j]+6*p*p
                lz=z-d*[7,4,0,-3,-6][j]-p*p*[8,7,3,-3,-5][j]-p*[3,5,2,-1,-5][j]
                r.append(add([(337+(i-4)*14)*s,ly,lz],fore))
            digits.append(r)
        grid('knuckle',digits,75,102,False)
        # palm / finger border
        for k,(a,b) in enumerate([([1,2,3],digits[0]),([3,4,5],[r[-1] for r in digits]),([5,6,7],digits[-1][::-1]),([7,0,1],[r[0] for r in digits[::-1]])]):
            nb=len(b)-1
            c=chart('bridge',61 if nb==8 else 47,23,(nb,1))
            for i in range(nb):
                m=round(i*2/nb);n=round((i+1)*2/nb)
                poly([palm[a[m]],palm[a[n]],b[i+1],b[i]],c,[(m*nb/2,0),(n*nb/2,0),(i+1,1),(i,1)])
        for j,i in enumerate([1,2,3,4,5]):
            weights[tor[0][s*i]]=mix('hips',th,[.18,.26,.30,.14,.08][j])
        for j in (2,3,4):
            weights[midring[s*j]]=mix('hips',th,[.12,.23,.14][j-2])
        # thighs. u0 toward knee cap, 2 outside,4 underside,6 inside
        leg=[[tor[0][s*i] for i in range(1,7)]+[mid,tor[0][0]]]
        # first loop follows pelvis, front -> outside -> back -> inside
        # new u0 top/up-fore u2 outside u4 down-back
        for j,(x,y,z,rx,rz,ang,yaw,w) in enumerate([
          (134,308,938,106,119,39,14,.40),(171,222,920,96,108,72,19,.76),
          (199,137,902,88,91,79,18,.96),(224,51,881,79,80,77,14,1),
          (242,-16,866,74,77,65,10,1.17),(249,-48,861,79,86,47,5,1.32),
          (252,-73,848,83,98,22,0,1.48),(253,-78,824,81,92,-3,-2,1.64),
          (249,-55,788,74,79,-24,-5,1.84),(244,-28,758,63,66,-35,-6,1.96),
          (240,-10,730,62,65,-36,-7,2),(236,12,703,65,71,-36,-7,2),
          (230,56,653,65,72,-36,-7,2),(221,108,589,55,60,-36,-7,2),
          (211,158,532,49,55,-30,-6,2),(209,177,509,52,62,-22,-4,2),
          (207,188,484,55,82,-14,-2,2),(206,174,459,58,111,-7,0,2),
          (206,170,430,61,127,-3,0,2),(206,170,417,62,131,0,0,2),
          (206,170,396,59,127,0,0,2)]):
            a,b=map(radians,(ang,yaw))
            u=s*X*cos(b)+sin(b)*Y; v=cos(a)*Y-sin(a)*Z
            def mod(p,i):
                if j==0 and i in (0,1,7):p+=Y*10-Z*17
                if j==0 and i==6:p[2]-=32
                if i in (3,4,5) and 4<=j<=11:
                    p[1]=[51,32,17,10,14,24,39,63][j-4]+(i-4)*5
                    p[2]=[798,794,788,780,769,757,742,724][j-4]+([18,14,10,6,3,-1,-4,-7][j-4] if i!=4 else 0)
                if i==5 and 4<=j<=9:
                    p[0]+=s*10
                if j in range(1,10) and i in (5,6,7):
                    p[0]+=s*[0,21,24,19,19,18,16,14,9,6][j]*(1 if i==6 else .65)
                if i in (4,5,6) and 4<=j<=10:
                    f=[.2,.55,1,1,.8,.47,.18][j-4]
                    p+=f*np.array(([0,-11,11] if i==4 else [10*s,-12,13] if i==5 else [9*s,1,6]))
                if j>=16:
                    f=[0,15,28,32,32][j-16]
                    if i in (0,1,7):p[1]-=f
                    if i in (0,1,7) and j==18:p[1]-=10;p[2]+=16
                    if i in (0,1,7) and j>=19:p[2]+=10
                    if j>=18 and i in (2,3,4,5,6):p[2]+=[21,23,28][j-18]
                    if j==17:p[2]+=10
                    if j==16:p[2]+=6
                    if i in (0,1,7) and j>=18:p[2]+=6
                    if i in (3,4,5):p[1]+=8
                return p
            if j==0:
                coords=[(135,213,1010),(210,249,996),(233,332,939),(212,394,875),(136,421,855),(72,425,873),(57,319,939),(78,228,971)]
                leg.append([add((s*x,y,z),mix('hips',th,t)) for (x,y,z),t in zip(coords,[.58,.63,.49,.28,.18,.12,.27,.41])])
                continue
            leg.append(ring([s*x,y,z],rx*u,rz*v,8,mix('hips',th,w) if w<=1 else mix(th,shin,w-1),pow=.89 if j<15 else .69,mod=mod))
        # distribute the large bends over extra loops
        for j,w in enumerate([.035,.12,.23,.335,.435,.525,.615,.717,.822,.915,.98],start=2):
            for i,a in enumerate(leg[j+1]):
                if i in (5,6,7):
                    weights[a]=mix(th,shin,w)
        grid('leg',leg,217,421,end=True)
    helmet(tor[-1])
def helmet(base):
    # shell, 16 radials. aperture slopes to hug cheekbones
    rows=[]
    for j,(cy,z,w,d,pw) in enumerate([
         (-177,1444,100,135,.83),(-190,1453,114,157,.81),(-193,1489,134,171,.79),
         (-201,1518,144,175,.84),(-202,1559,151,184,.85),(-201,1596,154,181,.86),
         (-201,1637,151,175,.87),(-198,1650,151,175,.88),(-194,1693,126,141,.95),
         (-191,1726,92,104,.99),(-190,1746,51,59,1)]):
        def mod(p,i):
            k=min(i,16-i)
            if j<=2:p[2]+=([ -18,-15,-9,3,22,34,41,44,45],[ -20,-16,-7,8,18,30,37,40,42],[ -8,-4,7,22,18,17,15,15,15])[j][k]
            if j<=2:
                if k>=4:p[1]-=[17,12,10][j]
                if k==3:p[1]-=13
                if k==0:p[2]-=10
                if k==1:p[2]-=4
                if k in (3,4):p[2]+=11
            if j<=4 and k>=5:
                t=[0,.54,.86,1][k-5]
                p[1]-=t*[30,21,16,9,2][j]
                p[2]+=t*[1,5,10,13,4][j]
            if j in (3,4,5,6):
                if k==3:p[0]=copysign([119,127,129,121][j-3],p[0]);p[1]=[-283,-282,-283,-292][j-3]
                if j==3 and k==3:p[2]+=14
                if j==6:p[2]-=[0,2,7,14,8,1,0,0,0][k]
            if j==7:p[2]-=[0,2,6,11,6,0,0,0,0][k]
            if j in (7,8,9):p[2]+=max(0,6-k)*.6
            return p
        rows.append(ring([0,cy,z],X*w,Y*d,16,'head',pow=pw,mod=mod))
    # connect 12->16
    c=chart('gasket',183,34,(16,1))
    for q in range(4):
        a=[base[(i+3*q)%12] for i in range(4)]
        b=[rows[0][(i+4*q)%16] for i in range(5)]
        ids=[(0,0),(1,1),(1,2),(2,3),(3,4)]
        for (i,k),(l,m) in zip(ids,ids[1:]):
            f=[a[i],a[l],b[m],b[k]]
            uv=[(4*q+i*4/3,0),(4*q+l*4/3,0),(4*q+m,1),(4*q+k,1)]
            if i==l:f=f[1:];uv=uv[1:]
            poly(f,c,uv)
    for j,r in enumerate(rows[:7]):
        for i,a in enumerate(r):
            k=min(i,16-i)
            if k>3:weights[a]=mix('spine','head',1-[.24,.25,.25,.23,.18,.115,.04][j]*min(1,max(0,(k-3)*.44)))
    grid('helmet',[r[4:]+r[:4] for r in rows],490,222,skip=lambda i,j:2<=j<6 and 9<=i<15,end=(0,0,6.9297))
    op=rows[2][-3:]+rows[2][:4]+[r[3] for r in rows[3:6]]+(rows[6][-3:]+rows[6][:4])[::-1]+[r[-3] for r in rows[3:6][::-1]]
    def inset(p):
        x,y,z=p
        return [x*.915,y+13,(z-1568)*.864+1568]
    rim=[add(inset(verts[i]),'head') for i in op]
    grid('rim',[op,rim],275,19)
    # from outer cheek to bridge of nose
    face=[]
    for j,(zz,points) in enumerate([
       (1490,[(0,-311),(21,-305),(38,-298),(59,-282),(80,-263)]),
       (1508,[(0,-328),(24,-324),(47,-311),(74,-291),(92,-261)]),
       (1531,[(0,-335),(20,-329),(53,-320),(81,-295),(99,-258)]),
       (1543,[(0,-349),(17,-331),(56,-322),(85,-298),(99,-260)]),
       (1560,[(0,-339),(23,-329),(58,-321),(87,-300),(100,-262)]),
       (1579,[(0,-337),(25,-331),(59,-325),(87,-300),(100,-265)]),
       (1608,[(0,-338),(27,-335),(57,-328),(87,-303),(99,-267)]),
       (1619,[(0,-345),(27,-342),(57,-335),(86,-313),(103,-270)])]):
        row=[]
        for i in range(-4,5):
            x,y=points[abs(i)];z=zz
            if j==0:z+=[0,0,5,14,31][abs(i)]
            if j==1:z+=[0,0,3,12,23][abs(i)]
            if j==2:z+=[0,0,0,1,3][abs(i)]
            if j==6:z+=[-24,-19,-10,-18,-24,-11,-5,-22,-18][i+4];y-=11
            if j==7:y-=4
            if abs(i)<=3:y-=3
            if j==1 and abs(i)>=3:z-=2
            if j==0 and abs(i)>=3:z-=3
            if j in (6,7) and abs(i)<4:x+=0
            row.append(add((copysign(x,i),y,z),'head'))
        face.append(row)
    grid('face',face,208,162,False)
    # join via segmented loft zipper, align sides of opening to face
    edge=face[0]+[r[-1] for r in face[1:-1]]+face[-1][::-1]+[r[0] for r in face[1:-1][::-1]]
    c=chart('lining',220,31,(30,1))
    for q in range(4):
        na,nb=(6,8) if q%2==0 else (4,7)
        a0=[0,6,10,16][q];b0=[0,8,15,23][q]
        for i in range(nb):
            ai=round(i*na/nb);aj=round((i+1)*na/nb)
            f=[rim[a0+ai],rim[(a0+aj)%20],edge[(b0+i+1)%30],edge[b0+i]]
            uv=[(b0+ai*nb/na,0),(b0+aj*nb/na,0),(b0+i+1,1),(b0+i,1)]
            if ai==aj:f=f[1:];uv=uv[1:]
            poly(f,c,uv)
def bike():
    # monocoque including the tank, saddle, tail, engine shroud
    rs=[]
    for j,(y,top,wd,shoulder,waist,bottom,wb) in enumerate([
          (-443,895,68,852,803,755,54),(-360,960,132,913,795,702,112),
          (-266,1011,167,948,751,448,144),(-165,1030,179,950,719,342,156),
          (-41,1024,173,960,711,334,156),(67,986,139,927,745,355,145),
          (146,917,114,879,780,456,121),(182,897,106,864,796,626,82),
          (258,882,108,850,785,710,72),(392,884,116,859,818,769,73),
          (489,907,120,883,828,785,80),(570,947,109,920,849,803,86),
          (599,954,103,929,854,818,82),(759,981,94,954,888,865,76),
          (916,1000,84,981,922,911,69),(961,997,77,978,940,927,58)]):
        front=j<=7
        yy= y if j!=7 else 160
        prof=[(0,y,top),(.67*wd,y,top-(9 if j>7 else 19)),(wd,y,shoulder),
             (.95*wd if j>6 else wb+6,yy,waist),(wb,yy,bottom+(14 if j>7 else 51)),(0,yy,bottom)]
        if 2<=j<=6:prof.insert(4,(wb+8,y,.45*(waist+bottom)))
        else:prof.insert(4,(.94*wd,(yy+y)/2,(waist+bottom)*.5+5))
        if 2<=j<=7:
            for ii in range(1,4):
                a,b,h=prof[ii];prof[ii]=(a*[1,1,.92,.88,.76,.71,.74,.81][j],b,h)
        if j>=8:
            prof[3]=(.97*wd,y,.69*shoulder+.31*bottom)
            prof[4]=(.89*wd,y,.38*shoulder+.62*bottom)
            prof[5]=(.68*wd,y,bottom+7)
        if j==0:prof[4]=(60,y,790);prof[5]=(46,y,767)
        if j==10: prof[1]=(87,y,902)
        if 7<=j<=10:
            # slim saddle to clear inner thighs
            prof[1]=(wd*.59,y,top-8)
        rs.append([add(p,'frame') for p in prof+[(-x,y,z) for x,y,z in prof[1:-1][::-1]]])
    grid('chassis',rs,335,441,start=True)
    re=ring([0,975,969],X*68,-Z*31,12,'frame',pow=.65)
    grid('taillight',[rs[-1],re],108,31,end=(0,4,1),light=True)
    # broad swept white radiator cowls, tapered inset at aft
    for s in [1,-1]:
        blade=[]
        outline=[(-590,903,182),(-403,929,203),(-219,885,202),(-146,810,181),(-12,777,170),(-107,675,177),(-136,481,184),(-180,426,185),(-285,515,182),(-479,734,178)]
        for t,offset in [(.86,-29),(1,-16),(.945,0),(.63,12)]:
            blade.append([add(((x+offset)*s,-278+(y+278)*t,725+(z-725)*t),'frame') for y,z,x in outline])
        grid('fairing',blade,254,214,start=True,end=(s*9,0,7))
        # exhaust from header to chromed megaphones and inner dark bevel 
        pipe=[]
        for x,y,z,r,ang in [(112,-181,416,33,-41),(134,-136,347,33,-26),(148,75,324.015625,33,0),
                  (173,300,345,32,9),(170,463,389,38,16),(175,491,396,56,15),
                  (209,856,498,76,15),(212,881,505,76,15),(216,948,524,67,15),
                  (216,963,528,58,15),(216,958,527,43,15),(216,927,518,40,15)]:
            a=radians(ang)
            pipe.append(ring([s*x,y,z],s*X*r,(sin(a)*Y-cos(a)*Z)*r,8,'frame'))
        grid('pipe',pipe,117,295,end=True)
        # axles to swing pivot
        swing=[]
        for x,y,z,w,h in [(106,83,483,24,53),(117,254,440,25,38),(105,668,335,24,38),(105,724,330,23,37)]:
            swing.append(ring([s*x,y,z],s*X*w,(-Z-.23*Y)*h,6,'frame',pow=.7))
        grid('swing',swing,64,177,end=True)
        # footrests
        peg=[ring([s*x,240,416],Y*31,Z*15,5,'frame') for x in (125,267)]
        grid('peg',peg,45,41,end=True)
    # fork: broad headlamp to a tapered instrument binnacle
    nose=[]
    for y,z,w,h in [(-819,951,79,43),(-808,952,95,65),(-754,948,143,112),(-685,951,155,148),
                 (-595,951,149,125),(-535,955,112,92),(-465,965,75,46),(-415,963,65,48)]:
        nose.append(ring([0,y,z],X*w,-Z*h,10,'fork',pow=.64))
    grid('nose',nose,245,165,end=True)
    bulb=[nose[0],ring([0,-831,951],X*70,-Z*36,10,'fork',pow=.68)]
    grid('headlight',bulb,92,39,end=(0,-6,0),light=True)
    # curved windscreen
    shield=[]
    for y,z,w,t in [(-687,1081,113,24),(-657,1126,126,13),(-558,1220,115,11),(-545,1230,106,9)]:
        shield.append([add((x*w,y+24*x*x+dy*t,z-15*x*x-dy*t),'fork') for x,dy in [(-1,-.4),(-.62,-1),(0,-1),(.62,-1),(1,-.4),(1,.65),(.55,1),(0,1),(-.55,1),(-1,.65)]])
    grid('shield',shield,191,78,end=(0,-4,10))
    for s in (1,-1):
        forks=[]
        for y,z,r in [(-750,299,26),(-734,341,33),(-624,592,30),(-611,621,38),(-549,776,38),(-466,968,33)]:
            forks.append(ring([s*108,y,z],s*X*r,(Y+Z*.08)*r,6,'fork'))
        grid('fork',forks,90,238,start=True)
        # swept bar
        bars=[]
        for x,y,z,r in [(46,-457,976,23),(189,-450,999,22),(274,-415,976,21),(405,-413,970,24),(418,-413,970,19)]:
            bars.append(ring([s*x,y,z],Y*r,Z*r,6,'fork'))
        grid('bar',bars,53,118,end=True)
        # mirror stalk through back face 
        stalk=[]
        for x,y,z,r in [(250,-423,1003,12),(287,-487,1071,13),(371,-482,1138,12)]:
            stalk.append(ring([x*s,y,z],r*(s*X-Z*.55),Y*r,5,'fork'))
        grid('stem',stalk,36,65)
        mir=[]
        for y,w,h in [(-518,34,14),(-497,70,36),(-462,73,38),(-453,60,27)]:
            mir.append(ring([s*417,y,1157],(s*X+.24*Z+.055*Y)*w,-Z*h,6,'fork',pow=.55))
        grid('mirror',mir,140,49,start=True,end=True)
    # curved tire guard
    fender=[]
    for y,z,w,ang in [(-1029,622,55,40),(-906,703,74,19),(-770,731,79,3),(-652,719,95,-12),(-551,680,86,-25)]:
        a=radians(ang)
        fender.append([add((w*x,y-sin(a)*h,z+cos(a)*h),'fork') for x,h in [(0,0),(.7,-7),(1,-28),(.9,-36),(0,-14),(-.9,-36),(-1,-28),(-.7,-7)]])
    grid('guard',fender,105,164)
    for r in [fender[0],fender[-1]]:
        grid('guardcap',[[r[6],r[7],r[0],r[1],r[2]],[r[6],r[5],r[4],r[3],r[2]]],53,13,False)
    # rear registration bracket and plate 
    tag=[]
    for y,z,w,d in [(823,884,22,14),(919,757,21,12),(927,748,79,12),(1035,597,78,12),(1040,589,70,10)]:
        tag.append([add((w*x,y+.8*d*t,z+.6*d*t),'frame') for x,t in [(-1,1),(1,1),(1,-1),(-1,-1)]])
    grid('tag',tag,153,126,end=True)
