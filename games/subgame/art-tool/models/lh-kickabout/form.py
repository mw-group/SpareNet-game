# Pattern-cut low poly cage. Distances here in millimetres.
from math import *
from mathutils import Vector
import numpy as np
V=[]; W=[]; F=[]; charts={}; part=[]
def chart(tag,x,y,w,h):
    charts[tag]=(x,y,w,h)
def v(p,w,tag):
    V.append(tuple(p)); W.append({w:1} if isinstance(w,str) else w); part.append(tag)
    return len(V)-1
def face(tag,*tuples):
    F.append((tag,tuples))
def band(tag,a,b,y,t,start=0,skip=(),wrap=True):
    n=len(a)
    for i in range(n if wrap else n-1):
        j=(i+start)%n;k=(j+1)%n
        if j in skip:continue
        u=i/(n if wrap else n-1);f=(i+1)/(n if wrap else n-1)
        face(tag,(a[j],u,y),(a[k],f,y),(b[k],f,t),(b[j],u,t))
def ladder(tag,rings,ys,start=0,wrap=True):
    for i in range(len(rings)-1):
        band(tag,rings[i],rings[i+1],ys[i],ys[i+1],start,wrap=wrap)
def pole(tag,ring,idx,y,t,start=0):
    n=len(ring)
    for i in range(n):
        face(tag,(ring[(i+start)%n],i/n,y),(ring[(i+1+start)%n],(i+1)/n,y),(idx,(i+.5)/n,t))
def change(tag,a,b,y,t,startA=0,startB=0):
    i=j=0
    n=len(a);m=len(b)
    while i<n or j<m:
        l=[(a[(i+startA)%n],i/n,y),(b[(j+startB)%m],j/m,t)]
        if (i+1)/n<(j+1)/m:
            i+=1;l.append((a[(i+startA)%n],i/n,y))
        else:
            j+=1;l.append((b[(j+startB)%m],j/m,t))
        face(tag,*l)
def blend(a,b,t):
    if t<=0:return {a:1}
    if t>=1:return {b:1}
    return {a:1-t,b:t}
def smooth(x):
    t=max(0,min(x,1));return t*t*(3-2*t)
def mix(w,a,t):
    return {**{k:x*(1-t) for k,x in w.items() if x*(1-t)>.0001},a:t} if t>0 else w
def sp(x,k):
    return copysign(abs(x)**k,x)
def trunk(z):
    if z<800:return blend('hips','spine',smooth((z-662)/142))
    if z<1000:return blend('spine','chest',smooth((z-795)/140))
    if z<1120:return blend('chest','neck',smooth((z-1060)/66))
    return blend('neck','head',smooth((z-1112)/64))
chart('body',6,485,436,298)
# trouser seat / sash / tucked blouse / kerchief / neck
body=[]
spec=[(600,169,111,7,1),(663,173,116,6,.884),(718,150,104,1,.808),
 (724,157,111,0,.786),(745,158,114,0,.749),(761,154,111,0,.718),
 (765,142,104,0,.694),(789,169,121,0,.653),(815,162,113,0,.602),
 (887,162,117,-2,.472),(992,193,133,-3,.301),(1076,169,103,1,.172),
 (1071,122,118,-4,.145),(1086,111,108,-3,.106),(1105,91,89,-2,.067),
 (1101,66,62,-2,.047),(1134,68,66,-6,0)]
