"""Indexed lofts in metres. Trims use image coordinates, measured down from upper left."""
import numpy as np, math, json
from math import pi,cos,sin,radians,sqrt,tan
from collections import Counter
V=lambda *p: np.array(p[0] if len(p)==1 else p,dtype=float)
X,Y,Z=np.eye(3)
def norm(a):return float(np.linalg.norm(a))
def unit(a):return a/norm(a)
def lerp(a,b,t):return V(a)*(1-t)+V(b)*t
def avg(p):return np.mean(p,axis=0)
def rectangle(x=0,y=0,r=1,b=1):return [(x,b),(r,b),(r,y),(x,y)]
def around(n,angle=0):return [2*pi*i/n+angle for i in range(n)]
def ellipse(n,angle=0):return V([(cos(a),sin(a)) for a in around(n,angle)])
def square(bevel=0):
    if not bevel:return V([(-1,-1),(1,-1),(1,1),(-1,1)])
    b=1-bevel
    return V([(-b,-1),(b,-1),(1,-b),(1,b),(b,1),(-b,1),(-1,b),(-1,-b)])
def coord(p,axis):return np.dot(p,axis)
def planar(p,axis=X,other=Y):
    xy=V([[coord(a,axis),-coord(a,other)] for a in p])
    return (xy-xy.min(0))/np.maximum(np.ptp(xy,axis=0),1e-7)
def cycle(p):return zip(p,list(p[1:])+[p[0]])
def link(i,n):return (i+1)%n
def begin(name,far=False):
    global vertices,tris,uvs,lookup,tags,trims,model,lod
    model=name;lod=far;vertices=[];tris=[];uvs=[];lookup={};tags=[]
    trims=json.load(open('tmp/trims.json'))
def vid(v):
    p=tuple(round(float(x),6) for x in v)
    if p not in lookup:lookup[p]=len(vertices);vertices.append(p)
    return lookup[p]
def face(p,t,uv=None,rev=False):
    if uv is None:uv=rectangle()[:len(p)]
    if type(t)!=str:
        t,sub=t[0],t[1:]
        uv=V(sub[:2])+V(uv)*(V(sub[2:])-V(sub[:2]))
    x,y,w,h=trims[('f' if lod else '')+t]
    tc=(V(uv)*V(w,h)+V(x,y))/1024
    assert tc.min()>=0 and tc.max()<=1,(tc,t)
    pp=[vid(i) for i in p]
    for i in range(1,len(pp)-1):
        q=[0,i+1,i] if rev else [0,i,i+1]
        a,b,c=[pp[k] for k in q]
        if len(set((a,b,c)))<3:continue
        if norm(np.cross(V(vertices[b])-vertices[a],V(vertices[c])-vertices[a]))<1e-7:raise ValueError((p,t))
        tris.append((a,b,c));uvs.append(tc[q]);tags.append(t)
def bridge(a,b,t,u=None,n=None,flip=False):
    count=len(a)
    for i in range(n or count):
        j=link(i,count)
        tag=t(i) if callable(t) else t
        if tag is None:continue
        coords=u(i) if callable(u) else u
        face([a[i],a[j],b[j],b[i]],tag,coords,flip)
def disc(a,t,rev=False):
    face(a,t,.5+ellipse(len(a))*V(.49,-.49),rev)
def cap(a,t='top',rev=False,axes=(X,Y)):
    face(a,t,planar(a,*axes),rev)
def strip(t,start=0,length=1,top=0,base=1):
    return (t,start,top,start+length,base)
def band(i=0):return strip('band',.2*(i%5),.198)
def sides(t,seed=0):
    def fn(i):
        if t=='band':return band(i+seed)
        if t=='wrap':return t
        if t in ('rope','lip'):return strip(t,(i*0.15)%0.6,.28)
        return t
    return fn
def frame(p,q,ref=Y):
    w=unit(V(q)-p)
    if abs(np.dot(w,ref))>.985:ref=X
    a=unit(np.cross(ref,w))
    return a,np.cross(w,a)
def ring(p,a,b,size,shape):
    w,h=(size,size) if np.isscalar(size) else size
    return [V(p)+a*(w*x*.5)+b*(h*y*.5) for x,y in shape]
def path(p,q,w,h=None,ref=Y,shape=None):
    a,b=frame(p,q,ref)
    shape=square() if shape is None else shape
    return [ring(r,a,b,(w,h or w),shape) for r in [p,q]],a,b
