"""Parametric lofts. Each accessory grows from the open boundary of a patch
of the trunk. All coordinates here are in the imported armature rest space."""
from math import *
import numpy as np
import bpy,rig
from mathutils import Vector
from collections import Counter
V=Vector
up=V((0,0,1))
def unit(x):return x.normalized()
def smooth(a,b,x):
    t=min(max((x-a)/(b-a),0),1)
    return t*t*(3-2*t)
def polar(a):return V((cos(a),sin(a),0))
def spline(keys,x):
    i=np.searchsorted([k[0] for k in keys],x)-1
    i=min(max(i,0),len(keys)-2)
    a,b,c,d=[np.array(keys[max(0,min(j,len(keys)-1))]) for j in range(i-1,i+3)]
    h=c[0]-b[0];t=min(max((x-b[0])/h,0),1)
    return (b*(1+2*t)*(1-t)**2+c*(3-2*t)*t*t+
        h*((c-a)/(c[0]-a[0])*t*(1-t)**2-(d-b)/(d[0]-b[0])*t*t*(1-t)))[1:]
# The longitudinal stations are closer on the flared root and at the wrist.
stations=[-.975,-.6,-.31,-.105]+[.08+.205*i for i in range(37)]
spine=[
    (-1,0.,0.,.465),(-.48,-.018,.018,.54),(-.13,-.013,-.02,.715),
    (.04,-.034,-.036,.795),(.38,-.021,-.032,.563),(.93,.061,.01,.459),
    (1.64,.092,.044,.417),(2.41,-.092,.096,.435),(3.19,-.141,.108,.384),
    (4.14,.028,-.058,.414),(5.03,.09,.019,.352),(5.64,-.018,.108,.39),
    (6.,-.104,.094,.464),(6.49,-.077,.035,.618),(6.82,.012,.022,.664),
    (7.09,-.026,-.015,.556),(7.27,-.117,-.076,.382),(7.46,-.204,-.205,.221)]
def axis(z):
    x,y,r=spline(spine,z)
    return V((x,y,z)),float(r)
def twist(z):
    return -2.04+1.445*z+.27*sin(2.32*z+.88)-.18*sin(1.29*z)+.39*smooth(5.7,7.18,z)-.72*smooth(-.11,-1,z)-1.04*smooth(6.02,7.36,z)
def angle(i,u):
    z=stations[i];t=u*pi/9
    return twist(z)+t+.087*sin(2*t-1.9*z)+.06*sin(t*3+.86*z)
def xyz(i,u):
    z=stations[i];mid,r=axis(z)
    a=angle(i,u);t=u*pi/9
    profile=[.726,1.035,1.19,1.186,1.032,.72,.951,1.041,1.057,1.013,.927,.714,.962,1.066,1.08,1.048,1.063,.974]
    grip=smooth(.65,-.03,z)
    f=profile[u%18]+.06*cos(3*t+1.47*z)+.051*sin(t*2+1.9*z)
    f+=grip*(.182*cos(5*t+1.13*z)-.027)
    f=1+(f-1)*smooth(7.55,7.03,z)
    rad=r*f*polar(a)
    rad.y*=1+.109*grip+.045*sin(1.71*z)
    return mid+rad
# All atlas entries are disjoint rectangles, with the trunk seam in a furrow.
verts=[];faces=[];charts=[];slots={};vgroup=[];idx={};holes=set();roles=[];bdata={}
def add(p,weight=None):
    i=len(verts)
    verts.append(V(p))
    vgroup.append(p.z if weight is None else weight)
    return i
def pt(i,u):return idx[i,u%18]
def tri(a,b,c): # vertex, chart coordinates
    faces.append((a[0],b[0],c[0]))
    charts.append([a[1:],b[1:],c[1:]])
    roles.append(active)
def quad(a,b,c,d,alt=False):
    if alt:tri(a,b,c);tri(a,c,d)
    else:tri(a,b,d);tri(b,c,d)
def join(loop,nxt,alt=False):
    for j in range(len(loop)):
        k=(j+1)%len(loop)
        quad(loop[j],loop[k],nxt[k],nxt[j],alt)
