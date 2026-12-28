# Dimensions in mm. Each contour follows an anatomical, cloth or liquid landmark.
from math import *
import numpy as np
V=[]; W=[]; F=[]; UV=[]; CH=[]; M=[]
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
def blend(d1,d2,t):
    if type(d1)==str:d1={d1:1}
    if type(d2)==str:d2={d2:1}
    return {k:v for k in d1.keys()|d2.keys() if (v:=d1.get(k,0)*(1-t)+d2.get(k,0)*t)>1e-5}
def bonechain(x,*points):
    for (s,b),(e,c) in zip(points,points[1:]):
        if x<=e:return blend(b,c,max(0,(x-s)/(e-s)))
    return {points[-1][1]:1}
def v(p,w):
    V.append(np.array(p,dtype=float))
    if isinstance(w,str):w={w:1}
    assert len(w)<=4
    W.append(w)
    return len(V)-1
def face(k,ids,uv,m=0):
    assert len(ids)==3
    F.append(list(ids));UV.append(list(uv));CH.append(k);M.append(m)
def dist(a,b):return np.linalg.norm(V[a]-V[b])
def quad(k,ids,uv,flip=None):
    if flip is None:flip=dist(ids[0],ids[2])>dist(ids[1],ids[3])
    for a,b,c in ([(0,1,3),(1,2,3)] if flip else [(0,1,2),(0,2,3)]):
        face(k,[ids[i] for i in (a,b,c)],[uv[i] for i in (a,b,c)])
# Cut along a longitudinal seam, parameterize between successive loops by arc length
def ring(ids,t,seam=0,relax=.5,step=None):
    ids=list(ids)
    r=ids[seam:]+ids[:seam]
    r.append(r[0])
    d=np.cumsum([0.]+[dist(i,j) for i,j in zip(r,r[1:])])
    u=d/d[-1]*relax+(1-relax)*np.linspace(0,1,len(r)) if step is None else step
    return r,[(x,t) for x in u]
def sew(k,a,b,skip=()):
    ia,ua=a;ib,ub=b
    i=j=0
    if len(ia)==len(ib):
        for l in range(len(ia)-1):
            if l in skip:continue
            quad(k,[ia[l],ia[l+1],ib[l+1],ib[l]],[ua[l],ua[l+1],ub[l+1],ub[l]])
    else:
        while i<len(ia)-1 or j<len(ib)-1:
            if j==len(ib)-1 or (i<len(ia)-1 and ua[i+1][0]+ua[i][0]<ub[j+1][0]+ub[j][0]):
                face(k,[ia[i],ia[i+1],ib[j]],[ua[i],ua[i+1],ub[j]]);i+=1
            else:
                face(k,[ia[i],ib[j+1],ib[j]],[ua[i],ub[j+1],ub[j]]);j+=1
def cap(k,a,center,m=0,uv=None):
    if uv is None:uv=[(.5+.49*cos(2*pi*i/len(a)),.5+.49*sin(2*pi*i/len(a))) for i in range(len(a))]
    for i in range(len(a)):
        face(k,[a[i-1],a[i],center],[uv[i-1],uv[i],(.5,.5)],m)
def chart(k,loops,ts,seam=0,skip={},relax=.5):
    rows=[ring(r,t,(seam if isinstance(seam,int) else seam[i]),relax) for i,(r,t) in enumerate(zip(loops,ts))]
    for i in range(len(rows)-1):sew(k,rows[i],rows[i+1],skip.get(i,()))
    return rows
def half(a):return a+ [(-p[0],*p[1:]) for p in a[-2:0:-1]]
def mirror(a):return a+a[-2:0:-1]
def getweights(x,y,z):
    if z>=1410:return {'head':1}
    w=bonechain(z,(760,'hips'),(855,'hips'),(931,'spine'),(1065,'chest'),(1237,'chest'),(1316,'neck'),(1410,'head'))
    if z>1310 and y<-80:
        w=blend(w,'head',smooth(-80,-139,y))
        w=blend(w,'jaw',smooth(-100,-139,y)*smooth(1395,1375,z)*.41)
    return w