for j,(z,rx,ry,cy,ty) in enumerate(spec):
    a=[]
    for i in range(16):
        k=min(i,16-i);s=1 if i<8 else -1
        t=i*pi/8
        x=rx*sp(sin(t),.91);y=cy-ry*sp(cos(t),.94);zz=z
        w=trunk(z)
        if j==0:
            x,y,zz=[(0,-78,587),(68,-92,582),(121,-79,590),(157,-42,600),(169,5,610),(157,63,605),(120,101,597),(66,113,590),(0,95,591)][k]
            x*=s
            w=mix(w,'leg'+('R' if s>0 else 'L'),[0,.32,.4,.51,.43,.42,.5,.46,0][k])
            if k==0:w={'hips':.84,'legR':.08,'legL':.08}
        if j==1:
            w=mix(w,'leg'+('R' if s>0 else 'L'),.09*abs(sin(t))**.6)
        if 2<=j<=8:x*=1-.068*sin(t)**4
        if j in [2,3,4,5,6]: zz+=4*cos(t*2+.6)-4*cos(t)
        if j==7 or j==8:
            x*=1-.068*sin(t)**4
            zz+=6*sin(3*t+.3)+(4 if j==8 else -4)*sin(4*t)
            y+=5*cos(5*t+j)
        if j==9 and 2<=k<=6:
            x,y,zz=[(120,-88,912),(135,-58,895),(143,0,893),(135,60,899),(120,91,912)][k-2]
            x*=s
            w=mix(w,'arm'+('R' if s>0 else 'L'),[.015,.065,.08,.065,.015][k-2])
        if j==10 and 2<=k<=6:
            if 2<k<6:
                a.append(None);continue
            x=133*s;y=-106 if k==2 else 105
            w=mix(w,'arm'+('R' if s>0 else 'L'),.19)
        if j==11:
            x,y,zz=[(0,-124,1024),(60,-109,1035),(120,-88,1064),(148,-56,1071),(161,0,1077),(147,57,1071),(120,86,1064),(61,105,1056),(0,111,1052)][k]
            x*=s
            w=mix(trunk(min(zz,1058)),'arm'+('R' if s>0 else 'L'),[0,.01,.09,.19,.26,.19,.09,.01,0][k])
        if 12<=j<=14:
            zz+=[-31,-20,-12][j-12]*max(cos(t),0)**3 + 5*sin(t)
            y-=[14,17,4][j-12]*max(0,cos(t))**4
            w=trunk(z-16)
        if j==15:w=blend('chest','neck',.74)
        a.append(v((x,y,zz),w,'body'))
    if body:band('body',body[-1],a,spec[j-1][-1],ty,8,skip=[2,3,4,5,10,11,12,13] if j in [10,11] else [])
    body.append(a)
# shared saddle
gset=[v((0,y,z),{'hips':.66,'legR':.17,'legL':.17},'gusset') for y,z in [(55,570),(6,560),(-42,568)]]
def leg(s,l):
    tag='leg'+l
    chart(tag,670+(s+1)*90,6,168,432)
    def wt(z):
        if z>440:return blend('hips',tag,smooth((674-z)/140))
        if z>236:return blend(tag,'shin'+l,smooth((428-z)/138))
        return blend('shin'+l,'foot'+l,smooth((158-z)/94))
    rim=[body[0][(s*k)%16] for k in range(9)]+gset
    rings=[rim[1:]+rim[:1]]
    ls=[(519,86,0,82,97,.91,.108),(430,89,-5,75,83,.9,.235),
        (377,90,-10,78,85,.93,.321),(345,92,-7,83,83,.86,.364),
        (314,91,-1,79,79,.95,.407),(287,90,2,67,64,1,.45),
        (274,90,2,79,79,.87,.477),(255,90,0,82,79,.89,.51),
        (211,90,0,79,76,.88,.583),(201,90,-1,69,65,.86,.603),
        (153,91,-2,64,62,.97,.67),(121,91,-9,66,71,.91,.722),
        (94,93,-42,75,114,.88,.785),(76,94,-55,80,133,.79,.83),
        (43,94,-55,82,136,.77,.883),(35,94,-55,84,138,.78,.904),
        (13,94,-55,83,137,.8,.952),(0,94,-55,78,131,.8,1)]
    for j,(z,cx,cy,rx,ry,k,ty) in enumerate(ls):
        ring=[]
        for i in range(12):
            a=i*pi/6
            x=cx+rx*sp(sin(a),k)
            y=cy-ry*sp(cos(a),k);zz=z
            if j==0:
                # Blend saddle into a centred breeches cross section
                x,y=[(68,-96),(117,-90),(154,-62),(169,-9),(161,51),(132,88),(88,101),(48,88),(17,61),(7,9),(14,-43),(30,-79)][i]
            if 1<=j<=5:
                zz+=[0,7,8,10,7,3][j]*sin(a*2+j*1.2)+4*s*cos(a)
                y+=5*sin(a*3+j)
            if 6<=j<=9:zz+=5*sin(a-.5)+3*cos(2*a)
            if j>=11:
                x+=-min(1,(j-11)/2)*(cos(a)*(-7)+sin(a)*max(-cos(a),0)*9)
            if j==12:zz+=14*max(0,cos(a))**4
            if j>=14:zz+=6*max(0,cos(a))**4+ (7 if j>=16 else 3)*sin(a)**8
            w=wt(z)
            if j==0:
                w=blend('hips',tag,[.61,.72,.86,.96,.95,.94,.88,.76,.67,.525,.423,.503][i])
            if j==1:w=mix(w,'hips',.105*max(0,cos(a)))
            if j in range(0,9):
                # inner knee
                amt=smooth((-cos(a)+.195)/.91)
                y-=amt*[6,9,10,9,7,5,6,5,0][j]
                if j>=1:
                    if amt>0:w=blend(tag,'shin'+l,(1-amt)*w.get('shin'+l,0)+amt*max(0,min(1,(490-zz)/265)))
            if j==0 and i in (8,9,10,11):
                x+=[0,7,13,9][i-8]
            if j==1 and i in (9,10,11):
                x+=4
                w=mix(w,'hips',.12)
            ring.append(v((s*x,y,zz),w,tag))
        rings.append(ring)
    ladder(tag,rings,[0]+[row[-1] for row in ls],8)
    chart('sole'+l,6+(s+1)*52,795,93,153)
    a=rings[-1];p=v((s*94,-55,6),'foot'+l,tag)
    def suv(i):return (a[i%12],.5+.49*sin(i*pi/6),.5-.49*cos(i*pi/6))
    for i in range(12):face('sole'+l,suv(i),suv(i+1),(p,.5,.5))
