# Design space is in mm, with forward-positive depth.
from math import *
from collections import Counter
import numpy as np
P=[]; W=[]; F=[]; C=[]; M=[]; T=[]; cuts=set()
def mix(a,b,t): return a*(1-t)+b*t
def smooth(a,b,x):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
def bind(**kw): return {n:w for n,w in kw.items() if w>1e-6}
def v(p,w='head',t=()):
    if isinstance(w,str): w={w:1}
    P.append(np.array(p,dtype=float)); W.append(w)
    T.append(np.array([*t,*([0]*(4-len(t)))]))
    return len(P)-1
def face(idx,m,c=None):
    idx=list(dict.fromkeys(idx))
    if len(idx)<3: return
    F.append(idx); M.append(m); C.append(c if c is not None else m)
def cut(a,b): cuts.add(tuple(sorted((a,b))))
def bridge(a,b,m,c=None,skip=(),seam=None,loop=True):
    la=len(a)-int(not loop); lb=len(b)-int(not loop)
    i=j=0
    while i<la or j<lb:
        x=(i+1)/la; y=(j+1)/lb
        u=a[i%len(a)]; w=b[j%len(b)]
        if seam is not None and i==seam: cut(u,w)
        k=i
        if x-y < .45/max(la,lb): i+=1
        if y-x < .45/max(la,lb): j+=1
        if k not in skip: face([u,a[i%len(a)],b[j%len(b)],w],m,c)
def fan(r,o,m,c=None):
    for i,j in enumerate(r): face([r[i-1],j,o],m,c)
def ang(n):
    for i in range(n):
        a=2*pi*i/n
        yield i,a,sin(a),cos(a)
def weight(names,vals):
    return dict((n,k) for n,k in zip(names,vals) if k>1e-5)
def status(name):print(name,len(P),sum(len(f)-2 for f in F))
def bodyw(z):
    a=smooth(618,795,z); b=smooth(760,943,z); h=smooth(1005,1115,z); t=smooth(1090,1160,z)
    return weight(['hips','spine','chest','neck','head'],[1-a,a*(1-b),b*(1-h),h*(1-t),t])
def limbw(s,l,hand=False):
    if hand:
        a=smooth(-50,84,l); b=smooth(103,295,l); h=smooth(345,427,l)
        return weight(['chest','arm'+s,'fore'+s,'hand'+s],[1-a,a*(1-b),b*(1-h),h])
    a=smooth(715,508,l); b=smooth(471,237,l); h=smooth(141,54,l)
    return weight(['hips','leg'+s,'shin'+s,'foot'+s],[1-a,a*(1-b),b*(1-h),h])