def hp(x,y,z):
    return v((x,y,z),getweights(x,y,z))
# one continuous ring round the chin, temples and nape.
# texture controls in the painted head study
H={};head=[];heights=[]
def hrow(z,front,hair,py,sz=0,top=0):
    ids=[]
    n=len(front)-1
    data=front+hair
    for i,p in enumerate(half(data)):
        x,y=p[:2];j=min(i,len(data)*2-2-i)
        s=1 if i<len(data) else -1
        dz=(p[3] if len(p)>3 else 0)
        if top:dz+=top(x,y)
        if j<=n:
            xf=p[2]*s
            mix=1 if j<n else .91
            if j==n-1:mix=.99
            if j==n and z<1350:mix=.72
            if j==n and z>=1350:mix=.71
        else:xf=s*175;mix=p[2]
        idx=hp(x,y,z+dz)
        # fitting the side image at the fringe and at the large rear curl
        sx=947+y*1.60
        by=py
        if z>=1550:sx=937+y*1.65
        if py>694:by=694+(py-694)*.83
        if z>1600:mix=cos(pi*j/(len(data)-1))
        H[idx]=(xf,py-dz*1.1,sx,py+sz-dz*1.2,x*1.62,by-dz*1.18,mix)
        ids.append(idx)
    head.append(ids);heights.append(z)
# front profile, brow planes and eyelid rims
hrow(1301,[(0,-85,0),(27,-77,42),(51,-69,94),(69,-79,131)],
 [(89,-64,.35),(108,-33,0),(100,3,0),(86,44,0),(65,69,-.58),(36,73,-.94),(0,89,-1)],815)
hrow(1329,[(0,-74,0),(30,-68,49),(44,-54,90),(68,-68,119)],
 [(94,-61,.44),(110,-28,0),(101,11,0),(115,49,0),(77,79,-.55),(44,97,-.94),(0,92,-1)],763)
hrow(1339,[(0,-109,0),(21,-106,28),(39,-82,53),(51,-52,84),(71,-65,119)],
 [(97,-47,.32),(113,-17,0),(106,18,0),(123,50,0),(94,91,-.48),(50,95,-.95),(0,81,-1)],733,0,lambda x,y: -1*max(0,1-abs(x)/38))
hrow(1347,[(0,-142,0),(16,-140,24),(34,-119,52),(51,-82,83),(57,-50,104),(81,-61,132)],
 [(104,-45,.4),(115,-14,0),(113,27,0),(126,62,0),(88,96,-.48),(46,89,-.95),(0,99,-1)],713,1,lambda x,y:-5*max(0,1-abs(x)/32))
hrow(1363,[(0,-153,0),(17,-150,24),(41,-128,60),(55,-94,92),(55,-60,110),(73,-65,131)],
 [(93,-47,.39),(105,-4,0),(122,27,0),(117,71,0),(76,90,-.6),(42,84,-.96),(0,103,-1)],681,4)
hrow(1379,[(0,-149,0),(19,-145,31),(44,-131,70),(55,-96,92),(57,-66,107),(72,-68,129)],
 [(92,-58,.42),(103,-12,0),(116,32,0),(106,67,0),(73,83,-.62),(35,87,-.98),(0,104,-1)],648,5)
hrow(1387,[(0,-146,0),(22,-142,38),(48,-131,77),(56,-98,94),(62,-72,109),(78,-75,139)],
 [(101,-58,.39),(114,-15,0),(114,27,0),(98,63,0),(76,80,-.6),(30,96,-.97),(0,104,-1)],629,5)
