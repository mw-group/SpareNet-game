"""Hand-authored rings, branches and face loops. Dimensions in millimetres."""
from math import *
import numpy as np
from collections import defaultdict
P=[]; W=[]; F=[]; UV=[]; parts=[]
charts={}
team={'scarf','streamer','puff'}
def lerp(a,b,t):return a+(b-a)*t
def clamp(x):return min(1,max(0,x))
def blend(a,b,t):
    w=defaultdict(float)
    for d,k in [(a,1-clamp(t)),(b,clamp(t))]:
        for bone,x in ({d:1} if type(d)==str else d).items():w[bone]+=k*x
    return dict(sorted(((b,x) for b,x in w.items() if x>.0001),key=lambda r:-r[1])[:4])
def v(p,w='head'):
    P.append(np.array(p,float)); W.append(blend(w,w,0));return len(P)-1
def face(key,ids,uv):
    if len(set(ids))<3:return
    F.append(tuple(ids));parts.append(key);UV.append(np.array(uv,float))
def chart(key,w,h):
    charts[key]=(w,h)
def sheet(key,rings,steps=None,skip=None,open=False,off=0):
    n=len(rings[0])
    assert all(len(a)==n for a in rings),(key,list(map(len,rings)))
    if steps is None:steps=np.linspace(0,1,len(rings))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(n-open):
            k=(j+off)%n;l=(k+1)%n
            if skip and skip(i,k):continue
            u=j/(n-open);t=(j+1)/(n-open);f=steps[i];g=steps[i+1]
            face(key,[a[k],a[l],b[l],b[k]],[(u,f),(t,f),(t,g),(u,g)])
def endcap(key,ring,center,w,t=1,dh=.06,off=0):
    k=v(center,w);n=len(ring)
    for j in range(n):
        face(key,[ring[(j+off)%n],ring[(j+off+1)%n],k],[(j/n,t),((j+1)/n,t),((j+.5)/n,t+dh)])
def boundary(r,x1,x2,y1,y2):
    return ([r[y1][j%len(r[y1])] for j in range(x1,x2)]+[r[i][x2%len(r[i])] for i in range(y1,y2)]+
            [r[y2][j%len(r[y2])] for j in range(x2,x1,-1)]+[r[i][x1%len(r[i])] for i in range(y2,y1,-1)])
def align(loop,target):
    return min((b[k:]+b[:k] for b in [loop,loop[::-1]] for k in range(len(loop))),key=lambda t:sum(np.sum((P[i]-P[j])**2) for i,j in zip(t,target)))
def circle(n):
    return [(sin(tau*i/n),-cos(tau*i/n)) for i in range(n)]
def stitch(key,a,b): # transition between different loop densities
    n=len(a);m=len(b);i=j=0
    while i<n or j<m:
        A=(i+1)/n;B=(j+1)/m
        f=[a[i%n]];uv=[(i/n,0)]
        if A<B+1e-7:
            i+=1; f.append(a[i%n]);uv.append((i/n,0))
        if B<A+1e-7:
            f.append(b[(j+1)%m]);uv.append((B,1))
        f.append(b[j%m]);uv.append((j/m,1))
        if B<A+1e-7:j+=1
        face(key,f,uv)
def side(s):return '.L' if s==1 else '.R'
# The lower half of the face has separate loops around the lips, the nose bridge and both cheeks.
# z, radius, front, back
shape=[(681,165,153,147),(692,223,211,189),(704,264,247,217),(723,292,269,233),
 (752,311,284,245),(779,319,294,253),(804,322,298,259),(828,321,300,263),
 (851,317,299,266),(873,310,294,267),(893,304,289,268),(912,299,285,267),
 (933,296,283,266),(963,293,281,265),(990,289,276,260),(1015,284,269,253),
 (1040,276,260,245),(1065,266,247,232),(1092,252,229,214),(1119,232,206,193),
 (1143,207,182,170),(1164,175,151,141),(1182,135,114,108),(1194,86,72,68)]
