"""Retopology in transverse courses. Coordinates here are in mm, in the rig frame.
Each band has a pair of painting coordinates in addition to its location on the atlas.
"""
from motion import *
from math import pi
TAU=pi*2
stand=pose(bindPose=True)
def wt(a,b,t):
    return {a:1-t,b:t}
def blend(w,name,u):
    return {**{a:(1-u)*b for a,b in w.items()},name:u}
def clean(w):
    pairs=sorted(w.items(),key=lambda p:-p[1])[:4]
    return {n:b/sum(a[1] for a in pairs) for n,b in pairs if b>1.e-7}
class Surface:
    def __init__(self):
        self.vertices=[];self.weights=[];self.cells=[];self.boxes={}
    def point(self,p,w):
        self.vertices.append(np.array(p)/1000)
        self.weights.append(clean(w if isinstance(w,dict) else {w:1}))
        return len(self.vertices)-1
    def face(self,name,idx,uv):
        self.cells.append((name,idx,np.array(uv,dtype=float)))
    def join(self,key,a,b,ta,tb,start=0,count=None,skip=(),nshift=0):
        if a is None:return
        count=count or len(a)
        for i in range(count):
            j=(start+i)%len(a);l=(j+1)%len(a)
            if j in skip:continue
            d=i/count;e=(i+1)/count
            self.face(key,[a[j],a[l],b[l],b[j]],[(d,ta),(e,ta),(e,tb),(d,tb)])
    def patch(self,key,a,center=False):
        self.face(key,a,[(.5+.5*sin(i*TAU/len(a)),.5+.5*cos(i*TAU/len(a))) for i in range(len(a))])
    def count(self):return sum(len(c)-2 for n,c,u in self.cells)
def torso(m):
    # hem, flutes, hips, waist, ribs, arm scyes, gorge and high linen collar
    T=[]
    for i,(z,w,fr,bk,t) in enumerate([
      (516,251,167,203,1),(549,247,162,199,.967),(720,212,145,171,.8),
      (894,178,119,143,.631),(979,158,106,120,.55),(1070,123,90,91,.466),
      (1104,115,88,85,.43),(1156,117,92,88,.38),(1235,134,102,99,.30),
      (1340,138,108,105,.22),(1391,165,111,100,.148),(1451,173,96,86,.09),
      (1494,159,73,74,.047),(1513,74,68,67,.025),
      (1542,65,70,59,.0),(1570,62,66,54,-.028)]):
        a=[]
        for j in range(24):
            r=j*pi/12;u=-sin(r);d=cos(r)
            k=max(0,1-i*.159)
            fold=(.074*cos(9*r+.25)+.042*sin(7*r-.32)+.018*cos(5*r))*k
            x=w*u*(1+fold)
            y=(fr if d>0 else bk)*d*(1+fold*1.38)
            zz=z
            if i<6:
                zz+=k**3*(27*abs(u)**3+10*sin(7*r+.35)+4*cos(4*r))
                y+=k*(5+9*max(d,0)**7)
            if i in (8,9,10,11):y+=max(0,d)*sin(2*r)**2*[4,8,10,7][i-8]
            if i in (9,10,11,12):
                x-=[11,36,33,1][i-9]*u**13
                y*=1+[.06,.49,.78,1.34][i-9]*u**6
                zz-=[0,0,0,20][i-9]*u**4
            if i>=13:
                zz-=max(d,0)**6*[13,20,17][i-13]
                y+=5+(i-13)*3
            if i<5:
                f=.5+.5*max(-1,min(1,d*1.9))
                wgt=wt('skirtB','skirtF',f)
                if d<-.15:wgt=blend(wgt,'cape2',smooth(-d)*.17)
                wgt=blend(wgt,'hips',smooth((z-795)/191))
            elif i<=7:wgt=wt('hips','spine',smooth((z-1008)/158))
            elif i<10:wgt=wt('spine','chest',smooth((z-1180)/144))
            else:wgt={'chest':1}
            if 9<=i<=12:
                kname='R' if x>0 else 'L'
                wgt=blend(wgt,'shoulder'+kname,smooth((abs(x)-72)/101)*[.08,.39,.69,.89][i-9])
            if d<-.6 and 5<=i<=11:
                wgt=blend(wgt,'cape1',.15*smooth((-d-.6)/.35))
            if i>=13: wgt=wt('chest','neck',[.06,.34,.85][i-13])
            a.append(m.point([x,y,zz],wgt))
        if i:
            skip=[5,6,17,18] if i in (10,11,12) else []
            for key,start in [('breast',-6),('tail',6)]:
                m.join(key,T[-1],a,tt,t,start,12,skip)
        T.append(a);tt=t
    return T