hrow(1398,[(0,-162,0),(18,-151,30),(49,-131,79),(60,-99,97),(63,-83,114),(86,-85,139)],
 [(109,-54,.38),(124,-21,0),(109,17,0),(104,64,0),(78,91,-.54),(30,106,-.96),(0,102,-1)],605,7)
hrow(1413,[(0,-165,0),(14,-158,24),(43,-141,70),(62,-121,97),(70,-90,119),(89,-99,144)],
 [(116,-74,.48),(132,-32,0),(119,13,0),(113,65,0),(85,101,-.61),(35,114,-.97),(0,99,-1)],575,7)
hrow(1423,[(0,-184,0),(11,-180,16),(19,-163,30),(44,-145,73),(66,-126,105),(73,-91,124),(91,-104,145)],
 [(117,-81,.44),(135,-39,0),(126,11,0),(110,68,0),(81,103,-.55),(39,109,-.98),(0,91,-1)],555,6)
hrow(1442,[(0,-178,0),(13,-152,23),(35,-144,60),(63,-137,107),(78,-114,126),(82,-100,134),(95,-109,151)],
 [(115,-87,.42),(131,-47,0),(119,0,0),(107,49,0),(83,92,-.56),(45,97,-.98),(0,88,-1)],523,7)
hrow(1465,[(0,-166,0),(12,-141,20),(34,-127,60),(62,-126,106),(73,-114,122),(82,-115,136),(94,-111,149)],
 [(110,-77,.32),(110,-36,0),(105,3,0),(108,53,0),(76,85,-.5),(38,84,-.97),(0,92,-1)],482,6)
hrow(1483,[(0,-158,0),(13,-153,24),(36,-149,60),(62,-137,105,-7),(74,-119,121),(81,-121,135),(97,-120,153)],
 [(105,-83,.4),(105,-39,0),(110,10,0),(111,45,0),(76,80,-.56),(35,81,-.97),(0,100,-1)],445,2)
hrow(1504,[(0,-154,0),(17,-156,30),(39,-149,67),(60,-132,103),(71,-120,120),(84,-130,143)],
 [(103,-92,.52),(111,-51,0),(106,2,0),(110,50,0),(78,86,-.5),(41,95,-.97),(0,104,-1)],406,4)
hrow(1528,[(0,-158,0),(19,-153,33),(43,-141,71),(61,-136,104),(75,-144,129),(93,-126,157)],
 [(110,-87,.4),(115,-39,0),(111,3,0),(107,43,0),(72,91,-.59),(37,107,-.97),(0,99,-1)],362,2)
hrow(1551,[(0,-187,0),(22,-172,38),(42,-146,76),(65,-146,113),(86,-126,144)],
 [(102,-87,.35),(113,-41,0),(108,6,0),(93,52,0),(65,92,-.59),(30,101,-.97),(0,90,-1)],319)
hrow(1574,[(0,-173,0),(28,-165,47),(55,-143,95),(75,-109,128)],
 [(90,-79,.43),(96,-33,0),(92,10,0),(76,47,-.18),(47,78,-.87),(0,75,-1)],278)
hrow(1598,[(0,-129,0),(30,-122,48),(53,-97,87)],
 [(65,-62,.51),(71,-20,0),(62,20,-.2),(39,48,-.84),(0,54,-1)],239)
# eye socket topology. Replace a pair of rectangular patches with recessed round lights
eyes=[]
for s in [-1,1]:
    outer=[head[i][j*s] for i,j in [(10,1),(10,2),(10,3),(11,3),(12,3),(12,2),(12,1),(11,1)]]
    inner=[]
    for l,o in enumerate(outer):
        a=(l-3)*pi/4
        dx,dz=cos(a),sin(a)
        p=(s*(34+7.95*dx),-135+2.9*dx-1.8*dz,1465+8.65*dz)
        h=hp(*p)
        H[h]=(s*(60+13.4*dx),482-15.6*dz,0,0,0,0,1)
        inner.append(h)
    c=head[11][s*2]
    V[c][1]=-139
    eyes.append((s,outer,inner,c))
