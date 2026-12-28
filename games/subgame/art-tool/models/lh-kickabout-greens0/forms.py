"""Hand-built loop layout. Distances here are in millimetres."""
from math import *
import numpy as np
from mathutils import Vector
V=[]; W=[]; F=[]; charts={}
def vertex(p,w):
    i=len(V); V.append(tuple(p))
    if isinstance(w,str):w={w:1.}
    w={n:f for n,f in w.items() if f>1e-6}
    W.append({n:f/sum(w.values()) for n,f in w.items()})
    return i
def smooth(x):
    x=max(0,min(1,x))
    return x*x*(3-2*x)
def mix(a,b,t):
    return {a:1-t,b:t}
def span(a,b,t):
    return a+(b-a)*t
def curve(t,keys):
    for (ta,a),(tb,b) in zip(keys,keys[1:]):
        if t<=tb:return span(a,b,smooth((t-ta)/(tb-ta)))
    return keys[-1][1]
def chart(key,w,h=0,rows=None):
    charts[key]=(w,h,rows)
def face(p,tex,st):
    if len(p)==3:
        F.append((p,tex,st))
    else:
        a,b,c,d=[np.array(V[i]) for i in p]
        ix=((0,1,2),(2,3,0)) if np.linalg.norm(a-c)<=np.linalg.norm(b-d)*1.04 else ((0,1,3),(3,1,2))
        if tex.startswith("sleeve") and st[0][1]==0 and st[0][0] not in (2,5):ix=((0,1,3),(3,1,2))
        for sel in ix:face([p[k] for k in sel],tex,[st[k] for k in sel])
def strip(lo,hi,tex,t,s0=0,start=0,n=None,skip=()):
    m=len(lo)
    for j in range(m if n is None else n):
        i=(j+start)%m; k=(i+1)%m
        if i in skip:continue
        s=s0+j
        face([lo[i],lo[k],hi[k],hi[i]],tex,[(s,t),(s+1,t),(s+1,t+1),(s,t+1)])
def pole(loop,i,tex,t,step=1,start=0,s0=0):
    m=len(loop)
    for j in range(m):
        s=j+s0
        face([loop[(start+j)%m],loop[(start+j+1)%m],i],tex,[(s,t),(s+1,t),(s+.5,t+step)])
def ring(n,fn,w):
    return [vertex(fn(i,i*2*pi/n),w(i,i*2*pi/n) if callable(w) else w) for i in range(n)]