def head(m,collar):
    # Chin underside recedes at the jaw. Forehead, orbits, cheekbones, nasal spine
    # and ears specified together on each row. The last columns round the occiput.
    prev=collar
    for i,(w,fr,back) in enumerate([(47,56,32),(43,55,29)]):
        a=[]
        for j in range(24):
            t=j*pi/12;d=cos(t)
            z=[1571,1590][i]-max(d,0)**6*[14,19][i]
            a.append(m.point([-w*sin(t),15+(fr if d>0 else back)*d,z],wt('neck','head',[.11,.54][i])))
        m.join('neck',prev,a,1-i/2,1-(i+1)/2,-12)
        prev=a
    # portrait registration in brush study pixels. X runs from nose to right ear,
    # the other coordinate from nose tip through the skull.
    rows=[
    (754,[0,32,62,93,123,150,169,183,181],[856,860,877,925,985,1050,1100,1160,1205],1280),
    (711,[0,34,69,107,139,161,178,191,190],[823,826,839,878,960,1030,1095,1150,1215],1330),
    (663,[0,34,69,108,143,168,188,200,201],[848,849,867,900,964,1041,1112,1168,1230],1360),
    (614,[0,35,70,108,145,172,193,213,224],[832,839,849,883,950,1038,1116,1163,1225],1395),
    (558,[0,29,57,99,146,171,202,229,265],[826,830,842,883,946,1040,1113,1160,1260],1443),
    (535,[0,21,53,88,139,177,210,244,280],[769,786,830,881,944,1035,1114,1174,1287],1462),
    (493,[0,28,61,89,139,181,217,251,291],[739,751,843,879,931,1015,1123,1183,1295],1485),
    (452,[0,28,58,104,150,192,218,249,296],[767,794,876,891,922,990,1110,1203,1304],1497),
    (400,[0,29,65,108,154,192,215,244,283],[809,850,901,908,937,995,1093,1202,1296],1506),
    (364,[0,28,64,109,151,196,217,241,262],[834,861,896,907,931,986,1080,1165,1260],1504),
    (313,[0,36,81,121,163,200,226,259,284],[839,850,844,850,876,953,1046,1146,1250],1494),
    (263,[0,40,83,122,164,199,227,250,271],[875,879,875,884,908,966,1048,1150,1253],1485),
    (196,[0,40,82,121,157,191,223,240,250],[914,920,924,933,946,980,1060,1157,1250],1459),
    (145,[0,40,80,115,144,172,199,221,233],[958,957,963,979,996,1030,1080,1175,1250],1420),
    (90,[0,34,66,98,121,146,170,182,193],[990,985,1001,1011,1030,1050,1094,1174,1235],1361),
    (45,[0,24,45,68,89,102,116,124,124],[1040,1040,1044,1055,1076,1090,1115,1160,1200],1286),
    ]
    for i,(h,xs,ys,bk) in enumerate(rows):
        a=[]
        for j in range(24):
            l=j if j<=12 else j-24;k=abs(l)
            if k<=8:x=xs[k];y=ys[k]
            else:
                r=(k-8)*pi/8
                x=xs[8]*cos(r)*(1-.09*sin(r))
                y=ys[8]+(bk-ys[8])*sin(r)
            z=h
            if i<=3:
                z-=[138,112,66,32][i]*smooth((k-2)/6)
            if 3<=i<=8 and k==8:z+=[-20,-9,0,0,0,13][i-3]
            if i>=11:z+=smooth((k-3)/7)*[13,23,34,31,20,12][i-11]
            if i>=13:z-= [5,11,13][i-13]
            if i in (8,9,10,11) and k in (6,7,8):x+=[-2,1,4,4][i-8]
            if i in (1,2,3,4) and k in (4,5,6):x-=6
            if i==16:z+=5*sin(l*.48)
            x=x*.282*(-1 if l>0 else 1)
            if i>=10:x+=(2.8*sin(i*1.45+k*.6)+3*sin(i))*min(1,(i-9)*.42)
            y=(1190-y)*.30+8
            z=1804-z*.30
            a.append(m.point([x,y,z],'head'))
        t=(h-12)/755
        m.join('visage',prev,a,1.044 if i==0 else last,t,-12)
        last=t;prev=a
    c=m.point([0,15,1802.65],'head')
    for j in range(24):
        def uv(j):return (.5+.5*sin(j*pi/12),.5+.5*cos(j*pi/12))
        m.face('crown',[prev[j],prev[(j+1)%24],c],[uv(j),uv(j+1),(.5,.5)])