# localized swept quiff, chiseled sickle silhouette, cheek and nape asymmetry
for i in range(4,18):
    for j,q in enumerate(head[i]):
        x,y,z=V[q]
        side=min(j,len(head[i])-j)
        t=smooth(1516,1560,z)*smooth(1604,1570,z)*smooth(-105,-172,y)
        V[q][0]+=t*12
        V[q][1]-=t*10
        if side>=6:
            V[q][0]+=sin((z-1440)/21+y/45)*5
            V[q][2]+=sin(x/65)*6
        if i==14 and j==0:
            V[q]+=np.array((6,-26,-5))
            H[q]=(5,365,674,381,0,0,1)
        if i==14 and j==1:V[q]+=(2,-13,1)
# stem and rolled melted rim
for z,r,cx,cy,py in [(1629,49,-7,-27,195),(1677,39,-10,-30,132),(1715,37,-8,-29,93),(1723,32,-7,-29,82)]:
    ids=[]
    for l in range(12):
        a=l*pi/6;rd=r*(1+.055*sin(a*3+.6))
        x,y=sin(a)*rd, -cos(a)*rd
        dz=(.27*x+4*sin(2*a-.4))*smooth(1630,1715,z)
        q=hp(cx+x,cy+y,z+dz)
        H[q]=(x*1.44-3,py-dz*1.3,879+y*1.4,py-dz*1.15,x*1.44-5,py-dz*1.35,cos(a))
        ids.append(q)
    head.append(ids);heights.append(z)