def band(ids,other,v,w):
    # Cylindrical seam. All chart coordinates normalized to [0,1].
    n=len(ids)
    for j in range(n):
        k=(j+1)%n
        quad((ids[j],j/n,v),(ids[k],(j+1)/n,v),(other[k],(j+1)/n,w),(other[j],j/n,w))
def disk(ids,r):
    return [(p,.5+r*.5*cos(tau*j/len(ids)),.5+r*.5*sin(tau*j/len(ids))) for j,p in enumerate(ids)]
def cap(edge,mid):
    for j in range(len(edge)):tri(edge[j-1],edge[j],mid)
def chart(name,rect,meta=None):
    global active
    active=name
    slots[name]=(rect,meta)
def socket(i,u,w,h):
    # Remove the complete panel, including its interior vertices.
    for y in range(i,i+h):
        for x in range(u,u+w):
            assert (y,x%18) not in holes,(active,y,x)
            holes.add((y,x%18))
    xy=[(u+j,i) for j in range(w)]+[(u+w,i+j) for j in range(h)]+[(u+w-j,i+h) for j in range(w)]+[(u,i+h-j) for j in range(h)]
    loop=[pt(yy,xx) for xx,yy in xy]
    bdata[active]=({j:co for j,co in zip(loop,xy)},(u+w*.5,i+h*.5))
    z=(stations[i]+stations[i+h])*.5
    a=(angle(i,u+w*.5)+angle(i+h,u+w*.5))*.5
    n=polar(a)
    t=up.cross(n)
    mid,r=axis(z)
    p=sum([verts[j] for j in loop],V())/len(loop)
    return loop,p,mid+r*n,t,n,z,r
def sortloop(loop,positions):
    # Match boundaries without any twist, including across the helical seam.
    return min([loop[j:]+loop[:j] for j in range(len(loop))],key=lambda l:
        sum((verts[j]-p).length_squared for j,p in zip(l,positions)))
def trunk():
    for i in range(41):
        for u in range(18):idx[i,u]=add(xyz(i,u))
def close_trunk():
    chart('wood',(6,6,510,1012))
    for i in range(40):
        for u in range(18):
            if (i,u) in holes:continue
            def v(k,j):return (pt(k,j),j/18,k/40)
            quad(v(i,u),v(i,u+1),v(i+1,u+1),v(i+1,u))
    chart('root',(794,299,98,98))
    l=[pt(0,u) for u in reversed(range(18))]
    cap(disk(l,1), (add(V((0,0,-.984))),.5,.5))
def curl():
    chart('curl',(526,6,228,284))
    # Offset in depth to leave clean negative space inside the fiddlehead.
    path=[(-.204,-.205,7.46,.221),(-.243,-.26,7.638,.204),
       (-.222,-.318,7.835,.18),(-.124,-.337,8.019,.157),
       (.03,-.306,8.155,.141),(.209,-.21,8.243,.128),
       (.404,-.046,8.26,.115),(.53,.132,8.21,.102),
       (.6,.319,8.11,.092),(.609,.49,7.981,.086),
       (.54,.597,7.835,.081),(.45,.618,7.725,.072),
       (.321,.551,7.683,.066),(.238,.431,7.71,.06),
       (.207,.324,7.794,.055),(.232,.268,7.89,.059),(.286,.253,7.944,0)]
    top=[pt(40,u) for u in range(18)]
    rail=polar(angle(40,0))
    cs=[V(p[:3]) for p in path]
    for k in range(1,len(path)-1):
        center=cs[k]
        d=unit(cs[k+1]-cs[k-1])
        f=unit(d.cross(rail));rail=f.cross(d)
        ring=[]
        for j in range(9):
            a=tau*j/9
            pos=center+(rail*cos(a)+f*sin(a))*path[k][3]
            ring.append(add(pos,7.46+.18*k))
        if k==1:
            for j in range(9):
                l,c,r=[(top[(2*j+m)%18],(2*j+m)/18,0) for m in range(3)]
                x,y=(ring[j],j/9,.072),(ring[(j+1)%9],(j+1)/9,.072)
                tri(l,c,x);tri(c,y,x);tri(c,r,y)
        else:band(top,ring,prev,k/16)
        top=ring;prev=k/16 if k>1 else .072
    end=add(cs[-1],9)
    for j in range(9):tri((top[j],j/9,prev),(top[(j+1)%9],(j+1)/9,prev),(end,(j+.5)/9,1))