def legs(m,T):
    # single folded-in lining with a forked crotch at the mouth of the coat
    inner=[]
    for j in range(24):
        x,y,z=m.vertices[T[j]]*1000
        inner.append(m.point([x*.87,y*.77,z+43],m.weights[T[j]]))
    m.join('lining',T,inner,0,.47)
    c=m.point([0,5,617],wt('skirtF','skirtB',.5))
    for k,s in sides.items():
        # 12 hem edges plus two shared crotch edges. Reduce to 10.
        rim=[inner[-j*s%24] for j in range(13)]+[c]
        def ring(z,x,y,w,fr,bk,idx):
            a=[]
            for j in range(10):
                r=(j-1)*pi/5;u=sin(r);d=cos(r)
                xx=x+w*u;yy=y+d*(fr if d>0 else bk)
                zz=z
                if idx<=4: zz+=(-12 if idx==1 else 5)*u
                if 5<=idx<=8:zz+=[15,-11,-10,9][idx-5]*u+8*d
                if idx>8:
                    xx=x+w*np.sign(u)*abs(u)**.72*(1+.15*d)
                    yy=y+np.sign(d)*abs(d)**.73*(fr if d>0 else bk)
                    if idx<12:zz-=max(0,d)**1.6*[0,25,14][idx-9]
                wgt=wt('leg'+k,'shin'+k,smooth((600-z)/155))
                if idx<=1:
                    wgt=blend(wt('skirtF','skirtB',.45),'leg'+k,[.25,.89][idx])
                    if idx==1:wgt=blend(wgt,'shin'+k,.47)
                if idx>=8:wgt=wt('shin'+k,'foot'+k,smooth((156-z)/69))
                if yy>105:wgt=wt('foot'+k,'toe'+k,smooth((yy-105)/65))
                a.append(m.point([s*xx,yy,zz],wgt))
            return a
        prev=None
        for i,(z,x,y,w,fr,bk,t) in enumerate([
        (601,86,10,50,60,58,0),(513,86,14,49,56,51,.14),
        (379,91,2,56,51,66,.34),(280,91,-3,45,46,53,.49),(199,87,-5,41,43,45,.62),
        (173,86,-3,48,54,48,.66),(149,87,0,42,46,48,.69),(112,87,0,47,66,54,.75),
        (102,87,0,38,53,49,.77),(82,87,26,43,105,85,.82),(57,87,58,49,144,124,.88),
        (22,87,60,52,150,127,.945),(0,87,60,49,147,124,1)]):
            a=ring(z,x,y,w,fr,bk,i+(i>=2))
            if not i:
                # bridge ring keeping the centre seam of the lining
                js=[0,2,3,5,6,7,9,10,12,13,14]
                for b,(l,r) in enumerate(zip(js,js[1:])):
                    u=[(i/14,.06 if i in (l,r) else 0) for i in range(l,r+1)]
                    q=rim[l:r+1] if r<14 else rim[l:]+[rim[0]]
                    m.face('fork'+k,q+[a[(b+1)%10],a[b]],u+[(r/14,1),(l/14,1)])
            else:m.join('boot'+k,prev,a,last,t,6)
            last=t;prev=a
        m.patch('sole'+k,prev)