leg(-1,'L');leg(1,'R')
print('torso and legs',len(V))
def arm(s,l):
    tag='arm'+l
    chart(tag,670+(s+1)*90,449,168,276)
    # connect to cut sleeve opening on torso
    def port(j,i):
        return body[j][(s*i)%16]
    base=[port(j,i) for j,i in [(10,2),(11,2),(11,3),(11,4),(11,5),(11,6),(10,6),(9,6),(9,5),(9,4),(9,3),(9,2)]]
    # Shoulder blend along both rings, fitted at the peaks of cheer and sprint.
    inner=[.19,.09,.19,.26,.1815,.1311,.2048,.1377,.176,.0734,.0812,.1217]
    outer=[.7713,.8056,.862,.86,.826,.80,.7107,.6113,.5751,.6168,.6779,.6716]
    for key,fraction in zip(base,inner):
        W[key]=blend('chest',tag,fraction)
    def handpos(d,x,y):
        return (s*(171.5+.5657*d+.8246*x),y-max(0,d-208)*.078,1020-.8246*d+.5657*x)
    def weight(d):
        if d<150:return blend('chest',tag,smooth((d+34)/144))
        if d<325:return blend(tag,'fore'+l,smooth((d-141)/133))
        return blend('fore'+l,'hand'+l,smooth((d-357)/81))
    spec=[(68,86,94,.157),(141,77,79,.291),(179,85,85,.369),
    (198,74,76,.416),(222,89,88,.453),(239,88,86,.511),(272,83,80,.587),
    (282,71,68,.619),(292,56,56,.65),(336,50,50,.746),(394,37,39,.858),
    (430,38,52,.926),(463,29,55,1)]
    rings=[base]
    for j,(d,rx,ry,h) in enumerate(spec):
        ring=[]
        for i in range(12):
            a=i*pi/6
            x=rx*sin(a);y=-ry*cos(a);q=d
            if j==0:
                q-=sin(a)*23
                x=85*sin(a)+5
                if i==9:q=107
                if i in (2,3,4):x+=6;q-=3
            if j in [1,2,3]:
                q+=sin(a*2+2*j+s)*8; x+=6*sin(2*a+s+j)
            if 4<=j<=8:q+=5*sin(a-.7)+4*cos(a*2+.6)
            if j==11:
                if i==0:ring.append(None);continue
                x+=-6;y-=5
            if j==12:
                x,y=[(-6,-57),(18,-53),(27,-26),(30,2),(26,29),(14,49),(-6,54),(-23,48),(-30,29),(-31,1),(-28,-26),(-24,-53)][i]
                q-=max(0,y)*.23
            w=weight(q)
            if j==0:w=blend('chest',tag,outer[i])
            # put extra ease on the inner sleeve and carry the roll out from the ribcage
            x+=[6,9,12,12,15,14,11,11,10,6,1,0,0][j]
            x+=max(0,-sin(a))*[3,6,9,9,10,10,7,6,4,3,1,0,0][j]
            if j<=7:
                inside=max(0,-sin(a))
                x+=inside*[12,16,17,15,18,19,14,11][j]
                if j>0:
                    hand=[0,.165,.34,.435,.486,.62,.817,.88][j]
                    w=blend(tag,'fore'+l,hand)
                    if j<=2:w=mix(w,'chest',inside*(.14 if j==1 else .04))
            ring.append(v(handpos(q,x,y),w,tag))
        band(tag,rings[-1],ring,0 if j==0 else spec[j-1][-1],h,9,skip=(11,0) if j>=11 else ())
        rings.append(ring)
    # Thumb
    ttag='thumb'+l;chart(ttag,212+(s+1)*40,795,69,56)
    first=[rings[r][i] for r,i in [(-3,11),(-3,0),(-3,1),(-2,1),(-1,1),(-1,11),(-2,11)]]
    # Keep open portal entirely within palm
    # base of index gets a shared edge with thumb between -1 and +1
    
    th=[first]
    for j in range(2):
        r=[]
        for i in range(7):
            a=(i-1.35)*2*pi/7
            h=[22,16][j]
            r.append(v(handpos([434,464][j]-h*cos(a)*.77+7*sin(a),[-22,-38][j]+h*sin(a),[-70,-83][j]-h*cos(a)*.72),'hand'+l,tag))
        th.append(r)
    ladder(ttag,th,[0,.39,.82],5)
    pole(ttag,th[-1],v(handpos(477,-48,-85),'hand'+l,tag),.82,1,5)
    a=rings[-1]
    # four curled fingertips, shared webs
    for k in range(4):
        vv=[[1,2,10,11],[2,3,9,10],[3,4,8,9],[4,5,6,7,8]][k]
        ft='digit'+l+str(k)
        chart(ft,212+42*k,862+(s+1)*27,32,44)
        base=[a[i] for i in vv]
        cy=[-42,-13,15,45][k]
        r=[base]
        d=[463,463,460,454][k]
        t=[59,65,59,50][k]
        for j in range(2):
            row=[]
            for i in range(len(vv)):
                ang=(i+.5)*2*pi/len(vv)
                dx=[22,16][j]*sin(ang)
                dy=-[15,12][j]*cos(ang)
                row.append(v(handpos(d+t*[.48,.86][j]+dx*[.18,.48][j],[-4,-17][j]+dx,cy+dy),'hand'+l,tag))
            r.append(row)
        ladder(ft,r,[0,.45,.84],2)
        pole(ft,r[-1],v(handpos(d+t,-24,cy),'hand'+l,tag),.84,1,2)
