# Control cage in the coordinates of the turnaround, X across, Y into page, v down.
import bmesh
from collections import defaultdict,Counter
verts=[]; weights=[]; faces=[]; labels=[]; charts=[]; cuts=set(); uvdata=[]
def mix(a,b,t):return a+(b-a)*t
def blend(a,b,t):
    t=max(0.,min(1.,t))
    return {k:v for k,v in ((a,1-t),(b,t)) if v>.0001}
def core(x,y,v):
    if v<=287:return 'head'
    if v<=302:return blend('head','neck',(v-287)/16)
    if v<=331:return blend('neck','chest',(v-302)/29)
    if v<=370:return 'chest'
    if v<=428:return blend('chest','spine',(v-370)/58)
    return blend('spine','hips',(v-428)/83)
def pt(x,y,v,w=None,u=0,t=0,q=0):
    if w is None:w=core(x,y,v)
    if callable(w):w=w(x,y,v)
    if isinstance(w,str):w={w:1.}
    k=len(verts)
    verts.append((x,y,v));weights.append(w);uvdata.append((u,t,q))
    return k
def edge(a,b):return(tuple(sorted((a,b))))
def cut(a,b):cuts.add(edge(a,b))
def face(f,label,chart=None):
    faces.append(tuple(f));labels.append(label);charts.append(chart or label)
def bridge(a,b,label,chart=None,skip=(),seam=None):
    n=len(a);m=len(b)
    i=j=0
    while i<n or j<m:
        if seam is not None and i==seam and j==round(seam*m/n):cut(a[i%n],b[j%m])
        x=(i+1)*m;y=(j+1)*n
        if n!=m and not (chart and isinstance(chart,str) and chart.startswith("palm")):
            if i<n and j<m:
                if (i+1)*m-j*n > .55*(m+n):x=y+1
                elif (j+1)*n-i*m > .55*(m+n):y=x+1
                else:x=y
            if seam!=None and i==seam-1 and j==round(seam*m/n):x=y-1
            elif seam!=None and j==round(seam*m/n)-1 and i==seam:x=y+1
        f=[a[i%n],b[j%m]]
        k=i
        if x>=y:j+=1;f.append(b[j%m])
        if x<=y:i+=1;f.append(a[i%n])
        if k not in skip:
            l=label(k%n) if callable(label) else label
            c=chart(k%n) if callable(chart) else chart
            face(f,l,c)
def strip(a,b,label,chart=None):
    for i in range(len(a)-1):face([a[i],a[i+1],b[i+1],b[i]],label,chart)
def ring(n,f):
    return [pt(*f(i*2*pi/n,i)) for i in range(n)]
def oval(n,v,w,d,cy=0,cx=0,b=None):
    return ring(n,lambda a,i:(cx+w*sin(a),cy-d*cos(a),v,b))
def brim(a,idx):return [a[i%len(a)] for i in idx]
def patch(rows,c,r,t=1,h=1):
    return ([rows[r-h][(c+i)%len(rows[r-h])] for i in range(-t,t)]
        +[rows[j][(c+t)%len(rows[j])] for j in range(r-h,r+h)]
        +[rows[r+h][(c+i)%len(rows[r+h])] for i in range(t,-t,-1)]
        +[rows[j][(c-t)%len(rows[j])] for j in range(r+h,r-h,-1)])
