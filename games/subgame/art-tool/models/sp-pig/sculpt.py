# Dimensions in millimetres. A surface of cross sections with windows
# where new rings grow out into limbs, ears, muzzle, fingers and the curl.
from math import exp
P=[]; W=[]; F=[]; UV=[]; tags=[]
def clamp(x):return max(0,min(1,x))
def wt(weights):
    if isinstance(weights,str):return {weights:1.}
    weights={k:v for k,v in sorted(weights.items(),key=lambda p:-p[1])[:4] if v>.0001}
    sm=sum(weights.values())
    return {k:v/sm for k,v in weights.items()}
def mix(a,b,t):
    t=clamp(t)
    a,b=wt(a),wt(b)
    return wt({k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in a.keys()|b.keys()})
def prof(x,keys):
    for (a,b),(c,d) in zip(keys,keys[1:]):
        if x<=c:return mix(b,d,(x-a)/(c-a))
    return wt(keys[-1][-1])
def V(p,w):
    P.append(tuple(float(v) for v in p));W.append(wt(w));return len(P)-1
def face(tag,vs,uv):
    assert len(set(vs))==len(vs)
    F.append(tuple(vs)); UV.append(tuple(uv));tags.append(tag)
def loft(tag,rows,vv=None,uu=None,cut=lambda i,j:False):
    # All ring lists start at centre front. The unwrap seam goes on the back.
    m=len(rows)-1;n=len(rows[0])
    if vv is None:vv=[i/m for i in range(m+1)]
    if uu is None:uu=[i/n for i in range(n+1)]
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(n):
            k=(i+n//2)%n; l=(k+1)%n
            if cut(k,j):continue
            A,B=uu[i:i+2]; c,d=vv[j:j+2]
            face(tag,[a[k],a[l],b[l],b[k]],[(A,c),(B,c),(B,d),(A,d)])
def cap(tag,r,point,v1,v2,uu=None):
    n=len(r)
    for i in range(n):
        k=(i+n//2)%n
        a,b=(i/n,(i+1)/n) if uu is None else uu[i:i+2]
        face(tag,[r[k],r[(k+1)%n],point],[(a,v1),(b,v1),((a+b)/2,v2)])
def join(tag,r,s,a,b,us=None,vs=None):
    # Bridge two unequal sampling densities preserving meridians
    n,m=len(r),len(s)
    if us is None:us=[i/n for i in range(n+1)]
    if vs is None:vs=[i/m for i in range(m+1)]
    i=j=0
    while i<n or j<m:
        c=us[i+1] if i<n else 9; d=vs[j+1] if j<m else 9
        A=[r[(i+n//2)%n]];T=[(us[i],a)]
        if c<=d+.00001 or (i<n and abs(c-d)<min(0.42/n,0.42/m)):
            i+=1;A.append(r[(i+n//2)%n]);T.append((c,a))
        if d<=c+.00001 or (j<m and abs(c-d)<min(0.42/n,0.42/m)):
            A.append(s[(j+1+m//2)%m]);T.append((d,b));j+=1
        A.append(s[(j+m//2-1)%m] if T[-1][1]==b else s[(j+m//2)%m])
        T.append((vs[j-1] if T[-1][1]==b else vs[j],b))
        face(tag,A,T)
def window(rows,i,I,j,J):
    n=len(rows[0])
    return ([rows[j][k%n] for k in range(i,I)]+[rows[k][I%n] for k in range(j,J)]+
            [rows[J][k%n] for k in range(I,i,-1)]+[rows[k][i%n] for k in range(J,j,-1)])
def rot(r,i):return r[i:]+r[:i]
def ring(n,func):
    return [func(i*2*pi/n,i) for i in range(n)]
def key(s):return '.L' if s>0 else '.R'
def log(s):print(s,len(set(i for f in F for i in f)),sum(len(f)-2 for f in F))
def torw(z):
    return prof(z,[(262,'hips'),(343,'spine'),(481,'chest'),(580,'neck'),(697,'head')])
# head: denser over the expression mask
# z, radius, depth forward and back
levels=[(683,188,194,160),(701,238,228,188),(735,288,258,218),(763,320,280,251),
 (789,335,293,268),(803,342,296,274),(817,346,297,279),
 (840,348,298,284),(863,340,297,289),(884,334,295,292),(912,324,291,293),
 (940,314,286,292),(960,307,279,288),(980,300,271,283),(1016,291,252,270),
 (1054,280,231,251),(1092,259,204,227),(1128,222,168,190),(1150,152,129,132)]
# index 13 side
xs=[0,27,54,78,102,124,148,173,199,232,265,295,317,325]
ang=[math.asin(x/325) for x in xs]+[pi/2+pi/2*i/7 for i in range(1,8)]
hU=[.5+.5*t for t in [0,.055,.11,.16,.208,.253,.299,.348,.396,.45,.51,.576,.643,.695,.747,.794,.838,.88,.92,.96,1]]
hu=[1-u for u in hU[:0:-1]]+hU
hv=[0,.056,.126,.204,.26,.304,.35,.406,.46,.504,.555,.609,.652,.695,.765,.831,.894,.951,1.]
H=[]
for j,(z0,rx,fr,bk) in enumerate(levels):
    r=[]
    for i in range(40):
        s=1 if i<=20 else -1; k=min(i,40-i); side=key(s)
        t=ang[k]
        x=rx*sin(t);z=z0
        if k<=9 and 3<=j<=15:
            x+=((xs[k] if k<=4 else xs[k]+(3 if k<9 else 0))-x)*min(1,(j-2)/2,(16-j)/2)
        y=(bk-fr)/2-(fr+bk)/2*math.copysign(sqrt(max(0,1-(x/rx)**2)),cos(t))
        w=mix('neck','head',.86 if j==0 else 1)
        if k<13:
            # full cheeks and a taper below the lip
            y-=exp(-((x-176)/96)**2-((z-810)/74)**2)*36
            y-=exp(-(x/120)**2-((z-780)/58)**2)*13
            c=clamp((k/4))**2
            if k<=6:
                z-=[0,0,0,0,6,5,2,0,0,0,0,0,0,0,0,0,0,0,0][j]*clamp((7-k)/3)
                z+=([0,0,3,9,42,32,28,18,5,0]+[0]*10)[j]*c*clamp((7-k)/3)
                if j==4 and k<4:z-=7*(1-c)
                if j==5 and k<4:z+=2*(1-c)
                jaw=[0,.08,.42,.74,.94,0,0,0][j] if j<=7 else 0
                jaw*=clamp((5-k)/2)
                mo=clamp((k/4)**1.65)*clamp((7-k)/3)*[0,.05,.16,.46,.86,.86,.56,.30,.10,0,0,0,0,0,0,0,0,0,0][j]
                mo*=1 if s>0 else .88
                w=mix(mix(w,'jaw',jaw),'mouth'+side,mo)
                if k==4 and j==4:z-=4;y+=5
                if k==4 and j==5:z+=2;y+=5
            if 3<=k<=10 and 7<=j<=16:
                # brow shelf, eyelid loops and the convex cornea
                ex=(x-144)/54
                y-=exp(-ex*ex-((z-919)/47)**2)*22
                y+=exp(-ex*ex-((z-971)/24)**2)*4
                y-=exp(-ex*ex-((z-1015)/26)**2)*7
                if j in [8,9,10,11,12,13]:
                    z+=clamp(2.-abs(ex))*[5,5,0,-6,-4,2][j-8]+max(0,1-ex*ex)*[0,3,3,3,3,1][j-8]
                lid=clamp((k-2)*.89)*clamp((10-k)*.87)*[0,0,0,.339,.667,1,.78,.26,.08,0][j-7]
                brow=clamp((k-2)/1.8)*clamp((10-k)/2)*[0,0,0,0,0,0,.22,.74,.56,.09][j-7]
                if brow+lid>0:w=wt({'head':1-lid-brow,'brow'+side:brow,'lid'+side:lid})
        r.append(V((s*x,y,z),w))
    H.append(r)
def hc(i,j):
    k=min(i,39-i)
    return (k<4 and j==4) or (k<3 and 6<=j<10) or (10<=k<15 and 14<=j<17)
loft('face',H,hv,hu,hc)
# snout emerging out of a single opening, bell-shaped with an upturned rim
r0=rot(window(H,-3,3,6,10),3)
nose=[r0]
for rx,rz,y,z in [(81,52,-320,867),(92,60,-344,872),(92,60,-361,875),(78,51,-375,877),(53,34,-380,877)]:
    def sn(t,i):
        c=cos(t)
        return V((rx*sin(t)*(1+.14*c),y+c*6,c*-rz+z+5*sin(t)**2),'head')
    nose.append(ring(20,sn))
loft("snout",nose,[0,.16,.38,.52,.66,.8])
cap("snout",nose[-1],V((0,-382,877),'head'),.8,1)
# mouth lining and tongue are part of the jaw
M=[]
for l in range(5):
    r=[]
    for k in range(-4,5):
        a,b=H[4][k],H[5][k]
        if l==0:r.append(a);continue
        if l==4:r.append(b);continue
        t=l/4;u=abs(k/4)
        p=np.array(P[a])*(1-t)+np.array(P[b])*t
        p[1]+=[0,-2,1,10,0][l]*(1-u**2)+5*u**2
        w=mix(W[a],W[b],t)
        w=mix(w,'tongue',clamp(1.15-u*1.55)*[0,.19,.32,.05,0][l])
        r.append(V(p,w))
    M.append(r)
for l in range(4):
    for i in range(8):
        face('mouth',[M[l][i],M[l][i+1],M[l+1][i+1],M[l+1][i]],[(i/8,l/4),((i+1)/8,l/4),((i+1)/8,(l+1)/4),(i/8,(l+1)/4)])
# split the mouth corner edges on the cheeks so the sides of the lip are sewn into the face
for k in [0,-1]:
    a,b=M[0][k],M[-1][k]
    fi=next(i for i,f in enumerate(F) if a in f and b in f and tags[i]=='face')
    f=F[fi];uv=UV[fi];o=next(i for i,x in enumerate(f) if {x,f[(i+1)%4]}=={a,b})
    f=rot(f,o);uv=rot(uv,o);seq=M if f[0]==a else M[::-1]
    F.pop(fi);tags.pop(fi);UV.pop(fi)
    for l in range(4):
        uv0=np.array(uv[0]);du=(np.array(uv[1])-uv0)/4
        face('face',[seq[l][k],seq[l+1][k],f[3 if l<2 else 2]],[uv0+l*du,uv0+(l+1)*du,uv[3 if l<2 else 2]])
    face('face',[seq[2][k],f[2],f[3]],[uv0+du*2,uv[2],uv[3]])
log('head')
# tipped ears, with a wide base and a folded rim
for s in [1,-1]:
    ear=[rot(window(H,10,15,14,17),2) if s>0 else rot(window(H,-15,-10,14,17),3)[::-1]]
    if s<0:ear=[rot(ear[0],-1)]
    ear[0]=ear[0][::1]
    # first section normal is out and up, then narrows, rolls over and falls
    for x,y,z,w,d,angle,q in [(265,-49,1117,129,54,52,.18),(304,-67,1153,146,52,16,.36),
           (351,-83,1148,159,50,-29,.51),(387,-100,1104,164,54,-59,.61),
           (404,-118,1045,158,54,-78,.69),(407,-124,1013,131,42,-93,.75),
           (385,-142,986,84,32,-108,.80)]:
        def ep(t,i):
            a=angle*pi/180;c=cos(t);u=sin(t)
            dd=-d*c+(.15-q)*61*u*u
            ew=mix('head',mix('ear1'+key(s),'ear2'+key(s),q*.25),q*.36)
            return V((s*(x-sin(a)*dd+q*.83*w*u),y+w*u*(1-.18*q)+dd*sin(a)*q*.62,z+cos(a)*dd-7*q*u-18*q*abs(u)),ew)
        ear.append(ring(16,ep))
    loft('ear'+key(s),ear,[0,.12,.26,.39,.54,.71,.86,.95])
    cap('ear'+key(s),ear[-1],V((s*364,-155,959),W[ear[-1][0]]),.95,1)
log('ears')
# slanting crown and rolled band
hat=[]
for x,z,rx,ry,slope in [(5,1161,157,139,.06),(5,1174,163,149,.075),(7,1198,160,146,.09),
    (8,1205,146,133,.10),(11,1235,139,124,.11),(18,1272,113,102,.14),(26,1299,72,68,.16),(31,1306,52,49,.17)]:
    hat.append(ring(20,lambda t,i:V((x+rx*sin(t),6-ry*cos(t),z-slope*rx*sin(t)),'head')))
meridian=[.5-a/(2*pi) for a in ang[:0:-1]]+[.5+a/(2*pi) for a in ang]
join('hat',H[-1],hat[0],0,.07,meridian)
loft('hat',hat,[.07,.16,.29,.38,.54,.74,.91,1])
pom=[]
for z,rx in [(1319,72),(1346,89),(1380,92),(1415,78),(1437,52),]:
    def bob(t,i):
        d=rx*(1+.04*sin(4*t+z/30)+.05*sin(7*t+z/20))
        return V((32+(z-1306)*.19+d*sin(t),7-d*cos(t),z+4*cos(6*t+z)),'head')
    pom.append(ring(14,bob))
join('pom',hat[-1],pom[0],0,.12)
loft('pom',pom,[.12,.30,.49,.67,.84])
cap('pom',pom[-1],V((60,7,1449),'head'),.84,1)
log('hat')
# Polar body grid. Raised hem, three puffy quilt channels.
T=[]
ts=[(195,190,106),(218,195,125),(253,196,146),(289,197,157),
 (310,188,156),(317,198,174),(338,207,182),(370,208,183),(409,196,175),
 (419,208,180),(438,196,174),(472,192,171),(506,183,165),(519,179,156),
 (550,169,150),(570,143,130)]
for j,(z,rx,ry) in enumerate(ts):
    def tp(t,i):
        d=min(i,24-i)
        w=prof(z,[(180,"hips"),(300,mix("hips","spine",.45)),(390,mix("spine","chest",.36)),(492,"chest"),(584,"neck")])
        if d in range(3,10):
            w=mix(w,'shoulder'+key(sin(t)),clamp((z-404)/96)*clamp((579-z)/105)*clamp((4-abs(d-6))*.45))
        if j<3:w=mix(w,'leg1'+key(sin(t)),min(.82*abs(sin(t))*1.75,(.74,.46,.14)[j]))
        zh=(9*cos(2*t)-6*cos(t)) if j>3 else 0
        if j==0:zh=-6*cos(2*t)-4*cos(t)
        if j>=4 and j<=8:zh+=14*max(0,-cos(t))**8
        return V((rx*sin(t),-ry*cos(t),z+zh),w)
    T.append(ring(24,tp))
def tc(i,j):return 4<=min(i,23-i)<8 and 10<=j<14 or 11<=i<13 and 2<=j<4
loft('coat',T[:13]+T[14:],[0,.082,.174,.267,.314,.357,.411,.493,.575,.605,.66,.746,.825,.95,1],cut=lambda i,j:tc(i,j+(j>=13)))
log('coat')
# split the negative space below the belly
bridge=[T[0][0]]
for y,z in [(-65,171),(-5,160),(62,171)]:
    bridge.append(V((0,y,z),'hips'))
bridge.append(T[0][12])
for s in [1,-1]:
    side=key(s)
    last=[T[0][i*s] for i in range(13)]+bridge[-2:0:-1]
    last=rot(last,2)
    leg=[]
    for z,x,y,rx,ry in [(0,124,-47,75,95),(14,125,-48,91,114),(41,125,-49,96,119),
        (69,121,-40,90,105),(103,115,-12,79,81),
        (129,111,-6,79,82),(159,111,-6,79,85)]:
        def foot(t,i):
            u=sin(t);c=cos(t)
            yy=y-ry*c
            xx=x+rx*u*.967*(1+.10*c)-.105*yy
            groove=(28 if i==0 else 0)*clamp((85-z)/30)
            yy+=groove
            zz=z+min(1,z/25)*clamp((105-z)/25)*(-8*c-4*max(0,c)**4)
            w=prof(zz,[(50,'foot'+side),(75,mix('foot'+side,'leg2'+side,.12)),(116,'leg2'+side),(160,mix('leg2'+side,'leg1'+side,.55)),(190,'leg1'+side)])
            w=mix(w,'toe'+side,clamp((-yy-78)/68)*clamp((96-z)/36))
            w=mix(w,'leg1'+side,.08+.53*clamp((zz-72)/64))
            if z>=127:w=mix(w,'hips',.14*clamp((z-127)/40))
            return V((s*xx,yy,zz),w)
        leg.append(ring(16,foot))
    loft('leg'+side,leg,[.10,.19,.29,.405,.62,.72,.815])
    cap('leg'+side,leg[0],V((s*127,-36,0),'foot'+side),.1,0)
    join('leg'+side,leg[-1],last,.815,1)
log('legs')
tip_ids={}
# jacket sleeves flow into the paw. Axis follows elbow, wrist and knuckles.
for s in [1,-1]:
    side=key(s)
    r=rot(window(T[:13]+T[14:],4,8,10,13),2)
    if s<0:r=rot(window(T[:13]+T[14:],-8,-4,10,13),2);r=r[:1]+r[:0:-1]
    arm=[]
    sh='shoulder'+side;arm1='arm1'+side;arm2='arm2'+side;hand='hand'+side;fing='fingers'+side;thumb='thumb'+side
    # root, shoulder, elbow, puffy cuff, paw
    sections=[(229,-2,501,75,65,2,mix(sh,arm1,.53)),
      (252,-4,486,77,69,18,mix(sh,arm1,.84)),(275,-6,462,73,66,32,arm1),
      (282,-8,442,65,60,39,mix(arm1,arm2,.29)),(298,-12,429,71,66,43,mix(arm1,arm2,.54)),
      (319,-17,409,81,77,45,mix(arm1,arm2,.83)),(335,-23,388,67,62,47,arm2),
      (343,-27,377,63,57,47,mix(arm2,hand,.39)),(349,-29,370,70,66,47,mix(arm2,hand,.32)),
      (357,-32,361,58,53,47,mix(arm2,hand,.78)),(361,-34,355,51,46,47,mix(arm2,hand,.91)),
      (377,-38,337,64,51,47,hand),(398,-43,315,68,50,47,mix(hand,fing,.16)),
      (409,-46,303,64,45,47,mix(hand,fing,.60))]
    for row,(x,y,z,ry,rz,angl,w) in enumerate(sections):
        def ar(t,i):
            a=angl*pi/180;u=sin(t);h=-rz*cos(t)
            ww=mix(w,sh,clamp((5-row)/5)*.24)
            return V((s*(x+h*sin(a)+u*ry*.115+min(13,row*2.4)),y+ry*u+clamp(row/7)*12,z+h*cos(a)-u*ry*.10),ww)
        arm.append(ring(16,ar))
    def ac(i,j):return 10<=i<13 and 10<=j<12
    join('arm'+side,r,arm[0],0,.1)
    loft('arm'+side,[v for j,v in enumerate(arm) if j not in [5,8]],[.10,.182,.26,.32,.38,.52,.56,.642,.68,.755,.835,1],cut=lambda i,j:ac(i,j+3))
    # three joined rounded knuckles with a shallow web
    end=arm[-1]
    def ap(u,h,L,w):
        return V((s*(424+.675*L+.73*h+.115*u),-34+u-.16*L,303-.72*L+.68*h-.10*u),w)
    # make divisions in the mitten end cap 
    gaps=[[end[15],ap(-22,0,6,mix(hand,fing,.7)),end[9]], [end[1],ap(22,0,6,mix(hand,fing,.7)),end[7]]]
    loops=[[end[i] for i in (9,10,11,12,13,14,15)]+[gaps[0][1]],
           [end[15],end[0],end[1],gaps[1][1],end[7],end[8],end[9],gaps[0][1]],
           [end[i] for i in range(1,8)]+[gaps[1][1]]]
    for k,(loop,U,length) in enumerate(zip(loops,[-44,0,44],[38,47,35])):
        ff=[rot(loop,[5,1,1][k])]
        for l,ry,rz in [(.42,18.5,35 if k==1 else 30),(.82,18,24 if k==1 else 21)]:
            ff.append(ring(8,lambda t,i:ap(U+ry*sin(t),-rz*cos(t)-4*l,length*l,mix(hand,fing,.62+.38*l))))
        name='digit'+side+str(k)
        loft(name,ff,[0,.41,.78])
        cap(name,ff[-1],ap(U,-5,length,fing),.78,1)
    tip=[rot(window(arm,10,13,9,11),1)]
    for L,h,y,d in [(-43,-18,-77,27),(-28,-28,-87,27),(-12,-33,-92,20)]:
        tip.append(ring(10,lambda t,i:ap(L*0+ y,h-d*sin(t),L-d*cos(t),mix(hand,thumb,clamp((L+60)/45)))))
    tip_ids[s]=tip[0]+tip[1]
    loft('thumb'+side,tip,[0,.32,.65,.89])
    cap('thumb'+side,tip[-1],ap(-94,-33,3,thumb),.89,1)
log('arms')
# tight spiral with a rising taper
cur=[rot(window(T,11,13,2,4),1)]
path=[(0,207,271,30),(-7,236,262,28),(-26,264,260,26),(-57,280,269,25),(-81,288,291,24),(-94,292,323,24),
 (-91,295,357,24),(-72,297,386,24),(-41,299,402,24),(-7,301,403,23),(23,303,386,22),(37,305,358,21),
 (33,307,332,20),(16,311,316,18),(-7,315,313,16),(-24,319,324,14),]
for j,(x,y,z,d) in enumerate(path):
    tangent=Vector((np.array(path[min(len(path)-1,j+1)][:3])-np.array(path[j-1][:3] if j else (0,175,271))).tolist()).normalized()
    tangent.x*=-1
    shft=clamp((j+.2)/6)
    if j==0:off=Vector((0,0,-1))
    off=(off-tangent*off.dot(tangent)).normalized();across=tangent.cross(off).normalized()
    cur.append(ring(8,lambda t,i:V(Vector((-x*1.04+103*shft,y-5-24*shft,z+12*shft))+d*(cos(t)*off+sin(t)*across),mix('hips','tail1',.10*clamp((j+1)/5)))))
loft("curl",cur,[i/17 for i in range(17)])
cap("curl",cur[-1],V((128,294,358),W[cur[-1][0]]),16/17,1)
log('curl')
# infinity scarf with a hanging tab
S=[T[-1]]
for z,rx,ry in [(574,181,173),(593,203,194),(613,210,205),(627,201,202),(644,212,208),(656,203,201)]:
    def sc(t,i):
        zz=z+7*sin(t+.65)+4*sin(2*t)-5*cos(t)
        return V((rx*sin(t),-ry*cos(t)-6,zz),mix('neck','head',.13+.68*clamp((z-576)/100)))
    S.append(ring(24,sc))
loft('scarf',S,[0,.15,.30,.47,.57,.70,.83],cut=lambda i,j:0<=i<2 and 1<=j<3)
join('scarf',S[-1],H[0],.83,1,vs=meridian)
tab=[rot(window(S,0,2,1,3),1)]
for x,y,z,w,d in [(58,-206,567,53,22),(69,-211,533,55,21),(81,-211,504,54,21),(92,-209,475,54,22),(99,-208,461,50,19)]:
    tab.append(ring(8,lambda t,i:V((x+w*sin(t)*.97-d*cos(t)*.23,y+w*sin(t)*.23+d*cos(t)*.97,z+7*sin(t)),mix(torw(z),"neck",.21))))
loft('tab',tab,[0,.20,.43,.69,.85,.94])
cap('tab',tab[-1],V((101,-207,456),torw(422)),.94,1)
log('total')

# Soft profile corrections and a woven keeper at the back of the scarf.
for i,(x,y,z) in enumerate(P):
    if z>660 and y<0:
        y*=1-.105*clamp((z-660)/87)*clamp((1170-z)/110)
        if y<-278:y+=5*clamp((-y-278)/28)
    P[i]=(x,y,z)
for i,t in enumerate(tags):
    if t!='scarf':continue
    m=sum(u for u,v in UV[i])/len(UV[i])
    if min(m,1-m)<1/24-.0001:
        tags[i]='keeper'
        UV[i]=[(.5+(.5/(1/24 if v<1 else 1/28))*(u if u<.5 else u-1),v) for u,v in UV[i]]
    else:
        UV[i]=[((u-1/24)*12/11,v) for u,v in UV[i]]