arm(-1,'L');arm(1,'R')
print('arms',len(V))
# Face, ear cartilages and hair, all in the same skin
chart('face',6,6,652,226)
chart('crown',6,243,652,231)
hd=[]
angles=[0,6.6,14,26,39,54,72,90,107,123,138,152,166,180]
# jaw flows into base of skull, back rows gather toward the nape
headrows=[(1146,89,-105,60,1148,1),(1147,117,-138,87,1165,.914),
 (1169,144,-173,112,1184,.853),(1199,166,-190,133,1202,.76),
 (1233,178,-194,145,1221,.649),(1253,178,-196,151,1235,.586),
 (1272,175,-198,156,1246,.53),(1295,168,-194,162,1259,.463),
 (1324,168,-187,168,1276,.371),(1367,171,-187,175,1298,.244),
 (1419,181,-181,184,1322,.103),(1443,187,-185,195,1350,0)]
for j,(zf,rx,front,rear,zb,ty) in enumerate(headrows):
    ring=[]
    for i in range(26):
        k=min(i,26-i);s=1 if i<=13 else -1
        if 4<j<8 and k==7:
            ring.append(None);continue
        a=radians(angles[k])
        x=s*rx*sp(sin(a),.98)
        y=(front+rear)/2-(rear-front)/2*sp(cos(a),.85)
        z=zf+(zb-zf)*smooth((k-5)/5)
        if k<=5:
            x*=1+.024*exp(-((j-4)/2)**2)
            y-=(5 if k in (3,4) else 0)*exp(-((j-5)/2.4)**2)
            if j in (0,1,2,3):z+=sin(a)**2*[20,32,24,15][j]
            if j in (5,6,7,8,9) and k<=2:
                y-={5:[20,15,0],6:[34,29,7],7:[32,24,3],8:[13,6,0],9:[4,0,0]}[j][k]
                z+={5:[-5,-4,1],6:[0,-1,0],7:[1,-1,1],8:[0,0,0],9:[0,0,0]}[j][k]
            if j==8 and k==3:y+=4
            if j==7 and k<=1:z-=3
            if j>=10:
                z+=-6*sin(a*3*s+.4)-[0,0,1,4,8,21][k]
        if 6<=k<=8 and 4<=j<=9:
            z=[1225,1249,1272,1304,1331,1362][j-4]-[1,0,11][k-6]+(10 if j==4 and k==6 else 0)
            y=[-61,-9,39][k-6]
            if k in (6,8) and j in (4,8):
                y+=13 if k==6 else -9
                if j==8:z-=7
        if j in (0,1,2,3) and k in [6,7,8]:z+=([18,27,24,15][j]-(k-6)*3)
        if j>=10 and k in [6,7,8]:
            z=[1390,1384,1371][k-6]+(25 if j==11 else 0)
        # transition to the nape
        if j>=4 and k>=9:z=zb+(zf-zb)*(.24 if k==9 else .03)
        if j>=9 and k>=5:
            x*=1.04 if j!=10 else 1.07
            y*=(1.05 if k>8 else 1.02)
        if j==11 and k>=5:
            x*=.97;y+=2*max(0,-cos(a))
        w='head' if j>1 else blend('neck','head',.68 if j==0 else .96)
        ring.append(v((x,y,z),w,'face'))
    if j==0:change('face',body[-1],ring,1,.96,8,13)
    else:
        band('face',hd[-1],ring,headrows[j-1][-1] if j>1 else .96,ty,13,[6,7,18,19] if 4<j<=8 else [])
    hd.append(ring)