def tally(stage):print(stage,len(verts),sum(len(f)-2 for f in faces))
# Head. Denser along centre of face, eye sockets and jaw. A swept hairline tucks behind ears.
angles=[0,12,25,39,53,69,90,107,122,138,153,167,180,193,207,222,238,253,270,291,307,321,335,348]
def headrow(v,w,front,back,idx):
    row=[]
    for i,degr in enumerate(angles):
        a=radians(degr);s=sin(a);c=cos(a);j=min(i,24-i)
        x=w*s
        y=-c*(front if c>0 else back)
        z=v
        if idx<=2:
            if idx==0: # band
                z=151+0.16*x-19*max(0,c)+6*max(0,-c)
            if idx==1:
                z=152+0.12*x+18*(1-c)+7*sin(5*a)
                x+=sin(7*a)*3
            if idx==2:
                z=[150,148,154,158,169,185,207,224,244,257,268,273,280][j]+(3*sin(a*8))
                if i>=20:z-=6
                if j>=6:x*=1.025
            if j>=7 and idx>=1:y*=1.05
        if idx==3:
            z=[158,157,161,164,178,196,222,237,253,266,274,281,286][j]
            if j>=7:y*=.94
        if idx>=4:
            if j>=7:
                z=mix([167,164,166,167,180,216,222,237,253,266,274,281,286][j],300,(idx-3)/9)
                y*=max(.35,1-(j-6)*.077)
            if j==6:z=[212,218,226,236,248,259,270,278,286,290,294,298][idx]
            if j==5:z=[0,0,0,0,199,210,220,236,254,269,280,289][idx]
        # eye inset and prominent cheeks
        if j<5 and idx>2:
            if idx==4:y-=[0,3,6,6,4][j]
            if idx==5:y-=[2,5,10,9,5][j]
            if idx in (6,7):y-=[0,2,7,8,4][j]
            if idx==8 and j==2:y+=2
        if idx>=3:
            if j==6:
                z=[0,0,0,205,210,215,220,237,254,266,277,286][idx]
                x=math.copysign([0,0,0,78,77,76,74,74,73,65,50,34][idx],s)
            if j==7:
                z=[0,0,0,209,214,219,225,240,254,263,276,287][idx]
                y=[0,0,0,29,27,25,21,22,21,19,15,12][idx]
                x*=.965
            if j>=8:
                z=mix([0,0,0,0,0,0,0,0,233,252,264,270,276][j],292,(idx-3)/8)
                y=-c*[0,0,0,80,77,73,69,64,58,51,42,32][idx]
                x*=.95
        if idx==2 and j>=6:z=[0,0,0,0,0,0,197,204,226,242,256,262,268][j]
        if idx==1:
            z=mix(151+.16*88*s-19*max(0,c)+6*max(0,-c),[150,148,154,158,169,185,197,204,226,242,256,262,268][j],.63)+3*sin(6*a)
        if j>6 and idx>=2:
            if idx==2:y*=.88
            if idx==3:y*=.95
            if idx==4:y*=.97
            if idx>5:z-=4*(idx-5)/6
        if idx>=9:
            z-=max(0,idx-9)*2.3*max(c,0)
        if idx>=8:
            y-=max(0,idx-8)*3*(max(0,c)+.28)
        row.append(pt(x,y,z,'head'))
    return row
hr=[]
for i,p in enumerate([(88,90,88,0),(95,97,96,1),(89,91,94,2),(79,81,83,3),(78,85,80,4),(77,86,78,5),(79,90,73,6),(78,88,68,7),(74,85,60,8),(65,80,53,9),(49,70,46,10),(35,49,37,11)]):
    w,f,b,_=p
    hr.append(headrow([0,0,0,0,185,210,220,234,248,263,278,288][i],w,f,b,i))
# planar lids & rounded rise of nose
for j in range(1,12):
    if j<4:bridge(hr[j-1],hr[j],'hair','hair',seam=8)
    else:
        skip=[]
        if j in (7,8):skip+=[23,0,5,6,17,18]
        bridge(hr[j-1],hr[j],'skin','head',skip,seam=12)
nose=patch(hr,0,7)
for yr,zr,wr,dr in [(-99,232,18,14),(-106,232,12,10)]:
    r=ring(8,lambda a,i:(wr*sin(a-pi/4),yr+1.2*cos(2*a-pi/2),zr-dr*cos(a-pi/4),'head'))
    bridge(nose,r,'nose','head');nose=r
