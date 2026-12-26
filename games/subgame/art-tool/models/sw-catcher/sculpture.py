"""Continuous control cage. Dimensions are set out in millimetres, baked in metres."""
from math import sin,cos,pi,sqrt
from collections import defaultdict
import numpy as np

V=[]; W=[]; F=[]; tags=[]; maps=defaultdict(dict);cuts=set()
def blend(a,b,t):
    t=max(0,min(1,t))
    return {a:1-t,b:t}
def vert(p,w):
    V.append(np.array(p)*.001); W.append({k:v for k,v in w.items() if v>1e-6})
    return len(V)-1
def paint(i,key,x,y,edge=0,light=0):
    maps[key][i]=(x,y,edge,light)
def face(key,*a):
    F.append(a);tags.append(key)
def strip(key,a,b):
    for j in range(len(a)-1):face(key,a[j],a[j+1],b[j+1],b[j])
def band(a,b,keys,skip=()):
    for j in range(len(a)):
        if j not in skip:
            k=(j+1)%len(a)
            face(keys[int(j>=len(a)//2)],a[j],a[k],b[k],b[j])
def join(key,a,b,cyclic=False):
    if cyclic:a=a+a[:1];b=b+b[:1]
    i=j=0
    while i+1<len(a) or j+1<len(b):
        aa=(i+1)/(len(a)-1);bb=(j+1)/(len(b)-1)
        if abs(aa-bb)<.001:
            face(key,a[i],a[i+1],b[j+1],b[j]);i+=1;j+=1
        elif aa<bb:face(key,a[i],a[i+1],b[j]);i+=1
        else:face(key,a[i],b[j+1],b[j]);j+=1
def sigmoid(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
sides=[(1,'L'),(-1,'R')]
# Front is -Y. The waist, apron and skirt share the same folds and edge loops.
# z half-width front back | coordinates on the two paintings
rings=[
(410,355,194,206,680,145,682,146),
(544,343,224,215,616,141,610,137),
(672,312,289,217,557,123,546,123),
(827,265,318,208,493,112,490,113),
(879,248,326,203,479,105,463,105),
(895,235,182,197,456,96,447,99),
(1010,218,160,184,418,88,418,92),
(1100,199,142,166,389,87,391,84),
(1161,181,127,142,358,72,361,72),
(1204,166,132,132,340,67,345,69),
(1280,182,146,138,310,73,311,76),
(1376,211,164,152,272,84,272,86),
(1480,231,178,161,219,92,222,94),
(1570,217,147,136,177,88,178,90),
(1634,160,102,110,151,64,150,66),
(1658,95,83,94,141,39,140,35),
(1718,76,77,95,116,29,118,36),
(1770,80,90,102,87,30,87,38),
(1810,93,105,117,65,30,68,39)]
T=[]
for i,(z,w,d,b,fy,fw,by,bw) in enumerate(rings):
    a=[]
    for j in range(20):
        t=pi*j/10
        u,h=-cos(t),sin(t)
        if abs(h)<1e-6:h=0
        x=w*u; y=(-d if h>0 else -b)*h; zz=z
        side='L' if x>0 else 'R'
        fp=fy;bp=by
        if i<9:
            ss=abs(u)
            jitter=sin(j*2.82+.22*i)*.036+sin(j*4.52-.25*i)*.043
            x*=1+jitter*.65*(1-i/10)
            y*=1+.125*sin(4.55*j+.32*i)*(1-i/11)
            y+=13
            if i<2:
                r=[12,78,-18,28,-106,-29,-131,19,69,35,-17,63,-21,18,-93,-128,-44,-102,47,-11][j]
                zz+=r*(1 if i==0 else .27)
                if i==0:
                    zz+=62*ss**2
                    if ss>.79: y-=12
                    fp=min(746,676-r*.44);bp=min(748,678-r*.43)
                    if ss>.7:fp=min(fp,643);bp=min(bp,645)
                    if ss<.08:fp=701
            if 2<=i<=7 and h>.001:
                # The sides are hitched high at the hips, leaving the middle scooped.
                dz=[0,0,103,206,199,159,84,37][i]*ss**2.25
                zz+=dz*(1-.48*ss**10);fp-=dz*.398
                y*=1+.19*ss**2
                if i in (3,4):y+=13*sin(j*2.7)
                if i==4:fp=460+4*sin(j*2)-75*ss**1.7
                if i==3:fp=485+6*sin(j*2)-91*ss**1.85
            if h<0 and i>=3:
                bp+=[0,0,0,0,0,0,-2,10,23][i]*(1-ss)
                zz-=30*(1-ss)*(i/8)
            wt={'hips':1}
            if i<7:
                spread=sigmoid((ss-.045)/.87)
                leg=(1, .88,.66,.38,.31,.23,.15)[i]*spread
                cloth=(1-leg)*min(1,(7-i)/4)
                wt={'leg'+side:leg,'apron' if h>0 else 'skirtB':cloth,'hips':1-leg-cloth}
        elif i<=14:
            y+=(8 if i<=10 else 0)
            if 11<=i<=13 and h>0:y-=11*sin(2*t)**2
            if i==14:zz+=(17 if x<0 else 10)*abs(u)**2
            if i==13:zz-=13*abs(u)**3
            wt=blend('hips','spine',(zz-1170)/114) if i<11 else blend('spine','chest',(zz-1290)/130)
            if 11<=i<=14:
                q=sigmoid((abs(x)-56)/133)*[.14,.52,.88,.82][i-11]
                wt={**{k:r*(1-q) for k,r in wt.items()},'shoulder'+side:q}
        else:
            y+=(i-15)*10
            if h>0:y-=8*sin(2*t)**2+max(h,0)**10*(i-15)*5
            if i>16 and h<0:y+=max(0,-h)*[0,0,41,57][i-15]
            if i==15:zz-=16*max(0,h)**4
            if i==18:zz-=22*abs(u)**2+18*max(-h,0)
            if i==17 and h<0:zz-=32*(-h)**2
            wt=[blend('chest','neck1',.37),blend('neck1','neck2',.24),blend('neck2','head',.18),blend('neck2','head',.84)][i-15]
        l=vert((x,y,zz),wt);a.append(l)
        for key,xc,yc,wid in [('bib',336,fp,fw),('back',1438,bp,bw)]:
            # move the source slightly inward at grazes
            ux=u*.82+(1-2*abs(1-j/10))*0.18
            if i>=15 and key=="back":xc=1438;yc=fp;wid=fw
            if i==14:xc=336
            if i==14 and key=='bib':yc+=7*max(h,0)**6
            if key=='back' and i>=10 and i<=14 and abs(u)<.66:
                yc=336-(i-10)*27
                ux=.88*u+.12*np.sign(u)
            paint(l,key,xc+ux*wid,yc,1-min(j,abs(j-10),20-j)*(.0052*(d+b)*.5) if i<12 or i>=15 else (1 if i==14 and j in (0,10) else -.3),0)
    if i:band(T[-1],a,('bib','back'),[0,1,8,9,10,11,18,19] if i in (12,13,14) else [])
    T.append(a)
# Underside of hem leads back up inside the cloth into two wrapped legs.
bridge=[T[0][5]]+[vert((0,0,542),{'hips':.65,'skirtB':.35})]+[T[0][15]]
for s,k in sides:
    idx=lambda j: j%20 if s==1 else (10-j)%20
    prev=[T[0][idx(j)] for j in range(5,16)]+[bridge[1]]
    #   height, lateral offset, depth offset, radius, front, rear
    legs=[(435,242,-25,64,69,65),(386,254,-22,61,62,65),(331,267,-30,59,57,67),(231,287,0,46,46,52),(186,297,8,48,55,54),(175,298,10,59,59,65),(136,300,9,52,65,59),(98,302,4,60,96,68),(72,304,-6,68,177,78),(42,305,-14,72,202,84),(23,305,-16,75,205,86),(0,305,-16,73,199,84)]
    for i,(z,x,y,rx,fr,bk) in enumerate(legs):
        if i==4:continue
        row=[]
        for j in range(10):
            t=j*pi/5;u=-cos(t);h=sin(t)
            xx=x+u*rx;yy=y-h*(fr if h>0 else bk);zz=z
            if i<3:zz+=[13,6,0][i]*max(0,u)**2
            if i>=5:
                xx+=max(0,h)**2*(fr*.29)+6*u*h
                if h>.5:xx+=u*14
                if i in (7,8):zz-=16*max(0,h)**3
                if i==5:zz+=8*sin(t*3+1)
            wt=blend('leg'+k,'shin'+k,sigmoid((582-zz)/205)) if i<4 else blend('shin'+k,'foot'+k,sigmoid((190-zz)/103))
            if yy< -92 and i>=7:wt=blend('foot'+k,'toe'+k,sigmoid((-yy-94)/70))
            if i==0:wt={'leg'+k:.66,'shin'+k:.34}
            l=vert((s*xx,yy,zz),wt);row.append(l)
        if i==0:
            # Index zero points medially. The edge of the hem starts at centre front.
            join('inside'+k,prev,row,True)
        else:band(prev,row,('boot','heel'))
        prev=row
    face('sole'+k,*row)
# arm openings run from armpit over front deltoid, across ridge and back
wrists={}
for s,k in sides:
    idx=lambda j: (10-j)%20 if s==1 else j%20
    prev=[T[11][idx(j)] for j in [0,1,2]]+[T[h][idx(2)] for h in (12,13,14)]+[T[14][idx(j)] for j in [1,0,-1,-2]]+[T[h][idx(-2)] for h in (13,12,11)]+[T[11][idx(-1)]]
    # 14 point socket => 10-sided upper arm. Map torn arm openings across the adjoining surface.
    # x,y,z, transverse radii, lift, painting coordinates
    arm=[
    (257,0,1490,76,108,78,224,220,29),(277,1,1442,76,101,50,213,240,30),
    (304,6,1362,76,84,25,206,275,28),(337,20,1265,70,73,22,193,315,25),
    (368,36,1180,52,52,17,176,352,19),(384,41,1113,55,60,14,167,381,23),
    (405,37,1058,65,65,20,158,402,27),(414,22,1029,75,75,27,154,417,30),
    (448,-9,946,84,86,27,143,452,32),(474,-38,875,79,82,24,130,483,28),
    (511,-75,776,66,68,20,115,526,23),(554,-110,649,49,52,17,97,581,17),
    (581,-134,548,50,48,16,80,626,17),(600,-149,489,60,56,15,70,651,21),
    (609,-160,439,64,57,10,66,673,23)]
    for i,(x,y,z,rx,ry,rise,cx,cy,ww) in enumerate(arm):
        if i==5:continue
        row=[]
        for j in range(10):
            t=pi*j/5;u=-cos(t);h=sin(t)
            xx=x+u*rx;yy=y-ry*h;zz=z+rise*u
            if i<=1:
                zz+=(-12*max(0,u)**2-13*max(0,-u)**2)*(1-i*.35)
                if u<0:
                    xx+=[49,38][i]*(-u)**2;zz-=[0,38][i]*(-u)
                if i==1:zz+=18*sin(4*t+1)
            if i==2:xx+=16*max(0,-u)**2
            if 2<=i<7:yy-=11*sin(2*t)**2*(1 if h>0 else -1)
            if i==7:zz+=13*sin(2*t+.4)
            if i<4:
                a=sigmoid((i+u*.27+.55)/2.63)
                wt=blend('shoulder'+k,'arm'+k,a)
                if i==0:
                    wt['chest']=.23*(1-u)
                    wt['shoulder'+k]-=wt['chest']
            elif i<=8:wt=blend('arm'+k,'fore'+k,sigmoid((1153-zz)/185))
            else:wt=blend('fore'+k,'hand'+k,sigmoid((528-zz)/122))
            l=vert((s*xx,yy,zz),wt);row.append(l)
            for n in ['sleeve','tricep']:
                xc=336-s*(336-cx+ww*u);yc=cy
                edge=1-(5-j if j<5 else j-5)*rx*.013
                if i<=1:edge=1-abs(j-5)*1.35
                paint(l,n,xc,yc+(.32 if i==0 else -.17)*(zz-z),edge,0)
        if i==0:
            for j,l in enumerate(prev):
                x0,y0,z0=V[l]*1000
                for n,xc in [('sleeve',336),('tricep',1438)]:
                    paint(l,n,336-x0*.417,858-z0*.423,1 if j==7 else -.26)
            join('sleeve',prev[:8],row[:6]);join('tricep',prev[7:]+prev[:1],row[5:]+row[:1])
        elif i==1:
            cap=[]
            for j,(a,b) in enumerate(zip(prev,row)):
                p=1000*(V[a]*.48+V[b]*.52)
                t=pi*j/5;h=sin(t);u=-cos(t)
                p+=[s*(12+10*cos(j*2))*max(0,u),-14*h,(-14*sin(j*2.73+s)+17)*max(0,u)]
                if j in [2,3,7]:p[2]+=(10 if j==2 else -16)
                w={n:.45*W[a].get(n,0)+.55*W[b].get(n,0) for n in W[a].keys()|W[b].keys()}
                l=vert(p,w);cap.append(l)
                for n in ('sleeve','tricep'):
                    maps[n][l]=(np.array(maps[n][a])+np.array(maps[n][b]))*.5
            band(prev,cap,('sleeve','tricep'));band(cap,row,('sleeve','tricep'))
        else:band(prev,row,('sleeve','tricep'))
        prev=row
    wrists[k]=row
print('body',len(V))
# Hollowed palm and thumb web. The knuckles divide the palm ring into four branches.
for s,k in sides:
    hand='hand'+k;digits='fingers'+k;thumb='thumb'+k
    prev=wrists[k]
    for j,l in enumerate(prev):
        u=-cos(j*pi/5)
        paint(l,'palm',1103+123*u,155+12*u,.8*abs(u)**4)
        paint(l,'dorsal',1438+s*(267+21*u),665+8*u,abs(u)**4)
    rows=[]
    for i,(x,y,z,w,d,b,vv) in enumerate([(614,-180,386,86,66,65,275),(610,-197,310,105,63,62,443),(597,-211,239,105,52,53,579)]):
        row=[]
        for j in range(10):
            t=j*pi/5;u=-cos(t);h=sin(t)
            xx=x+w*u;yy=y-(d if h>0 else b)*h-(39 if i==0 else 63)*u*u;zz=z-17*u
            if h>0:yy+=18*(1-abs(u))
            if j in [4,5] and i<=1:yy-=19
            if j==4:xx-=28;yy-=7
            if j==6:xx+=11
            if i==2 and j==5:yy+=25;xx-=4
            wt=blend(hand,thumb,max(0,u)**4*[.21,.47,.25][i])
            if i==2:wt=blend(hand,digits,.16)
            l=vert((s*xx,yy,zz),wt);row.append(l)
            paint(l,'palm',1099+[137,194,193][i]*u,vv+24*u,abs(u)**4)
            paint(l,'dorsal',1438+s*(264+u*35),687+30*i+8*u,abs(u)**4)
        band(prev,row,('palm','dorsal'),[4,5] if i in (1,2) else [])
        prev=row;rows.append(row)
    sock=[rows[0][5],rows[0][4],rows[1][4],rows[2][4],rows[2][5],rows[2][6],rows[1][6],rows[0][6]]
    prev=sock
    for i,(x,y,z,d) in enumerate([(723,-324,289,38),(731,-376,241,34),(719,-409,197,29),(707,-418,186,19)]):
        row=[]
        for j in range(6):
            a=j*pi/3;u=cos(a);h=sin(a)
            l=vert((s*(x+d*(.33*u-.91*h)),y-d*(.60*u+.38*h),z+d*(.82*u+.08*h)),blend(hand,thumb,[.76,1,1,1][i]))
            row.append(l)
            paint(l,'thumb',1321+31*i+41*u-13*h,331+85*i-25*u-23*h,max(0,u)**3)
        cuts.add((prev[0],row[0]))
        if not i:
            for j,l in enumerate(prev):
                paint(l,'thumb',1231+57*cos(pi*j/4),330-64*sin(pi*j/4),0)
            join('thumb',prev,row,True)
        else:band(prev,row,('thumb','thumb'))
        prev=row
    face('thumbend'+k,*row)
    # Front & back rails at interdigital notches, arched across knuckles.
    a=[];b=[]
    for j in range(5):
        u=(j-2)/2
        for r,delta in [(a,-31),(b,30)]:
            l=vert((s*(591+103*u),-224-49*u*u+delta,187+25*u*u-11*u),blend(hand,digits,.51))
            r.append(l)
            paint(l,'palm',1100+193*u,590-36*u*u+20*u,abs(u)**4)
            paint(l,'dorsal',1438+s*(259+39*u),763-11*u*u,abs(u)**4)
    join('palm',rows[-1][:6],a);join('dorsal',[rows[-1][0]]+rows[-1][:4:-1],b)
    face('palm',rows[-1][0],a[0],b[0]);face('palm',rows[-1][5],a[4],b[4])
    for j in range(4):
        prev=[a[j],a[j+1],b[j+1],b[j]]
        cx=591+51.5*(j-1.5)
        ht=[66,21,0,9][j];dy=[-28,-4,0,-18][j]
        for l in prev:
            paint(l,'digit'+str(j),[930,1043,1159,1271][j]+(abs(V[l][0])*1000-cx)*1.55,640,0)
        for i,(dx,y,z,r,ang) in enumerate([(-3,-238,135,25,.23),(-12,-266,68,24,.74),(-26,-323,24.20457,23,1.37),(-47,-374,34,21,1.85),(-54,-391,43,15,2.03)]):
            row=[]
            for h in range(6):
                t=(h-.5)*pi/3;u=sin(t);f=cos(t)
                xx=cx+(j-1.5)*(3+3*i)+dx*(.86+.12*j)+r*u
                yy=y+dy-r*f*cos(ang)-i*4
                zz=z+ht*(.40+.16*i)+r*1.24*f*sin(ang)
                l=vert((s*xx,yy,zz),blend(hand,digits,.91 if i==0 else 1));row.append(l)
                paint(l,'digit'+str(j),[925,1041,1157,1271][j]+u*r*1.52+[-1,0,0,-8][j]*i,651+([188,283,314,272][j])*[.12,.35,.59,.84,.935][i],abs(u)**4,f)
            cuts.add((prev[0],row[0]))
            if not i:
                face('digit'+str(j),prev[0],prev[1],row[1],row[0])
                face('digit'+str(j),prev[1],prev[2],row[3],row[2],row[1])
                face('digit'+str(j),prev[2],prev[3],row[4],row[3])
                face('digit'+str(j),prev[3],prev[0],row[0],row[5],row[4])
            else:band(prev,row,('digit'+str(j),)*2)
            prev=row
        face('tip'+k+str(j),*row)
print('with hands',len(V))
# chin curving away to the temples. Direction from chin to crown is +Y.
edge=[(0,-110,1950),(44,-95,1913),(72,-64,1871),(84,-23,1850),(95,17,1834),(103,52,1826),(106,92,1824),(99,128,1821),(84,168,1830),(51,195,1833),(0,208,1840)]
R=[]
for j in range(20):
    h=abs(j-5)
    if h>10:h=20-h
    x,y,z=edge[h];x*=np.sign((j+5)%20-10)
    l=vert((x,y,z),blend('head','jaw',[.85,.55,.25,0][min(h,3)]));R.append(l)
    paint(l,'bib',336+.31*x,31+(.17*(1950-z)),abs(x/102)**4)
    paint(l,'back',1438+.32*x,60-13*abs(y/200),abs(x/102)**4)
band(T[-1],R,('bib','back'),list(range(12,18)))
# front of face, local planes of orbital hollows and cheeks modelled into the grid
rows=[
# study-y, centre-y, centre-z, width, cheek depth, nose
(732,-110,1950,0,0,0),
(666,-95,1944,45,1938,0),
(585,-70,1932,65,1915,2),
(552,-59,1936,69,1912,2),
(488,-38,1928,72,1914,4),
(451,-25,1923,75,1916,16),
(414,-13,1924,77,1916,24),
(341,11,1914,79,1906,21),
(277,31,1918,80,1920,10),
(190,62,1922,84,1911,0),
(109,90,1914,83,1905,0),
(55,117,1905,82,1899,0),
(20,153,1885,70,1879,0),
(10,178,1864,49,1861,0)]
patch=[]
for i,(pix,y,z,w,c,n) in enumerate(rows):
    row=[]
    if i==11:continue
    if i==0:row=[R[5]];paint(R[5],'face',440,731)
    else:
        for j in range(-5,6):
            if i in (1,13) and abs(j) in (1,4):continue
            u=j/5;ux=[0,.14,.295,.55,.83,1][abs(j)]*np.sign(j)
            xx=w*ux
            zz=z+(c-z)*min(1,abs(ux)*1.86)+n*[1,.58,.03,0,0,0][abs(j)]
            zz-=[0,10,17,21,24,23,21,17,21,17,13,9,8,5][i]*abs(ux)**4
            yy=y+abs(ux)**2*[0,7,10,10,10,9,8,7,6,4,2,0,-6,-8][i]
            l=vert((xx,yy,zz),blend('head','jaw',[0,.84,.72,.05,0][min(i,4)]));row.append(l)
            paint(l,'face',439+ux*(w*2.82),pix,abs(ux)**8*.3)
        if i>1:join('face',patch[-1],row)
        else:
            for a,b in zip(row,row[1:]):face('face',R[5],a,b)
    patch.append(row)
for s,k in sides:
    key='temple'+k
    a=[R[(5+s*j)%20] for j in range(1,11)]
    b=[r[0 if s<0 else -1] for r in patch[1:]]
    for i,l in enumerate(a):paint(l,key,440+s*[132,200,232,274,314,332,326,293,200,135][i],[723,672,555,502,467,277,170,64,44,35][i],1 if i in (0,3,4,5,7,8) else .45)
    for l in b:maps[key][l]=maps['face'][l]
    face(key,R[5],a[0],b[0]);maps[key][R[5]]=maps['face'][R[5]]
    for j in range(1,3):face(key,a[0],b[j-1],b[j])
    join(key,a[:2],b[2:4])
    face(key,a[1],b[3],b[4])
    join(key,a[1:9],b[4:])
    face(key,a[8],a[9],b[-1])
for a,b in zip(patch[-1],patch[-1][1:]):face('face',R[15],a,b)
paint(R[15],'face',438,4)
print('with face',len(V))
# Swept hair mass integrated into the occiput
prev=T[18][12:19]+R[18:11:-1]
for j,l in enumerate(prev):
    for n in ('mane','lining'):
        x0,y0,z0=V[l]*1000
        paint(l,n,1438+.47*x0,54+abs(x0)*.35,0)
for i,(z,w,y,d,px,ww) in enumerate([(1762,113,221,45,87,46),(1670,132,209,62,130,53),(1530,145,239,71,188,59),(1370,148,253,78,251,55),(1252,123,237,62,300,43),(1142,97,239,50,349,34),(1050,78,252,38,373,25)]):
    row=[]
    for j in range(14):
        t=pi*j/7;u=cos(t);h=sin(t)
        xx=w*u+sin(j*2.3+i*.85)*[4,10,11,17,19,10,7][i]+max(0,i-3)*6
        yy=y-d*h+(11 if i<5 else 3)*sin(4.4*j+.7*i)
        zz=z
        if i==0:zz-=24;zz+=64*max(0,-h)
        if i>=4:zz+=([7,-53,32,-55,6,39,-41,51,28,-78,31,-28,43,-48][j]+78*u*u)*[.19,.45,.84][i-4]
        wt=blend('head','hair1',sigmoid((1808-z)/158)) if i<3 else blend('hair1','hair2',sigmoid((1550-z)/231))
        l=vert((xx,yy,zz),wt);row.append(l)
        for n in ('mane','lining'):
            paint(l,n,1437+ww*(.83*u+.17*(1-2*min(j,14-j)/7)),px-(zz-z)*.29,1-min(j,abs(j-7),14-j)*.65)
    band(prev,row,('lining','mane'))
    prev=row
for j in range(1,7):
    quad=list(dict.fromkeys([prev[j-1],prev[j],prev[-j],prev[1-j]]))
    face('hairtip',*quad)
face('hairtip',prev[6],prev[7],prev[8])
for i,p in enumerate(V):
    if 'fingersL' in W[i] or 'fingersR' in W[i]:p[2]=max(0.,p[2])
print('total',len(V),'polygons',len(F))
# Tangential relaxation of the tightest edges at the lips, brow and armpits
edges=sorted({tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])})
near=[(a,b) for a,b in edges if np.linalg.norm(V[b]-V[a])<.029]
for it in range(64):
    for a,b in near:
        delta=V[b]-V[a]
        d=np.linalg.norm(delta)
        if d<.01245:
            move=delta*(.01245-d)*.47/d
            V[a]-=move;V[b]+=move
# Weight diffusion follows surface rings, confined to the axilla, elbow and hem.
graph=defaultdict(list)
for a,b in edges:
    graph[a].append(b);graph[b].append(a)
for i in range(len(V)):
    if i<40:
        x,y,z=V[i]
        k='L' if x>=0 else 'R'
        alpha=W[i].get('leg'+k,0)
        W[i]['leg'+k]=alpha*(.46 if i<20 else .83)
        W[i]['shin'+k]=alpha*(.54 if i<20 else .17)
    if 381<=i<601:
        j=(i-381)%110
        k='L' if i<491 else 'R'
        if j<40:W[i]=blend('leg'+k,'shin'+k,[.59,.68,.8,1][j//10])
for n in range(14):
    old=W.copy()
    for i,(x,y,z) in enumerate(V):
        if .09<abs(x)<.42 and 1.29<z<1.65:ratio=.52
        elif .99<z<1.18 and abs(x)>.3 and n<4:ratio=.42
        else:continue
        if not graph[i]:continue
        w=defaultdict(float)
        for j in graph[i]:
            for b,t in old[j].items():w[b]+=t*ratio/len(graph[i])
        for b,t in old[i].items():w[b]+=t*(1-ratio)
        a=sorted(w.items(),key=lambda t:-t[1])[:4]
        W[i]={b:t/sum(q for _,q in a) for b,t in a if t>1e-7}
# Ease the bias-cut shoulder ridge into the upper arm.
for n in range(5):
    previous=V.copy()
    for i in range(601,901):
        h=(i-601)%150
        if h>=40:continue
        w=.34 if h<30 else .17
        V[i]=(1-w)*V[i]+w*np.mean([previous[j] for j in graph[i]],axis=0)
for j in range(20):
    if abs(V[j][0])>.25:
        V[j][2]=min(.458,V[j][2])
    if j in (12,13,17,18):
        V[j][1]+=.024
        V[j][2]=max(.44,V[j][2])
    if j in (12,13,17,18):
        k='L' if j<15 else 'R'
        W[j]=blend('leg'+k,'shin'+k,.55) if j in (12,18) else {'leg'+k:.35,'shin'+k:.37,'skirtB':.28}
    if abs(V[20+j][0])>.26:
        k='L' if V[j][0]>0 else 'R'
        W[20+j]=blend('leg'+k,'shin'+k,.335)
# keep enough cloth off the back of the neck when it comes forward
for j in (3,4):
    V[-98+j][1]+=.019
    V[-84+j][1]+=.019
V[-6][2]+=.008
V[17][2]-=.048
V[37][2]+=.041
# Space out the two small diagonals at the cheekbones after triangulation.
for p in V:
    if abs(abs(p[0])-.05727)<.0001 and abs(p[1]+.052111)<.0001:
        p[1]+=.0016
# Ease the inside of the elbow under full compression.
for s,b in [(1,651),(-1,801)]:
    for j in (0,1,11,21,22):
        V[b+j]+=np.array((s*.009,.006,0))
# Roll the two high corners of the sling into the waist tie.
for j in [1,9]:
    for i in [3,4,5]:
        k=i*20+j
        V[k][0]*=.94
        V[k][2]+=.032
        V[k][1]-=.034
        u,v,e,l=maps['bib'][k]
        maps['bib'][k]=(336+(u-336)*.82,v,e,l)
for j in [0,10]:
    for i in [3,4,5]:
        k=i*20+j
        V[k][2]+=.044
        V[k][0]*=.954
        u,v,e,l=maps['bib'][k]
        maps['bib'][k]=(336+(u-336)*.918,v,e,l)
# Tension from each knot continues into the skirt side seam.
for j in (1,9):
    for i in range(3,6):
        p=V[T[i][j]]
        p[0]=np.sign(p[0])*[.218,.214,.203][i-3]
        p[2]+=.022*(5-i)