# ear bowls sculpted from openings at temple
for s,l in [(-1,'L'),(1,'R')]:
    tag='ear'+l
    chart(tag,378+(s+1)*45,795,78,98)
    base=[hd[j][(i*s)%26] for j,i in [(4,6),(5,6),(6,6),(7,6),(8,6),(8,7),(8,8),(7,8),(6,8),(5,8),(4,8),(4,7)]]
    ear=[base]
    for ax,bz,depth in [(34,54,-34),(44,61,-4)]:
        r=[]
        for i in range(12):
            t=(i-2)*pi/6
            dx=-ax*cos(t)+9*sin(t)
            dz=bz*sin(t)
            r.append(v((s*(185+dx*.72-depth*.6),-2+depth*.8+dx*.57,1274+dz),'head',tag))
        ear.append(r)
    # adjust the helix into 3/4 plane
    for j in (1,2):
        for i,idx in enumerate(ear[j]):
            t=(i-2)*pi/6
            a=cos(t);b=sin(t)
            x=(194 if j==1 else 212)-10*a+7*b
            y=-7-(36 if j==1 else 25)*a
            if j==2:y-=5
            V[idx]=(s*x,y,1275+(50 if j==1 else 39)*b)
    ladder(tag,ear,[0,.56,.81],8)
    pole(tag,ear[-1],v((s*224,-12,1278),'head',tag),.81,1,8)
# soft baker's cap, offset tip & a spiral of pleated lobes
cap=[hd[-1]]
capRows=[(1452,205,205,1,0,.892),(1466,199,201,2,0,.819),
 (1462,181,183,0,0,.774),(1473,195,198,0,0,.729),(1528,193,199,1,0,.576),
 (1535,214,213,7,0,.528),(1553,247,238,17,0,.459),
 (1597,259,245,24,-4,.36),(1636,233,219,17,-6,.251),
 (1661,174,162,5,-2,.143),(1672,92,84,-9,0,.062)]
for j,(zc,rx,ry,cx,cy,ty) in enumerate(capRows):
    ring=[]
    for i in range(26):
        k=min(i,26-i)
        t=i*pi/13
        a=t+.035*max(0,j-5)
        pleat=cos(8*t+.6)+.33*sin(5*t)
        amp=[9,7,0,0,0,7,14,16,13,11,3][j]
        x=cx+(rx+amp*pleat)*sin(a)
        y=cy-(ry+amp*pleat)*cos(a)
        z=zc-x*.156+max(0,-cos(t))*-16
        if j==1:continue
        if j==0:
            z0=V[hd[-1][i]][2]
            z=max(z0+15, .775*z0+.225*z)+5*sin(9*t+.55)
        if j in [2,3,4]:
            z+=18*cos(t)+8
            if j==2:z=max(V[cap[-1][i]][2]+3,z)
            if j==3:z=max(V[cap[-1][i]][2]+10,z)
        if j>=5:
            z+=pleat*[-7,-7,-1,5,6,2][j-5]+6*cos(t)
            if j==5:z-=11
        ring.append(v((x,y,z),'head','crown'))
    if ring:cap.append(ring)
