# Refine compression at flexion creases
for i,(x,y,z) in enumerate(V):
    s=1 if x>0 else -1;S='R' if x>0 else 'L'
    ax=abs(x)
    if i<271:
        if 680<z<940 and ax>125:
            x-=s*sat((ax-125)/31)*(17*exp(-((z-834)/77)**2)+4*exp(-((z-735)/82)**2))
            if 846<z<876 and ax>150 and abs(y)<38:z-=14
        if z<=615:
            t=sat((615-z)/123)*sat(ax/105)
            W[i]=mixw('hips','leg'+S,t*.72)
            if ax<1 and z<535:W[i]={'hips':.5,'legR':.25,'legL':.25}
        if z<650 and y<-60:y+=sat((650-z)/30)*6
    if 271<=i<703:
        if z>440:
            W[i]=mixw('hips','leg'+S,.68+.29*sat((ax-5)/92))
        if 198<z<445:
            spread=131+sat((y+50)/90)*115
            W[i]=mixw('leg'+S,'shin'+S,(337+spread*.5-z)/spread)
            if y>52 and 270<z<425:y-=8
    if 703<=i<1043 and ('arm'+S in W[i]):
        du=(ax-185)*.785+(z-959)*.62
        dl=(ax-185)*.62-(z-959)*.785
        c=sat((-du-7)/63)
        if dl<155:
            ax+=c*21*exp(-((dl-111)/86)**2)
            W[i]=mixw('chest','arm'+S,.49+dl/173-.48*c)
        if dl>125:
            W[i]=mixw('arm'+S,'fore'+S,(dl-122)/158)
        x=ax*s
    if 1885<=i<=1908:
        if z<600:
            y+=sat((600-z)/113)*29
            W[i]=mixw('hips','leg'+S,sat((600-z)/105)*.118)
    V[i]=(x,y,z)
# Match compression of raised thigh panel with the line from the belt
for side in (0,1):
    k=1625+40*side
    for j in range(8):
        for l,(zf,d,t) in enumerate([(659,135,0),(575,141,.15),(505,153,.53),(424,158,.846),(372,152,.939)]):
            i=k+8*l+j
            x,y,z=V[i]
            u=min(j,7-j)/3
            z=zf+u**2*(l+1)
            y=-d+[45,33,27,27,20][l]*u*u+(11 if j>=4 else 0)+[0,-1,2,0][min(j,7-j)]*l
            V[i]=(x,y,z);W[i]=mixw('hips','leg'+('L' if side else 'R'),t)
for i in range(len(F)-1,-1,-1):
    if C[i] in ('apronR','apronL'):
        del F[i],C[i],UV[i]
for side in (0,1):
    k=1625+40*side
    chart('apron'+('L' if side else 'R'),227,194)
    for j,l,v,w in [(0,3,0,.84),(3,4,.84,1)]:
        t=[0,.205,.41,.615,.66,.76,.86,.96,1]
        bridge(circ(list(range(k+j*8,k+j*8+8))),circ(list(range(k+l*8,k+l*8+8))),v,w,us=t,vs=t)
# Balance the head profile from the side. Tuck ends and bow the lower bob.
for j,row in enumerate(fr):
    for i in row:
        x,y,z=V[i]
        a=abs(x)/145
        y-=[9,12,6,2,3,4,-1,-4,0,7,4,1,0,0,0][j]*(1-a*a)
        z-=sat((1162-z)/70)*11
        if j in (6,7,8):
            y-=exp(-(x/29)**2)*[1,0,2][j-6]
        V[i]=(x,y,z)
for l,row in enumerate(hr):
    for k,i in enumerate(row[1:-1],1):
        x,y,z=V[i];a=min(k,22-k)
        scale=[1,.87,.97,1.044,1.037,1.03,1.005,1,1,1][l]
        if a<=2:scale=1 if l==0 else 1+(scale-1)*.58
        z+=[7,5,7,0,0,0,1,0,0,0][l]
        if l in (1,2) and a>=3:z+=8*sin(k*1.68+.44)
        V[i]=(x*scale,y*scale,z)