face(nose,'nose','head')
for sign in [-1,1]:
    ear=patch(hr,6*sign,7)
    if sign==-1:ear=ear[2::-1]+ear[:2:-1]
    for k,(x,y,w,d,z) in enumerate([(86,2,14,19,236),(91,-4,13,25,236),(90,-12,14,23,235),(90,-17,10,16,235),(90,-9,7,11,236)]):
        def e(a,i):
            a-=pi/4
            if k==0:return ((81+2*sin(a))*sign,13*sin(a),z-d*cos(a),'head')
            return ((x+w*sin(a)+cos(a)*2)*sign,y+sin(a)*[0,15,11,7,5][k],z-d*cos(a),'head')
        r=ring(8,e)
        bridge(ear,r,'ear','ear'+str(sign) if k>=2 else 'rear'+str(sign),seam=0 if k<2 else None)
        ear=r
    face(ear,'ear','ear'+str(sign))
# neck
neck=oval(14,299,29,30,-1)
bridge(hr[-1],neck,'neck','under',seam=12)
tally('face')
# Short peak formed from the lower edge of the crown
a=hr[0]
for k in range(3):
    def band(theta,i):
        s=sin(theta);c=cos(theta)
        x=93*s
        y=-93*c-[32,33,0][k]*max(0,c)**2.3
        z=151+.16*x-19*max(0,c)+6*max(0,-c)+[0,-6,-10][k]
        if k<2:z+=5*max(0,c)**4
        return (x,y,z,'head',k,0)
    r=ring(24,band)
    bridge(a,r,'band','visor' if k<2 else 'vtop',seam=12)
    a=r
r=ring(24,lambda t,i:(94*sin(t),-96*cos(t),120+.19*94*sin(t)-17*max(0,cos(t))+4*max(0,-cos(t)),'head',3))
bridge(a,r,'band','band',seam=12)
a=r
for k,(n,w,h,dy,tilt,amp,twist) in enumerate([(32,114,118,-6,.25,5,0),(32,129,98,-4,.29,9,.06),(32,126,77,0,.29,9,.15),(32,108,55,1,.26,6,.24),(24,72,40,2,.19,4,.38),(16,32,34,3,.10,2,.54)]):
    def puff(t,i):
        t+=twist
        roll=(1-cos(8*(t-twist)))*.5
        rad=w+amp*(roll-.6)
        x=rad*sin(t)
        y=-(rad-2)*cos(t)+dy
        z=h+tilt*x-8*cos(t)*(1-k/7)+amp*(roll-.5)*(1-k*.46)
        return (x+14+k*1.3,y,z,'head',k,cos(8*(t-twist)),sin(8*(t-twist)))
    r=ring(n,puff)
    bridge(a,r,'cap','crown' if k>1 else 'roll',seam=12 if k==0 else 16 if k==1 else None)
    a=r
pole=pt(21,3,30,'head',5.6,0,0)
for i,v in enumerate(a):face((v,a[i-1],pole),'cap','crown')
tally('cap')
# torso, scarf, waistband
a=neck
scarf=[]
for k,(v,w,d) in enumerate([(304,38,38),(312,44,44),(320,52,50),(328,48,48),(330,42,41)]):
    r=ring(14,lambda t,i:(w*sin(t),-d*cos(t),v+(11 if k else 4)*max(0,cos(t))**4-6*max(0,-cos(t)),'neck' if not k else core(w*sin(t),-d*cos(t),v)))
    bridge(a,r,'scarf','scarf',seam=7)
    scarf.append(r)
    a=r
