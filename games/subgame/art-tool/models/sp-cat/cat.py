"""Continuous patch cage. Construction grid is in half-centimetres, Z up.
Every boundary is shared, including the material splits at the knitwear."""
import bmesh
import collections
V=[]; W=[]; F=[]; U=[]; regions=[]
pi2=pi*2
def v(p,w):
    V.append(tuple(p))
    if type(w)==str:w={w:1}
    W.append({n:a/sum(w.values()) for n,a in w.items() if a>0})
    return len(V)-1
def wt(a,b,t):
    t=min(1,max(t,0));return {a:1-t,b:t}
def blend(a,b,t):return a+(b-a)*t
def at(a,i):return a[i%len(a)]
def P(i):return Vector(V[i])
def poly(name,vs,uv):
    assert len(set(vs))==len(vs)
    F.append(vs);U.append(uv);regions.append(name)
def span(n):return [i/n for i in range(n+1)]
def stitch(name,a,b,y0,y1,lo=0,hi=1,skip=()):
    # Advance along both boundaries. Unequal counts allow resolution changes.
    i=j=0;m=len(a)-1;n=len(b)-1
    while i<m or j<n:
        t=(i+1)/m;u=(j+1)/n
        ids=[a[i]];uv=[(i/m,y0)]
        di=i<m and (j==n or t<=u+1e-5)
        dj=j<n and (i==m or u<=t+1e-5)
        skipface=i in skip
        if di:
            i+=1;ids.append(a[i]);uv.append((t,y0))
        if dj:
            ids.append(b[j+1]);uv.append((u,y1))
        ids.append(b[j]);uv.append((j/n,y1))
        if dj:j+=1
        if not skipface:poly(name,ids,[(blend(lo,hi,x),y) for x,y in uv])
def shift(r,k):return r[k:]+r[:k]
def closed(r):return r+[r[0]]
def strip(name,rs,ys=None,cut=0,holes=[]):
    if ys is None:ys=span(len(rs)-1)
    for j,(a,b) in enumerate(zip(rs,rs[1:])):
        skip=[(i-cut)%len(a) for i0,i1,j0,j1 in holes if j0<=j<j1 for i in range(i0,i1)]
        stitch(name,closed(shift(a,cut%len(a))),closed(shift(b,cut%len(b))),ys[j],ys[j+1],skip=skip)
def cap(name,ring,c,y0,y1,cut=0):
    n=len(ring)
    for i in range(n):
        poly(name,[at(ring,i+cut),at(ring,i+1+cut),c],[(i/n,y0),((i+1)/n,y0),((i+.5)/n,y1)])
def patch(rows,x0,x1,y0,y1):
    return ([at(rows[y0],i) for i in range(x0,x1)] + [at(rows[j],x1) for j in range(y0,y1)] +
            [at(rows[y1],i) for i in range(x1,x0,-1)] + [at(rows[j],x0) for j in range(y1,y0,-1)])
def oval(n,r,d,z,weights,cx=0,cy=0):
    return [v((cx+r*sin(i*pi2/n),cy-d*cos(i*pi2/n),z),weights) for i in range(n)]
def report(name):
    print(name,len(V),'vertices',sum(len(f)-2 for f in F),'triangles so far')
def clamp(x):return max(0,min(1,x))
def bell(x):return exp(-x*x)
def sc(t):return clamp(t)**2*(3-2*clamp(t))

# Cheek and forehead span. Extra loops follow both the lid and the lip line.
# Ring zero runs through the underside of the chin.
na=24; nb=16
theta=[i*pi/na for i in range(-12,13)]+[pi/2+i*pi/nb for i in range(1,nb)]
angles=[theta[(i+12)%40] for i in range(40)]

def bandline(t):
    return 440+96*max(cos(t),0)**.88-18*max(-cos(t),0)**1.3+3*sin(t)
def lip(x):
    r=abs(x)/48
    return 404-5*sin(r*pi)+8*r**4+.1*x
def eye(x):
    f=clamp((abs(x)-32)/84)
    return 445+(.105*x)+(.10*abs(x)-7.5)+3*f, max(0,sin(pi*f))**.77
