# Coordinates in mm, facing -Y. All loops run from the underside through the crown.
import math, numpy as np
from math import sin,cos,pi,sqrt,exp
P=[]; W=[]; faces=[]; UV=[]; charts=[]
def v(point,weights):
    P.append(np.array(point,dtype=float))
    W.append(weights if isinstance(weights,dict) else {weights:1.})
    return len(P)-1
def tri(a,b,c,tex,key):
    faces.append((a,b,c)); UV.append(tex); charts.append(key)
def dist(a,b):
    return np.linalg.norm(P[a]-P[b])
class Loop:
    def __init__(self,inds,t):
        self.inds=inds
        self.n=len(inds)
        self.t=t
    def __getitem__(self,i):
        return self.inds[(i+self.n//2)%self.n]
def loop(n,func,t):
    return Loop([func(2*pi*i/n,i) for i in range(-n//2,n//2)],t)
def pathuv(chart,t,u):
    if chart=='face':
        return [262+253*t*sin(2*pi*u),262+253*t*cos(2*pi*u)]
    if chart=='body':
        return [774+482*u,1015-t]
    dx=chart[-1]=='+'
    if chart.startswith('arm'):return [652+242*dx+228*u,9+t]
    if chart.startswith('stem'):return [63+127*dx+110*u,807+t]
    if chart.startswith('wood'):return [322+131*dx+116*u,807+t]
    if chart.startswith('leaf'):return [130+260*dx+242*u,534+t]
def join(a,b,chart,skip=()):
    # zipper unequal loops, pick the shorter diagonal
    i=j=0
    while i<a.n or j<b.n:
        x=a.inds[i%a.n]; y=b.inds[j%b.n]; X=a.inds[(i+1)%a.n]; Y=b.inds[(j+1)%b.n]
        uv=lambda k,f:pathuv(chart,k.t,f/k.n-.5)
        u=uv(a,i); U=uv(a,i+1); w=uv(b,j); V=uv(b,j+1)
        if a.n==1:
            if chart!='face':u=pathuv(chart,a.t,(j+.5)/b.n-.5)
            tri(x,Y,y,(u,V,w),chart)
            j+=1;i=1
        elif b.n==1:
            w=pathuv(chart,b.t,(i+.5)/a.n-.5)
            tri(x,X,y,(u,U,w),chart)
            i+=1;j=1
        elif (i+1)*b.n==(j+1)*a.n:
            if i-a.n//2 not in skip:
                if dist(x,Y)<dist(X,y):
                    tri(x,X,Y,(u,U,V),chart);tri(x,Y,y,(u,V,w),chart)
                else:
                    tri(x,X,y,(u,U,w),chart);tri(X,Y,y,(U,V,w),chart)
            i+=1;j+=1
        elif (i+1)*b.n<(j+1)*a.n:
            tri(x,X,y,(u,U,w),chart)
            i+=1
        else:
            tri(x,Y,y,(u,V,w),chart)
            j+=1
def mix(a,b,f):
    return {a:1-f,b:f} if 0<f<1 else (a if f<=0 else b)

# Concentric loops shape the muzzle, eye sockets and round apple cheeks.
def face(phi,a,i,n):
    r=sin(phi); c=cos(phi)
    z=r*cos(a); x=r*sin(a)
    X=222*x*(.948-.135*z+.085*exp(-((z+.32)/.38)**2))
    Z=511+194*z
    Y=-722-190*c+12*z
    def spot(x,z,rx,rz):
        return exp(-((abs(X)-x)/rx)**2-((Z-511-z)/rz)**2)
    Y+=c*(4*spot(90,35,72,73)-25*spot(89,41,62,55)-15*spot(0,-15,54,35)
          -25*spot(137,-50,69,57)+14*spot(0,-78,55,36)-9*spot(0,-130,59,25))
    return v((X,Y,Z),'head')
front=Loop([face(0,0,0,1)],0)
for deg,n in [(9,8),(17,16),(26,24),(37,28),(49,28),(61,28),(74,28),(90,28)]:
    new=loop(n,lambda a,i:face(deg*pi/180,a,i,n),deg/90)
    join(front,new,'face',(-2,1) if deg==90 else ())
    if deg==74:base1=new
    front=new
base2=front
print('face',len(P))
# Cross sections defined by crown, belly, half width, skin weights, distance in atlas
def section(n,t,top,bottom,rx,weight,flat=0):
    def pt(a,i):
        u=cos(a)
        y=(top[0]+bottom[0]+u*(top[0]-bottom[0]))/2
        z=(top[1]+bottom[1]+u*(top[1]-bottom[1]))/2
        x=rx*sin(a)*(1-flat*u+.037*cos(a)**2)
        return v((x,y,z),weight)
    return loop(n,pt,t)
# Nape and first three padded segments flow into a smaller rounded tail
body=[Loop(front.inds,0)]
specs=[
 (28, 36,(-652,697),(-690,322),206,1,.12),
 (22, 74,(-612,669),(-659,332),183,.91,.09),
 (20,106,(-584,626),(-634,340),144,.69,.04),
 (16,133,(-573,570),(-613,338),112,.51,.0),
 (16,151,(-563,548),(-600,317),114,.34,.0),
 (16,178,(-546,568),(-582,273),144,.20,.0),
 (16,213,(-515,586),(-546,233),165,.06,.0),
 (16,247,(-478,585),(-493,214),171,0,.0),
 (16,276,(-451,565),(-439,220),156,-.06,.0),
 (16,294,(-438,546),(-397,251),135,-.12,.0),
 (16,318,(-426,587),(-369,276),154,-.18,.0),
 (16,350,(-395,613),(-346,281),171,-.27,.0),
 (16,381,(-344,616),(-316,279),178,-.38,.0),
 (16,414,(-299,596),(-290,277),167,-.49,.0),
 (16,440,(-272,553),(-276,269),142,-.61,.0),
 (16,458,(-265,522),(-270,252),129,-.72,.0),
 (16,486,(-229,524),(-259,211),151,-.80,.0),
 (16,519,(-182,505),(-235,171),161,-.89,.0),
 (16,549,(-145,472),(-197,148),157,-.95,.0),
 (16,580,(-121,426),(-158,145),141,-1,.0),
 (16,602,(-114,388),(-129,164),114,-1,.0),
 (16,627,(-84,385),(-110,132),125,-1,.0),
 (16,657,(-48,363),(-74,112),128,-1,.0),
 (16,688,(-13,332),(-35,117),115,-1,.0),
 (12,720,(  7,297),(  1,138), 88,-1,.0),
 (8, 750,( 20,257),( 23,165), 49,-1,.0),
]
for k,(n,t,top,btm,rx,weight,f) in enumerate(specs,1):
    ring=section(n,t,top,btm,rx,mix('body','head',weight) if weight>0 else mix('body','low',-weight),f)
    join(body[-1],ring,'body',(-2,1) if k==1 else (-4,-3,2,3) if k in (8,9) else ())
    body.append(ring)
tail=Loop([v((0,29,211),'low')],779)
join(body[-1],tail,'body')
print('trunk',len(P))
# Swept arch and fruit-like tips. The two roots replace faces across the crown.
for d in (-1,1):
    side='+' if d==1 else '-'
    ids=[base1[d],base1[2*d],base2[2*d],body[1][2*d],body[1][d],base2[d]]
    # order from front inboard -> front outboard -> rear outboard -> rear inboard
    for ix in ids:
        X,Y,Z=P[ix]
        P[ix][1]=-700+(Y+700)*.61
        P[ix][0]=d*(56+(abs(X)-56)*.88)
        P[ix][2]+=4
    last=Loop(ids,0)
    # tangent angle measured out from the vertical
    for x,y,z,rad,tilt,t in [
        (59,-700,713,13,15,16),(68,-700,750,11,22,36),(85,-702,787,11,34,55),
        (110,-706,814,12,56,72),(140,-711,828,13,79,89),
        (164,-717,828,15,106,103),(183,-723,819,20,124,114),
        (198,-737,803,35,139,133),(207,-749,786,39,151,151),
        (212,-755,767,35,160,172),(214,-760,752,24,166,190)]:
        q=tilt*pi/180
        def sp(a,i):
            ang=a+pi+pi/3
            u=-cos(ang);h=-sin(ang)
            return v((d*(x+rad*u*cos(q)),y+rad*h,z-rad*u*sin(q)),'head')
        curr=loop(6 if t<131 else 8,sp,t)
        join(last,curr,'stem'+side)
        last=curr
    join(last,Loop([v((d*215,-763,741),'head')],205),'stem'+side)
print('feelers',len(P))
for d in (-1,1):
    side='+' if d>0 else '-'
    paddle='oarR' if d>0 else 'oarL'
    arm='arm'+side
    # Start underneath the shoulder, go up the front and over the top.
    indices=[(8,4),(7,4),(7,3),(7,2),(8,2),(9,2),(9,3),(9,4)]
    ids=[body[k][d*j] for k,j in indices]
    for l,index in enumerate(ids):
        a=l*pi/4
        x,y,z=P[index]
        P[index][1]=.38*y+.62*(-478-54*sin(a))
        P[index][2]=.24*z+.76*(449-56*cos(a))
        P[index][0]=d*(abs(x)*.63+.37*(166-18*(1-cos(a))))
    last=Loop(ids,0)
    # The wrist flows into the closed hand. Sculpt knuckle lobes into the outer contour.
    for x,y,z,r,tilt,f,t in [
      (189,-462,435,42,  0,.14,18),
      (209,-450,431,35,  5,.27,37),
      (226,-448,437,30,  9,.40,52),
      (242,-452,448,31,  7,.54,66),
      (262,-456,461,46,  1,.68,90),
      (285,-459,467,57, -8,.80,115),
      (310,-459,460,59, -17,.91,137),
      (330,-459,449,51, -24,1.,156),
      (345,-458,437,38, -28,1.,172),
      (349,-458,434,22, -28,1.,183)]:
        def fist(a,i):
            u=sin(a);h=cos(a)
            q=tilt*pi/180
            r1=r
            if 90<=t<172:
                r1=r*(1+.024*cos(a*4)+.029*u*h)
                if t==90 and i in (-1,0):r1+=9
                if t==115 and i==0:r1+=4
                if t==137 and i in (-1,0):r1-=4
                if t==156 and i in (-2,-1,0):r1+=3
            return v((d*(x-h*r1*sin(q)),y+u*r1,z+h*r1*cos(q)),mix('body',paddle,f))
        curr=loop(8,fist,t)
        join(last,curr,arm)
        last=curr
    # One clean junction. No shaft or end cap buried in the fingers.
    last=Loop(last.inds,0)
    for x,r,t in [(363,23,9),(383,21,19),(915,21,193),(943,22,207)]:
        def handle(a,i):
            return v((d*(x+.464*r*cos(a)),-460+.029*(x-300)+r*sin(a),460-.520*(x-300)+.886*r*cos(a)),paddle)
        curr=loop(8,handle,t)
        join(last,curr,'wood'+side);last=curr
    last=Loop(last.inds,0)
    for x,r,h,bend,t in [
      (969,46,18,0,21),(1013,89,16,3,56),(1074,117,14,7,95),
      (1139,115,14,9,132),(1211,88,12,6,174),(1273,43,10,1,217),(1298,22,9,-2,236)]:
        def blade(a,i):
            u=sin(a)
            if x>1260 and abs(u)<.9:u*=.81
            offset=cos(a)*h+(u*u*10-4)*min(1,(1320-x)/81)
            return v((d*(x+.464*offset),-460+.029*(x-300)+r*u+bend,460-.520*(x-300)+.886*offset),paddle)
        curr=loop(8,blade,t)
        join(last,curr,'leaf'+side);last=curr
    join(last,Loop([v((d*1316,-433,-71.77734375),paddle)],252),'leaf'+side)
# Strip any unused points in the openings and match the supplied rest bounds.
used=sorted(set(q for f in faces for q in f))
index={q:i for i,q in enumerate(used)}
faces=[tuple(index[q] for q in f) for f in faces]
P=np.array([P[q] for q in used]);W=[W[q] for q in used]
for i,(x,y,z) in enumerate(P):
    if "head" in W[i]:
        amt=W[i]["head"]*(.47+.19*np.clip((-y-600)/220,0,1)+.13*np.clip((z-500)/130,0,1))
        W[i]=mix("body","head",amt)
P[:,2]+=np.clip((P[:,2]-730)/100,0,1)*(842.28515625-P[:,2].max())
UV=np.asarray(UV)
print('vertices',len(P),'triangles',len(faces),'bounds',P.min(0),P.max(0))