tr=[]
for k,(v,w,d,b) in enumerate([(342,77,44,39),(364,73,49,45),(392,65,52,47),(430,64,54,47),(441,68,52,49),(454,62,53,45),(458,69,56,50),(475,70,56,52),(482,68,53,49),(513,82,55,58),(546,82,53,57)]):
    def tsh(t,i):
        c=cos(t);s=sin(t)
        x=w*s
        y=-c*(d if c>0 else b)
        if c>0:y-=3*c if k<=7 else 0
        z=v
        if k==0:z-=10*abs(s)**4
        if k in (2,3,4,5):x*=.938
        if k==2:z+=11*abs(s)**4
        if k in [3,4,5]:
            z+=3.8*sin(t*3+k*.9)
            y+=1.9*cos(t*4+k)
        if k==10:z+=7*c*c
        return (x,y,z,core if k<9 else hip)
    def hip(x,y,z):
        return blend('hips','leg'+('R' if x>0 else 'L'),(.15 if k==9 else .51)*min(1,abs(x)/26))
    r=ring(16,tsh)
    if k:
        bridge(tr[-1],r,'shirt' if k<=5 else 'belt' if k<=7 else 'trouser','tunic' if k<=5 else 'belt' if k<=7 else 'seat',skip=[2,3,4,5,10,11,12,13] if k<=2 else [],seam=8)
    else:bridge(a,r,'shirt','tunic',seam=7)
    tr.append(r)