def facepoint(i,j):
    t=angles[i];s=sin(t);c=max(0,cos(t));ab=abs(s)
    # sculpt a generously flattened face and a pear-shaped jaw
    w=[89,124,145,158,164,167,169,170,170,170,169,167,165,162,159,156]
    h=[83,105,125,138,144,144,145,144,142,141,138,136,133,130,127,124]
    x=w[j]*s
    if j>=2:
        # Denser central grid. Hold eye corners at common x across the blink.
        grid=[0,13,25,36,49,65,82,99,114,131,149,163,170]
        ax=abs(i if i<=12 else i-40)
        x=math.copysign(blend(w[j]*ab,grid[ax]*min(1,w[j]/170) if ax>=9 else grid[ax],min(1,(j-1)/3,(15-j)/4)),s)
    a=abs(x)
    if j<4:z=[349,359,373,386][j]
    else:
        e,k=eye(x)
        b=bandline(t)
        r=clamp(a/49)
        center=lip(min(49,max(-49,x)))
        lower=e-14*k
        upper=e+13*k
        zone=[center-1.3*(1-r**3),center+1.15*(1-r**3)+3*r**4,
              418+.055*x,429+.065*x,lower,upper,upper+10,blend(upper,b,.44),blend(upper,b,.60),blend(upper,b,.76),blend(upper,b,.89),b]
        # Smooth the mouth into the corners of the muzzle. Keep clearance between rows.
        if j in (4,5) and abs(i if i<=12 else i-40)==4:zone[0]=zone[1]=lip(x)
        zone[0]=blend(zone[0],397,sc((a-49)/37))
        zone[1]=blend(zone[1],408,sc((a-49)/37))
        for k0 in range(10,0,-1):
            zone[k0]=min(zone[k0],zone[k0+1]-5)
        for k0 in range(1,11):
            if k0!=1 or ax!=4:zone[k0]=max(zone[k0],zone[k0-1]+(2 if k0<3 else 5))
        # Keep the nose fundus broad even where the eye rows converge
        if a<36:
            for k0,zz in enumerate([417,428,437,450,465,480,495,508,521],2):
                zone[k0]=blend(zone[k0],zz,1-sc(a/36))
        z=blend(zone[j-4],386+(b-386)*((j-3)/12)**.85,sc((a-115)/40))
        if ax==8 and j>=8:
            z=blend(463 if x>0 else 441,b,[0,.042,.25,.42,.58,.73,.87,1][j-8])
        if ax==9 and j in (8,9,10):z+= (11 if x>0 else 3)
        if ax==3 and j in (8,9):z=e+(1 if j==9 else -1)
    y=-h[j]*max(0,1-(x/w[j])**2)**.45
    if j>=3:
        # whisker pads, chin, nose bridge, and round orbital cushions
        y-=22*bell(x/55)*bell((z-418)/38)
        y-=10*bell((a-24)/22)*bell((z-417)/16)
        y-=11*bell(x/20)*bell((z-429)/11)
        y-=10*bell(x/67)*bell((z-390)/24)
        y-=7*bell((a-75)/37)*bell((z-458)/33)
        y+=4*bell((a-45)/10)*bell((z-410)/9)
    return x,y,z
stage('mouth')
front=[]
topweight=wt('neck','head',.82)
for j in range(16):
    rr=[]
    for i in range(-12,13):
        x,y,z=facepoint(i%40,j)
        if 3<=abs(i)<=8 and j==9:
            y=V[front[8][i+12]][1]
        side='.L' if i>0 else '.R'
        ww='head' if j>0 else topweight
        if 0<j<8:ww=facew(i,j)
        if 9<=j<=11 and 3<=abs(i)<=8:
            k=(facepoint(i%40,9)[2]-V[front[8][i+12]][2]-.2)/29
            ww=wt('head','lid'+side,[0,1,.94,.37][j-8]*k)
        if 11<=j<=14 and 2<=abs(i)<=7:
            ww=wt('head','brow'+side,[.28,1,1,.44][j-11]*[.12,.85,1,1,.9,.2][abs(i)-2])
        if j==5 and abs(i)==4:rr.append(front[4][i+12])
        else:rr.append(v((x,y,z),ww))
    front.append(rr)
