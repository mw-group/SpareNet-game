"""Tide court / one continuous subdivision-style cage, dimensions in mm."""
import bpy, os, math, sys, json, struct, bmesh
import numpy as np
from math import pi, sin, cos, exp, sqrt, radians,atan2
from mathutils import Vector,Matrix
from collections import Counter,defaultdict
TAU=pi*2
verts=[]; groups=[]; faces=[]; uv=[]; tags=[]; field=[]
def v(x,y,z,w):
    verts.append(np.array([x,y,z],float))
    groups.append({k:f for k,f in w.items() if f>1e-6})
    return len(verts)-1
def blend(a,b,t):
    t=max(0,min(1,t))
    return {a:1-t,b:t}
def smooth(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
def tri(ids,tag,st,p):
    faces.append(tuple(ids));tags.append(tag);uv.append(st);field.append(p)
def strip(rows,tag,box,dy=None,offset=0,skip=lambda j,i:False):
    n=len(rows[0]);x,y,w,h=box
    if dy is None:dy=list(range(len(rows)))
    for j,(r,s) in enumerate(zip(rows,rows[1:])):
        assert len(r)==len(s)==n
        for k in range(n):
            i=(k+offset)%n;a=(i+1)%n
            if skip(j,i):continue
            q=[r[i],r[a],s[a],s[i]]
            pts=[(k,j),(k+1,j),(k+1,j+1),(k,j+1)]
            def d(a,b):return sum((verts[q[a]]-verts[q[b]])**2)
            for ix in ([(0,1,2),(2,3,0)] if d(0,2)<=d(1,3) and not (tag.startswith("arm") and j<=1) else [(1,2,3),(3,0,1)]):
                tri([q[t] for t in ix],tag,[(x+w*pts[t][0]/n,y+h*dy[pts[t][1]]/dy[-1]) for t in ix],[(pts[t][0]+offset,pts[t][1]) for t in ix])
def cap(r,tag,pt,c,w,idx):
    mid=v(*c,w);n=len(r);x,y,rx,ry=pt
    for i in range(n):
        tri([r[i],r[(i+1)%n],mid],tag,[(x+rx*sin(k*TAU/n),y-ry*cos(k*TAU/n)) for k in (i,i+1)]+[(x,y)],[(i,idx),(i+1,idx),(i+.5,idx+.7)])
def hole(rows,col,j,width,height):
    n=len(rows[0])
    return [rows[b][a%n] for a,b in ([(col+i,j) for i in range(width)]+[(col+width,j+i) for i in range(height)]+[(col+width-i,j+height) for i in range(width)]+[(col,j+height-i) for i in range(height)])]
def rot(arr,k):return arr[k:]+arr[:k]
def attach(root,r):
    return min([rot(l,i) for l in [root,root[::-1]] for i in range(len(l))],key=lambda l:sum(np.linalg.norm(verts[a]-verts[b]) for a,b in zip(l,r)))
def side(s):return 'R' if s>0 else 'L'
def trunk():
    # Hem and rib binding, then armholes bounded by rings 16..18
    rows=[]
    specs=[
    (697,185,110,121),(750,184,107,124),(803,172,99,113),(853,151,90,97),
    (858,161,101,108),(870,160,101,106),(893,155,96,102),
    (901,146,90,96),(924,143,91,99),(946,132,84,89),(962,136,87,91),(983,129,85,87),
    (1044,145,100,99),(1051,151,108,105),(1080,159,122,111),
    (1092,157,127,108),(1134,167,134,111),(1198,186,121,100),(1261,200,92,88),
    (1286,142,81,74),(1306,86,70,69),(1316,75,67,64),(1321,60,59,58),(1351,57,56,58)]
    for j,(z,rx,front,back) in enumerate(specs):
        r=[]
        for i in range(20):
            t=TAU*i/20;u=sin(t);f=cos(t);a=abs(u);sg=1 if u>0 else -1
            x=u*rx;y=-f*(front if f>0 else back);h=z
            if j<=3:
                h+=10*a-5 if j==0 else 0
                y*=1+.09*a
                if f<0:y+=9*sin(a*pi*1.3)*sin(pi*(j+.4)/3.5)
            if 3<=j<=7:h+=5*a-5*f+2*sin(3*t)
            if 8<=j<=11:
                h+=(.5+.5*abs(f))*(10*sin(t*2+j*.55)+4*sin(t*3))
                y+=4*sin(4*t+1.4*j)
            if 12<=j<=15:h-=7*a
            if 14<=j<=17 and f>0:y+=7*exp(-(x/43)**2)
            if j==16:
                if a>.8:h-=17*max(0,(a-.8)/.2)
                if abs(i-5)==1 or abs(i-15)==1:y*=1.42
            if j==17:
                y*=1+.24*a*a
            if j==18:
                h+=6*a
                y*=1+.49*a*a
                if a>.97:h+=3
            if j==19:h+=12*a; y*=1+.21*a
            if j>=20:h-=11*f
            wt=blend('hips','chest',smooth((z-804)/230))
            if j<=2:wt=blend('hips','leg'+side(sg),[.59,.28,.10][j]*smooth(a*1.85))
            if j>=21:wt=blend('chest','head',[.08,.26,.73][j-21])
            if 16<=j<=19:
                wt=blend('chest','arm'+side(sg),smooth((abs(x)-100)/106)*[.64,.60,.64,.42][j-16])
            r.append(v(x,y,h,wt))
        rows.append(r)
    strip(rows,'body',(8,346,482,334),[0,50,103,153,164,176,199,211,234,256,272,293,354,365,394,406,448,512,575,606,626,636,647,677],5,lambda j,i:16<=j<18 and 3<=i%10<7)
    crotch=[v(0,y,z,{'hips':.58,'legR':.21,'legL':.21}) for y,z in [(58,663),(0,655),(-55,664)]]
    for sg in [1,-1]:
        leg(sg,[rows[0][(i*sg)%20] for i in range(11)]+crotch)
        arm(sg,hole(rows,3 if sg>0 else 13,16,4,2))
    head(rows[-1])
def leg(sg,root):
    sn=side(sg)
    # flare, rolled hem, thigh, kneecap, calf, ankle and bare foot
    specs=[(652,99,91,103,5),(600,106,93,101,3),(531,115,98,101,1),(512,117,99,100,2),
        (503,117,98,99,3),(506,116,76,78,0),(485,115,70,71,-1),(451,113,59,65,-5),
        (424,112,57,64,-7),(400,113,56,57,0),(368,116,60,64,8),(320,122,63,65,14),
        (276,124,61,63,14),(219,126,49,51,11),(161,127,37,40,5),(114,128,36,37,3),
        (88,128,40,48,0),(64,129,46,79,-21),(47,130,53,110,-48),(33,130,57,117,-53),
        (13,130,57,117,-53),(1,130,52,109,-53)]
    rows=[root]
    for j,(z,cx,rx,ry,cy) in enumerate(specs,1):
        r=[]
        for i in range(14):
            t=(i-1.5)*TAU/14;u=sin(t);f=cos(t)
            h=z;y=cy-ry*f;x=cx+rx*u
            if j<=6:
                h+=4*u+3*cos(t*3+.6*sg)
                y+=4*sin(t*4+sg*.3+j*.6)
                x+=2*cos(t*3+j*.5)
            if 7<=j<=12:
                y-=3*max(f,0)**6
                x+=(-2 if u<0 else 1)*sin((j-7)*.9)*f*f
            if j>=17:
                # hand-shaped ball of foot, inside arch, little toe shelf
                if j>=19:
                    toe=[(-46,-131),(-29,-166),(-4,-170),(22,-162),(43,-143),(56,-103),(51,-60),(39,-13),(39,25),(24,50),(0,60),(-26,52),(-37,22),(-41,-53)]
                    dx,y=toe[(i+0)%14]
                    if j==19:
                        y=(y-20)*.94+20;dx*=.94
                        h+=min(10,(y+170)*.052)-8*max(0,-y-100)/70
                    if j==22:
                        y=(y+52)*.93-52;dx*=.92;h=0 if i in [0,1,2,3,4,5,8,9,10,11,12] else 4
                    if j==20:h-=5*max(0,-y-100)/70
                    x=cx+dx
                x-=y*.145
            wt=blend('leg'+sn,'shin'+sn,smooth((487-z)/134))
            if j<=2:wt=blend('hips','leg'+sn,.83 if j==1 else .975)
            r.append(v(sg*x,y,h,wt))
        rows.append(r)
    rows.pop(13)
    strip(rows,'leg'+sn,(8 if sg>0 else 308,692,288,324),[0,57,109,178,197,206,226,247,281,308,332,364,412,513,571,618,647,685,738,759,779,794],12)
    cap(rows[-1],'sole'+sn,(666 if sg>0 else 785,936,47,77),(sg*136,-48,4),{'shin'+sn:1},22)
def arm(sg,root):
    sn=side(sg)
    specs=[(1218,203,58,68,0,20),(1173,214,55,62,0,15),(1134,227,53,57,0,7),
        (1092,237,53,54,-3,5),(1030,247,45,45,-2,3),(995,251,42,43,0,2),
        (975,254,42,45,1,1),(950,258,45,45,-2,3),(914,264,48,48,-3,5),
        (872,272,44,42,-3,6),(806,284,34,34,-1,6),(796,286,41,42,-1,7),
        (783,288,42,43,-1,7),(741,294,40,40,-2,7),(731,295,39,40,-2,7),(726,295,30,32,-3,5),
        (708,297,29,32,-4,5),(683,298,33,47,-8,4),(658,301,32,50,-7,3),(632,303,26,49,-5,0)]
    rows=[]
    for j,(z,cx,rx,ry,cy,tilt) in enumerate(specs,1):
        r=[]
        for i in range(12):
            t=i*TAU/12;u=sin(t);f=cos(t)
            h=z+tilt*u;dx=rx*u;dy=-ry*f
            if j==1:
                h+=3*abs(u)
                if u<-.7:dx+=4
            if j==2 and u<0:dx-=4*u
            if j in [3,4,5]:dy-=4*max(0,f)**4
            if j==20:
                dx=[0,16,22,23,21,14,0,-15,-22,-24,-23,-17][i]
                dy=[-52,-49,-23,2,26,47,50,47,26,2,-23,-49][i]
                h+=[0,0,-3,-4,0,9,9,9,0,-4,-3,0][i]
            a=.36*smooth((j-12)/6)
            x=cx+dx*cos(a)+dy*sin(a);y=cy-dx*sin(a)+dy*cos(a)
            wt=blend('arm'+sn,'fore'+sn,smooth((1046-z)/126))
            if j<4:wt=blend('chest','arm'+sn,[.71+.17*u,.91+.08*u,.99][j-1])
            if j>=13:wt=blend('fore'+sn,'hand'+sn,smooth((759-z)/91))
            r.append(v(sg*x,y,h,wt))
        rows.append(r)
    rows.insert(0,rot(attach(root,rows[0]),1))
    rows.pop(5)
    strip(rows,'arm'+sn,(502 if sg>0 else 714,346,200,334),[0,51,89,133,175,272,292,317,353,395,461,474,487,529,539,549,567,592,617,643],9,lambda j,i:j>=16 and j<18 and i in (0,11))
    fingers(sg,rows)
def fingers(sg,rows):
    sn=side(sg);wt={'hand'+sn:1}
    palm=rows[-1]
    webs=[palm[0]]+[v(*((verts[palm[i]]+verts[palm[12-i]])/2+[0,0,5]),wt) for i in range(2,5)]+[palm[6]]
    def loc(x,y,z):
        return np.array([sg*(303+x*cos(.36)+y*sin(.36)),-5-x*sin(.36)+y*cos(.36),z])
    for k in range(5):
        if k<4:
            root=[palm[k+1],palm[k+2],webs[k+1],palm[10-k],palm[11-k],webs[k]]
            mid=[-36,-10.5,14,37][k];ln=[77,85,79,63][k]
            rowsf=[]
            for j,(frac,rx,ry,curl) in enumerate([(.22,14,11,1),(.57,12,10.9,0),(.97,9,8,-10)]):
                r=[]
                for i in range(6):
                    t=(i+.5)*TAU/6
                    r.append(v(*loc(rx*sin(t)+curl+.08*frac*ln,mid+frac*(k-1.5)*4-ry*cos(t),[631,629,632,638][k]-frac*ln-2*sin(t)),wt))
                rowsf.append(r)
            end=loc(-7,mid+(k-1.5)*4,[631,629,632,638][k]-ln-5)
        else:
            root=hole(rows,11,16,2,2)
            rowsf=[]
            for x,y,z,rx,ry in [(-7,-63,674,17,13),(-14,-81,657,16,14),(-21,-91,631,15,14),(-25,-92,610,13,12),(-26,-92,601,9,8)]:
                rowsf.append([v(*loc(x+rx*sin(i*pi/4),y-ry*cos(i*pi/4)*(.34 if z>670 else .86),z+ry*cos(i*pi/4)*(.95 if z>670 else .50)),wt) for i in range(8)])
            root=attach(root,rowsf[0]);end=loc(-27,-92,598)
        tag='digit'+sn+str(k)
        strip([root]+rowsf,tag,(608+k*78,692+(0 if sg>0 else 63),66,49))
        cap(rowsf[-1],tag,(939+k%2*29,392+32*(k//2)+(0 if sg>0 else 99),9,9),end,wt,len(rowsf))
def head(neck):
    # densely spaced meridians at the glabella, wings of the nose and lips
    specs=[(1354,70,107,67),(1363,85,139,87),(1377,105,148,109),
        (1395,121,149,125),(1409,130,155,137),(1421,135,151,144),
        (1437,141,158,152),(1448,145,154,157),(1465,151,152,165),
        (1477,153,153,169),(1488,154,152,171),(1503,155,151,174),
        (1531,156,152,177),(1558,157,154,175),(1581,158,158,172),
        (1607,158,158,164),(1642,153,148,151),(1674,140,131,133),
        (1701,118,102,112),(1722,84,66,87),(1734,45,30,45)]
    rows=[];wt={'head':1}
    for j,(z,rx,front,back) in enumerate(specs):
        r=[]
        for i in range(24):
            a=min(i,24-i)
            f=smooth((j-12)/6)
            t=radians((1-f)*[0,6,13,22,33,46,61,76,92,113,135,157,180][a]+f*15*a)*(1 if i<=12 else -1)
            x=rx*sin(t);co=cos(t)
            y=-front*co**.79 if co>0 else back*(-co)**.94
            h=z
            if j<=7:
                h+=((1-co)/2)**.7*[28,29,25,19,13,10,7,4][j]
                if j<5:h+=abs(sin(t))*[12,13,12,8,3][j]
            if co>0:
                # smile corners and lower lip, rounded cheek plane
                cheek=exp(-((abs(x)-81)/38)**2)
                if 4<=j<=8:y+=cheek*[0,6,7,1,-6][j-4]
                y-=cheek*8*exp(-((z-1490)/26)**2)
                if 3<=j<=7:
                    y+=6*exp(-((abs(x)-60)/17)**2)*exp(-((z-1431)/16)**2)
                    h+=8*min(1,(x/54)**2)*co
                if 8<=j<=13:
                    y-=[[16,14,5],[35,30,8],[31,25,4],[15,9,0],[4,2,0],[0,0,0]][j-8][min(2,a)]*(a<=2)
                if 11<=j<=14:
                    y-=exp(-((abs(x)-68)/34)**2)*[0,7,1,4][j-11]
            if 7<=a<=9 and 7<=j<=11:
                # compress perimeter onto the concha instead of spanning the temple
                y=.20*y+.80*((a-8)*22-17)
                h=1480+(h-1480)*1.12
                x=math.copysign(rx*(.98-.031*(a-8)**2),x)
            if a>=6 and j>=7:
                x*=1+.051*smooth((j-7)/3)*smooth((a-5)/2)
                y+=6*smooth((j-7)/4)
            if j>=18:y+=4
            if j>=11:
                s=smooth((j-11)/4)
                x*=1+.085*smooth((a-5)/2)*s
                if a>5:y+=6*math.cos(j*1.23+sin(t)*2)*s
            if 15<=j<=18 and co>.35:
                h-=11*math.exp(-((x-29)/44)**2)*smooth((j-14)/1.5)
                y+=5*exp(-((z-1650)/43)**2)
            r.append(v(x,y,h,wt))
        rows.append(r)
    # connect the neck and jaw without a pole
    i=j=0
    while i<20 or j<24:
        q=[neck[i%20],rows[0][j%24]]
        p=[(i/20,0),(j/24,1)]
        if (i+1)/20 < (j+1)/24:
            i+=1;q.append(neck[i%20]);p.append((i/20,0))
        else:
            j+=1;q.append(rows[0][j%24]);p.append((j/24,1))
        tri(q,'neck',[(608+a*400,815+b*26) for a,b in p],p)
    def cut(j,i):
        return ((7<=i<9 or 15<=i<17) and 7<=j<11) or (11<=i<13 and 13<=j<17) or ((i>=22 or i<1 or 2<=i<5) and 16<=j<18)
    strip(rows,'head',(8,8,642,326),[0,12,28,45,59,71,87,98,115,127,138,153,181,208,231,257,292,324,353,386,421],12,cut)
    cap(rows[-1],'crown',(914,959,40,40),(0,9,1739),wt,20)
    for sg in [1,-1]:
        root=hole(rows,7 if sg>0 else 15,7,2,4)
        rs=[]
        for x,y,z,rad,ht in [(172,-14,1483,29,40),(179,-23,1485,25,37),(181,-29,1486,18,27),(175,-24,1486,11,17)]:
            r=[]
            for k in range(12):
                t=k*TAU/12;u=sin(t);co=cos(t)
                r.append(v(sg*(x+rad*.68*u+ht*co*.28),y+rad*.77*u,z+ht*co,wt))
            rs.append(r)
        strip([attach(root,rs[0])]+rs,'ear'+side(sg),(927,580+(sg<0)*56,89,44))
        cap(rs[-1],'ear'+side(sg),(1001,402+(sg<0)*40,11,13),(sg*170,-19,1487),wt,4)
        lock(sg,hole(rows,2 if sg>0 else 22,16,3,2))
    tail(hole(rows,11,13,2,4))
def lock(sg,root):
    # Front crest runs down over the temple into a flipped tip.
    spec=([(-4,-153,1683,45,41,-22,0),(-7,-172,1697,53,43,-15,22),(-21,-189,1705,59,41,5,54),
        (-43,-201,1693,60,41,29,78),(-65,-203,1668,59,41,51,97),(-85,-199,1635,55,43,54,108),
        (-106,-189,1604,53,42,46,118),(-128,-166,1585,48,39,29,127),(-152,-140,1579,41,35,6,131),
        (-175,-114,1583,30,29,-18,134),(-188,-92,1587,18,21,-36,134),(-196,-80,1598,10,11,-55,134)]
        if sg<0 else [(81,-123,1684,41,36,-15,7),(77,-149,1694,48,35,-9,20),(84,-170,1690,49,38,17,44),
        (102,-185,1669,50,36,43,76),(121,-181,1639,48,37,57,105),(138,-169,1602,46,35,58,119),
        (157,-146,1574,42,34,41,129),(172,-120,1560,34,32,16,134),(188,-96,1558,24,24,-6,138),
        (194,-75,1562,14,17,-31,140),(199,-64,1570,10,11,-58,141)])
    rows=[];wt={'head':1}
    for j,(x,y,z,r,d,deg,az) in enumerate(spec):
        a=radians(deg);b=radians(az);r0=[]
        for k in range(10):
            t=k*TAU/10;u=sin(t);c=cos(t)
            r0.append(v(x+sg*(sin(a)*u*r*sin(b)-c*d*cos(b)),y-c*d*sin(b)-sin(a)*u*r*cos(b),z+cos(a)*u*r,wt))
        rows.append(r0)
    for iteration in range(6):
        edits={}
        for j in range(5):
            for i in (4,5,6,7,8):
                vi=rows[j][i]
                nb=[(rows[j-1] if j else attach(root,rows[0]))[i],rows[j+1][i],rows[j][i-1],rows[j][i+1]]
                edits[vi]=.38*verts[vi]+.62*np.average([verts[n] for n in nb],axis=0,weights=[4,4,1,1])
        for i,val in edits.items():verts[i]=val
    strip([attach(root,rows[0])]+rows,'lock'+side(sg),(860,8+(sg<0)*169,156,157),offset=5)
    cap(rows[-1],'lock'+side(sg),(996,495+(sg<0)*29,8,8),(x+sg*4,y+3,z+6),wt,len(rows))
def tail(root):
    specs=[(0,175,1620,45,44,40,.03),(0,188,1629,54,51,42,.10),(0,205,1643,53,51,40,.26),
        (0,214,1649,47,47,38,.47),(-3,235,1660,64,63,28,.70),(-9,261,1660,79,78,4,.87),
        (-13,289,1644,88,86,-27,1),(-14,311,1612,92,90,-55,1),(-8,325,1565,92,85,-80,1),
        (5,328,1514,82,75,-98,1),(16,319,1466,68,63,-107,1),(22,305,1420,55,52,-106,1),
        (22,300,1380,44,42,-89,1),(14,307,1347,37,34,-60,1),(2,325,1326,31,27,-25,1),
        (-12,348,1320,22,20,2,1),(-23,371,1326,13,13,29,1),(-29,385,1337,10,10,48,1)]
    rows=[]
    for j,(x,y,z,rx,rd,deg,w) in enumerate(specs):
        a=radians(deg);r=[]
        for k in range(12):
            t=k*TAU/12;u=sin(t);c=cos(t)
            f=1+(.04*cos(5*t-j*.27) if j>3 else 0)
            r.append(v(x+rx*u*f,y-rd*c*sin(a)*f,z+rd*c*cos(a)*f,blend('head','tail',w)))
        rows.append(r)
    strip([attach(root,rows[0])]+rows,'tail',(662,8,186,326),[0,19,32,52,63,89,126,164,205,254,305,355,403,444,482,510,536,560,579],offset=6)
    cap(rows[-1],'tail',(994,555,8,8),(-31,392,1346),{'tail':1},18)
def refine_skin(i,nb):
    x,y,z=verts[i];a=abs(x);sn=side(x);w=groups[i]
    def sat(t):return max(0,min(1,t))
    def cross(t):return .45*smooth(t)+.55*sat(t)
    if 'arm'+sn in w or 'fore'+sn in w:
        if 810<z<=1110:
            r=65+112*smooth((45-y)/83)
            f=cross(.5+(982-z)/(r*2))
            w=blend('arm'+sn,'fore'+sn,f)
    elif 'leg'+sn in w or 'shin'+sn in w or (610<z<855 and a<210):
        if 500<z<865:
            f=cross(.5+(740-z)/270)
            D=smooth((x+86)/172)

            if z<692 and x!=0:D=1 if x>0 else 0
            g=smooth((z-804)/230)
            w={'hips':1-f-g,'legR':D*f,'legL':(1-D)*f,'chest':g}
        if 245<z<=610:
            r=63+126*smooth((y+48)/121)
            f=cross(.5+(420-z)/(r*2))
            w['shin'+sn]=f;w['leg'+sn]=1-f-sum(ww for b,ww in w.items() if b not in ['shin'+sn,'leg'+sn])
    elif z>1285 and z<1364 and a<80 and 'tail' not in w and y<93:
        w=blend('chest','head',cross((z-1255)/142))
    groups[i]={k:val for k,val in w.items() if val>1e-7}
def make_mesh(e):
    trunk()
    adj=defaultdict(set)
    for f in faces:
        for i in f:adj[i].update(set(f)-{i})
    for face,tag,st in zip(faces,tags,field):
        if tag.startswith('arm'):
            for i,(u,j) in zip(face,st):
                k=(int(u)+1)%12 if j==0 else int(u)%12
                if j==0:
                    a=math.cos((k-3)*TAU/12)
                    sg=1 if tag=='armR' else -1
                    verts[i]=np.array([sg*(149+10*a), (71 if k<3 or k>9 else 67)*sin((k-3)*TAU/12),1221+64*a])
                if j==1:
                    sg=1 if tag=='armR' else -1
                    a=math.cos((k-3.64)*TAU/12)
                    verts[i]=np.array([sg*(186+6*a), 70*sin((k-3.64)*TAU/12),1216+66*a])
                if j==2:
                    sg=1 if tag=='armR' else -1
                    a=math.cos((k-3.42)*TAU/12)
                    verts[i]=np.array([sg*(222+29*a), 61*sin((k-3.42)*TAU/12),1177+39*a])
    for it in range(3):
        edits={}
        for i,nb in adj.items():
            x,y,z=verts[i];a=abs(x);f=0
            if 1070<z<1305:
                f=.17*smooth((a-115)/75)*smooth((z-1090)/93)
                if a>165 and z>=1240:f=.14
            if z>1350 and z<1500 and y<-110 and a<50:
                f=.23*smooth((1500-z)/20)
            if z>1350 and z<1450 and y>-120:f=.32
            if 1430<z<1530 and a>145 and y>-50:f=.28
            if .0<z<92 and z>12:f=.17
            if 218<z<362 and a<193:f=.067
            if 638<z<730 and a>240:f=.13
            if f>0:edits[i]=(1-f)*verts[i]+f*np.mean([verts[k] for k in nb],axis=0)
        for i,val in edits.items():verts[i]=val
    for i,nb in adj.items():refine_skin(i,nb)
    # Ring spacing and gradients fitted against raised and rotated poses.
    shoulder={i:j for face,tag,st in zip(faces,tags,field) if tag.startswith('arm') for i,(u,j) in zip(face,st) if j<=3}
    for i,j in shoulder.items():
        x,y,z=verts[i];sn=side(x)
        if j==1:verts[i][0]=math.copysign(176+19*smooth((z-1170)/95),x);verts[i][2]+=1
        if j==2:verts[i][0]=math.copysign(max(abs(x),184),x)

    # continue surface curvature from deltoid into upper arm
    for i,j in shoulder.items():
        x,y,z=verts[i]
        if j==1:
            verts[i][2]+=5*smooth((z-1220)/41)
        if j==2:
            verts[i][2]-=2*smooth((z-1180)/41)
        if j==3:
            verts[i][2]-=16*smooth((213-abs(x))/45)
            verts[i][0]+=math.copysign(5*smooth((211-abs(x))/44),x)
        if j==1:
            verts[i][2]+=4*smooth((z-1220)/50)
    for it in range(2):
        edits={}
        for i,j in shoulder.items():
            x,y,z=verts[i]
            if j>2:continue
            f=.16+.18*smooth((abs(x)-156)/61)
            edits[i]=(1-f)*verts[i]+f*np.mean([verts[k] for k in adj[i]],axis=0)
        for i,val in edits.items():verts[i]=val
    grad=[
        [0.412389, 0.398747, 0.136641, 0.136417, 0.128686, 0.119181, 0.111247, 0.222639, 0.353006, 0.307494, 0.327491, 0.378909],
        [0.530184, 0.669287, 0.855176, 0.958339, 0.955841, 0.905565, 0.879658, 0.878743, 0.888216, 0.855659, 0.659654, 0.560895],
        [0.760807, 0.847448, 0.920794, 0.996, 0.911549, 0.891653, 0.87431, 0.847554, 0.810446, 0.77748, 0.821457, 0.794103],
        [.982]*12]
    for face,tag,st in zip(faces,tags,field):
        if tag.startswith('arm'):
            for i,(u,j) in zip(face,st):
                if j<=3:groups[i]=blend('chest',tag,grad[j][int(u)%12])
    # Outer deltoid clearance through the spike windup
    relief={i:u%12 for face,tag,st in zip(faces,tags,field) if tag.startswith('arm') for i,(u,j) in zip(face,st) if j==2}
    for i,k in relief.items():
        x,y,z=verts[i]
        verts[i][0]+=math.copysign(9*math.exp(-min(k,12-k)**2/3),x)
    # The old soles floated slightly above zero. Keep the exact vertical span,
    # leaving the joint anchors in place and settling only the crown.
    from deliver import read,arr,src
    heights=arr(*read(src),0)[:,1]
    target=(max(heights)-min(heights))*1000
    for a in verts:
        if abs(a[0])>227 and a[2]<695:
            r=smooth((695-a[2])/101)
            a[0]+=math.copysign(8*r,a[0]);a[1]-=4*r
    top=max(a[2] for a in verts)
    for a in verts:
        a[2]+=max(0,a[2]-1690)/(top-1690)*(target-top)
    print("height" ,np.max(verts,axis=0))
    used=sorted(set(k for f in faces for k in f))
    print('triangles',len(faces),'vertices',len(used), Counter(tags))
    me=bpy.data.meshes.new('Tide')
    me.from_pydata(np.array(verts)*.001,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('bad edges',sum(not ed.is_manifold for ed in bm.edges))
    bm.to_mesh(me);bm.free()
    uvlay=me.uv_layers.new(name='Tide').data
    for i,p in enumerate(me.polygons):
        p.use_smooth=True
        for l in p.loop_indices:
            ix=faces[i].index(me.loops[l].vertex_index)
            a,b=uv[i][ix];uvlay[l].uv=a/1024,1-b/1024
    ob=e.obj;ob.data=me
    for i,w in enumerate(groups):
        for k,a in w.items():
            if k not in ob.vertex_groups:ob.vertex_groups.new(name=k)
            ob.vertex_groups[k].add([i],a,'REPLACE')
    me.update()
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons(verts,faces,all_triangles=True)
    bad=[(i,j) for i,j in tree.overlap(tree) if j>i and not set(faces[i])&set(faces[j])]
    print('BVH',len(bad),Counter((tags[i],tags[j]) for i,j in bad))
    if bad:raise ValueError('Rest mesh self-intersection')
    return me,tree
def main(e):
    me,tree=make_mesh(e)
    if "spacing" in e.args:
        import spacing
        spacing.check(me,tree)
        return
    if "test" in e.args:
        import testpose
        testpose.examine(e)
        return
    import paint
    im=paint.bake(e,me,tree,sys.modules[__name__])
    mat=bpy.data.materials['wax'];mat.use_nodes=True
    me.materials.append(mat)
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    e.emiss(mat,tex.outputs[0])
    import deliver
    deliver.finish(e,me)