def letter(k,i,u,tilt,width):
    chart('post%d'%k,(526+(k%3)*165,434+k//3*104,155,94),k)
    root,p,base,t,n,z,r=socket(i-1,u-2,4,2)
    a=radians(tilt)
    ht=width*.602
    # The card has a curved front and softly folded edges. The bottom and
    # one corner are gripped deeper than the free, raised lip.
    sides=[(-.88,-1),(0,-1),(.88,-1),(1,-.8),(1,0),(1,.8),
           (.88,1),(0,1),(-.88,1),(-1,.8),(-1,0),(-1,-.8)]
    def coord(x,y,lev):
        h=x*width*.5;v=y*ht*.5
        dx,dz=cos(a)*h-sin(a)*v,sin(a)*h+cos(a)*v
        d=.084-.645*dx*dx+.012*y+.015*x*(-1)**k+.014*sin(i)*x*y
        return base+t*dx+up*dz+n*(d+lev)
    ring=[coord(x,y,-.018) for x,y in sides]
    root=sortloop(root,ring)
    # Keep a narrow umber rebate around each envelope.
    def uv(l,f):return [(j,.5+.5*f*x,.5+.5*f*y) for j,(x,y) in zip(l,sides)]
    low=uv(root,1)
    for j,pos in zip(root,ring):
        target=pos-.075*n+.07*(pos-base)
        verts[j]=verts[j].lerp(target,.46)
    face=uv([add(coord(x*.96,y*.93,.001)) for x,y in sides],.81)
    join(low,face)
    cap(face,(add(coord(0,0,.009)),.5,.5))
def rose(k,i,u):
    large=k==0
    chart('bloom%d'%k,[(764,6,254,254),(526,300,124,124),(660,300,124,124)][k],k)
    w=4 if large else 3;h=4 if large else 2
    ring,p,base,t,n,z,r=socket(i-h//2,u-2 if large else u-1,w,h)
    # The bud looks along the striking end so it can be read above the floor.
    slope=.801 if large else .31
    d=unit(n+up*slope)
    e=d.cross(t)
    size=[.437,.258,.245][k]
    c=base+n*(-.05 if large else .026)
    count=20 if large else 15
    def pos(a,s,l,shift,sweep):
        phase=a*5+shift
        f=cos(phase)
        radius=s*size*(1+.062*f+.02*sin(3*a+2*k))
        return c+radius*(t*cos(a)+e*sin(a))+size*(l+sweep*f+.05*sin(3*a+k))*d
    def petals(s,l,shift,sweep):
        return [pos(j*tau/count,s,l,shift,sweep) for j in range(count)]
    root=sortloop(ring,[pos(j*tau/len(ring),.95,0,0,0) for j in range(len(ring))])
    for j,idx0 in enumerate(root):
        target=pos(tau*j/len(root),1.14,-.345 if large else -.315,0,0)
        verts[idx0]=verts[idx0].lerp(target,.71 if large else .56)
    levels=[(.785,.068,0,.04,.843),(1.03,.39,0,.071,.715),
       (.918,.73,0,.12,.605),(.693,.91,pi,.08,.431),(.405,1.019,.8,.065,.276)] if large else [
       (.786,.07,0,.035,.82),(1,.431,0,.084,.662),(.84,.694,0,.124,.552),(.588,.78,pi,.069,.35)]
    prev=disk(root,1)
    for s,l,shift,sweep,uvr in levels:
        nxt=disk([add(q) for q in petals(s,l,shift,sweep)],uvr)
        if len(prev)!=len(nxt):
            x=y=0
            while x<len(prev) or y<len(nxt):
                a=prev[x%len(prev)];b=nxt[y%len(nxt)]
                if (x+.5)/len(prev)<(y+.5)/len(nxt):
                    x+=1;tri(a,prev[x%len(prev)],b)
                else:
                    y+=1;tri(a,nxt[y%len(nxt)],b)
        else:join(prev,nxt)
        prev=nxt
    cap(prev,(add(c+size*(1.079 if large else .837)*d),.5,.5))
def spur(k,i,u,h,lean,sway,big=False):
    chart('gold%d'%k,(526+k%4*125,746+k//4*69,115,60),k)
    root,p,base,t,n,z,r=socket(i-1,u-1,2,2)
    a=unit(up*lean+t*sway)
    d0=unit(n+.23*a)
    b=unit(a.cross(d0))
    size=.153 if big else .115
    c=p.lerp(base,.87)+n*.011
    shape=[(.12,0,1.035,.23),(.637,.102,.632,.617),(.88,.413,.324,.923)] if big else [
      (.146,0,1,.228),(.81,.325,.437,.849)]
    last=0
    for x,y,s,v in shape:
        center=c+h*(n*x+a*y)
        d=unit(n+a*(.10+x**2*1.53));e=d.cross(b)
        qs=[center+s*size*(b*cos(j*tau/8)+e*1.035*sin(j*tau/8)) for j in range(8)]
        if not last:
            root=sortloop(root,qs)
            for j,q in zip(root,qs):
                verts[j]=verts[j].lerp(c+1.3*(q-center)-n*.065,.44)
        new=[add(q,z+.46*(q.z-z)) for q in qs]
        band(root,new,last,v)
        root=new;last=v
    tip=c+h*(n*.951+a*.645)
    j=add(tip,z+.46*(tip.z-z))
    for u in range(8):tri((root[u],u/8,last),(root[(u+1)%8],(u+1)/8,last),(j,(u+.5)/8,1))
def blade(k,i,u,length,tilt):
    coords=[(691+(m%2)*80,642+(m//2)*52) for m in range(4)]+[(856+(m%2)*80,642+(m//2)*52) for m in range(4)]+[(905,292+52*m) for m in range(3)]+[(905,267)]
    left,bottom=coords[k]
    chart('leaf%d'%k,(left,bottom,70,42),k)
    root,p,base,t,n,z,r=socket(i,u,1,1)
    a=radians(tilt);along=t*cos(a)+up*sin(a)
    d=unit(.816*n+along)
    across=unit(d.cross(n));out=d.cross(across)
    # Twist the blade at its stalk to catch a little sky.
    from mathutils import Quaternion
    q=Quaternion(d,radians([26,-10,18,-12,5,19,-12,24,-19,21][k]))
    across=q@across;out=q@out
    start=p.lerp(base,.615)+n*.062
    def ring(dx,w,h,phase):
        center=start+length*(d*dx+out*h+across*.045*dx*dx)
        return [center+across*w,center+out*.041,center-across*w,center-out*.036]
    a=ring(.315,.194*length,-.008,0);b=ring(.646,.244*length,-.017,0)
    root=sortloop(root,a)
    for j,pos in zip(root,a):
        target=pos-d*length*.31-.056*n
        verts[j]=verts[j].lerp(target,.725)
    prev=0
    for row,y in [(a,.27),(b,.623)]:
        ns=[add(pos,z+.55*(pos.z-z)) for pos in row]
        band(root,ns,prev,y)
        prev=y;root=ns
    tip=start+length*(d+out*.244+across*.087)
    end=add(tip,z+.55*(tip.z-z))
    for j in range(4):tri((root[j],j/4,prev),(root[(j+1)%4],(j+1)/4,prev),(end,(j+.5)/4,1))
def model():
    trunk()
    curl()
    for k,params in enumerate([(8,14,-24,.55),(10,6,23,.535),(14,15,-34,.545),
             (19,5,-26,.53),(22,13,19,.535),(26,15,-27,.515),(30,0,-32,.51)]):
        letter(k,*params)
    for k,params in enumerate([(36,2),(12,9),(24,7)]):rose(k,*params)
    for k,params in enumerate([
            (6,3,.285,.9,.23),(8,10,.302,-1,.24),
            (16,8,.249,.8,-.15),(18,14,.342,1,.37),(21,2,.277,1,-.28),
            (27,3,.28,.82,.5),(30,8,.235,.96,.24),
            (33,10,.33,-1,-.1,True),(34,16,.341,1,-.33,True),
            (35,6,.327,.82,.16,True),(36,12,.391,1,-.44,True),
            (37,16,.351,1,.15,True),(38,8,.32,1,.5,True)]):spur(k,*params)
    for k,params in enumerate([(10,9,.408,-52),(11,7,.462,-158),(13,10,.339,29),
                   (17,10,.43,-128),(17,11,.341,44),
                   (22,7,.414,-71),(23,5,.458,-144),(25,8,.34,47),
                   (29,12,.385,146),(29,13,.375,46)]):blade(k,*params)
    close_trunk()
    # Throw away unused socket vertices before building the Blender mesh.
    ids=sorted(set(i for f in faces for i in f))
    ix={u:j for j,u in enumerate(ids)}
    me=bpy.data.meshes.new('arm')
    # Match the lateral reach of the imported bind volume.
    for j in ids:
        v=verts[j]
        v.x*=.9-.086*smooth(5.88,6.39,v.z)
        v.x-=.106*smooth(.42,.8,v.x)*smooth(5.67,6.5,v.z)
        v.x-=.076*smooth(7.35,7.9,v.z)
        v.x+=.156*smooth(.12,.674,v.x)*smooth(3.02,3.87,v.z)*smooth(5.2,4.32,v.z)
        v.x+=.012*smooth(.38,.04,v.z)*smooth(-.44,-.825,v.x)
        v.x+=.03*smooth(.51,.695,v.x)*smooth(.5,.04,v.z)
        v.x+=.145*smooth(5.25,6.15,v.z)*smooth(-.08,-.65,v.x)
        v.y*=1-.084*smooth(6.,6.54,v.z)*smooth(.55,1.,v.y)
        v.y*=1+.097*smooth(5.97,6.51,v.z)*smooth(-.42,-.88,v.y)
        v.x*=1+.032*smooth(.46,.1,v.z)
        v.y*=.93
        vgroup[j]=v.z if j<738 else vgroup[j]
    # Ease transitions on the crown and keep distinct ridges at the grip.
    for i in range(31,41):
        for u in range(18):
            j=pt(i,u)
            v=verts[j]
            a=verts[pt(i,u-1)];b=verts[pt(i,u+1)]
            if i==40:q=(a+b)*.5
            else:q=(a+b+verts[pt(i-1,u)]+verts[pt(i+1,u)])*.25
            alpha=.195 if i>37 else .086
            verts[j]=v.lerp(q,alpha)
            vgroup[j]=verts[j].z
    # Open tight corners of the paper and thorn tips after shaping.
    edges={tuple(sorted((f[j-1],f[j]))) for f in faces for j in range(3)}
    for _ in range(6):
        for a,b in sorted(edges):
            d=verts[b]-verts[a]
            if d.length < .0311:
                shift=.51*(.0311-d.length)*unit(d)
                verts[b]+=shift;verts[a]-=shift
    me.from_pydata([verts[i][:] for i in ids],[],[[ix[u] for u in f] for f in faces])
    me.update()
    assert not me.validate()
    uv=me.uv_layers.new(name='Paint')
    boxes=np.array([slots[tag][0] for tag in roles])
    pixels=boxes[:,None,:2]+boxes[:,None,2:]*np.array(charts)
    uv.data.foreach_set('uv',np.ascontiguousarray(pixels/1024,'f').ravel())
    for f in me.polygons:f.use_smooth=True
    obj=bpy.data.objects.new('arm',me);bpy.context.scene.collection.objects.link(obj)
    groups=[obj.vertex_groups.new(name='b%d'%j) for j in range(8)]
    for k,j in enumerate(ids):
        # Smooth partition of unity along bone centres.
        s=vgroup[j]/1.05
        weights=np.array([max(0.,1.-abs(s-j-.5)) for j in range(8)])
        for a in range(8):
            q=abs(s-.5-a)
            weights[a]=(.75-q*q) if q<.5 else .5*max(1.5-q,0)**2
        if s<1:weights[0]=1-sum(weights[1:])
        if s>7:weights[-1]=1-sum(weights[:-1])
        for a,w in enumerate(weights):
            if w>.0001:groups[a].add([k],w,'REPLACE')
    print('sculpt',len(me.polygons),'triangles',len(ids),'points',Counter(roles))
    return obj