def pwr(x,k):return copysign(abs(x)**k,x)
def torso():
    # height, breadth, front, back, fullness, bias on upper edge
    rows=[
      (617,177,101,113,.82,0),(671,170,110,111,.83,0),
      (685,157,106,102,.87,0),(714,155,108,101,.86,0),
      (726,147,102,95,.9,0),(748,166,115,113,.87,0),
      (802,153,110,103,.94,0),(906,159,123,102,.94,0),
      (985,172,133,108,.93,0),(1081,180,117,99,.88,0),
      (1138,166,95,70,.88,-1),(1163,84,81,78,.91,0),
      (1183,69,65,64,.98,0),(1180,56,55,54,1,0),
      (1211,57,62,53,1,0)]
    chart('coat',565,354,[0,39,50,69,77,94,131,191,245,307,356,390,407,417,442])
    loops=[]
    for t,(z,r,f,b,k,_) in enumerate(rows):
        l=[]
        for i in range(16):
            a=pi*i/8; u=sin(a);v=-cos(a)
            if (t==9 and i in (3,4,5,11,12,13)) or (t==5 and i==1):l.append(None);continue
            dx,dz,dy=0,0,0
            if t==0:
                dz= -14*abs(u)+18*cos(2*a)
                if i in (0,8):dz=-9
            if t in (4,5,6):
                dz=(sin(a*3+.4)*10+sin(a*5+.2)*5)*[.3,1,.55][t-4]
                dx=4*sin(3*a+.9)
            if t==8:dz=-9*u*u
            if t==9:dz= -9*max(-v,0)
            if t==10:dz= -14*(max(-v,0)**5) -5*u*u
            if t in (11,12):dz=-(30 if t==11 else 25)*max(-v,0)**6
            if t==13:dz= -18*max(-v,0)**4
            x=r*pwr(u,k)+dx
            y=(f if v<0 else b)*pwr(v,k)+dy
            if t in (8,9,10) and abs(u)>.68:
                # Spade-shaped openings at each sleeve head
                x=copysign({8:[124,136,142],9:[138],10:[123,158,178]}[t][2-abs(i%8-4)],u)
                y=copysign(({8:[82,54,0],9:[91],10:[67,48,0]}[t])[2-abs(i%8-4)],v)
                if t==10:dz=4 if abs(u)>.9 else -2
            w='hips'
            if t in (0,1) and abs(u)>.1:w=mix('hips','leg'+('R' if u>0 else 'L'),(.48 if t==0 else .15)*abs(u)**.6)
            if t==0 and i in (1,15,7,9):
                w=mix('hips','leg'+('R' if u>0 else 'L'),.295 if i in (7,9) else .27)
            if t<=1 and i in (0,8):
                f=.22 if t==0 and i==0 else .025 if i==0 else .02 if t==0 else 0
                w={'hips':1-f,'legL':f/2,'legR':f/2}
            if t in (3,4,5,6,7):w=mix('hips','spine',[.18,.27,.44,.86,1][t-3])
            if t==7:w=mix('spine','chest',.46)
            if t in (5,6,7) and abs(u)>.7:
                aw=[.072,.11,.22][t-5]*abs(u)**4
                w={n:f*(1-aw) for n,f in w.items()}
                w['arm'+('R' if u>0 else 'L')]=aw
            if t>=8:
                w='chest'
                if t<=10 and abs(u)>.68:w=mix('chest','arm'+('R' if u>0 else 'L'),[.26,.305,.28][t-8]*(abs(u)**2))
                if t==11:w=mix('chest','neck',.26)
                if t==12:w=mix('chest','neck',.51)
                if t==13:w=mix('chest','neck',.72)
                if t==14:w=mix('neck','head',.5)
            l.append(vertex((x,y,z+dz),w))
        if t:strip(loops[-1],l,'coat',t-1,-8,8,skip=(2,3,4,5,10,11,12,13) if t in (9,10) else (0,1) if t in (5,6) else ())
        loops.append(l)
    # Draw a raised opening in the bib for the carrot. The lower arc turns into the pocket seam.
    base=[(1,4),(2,4),(2,5),(2,6),(1,6),(0,6),(0,5),(0,4)]
    inset=[(.99,4.29),(1.37,4.38),(1.54,4.99),(1.48,5.51),(1.18,5.76),(.86,5.58),(.74,5.09),(.76,4.57)]
    root=[]
    for i,(u,v) in enumerate(inset):
        a=i*pi/4
        root.append(vertex((67+23*sin(a)-cos(a)*5,-111+8*sin(a)-cos(a)*7,763-25*cos(a)),mix('hips','spine',.48-.14*cos(a))))
    for i,(u,v) in enumerate(base):
        j=(i+1)%8
        a,b=base[j]
        face([loops[v][u],loops[b][a],root[j],root[i]],'coat',[(u,v),(a,b),inset[j],inset[i]])
    global carrot
    carrot=root
    cross=vertex((0,5,576),'hips')
    for s in (1,-1):
        legs(s,[loops[0][(s*i)%16] for i in range(9)]+[cross])
        edge=[(8,4),(8,3),(8,2),(9,2),(10,2),(10,3),(10,4),(10,5),(10,6),(9,6),(8,6),(8,5)]
        arms(s,[loops[t][(i*s)%16] for t,i in edge])
    return loops[-1]