# Soften the most angular silhouette transitions
def smooth(ids,t,vert=.7):
    nb=defaultdict(set)
    for r in F:
        for i in r:nb[i].update(r)
    pts={}
    for i in ids:
        target=np.mean([V[k] for k in nb[i]],0)
        pts[i]=np.array(V[i])+(target-V[i])*np.array([t,t,t*vert])
    for i,k in pts.items():V[i]=tuple(k)
smooth([i for r in hr[1:-1] for i in r[1:-1]],.26,.5)
smooth([i for r in hr[1:4] for i in r[1:-1]],.27,.7)
smooth(range(1478,1624),.39,.45)
smooth([i for i in range(703,1043) if V[i][2]>805],.35,.82)
# Shift flower backing close to its fabric mount, round petals
for i in range(1705,1779):
    a=Vector(V[i]);d=a-O
    r=math.hypot(d.dot(U),d.dot(T))
    if i<1741:d+=(d-N*d.dot(N))*sat((80-r)/27)*.15
    V[i]=tuple(O+d-N*(2+sat(r/83)*4))
# Make the forelocks roll inwards to frame the cheeks
for l,row in enumerate(hr):
    for j in (1,2,3,19,20,21):
        k=min(j,22-j);i=row[j]
        x,y,z=V[i]
        x+=math.copysign(1,x)*[8,10,7,-5,-6,8,-2,-6,2,0][l]*(1 if k<3 else .5)
        y-=[0,1,5,13,13,7,4,2,0,0][l]*(1 if k==2 else .47)
        V[i]=(x,y,z)
for i in range(1614,1624):
    x,y,z=V[i];V[i]=(x,y,z+3)
for j in (0,1,2):
    for i in fr[j]:
        x,y,z=V[i]
        V[i]=(x,y,z+[13,10,4][j]*(x/[74,107,130][j])**2)
# Tilt the blossom down onto the cloth
for i in range(1705,1779):
    a=Vector(V[i]);h=(a-O).dot(T);w=(a-O).dot(U)
    V[i]=tuple(a+N*(min(0,h)*.26+min(0,w)*.086))
# Compress the broad planes of the lower hair into a turned-under edge.
for l,row in enumerate(hr[1:6],1):
    for k,i in enumerate(row[1:-1],1):
        x,y,z=V[i]
        w=sat((min(k,22-k)-1)/2)
        f=1+w*[-.05,-.003,.012,.007,-.015][l-1]
        V[i]=(x*f,y*f,z+(-1,1,0,0,0)[l-1]*w*2)
smooth([i for r in hr[2:8] for i in r[1:-1]],.23,.55)
for i in range(271,703):
    x,y,z=V[i]
    s=1 if x>0 else -1;S='R' if s==1 else 'L'
    if 438<z<490:
        w=sat((-y+27)/84)
        W[i]=mixw('hips','leg'+S,(.71+.23*sat((abs(x)-23)/96))*(1-.12*w))
        y+=w*16
    if 370<z<431:
        y+=sat((-y-20)/67)*7
    V[i]=(x,y,z)
for side in (0,1):
    for j in (0,3,4):
        for k in range(8):
            i=1625+side*40+j*8+k
            x,y,z=V[i]
            a=min(k,7-k)/3
            if j==0:y-=14;z+=19-(14 if k>=4 else 0)
            else:
                W[i]=mixw('hips','leg'+'RL'[side],.834 if j==3 else .93)
                y+=-16-6*a if j==3 else -9-5*a
                z-=8
            V[i]=(x,y,z)