frac=[0,.094,.19,.29,.395,.5,.61,.723,.828,.906,.959,.989,1]
# Muzzle contouring, from lower jaw up. Depth increases out of the face.
snout={
1: [(690,235),(690,234),(690,230),(690,219),(690,204)],
2: [(704,277),(704,275),(704,269),(704,254),(704,237)],
3: [(726,309),(726,307),(729,299),(738,281),(746,259),(741,244)],
4: [(751,320),(755,316),(762,308),(779,296),(795,280),(770,266)],
5: [(770,310),(772,307),(787,302),(815,297),(852,292),(829,274)],
6: [(818,351),(808,351),(810,343),(829,324),(855,298),(846,283)],
7: [(844,374),(832,370),(835,359),(852,339),(867,311),(859,289)],
8: [(856,397),(857,392),(859,366),(869,343),(880,313),(872,289)],
9: [(880,404),(879,400),(880,360),(885,330),(891,306),(887,281)],
10:[(899,395),(897,388),(897,342),(896,314),(899,292),(903,274)],
11:[(913,349),(912,345),(913,317),(912,296),(914,281),(915,269)],
12:[(934,310),(934,306),(934,296),(934,289),(934,280),(934,267)],
}
head=[]
for i,(z,rx,fr,bk) in enumerate(shape):
    loop=[]
    for j in range(-12,24):
        s=1 if j>=0 else -1; a=abs(j); h=z
        if j<=12:
            u=frac[a];x=s*rx*u;d=fr*sqrt(max(0,1-u*u))
            if i in snout and a<len(snout[i]):
                h,d=snout[i][a]
                if i in (8,9,10) and a==2:x=s*52
            if 12<=i<=16:
                d+=exp(-((abs(x)-120)/63)**2)*[0,11,7,-2,0][i-12]
            if 3<=i<=10 and a>=6:d+=exp(-((a-6)/2)**2)*7
            w='head'
            if i<=5:
                w=blend('head','jaw',clamp((190-abs(x))/104)*[.10,.26,.56,.8,.96,1][i])
            if 3<=i<=8:
                m=[0,.06,.26,.53,.87,.43,.13,0][min(a,7)]*[.18,.54,1,.96,.58,.18][i-3]
                w=blend(w,'mouth'+side(s),m)
            if 11<=i<=15:
                w=blend(w,'lid'+side(s),[0,.18,.686,1.,.86][i-11]*[0,.12,1,1,1,1,.92,.25,0][min(a,8)])
            if 11<=i<=15 and 2<=a<=6:
                t=clamp(1-((abs(x)-117)/77)**2)
                # bring the lid surface just under the lower rim on full blink
                d+=([-2,-3,7,18,10][i-11])*t
            if 16<=i<=20:
                w=blend(w,'brow'+side(s),[.0,.39,.97,.8,.34,.05][i-15]*[0,.22,.75,1,1,1,.92,.53,.1,0][min(a,9)])
            if a<=4 and i==6 and a==4:loop.append(head[5][j+12]);continue
        else:
            x=rx*cos((j-12)*pi/12);d=-bk*sin((j-12)*pi/12);w='head'
        if i<=4:
            w=blend(w,'neck',[.66,.52,.33,.18,.07][i]*(1-.64*clamp((-d*-1-220)/100)))
            h+=[6,11,9,5,2][i]
        loop.append(v((x,-d,h),w))
    head.append(loop)
chart('face',525,384);chart('nape',290,224)
heights=[0,24,52,84,110,133,160,182,205,228,252,277,303,332,359,383,408,433,460,487,511,538,567,595]
for i in range(len(head)-1):
    for j in range(36):
        if i==5 and 8<=j<16:continue
        if 16<=i<19 and (j in [34,35,0,1] or 22<=j<26):continue
        k=(j+1)%36
        if j<24:key='face';u=j/24;t=(j+1)/24
        else:key='nape';u=(j-24)/12;t=(j-23)/12
        lo=heights[i]/595;hi=heights[i+1]/595
        ids=[head[i][j],head[i][k],head[i+1][k],head[i+1][j]]
        face(key,ids,[(u,lo),(t,lo),(t,hi),(u,hi)])
# crown with swept tuft
chart('crown',120,99)
last=head[-1]
tip=[]
for j,(x,y) in enumerate(circle(12)):
    tip.append(v((x*64,-11+y*50,1204+4*cos(j*2.62))))
stitch('topjoin',last[12:]+last[:12],tip);chart('topjoin',144,28)
crest=[tip]
for dx,dy,z,w,h in [(-4,-18,1232,47,37),(-23,-23,1256,31,28),(-49,-24,1267,15,16)]:
    crest.append([v((dx+x*w*(z<1266),dy+y*h,z+x*(z-1214)*.32)) for j,(x,y) in enumerate(circle(12))])