def beam(p,q,w,h=None,kind='oak',bevel=0,ref=Y,ends=(False,False),cuts=None,seed=0,tones=None):
    # stations are measured from the butt along the grain. The first transverse axis is across the front.
    p=V(p);q=V(q);d=q-p
    a,b=frame(p,q,ref);shape=square(bevel);h=h or w
    cuts=cuts or [(0,1,1,0,0),(1,1,1,0,0)]
    rings=[ring(p+d*f+dx*a+dy*b,a,b,(w*s,h*t),shape) for f,s,t,dx,dy in cuts]
    if tones is None:
        if kind=='oak':tones=['oak','shade','oak','shade']
        elif kind=='shade':tones=['shade','tar','shade','oak']
        elif kind=='iron':tones=['iron','tar','iron','iron']
        else:tones=[kind]*4
    for i in range(len(shape)):
        j=link(i,len(shape))
        k=i//2 if bevel else i
        tag=tones[k]
        normal=unit(np.cross((rings[0][j]-rings[0][i]),d))
        if bevel and i%2:tag='ash' if (i in (7,5) and kind=='oak') else ('lip' if kind=='iron' else 'shade')
        if normal[2]>.79 and kind in ('oak','shade'):tag='ash' if kind=='oak' else 'oak'
        if normal[2]<-.79 and kind in ('oak','shade','iron'):tag='tar'
        if tag==None:continue
        frac=min(1,max(.16,norm(d)*.25))
        st=((i*13+seed*17)%31)/30*(1-frac)
        if (seed+i)%2:st+=frac;frac=-frac
        flip=coord(rings[0][j]-rings[0][i],Z)<-.001 or (abs(coord(rings[0][j]-rings[0][i],Z))<.001 and k in [1,2])
        l,r=(0,1) if flip else (1,0)
        for k2,(c,e) in enumerate(zip(rings,rings[1:])):
            f0,f1=[st+frac*cuts[f][0] for f in [k2,k2+1]]
            face([c[i],c[j],e[j],e[i]],tag,[(f0,l),(f0,r),(f1,r),(f1,l)])
    for idx,end in enumerate(ends):
        if end:cap(rings[-idx],end if type(end)!=bool else 'shade',not idx,(a,b))
    return rings
def cord(p,q,d=.073,seed=0,seat=False):
    # unwrap the four longitudinal planes so the bright twist progresses around the cord
    (low,high),a,b=path(p,q,d,shape=ellipse(4,radians(45))*sqrt(2) if d>.05 else ellipse(4,.1))
    if seat:
        tilt=unit(V(q)-p)
        for row,center in ((low,p),(high,q)):
            for v in row:v+=tilt*((center[2]-v[2])/tilt[2])
    w=min(.995,max(.15,norm(V(q)-p)*.38))
    start=(1-w)*(seed%4)/3
    for i in range(4):
        j=(i+1)%4
        m,n=[(.32,1),(.64,1),(.22,.81),(.0,.57)][i]
        face([low[i],low[j],high[j],high[i]],'rope' if d>.05 else 'iron',[(start,m),(start,n),(start+w,n),(start+w,m)])
def pan(o,r=.85,n=12,depth=.33,small=False):
    # continuous open bowl, raised lip and dished inside
    o=V(o)
    def loop(rad,up):return [o+V(x*rad*r,y*rad*r,up*depth) for x,y in ellipse(n)]
    if small:
        bot,edge,inside=loop(.59,0),loop(1,.99),loop(.50,.34)
        bridge(bot,edge,sides('iron'))
        bridge(edge,inside,'shade',rectangle(.2,.78,.35,.08))
    else:
        bot,low,edge,throat=[loop(a,b) for a,b in [(.53,0),(.96,.778),(1,1),(.888,.98)]]
        def quarter(i):
            k=i%(n//2)
            a,b=k/(n//2),(k+1)/(n//2)
            return (a,b-a) if i<n//2 else (1-a,a-b)
        bridge(bot,low,lambda i:strip('bowl',*quarter(i)))
        bridge(low,edge,lambda i:strip('lip',.143*(i%6),.17,.0,.723))
        bridge(edge,throat,lambda i:strip('ash',.147*(i%6),.172,.18,.62))
        for i,(a,b) in enumerate(cycle(throat)):
            face([a,b,o+Z*(depth*.223)],strip('well',(i*0.214)%0.71,.28),[(0,0),(1,0),(.5,1)])
    cap(bot,'tar',True)
    if small:cap(inside,'iron')
    return edge
def plinth(rx,ry,h,seed=0):
    # staggered planes follow the quarry break around the crown
    n=10 if h<.9 else 8
    ang=around(n,-pi*.5-pi/n)
    outline=[V(math.copysign(abs(cos(a))**.55,cos(a)),math.copysign(abs(sin(a))**.55,sin(a)),0) for a in ang]
    def line(s,z,k,d):
        return [v*V(rx,ry,0)*(s+.032*sin(i*41+k))+V(.028*sin(i*3+k),.03*cos(7*i+k),z+sin(i*27+seed)*d) for i,v in enumerate(outline)]
    bottom=line(1.04,-.3,2,0);foot=line(1.025,.042,2,.026)
    crown=line(.93,h-.061,3,.041);top=line(.86,h,1,.0)
    if h<.9:bridge(bottom,foot,lambda i:strip('stone',i%5*.13,.33,.774,1))
    else:
        # Hold a full octagonal crown. Two of the short splits merge into the root.
        foot=[bottom[k] for k in (0,1,1,3,4,5,5,7)]
        foot[1]=foot[2]=V(.526,-.388,-.3)
        foot[5]=foot[6]=V(-.529,.391,-.3)
    bridge(foot,crown,lambda i:strip('stone',(i*0.218)%0.62,.37 if h<.9 else .26,.055,.78 if h<.9 else 1))
    bridge(crown,top,lambda i:strip('stone',(i*.19)%0.61,.38,0,.148))

    return top
def counts():
    edges=Counter(tuple(sorted((a,b))) for f in tris for a,b in cycle(f))
    links=[{i} for i in range(len(vertices))]
    for a,b in edges:
        if links[a] is not links[b]:
            joined=links[a]|links[b]
            for i in joined:links[i]=joined
    shells=len(set(id(t) for t in links))
    return dict(triangles=len(tris),shells=shells,open=sum(i==1 for i in edges.values()),nonmanifold=sum(i>2 for i in edges.values()),bounds=np.round([V(vertices).min(0),V(vertices).max(0)],4).tolist())