tally('torso')
# sleeves along the shoulder-elbow-wrist line. s is the distance along that line
def limb(sign):
    suf='R' if sign==1 else 'L'
    def limbpt(s,h,y,w=None):
        x=78.4+.543*s+.84*h+max(0,min(5,(s-60)*.065))
        v=342+.84*s-.543*h
        if w==None:
            if s<55:w=blend('chest','arm'+suf,(s+11+h*.38)/63)
            elif s<142:w=blend('arm'+suf,'fore'+suf,(s-70)/60)
            else:w=blend('fore'+suf,'hand'+suf,(s-171)/35)
        return pt(x*sign,y-max(0,s-100)*.071,v,w,s,h,y)
    A=patch(tr,4*sign,1,2)
    if sign<0:A=A[4::-1]+A[:4:-1]
    # from front over the shoulder to rear then inside of armpit
    A=A[-1:]+A[:-1]
    for i,(x,y,v) in enumerate([(58,-36,364),(54,-32,334),(68,-21,329),(77,0,331),(68,20,329),(54,30,334),(58,35,364),(49,33,388),(54,20,391),(57,0,392),(54,-22,391),(49,-34,388)]):
        verts[A[i]]=(sign*x,y,v)
    for j,p in enumerate(A):
        x,y,v=verts[p];x*=sign
        ss=.543*(x-78.4)+.84*(v-342)
        h=.84*(x-78.4)-.543*(v-342)
        uvdata[p]=(ss,h,y)
        weights[p]=blend('chest','arm'+suf,[.19,.21,.25,.28,.25,.21,.19,.19,.21,.22,.21,.19][j])
    for k,(s,r,ry,adj,n) in enumerate([(28,33,36,1,12),(66,29,33,2,10),(81,33,34,1,10),(95,31,32,0,10),(101,29,30,0,10),(104,34,35,0,10),(111,36,37,0,10),(132,37,37,0,10),(139,33,33,0,10),(140,27,27,0,10),(158,24,25,0,9),(187,17,20,0,8)]):
        r1=[]
        for i in range(n):
            t=i*2*pi/n
            co=cos(t);si=sin(t)
            l=s
            if k==0:l-=10*si
            if k in [1,2,3]:l+=4*sin(2*t+k*.7)
            if k in [2,3]:ripple=2.2*sin(3*t+k)
            else:ripple=0
            hh=si*(r+ripple)+adj
            yy=-co*(ry+ripple)
            if k==0 and si<0:l+=max(0,-si)*17
            wt=None
            if k==0:wt=blend('chest','arm'+suf,.76+.025*si)
            if k==1:wt=blend('chest','arm'+suf,.92+.012*si)
            if k>=2 and k<=8:wt=blend('arm'+suf,'fore'+suf,[.19,.31,.37,.41,.5,.8,.92][k-2])
            r1.append(limbpt(l,hh,yy,wt))
        label='sleeve' if k<5 else 'cuff' if k<10 else 'forearm'
        if k==0:A=A[1:]+A[:1]
        bridge(A,r1,label,('sleeve' if k<5 else 'cuff' if k<10 else 'arm')+suf,seam=round(len(A)*.75))
        A=r1
    # palm and thumb
    hand=[A]
    for s,w,d,o in [(202,17,24,0),(218,15,29,2),(230,12,28,0)]:
        r=[]
        for i in range(10):
            a=i*pi/5
            r.append(limbpt(s-3*cos(a)**2,w*sin(a)+o,-d*cos(a)))
        hand.append(r)
        skip=[0,len(A)-1] if s<=218 else []
        bridge(A,r,'hand','palm'+suf,skip,seam=len(A)//2)
        A=r
    face([hand[0][-1],hand[1][-1],hand[1][-2]],"hand","palm"+suf)
    T=[hand[0][-1],hand[0][0],hand[0][1],hand[1][1],hand[2][1],hand[2][0],hand[2][-1],hand[1][-1]]
    for k,(s,h,y,r) in enumerate([(208,-9,-37,10.2),(222,-14,-42,9.0),(229,-17,-42,6)]):
        R=[]
        for i in range(6):
            a=(i-0.88)*2*pi/6
            R.append(limbpt(s+sin(a)*r*.42-5*cos(a),h+sin(a)*r*.92,y-r*cos(a)*.85-r*sin(a)*.26))
        bridge(T,R,'hand','thumb'+suf,seam=6 if k==0 else 4)
        T=R
    face(T,'hand','thumb'+suf)
    for k in (0,1,3,4,5):cut(T[k],T[(k+1)%6])
    # four individually turned fingers, welded webbing
    for f in range(4):
        B=[A[f],A[f+1],A[9-f],A[-f]]
        if f==3:B.insert(2,A[5])
        B=list(dict.fromkeys(B))
        prev=B
        for k,(s,w) in enumerate([(240,6.9),([254,258,256,248][f],5.1)]):
            R=[]
            for i in range(5):
                a=i*2*pi/5+(.1 if f==0 else .78)
                R.append(limbpt(s+1.5*sin(a),w*1.25*sin(a)-(4 if k else 0)-1.5*f,(f-1.5)*(14.2 if k else 13.6)-w*.91*cos(a)))
            bridge(prev,R,'hand','digit%d'%f+suf,seam=0)
            prev=R
        face(R,'hand','digit%d'%f+suf)
        for k in (0,1,3,4):cut(R[k],R[(k+1)%5])
for sign in (-1,1):limb(sign)
tally('arms')
crotch=[pt(0,y,z,'hips') for y,z in [(33,560),(0,559),(-31,563)]]
for sign in (-1,1):
    suf='R' if sign==1 else 'L'
    A=brim(tr[-1],[i*sign for i in range(9)])+crotch
    A=A[2:]+A[:2]
    for k,(v,w,d,y,cx) in enumerate([(576,39,48,0,42),(619,37,42,-3,43),(650,34,38,-5,43),(671,35,36,-5,43),(691,38,41,-3,44),(704,33,34,-2,44),(705,39,40,-2,44),(711,41,42,-2,44),(738,40,41,-1,44),(744,37,39,-1,44),(745,32,34,0,44),(773,32,35,0,44),(782,35,52,-14,44),(792,38,65,-26,44),(804,40,70,-29,44),(817,40,70,-29,44),(820,42,72,-29,44),(834,41,71,-29,44),(838,38,69,-29,44)]):
        def trouser(a,i):
            s=sin(a);c=cos(a);z=v;xx=cx;yy=y
            if k<6:
                if k==2:z+=5*sin(a*2)
                if k==3:z-=4*cos(a*3)
                if k==4:z+=4*sin(a*2)
                if k==0:z+=5*max(0,-s)
            if k>=12:
                if k==12:z+=7*c
                if k==13:z+=4*c
                s=math.copysign(abs(s)**.75,s)
                c=math.copysign(abs(c)**.8,c)
            xx+=w*s;yy-=d*c
            if k<=1:xx+=5*min(0,s)**2
            if k in (2,3,4):yy-=max(0,-c)**2*[1,5,4][k-2]
            if k==0:wt=blend('hips','leg'+suf,.66+.25*s)
            elif k==1 and s<0:wt=blend("hips","leg"+suf,1+(.44 if c>0 else .36)*s) if s<(-.44 if c>0 else -.6) else blend("leg"+suf,"shin"+suf,.1)
            elif k<=5:wt=blend('leg'+suf,'shin'+suf,[0,.19,.39,.6,.77,.91][k])
            elif k<=14:wt=blend('shin'+suf,'foot'+suf,[0,0,.01,.02,.06,.23,.54+.30*c,.78+.18*c,1][k-6])
            else:wt='foot'+suf
            return (xx*sign,yy,z,wt,k,c,s)
        R=ring(12 if k>=11 else 10,trouser)
        label='trouser' if k<=5 else 'gaiter' if k<=10 else 'boot' if k<=15 else 'sole'
        chart='pants' if k<=5 else 'gaiter' if k<=10 else 'shoe' if k<=17 else 'bottom'
        bridge(A,R,label,chart+suf,seam=round(len(A)*.75) if k<=17 else None)
        A=R
    face(A,'tread','bottom'+suf)
tally('legs')
def remove(label,allow):
    for j in reversed(range(len(faces))):
        if labels[j]==label and set(faces[j])<=set(allow):
            for a in (faces,labels,charts):a.pop(j)
# Split apron is one continuous cloth from the high waist to the turn-under and back.
remove('belt',tr[6][13:]+tr[6][:4]+tr[7][13:]+tr[7][:4])
for sign in (1,-1):
    grid=[]
    side='R' if sign==1 else 'L'
    for back in (0,1):
        a=brim(tr[6+back],[0,sign,2*sign,3*sign])
        rows=[a]
        for k,(v,x,d,spread) in enumerate([(486,70,74,0),(580,77,83,6.5),(631,82,82,7),(677,86,82,7.5)]):
            r=[]
            for i in range(4):
                u=i/3
                xx=(u*x+spread*(1-u))
                yy=-d-(7 if k==1 and i==0 else 4 if k==2 and i==0 else 0)+back*6+u*u*(27 if k==0 else 14)+2.8*cos(i*3.5+.6*k)
                z=v-u*u*4
                if k==0 and i==0 and sign==-1:r.append(join[back]);continue
                if k==0:wt=blend('hips','spine',.16)
                elif k==1:wt=blend('hips','leg'+side,.65)
                else:wt=blend('hips','leg'+side,.93 if k==2 else 1)
                r.append(pt(sign*xx,yy,z,wt,u,k,back))
            if k==1:face((a[0],r[0],r[1],a[1]),'apron','lining' if back else 'skirt')
            strip(a[1:] if k==1 else a,r[1:] if k==1 else r,'apron','lining' if back else 'skirt')
            rows.append(r);a=r
        grid.append(rows)
    if sign>0:join=[g[1][0] for g in grid]
    for i in [0,3]:
        strip(*[[r[i] for r in g[1 if i==0 else 0:]] for g in grid],'hem','skirt')
    strip(grid[0][-1],grid[1][-1],'hem','skirt')
tally('cloth')
# Forelock, swept forward under the short bill
a=patch(hr,-1,1,1)
remove('hair',a+[hr[1][-1]])
for i,(x,y,v,w,d) in enumerate([(-17,-104,150,19,12),(-36,-117,152,16,13),(-54,-125,141,13,11),(-58,-125,119,5,5)]):
    def lock(t,j):
        t-=pi/4
        theta=[.36,.86,1.23,1.52][i]
        beta=[0,.12,.77,1.33][i]
        return (x+w*sin(t)*cos(theta)+d*cos(t)*sin(theta)*sin(beta),y-w*sin(t)*sin(theta)+d*cos(t)*cos(theta)*sin(beta),v-d*cos(t)*cos(beta),'head',i,sin(t),cos(t))
    r=ring(7,lock)
    bridge(a,r,'curl','curl',seam=4)
    a=r
face(r,'curl','curl')
tally('curl')
# scarf and apron ties. Each knot replaces part of the band.
for back in [False,True]:
    if back:
        a=patch(tr,8,7)
        remove('belt',a+[tr[7][8]])
        remove('trouser',a+[tr[7][8]])
        a=a[2::-1]+a[:2:-1]
        h,d=473,52
    else:
        a=patch(scarf,0,2)
        remove('scarf',a+[scarf[2][0]])
        h,d=334,48
    inv=1 if back else -1
    label='bow' if back else 'knot'
    for k in range(2):
        R=[]
        for i,(x,z) in enumerate([(-10,-12),(0,-17),(10,-12),(14,1),(10,13),(0,17),(-10,13),(-14,1)]):
            if back and k==0:x*=2.1;z*=.85
            if not back and k:z*=.85
            R.append(pt(x*(1-.16*k),inv*(d+9+14*k),h+z*(1-.18*k),'chest' if not back else blend('hips','spine',.28)))
        if k==0:bridge(a,R,label,label,seam=6)
        else:bridge(a,R,label,label,skip=[2,3,4,5,6,7] if back else [4,5],seam=6)
        if k==0:base=R
        a=R
    face(R,label,label)
    for sign in [1,-1]:
        if back:
            ids=[3-sign,3,3+sign] if sign==1 else [0,7,6]
            wing=[base[j] for j in ids]+[R[j] for j in ids[::-1]]
            for k in range(2):
                P=[]
                for f,(y,z) in enumerate([(-6,-13),(-9,0),(-6,13),(5,14),(9,0),(5,-14)]):
                    P.append(pt((34+20*k-z*.27)*sign,72+y+2*k,477+6*k+z*(1+.3*k),blend('hips','spine',.28)))
                bridge(wing,P,'loop','loop'+str(sign),seam=1)
                wing=P
            face(P,'loop','loop'+str(sign))
            for f in [0,1,2,4,5]:cut(P[f],P[(f+1)%6])
        # tails
        i=5-sign
        j=5
        A=[base[i],base[j],R[j],R[i]]
        for k,(mx,z,w) in enumerate([(19,24,11),(32,46,5)] if not back else [(22,37,12),(31,77,14)]):
            seq=[]
            for du,dv in [(1,0),(-1,0),(-1,1),(1,1)]:
                xx=mx+du*w
                yy=(70+dv*9-3*k if back else 59+dv*12-k)
                seq.append(pt(sign*xx,yy*inv,h+z-du*w*.4,blend('hips','spine',.13 if not k else 0) if back else 'chest'))
            bridge(A,seq,label,label+str(sign),seam=1);A=seq
        face(A,label,label+str(sign))
        cut(A[2],A[3]);cut(A[3],A[0]);cut(A[0],A[1])
# Fingertips gently turn towards palm.
for i,(x,y,z) in enumerate(verts):
    u,h,t=uvdata[i]
    if u>204 and abs(x)>138:
        p=(u-204)/54
        verts[i]=((abs(x)-p*p*9)*(-1 if x<0 else 1),y,z+4*p)
tally('ties')

# Relax closely spaced control points without changing the outline.
links=sorted(set(edge(i,j) for facepoly in faces for i,j in zip(facepoly,facepoly[1:]+facepoly[:1])))
P=np.array(verts)
for it in range(28):
    pairs=np.array(links)
    a,b=pairs.T
    delta=P[b]-P[a]
    lens=np.linalg.norm(delta,axis=1)
    ii=np.where(lens<3.86)[0]
    if not len(ii):break
    for k in ii:
        adj=.5*delta[k]*(3.88/lens[k]-1)
        i,j=a[k],b[k]
        P[i]-=adj;P[j]+=adj
verts=[tuple(p) for p in P]