def legs(s,lo):
    side='R' if s==1 else 'L'
    # first loop runs from inside front to inside back; 9 is crotch
    tex='trouser'+side
    chart(tex,219,178,[0,47,91,120,141,170,186,201])
    # z,x,rx,ry,cy,twist
    for t,(z,x,rx,ry,cy,twist) in enumerate([
        (554,93,91,100,2,0),(466,97,85,84,-4,-.06),
        (404,100,78,80,-11,.04),(366,101,75,75,-9,-.08),
        (320,100,86,88,-1,.04),(289,101,78,76,1,-.04),(273,101,67,65,1,0)]):
        def pant(i,a):
            a+=twist
            d=[0,2,6,9,11,8,2][t]*sin(2*a+t*1.8)+[0,0,6,3,6,2,0][t]*cos(a)
            return (s*(x+rx*pwr(-cos(a+.2*pi),.93)),cy-ry*pwr(sin(a+.2*pi),.95),z+d+(-21 if i==9 and t==0 else -11 if i in (0,8) and t==0 else 0))
        def weights(i,a):
            j=(i+1)%10
            if t==0:return mix('hips','leg'+side,[.555,.505,.64,.68,.79,.79,.79,.79,.735,.64][j])
            # Tighter spacing of the weights in the compression folds behind the knee
            if j>=6 and t<5:
                w=[[.135,.345,.345,.135],[.448,.486,.48,.445],[.57,.527,.51,.55],[.896,.712,.708,.895]]
                return mix('leg'+side,'shin'+side,w[t-1][j-6])
            return mix('leg'+side,'shin'+side,[0,.09,.38,.62,.92,1,1][t])
        hi=ring(10,pant,weights)
        strip(lo,hi,tex,t,0,9)
        lo=hi
    boot='boot'+side
    chart(boot,270,166,[0,8,22,47,57,67,98,128,151,163,177,190])
    # Sculpt the foot with gradually lengthened sections and a raised toe cap
    for t,(z,rx,front,rear,k,rise,wt) in enumerate([
        (275,77,76,76,.94,0,0),(260,86,83,82,.94,0,0),
        (203,84,82,80,.94,0,0),(189,77,74,74,.95,0,0),
        (190,65,62,64,.92,0,.01),(128,64,66,63,.9,0,.17),
        (103,69,150,68,.84,1,.64),(67,80,192,75,.84,1,.95),
        (42,81,200,78,.79,0,1),(32,83,201,80,.78,0,1),(0,79,197,78,.8,0,1)]):
        def shoe(i,a):
            a+=(.2*pi)
            h=-pwr(sin(a),k)
            x=rx*pwr(-cos(a),k)
            y=(front+rear)*h/2+(rear-front)*.5
            if t in (6,7,8,9,10) and i in (0,4):y+=8
            if t>=6 and i in (0,1,2,3):x*=.94 if i in (0,3) else .8
            return s*(101+x-6*min(h,0)*rise),y,z+rise*(9*(1-h)-12*h*h-9*(x/rx)**2)+(5*cos(2*a-.3) if t<4 else 0)
        hi=ring(10,shoe,mix('shin'+side,'foot'+side,wt))
        strip(lo,hi,boot,t,0,9)
        lo=hi
    tex='sole'+side
    chart(tex,76,125)
    p=vertex((s*101,-52,0),'foot'+side)
    for i,j in enumerate(lo):
        l=[j,lo[(i+1)%10],p]
        face(l,tex,[(s*V[q][0]-101,V[q][1]) for q in l])