def sym(j):return 1 if j=='R' else -1
def pr(x,y,d):return np.array([1.7*x,1.69*d,top-(y-26)*1.65])
top=1568.30906
def head(neck):
    # Chin, cheek, eye sockets and brow. Front sample angles are denser around nose.
    rings=[]
    for l,(y,rx,df,db,lift) in enumerate([
       (293,39,75,-34,28),(281,63,91,-58,12),(264,80,99,-79,8),
       (246,90,102,-91,3),(230,94,104,-98,0),(211,96,104,-102,0),
       (189,99,104,-106,0),(159,104,109,-109,0),(125,106,101,-105,0)]):
        r=[]
        for i,a,s,c in ang(24):
            k=min(i,24-i)
            beta=radians([0,10,23,37,53,69,86,102,118,134,150,165,180][k])
            sn,cs=sin(beta),cos(beta)
            x=rx*sn*(1 if i<=12 else -1)
            d=(df+db)*.5+(df-db)*.5*cs
            if cs>0:
                d+=sn*sn*cs*[2,10,19,29,34,26,15,19,13][l]
                d-=(2 if l in (5,6) else 0)*exp(-((abs(x)-40)/25)**2)
            yy=y-lift*(1-cs)*.52
            # Gather the rows above the nape into the scarf.
            if l>=4:
                h=pow((1-cs)*.5,1.34)
                target=110+103*h+3*sin(a*2)
                yy=mix(y,target,[0,0,0,0,.0,.20,.48,.79,1][l]) if target>y or l==8 else y
                if l<8: yy=mix(y,[0,0,0,0,240,233,227,221,0][l],h**1.2)
            if l==0: yy+=2*cs
            p=pr(x,yy,d)
            w=bind(head=.87,neck=.13) if l==0 else 'head'
            r.append(v(p,w))
        rings.append(r)
    bridge(neck,rings[0],'chin','chin',seam=6)
    for l in range(8):
        for i in range(24):
            if l in (3,4) and i in (0,23):continue
            if l in (3,4,5) and i in (5,6,17,18): continue
            c='portrait' if i<6 or i>=18 else 'nape'
            face([rings[l][i],rings[l][(i+1)%24],rings[l+1][(i+1)%24],rings[l+1][i]],'face',c)
    # Turn out the nose from the central cheek loop.
    q=rings
    rr=[q[3][-1],q[3][0],q[3][1],q[4][1],q[5][1],q[5][0],q[5][-1],q[4][-1]]
    no=[v(pr(x,y,d)) for x,y,d in [(-10,240,114),(0,241,116),(10,240,114),(16,231,117),(11,220,116),(0,215,115),(-11,220,116),(-16,231,117)]]
    bridge(rr,no,'face','portrait')
    tip=[v(pr(x,y,d)) for x,y,d in [(-7,236,121),(0,237,123),(7,236,121),(10,230,122),(7,224,121),(0,222,122),(-7,224,121),(-10,230,122)]]
    bridge(no,tip,'face','portrait')
    fan(tip,v(pr(0,229,124)),'face','portrait')
    for s in [-1,1]:
        er=[q[l][i*s] for i,l in [(5,3),(6,3),(7,3),(7,4),(7,5),(7,6),(6,6),(5,6),(5,5),(5,4)]]
        for j,(cx,cd,sz) in enumerate([(104,15,.78),(111,26,1.06),(111,33,.71),(105,28,.50)]):
            r=[]
            for i,a,b,c in ang(10):
                ca=cos(-a+pi/2+pi/5); sa=sin(-a+pi/2+pi/5)
                x=sz*ca*(14-3*sa); y=sz*sa*26
                r.append(v(pr(s*(cx+x-y*.16),217+y,cd-1.10*x-.06*y),t=(ca,sa,j)))
            bridge(er,r,'ear'+str(j),'ear'+str(s)+str(j>0),seam=0 if j==0 else None)
            er=r
        fan(er,v(pr(s*101,220,20),t=(0,0,4)),'ear4','ear'+str(s)+'True')
    old=rings[-1]
    # Broad, folded kerchief. Sweep the front band down to the tie.
    for l,(n,rx,rd,y,h) in enumerate([(24,116,117,98,112),(24,121,121,89,114),(24,127,123,68,124),(24,125,119,55,110),(20,108,102,41,74),(16,80,76,34,34),(12,44,42,29,10)]):
        r=[]
        for i,a,s,c in ang(n):
            g=((1-c)*.5)**1.28
            pleat=(sin(7*a+l*.72)+.52*cos(11*a+l*.4))*(.4+g*.6)
            dx=[0,1,3,5,6,4,1][l]*pleat
            yy=y+h*g+(-s*7+3*sin(a*3+.9)+2.7*pleat)*min(1,(6-l)/3)
            p=pr((rx+dx)*s-(l*.8),(yy), (rd+dx)*c-5-l*.5)
            r.append(v(p,t=(a,l,pleat)))
        bridge(old,r,'band' if l==0 else 'scarf','wrap' if l<=3 else 'dome',seam=len(old)//2 if l<=3 else None)
        old=r
    fan(r,v(pr(-4,26,-10),t=(0,7,0)),'scarf','dome')
    status('face')
def torso():
    # The long edge from the center of the bib continues down each apron panel.
    hips=[]
    for j,(z,pts) in enumerate([
      (597,[(0,129),(78,126),(146,106),(137,65),(167,21),(164,-34),(144,-76),(103,-103),(55,-115),(0,-119)]),
      (658,[(0,119),(78,116),(136,97),(135,62),(155,20),(149,-31),(132,-71),(98,-95),(54,-106),(0,-110)]),
      (693,[(0,111),(73,107),(123,85),(128,58),(136,17),(133,-32),(115,-65),(91,-84),(49,-95),(0,-100)])]):
        r=[]
        for i in range(18):
            k=min(i,18-i); x,d=pts[k]
            zz=z+(0 if j else [43,-4,-9,-17,-10,-8,-8,-22,-32,-52][k])
            a=(smooth(708,487,zz)*min(1,x/72))
            if k<4:a=[.20,.05,0][j]*min(1,x/66)
            if k>=6:a*=.73
            r.append(v([x if i<=9 else -x,d,zz],weight(['hips','legR' if i<=9 else 'legL'],[1-a,a]),(k,j)))
        if hips:
            for i in range(18):
                k=min(i,17-i)
                face([r[i],r[(i+1)%18],hips[-1][(i+1)%18],hips[-1][i]],'apron' if k<3 else 'trouser','skirt' if k<3 else 'seat')
        hips.append(r)
    gusset=[v((0,-43,518),'hips'),v((0,38,523),'hips')]
    for side in ['R','L']:leg(side,[hips[0][sym(side)*i] for i in range(10)]+gusset)
    status('boots')
    old=hips[-1]; rows=[]
    for j,(z,rx,rd) in enumerate([(710,139,112),(721,143,116),(748,140,111),(755,134,104),(774,142,113),(807,132,106),(892,133,112),(961,155,117),(1025,161,99),(1053,110,77),(1067,62,58),(1081,51,47),(1117,47,46)]):
        r=[]; n=16 if j<10 else 12
        for i,a,s,c in ang(n):
            k=min(i,n-i)
            x=rx*s; d=rd*c; zz=z
            if j<=3: zz-=5*c
            if j in (4,5):
                zz+=sin(a*3+j)*6
                d+=6*cos(5*a)*c
            if 6<=j<=8:
                if k==2: x=(1 if i<8 else -1)*[100,105,109][j-6]; d=[90,96,78][j-6]
                if k in (3,4,5):
                    x=(1 if i<8 else -1)*[[126,137,126],[134,154,134],[135,161,135]][j-6][k-3]
                    d=(4-k)*[62,78,60][j-6]
                    zz+=[[20,16,20],[0,0,0],[2,25,2]][j-6][k-3]
                if k<=1: d+=9
            if j>=11: d+=5
            w=bodyw(zz) if j>3 else bodyw(672+4*j)
            if j in [6,7,8] and k in (3,4,5):
                a1=[.09,.18,.30][j-6]+.10*(k==4)
                w=weight(['chest','armR' if i<8 else 'armL'],[1-a1,a1])
            r.append(v((x,d,zz),w,(k,j)))
        if j==0: bridge(old,r,'belt','waist',seam=9)
        elif j in (1,2,3):bridge(old,r,'belt','waist',seam=8)
        else:
            if n==len(old):
                for i in range(n):
                    if j in [7,8] and i in (3,4,11,12):continue
                    c='shirtFront' if min(i,n-1-i)<n//4 else 'shirtBack'
                    if j>=11: c='neck'
                    face([old[i],old[(i+1)%n],r[(i+1)%n],r[i]],'shirt' if j<=10 else 'neck',c)
                    if i==n//2 and j>=11:cut(old[i],r[i])
            else: bridge(old,r,'shirt','collar',seam=8)
        old=r; rows.append(r)
    for side in ['R','L']:
        a=sym(side)
        socket=[rows[l][k*a] for l,k in [(8,4),(8,3),(7,3),(6,3),(6,4),(6,5),(7,5),(8,5)]]
        arm(side,socket)
    status('body')
    head(old)

def leg(side,root):
    s=sym(side)
    old=root
    for j in [0,1,2]:
        pts=[
          [(16,135,515),(81,132,512),(157,110,510),(137,60,514),(162,25,508),(164,-23,504),(149,-53,501),(119,-74,498),(73,-76,496),(34,-64,495),(19,-34,491),(16,53,490)],
          [(23,132,417),(90,129,414),(171,103,426),(144,56,432),(157,20,418),(159,-21,417),(147,-39,415),(118,-47,408),(76,-49,409),(35,-44,411),(17,-33,412),(20,38,417)],
          [(25,119,411),(90,116,407),(164,92,419)]][j]
        r=[]
        for i,(x,d,z) in enumerate(pts):
            wh=limbw(side,z)
            if j>=1 and i<=3:
                wh=weight(["hips","leg"+side],[.05,.95])
            if j==0:
                a1=[.47,.49,.51,.56,.69,.78,.78,.75,.71,.60,.57,.51][i]
                wh=weight(['hips','leg'+side],[1-a1,a1])
            r.append(v((s*x,d,z),wh,(i,j+3)))
        if j<2:
            for i in range(12):
                k=(i+1)%12
                c=('panel'+side if i<3 or i==11 else 'seat')
                if i<3 and j==0:c='skirt'
                face([old[i],old[k],r[k],r[i]], 'apron' if i<3 or i==11 else 'trouser',c)
            old=r
        else:
            bridge(old[:3],r,'apron','panel'+side,loop=False)
            face([old[2],r[2],old[3]],'apron','panel'+side)
            face([old[0],r[0],old[11]],'apron','panel'+side)
            old=r+old[3:]
    # A return under the hem, no occluded leg underneath the apron.
    front=[v((x*s,d,z),limbw(side,z)) for x,d,z in [(31,68,406),(90,92,407),(134,72,416)]]
    bridge(old[:3],front,'hem','panel'+side,loop=False)
    face([old[11],old[0],front[0]],'hem','panel'+side)
    face([old[3],old[2],front[2]],'hem','panel'+side)
    old=front+old[3:]
    for j,(z,rx,rd,fd) in enumerate([(355,68,71,12),(326,74,69,4),(291,75,71,1),(262,60,61,0),(242,61,60,1),
                (232,74,70,0),(214,78,74,0),(177,76,72,0),(168,63,60,0),(125,61,61,0),
                (107.5,65,82,15),(96,75,114,42),(75,79,133,57),(41,79,135,57),(31,81,139,57),(10,80,139,57),(0,76,134,57)]):
        r=[]; n=10 if j<10 else 12
        for i in range(n):
            a=(i-1)*2*pi/n
            sn,cs=sin(a),cos(a)
            f=lambda x: copysign(abs(x)**.74,x)
            if j>10: sn,cs=f(sn),f(cs)
            x=89+rx*sn; d=fd+rd*cs
            zz=z
            if j==0: zz+=sn*6-5*cs
            if j<3 and cs<0:d-=cs*[20,20,13][j]
            if j in (1,2):
                zz+=7*sin(a*2-.8*j)
                x+=4*cos(a*3+j)
            if j in [5,6,7,8]: zz+=4*sn-3*cs
            if j in (10,11,12):
                zz-=[11,7,4][j-10]*cs
                if j==11 and cs>.75: zz-=6
            if j>=13: zz+=max(0,cs-.62)*10
            if j>=11: x+=max(0,d)*.04
            ww=limbw(side,zz)
            if j<4 and cs<0:
                b=mix(ww.get('shin'+side,0),[.47,.53,.62,.85][j],-cs)
                ww=weight(['leg'+side,'shin'+side],[1-b,b])
            r.append(v((s*x,d,zz),ww,(sn,cs,j)))
        m='trouser' if j<5 else 'fleece' if j<=8 else 'boot' if j<=13 else 'sole'
        c=('pants' if j<5 else 'trim' if j<=8 else 'shoe' if j<=15 else 'bottom')+side
        bridge(old,r,m,c,seam=(1+len(old)//2) if j!=16 else None)
        old=r
    fan(old,v((s*89,53,0),'foot'+side),'bottom','bottom'+side)

def arm(side,old):
    s=sym(side)
    for j,(l,rx,ry) in enumerate([(55,79,76),(110,73,73),(139,80,77),(169,73,66),(194,53,54),(216,63,61),(234,68,68),(256,67,66),(272,63,61),(280,46,46),(309,44,44),(368,32,34)]):
        r=[]
        for i in range(8):
            a=i*pi/4; u=cos(a); f=sin(a)
            d=ry*f+max(0,l-205)*.077
            h=l
            q=rx*u
            if j<5:
                h-=9*u+sin(a*3+2*j)*6
                q+=4*sin(a*3+j)
            if j in range(5,9):h+=3*sin(a*2+j*.5)
            x=168+.566*h+.825*q; z=999.6-.825*h+.566*q
            if j==0 and i==0:z+=14
            if j==0 and i in (3,4,5):x+=32 if i==4 else 18;z+=10
            if i in (3,4,5):
                x+=[0,17,23,16,11,18,19,17,9,0,0,0][j]*(1 if i==4 else .54)
            wh=limbw(side,h,True)
            if j<5:
                k=.5-.5*u
                a1=mix([.76,.96,1,1,1][j],[.40,.64,.78,.89,.96][j],k**2)
                fore=wh.get('fore'+side,0)
                wh=weight(['chest','arm'+side,'fore'+side],[1-a1,a1*(1-fore),a1*fore])
            r.append(v((s*x,d,z),wh,(u,f,h)))
        m='sleeve' if j<=4 else 'roll' if j<=9 else 'skin'
        bridge(old,r,m,m+side,seam=4)
        old=r
    hand(side,old)

def hand(side,old):
    s=sym(side)
    # broaden into the palm, eight sides at the wrist, a separate thumb web
    rows=[]
    for j,(x,d,z,rx,rd,sl) in enumerate([(391,16,677,31,38,.56),(407,16,649,34,48,.44),(421,12,615,31,50,.20)]):
        r=[]
        for i in range(8):
            u=cos(i*pi/4); f=sin(i*pi/4)
            xx=x+rx*u-f*7
            r.append(v((s*xx,d+rd*f+u*4,z+sl*rx*u-4*f),limbw(side,[393,420,458][j],True),(u,f,j)))
        bridge(old,r,'palm','palm'+side,skip=(2,3) if j in (1,2) else (),seam=6)
        old=r;rows.append(r)
    th=[rows[j][i] for j,i in [(0,2),(0,3),(0,4),(1,4),(2,4),(2,3),(2,2),(1,2)]]
    b='hand'+side
    r=[v((s*(378+u*14-f*7),64+f*9+u*10,625+f*16),b) for i,a,u,f in ang(6)]
    # perimeter starts at the outside of the thumb
    r=r[0:1]+r[:0:-1]
    bridge(th,r,'thumb','thumb'+side,seam=3)
    rr=[v((s*(380+u*12-f*5),77+f*8+u*8,599+f*9),b) for i,a,u,f in ang(6)]
    rr=rr[0:1]+rr[:0:-1];bridge(r,rr,'thumb','thumb'+side,seam=3)
    fan(rr,v((s*391,85,583),b),'thumb','thumb'+side)
    # Distinct rounded fingertips. Two rails along the knuckles share each web.
    rails=[]
    for j in range(5):
        f=1-j*.5; d=10+49*f; x=423-7*f; z=604-4*f+5*(j==4)
        rails.append([v((s*(x+k*(18-4*abs(f))),d+3*k,z+3*k),b) for k in (1,-1)])
    ring=[rails[j][0] for j in (2,1,0)]+[rails[j][1] for j in range(5)]+[rails[j][0] for j in (4,3)]
    bridge(old,ring,'palm','palm'+side,seam=6)
    for j in range(4):
        a=rails[j]; e=rails[j+1]
        old=[a[0],a[1],e[1],e[0]]
        c='finger'+side+str(j)
        f=1-(j+.5)*.5; d=10+52*f; x=423-7*f
        for k,(z,rx,rd) in enumerate([(585,14,10),([566,561,567,577][j],10,9)]):
            r=[v((s*(x+[2,-5][k]+rx*u),d+rd*h+u*2,z-u*3),b,(u,h,j,k)) for u,h in [(1,1),(-1,1),(-1,-1),(1,-1)]]
            bridge(old,r,'finger',c,seam=2)
            old=r
        fan(old,v((s*(x-10),d,z-7),b,(0,0,j,2)),'finger',c)
def unit(a):
    return a/np.linalg.norm(a)
def lock(m,n,guide,rows,bone='head',absolute=False):
    # A tapered, curved lock. The two axes along a moving frame describe its section.
    guide=unit(np.array(guide,dtype=float))
    path=np.array([(x,d,z) if absolute else pr(x,z,d) for x,z,d,*_ in rows])
    L=np.cumsum([0]+list(np.linalg.norm(np.diff(path,axis=0),axis=1)))
    L/=L[-1]
    for i,(x,y,d,w,h,*etc) in enumerate(rows):
        A=unit(path[min(i+1,len(path)-1)]-path[max(0,i-1)])
        B=unit(np.cross(A,guide)); D=unit(np.cross(B,A))
        if i==0:
            o=v(path[i],bone,(0,0,0,0));continue
        if i==len(path)-1:
            tip=v(path[i],bone,(0,0,1,i));fan(old,tip,m,m);cut(tip,old[n//2])
            continue
        r=[]
        for k,a,s,c in ang(n):
            u=sin(a+(etc[0] if etc else 0)); f=cos(a+(etc[0] if etc else 0))
            p=path[i]+(B*u*(h if m=="tail" else w)+D*f*(w if m=="tail" else h))*(1 if absolute else 1.67)
            r.append(v(p,bone,(u,f,L[i],i)))
        if i==1:fan(r,o,m,m); cut(o,r[n//2])
        else:bridge(old,r,m,m,seam=n//2)
        old=r
def accents():
    lock('swoop',7,(.1,1,0),[
      (52,97,102,0,0),(31,100,111,13,10),(13,109,119,17,12),(-9,125,120,17,10),(-32,135,113,12,8),(-60,136,102,0,0)])
    lock('flick',7,(-.1,1,.1),[
      (14,92,105,0,0),(-16,101,110,12,9),(-51,115,105,17,11),(-82,130,93,18,11),(-111,145,75,16,10),(-127,161,67,12,9),(-134,179,66,8,6),(-129,198,67,0,0)])
    for s in [1,-1]:
        lock('curl'+str(s),7,(s*.88,.45,0),[
           (78*s,118,82,0,0),(89*s,152,85,16,11),(95*s,190,75,12,12),
           (101*s,221,69,16,12),(104*s,246,66,16,13),(104*s,268,66,11,10),(95*s,281,66,7,6),(79*s,287,69,0,0)] if s>0 else
           [(-80,145,73,0,0),(-90,173,73,9,10),(-94,201,69,11,10),(-104,228,67,17,12),(-124,241,65,12,10),(-143,234,66,8,7),(-152,213,69,0,0)])
    lock('tail',10,(1,0,0),[
      (0,185,-116,0,0),(0,167,-134,32,27),(-2,160,-161,50,38),(-8,176,-184,54,43),(-14,206,-192,47,39),(-14,236,-184,33,29),(-2,260,-185,24,20),(18,272,-201,15,12),(42,262,-223,0,0)])
    for s in [1,-1]:
        lock('ribbon'+str(s),6,(0,-1,.15),[(5*s,205,-122,0,0),(14*s,218,-119,14,15),(26*s,248,-125,20,14),(37*s,287,-128,16,9),(42*s,321,-149,0,0)])
    # Five scalloped petals are a single folded rosette.
    norm=unit(np.array([.65,.69,.32]))
    ax=unit(np.cross(norm,[0,0,1]));ay=unit(np.cross(ax,norm))
    center=pr(82,87,88)
    o=v(center-15*norm,t=(0,0,-1))
    for j,(n,r,h) in enumerate([(20,59,-8),(20,60,12),(10,28,16),(10,24,28)]):
        ring=[]
        for i,a,s,c in ang(n):
            alpha=a+.05
            b=-cos(5*a)
            dr=r*(1.07+.11*b-.29*max(0,-b)) if j<2 else r
            u=sin(alpha)*dr;f=cos(alpha)*dr
            p=center+ax*u+ay*f+norm*(h+(6*b if j<2 else 0))
            ring.append(v(p,t=(u,f,j)))
        if j==0:fan(ring,o,'petal','daisyback')
        else:bridge(old,ring,'petal','daisy')
        old=ring
    fan(ring,v(center+40*norm,t=(0,0,4)),'petal','daisy')
    # Wide looped waist ties.
    for s in [-1,1]:
        lock('loop'+str(s),7,(0,-1,.2),[(16*s,727,-128,0,0),(44*s,710,-136,23,17),(80*s,686,-131,38,24),(107*s,670,-125,31,19),(121*s,660,-113,0,0)],'hips',True)
        lock('tie'+str(s),6,(0,-1,0),[(10*s,691,-137,0,0),(25*s,668,-133,21,9),(42*s,604,-144,23,9),(52*s,567,-161,23,9),(55*s,558,-167,0,0)],'hips',True)
    lock('knot',8,(0,-1,0),[(0,750,-123,0,0),(0,741,-136,25,22),(0,699,-141,24,20),(0,687,-132,0,0)],'hips',True)