sheet('crown',crest,[0,.4,.7,.9],off=6)
endcap('crown',crest[-1],(-73,-24,1265),'head',.90,.1,6)
# sculpted oral cavity
lip=head[5][8:17]+head[6][15:8:-1]
mouth=[lip];chart('mouth',230,60)
for l in range(2):
    row=[]
    for j,k in enumerate(lip):
        x,y,z=P[k]; a=abs(x)/127
        row.append(v((x*(.9 if not l else .62),y+[34,69][l],lerp(z,799,[.17,.46][l])),
              blend(W[k],blend('head','jaw',.52),[.16,.62][l])))
    mouth.append(row)
sheet('mouth',mouth,[0,.36,.72])

# separate curled tongue
chart('tongue',134,105);tong=[]
for i,(x,y,z,r,h,t,b) in enumerate([(3,-290,790,30,10,0,.03),(7,-309,792,34,12,.08,.09),
    (14,-334,793,38,14,.26,.26),(30,-359,781,43,16,.7,.48),(43,-377,759,43,16,1.15,.6),
    (49,-382,743,36,14,1.36,.67),(51,-382,731,21,11,1.56,.72)]):
    tong.append([v((x+u*r,y+sin(t)*a*h,z-cos(t)*a*h-(1-abs(u))**10*3),blend(blend('jaw','head',.29),'tongue',b)) for u,a in circle(10)])
sheet('tongue',tong,np.linspace(.06,.94,7),off=5)
chart('palate',116,31);stitch('palate',mouth[-1],[tong[0][(8-j)%10] for j in range(10)])
endcap('tongue',tong[-1],(52,-382,726),blend('jaw','tongue',.74),.94,.06,5)
# ears, both rooted in the skull
for s in [1,-1]:
    root=boundary(head,22,26,16,19) if s==1 else boundary(head,-2,2,16,19)
    key='prick' if s==1 else 'flop'
    if s==1:
        # x, y, z, half width, depth, rotation from vertical, skin mix
        sections=[(239,-16,1113,83,98,.58,.31),(248,-16,1138,98,108,.54,.53),
        (257,-16,1157,100,107,.51,.63),(264,-16,1170,87,93,.50,.74),
        (272,-15,1193,88,76,.465,.83),(285,-12,1229,85,65,.44,.9),
        (299,-9,1267,75,55,.41,.96),(314,-5,1301,61,46,.36,1),
        (326,-2,1330,45,35,.28,1),(334,1,1349,28,23,.2,1),(337,2,1358,15,12,.12,1)]
        chart(key,214,172)
    else:
        sections=[(279,-48,1094,72,103,1.27,.1),(314,-54,1085,74,102,1.99,.18),
        (343,-60,1049,77,108,2.55,.24),(365,-61,1002,82,120,2.81,.28),
        (381,-66,948,93,132,2.9,.28),(393,-71,892,100,137,3.05,.26),
        (393,-77,838,99,126,3.23,.22),(384,-86,791,87,103,3.35,.2),
        (372,-89,759,66,78,3.43,.18),(362,-89,737,40,44,3.5,.17)]
        chart(key,254,192)
    rings=[]
    for i,(cx,cy,z,w,d,tilt,wt) in enumerate(sections):
        ring=[]
        for j,(u,t) in enumerate(circle(14)):
            k=blend('head',blend('ear1'+side(s),'ear2'+side(s),clamp((i-3)/5) if s==1 else 0),wt*.66 if s==1 else wt*.14)
            yy=cy+d*t
            if s==1 and 4<=i<10:yy+=max(0,-t)**8*[10,25,26,21,14,4][i-4]
            if s<0:yy+=4*sin(j*2+i*.4)-clamp((i-1)/4.6)*132
            if s<0:
                if j==0:z+=clamp((i-2)/4)*22
                yy+=min(i/5,1)*(-.205*d*t)
                if j==0:cx-=clamp((i-2)/4)*34
                if j==0:w-=min(i/5,1)*12
            ring.append(v((s*(cx+w*u*cos(tilt)+(min(1,i/4)*24 if s<0 else 17)),yy,z-w*u*sin(tilt)+(0 if s<0 else 25)),k))
        rings.append(ring)
    rings.insert(0,align(root,rings[0]))
    sheet(key,rings,np.linspace(0,.96,len(rings)),skip=lambda i,j:s==1 and 1<=i<4 and 9<=j<13,off=7 if s<0 else 4)
    endcap(key,rings[-1],(356,4,1387) if s==1 else (-347,-221,748),W[rings[-1][0]],.96,.04,7 if s<0 else 4)
    if s==1:
        base=boundary(rings,9,13,1,4)
        puff=[]
        for i,(x,y,z,r) in enumerate([(179,-13,1263,50),(159,-13,1289,71),(132,-14,1310,83),(102,-14,1326,76),(81,-14,1335,56),(66,-14,1341,31)]):
            puff.append([v((x+b*r*.46,y+a*r*(1+.065*sin(j*2+i)),z+b*r*.88),blend('head','ear1.L',.25)) for j,(a,b) in enumerate(circle(14))])
        puff.insert(0,align(base,puff[0]))
        chart('puff',162,94)
        sheet('puff',puff,np.linspace(0,.93,len(puff)))
        endcap('puff',puff[-1],(60,-14,1345),W[puff[-1][0]],.93,.07)