def arms(s,base):
    side='R' if s==1 else 'L'
    key='sleeve'+side
    chart(key,255,263,[0,41,72,101,124,144,156,170,202,212,221,250,272,282,306,313])
    # d from shoulder, thickness, breadth, gathered folds
    lo=roll(base,1)
    for t,(d,r,b,wob) in enumerate([
        (46,85,87,0),(103,80,82,3),(157,73,75,6),
        (193,77,79,9),(207,66,69,5),(210,78,81,3),(230,82,85,3),
        (285,78,80,1),(299,69,71,0),(297,55,56,0),
        (352,51,53,0),(389,41,46,0),(393,53,56,0),(435,52,56,0),(445,45,51,0)]):
        def pos(i,a):
            # first vert is underarm, third is front
            dd=d+sin(a*3+.3*t)*wob+(max(0,cos(a))**1.3)*[39,11,0][min(t,2)]
            rr=r+(sin(a*4+1.7*t)*wob*.53)
            c=-cos(a)*rr+max(0,cos(a))*[15,22,15,11,4,5,6,5,2,0][min(9,t)]
            x=192.5+.5843*dd+.8116*c
            z=1091.4-.8116*dd+.5843*c
            y=-max(0,dd-226)*.08-sin(a)*b
            if t==0:
                z+=10-5*cos(2*a)
            return s*x,y,z
        if t<10:w=mix('arm'+side,'fore'+side,curve(d,[(132,0),(216,.43),(300,1)]))
        else:w=mix('fore'+side,'hand'+side,curve(d,[(361,0),(432,.5),(483,1)]))
        def upper(i,a):
            if t>4:return w
            cw=[.301,.14,.068,.024,.005][t]+[.035,.04,.045,.024,.018][t]*cos(a)
            cw=max(0,cw)
            return {**{k:f*(1-cw) for k,f in w.items()},'chest':cw}
        hi=ring(12,pos,upper)
        strip(lo,hi,key,t,-6,0)
        lo=hi
    # Compensate the axial twist on the diving save, across the two sleeve-head loops.
    shoulder=[[.222,.145,.153,.14,.239,.28,.239,.14,.153,.222,.222,.36],
              [.709,.669,.682,.599,.717,.729,.734,.684,.687,.599,.682,.706]]
    corrected=set()
    relief={(0,3):(0,0,1),(0,4):(-7,-1,7),(0,5):(0,0,6),(1,4):(8,-2,1),(1,5):(2,0,0)}
    for j,values in enumerate(shoulder):
        for f,k,st in F:
            if k==key:
                for v,(u,t) in zip(f,st):
                    if t==j and v not in corrected:
                        corrected.add(v)
                        dx,dy,dz=relief.get((t,u),(0,0,0))
                        x,y,z=V[v]
                        V[v]=(x+dx*s,y+dy,z+dz)
                        W[v]=mix('chest','arm'+side,values[(u+6)%12])
    glove(s,lo)

def glove(s,lo):
    side='R' if s==1 else 'L'
    hand='hand'+side
    key='palm'+side
    chart(key,190,70,[0,22,48,65])
    # local coordinates: length, across palm from index to little, depth
    def pt(d,b,c):
        # relaxed bend in the wrist
        c+=.153*d
        return (s*(444.9+.55*d+.835*c+.09*b-.00105*d*d), -16.5+b-.08*d-.13*c,740.8-.835*d+.55*c+.06*b-.00063*d*d)
    # boundary knuckles from palm around back of glove
    for t,(d,r,b) in enumerate([(40,40,60),(78,39,65),(98,32,60)]):
        hi=[]
        for i in range(12):
            a=pi*i/6
            if t==1 and i in (1,2):hi.append(None);continue
            q=-pwr(sin(a),.8)*b
            h=-pwr(cos(a),.84)*r
            if t==2:
                q=[-16,-41,-57,-55,-28,0,28,54,59,44,27,0][i]
                h=[-29,-26,-17,19,29,32,30,19,-16,-24,-28,-30][i]
            hi.append(vertex(pt(d+(-max(q,0)*.17 if t==2 else 0),q,h),mix('fore'+side,hand,[.87,1,1][t])))
        if t==0:prev=hi
        if t==1:mids=hi
        strip(lo,hi,key,t,0,0,skip=(0,1,2) if t>=1 else ())
        lo=hi
    thumb=[prev[0],prev[1],prev[2],prev[3],mids[3],lo[3],lo[2],lo[1],lo[0],mids[0]]
    # 10 -> 6 vertices around thumb base
    key='thumb'+side
    chart(key,92,68)
    # sideward pointing thumb, curled in
    for t,(d,b,c,rr) in enumerate([(78,-66,-54,23),(109,-78,-73,20),(126,-75,-78,14)]):
        hi=[]
        for i in range(6):
            a=2*pi*i/6-.89
            u=-cos(a)*rr; v=-sin(a)*rr
            hi.append(vertex(pt(d+u*.75,b+v*.76+u*.42,c+u*.56-v*.72),hand))
        if t==0:
            ids=[0,1,3,5,7,9,10]
            for i in range(6):
                a,b2=ids[i:i+2]
                face([thumb[a],thumb[(a+1)%10],hi[i]],key,[(a,0),(a+1,0),(i,1)])
                if b2>a+1:face([thumb[a+1],thumb[b2%10],hi[i]],key,[(a+1,0),(b2,0),(i,1)])
                face([hi[i],thumb[b2%10],hi[(i+1)%6]],key,[(i,1),(b2,0),(i+1,1)])
        else:strip(last,hi,key,t)
        last=hi
    pole(last,vertex(pt(138,-72,-79),hand),key,3)
    # Individual sewn fingers. Fan the fingertips, soften the ends.
    rim=[[lo[2],lo[1],lo[4],lo[3]],[lo[1],lo[0],lo[11],lo[5],lo[4]],[lo[11],lo[10],lo[6],lo[5]],[lo[10],lo[9],lo[8],lo[7],lo[6]]]
    for k,(outline,length,q) in enumerate(zip(rim,(181,191,179,159),(-43,-14,15,43))):
        key='digit'+str(k)+side
        chart(key,50,51)
        last=outline
        n=len(last)
        for t in range(3):
            d=span(98-max(q,0)*.18,length,[.4,.76,.93][t])
            rr=[13.5,13,10][t]*(.92 if k==3 else 1)
            hi=[]
            for i in range(n):
                a=[-.79,.79,pi-.79,pi+.79][i] if n==4 else [-.86,0,.86,pi-.8,pi+.8][i]
                y=q*(1+.13*(t+1)/3)+rr*1.23*sin(a)
                z=-[1,8,17][t]-rr*1.63*cos(a)
                hi.append(vertex(pt(d-.5*rr*cos(a),y,z),hand))
            strip(last,hi,key,t)
            last=hi
        pole(last,vertex(pt(length,q*1.13,-21),hand),key,3)