top=v((-14,0,1680),'head','crown')
ladder('crown',cap,[1]+[r[-1] for r in capRows if r!=capRows[1]],13)
pole('crown',cap[-1],top,.062,0,13)
for ring in cap[5:]+[[top]]:
    for idx in ring:
        x,y,z=V[idx]
        V[idx]=(x,y,1510+(z-1510)*.919)
print('head',len(V))
# vented, double-faced canvas. Edge allowances are part of the same UV island.
chart('apron',453,485,206,292)
chart('lining',556,793,112,202)
chart('hem',678,738,339,18)
ap=[]
for d in range(2):
    panel=[]
    for j,z in enumerate([744,730,716,429,387]):
        r=[]
        for i in range(8):
            s=-1 if i<4 else 1
            k=min(i,7-i)
            x=[133,99,56,[4.5,4.5,4.5,17,17][j]][k]*[.94,.97,1.,1.18,1.23][j]
            y=[[-99,-116,-129,-133],[-111,-128,-141,-144],[-129,-150,-160,-162],[-153,-171,-176,-170],[-148,-162,-165,-162]][j][k]
            zz=z+[0,3,-1,-4][k]*(j-1)*.5
            if j==4 and k==0:zz+=9
            w=mix(trunk(zz),'leg'+('L' if s<0 else 'R'),[0,0,.035,.84,.919][j])
            r.append(v((s*x,y+10*d,zz-d*[0,5,14,0,0][j]),w,'apron'))
        panel.append(r)
        if j:band(['apron','lining'][d],panel[-2],r,[0,.044,.081,.875][j-1],[.044,.081,.875,1][j-1],skip=(3,) if j>2 else (),wrap=False)
    ap.append(panel)
rim=[(0,k) for k in range(8)]+[(j,7) for j in range(1,5)]+[(4,k) for k in (6,5,4)]+[(j,4) for j in (3,2)]+[(j,3) for j in (2,3,4)]+[(4,k) for k in (2,1,0)]+[(j,0) for j in (3,2,1)]
band('hem',*[[panel[j][k] for j,k in rim] for panel in ap],0,1)
# red silk tie
chart('knot',680,769,177,120)
def tube(tag,sections,n,weight):
    rings=[]
    for i,(x,y,z,r,d,tilt) in enumerate(sections):
        row=[]
        for a in range(n):
            t=2*pi*a/n
            row.append(v((x-r*sin(t)*sin(tilt),y-d*cos(t),z+r*sin(t)*cos(tilt)),weight,tag))
        rings.append(row)
    ladder(tag,rings,np.linspace(.025,.975,len(rings)),n//2)
    for ring,index,side in [(rings[0],0,-1),(rings[-1],-1,1)]:
        x,y,z,r,d,tilt=sections[index]
        pole(tag,ring,v((x+side*.96*r*cos(tilt),y,z+side*.96*r*sin(tilt)),weight,tag),.025 if side<0 else .975,0 if side<0 else 1,n//2)
tube('knot',[(-89,-138,938,12,11,1.05),(-62,-151,970,30,21,.87),(-32,-157,1018,19,16,.5),(0,-166,1031,36,25,0),(34,-157,1017,20,16,-.55),(65,-151,974,31,22,-.83),(91,-138,943,12,11,-1.05)],6,'chest')
print('with silk',len(V))
chart('curl',680,901,229,111)
tube('curl',[(-125,-180,1514,10,12,-2.55),(-139,-182,1491,19,21,-1.61),
    (-124,-199,1459,27,25,-.62),(-81,-226,1445,29,27,.06),
    (-39,-240,1460,32,28,.52),(1,-236,1474,22,22,-.18),
    (34,-225,1461,11,13,-.72)],6,'head')
# Join the scarf and waved fringe at their roots. Remove backing faces before bridging.
def join(tag,a,b):
    remove=set(a+b)
    old=len(F)
    F[:]=[(name,row) for name,row in F if not all(i in remove for i,u,t in row)]
    print('recess',tag,old-len(F))
    band(tag,a,b,0,1)
chart('tieJoin',868,770,144,45)
chart('hairJoin',868,827,144,56)
join('tieJoin',[185,170,171,187,186,201],[1831,1837,1843,1842,1836,1830])
join('hairJoin',[1423,1424,1500,1499],[1882,1888,1887,1881])