print('head',len(P))
# Torso and neck. The scarf replaces the neck faces it covers, sharing both boundary loops.
def spine(z):
    if z<310:return blend('hips','spine',(z-265)/90)
    if z<480:return blend('spine','chest',(z-326)/130)
    if z<620:return blend('chest','neck',(z-510)/111)
    return blend('neck','head',(z-620)/105)
tor=[]
for i,(z,rx,ry,cy) in enumerate([(213,179,111,1),(240,194,147,-1),(271,193,162,-3),(310,193,170,-7),(355,190,172,-9),(403,175,163,-9),(440,167,149,-5),(474,169,145,0),(511,177,140,1),(545,167,135,2),(572,149,133,1)]):
    ring=[]
    for j,(x,y) in enumerate(circle(20)):
        h=z
        if i<2:h+=abs(y)**6*[32,12][i]
        w=spine(h)
        if i<6:
            sideid=side(1 if x>0 else -1)
            strength=[.65,.5,.32,.18,.09,.03][i]*min(1,abs(x)*2.5)
            if i<2 and abs(x)<.001:
                w=blend(w,{'foot.L':.5,'foot.R':.5},.22-.09*i)
            else:
                influence=blend('leg1'+sideid,'foot'+sideid,.39)
                w=blend(w,influence,strength)
        if i>=6:w=blend(w,'shoulder'+side(1 if x>0 else -1),abs(x)**6*[.17,.58,.8,.62,.28][i-6])
        ring.append(v((rx*x,cy+ry*y,h),w))
    tor.append(ring)
chart('body',384,167)
sheet('body',tor,np.linspace(0,1,len(tor)),lambda i,j: (6<=i<10 and (3<=j<7 or 13<=j<17)) or (1<=i<5 and 8<=j<12),off=10)
collar=[tor[-1]]
for i,(z,rx,ry) in enumerate([(580,158,152),(588,162,159),(612,172,165),(621,168,162)]):
    collar.append([v((rx*x,ry*y,z+min(0,y)*[19,17,8,6][i]),spine(z)) for x,y in circle(20)])
chart('leather',453,53)
sheet('leather',collar,[0,.115,.32,.88,1],off=10)
scarf=[collar[-1]]
for i,(z,rx,ry) in enumerate([(607,197,190),(616,219,207),(633,228,215),(644,213,200),(658,225,211),(676,220,201),(680,186,168)]):
    scarf.append([v((rx*x,ry*y,z+9*x-1*y+3*sin(2*j*pi/5+i*.35)),blend('neck','head',.13+.043*i)) for j,(x,y) in enumerate(circle(20))])
chart('scarf',445,90)
sheet('scarf',scarf,np.linspace(0,1,len(scarf)),skip=lambda i,j:j==9 or 1<=i<4 and 10<=j<12,off=10)
# A leather keeper secured to the collar catches the scarf next to the trailing end.
chart('keeper',49,69)
sheet('keeper',[[r[9],r[10]] for r in scarf],open=True)
chart('throat',351,16)
stitch('throat',scarf[-1],head[0][12:]+head[0][:12]);
sc=boundary(scarf,10,12,1,4)
stream=[]
for x,y,z,r,d in [(-68,210,593,57,21),(-66,206,559,59,22),(-59,199,532,58,23),(-47,196,508,58,24),(-42,198,493,49,17)]:
    stream.append([v((x+a*r+42*(600-z)/140,y+b*d,z-a*11),blend('chest','neck',.61)) for a,b in circle(10)])