def transition(lo,hi,key,t,s0=0,width=1):
    # Walk two cylindrical boundaries (retain a local fan at density transitions)
    n,m=len(lo),len(hi)
    i=j=0
    while i<n or j<m:
        a=(i+1)*m; b=(j+1)*n
        p=[lo[i%n],lo[(i+1)%n],hi[(j+1)%m],hi[j%m]]
        st=[(s0+width*i/n,t),(s0+width*(i+1)/n,t),(s0+width*(j+1)/m,t+1),(s0+width*j/m,t+1)]
        ix=[0,1,2,3] if a==b else [0,1,3] if a<b else [0,2,3]
        face([p[k] for k in ix],key,[st[k] for k in ix])
        if a<=b:i+=1
        if a>=b:j+=1
def roll(l,i):return l[i:]+l[:i]
def head(neck):
    # chin through brow, a sculpted nose bridge and flaring temples
    rows=[
    (1206,[0,14,30,45,61,78,87,99],[123,122,119,113,102,86,67,47]),
    (1233,[0,19,39,60,85,103,118,128],[165,164,160,152,136,114,90,69]),
    (1282,[0,20,42,69,98,124,141,150],[190,189,187,180,166,145,117,88]),
    (1311,[0,18,37,68,99,126,145,151],[211,202,191,186,175,152,123,92]),
    (1333,[0,21,36,67,100,128,146,152],[226,220,195,185,172,151,121,92]),
    (1354,[0,17,37,68,98,126,145,151],[216,206,189,184,170,145,119,91]),
    (1394,[0,20,40,67,97,123,143,151],[195,192,187,184,172,145,119,93]),
    (1442,[0,22,43,69,96,123,142,153],[195,193,188,182,171,151,126,102]),
    (1505,[0,22,43,69,96,123,142,153],[184,183,180,175,165,148,126,103]),
    (1519,[0,23,46,73,102,133,155,174],[206,205,202,198,188,171,148,131]),
    (1540,[0,24,47,74,104,137,163,181],[214,212,211,206,192,176,151,130])]
    loops=[]
    chart('throat',241,64)
    weights=[0,44,91,120,142,163,204,247,305,324,364]
    chart('face',367,312,weights)
    chart('bob',402,216,[0,22,48,74,90,107,138,168,187,203,221])
    chart('bang',306,60,[0,17,54])
    hairline=[1492,1518,1537,1543,1529,1506,1478,1445]
    left=[1492,1484,1491,1499,1483,1464,1442,1428]
    for t,(zz,xs,ys) in enumerate(rows):
        hi=[]
        for i in range(32):
            k=min(i,32-i);s=1 if i<=16 else -1
            if t in (4,5) and k==8:hi.append(None);continue
            if k<=7:
                x,y,z=xs[k]*s,-ys[k],zz
                if t==0:z+=[0,0,1,3,5,11,18,23][k]
                if t in (1,2,3):z+=max(0,k-3)*[4,2,1][t-1]
                if t in (3,5):
                    z+=((3 if t==3 else -2) if k==1 else 0)
                if t==7:z=min(zz,(hairline if s>0 else left)[k]-14)
                if t>=8:
                    z=(hairline if s>0 else left)[k]
                    if t==9:z-=9
                    if t==10:z=1552+x*.19-16*(k/7)**3
                    if t==9:y-=6*cos(k*1.2+s)
                    if k==7 and t==9:x-=5*s;y+=21
                    if t==9 and s<0 and k in (1,2):x-=12;y-=8;z-=9
            else:
                # Reverse the lower rings to turn under the locks at the nape
                a=(k-7)*(.5*pi+.55)/9-.55
                phase=(k-7)*pi*.76+.85*sin(zz*.023)
                wave=cos(phase)
                rad=[119,162,204,229,236,222,202,196,196,194,190][t]
                rad+=wave*[3,12,16,17,17,15,14,12,11,8,5][t]
                x=s*rad*cos(a)
                y=(rad*.935)*sin(a)+7
                z=[1226,1188,1198,1229,1269,1321,1379,1444,1471,1489,1525][t]-wave*[3,8,14,14,11,5,2,0,0,0,0][t]
                if k==8:
                    x=s*[114,141,156,164,179,178,164,178,186,195,193][t]
                    y=[-26,-63,-86,-73,-62,-65,-75,-90,-92,-97,-93][t]
                    z=[1234,1211,1246,1308,1335,1361,1401,1425,1447,1466,1513][t]
                if k==9:
                    z=[1224,1198,1238,1310,1332,1368,1396,1444,1460,1486,1512][t]
                    if t in (3,4,5,6):x=s*[180,188,189,182][t-3];y=[-56,-48,-49,-57][t-3]
                    if t<=2:y-=[17,37,57][t]
                if t>=7:z+=x*.15*(t-7)/3
                if t==9:z+=3
                if t==10:z=1531+x*.16-y*.03
            hi.append(vertex((x,y,z),mix('neck','head',.86) if t==0 else 'head'))
        if not t:transition(roll(neck,8),roll(hi,16),'throat',0,-8,16)
        else:
            strip(loops[-1],hi,'face' if t<=8 else 'bang',t-1 if t<=8 else t-9,-7,25,14)
            strip(loops[-1],hi,'bob',t-1,0,7,18,skip=(7,8,23,24) if t in (4,5,6) else ())
        loops.append(hi)
    for s in [-1,1]:
        key='ear'+str(s)
        chart(key,64,60)
        lo=[loops[t][i*s] for t,i in [(3,7),(3,8),(3,9),(4,9),(5,9),(6,9),(6,8),(6,7),(5,7),(4,7)]]
        for t in range(2):
            hi=[]
            for i in range(10):
                a=2*pi*(i-1)/10
                x=179+(24-7*t)*sin(a)-6*cos(a)
                y=-99+(22-8*t)*sin(a)-8*t
                z=1352-(46-t*15)*cos(a)
                hi.append(vertex((s*x,y,z),'head'))
            strip(lo,hi,key,t)
            lo=hi
        pole(lo,vertex((s*172,-90,1350),'head'),key,2)
    # roll the tip of the nose
    for t in (3,5):
        end=loops[t][0];tip=loops[4][0]
        mid=vertex((0,-222 if t==3 else -224,1322 if t==3 else 1344),'head')
        for fi,(f,label,st) in enumerate(list(F)):
            if tip in f and end in f:
                i=next(k for k in range(3) if f[k] not in (tip,end))
                j=(i+1)%3;l=(i+2)%3
                tm=(0,(4+t)/2)
                F[fi]=([f[i],f[j],mid],label,[st[i],st[j],tm])
                face([f[i],mid,f[l]],label,[st[i],tm,st[l]])
    hat(loops[-1])