# Allow for the legs crossing and the elbows coming in to the ribs.
for i,(x,y,z) in enumerate(V):
    ax=abs(x);s=1 if x>0 else -1;S='R' if x>0 else 'L'
    if 1625<=i<1705:
        if ax<23 and z<550:
            x+=s*12;y-=8
    if 1885<=i<1909 and z<570:
        f=sat((562-z)/82)
        z+=f*29
        W[i]=mixw('hips','leg'+S,.078+.114*f)
    if 271<=i<703 and 434<z<488 and ax<55:
        w=sat((60-ax)/58)
        x+=s*7*w
        W[i]=mixw('hips','leg'+S,W[i]['leg'+S]-.19*w)
    if i<267 and ax>117 and 683<z<790:
        x-=s*9*sat((ax-117)/23)
    if 703<=i<1043:
        du=(ax-185)*.785+(z-959)*.62
        dl=(ax-185)*.62-(z-959)*.785
        if dl<264:
            c=sat((-du-11)/59)
            t=exp(-((dl-210)/55)**2)
            x+=s*c*23*t
            z+=c*10*t
        if dl<131:
            W[i]=mixw('chest','arm'+S,.55+dl/242)
    V[i]=(x,y,z)
for i,(x,y,z) in enumerate(V):
    ax=abs(x);s=1 if x>0 else -1;S='R' if s==1 else 'L'
    if 271<=i<703:
        if 437<z<488:
            y-=max(0,y-30)*.16
            if y<-61:W[i]=mixw('hips','leg'+S,W[i]['leg'+S]-.065)
        if 184<z<264:y-=max(0,y-35)*.121
        if 209<z<436 and y>46:W[i]=mixw('leg'+S,'shin'+S,(337+144-z)/288)
    if i in (0,1,15):y+=5
    if i>=1885 and z<540:
        y+=7;z+=6
    if 1625<=i<1705 and ax<40 and z>610:y-=6
    if 703<=i<1043 and 'arm'+S in W[i]:
        du=(ax-185)*.785+(z-959)*.62
        dl=(ax-185)*.62-(z-959)*.785
        if dl<139:
            W[i]=mixw('chest','arm'+S,.54+(ax-200)*.004+dl*.0017)
    V[i]=(x,y,z)
for i in (271,487):
    S='L' if i==487 else 'R'
    W[i]=mixw('hips','leg'+S,.50)
# Smoothly taper elbow into forearm and round the hand.
for side in (0,1):
    start=703+170*side
    smooth(range(start+78,start+112),.34,.86)
    smooth(range(start+11,start+53),.18,.94)
    smooth(range(start+112,start+130),.19,.66)
    for i in range(start+80,start+112):
        x,y,z=V[i]
        d=(abs(x)-185)*.785+(z-959)*.62
        x-=math.copysign(sat(-d/28)*exp(-((z-702)/28)**2)*6,x)
        V[i]=(x,y,z)
# Give the bottom curls a convex turn in silhouette. Subdivide only the outside
# of the hair strip. Each inserted point continues a meridian of the bob.
def round_edge(a,b,delta):
    new=pt((Vector(V[a])+Vector(V[b]))*.5+Vector(delta),'head')
    for i in [k for k,f in enumerate(F) if a in f and b in f]:
        ia=F[i].index(a);ib=F[i].index(b)
        uv=(np.array(UV[i][ia])+UV[i][ib])*.5
        dup=F[i][:];tc=UV[i][:]
        dup[ia]=new;tc[ia]=uv
        F[i][ib]=new;UV[i][ib]=uv
        F.append(dup);UV.append(tc);C.append(C[i])
for k in range(1,22):
    a,b=hr[2][k],hr[3][k]
    x,y,z=V[b]
    t=sat((min(k,22-k)-1)/3)
    d=Vector((x,y,0)).normalized()*(6+7*t)
    d.z=-6
    round_edge(a,b,d)
smooth([i for r in hr[2:4] for i in r[1:-1]],.26,.48)
# Round the nose highlight and jaw.
for j in range(5,10):
    for k in range(5,10):
        i=fr[j][k]
        x,y,z=V[i]
        V[i]=(x,y+[-4,1,2,-2,-2][j-5]*exp(-(x/27)**2),z)
smooth(range(1909,1930),.34,.5)
# Ease two corners where the band meets the fringe
for i in [hr[-1][1],hr[-1][-2]]:
    x,y,z=V[i];V[i]=(x,y,z-7)
smooth(hr[0][1:-1],.38,.4)