fy=[0,.078,.151,.218,.28,.307,.36,.411,.467,.576,.625,.706,.797,.86,.926,1]
for j in range(15):
    for i in range(24):
        if 3<=j<=5 and 8<=i<16:continue
        vr=[front[j][i],front[j][i+1],front[j+1][i+1],front[j+1][i]]
        tex=[(i/24,fy[j]),((i+1)/24,fy[j]),((i+1)/24,fy[j+1]),(i/24,fy[j+1])]
        if vr[0]==vr[-1]:vr.pop();tex.pop()
        if vr[1]==vr[2]:vr.pop(2);tex.pop(2)
        poly('face',vr,tex)
muzzle()
# Nape. Reduce rear sampling through the middle cheek.
back=[]
for j in [0,1,2,3,5,8,11,13,15]:
    x,_,z=V[front[j][-1]];rows=[front[j][-1]]
    for i in range(13,28):
        t=angles[i]; zz=349+(bandline(t)-349)*(z-349)/(bandline(pi/2)-349)
        rows.append(v((x*sin(t),-x*.828*cos(t),zz),topweight if j==0 else 'head'))
    rows.append(front[j][0]);back.append(rows)
    if len(back)>1:
        l=len(back)-2
        start=[0,1,2,3,5,8,11,13][l]
        if j-start==1:stitch('nape',back[-2],rows,l/8,(l+1)/8)
        else:
            stitch('nape',back[-2][1:-1],rows[1:-1],l/8,(l+1)/8,1/16,15/16)
            for k in [0,-1]:
                ends=[front[q][-1 if k==0 else 0] for q in range(start,j+1)]
                a,b=(1,0) if k==0 else (15,16)
                va=back[-2][1 if k==0 else -2];vb=rows[1 if k==0 else -2]
                for g in range(j-start):
                    mid=va if g<(j-start)/2 else vb
                    poly('nape',[ends[g],ends[g+1],mid],[(b/16,(l+g/(j-start))/8),(b/16,(l+(g+1)/(j-start))/8),(a/16,(l+(mid==vb))/8)])
                poly('nape',[va,vb,ends[(j-start+1)//2]],[(a/16,l/8),(a/16,(l+1)/8),(b/16,(l+((j-start+1)//2)/(j-start))/8)])
bottom=shift(front[0]+back[0][1:-1],12)
upper=shift(front[-1]+back[-1][1:-1],12)
report("mask")
if "detail" in args:
 for j in range(16):print(j,' '.join('%4.0f'%V[i][2] for i in front[j]))
 print('side y',[round(V[i][1]) for i in front[8]])

# Rolled knitted band and crown, with two sockets. The visible edge curves
# high above the forehead and scoops under both ears around the nape.
bands=[upper]; crown=[]
for j in range(10):
    row=[]
    for t in angles:
        b=bandline(t);f=max(0,cos(t));bk=max(0,-cos(t))
        r=[163,174,177,170,158,145,124,99,74,48][j]
        h=[134,143,148,142,131,124,111,94,73,48][j]-[3,9,28,51,63,70,68,54,36,17][j]*f**2
        z=[b-3,b+7,b+39-10*f,b+66-21*f,b+74-22*f,b+71-23*f,540+49*f-35*bk,568+29*f-29*bk,587+13*f-19*bk,600-8*bk][j]
        row.append(v((r*sin(t),-h*cos(t),z),'head'))
    if j<5:bands.append(row)
    else:crown.append(row)
strip('band',bands,[0,.09,.21,.55,.86,1],20)
crown=[bands[-1]]+crown
strip('cap',crown,[0,.09,.33,.6,.82,1],20,[(9,15,1,4),(-15,-9,1,4)])
for s,side in [(1,'.L'),(-1,'.R')]:
    base=patch(crown,9,15,1,4) if s>0 else patch(crown,-15,-9,1,4)
    if s<0:base=[at(base,6-i) for i in range(18)]
    ear=[base]
    for j,(cx,cz,r,d,sl,weight) in enumerate([(126,563,42,42,-.69,.0),(134,586,41,35,-.55,.18),(144,601,33,27,-.41,.62),(146,620,21,17,-.24,1),(147,629,11,10,-.13,1)]):
        row=[]
        for i in range(18):
            a=(i-3)*pi/9
            u=r*cos(a);y=d*sin(a)+u*.32
            y+=max(0,-sin(a))**4*[7,12,10,4,1][j]
            w=wt('ear1'+side,'ear2'+side,weight) if j else wt('head','ear1'+side,.68)
            row.append(v((s*(cx+u),y-4,cz+sl*u),w))
        ear.append(row)
    name='ear'+side
    strip(name,ear,[0,.22,.47,.705,.86,.946],8)
    cap(name,ear[-1],v((s*146,-3,632),'ear2'+side),.946,1,8)
puff=[crown[-1]]
for j,(z,r) in enumerate([(603,57),(620,65),(642,64),(661,53),(676,34),(682,16)]):
    row=[]
    for i in range(16):
        t=i*pi2/16
        m=r*(1+.045*sin(5*t+j*2)+.026*cos(3*t+j))
        row.append(v((m*sin(t)-3,-m*cos(t)+4,z+1.9*cos(4*t+j)),'head'))
    puff.append(row)
strip('puff',puff,[0,.09,.25,.43,.605,.78,.919])
cap('puff',puff[-1],v((-4,5,683),'head'),.919,1)
report('beanie')


# Belly, legs and feet. Crotch is a single bridge joining the inner thigh loops.
body=[]
for j,(z,rx,ry,dy,w) in enumerate([
  (109,101,76,-3,'hips'),(132,111,99,-3,'hips'),(157,115,108,-5,wt('hips','spine',.24)),
  (184,113,107,-6,wt('hips','spine',.52)),(210,108,101,-5,wt('hips','spine',.86)),
  (226,104,95,-4,wt('spine','chest',.44)),(250,100,86,-3,wt('spine','chest',.83)),
  (273,96,80,-2,'chest'),(287,90,75,-1,'chest'),(294,82,74,0,wt('chest','neck',.18))]):
    row=oval(24,rx,ry,z,w,cy=dy)
    for i,a in enumerate(row):
        x,y,z1=V[a]
        if j==0:z1-=17*(1-abs(x)/105)
        if j==1:z1-=9*(1-abs(x)/111)
        if i in [4,8,16,20] and 5<j<8:
            y*=.93
            W[a]=wt('chest','shoulder'+('.L' if x>0 else '.R'),.43)
        if i in [5,6,7,17,18,19] and j in [5,8]:
            side='.L' if x>0 else '.R'
            W[a]={'shoulder'+side:.32,'arm1'+side:.23,'chest':.45}
        V[a]=(x,y,z1)
    body.append(row)
strip('torso',body,[0,.126,.25,.37,.5,.59,.714,.833,.923,1],6,[(4,8,5,8),(16,20,5,8),(10,14,1,4)])
bridge=[v((0,y,84+abs(y)*.082),'hips') for y in [37,-2,-41]]
for s,side in [(1,'.L'),(-1,'.R')]:
    footname='leg'+side
    start=[at(body[0],s*i) for i in range(13)]+bridge
    for idx in start[2:11]:
        q=sc((abs(V[idx][0])-28)/75)
        W[idx]=wt('hips','leg1'+side,.56*q)
    leg=[start]
    for j,(z,cx,cy,rx,ry,w) in enumerate([
        (90,55,-1,48,57,wt('leg1','leg2',.18)),(71,56,0,46,49,wt('leg1','leg2',.70)),
        (58,57,0,45,48,wt('leg2','foot',.26)),(56,61,-15,49,60,wt('leg2','foot',.66)),
        (50,64,-25,56,74,'foot'),(37,66,-30,61,82,'foot'),(22,66,-31,63,85,'foot'),
        (10,66,-31,60,82,'foot'),(2.5,66,-30,54,77,'foot'),(0,66,-28,42,62,'foot')]):
        ring=[]
        for i in range(16):
            t=(i-2)*pi/8;sn=sin(t);cs=cos(t)
            if j>=3 and 0<=i<=5:
                t=([-45,-21,0,21,45,69][i])*pi/180
                sn=sin(t);cs=cos(t)
            lobes=(1 if i in [1,3] else 0)*[0,0,0,0,.48,.99,1,.97,.65,0][j]
            x=(cx+rx*sn+max(0,cs)*max(0,j-2)*.65)
            y=cy-ry*cs+lobes*9
            zz=max(0,z-lobes*4)+max(0,cs)*[0,0,0,1,4,4,0,0,0,0][j]
            if j==0:zz-=15*max(0,-sn)
            elif j==1:zz-=5*max(0,-sn)
            if j==3:zz-=6*max(0,-cs)
            ww={k+side:val for k,val in w.items()} if type(w)==dict else wt('foot'+side,'toe'+side,.96*sc((-y-43)/51))
            if j==0: ww={k:val*.83 for k,val in ww.items()};ww['hips']=.17
            ring.append(v((s*x,y,zz),ww))
        leg.append(ring)
    # Pad the hip and knee gradients out over the full depth of the
    # haunch. A short hard transition buckles the inner thigh on a stride.
    for j,r in enumerate(leg[1:6]):
        for k,idx in enumerate(r):
            x,y,z=V[idx]
            t=clamp(abs(x)/39)
            hip=[.31+.23*(1-t),.115+.105*(1-t),.04,0,0][j]
            shin=[.18,.51,.76,.88,.95][j]
            foot=[0,.04,.20,.46,.78][j]
            W[idx]={key+side:w*(1-hip) for key,w in [('leg1',1-shin),('leg2',shin-foot),('foot',foot)] if w>0}
            if hip:W[idx]['hips']=hip
    for j,r in enumerate(body[:3]):
        for idx in r:
            x,y,z=V[idx]
            if x*s<.01:continue
            value=clamp(abs(x)/45)**.76
            thigh=[.52,.255,.075][j]*value
            knee=[.073,.015,0][j]*value
            base={'hips':.76,'spine':.24} if j==2 else {'hips':1}
            W[idx]={k:t*(1-thigh-knee) for k,t in base.items()}
            W[idx]['leg1'+side]=thigh
            if knee:W[idx]['leg2'+side]=knee
    strip(footname,leg,[0,.12,.21,.27,.355,.468,.573,.656,.714,.782,.856],10)
    cap(footname,leg[-1],v((s*66,-28,0),'foot'+side),.856,1,10)
report('toes')

# Swept plush tail, initially perpendicular to the rump, with a taper
# at the hinge and a fuller curl at the cream tip.
tailbase=patch(body,10,14,1,4)
# patch runs from +x at its lower right to -x to +z. phase -45 degrees
tailrows=[tailbase]
tailpath=[(0,93,167),(-4,122,156),(-17,149,142),(-44,170,129),(-80,185,120),
 (-121,195,121),(-161,201,133),(-197,202,158),(-228,202,196),(-247,200,240),
 (-249,197,282),(-237,194,318),(-214,191,344),(-189,188,357),(-171,186,360),(-156,185,360)]
rad=[30,29,29,29,29,30,31,32,33,34,35,36,37,34,25,13]
centers=[Vector(p) for p in tailpath]
normal=Vector((1,0,0))
for j,center in enumerate(centers[1:],1):
    t=(centers[min(j+1,len(centers)-1)]-centers[j-1]).normalized()
    normal=(normal-t*normal.dot(t)).normalized()
    up=normal.cross(t)
    w=wt('hips','tail1',.79) if j==1 else wt('tail1','tail2',sc((j-3)/4)) if j<8 else wt('tail2','tail3',sc((j-8)/4))
    ring=[]
    for i in range(14):
        a=(i-2)*pi/7
        ring.append(v(center+rad[j]*(-sin(a)*normal-cos(a)*up),w))
    tailrows.append(ring)
strip('tail',tailrows,[0,.067,.128,.198,.273,.354,.435,.515,.594,.673,.741,.799,.855,.906,.943,.978])
cap('tail',tailrows[-1],v((-151,185,360),'tail3'),.978,1)
report('tail')


# A-pose sleeves of fur. Each finger and the thumb branch out of the palm.
for s,side in [(1,'.L'),(-1,'.R')]:
    arm=[patch(body,4,8,5,8) if s>0 else [at(patch(body,16,20,5,8),4-i) for i in range(14)]]
    name='arm'+side
    axis=Vector((.69,-.12,-.714)).normalized()
    trans=Vector((-axis.z,0,axis.x)).normalized()
    across=trans.cross(axis)
    def paw(c,h,b,k=0):return Vector(c)+h*trans+b*across+k*axis
    def av(p,w):return v((s*p.x,p.y,p.z),{k+side:t for k,t in w.items()})
    for j,(xc,yc,zc,width,depth,ww) in enumerate([
        (107,0,250,34,39,wt('shoulder','arm1',.68)), (124,-2,237,33,36,wt('shoulder','arm1',.95)),
        (142,-4,223,32,34,wt('arm1','arm2',.23)), (152,-6,210,31,33,wt('arm1','arm2',.65)),
        (161,-9,198,30,32,wt('arm2','hand',.04)),(170,-12,189,30,33,wt('arm2','hand',.37)),
        (178,-16,180,32,37,wt('arm2','hand',.78)),(187,-19,171,33,41,wt('arm2','hand',.97)),
        (197,-21,161,31,43,wt('hand','fingers',.16)),(205,-23,151,25,44,wt('hand','fingers',.59))]):
        ring=[]
        for i in range(14):
            a=(i-2)*pi/7+.29*sc((j-4)/4)
            p=paw((xc,yc,zc),-width*cos(a),depth*sin(a))
            if j>=7:
                endH=[-24,-27,-27,-24,-18,0,18,24,27,27,24,18,0,-18]
                endB=[-15,-5,5,15,37,46,37,15,5,-5,-15,-37,-46,-37]
                p=p.lerp(paw((xc,yc,zc),endH[i],endB[i]),[.19,.62,1][j-7])
            if j==0:p.x=blend(p.x,118,.70);p.z=blend(p.z,252-32*cos(a),.63)
            if j==1:p.x=blend(p.x,129,.41);p.z=blend(p.z,239-31*cos(a),.38)
            ring.append(av(p,ww))
        arm.append(ring)
    strip(name,arm,[0,.146,.285,.395,.49,.58,.65,.72,.81,.90,1],5,[(-2,1,6,9)])
    # thumb pad turns towards the ball
    thumb=[patch(arm,-2,1,6,9)]
    for j,(h,b,k,r) in enumerate([(-27,-36,-2,20),(-33,-46,9,17.5),(-39,-49,19,14),(-40,-49,24,9)]):
        row=[]
        for i in range(12):
            a=(i-1.5)*pi/6
            p=paw((184,-17,176),h-r*sin(a)*.79-r*cos(a)*.49,b+r*sin(a)*.65-r*cos(a)*.65,k-r*cos(a)*.6)
            row.append(av(p,wt('hand','thumb',[.48,.91,1,1][j])))
        thumb.append(row)
    strip('thumb'+side,thumb,[0,.28,.56,.77,.908])
    cap('thumb'+side,thumb[-1],av(paw((184,-17,176),-41,-49,27),{'thumb':1}),.908,1)
    last=arm[-1]
    spans=[]
    for l,r in [(0,10),(3,7)]:
        spans.append([v(P(last[l]).lerp(P(last[r]),u)-Vector((s*1.5,0,-1.5)),wt('hand'+side,'fingers'+side,.57)) for u in [.32,.68]])
    bases=[[last[i] for i in [10,11,12,13,0]]+spans[0],last[:4]+spans[1]+last[7:11]+spans[0][::-1],last[3:8]+spans[1][::-1]]
    if s==1 and 'detail' in args:
        for i,idx in enumerate(last):
            d=P(idx)-Vector((205,-23,151))
            print('palm',i,round(d.dot(trans),2),round(d.dot(across),2),round(d.dot(axis),2))
    for n,base in enumerate(bases):
        c=sum((Vector((s*V[q][0],V[q][1],V[q][2])) for q in base),Vector())/len(base)
        rs=[base];key='digit'+str(n)+side
        for j,(k,scale) in enumerate([(8,.94),(16,.79),(21,.53)]):
            row=[]
            for idx in base:
                x,y,z=V[idx]
                d=Vector((s*x,y,z))-c
                q=Vector((s*x,y,z)).lerp(c,1-scale)
                # Inflate the pads around a round central axis.
                centerDir=(q-c).normalized()
                q=q.lerp(c+centerDir*(18.5*scale),.42 if n==1 else .45)
                q=paw(q,-j*1.1,(n-1)*.55*j,k*(1 if n==1 else .91))
                row.append(av(q,wt('hand','fingers',.91 if j==0 else 1)))
            rs.append(row)
        strip(key,rs,[0,.34,.62,.82])
        cap(key,rs[-1],av(paw(c,-3,0,24 if n==1 else 20),{'fingers':1}),.82,1)
report("paws")


# Knit roll. The scarf and bobble use shared cut edges, so there is no
# buried geometry. At export each team interface copies identical skin weights.
collar=[body[-1]]
for j,(z,w,d) in enumerate([(289,96,92),(295,107,102),(308,111,107),(318,104,99),(330,111,108),(342,108,103),(348,98,93)]):
    row=[]
    for i in range(24):
        t=i*pi/12
        # Align the top edge to nonuniformly spaced cheek vertices
        t1=(t*5/6 if i<=7 else t*1.25-.25*pi if i<=17 else t*5/6+pi/3)
        t=blend(t,t1,sc((j-3)/4))
        dz=(sin(t*2+j*.48)*2.4+sin(t+.4)*2.7)*(1-j/7)
        if j<4:ww=wt('chest','neck',[.28,.46,.68,.89][j])
        else:ww=wt('neck','head',[.24,.49,.71][j-4])
        row.append(v((w*sin(t),-d*cos(t),z+dz),ww))
    collar.append(row)
# The seam at column 12 of the 24-stitch scarf is at column 20 of the
# 40-stitch chin. Align them before the common 12-column cut in strip().
collar.append(shift(bottom,20-12))
strip('scarf',collar,[0,.091,.205,.347,.475,.601,.747,.88,1],12,[(-3,0,1,3)])
end=[patch(collar,-3,0,1,3)]
for j,(cx,y,z,w,d) in enumerate([(-42,-100,282,44,20),(-49,-111,268,44,18),(-57,-120,243,47,17),(-62,-123,217,49,16),(-64,-124,205,48,17),(-64,-123,196,43,13),(-64,-123,191,36,7)]):
    rr=[]
    for i in range(10):
        t=(i-1.5)*pi/5
        a=math.copysign(abs(sin(t))**.78,sin(t))
        b=math.copysign(abs(cos(t))**.64,cos(t))
        ww=wt('chest','neck',.22) if j==0 else wt('chest','spine',min(.68,.125*j))
        rr.append(v((cx+w*a,y+d*b-14*a,z-5*a+2*cos(i*3)),ww))
    end.append(rr)
strip('end',end,[0,.195,.315,.515,.699,.797,.877,.939])
cap('end',end[-1],v((-64,-124,189),wt('chest','spine',.68)),.939,1)
report('scarf')
team_names={'puff','scarf','end'}
# Relax the junctions and curved silhouettes while keeping the contact
# patches at the toes and the eyelid and smile loops exactly registered.
connections=[set() for _ in V]; influences=[set() for _ in V]
for region,vs in zip(regions,F):
    for a,b in zip(vs,vs[1:]+[vs[0]]):
        connections[a].add(b);connections[b].add(a)
        influences[a].add(region)
def relax(i):
    tag=influences[i];x,y,z=V[i]
    if not tag or z<2:return 0
    if 'face' in tag:
        if abs(x)<121 and y<0 and z>385:return 0
        return .34 if z>354 else .05
    if {'mouth','tongue'} & tag:return 0
    if 'nape' in tag:return .38 if z>354 else .08
    if 'scarf' in tag:return .095 if len(tag)<2 else .16
    if 'band' in tag:return .11
    if 'tail' in tag:return .42 if y<130 else .1
    if 'torso' in tag:return .56 if len(tag)>1 and z<287 else .37
    if 'end' in tag:return .2
    if 'puff' in tag:return .07
    if any(t.startswith('digit') for t in tag):return .29
    if any(t.startswith('leg') for t in tag):return .36 if z>60 else .12
    return .36
gain=[relax(i) for i in range(len(V))]
for iteration in range(3):
    V=[tuple(P(i).lerp(sum((P(j) for j in nn),Vector())/len(nn),gain[i])) if gain[i] else p for i,(nn,p) in enumerate(zip(connections,V))]
# A woven keeper at the back secures the two rolls to the nape. This
# narrow detail stays teal on both teams. Its end loops join torso and skull.
for j,q in enumerate(collar[1:-1],1):
    for k in (-1,0,1):
        p=P(q[12+k]);p.x=-k*24
        p.y=[90,106,111,110,111,105,93][j-1]-3*k*k
        V[q[12+k]]=tuple(p)
for idx,(tag,st) in enumerate(zip(regions,U)):
    if tag!='scarf':continue
    midpoint=sum(u if u<.5 else u-1 for u,y in st)/len(st)
    if abs(midpoint)<.042 and max(x for x,y in st)-min(x for x,y in st)<.1 and abs(st[0][0]-.5)>.3:
        U[idx]=[(.5+(10 if y==1 else 12)*(x if x<.5 else x-1),y) for x,y in st]
        regions[idx]='keeper'