def hat(lo):
    n=24
    chart('under',542,105,[0,47,90,102])
    chart('straw',530,164,[0,12,62,110,137,180,228,271,311])
    chart('crown',156,156)
    # A lifted brim with a soft rolled edge, low on the left side
    def pt(i,a,t):
        r=[252,329,342,336,268,197,193,185,151,94][t]
        w=sin(3*a+.37)*15+sin(5*a+.5)*5
        k=max(0,(r-195)/150)
        r+=k*5*cos(3*a-.3)
        x=sin(a)*r-6-17*max(t-6,0)/3
        y=-cos(a)*r*.955-7
        z=[1541,1526,1534,1549,1559,1564,1606,1645,1698,1731][t]+.19*x
        z+=k*w+max(cos(a),0)**2*[34,40,41,41,33,32,25,17,7,1][t]
        if t>=7:z-=5*sin(a)
        return x,y,z
    for t in range(10):
        hi=ring(n,lambda i,a:pt(i,a,t),'head')
        if t==0:transition(roll(lo,16),roll(hi,12),'under',0,-12,24)
        else:strip(lo,hi,'under' if t<=2 else 'straw',t if t<=2 else t-3,-12,12)
        lo=hi
    center=vertex((-29,-7,1745.80958),'head')
    for i in range(n):
        l=[lo[i],lo[(i+1)%n],center]
        face(l,'crown',[V[q][:2] for q in l])