stream.insert(0,align(sc,stream[0]));chart('streamer',122,98)
sheet('streamer',stream,np.linspace(0,.93,len(stream)),off=5)
endcap('streamer',stream[-1],(-6,199,486),blend('chest','neck',.61),.93,.07,5)
print('torso',len(P))
# Tail, following the first wag joint into an upward hook
tail=[]
for i,(x,y,z,r,tilt) in enumerate([(-28,191,323,60,-.39),(-73,237,297,62,-.34),(-133,290,289,72,-.18),(-191,335,294,81,.1),(-244,372,309,82,.47),(-283,395,345,75,.92),(-307,406,395,61,1.3),(-310,408,442,44,1.63),(-300,401,475,25,2)]):
    ring=[]
    for j,(a,b) in enumerate(circle(16)):
        w=blend('hips',blend('tail1','tail2',clamp((i-3)/13)),.13)
        if i<2:w=blend('hips',w,[.56,.90][i])
        ring.append(v((-x*.475-.82*a*r+.55*b*r*sin(tilt),y+.55*a*r+.82*b*r*sin(tilt)+min(i/4,1)*49,z-b*r*cos(tilt)+min(i/3,1)*49),w))
    tail.append(ring)
tail.insert(0,align(boundary(tor,8,12,1,5),tail[0]))
chart('tail',168,219)
sheet('tail',tail,np.linspace(0,.96,len(tail)),off=8)
endcap('tail',tail[-1],(136,443,542),W[tail[-1][0]],.96,.04,8)
print('tail',len(P))
# Arms with thumb branches and a folded three-finger mitten tip
for s in [-1,1]:
    sideid=side(s);key='arm'+sideid
    def aw(i):
        bm=['shoulder','arm1','arm2','hand','fingers']
        a,b,t=[(0,1,.22),(0,1,.68),(1,2,.135),(1,2,.704),(1,2,.873),(2,3,.42),(2,3,.89),(3,4,.13),(3,4,.52),(3,4,.89),(3,4,1)][i]
        weight=blend(bm[a]+sideid,bm[b]+sideid,t)
        weight=blend(weight,'hand'+sideid,[.0,.0,.03,.07,.11,.14,.1,.1,.1,.25,.26][i])
        if i<5:weight=blend(weight,'shoulder'+sideid,[.26,.19,.095,.05,.01][i])
        return weight
    arm=[]
    for i,(x,y,z,r,d) in enumerate([(200,0,504,66,75),(231,-2,490,71,74),(267,-5,455,70,69),(295,-9,430,67,67),
        (324,-19,399,62,62),(350,-29,370,57,58),(372,-37,346,60,64),(390,-44,324,64,73),
        (406,-48,304,59,78),(423,-53,284,55,78),(435,-55,268,34,69)]):
        ring=[]
        for j,(a,b) in enumerate(circle(12)):
            xx=a*.78-b*.13;zz=a*.624+b*.178
            if i>7: # spread across the palm
                b=b*.91+.09*sin(b*pi*.5); a=copysign(abs(a)**.67,a)
                xx=a*.78-b*.13;zz=a*.624+b*.178
            ring.append(v((s*(x+r*xx),y+d*b*.92+min(i/6,1)*35,z+r*zz),aw(i)))
        arm.append(ring)
    shoulder=boundary(tor,3 if s==1 else 13,7 if s==1 else 17,6,10)
    chart('socket'+sideid,154,34)
    sh=align(shoulder,[arm[0][round(i*12/16)%12] for i in range(16)])
    stitch('socket'+sideid,sh,arm[0])
    chart(key,186,157)
    sheet(key,arm,np.linspace(0,.88,len(arm)),skip=lambda i,j:5<=i<8 and j in [10,11,0],off=6)
    # matching front and back arcs over the fingertips
    r=arm[-1]
    for j in range(6):
        a=r[(j+6)%12];b=r[(j+7)%12];c=r[(5-j)%12];d=r[(6-j)%12]
        pts=[a,b,c,d]
        uv=[(j/12,.88),((j+1)/12,.88),((j+1)/12,1),(j/12,1)]
        if j==0:pts.pop(3);uv.pop(3)
        if j==5:pts.pop(2);uv.pop(2)
        face(key,pts,uv)
    for j,k in enumerate(r):
        a=min(j,12-j)
        move=[-11,10,-1,19,-1,10,-11][a]
        P[k]+=np.array((s*.64,0,-.77))*move
    th=[]
    for i,(x,y,z,r) in enumerate([(356,-103,333,37),(354,-124,313,36),(346,-134,293,31),(335,-134,280,20)]):
        th.append([v((s*(x+a*r),y+b*r*.65-a*r*.24+35,z-b*r*.72-a*r*.26),blend('hand'+sideid,'thumb'+sideid,[.35,.77,.96,1][i])) for a,b in circle(12)])
    th.insert(0,align(boundary(arm,10,13,5,8),th[0]))
    key='thumb'+sideid;chart(key,90,58)
    sheet(key,th,np.linspace(0,.9,len(th)));endcap(key,th[-1],(327*s,-98,273),'thumb'+sideid,.9,.1)
