"""All surfaces lofted from edge loops. Dimensions below are millimetres."""
import math, numpy as np
from math import pi,sin,cos,exp,sqrt,radians,atan2,acos
A=lambda v:np.array(v,dtype=float)
def norm(v):return v/np.linalg.norm(v)
def sat(x):return max(0,min(1,x))
def sm(x):
    t=sat(x)
    return t*t*(3-2*t)
def mix(x,y,a):return x+(y-x)*a

# atlas boxes in texels (u across, v down)
boxes={'face':(5,5,277,265),'nape':(286,5,507,247),
       'armL':(5,274,296,324),'armR':(5,333,296,383),
       'footL':(305,256,507,316),'footR':(305,325,507,385),
       'leafL':(5,392,132,507),'leafR':(141,392,251,507)}
for k,name in enumerate(['stem','soleL','soleR']+['thorn'+str(j) for j in range(5)]):
    x,y=260+64*(k%4),394+61*(k//4)
    boxes[name]=(x,y,x+55,y+52)
# used for the explicit retopology
P=[];weights=[];parts=[];faces=[];attr=[];joins={}
def vert(p,w=None,tag='seed'):
    k=len(P);P.append(A(p));weights.append(w if w else {'body':1.});parts.append(tag)
    return k
def tri(name,vs,uv,data=None,shine=0):
    if len(vs)==4:
        p,q,r,s=[P[i] for i in vs]
        d02=np.linalg.norm(p-r);d13=np.linalg.norm(q-s)
        cut=[(0,1,2),(2,3,0)] if d02<d13 else [(0,1,3),(1,2,3)]
        for inds in cut:
            tri(name,[vs[i] for i in inds],[uv[i] for i in inds],None if data is None else [data[i] for i in inds],shine)
    else:
        faces.append(tuple(vs));attr.append((name,A(uv),A(uv if data is None else data),int(shine)))
def band(name,a,b,j,k,flip=False):
    # Longitudinal coordinates, closing seam along edge zero.
    assert len(a)==len(b) or len(b)==1
    for i in range(len(a)):
        l=(i+1)%len(a)
        u=i/len(a);v=(i+1)/len(a)
        if len(b)==1: points=[a[i],a[l],b[0]]; coords=[(j,u),(j,v),(k,(u+v)*.5)]
        else:points=[a[i],a[l],b[l],b[i]];coords=[(j,u),(j,v),(k,v),(k,u)]
        tri(name,points,coords)

# A little tension in the centre, one side drawn higher than the other.
angles=[0,7.25,14.5,22,30,39,50.5,62.5,76,90,103,116,129,142,155,167.5,180]
lat=[284,300,319,341,365,390,413,436,459,478,501,525,550,580,609,638,661,679,690,692]
brow=[411,406,393,379,374,373,385,410,434,443]
G={};coords={};src={};holes={}
def idx(i):return (i+16)%32-16
def index(i,j):return G[idx(i),j]
def buildpoint(i,j):
    i=idx(i);h=abs(i);s=-1 if i<0 else 1
    ang=radians(angles[h])*s
    y=lat[j]
    q=sm((9-h)/3)
    if h<=9:
        yb=brow[h]+(14 if s<0 else -3)*sm(h/3)*sm((9-h)/2)
        yy=[284,299,317,341,yb-49,yb-30,yb-17,yb,yb+17,yb+33,487,518,546,578,607,637,659,678,690]
        yy[3]=min(yy[3],max(yb-68,309))
        yy[2]=min(yy[2],yy[3]-12)
        yy[1]=min(yy[1],yy[2]-10)
        yy[10]=mix(yb+31,545,.41)
        yy[11]=mix(yb+31,545,.73)
        if h<=6:
            yy[13]=[578,572,566,563,552,543,550][h] if s>0 else [578,582,584,580,578,567,559][h]
            yy[12]=min(yy[13]-22,543)
            yy[11]=mix(yy[9],yy[12],.72)
            yy[10]=mix(yy[9],yy[12],.37)
            yy[14]=yy[13]+29
            yy[15]=yy[14]+29
            yy[16]=mix(yy[15],678,.56)
        y=mix(y,yy[j],q)
    v=math.asin((486-y)/206)
    rad=cos(v)
    # Coordinates on the clean turn. Kept apart from the geometric relief.
    tx=ang
    off=rad*sin(tx)
    fx=344+off*217-10*off**2
    bx=1438-off*213
    x=313*(rad**.96)*sin(tx)
    d=279*(rad**.96)*cos(tx)
    z=488+311*sin(v)
    if h<9:
        lift={3:2,4:-3,5:5,6:24,7:37,8:26,9:-2,10:0,11:5,12:9,13:-7,14:16,15:1,16:-4,17:4}.get(j,0)
        lift*=sm((9-h)/2.7)
        # broad cheek cushions
        if j in (11,12):lift+=11*exp(-((abs(fx-344)-97)/46)**2)
        if j==14 and s<0:lift-=7
        if h==0 and j in (11,12):lift+=6
        d+=lift*cos(tx*.74);x+=lift*sin(tx)*.74
    # Turn the lower coil up round the reverse, with a tucked letter corner.
    if h>=9:
        phase=(y-568+.32*(bx-1438)+13*sin((bx-1450)*.018))
        roll=math.cos(phase*.077)
        lift=10*roll+3*sin(v*17+tx*4)
        if h>=11 and y<550:
            # raised fold & wax impression
            plate=min(y-(438-.58*(bx-1378)),(1594+.38*(y-482))-bx,bx-(1377+.94*(y-439)),(536-.34*(bx-1487))-y)
            lift=mix(lift,14+4*sin(tx*13+v*6),sm((plate+12)/16))
            lift+=25*sm((62-math.hypot(bx-1534,y-477))/30)
        d+=lift*cos(tx)*rad;x+=lift*sin(tx)*rad
    if 7<=h<=11:
        lift=(7*cos((y-490)*.061+tx*3)+4*sin(y*.093-tx*4))*rad
        x+=s*lift*sm((3-abs(h-9))/2)
    if j==0:x,d,z=52*sin(ang),46*cos(ang),794+4*sin(ang*2)
    k=vert([x,-d,z]);G[i,j]=k;coords[k]=(i,j)
    src[k]=(ang,v)
def patch(i0,i1,j0,j1,key):
    for i in range(i0,i1):
        for j in range(j0,j1):
            assert (idx(i),j) not in holes
            holes[idx(i),j]=key
    return [index(i,j0) for i in range(i0,i1)]+[index(i1,j) for j in range(j0,j1)]+[index(i,j1) for i in range(i1,i0,-1)]+[index(i0,j) for j in range(j1,j0,-1)]
def head_uv(i,j,name):
    u=i if name=='face' else (i+32 if i<0 else i)
    u=u/18 if name=='face' else (u-16)/14
    # soften stretch toward the two ends
    v=[.001,.06,.122,.174,.219,.26,.3,.343,.39,.435,.487,.54,.594,.655,.716,.78,.84,.894,.952,1][j]
    if name=='face':
        v=[.001,.052,.095,.136,.173,.204,.239,.276,.315,.361,.45,.546,.633,.693,.753,.809,.862,.912,.955,1][j]
        u+=.044*sin(2*pi*u)*sm((v-.12)/.3)*sm((.92-v)/.3)
    taper=.47+.53*math.sin(v*pi)**.65
    return [.5+u*taper,v]
def shell(name,vs):
    uv=[];data=[]
    for k in vs:
        i,j=coords[k]
        uv.append(head_uv(i,j,name))
        t,v=src[k]
        if name=="nape" and t<0:t+=2*pi
        if j==19:t=0 if name=="face" else pi;uv[-1]=[.5,1]
        data.append([t,v])
    tri(name,vs,uv,data)
def bridge(j):
    def cols(j):
        if j==0:return [-9,-5,-1,3,6,9,13,17,20,23]
        if j==18:return list(range(-9,24,2))
        return list(range(-9,24))
    top=cols(j);bot=cols(j+1)
    for a,b in zip(top,top[1:]):
        name='face' if a<9 else 'nape'
        if j==18:
            shell(name,[index(a,j),index(b,j),tip]);continue
        if j==17:
            if (a+9)%2:continue
            m=index(a+1,j)
            shell(name,[index(a,j),m,index(a,j+1)])
            shell(name,[m,index(a+2,j+1),index(a,j+1)])
            shell(name,[m,index(a+2,j),index(a+2,j+1)])
            continue
        if (idx(a),j) in holes:continue
        if b==a+1:
            shell(name,[index(a,j),index(b,j),index(b,j+1),index(a,j+1)])
        else:
            mid=(a+b)//2
            for i in range(a,b):
                shell(name,[index(a if i<mid else b,j),index(i+1,j+1),index(i,j+1)])
            shell(name,[index(a,j),index(b,j),index(mid,j+1)])
for j in range(19):
    cols=[-9,-5,-1,3,6,9,13,17,20] if j==0 else range(-9,23,2 if j==18 else 1)
    for i in cols:buildpoint(i,j)
tip=vert((0,0,177));coords[tip]=(0,19);src[tip]=(0,-pi*.5)
for s in [-1,1]:
    for h in [8,9,10]:
        for j,z in [(7,606),(8,579),(11,416),(12,377)]:
            k=index(s*h,j)
            P[k][2]=mix(P[k][2],z,1 if h==9 else .8)
            if h==8:
                P[k][1]=min(-79,P[k][1])
    for h in range(1,7):
        for j in range(15,18):
            k=index(s*h,j)
            if h>3:
                u=(h-3)/3
                P[k]=mix(P[k],A([s*[170,129,76][j-15],[-158,-140,-107][j-15],[270,236,203][j-15]]),u)
    for h in (12,13):
        for j in range(15,18):
            k=index(s*h,j)
            P[k]=mix(P[k],A([s*[168,127,70][j-15],[143,119,91][j-15],[266,231,201][j-15]]),1 if h==12 else .46)
for i in range(-9,23,2):
    k=index(i,18)
    P[k]=A([53*sin(i*pi/16),-53*cos(i*pi/16),185])

def eyes(s):
    ring=patch(1,5,9,12,'eye') if s==1 else patch(-5,-1,9,12,'eye')
    # the socket perimeter wraps under the heavy brow
    cx,cy=(424,471) if s>0 else (264,477)
    # The change to the shining material sits right on the amber rim.
    path=[(-42,-28),(-25,-44),(0,-52),(25,-47),(42,-30),(50,-8),
          (48,15),(36,37),(14,51),(-12,52),(-33,40),(-46,22),(-50,6),(-49,-11)]
    if s<0:path=[path[(4-u)%len(path)] for u in range(len(path))]
    rim=[(23,439),(48,422),(79,406),(112,404),(139,420),(148,456),(145,498),
         (135,536),(108,541),(79,542),(48,540),(22,527),(19,498),(18,466)]
    if s<0:
        rim=[(x,y+(6 if i>4 else [5,7,10,11,9][i])) for i,(x,y) in enumerate(rim)]
        rim=[rim[(4-u)%len(rim)] for u in range(len(rim))]
    for k,(x,y) in zip(ring,rim):
        a=x*s/217;a+=.046*a*a
        v=math.asin((486-y)/206)
        t=math.asin(a/cos(v))
        src[k]=(t,v)
        P[k]=A([313*a,-279*cos(v)*cos(t)+5-11*sm((452-y)/23),488+311*sin(v)])
    uv=[A(head_uv(*coords[n],'face')) for n in ring]
    mid=A([.5+s*.188,.495])
    def eyept(x,y,bump):
        fx=x+cx;fy=y+cy
        v=math.asin((486-fy)/206)
        a=(fx-344)/217;a+=.046*a*a
        t=math.asin(a/cos(v))
        d=279*cos(v)**.96*cos(t)+bump
        k=vert([313*cos(v)**.96*sin(t),-d,488+311*sin(v)],tag='eye')
        src[k]=(t,v)
        return k
    another=[]
    for l,(dx,dy) in enumerate(path):
        another.append(eyept(dx*s,dy,1))
    for cycle in range(2):
        nxt=[]; nuv=[]
        for l,(dx,dy) in enumerate(path):
            if cycle==0:k=another[l]
            else:k=eyept(dx*s*.67,dy*.67,15)
            nxt.append(k)
            frac=(1 if cycle==0 else .67)
            radial=A([dx*s*.00213,dy*.00209])
            nuv.append(mid+frac*radial)
        for i in range(len(ring)):
            l=(i+1)%len(ring)
            vs=[ring[i],ring[l],nxt[l],nxt[i]]
            tri('face',vs,[uv[i],uv[l],nuv[l],nuv[i]],[src[x] for x in vs],cycle)
        ring=nxt;uv=nuv
    pupil=eyept(0,0,23)
    for i in range(len(ring)):
        l=(i+1)%len(ring)
        vs=[ring[i],ring[l],pupil]
        tri('face',vs,[uv[i],uv[l],mid],[src[x] for x in vs],1)
for s in (-1,1):eyes(s)

# Generalised cylinders with parallel-transported frames. The first section
# is always an open perimeter from the existing seed.
def loft(name,loop,sections,tippos,bones=None,at=None,tw=0):
    o=np.mean([P[i] for i in loop],axis=0)
    pts=[o]+[A(q[:3]) for q in sections]+[A(tippos)]
    n=len(loop)
    prev=0
    axis=norm(pts[1]-o)
    radii=[P[i]-o for i in loop]
    sign=np.sign(np.dot(np.cross(radii[0],radii[1]),axis))
    start=sum(p*cos(k*2*pi/n) for k,p in enumerate(radii))
    across=sum(p*sin(k*2*pi/n)*sign for k,p in enumerate(radii))
    f=norm(start+np.cross(across,axis))
    for j,p in enumerate(pts[1:-1],1):
        ax=norm(norm(p-pts[j-1])+norm(pts[j+1]-p))
        # Rodrigues transport
        rv=np.cross(axis,ax)
        f=norm(f+np.cross(rv,f)+np.cross(rv,np.cross(rv,f))/(1+np.dot(axis,ax)))
        axis=ax
        g=np.cross(ax,f)
        nxt=[]
        for k in range(n):
            th=sign*k*2*pi/n+tw*j
            rad=sections[j-1][3]*(1+.048*cos(2*th+j*.8))
            nxt.append(vert(p+rad*(f*cos(th)+g*sin(th)),None if bones is None else bones[j-1],tag=name))
        t=at[j-1] if at else j/(len(pts)-1)
        band(name,loop,nxt,prev,t)
        prev=t;loop=nxt
    if name.startswith('thorn'):
        # Roll the point over a small four-sided crown.
        v=norm(A(tippos)-pts[-2])
        f=norm(f-v*np.dot(v,f))
        g=np.cross(v,f)*sign
        base=A(tippos)-v*11
        cap=[vert(base+12*(f*cos(k*pi*.5)+g*sin(k*pi*.5)),tag=name) for k in range(4)]
        for k in range(4):
            a,b,c=loop[k*2],loop[k*2+1],loop[(k*2+2)%8]
            l,r=cap[k],cap[(k+1)%4]
            u=k*.25
            tri(name,[a,b,l],[(prev,u),(prev,u+.125),(.92,u)])
            tri(name,[b,r,l],[(prev,u+.125),(.92,u+.25),(.92,u)])
            tri(name,[b,c,r],[(prev,u+.125),(prev,u+.25),(.92,u+.25)])
        loop=cap;prev=.92
    end=vert(tippos,None if bones is None else bones[-1],tag=name)
    band(name,loop,[end],prev,1)

def arm(s):
    suffix='R' if s>0 else 'L'
    name='arm'+suffix
    loop=patch(8,10,9,10,name) if s>0 else patch(-10,-8,9,10,name)
    joins[name]=loop
    for k in loop:
        i,j=coords[k]
        a=abs(i)-9
        P[k]=A([s*(310-7*abs(a)),a*59-14,499+(1 if j==9 else -1)*(50-19*abs(a))])
    # outward crest, hanging curve then curled golden tip
    path=[(349,-31,514,41),(381,-46,533,39),(419,-60,546,36),
          (455,-74,545,34),(491,-92,539,32),(527,-116,509,30),
          (550,-143,469,28),(561,-161,426,26),(558,-179,386,25),
          (541,-202,347,24),(525,-227,313,23),(523,-249,272,23),
          (539,-276,238,23),(571,-297,222,22),(606,-312,224,22),
          (636,-321,241,21),(659,-325,270,19),(671,-324,299,15)]
    path=[(x,y,z+offset,r) for (x,y,z,r),offset in zip(path,[0,0,0,0,0,0,0,3,12,27,45,58,68,73,74,74,74,74])]
    def wt(w,t):
        return {'body':1-w,'arm'+suffix:w*(1-t),'whip'+suffix:w*t}
    ws=[wt(v,0) for v in (.13,.31,.514,.695,.842)]+[wt(.955,.025)]+[wt(1,v) for v in (.195,.485,.79,.95)]+[wt(1,1)]*9
    for k in loop:weights[k]=wt(.035,0)
    loft(name,loop,[(s*x,y,z,r) for x,y,z,r in path],(s*673,-320,398),ws,tw=.067)
for s in (-1,1):arm(s)

def root_frame(p):
    # Tapering, handed coordinate frame around the bent rootstock.
    x,y,z=np.asarray(p).T
    f=np.clip((z-47)/114,0,1)
    X=np.abs(x)-175+19*f
    Y=(y+37-19*f)*.94
    a=np.arctan2(X,-Y)
    twist=a+(z-75)*.015+.133*np.sin(z*.058)+.13*np.sign(x)
    return X,Y,a,twist

def foot(s):
    suffix='R' if s>0 else 'L'
    name='foot'+suffix
    loop=patch(7,11,15,17,name) if s>0 else patch(-11,-7,15,17,name)
    # starting at outer front, wrapping around through the heel
    if s<0:loop=[loop[(4-i)%12] for i in range(12)]
    base=[(186,-103,273),(211,-67,265),(215,-17,262),(207,37,263),(176,80,270),
          (133,84,235),(97,65,208),(78,31,196),(73,-14,191),(77,-58,200),(95,-88,212),(132,-109,235)]
    def w(a,b):return {'body':a,'leg'+suffix:(1-a)*(1-b),'foot'+suffix:(1-a)*b}
    for k,(x,y,z) in zip(loop,base):
        P[k]=A([x*s,y,z])
    # Asymmetric root bundle, wrapping under towards a small flat sole.
    sections=[
    [(185,-93,221),(208,-60,221),(214,-19,220),(207,21,222),(182,51,217),(146,60,204),(117,50,186),(99,24,175),(95,-16,170),(98,-52,174),(119,-84,184),(151,-97,202)],
    [(196,-88,169),(220,-57,169),(226,-17,165),(217,19,167),(194,44,162),(156,52,155),(129,43,145),(112,19,141),(106,-16,139),(110,-54,143),(126,-83,150),(160,-94,162)],
    [(209,-105,122),(237,-68,114),(242,-21,111),(227,25,111),(204,50,109),(164,57,110),(129,47,104),(105,19,100),(98,-24,102),(104,-69,109),(134,-102,114),(170,-113,118)],
    [(224,-121,83),(257,-91,80),(265,-34,77),(251,18,74),(212,52,71),(165,65,68),(123,57,66),(95,25,65),(81,-30,68),(92,-86,71),(127,-119,77),(174,-129,80)],
    [(224,-126,51),(261,-96,44),(267,-38,39),(260,16,41),(219,58,45),(164,72,45),(118,60,42),(87,22,39),(77,-41,38),(89,-95,43),(124,-127,51),(175,-138,54)],
    [(217,-109,33),(248,-83,23),(255,-35,9),(242,13,12),(210,44,21),(168,55,23),(123,42,20),(100,12,12),(92,-39,8),(102,-82,23),(132,-109,33),(174,-117,39)]]
    ts=[.147,.313,.5,.686,.852,1]
    # Seam on the inside of the heel, continuous grain all across the front.
    loop=loop[6:]+loop[:6]
    joins[name]=loop
    last=0
    for j,row in enumerate(sections):
        ring=[]
        for x,y,z in row[6:]+row[:6]:
            ring.append(vert([s*x,y,z],w([.52,.33,.17,.065,.018,0][j],[.05,.27,.62,.88,1,1][j]),tag=name))
        band(name,loop,ring,last,ts[j])
        last=ts[j];loop=ring
    # One uninterrupted patch for the underside, visible in wind.
    end=vert([s*175,-17,0],w(0,1),tag=name)
    inner=[vert([s*x,y,z],w(0,1),tag=name) for x,y,z in
           [(146,8,8),(125,-35,3),(175,-64,10),(227,-33,3),(202,10,9)]]
    def bottom(k):return [.5+(s*P[k][0]-175)/168,.5+(P[k][1]+31)/174]
    def under(*vs):
        tri('sole'+suffix,vs,[bottom(q) for q in vs])
    anchors=[0,2,5,8,10,12]
    for i,(a,b) in enumerate(zip(anchors,anchors[1:])):
        l,r=inner[i],inner[(i+1)%5]
        under(l,r,end)
        under(loop[a],loop[a+1],l)
        under(loop[b-1],loop[b%12],r)
        if b==a+2:under(loop[a+1],r,l)
        else:under(loop[a+1],loop[b-1],r,l)
for s in (-1,1):foot(s)

def crown(k,i,j,travel,turn):
    name='thorn'+str(k)
    loop=patch(i,i+2,j,j+2,name)
    mid=np.mean([P[n] for n in loop],axis=0)
    up=norm((mid-A((0,0,488)))/A((313,279,311))**2)
    travel=A(travel);turn=A(turn)
    for m,n in enumerate(loop):
        d=P[n]-mid
        # A broad foot following the skin, narrowing faster near the base.
        P[n]=mid+norm(d-up*np.dot(d,up))*(66 if m%2==0 else 61)+up*2
    main=mid+up*15
    sections=[(*main,44),(*(main+travel*.32),32),(*(main+travel*.82+turn*.08),20)]
    joins[name]=loop
    loft(name,loop,sections,main+travel+turn,at=[.2,.42,.75])
crown(0,-8,4,(-59,-12,62),(24,7,39))
crown(1,5,2,(44,-22,70),(48,5,-7))
crown(2,10,5,(66,16,52),(-5,2,40))
crown(3,-14,2,(-37,25,71),(16,-2,28))
crown(4,13,2,(26,13,77),(27,-4,24))

for j in range(19):bridge(j)

def sprout():
    ring=[index(i,0) for i in [-9,-5,-1,3,6,9,13,17,20]]
    joins['stem']=ring
    last=0
    for step,(x,y,z,r) in enumerate([(22,-2,822,40),(22,0,854,35),(4,3,885,35)]):
        nxt=[]
        for k in range(9):
            a=-pi*.5+k*2*pi/9
            nxt.append(vert([x+r*sin(a),y-r*cos(a),z+step*4*sin(a)],tag='stem'))
        t=[.29,.62,1][step]
        band('stem',ring,nxt,last,t)
        ring=nxt;last=t
    # Split the stem along its saddle. Alternate winding for the two blades.
    ridge=vert((0,1,908),tag='stem')
    left=[ring[2],ring[1],ring[0],ring[8],ring[7],ridge]
    right=[ring[2],ring[3],ring[4],ring[5],ring[6],ring[7],ridge]
    for s,loop in [(-1,left),(1,right)]:
        name='leafL' if s<0 else 'leafR'
        path=[(-52,-1,922,47,24),(-105,-4,939,83,34),(-172,-13,953,111,39),(-236,-23,959,120,44),(-292,-36,940,105,38),(-333,-48,904,77,32),(-357,-72,862,49,24),(-362,-98,823,26,16),(-354,-115,800,0,0)] if s<0 else [(42,16,925,38,24),(78,31,954,59,29),(124,77,976,75,32),(171,107,982,81,34),(217,136,973,67,29),(250,154,954,42,22),(267,160,931,22,16),(271,158,906,0,0)]
        last=0
        for j,(x,y,z,wide,thick) in enumerate(path[:-1]):
            p=A([x,y,z]);q=A(path[j+1][:3]);prev=A(path[j-1][:3] if j else [0,0,882])
            tangent=norm(q-prev)
            twist=(.79+.14*sin(j/7*pi)) if s<0 else (.83+.18*sin(j/7*pi))
            twist*=min((j+.6)/2.5,1)
            long=norm(A([tangent[0],tangent[1],0]))
            span=np.cross(A([0,0,1]),long)*s
            across=norm(np.cross(tangent,span)*s)
            side=cos(twist)*span+sin(twist)*across
            top=np.cross(tangent,side)*s
            nxt=[]
            for k in range(len(loop)):
                a=(k/(len(loop))*2*pi-pi*.20)
                v=-cos(a)
                h=-sin(a)
                new=p+side*wide*v+top*(thick*h-wide*.28*v*v)
                nxt.append(vert(new,tag=name))
            t=(j+1)/len(path)
            band(name,loop,nxt,last,t)
            loop=nxt;last=t
        band(name,loop,[vert(path[-1][:3],tag=name)],last,1)
sprout()

# remove unused vertices in extruded patches
used=sorted(set(x for f in faces for x in f))
remap=dict(zip(used,range(len(used))))
P=A([P[i] for i in used]);weights=[weights[i] for i in used];parts=[parts[i] for i in used]
faces=np.array([[remap[i] for i in f] for f in faces],int)
for i,(x,y,z) in enumerate(P):
    if parts[i]!='seed' or z>365:continue
    side='L' if x<0 else 'R'
    t=sm((356-z)/193)*sm((abs(x)-15)/84)
    weights[i]={'body':1-t*.56,'leg'+side:t*.56}
print('geometry',len(P),len(faces))

def relax():
    # Fair the topology where loops fork. Preserve the brow crest and roots.
    a,b=np.unique(np.sort(np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1),axis=0).T
    counts=np.bincount(np.r_[a,b])
    x,y,z=P.T
    seed=np.array(parts)=='seed'
    strength=.60*seed*(z<282)*np.clip((287-z)/32,0,1)
    strength+=.25*seed*(z>300)*(np.abs(x)>265)
    strength+=.17*seed*(z>600)*(z<772)*(y>-190)*(np.abs(x)<266)
    strength+=.11*seed*(np.abs(x)>135)*(y<-190)*(z>490)
    for i in range(6):
        d=P[b]-P[a]
        grad=np.zeros_like(P)
        np.add.at(grad,a,d);np.add.at(grad,b,-d)
        P[:]+=strength[:,None]*grad/counts[:,None]
    # More space between the back-left shoulder thorn and the postmark
    for i,k in enumerate(parts):
        if k=='thorn3': P[i]+=[-12,1,12]
    # Facets of a folded letter lodged beneath the uppermost wrap, the
    # raised wax impression, and a channel to separate paper from vine.
    for i,j,oy in [(-14,4,-16),(-15,4,-12),(-13,4,-9),(-14,5,27),
                   (-15,5,7),(-16,5,-12),(-14,6,19),(-15,6,9),(-16,6,7),
                   (-14,9,18),(-15,9,9),(-14,10,16),(-15,10,11)]:
        P[remap[index(i,j)],1]+=oy
    # low, rounded belly and stout, very short legs
    for i,(x,y,z) in enumerate(P):
        if seed[i] or parts[i]=='eye':
            P[i,0]*=1+.067*sm((705-z)/170)*sm((336-abs(x))/67) + .051*sm((435-z)/173)
            P[i,2]-=41*sm((502-z)/262)
        if parts[i].startswith('foot'):
            P[i,2]-=41*sm((z-66)/143)
            P[i,0]*=1+.049*sm((z-97)/128)
            P[i,1]+=9*sm((z-88)/144)
            X,Y,theta,t=root_frame(P[i])
            relief=sm((169-P[i,2])/57)*sm((P[i,2]-16)/29)
            # The two heaviest strands pass over a countertwist.
            outer=cos(2*t)
            inner=cos(4*theta-.044*P[i,2]+.8)
            d=relief*(10*outer+7*inner*(1-outer)*.5-6*exp(-((outer-.03)/.27)**2))
            P[i]+=A([np.sign(x)*sin(theta)*d,-cos(theta)*d,relief*3*sin(t*3)])
    # Open out narrow triangles in the socket rim and crown transitions.
    for i in range(32):
        if i<21:
            for k in range(3):
                u,v,w=np.roll(faces,k,axis=1).T
                axis=P[w]-P[v]
                t=np.clip(np.sum(axis*(P[u]-P[v]),1)/np.sum(axis*axis,1),0,1)
                h=P[u]-P[v]-axis*t[:,None]
                q=np.maximum(0,10.8/np.linalg.norm(h,axis=1)-1)
                push=h*(.37*q)[:,None]
                np.add.at(P,u,push)
                np.add.at(P,v,-push*(1-t[:,None]))
                np.add.at(P,w,-push*t[:,None])
        d=P[b]-P[a]
        r=np.linalg.norm(d,axis=1)
        out=d*np.maximum(0,14.35/r-1)[:,None]*.41
        np.add.at(P,a,-out)
        np.add.at(P,b,out)
relax()