def extras():
    for s in [1,-1]:
        key='apron'+str(s)
        chart(key,99,141)
        # separate tails with turned hems for the high kicks
        loops=[]
        for t,(z,rad,deep) in enumerate([(428,169,148),(449,180,143),(552,178,147),(700,158,135)]):
            hi=[]
            for i in range(6):
                k=min(i,5-i)
                x=[16-t*.55,rad*.54,rad][k]
                y=-deep+[0,6,35][k]+13*(i>2)
                zz=z+([1,0,10][k] if t==0 else 0)
                w=mix('hips','leg'+('R' if s>0 else 'L'),[[1,1,1],[.965,.935,.98],[.62,.659,.675],[.042,.122,.162]][t][k])
                hi.append(vertex((x*s,y,zz),w))
            if t:
                strip(loops[-1],hi,key,t-1,0,0,2)
                strip(loops[-1],hi,'lining'+str(s),t-1,0,2,4)
            loops.append(hi)
        chart('lining'+str(s),78,102)
        for t,k in [(0,-1),(3,4)]:
            l=loops[t]
            for i in range(2):
                face([l[i],l[i+1],l[4-i],l[5-i]],'lining'+str(s),[(3-i,k),(2-i,k),(2-i,t),(3-i,t)])
    chart('rootveg',124,121)
    lo=None
    for t,(x,y,z,r) in enumerate([(68,-137,763,19),(81,-138,816,30),(84,-136,834,24)]):
        hi=ring(6,lambda i,a:(x+sin(a)*r,y-cos(a)*r,z-sin(a)*r*.19-(12*cos(a) if t==0 else 0)),mix('hips','spine',[.48,.96,1][t]))
        if lo:strip(lo,hi,'rootveg',t-1,-3,3)
        else:transition(roll(carrot,4),roll(hi,3),'rootveg',-1,-3,6)
        lo=hi
    core=vertex((84,-136,837),'spine')
    for k,(x,y,z,r) in enumerate([(39,-149,892,17),(68,-127,914,14),(118,-134,866,15)]):
        key='leaves'+str(k)
        chart(key,54,60)
        a=[4,2,0][k]
        base=[lo[a],lo[a+1],lo[(a+2)%6],core]
        def leaf(i,ang):
            h=ang+a*pi/3
            return (x*.72+(.28)*(66+14*k)+r*sin(h),y-12*cos(h),z*.72+834*.28-(x-101)*.2*sin(h))
        l=ring(5,leaf,'spine')
        transition(base,l,key,0,0,5)
        pole(l,vertex((x,y,z),'spine'),key,1)