def sleeves(m,T,k,s):
    j=-6*s
    hole=[T[9][(j+s*l)%24] for l in [-1,0,1]]+[T[i][(j+s)%24] for i in [10,11]]+[T[12][(j+s*l)%24] for l in [1,0,-1]]+[T[i][(j-s)%24] for i in [11,10]]
    U='arm'+k;F='fore'+k;H='hand'+k
    A,E=bones[U][1:];W=bones[F][2]
    out=v(.642788*s,0,.766044)
    last=0;prev=hole
    for i,(d,w,b,t) in enumerate([(38,62,68,.045),(82,60,64,.12),(148,46,53,.233),
      (205,53,53,.33),(269,44,48,.427),(298,49,50,.504),(317,42,43,.54),
      (339,48,49,.58),(375,46,49,.65),(450,43,46,.759),
      (532,38,42,.897),(546,40,43,.916),(550,32,35,.938),(577,32,33,1)]):
        a=[]
        for j in range(10):
            r=(j-1)*pi/5;u=-cos(r);l=sin(r)
            dd=d+((13*l+6*u)*[1,1,-.4,-.61][i-4] if 4<=i<=7 else 0)
            p=A+(E-A)*dd/315 if dd<315 else E+(W-E)*(dd-315)/267
            p=p*1000+(w*u*out+l*b*Y)*(1+.044*sin(r*3+i*1.9))
            if i<2:
                p+=v(-s*13,0,6)*(1-.55*i)
                far=A*1000+(E-A)*148/.315+u*out*49+l*54*Y
                p=mix(p,mix(m.vertices[hole[j]]*1000,far,(i+1)/3),smooth((.48-u)/.9))
                p+=v(4*s,5*l,0)
            if i<2:
                # fit the bottom arc to the inset of the underarm seam
                dest=[
                [(144,-27,1336),(143,5,1328),(143,36,1342),(166,56,1412),(188,57,1458),(201,37,1465),(208,2,1467),(204,-36,1461),(186,-57,1442),(162,-52,1394)],
                [(151,-17,1323),(151,16,1319),(151,48,1332),(168,71,1370),(204,75,1422),(229,48,1438),(236,8,1438),(225,-33,1423),(203,-53,1390),(171,-45,1350)]][i][j]
                wgt=wt('shoulder'+k,U,smooth((d+14-12*u)/123))
                mat=sum(stand.rot(n)*b for n,b in wgt.items())
                off=sum(xform(stand,n)[1]*b for n,b in wgt.items())
                p=np.linalg.solve(mat,v(dest[0]*s,*dest[1:])-off*1000)
            if i<3:wgt=wt('shoulder'+k,U,smooth((d+14-12*u)/123))
            elif i<10:wgt=wt(U,F,sat((dd-201)/234))
            else:wgt=wt(F,H,sat((dd-509)/84))
            a.append(m.point(p,wgt))
        m.join('arm'+k,prev,a,last,t,1)
        last=t;prev=a
    glove(m,prev,k,s)
def palm(m,k,s,x,y,z):
    p=stand.box[0]+v(x*s,y,z)*.001
    return m.point(1000*undo(stand,'hand'+k,p),'hand'+k)
def glove(m,prev,k,s):
    # cross section rolling around the near corner of the package
    rings=[]
    last=0
    for i,(x,y,z,w,b,a,t) in enumerate([
        (145,-10,-31,24,28,10,.075),(143,13,-30,23,40,9,.26),
        (139,42,-33,24,44,14,.45),(132,66,-34,19,43,37,.578),
        (113,89,-38,16,41,66,.68),(84,93,-44,17,38,87,.815),
        (53,90,-48,14,33,94,.96),(42,86,-48,9,25,99,1)]):
        ring=[]
        for j in range(10):
            r=(j-1)*pi/5;u=-cos(r);l=sin(r)
            rad=radians(a)
            d=w*np.sign(u)*abs(u)**.57
            dx=d*cos(rad);dy=d*sin(rad)
            dz=b*np.sign(l)*abs(l)**.82
            if i>=4:dx+=max(0,-l)*[6,7,12,15][i-4]
            if i>=6:dx+=5*abs(l)**2
            ring.append(palm(m,k,s,x+dx,y+dy,z+dz))
        m.join('glove'+k,prev,ring,last,t,1,skip=[2,3] if i in (2,3) else [])
        last=t;prev=ring;rings.append(ring)
    m.patch('tips'+k,prev)
    prev=[rings[1][j] for j in [2,3,4]]+[rings[2][4]]+[rings[3][j] for j in [4,3,2]]+[rings[2][2]]
    last=0
    for i,(x,y,z,a,w,h,t) in enumerate([(133,48,24,11,14,19,.33),(123,75,31,40,13,15,.62),(96,90,23,75,12,14,.87),(83,87,16,89,8,10,1)]):
        ring=[]
        for j in range(8):
            r=(j-1)*pi/4
            uu=sin(r)*w;vv=-cos(r)*h
            ang=radians(a)
            ring.append(palm(m,k,s,x+uu*cos(ang)-vv*sin(ang)*[.82,.32,-.12,-.27][i],y+uu*sin(ang)+vv*cos(ang)*[.82,.32,-.12,-.27][i],z-vv*[.56,.95,.98,.95][i]))
        m.join('thumb'+k,prev,ring,last,t)
        prev=ring;last=t
    m.patch('nail'+k,prev)