print('arms',len(P))
# Saddle across the inseam
cross=[tor[0][0],v((0,0,229),{'hips':.29,'foot.L':.355,'foot.R':.355}),tor[0][10]]
for s in [1,-1]:
    root=[tor[0][(s*j)%20] for j in range(11)]+cross[-2:0:-1]
    sideid=side(s)
    key='leg'+sideid
    leg=[root]
    for i,(x,y,z,rx,ry,t) in enumerate([(107,-3,199,85,103,0),(109,-6,178,84,91,.24),(112,-9,171,99,102,.39),
            (114,-9,152,103,105,.57),(114,-8,141,96,97,.76),(116,-7,117,96,97,.99),
            (117,-5,108,102,104,1),(118,-3,91,99,100,1),(118,-5,84,80,80,1)]):
        w={'foot'+sideid:.24+.22*t,'leg1'+sideid:.42-t*.11,'leg2'+sideid:.17+.025*t,'hips':.17-.135*t}
        if i>5:w=blend(w,'foot'+sideid,[.08,.153,.21][i-6])
        ring=[v((s*(x+rx*a*.94),y+ry*b*.90-5,z+(6*a-4*b)*sin(i*.65)),w) for a,b in circle(12)]
        leg.append(ring)
    leg[0]=align(root,leg[1])
    chart(key,221,87);sheet(key,leg,[0,.23,.36,.45,.55,.62,.77,.84,.94,1],off=6)
    foot=[]
    for i,(x,y,z,rx,ry) in enumerate([(122,-33,80,89,124),(126,-51,68,102,146),(129,-65,49,111,153),(130,-66,24,110,153),(131,-65,7,95,137),(131,-65,0,76,108)]):
        ring=[]
        for j,(a,b) in enumerate(circle(16)):
            u=min(j,16-j)
            w=blend('foot'+sideid,'toe'+sideid,clamp((-y-ry*b-74)/74))
            w=blend(w,{'leg1'+sideid:.48,'leg2'+sideid:.52},[.37,.34,.295,.23,.19,.16][i])
            dy=([0,21,-6,6,0][u] if u<=4 else 0)*[.25,.67,1,1,.67,.25][i]
            dz=([0,-9,2,-5,0][u] if u<=4 else 0)*[.5,1,1,0,0,0][i]
            ring.append(v((s*(x+rx*a-10*b),y+ry*b+dy,z+dz-((b+1)*4 if i==0 else 0)),w))
        foot.append(ring)
    chart('ankle'+sideid,228,38);stitch('ankle'+sideid,leg[-1],foot[0])
    chart('foot'+sideid,242,102);sheet('foot'+sideid,foot,[0,.14,.30,.47,.6,.74],off=8)
    endcap('foot'+sideid,foot[-1],(131*s,-65,0),blend('foot'+sideid,'leg2'+sideid,.15),.74,.26,8)
# Cull patch control points replaced by branches
for i,f in enumerate(F):
    if len(set(f))<len(f):
        keep=[j for j,x in enumerate(f) if j==f.index(x)]
        F[i]=tuple(f[j] for j in keep);UV[i]=UV[i][keep]
used=sorted(set(x for f in F for x in f))
index={x:i for i,x in enumerate(used)}
P=np.array([P[i] for i in used]);W=[W[i] for i in used];F=[tuple(index[x] for x in f) for f in F]
print('surface',len(P),sum(len(f)-2 for f in F),'tris')