# Head UV rows give extra space to undersides and lip return
ts=np.array([0,21,43,61,80,96,107,121,135,150,169,190,208,226,246,266,286,307,333,361,383,393])
skip={}
for i in [10,11]:skip[i]=[10,11,14,15] # seam=13, indices +/-1..3
hr=chart('mask',head,1-ts/ts[-1],[len(r)//2 for r in head],skip,.57)
for s,outer,inner,c in eyes:
    loc={ix:uv for ids,uvs in hr[10:13] for ix,uv in zip(ids,uvs)}
    # centered in the hole in parameter space
    cu,cv=loc[c]
    for i in range(8):
        a=(i-3)*pi/4
        loc[inner[i]]=(cu+s*.011*cos(a),cv-.020*sin(a))
    for i in range(8):
        ids=[outer[i-1],outer[i],inner[i],inner[i-1]]
        quad('mask',ids,[loc[i] for i in ids])
    cap('light'+str(s),inner,c,1,[(.5+.49*cos((i-3)*pi/4),.5+.49*sin((i-3)*pi/4)) for i in range(8)])
# candle dish and bent wick root grow from same surface
dish=[head[-1]]
for rad,z in [(25,1715),(6.6,1707)]:
    dish.append([hp(-7+sin(a)*rad,-29-cos(a)*rad,z+sin(a)*rad*.20) for a in [i*2*pi/(12 if rad>10 else 5) for i in range(12 if rad>10 else 5)]])
chart('dish',dish,[0,.35,1])
wick=[dish[-1]]
for x,z,a,r in [(-6,1739,.16,7),(1,1758,.62,6.6),(15,1770,1.35,7.6),(28,1767,1.98,6.2)]:
    wick.append([hp(x+r*sin(q)*cos(a),-29-r*cos(q),z-r*sin(q)*sin(a)) for q in [j*2*pi/5 for j in range(5)]])
chart('wick',wick,[0,.38,.63,.87,1])
cap('ember',wick[-1],hp(33,-29,1764))
print('head',len(V))
# Core. Sleeve holes in the coat are also the root loops for the arms.
core=[head[0]]
B={}
# z, paint scan line, half-width, front, back, high relief of wax
bodytable=[
 (1301,257,102,85,89,0),
 (1275,271,156,109,95,7),
 (1225,300,155,119,111,12),
 (1140,349,132,112,102,13),
 (1108,366,123,106,95,13),
 (1085,379,116,102,90,8),
 (1017,415,104,91,85,14),
 (989,430,103,88,82,14),
 (973,438,108,89,86,0),
 (926,462,120,94,96,0),
 (902,476,130,100,104,0),
 (891,481,116,90,91,0),
 (819,524,126,94,100,0),
 (770,551,119,87,91,0)]
for q in head[0]:
    x,y,z=V[q]
    B[q]=[x*.49,256,-x*.47,255, -y/82]
for i,(z,py,r,df,db,drop) in enumerate(bodytable[1:],1):
    row=[]
    # lines between lapel, drips, and side darts
    for j in range(24):
        b=6<j<18
        l=(j if j<=6 else 12-j if j<18 else j-24)
        a=abs(l);s=copysign(1,l)
        xx=[0,.206,.419,.626,.807,.947,1][a]
        yy=[1,.987,.927,.808,.621,.36,0][a]
        x=s*r*xx;y=yy*(db if b else -df)
        xxref=x*.522
        dz=0
        if i in (1,2,3,4,5,6,7):
            if i==1:
                dz=14-8*xx*xx
                if a==6:dz-=9
            if i==3:dz=38*xx*xx
            if b:
                if l==0:
                    y+=drop*1.9
                    if i==6:dz=7
                    if i==7:dz=5;y-=10
                elif (l==3 and i<4) or (l==-3 and i<5):
                    y+=drop*1.25
                    x*=1.06
            else:
                if l==-1:
                    y-=drop*1.73
                    x=-29 if i<5 else -26
                    xxref=-15
                    if i==7:y-=4
                if l==3 and i<4 or l==-3 and i<5:
                    y-=drop*1.52;x*=1.05
                    xxref=57 if l==3 else -44
                if l==4 and i<4:xxref=65
                if l==-4 and i<4:xxref=-58
            if i==2 and a in (4,5,6):
                x=s*(137 if a==5 else 147 if a==6 else 113)
                y=0 if a==6 else (1 if b else -1)*(85 if a==4 else 56)
            if i==3 and a>=4:
                x=[102,111,118][a-4]*s
                y=(1 if b else -1)*[69,43,0][a-4]
        if i in (4,5) and a>3:x*=.933
        if i in (9,10,11):
            dz=([9,-19,-8,8,14,4,-3] if not b else [9,9,8,6,5,3,-3])[a]
            if i==9:dz*=.48
        if i>=12:
            y*=1-.19*(a==0)-.06*(a==1)
            if i==13:
                x=s*[0,29,65,93,112,121,124][a]
                y=(1 if b else -1)*[44,66,71,65,46,27,0][a]
                dz=26*xx
        idx=hp(x,y,z+dz)
        if i in (1,2,3) and a>=4:
            W[idx]=blend('chest','arm'+('R' if l>0 else 'L'),[[.271,.271,.271],[.355,.47,.50],[.25,.32,.54]][i-1][a-4])
        if i>=11 and a:
            W[idx]=blend('hips','leg'+('R' if l>0 else 'L'),[.06,.35,.64][i-11]*min(a*.54,1))
        B[idx]=[xxref,py-dz*.47,(-x*.517),py-dz*.52,yy*(-1 if b else 1)]
        row.append(idx)
    core.append(row)
cs={1:[4,5,6,7,16,17,18,19],2:[4,5,6,7,16,17,18,19]}
chart('coat',core,[0,.073,.16,.309,.375,.425,.541,.599,.637,.729,.79,.83,.92,1],[len(r)//2 for r in core],cs,.42)
print('torso',len(V))
# Legs: crotch bridge from front to back, full continuous left and right trouser legs.
crotch=[core[-1][0]]+[hp(0,y,z) for y,z in [(-18,755),(19,755)]]+[core[-1][12]]
# crown to floor of the boot
legtable=[
 (711,585, 72,0,61,70),
 (563,637, 74,-8,49,53),
 (503,659, 74,-13,51,53),
 (465,676, 74,-15,60,64),
 (430,696, 75,-10,54,51),
 (410,707, 74,-5,45,51),
 (348,752, 74,3,50,54),
 (272,803, 74,4,42,42),
 (222,838, 74,2,53,51),
 (201,851, 74,1,44,45),
 (172,873, 74,0,47,48),
 (165,879, 74,0,40,43),
 (114,910, 74,-2,39,52),
 (83,928, 76,-20,50,80),
 (65,940, 79,-54,61,121),
 (39,958, 80,-56,65,126),
 (18,967, 80,-56,65,127),
 (0,978, 80,-56,62,123)]
L={}
for side,suf in [(-1,'L'),(1,'R')]:
    # seam at inseam. angles from inner through front to outer and back
    thigh=crotch[-2::-1]+[core[-1][side*i] for i in range(1,13)]+[crotch[-2]]
    thigh=thigh[:-1]
    for q in thigh:
        x,y,z=V[q]
        L[q]=[(x*side-68)*.49,551-(z-770)*.45, y*.5, -y/70]
    leg=[thigh]
    for i,(z,py,cx,cy,rx,ry) in enumerate(legtable):
        row=[]
        n=10 if i<14 else 12
        for j in range(n):
            a=j*2*pi/n-pi/2
            u,w=sin(a),-cos(a)
            dz=0
            r=1
            if i in (1,2,3,4,5,7,8,9,10):
                ph={1:.4,2:.7,3:2,4:3.2,5:4.1,7:5.2,8:6.5,9:7.5,10:8.4}[i]+side*.5
                dz=(10 if i<9 else 3)*sin(a*2+ph)
                r+=.078*sin(3*a+ph)+.036*cos(a*4+.7)
            if i in [3,4]:dz+=6*w
            if i==6:r+=.053*cos(a*3)
            if i==11:dz=-4
            if i>=13:
                u=copysign(abs(u)**.78,u);w=copysign(abs(w)**.76,w)
                dz=max(0,-w)*[0,-3,4,0,0][i-13]
                if i==13:dz+=u*4
                if i==14:dz+=8*w
                if i==16:dz+=max(0,1-abs(w)*2)*5
            x=cx+rx*u*r - (w*10 if i>=13 else 0)
            y=cy+ry*w*r
            if i>=14:
                x+=4*u*(-w)
                y+=6*sin(a*3)
            if i in (0,1) and j==0:x=max(7,x)
            q=v((x*side,y,z+dz),bonechain(z+dz,(49,'foot'+suf),(84,'foot'+suf),(134,'shin'+suf),(389,'shin'+suf),(445,'shin'+suf),(465,'leg'+suf),(770,'leg'+suf)))
            if 390<z<506:W[q]=blend('shin'+suf,'leg'+suf,smooth(397,505,z+dz))
            L[q]=[u*([27,23,21,25,23,20,22,18,22,19,19,16,16,20,28,31,31,29][i]),py-dz*.48, y*.49,-w]
            row.append(q)
        leg.append(row)
    chart('leg'+suf,leg[:12],[0,.102,.317,.407,.491,.561,.609,.708,.816,.902,.948,1])
    chart('boot'+suf,leg[11:],[0,.07,.245,.424,.693,.82,.91,1])
    cap('sole'+suf,leg[-1],v((80*side,-56,0),'foot'+suf),uv=[(.5-(V[q][1]+56)/260,.5+(V[q][0]*side-80)/158) for q in leg[-1]])
print('legs',len(V))
A={};D={}
for side,suf in [(-1,'L'),(1,'R')]:
    def armpt(t,u,y):
        return (side*(142.416+.5821*t+.8131*u),y-min(max(0,(t-272)*.112),28)-max(0,t-518)*.078,1233-.8131*t+.5821*u)
    def av(t,u,y):
        return v(armpt(t,u,y),bonechain(t,(150,'arm'+suf),(212,'arm'+suf),(327,'fore'+suf),(469,'fore'+suf),(559,'hand'+suf)))
    # inner, forward, outside, aft
    root=[core[i][side*j] for i,j in [(3,6),(3,5),(3,4),(2,4),(1,4),(1,5),(1,6),(1,7),(1,8),(2,8),(3,8),(3,7)]]
    for i,q in enumerate(root):
        x,y,z=V[q]
        A[q]=[abs(x)*.522,256+(1301-z)*.54,-y/75]
    arm=[root]
    for i,(t,r,d,uc,xc,yc,rc) in enumerate([
        (107,49,54,23,98,326,19),(187,45,47,11,112,355,16),
        (236,49,50,0,122,375,18),(273,51,49,0,129,391,19),
        (296,42,45,-4,136,400,19),(320,47,46,-1,143,410,17),
        (412,38,40,0,156,437,16),(436,38,40,0,159,442,17),
        (443,59,57,0,160,444,27),(463,62,62,0,164,453,29),
        (492,64,62,0,172,465,30),(506,61,60,0,176,471,29),
        (503,34,34,0,176,474,15)]):
        row=[]
        for j in range(8):
            a=j*2*pi/8
            b=-cos(a);c=-sin(a)
            dt=0;rr=1
            if i==0:dt=-7*b
            if i in (1,2,3,4,5):
                dt=sin(a+.86*i)*11
                rr=1+.074*cos(a*3+i*1.6)
            if i>=7:dt=4*sin(2*a)+5*b
            q=av(t+dt,r*b*rr+uc,c*d*rr)
            if i==0:W[q]=blend('chest','arm'+suf,.589+.094*b)
            if i==1:W[q]=blend('chest','arm'+suf,.916+.04*b)
            A[q]=[xc+.813*rc*b+.28*dt,yc-.582*rc*b+.43*dt,-c]
            row.append(q)
        arm.append(row)
    chart('sleeve'+suf,arm,[0,.17,.299,.385,.446,.493,.542,.689,.732,.78,.825,.88,.924,1],skip={12:[0,7]})
    # a drop pulling down from the folded brim
    rim=[arm[12][i] for i in (0,1)]+[arm[13][i] for i in (1,0,-1)]+[arm[12][-1]]
    drop=[rim]
    for t,u,r in [(539,-66,12),(581,-95,15),(594,-104,10)]:
        drop.append([av(t,u-cos(a)*r,-sin(a)*r) for a in [j*pi/3 for j in range(6)]])
    chart('drop'+suf,drop,[0,.39,.82,1])
    cap('tip'+suf,drop[-1],av(599,-108,0))
    hand=[arm[-1]]
    for i,(t,w,d,u0) in enumerate([(532,28,28,0),(570,32,28,-2),(605,45,24,0)]):
        hand.append([av(t,w*-cos(a)+u0,-d*sin(a)-3*cos(a*2)) for a in [j*pi/4 for j in range(8)]])
    # Knuckles and four interdigital webs
    kn=[]
    for i in range(5):
        kn.append(av([631,641,647,641,619][i],-47+23.5*i,-13-5*sin(i*pi/4)))
    for i in range(4,-1,-1):
        kn.append(av([631,641,647,641,619][i],-47+23.5*i,8+6*sin(i*pi/4)))
    hand.append(kn)
    chart('hand'+suf,hand,[0,.238,.522,.765,1],skip={2:[0,7]})
    bases=[[kn[i],kn[i+1],kn[8-i],kn[9-i]] for i in range(4)]
    bases.append([hand[2][-1],hand[2][0],hand[2][1],hand[3][1],hand[3][0],hand[3][-1]])
    for l,(base,t,u,t2,u2) in enumerate(zip(bases,[669,694,688,661,609],[-50,-21,15,43,-68],[710,738,721,686,645],[-60,-26,28,62,-87])):
        loops=[base]
        for k,(tn,un,rad,y) in enumerate([(t,u,9.6 if l<4 else 13,1+l*1.1),(t2,u2,6.9 if l<4 else 9,13+4*l)]):
            if l==4:
                # thumb points diagonally down, towards the palm
                r=[av(tn+cos(a)*rad*.84,un+cos(a)*rad*.54,(-8 if k==0 else -2)-sin(a)*rad) for a in [j*pi/2-pi/2 for j in range(4)]]
                r=r[-1:]+r[:-1] if dist(base[0],r[-1])<dist(base[0],r[0]) else r
            else:
                r=[av(tn-(u2-u)*s*.25,un+rad*s,y+rad*1.15*e) for s,e in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            loops.append(r)
        if l==4:
            # choose the best correspondence of the thumb loops to the palm
            def align(ind):return sum(dist(base[i],loops[1][ind[round(i*4/6)%4]]) for i in range(6))
            perm=min([[(j*k+h)%4 for j in range(4)] for k in [1,-1] for h in range(4)],key=align)
            for j in (1,2):loops[j]=[loops[j][k] for k in perm]
        chart('digit'+suf+str(l),loops,[0,.57,1])
        # blunt waxy tips
        if l in (0,1,2,3):cap('end'+suf+str(l),loops[-1],av(t2+8,u2+(u2-u)*.15,20+4*l),uv=[(0,0),(1,0),(1,1),(0,1)])
        else:quad('end'+suf+str(l),loops[-1],[(0,0),(1,0),(1,1),(0,1)])
print('all',len(V),'used',len(set(np.ravel(F))),len(F))

shift=1777.0552635-max(V[h][2] for h in wick[-2])
for q in wick[-2]:V[q][2]+=shift
# Distribute the strain of the two deep crouches across the back of the knee,
# the front of the waist, and the scrunched neck.
def strain():
    for i,(x,y,z) in enumerate(V):
        side='R' if x>0 else 'L'
        if i in L and 270<=z<=711:
            spread=66+smooth(-50,32,y)*128
            W[i]=blend('shin'+side,'leg'+side,max(0,min(1,.5+(z-450)/(2*spread))))
        if i in B and z<1138 and z>770:
            W[i]=bonechain(z,(770,'hips'),(815,'hips'),(954,'spine'),(1120,'chest'))
            if z<931 and abs(x)>1:
                W[i]=blend(W[i],'leg'+side,.48*smooth(938,754,z)*min(1,abs(x)*.018))
        if i in H and 1290<z<1430:
            alpha=smooth(1250,1410,z)
            w=blend('neck','head',alpha)
            if y<0:
                w=blend(w,'jaw',smooth(-100,-130,y)*smooth(1395,1375,z)*.32)
            W[i]=w
strain()
for i,(x,y,z) in enumerate(V):
    if i in L and 580<z<842:
        side='R' if x>0 else 'L'
        amount=smooth(807,624,z)*(.56+.44*smooth(0,49,abs(x)))
        W[i]=blend('hips','leg'+side,amount)
    if i in B and z>1210 and y<-45:
        W[i]=blend(W[i],'head',smooth(1212,1314,z)*smooth(-48,-91,y)*.53)
    if i in B and 820<=z<=930 and y<-46:
        W[i]=blend(W[i],'leg'+('R' if x>0 else 'L'),smooth(930,782,z)*smooth(0,58,abs(x))*.4)
# Match paint sampling at the armscye to the jacket, including its back panel.
for i,(x,y,t) in list(A.items()):
    s=1 if V[i][0]>0 else -1
    A[i]=B.get(i,[x*s,y,-x*s,y,t])