def towel(m):
    # rucked over the top of the left forearm, free ends cut obliquely
    prev=None
    e=stand.pos('foreL')*1000
    down=unit(stand.pos('handL')-stand.pos('foreL'))
    high=unit(Z-down*down[2]);side=unit(np.cross(high,down))
    for i,(x,h,t) in enumerate([(-55,4,0),(-43,40,.11),(-8,57,.194),(35,50,.278),(56,18,.37),(62,-24,.459),(72,-68,.6),(83,-94,.86),(85,-114,1)]):
        ring=[]
        for j in range(8):
            w=j/7-.5
            hung=smooth((i-3)/3)
            dev=sin(j*2.04+i*.13)
            p=e+down*(117+w*124)+side*(x+dev*mix(2,15,hung))+high*(h+dev*4)
            if i>4:
                p=mix(p,v(-254+64*w+dev*21,136+159*w+10*sin(4*w),[0,0,0,0,0,1016,936,795,736][i]+(103*w+15*sin(5*j))*smooth((i-5)/3)),smooth((i-4)/3))
            ring.append(m.point(1000*undo(stand,'foreL',p*.001),'foreL'))
        if i:m.join('linen',prev,ring,last,t,0,7)
        prev=ring;last=t
def parcel():
    m=Surface();prev=None
    for i,(z,x,y,t) in enumerate([(-72,101,65,0),(-63,110,74,.064),(62,110,74,.928),(72,101,65,1)]):
        a=[]
        for u,d in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            for j in range(2):
                dx,dy=[(x,y-12),(x-12,y)][(j+int(u*d<0))%2]
                p=stand.box[0]+v(u*dx,d*dy,z)*.001
                a.append(m.point(1000*undo(stand,'handL',p),'handL'))
        if i:
            for j,n in enumerate(('paper','side1','rear','side2')):
                for b in (0,1):
                    l=(2*j+b+1)%8;r=(l+1)%8
                    u0=[0,.944,1][b];u1=[0,.944,1][b+1]
                    m.face(n,[prev[l],prev[r],a[r],a[l]],[(u0,1-last),(u1,1-last),(u1,1-t),(u0,1-t)])
        if i in (0,3):
            m.face(['under','lid'][i//3],a,[(1,1-6/y),(1-6/x,1),(6/x,1),(0,1-6/y),(0,6/y),(6/x,0),(1-6/x,0),(1,6/y)])
        last=t;prev=a
    return m
def model():
    m=Surface()
    T=torso(m);head(m,T[-1]);legs(m,T[0])
    for k,s in sides.items():sleeves(m,T,k,s)
    towel(m);duster(m)
    return m,parcel()
def duster(m):
    last=0;prev=None
    for i,(x,y,t) in enumerate([(34,77,0),(22,79,.26),(16,85,.5),(26,94,.77),(58,113,1)]):
        a=[]
        for j in range(4):
            z=-12-j*28+(6 if j==0 else 0)
            dx=(j-2)**2*1.6+(i==4)*6*sin(j*4)-(i==0)*2
            dy=3*sin(i+j*4)
            a.append(palm(m,'R',1,x+dx,y+dy,z))
        if i:m.join('rag',prev,a,last,t,0,3)
        prev=a;last=t
