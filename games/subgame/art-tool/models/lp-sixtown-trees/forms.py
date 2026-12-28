"""Sculpted profiles, surface painting and atlas layout. Atlas coordinates are in pixels, bottom up."""
import numpy as np
from math import pi
from numpy import sin, cos, sqrt, exp, abs, arctan2
P=pi*2
A=np.array
atlas=np.zeros((1024,1024,3))
rects={}
def sat(t):return np.clip(t,0,1)
def smooth(l,h,x):
    t=sat((x-l)/(h-l))
    return t*t*(3-2*t)
def C(x):return np.asarray(x)[...,None]
def mix(a,b,x):return a+C(x)*(np.asarray(b)-a)
def ramp(x,*cols):
    c=A(cols[0])
    for i,b in enumerate(cols[1:]):c=mix(c,b,sat(x*(len(cols)-1)-i))
    return c
def unit(x):
    return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def ga(x):return exp(-x*x)
def spot(x,y):return exp(-x*x-y*y)
def wrap(t):return (t+.5)%1-.5
def noise(x,y,s=0):
    i=np.floor(x);j=np.floor(y)
    u=smooth(0,1,x-i);v=smooth(0,1,y-j)
    def h(a,b):return (sin(a*17.13+b*34.18+3.2*s)*38471.3289)%1-.5
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
def speck(x,y):return 4*noise(x*95,y*47)+2.5*noise(x*202,y*101,4)+3*noise(x*31,y*16,3)
def paint(name,rect,fn):
    x,y,w,h=rect
    assert name not in rects
    assert not np.any(atlas[y:y+h,x:x+w])
    # 10px gutter. Extend each boundary color out to the next one.
    rects[name]=A([x+5,y+5]),A([w-10,h-10])
    v,u=np.mgrid[0:h,0:w]
    u=sat((u-4.5)/(w-10)); v=sat((v-4.5)/(h-10))
    color=fn(u,v)
    assert np.isfinite(color).all(),name
    atlas[y:y+h,x:x+w]=np.clip(color,1,255)
def uv(k,q):
    off,size=rects[k]
    return (off+size*np.asarray(q))/1024
class Model:
    def __init__(self):
        self.v=[];self.faces=[];self.uv=[];self.mat=[]
    def put(self,v):
        self.v.append(A(v,dtype=float))
        return len(self.v)-1
    def add(self,inds,key,coords,mat=0):
        # Quads use the shorter diagonal
        q=uv(key,coords)
        if len(inds)==4:
            a,b,c,d=[self.v[i] for i in inds]
            faces=((0,1,2),(0,2,3)) if (a-c)@(a-c)<=(b-d)@(b-d) else ((0,1,3),(1,2,3))
        else:faces=[(0,i-1,i) for i in range(2,len(inds))]
        for tri in faces:
            self.faces.append([inds[j] for j in tri]);self.uv.append(q[list(tri)]);self.mat.append(mat)
    def loft(self,key,rows,heights=None,start=None,skip=None):
        # Mesh with a cylindrical chart. Degenerate end loops become fans.
        M,N=rows.shape[:2]
        if heights is None:heights=np.linspace(0,1,M)
        loops=[]
        for j,row in enumerate(rows):
            if j==0 and start is not None:loop=start
            elif np.ptp(row,axis=0).max()<1e-7:loop=[self.put(row[0])]*N
            else:loop=[self.put(p) if not skip or not skip(j,0,i,0) else None for i,p in enumerate(row)]
            loops.append(loop)
            if j==0:continue
            for i in range(N):
                if skip and skip(j-1,1,i,1):continue
                r=(i+1)%N
                a,b,c,d=loops[-2][i],loops[-2][r],loop[r],loop[i]
                s,t=i/N,(i+1)/N
                l,h=heights[j-1],heights[j]
                if a==b:self.add([a,c,d],key,[((s+t)/2,l),(t,h),(s,h)])
                elif c==d:self.add([a,b,c],key,[(s,l),(t,l),((s+t)/2,h)])
                else:self.add([a,b,c,d],key,[(s,l),(t,l),(t,h),(s,h)])
        return loops
    def fit(self,ref):
        self.v=A(self.v); self.faces=A(self.faces); self.uv=A(self.uv); self.mat=A(self.mat)
        lo,hi=ref.min(0),ref.max(0)
        self.v=lo+(hi-lo)*(self.v-self.v.min(0))/np.ptp(self.v,axis=0)
        return self
def surface(rows,u,v,heights=None):
    # Smooth normals on the undivided sculpt. Evaluate in the chart, including its wrap.
    M,N=rows.shape[:2]
    if heights is None:heights=np.linspace(0,1,M)
    vx=np.roll(rows,-1,1)-np.roll(rows,1,1)
    vy=np.gradient(rows,axis=0)
    n=unit(np.cross(vx,vy))
    for j,k in [(0,1),(-1,-2)]:
        if not n[j].any() or np.ptp(rows[j],axis=0).max()<1e-7:n[j]=unit(n[k].mean(0))
    j=np.clip(np.searchsorted(heights,v)-1,0,M-2)
    i=np.minimum((u*N).astype(int),N-1)
    r=(i+1)%N
    t=(v-heights[j])/(heights[j+1]-heights[j]);s=u*N-i
    def sample(a):
        return mix(mix(a[j,i],a[j,r],s),mix(a[j+1,i],a[j+1,r],s),t)
    return sample(rows),unit(sample(n))
def circle(N):return (np.arange(N)/N-.5)*P
def polar(a,r,z,x=0,y=0):
    return np.stack(np.broadcast_arrays(x+r*sin(a),y-r*cos(a),z),-1)
def spherepaint(x,y,c0,c1,c2):
    return ramp(.53-.19*x+.32*y-.45*(x*x+y*y)**2+.36*spot((x+.32)*1.45,(y-.4)*1.6),c0,c1,c2)
def leaf(c,x,y,angle,length,width,shadow,base,tip):
    # A lanceolate brush shape, center vein and two planes
    s=(x*cos(angle)+y*sin(angle))/length
    t=(-x*sin(angle)+y*cos(angle))/width-.14*sin(s*pi)
    d=(s*2-1)**2+abs(t)**1.4
    c=mix(c,shadow,.55*ga((d-.8)*1.4)*smooth(0,-.8,t))
    b=mix(base,tip,sat(.22+.55*s+.20*np.tanh(t*7)+.26*ga(t*12)))
    return mix(c,b,smooth(1.22,.8,d))
def bark(u,v):
    a=(u-.5)*P
    bend=.038*sin(v*8-.5)+.015*sin(v*16+1)
    x=u+bend
    shade=.54+.16*cos(a+.65)+.10*cos(5*a-.3+sin(8*v))+.06*sin(8*a+3*v)
    for h,k,w,l in [(.535,.52,.057,.126),(.114,.415,.041,.108)]:
        q=wrap(u-h)/w;t=(v-k)/l;r=sqrt(q*q+t*t)
        x+=.063*q*ga(r*.72)
        shade-=.21*ga((r-1.15)*4)-.17*ga((r-1.45)*3)*sat(t)
    x+=.006*noise(27*x,8*v)
    shade+=.084*sin(12*P*x)+.05*sin(23*P*x+3*sin(8*v))
    shade+=.14*noise(37*x,5*v)+.095*noise(106*x,14*v)
    shade-=.09*ga(wrap(14*x+.15*sin(x*P*6))*9)
    shade+=.09*ga(wrap(14*x+.15*sin(x*P*6)-.14)*8)
    for h,k,w,l in [(.535,.52,.057,.126),(.114,.415,.041,.108)]:
        q=wrap(u-h)/w;t=(v-k)/l;r=sqrt(q*q+t*t)
        sw=r*9+arctan2(t,q)
        shade=shade*(smooth(.95,1.15,r))+(1-smooth(.95,1.15,r))*(.57-.155*cos(sw)+.06*sin(sw)+.18*t-.26*ga(r*6))
    shade-=.36*smooth(.64,1,v)+.34*smooth(.36,0,v)
    return ramp(shade,[55,26,34],[100,43,28],[157,77,38],[205,122,58],[255,188,100])+C(speck(u,v))
def trunk(m,pink):
    if "bark" not in rects:paint('bark',(776,363,248,145),bark)
    a=circle(12)
    rows=[]
    for j,(z,r,x,amp) in enumerate([(-.082,0,0,0),(-.042,.102,0,.21),(.012,.139,0,.29),(.065,.109,.01,.22),(.16,.073,.039,.055),(.23,.077,.032,.044),(.295,.079,-.013,.054),(.35,.083,-.034,.09),(.407,.121,-.02,.13)]):
        f=cos(a*5+.3*j)
        rows.append(polar(a-.13*sin(j*1.3),r*(1+amp*f),z-(.012 if j in (2,3) else .003 if j else 0)*f,x*(-.86 if pink else 1),.014*sin(j*1.12)))
    if not pink:
        del rows[7]
        rows[-1]=polar(a,.099,.378,-.028,.0)
    def branch(j,h,i,w):return pink and abs(i+w*.5-9)<1 and abs(j+h*.5-4)<1
    return m.loft('bark',A(rows),skip=branch)
def flowers(c,x,y,r,mode=0,rot=0):
    x=x/r;y=y/r
    t=arctan2(y,x)+rot
    d=sqrt(x*x+y*y)
    p=cos(t*5)
    b=d-.79-.16*p+.095*ga(wrap(t*5/P)*13)
    c=mix(c,[128,37,85],.64*smooth(.36,-.07,b+.12*y))
    petals=ramp(sat(.5+.19*y+.24*p+.48*d-.32*ga((d-.4)*7)),[179,46,100],[255,150,175],[255,237,221],[255,255,249])
    if mode:petals=ramp(sat(.45+.23*y+.19*p+.34*d-.28*ga((d-.4)*7)),[155,30,68],[255,73,108],[255,159,180],[255,229,190])
    c=mix(c,petals,smooth(.08,-.04,b))
    c=mix(c,[179,55,58],smooth(.34,.24,d))
    return mix(c,spherepaint(x*4,y*4,[215,85,38],[255,183,42],[255,250,152]),smooth(.275,.18,d))
def orchard(m,pink):
    wood=trunk(m,pink)
    base=wood[-1]
    a=circle(24)
    if pink:
        spec=[(.388,.188),(.356,.265),(.397,.331),(.469,.375),(.543,.36),(.595,.306),(.622,.248),(.674,.27),(.724,.266),(.765,.216),(.787,.173),(.843,.176),(.89,.15),(.928,.093),(.94,0)]
    else:
        spec=[(.397,.158),(.372,.263),(.413,.316),(.482,.343),(.549,.327),(.616,.254),(.654,.272),(.715,.251),(.759,.2),(.793,.156),(.852,.154),(.907,.108),(.94,.055),(.925,0)]
    rows=[]
    for j,(z,r) in enumerate(spec):
        f=j/(len(spec)-1)
        th=a+.069*sin(j*1.04-.8)+.12*f
        # Offset successive lobes, sweep the crown to one side
        lob=cos((5 if pink else 6)*a+.23*j+.44*sin(3*a+.24*j))
        side=sin(a*3-.5*j+1)
        rad=r*(1+.069*lob+.039*side+.012*sin(9*a-.3*j))
        dz=(-.027*lob+.014*side+.011*sin(a*2+j*.5))*min(r/.16,1)
        dx= .009*sin(j-.7)+.038*exp(-((j-10)/2.6)**2)-(.034 if pink else .136)*smooth(.78,1,f)
        if pink:
            dx+=.03*ga((j-4)/2.6)-.043*ga((j-8)/1.8)+.038*ga((j-12)/2.7)
            rad+=.042*cos(4*a+.42)*ga((j-3)/2.7)
            dz-=.018*cos(4*a+.42)*ga((j-3)/2.7)
        if not pink and j>=10:
            # Parallel-transport frames around the curled crown tip
            ang=[.14,.46,.984,1.56][j-10]
            dx=[.024,.003,-.046,-.115][j-10]
            z=[.847,.89,.923,.93][j-10]
            r=[.148,.096,.051,0][j-10]
            rows.append(polar(th,r,z+sin(th)*sin(ang)*r,dx+sin(th)*(cos(ang)-1)*r,.002))
        else:
            rows.append(polar(th,rad,z+dz,dx,.017*sin(.63*j)))
    rows=A(rows)
    rows[1:-2]=.77*rows[1:-2]+.115*(np.roll(rows[1:-2],1,1)+np.roll(rows[1:-2],-1,1))
    key='sakura' if pink else 'orchard'
    ports=[] if pink else [(3,7),(7,4),(10,7),(14,4),(18,7),(22,4)]
    def crown(u,v):
        p,n=surface(rows,u,v)
        lx,ly,lz=n.transpose(2,0,1)
        h=p[...,2]
        # Tuft strokes curve with the lobes and form scalloped hems
        tone=.242+.488*v+.163*lz-.07*lx-.04*ly
        accum=np.zeros_like(v)
        for k,(num,y0) in enumerate([(8,.105),(7,.274),(7,.443),(6,.63),(5,.783),(4,.934)]):
            # Each leaf is drawn in a curved coordinate frame, then shadowed at the curled tip.
            y=v-y0+.03*sin(3*P*u+k*2.1)+.019*sin(2*P*u-k*1.3)
            x=num*u+.108*sin(3*P*u+.8*k)+.465*k+.28*sin(13*y-.4)*(-1 if k in (2,5) else 1)
            xx=wrap(x)
            dist=y+.088*(.5-3.4*xx**2)-.022*ga((xx+.143)*15)+.045*xx
            groove=ga((.5-abs(xx))/.06)
            detail=.075*noise(x*11,y*19,7)+.052*noise(x*23,y*34,2)
            detail+=.035*sin(3*P*x+.6)+.018*sin(7*P*x+1.5)+.042*ga(wrap(x*3+.25)*11)
            tuft=.065*cos(xx*P)-.059*groove+detail+.065*ga((xx-.18)/.14)
            tuft+=.084*ga((dist-.023)/.04)+.061*ga((dist-.014)/.009)-.145*ga(dist/.011)
            accum=mix(C(accum),C(tuft),smooth(-.009,.004,dist))[...,0]-.188*ga((dist+.026)/.037)*smooth(.008,-.009,dist)
        tone+=accum*smooth(.01,.13,v)*smooth(1,.894,v)+.024*sin(P*u*5+.65)
        if pink:
            c=ramp(tone,[99,33,75],[173,52,101],[228,81,133],[255,132,166],[255,179,190],[255,227,204])
            for i,(cx,cy,r) in enumerate([(25,108,13),(68,62,11),(97,139,15),(118,126,9),(162,91,17),(183,100,9),(219,158,13),(261,73,12),(304,119,16),(325,107,9),(367,70,13),(399,143,17),(433,87,9),(473,120,13),(344,164,12),(60,167,9),(257,187,13),(435,179,10),(143,178,11),(198,72,11),(273,93,7)]):
                ctr,nor=surface(rows,np.array(cx/502),np.array(cy/220))
                right=unit(np.cross([0,0,1],nor))
                diff=p-ctr
                dx=diff@right;dy=diff@np.cross(nor,right)
                sel=np.sum(diff**2,axis=2)<.007
                c[sel]=flowers(c[sel],dx[sel],dy[sel],r*.0035,0,i*2)
            for i in range(65):
                x=wrap(u-.618*i)*502;y=(v-.18-.61*((i*.315+.4)%1))*220
                c=mix(c,[255,229,204],.76*spot(x/2.2,y/2.7))
        else:
            c=ramp(tone,[13,57,50],[18,93,58],[44,133,57],[93,171,51],[153,201,50],[227,229,74])
            # Lighter flecks of new growth in clusters. Paint in tangent space
            # so the gestures keep their proportions across the different tiers.
            for ii,(cx,cy) in enumerate([(.062,.38),(.223,.56),(.16,.213),(.39,.241),(.326,.691),(.495,.397),(.55,.712),(.62,.522),(.70,.204),(.811,.694),(.826,.33),(.91,.498),(.975,.228),(.196,.846),(.47,.843),(.79,.834)]):
                ctr,nor=surface(rows,A(cx),A(cy))
                right=unit(np.cross([0,0,1],nor))
                sel=(np.sum((p-ctr)**2,axis=2)<.008)
                diff=(p[sel]-ctr)*320
                dx=diff@right*(-1 if ii%3 else 1);dy=diff@np.cross(nor,right)
                light=c[sel]
                for t,ang in enumerate([.57,1.59]):
                    light=leaf(light,dx,dy,ang,17-t*5,4.75-t,[37,92,33],light*.94,light+[87,68,14])
                c[sel]=light
            for i,j in ports:
                dx=wrap(u-i/24)*502;dy=(v-j/(len(rows)-1))*220
                c=mix(c,[10,48,30],.88*spot(dx/24,(dy+6)/24))
                c=leaf(c,dx+3,dy-14,.77,32,11,[29,79,28],[134,169,22],[255,238,78])
                c=leaf(c,dx+1,dy-13,2.34,27,9,[29,79,28],[100,147,31],[243,229,70])
        return c+C(speck(u,v))
    paint(key,(512 if pink else 0,0,512,230),crown)
    # Twelve to twenty-four stitches around the underside
    def skip(j,h,i,w):
        if pink:return abs(i+w*.5-18)<1 and abs(j+h*.5-1)<1
        return any(abs(i+w*.5-x)<1 and abs(j+h*.5-y)<1 for x,y in ports)
    loops=m.loft(key,rows,skip=skip)
    # Underside has its own narrow chart beside the three caps
    sub=key+'root'
    paint(sub,(416+180*int(pink),458,90 if pink else 180,50),lambda u,v:mix([62,30,28],([124,43,80] if pink else [16,65,45]),v))
    for i in range(12):
        a,b=base[i],base[(i+1)%12]
        x,y,z=[loops[0][(2*i+t)%24] for t in range(3)]
        u,v,w=i/12,(i+.5)/12,(i+1)/12
        m.add([a,b,y],sub,[(u,0),(w,0),(v,1)])
        m.add([a,y,x],sub,[(u,0),(v,1),(u,1)])
        m.add([b,z,y],sub,[(w,0),(w,1),(v,1)])
    if pink:
        # An open fork on the right, joined to the underside with two octagonal sockets.
        idx=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
        lo=[wood[4+y][9+x] for x,y in idx]
        hi=[loops[1-y][18+x] for x,y in idx]
        rows=[]
        a=np.arange(8)*P/8
        for x,z,r,ang in [(.033,.194,.051,.265),(.084,.218,.038,.597),(.15,.264,.033,.659),(.206,.315,.035,.965),(.235,.368,.046,1.36)]:
            rows.append(np.stack([x-sin(a)*sin(ang)*r,cos(a)*r,z+sin(a)*cos(ang)*r],axis=1))
        for i,p in zip(lo,rows[0]):m.v[i]=p
        for i,p in zip(hi,rows[-1]):m.v[i]=p
        paint('fork',(686,458,90,50),lambda u,v:bark(u+.25,v*.54+.46))
        middle=m.loft('fork',A(rows[:-1]),[0,.25,.5,.75],start=lo)[-1]
        for i in range(8):
            j=(i+1)%8
            m.add([middle[i],middle[j],hi[j],hi[i]],'fork',[(i/8,.75),((i+1)/8,.75),((i+1)/8,1),(i/8,1)])
    for k,(i,j) in enumerate(ports):
        # Turn an octagonal opening in the canopy into a fruit, keeping one manifold.
        idx=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
        rim=[loops[j+y][(i+x)%24] for x,y in idx]
        w=unit(rows[j,(i+1)%24]-rows[j,i-1]);d=unit(np.cross(w,rows[j+1,i]-rows[j-1,i]))
        vert=unit(np.cross(d,w))
        orig=rows[j,i]*.55+np.mean([m.v[idx] for idx in rim],0)*.45
        r=.047
        b=P*np.arange(8)/8
        def fruit(scale,lift):
            return orig+lift*d+C(r*scale*cos(b)*(1+.12*sin(b)))*w+C(r*scale*sin(b))*vert
        # Tighten the rim in the tangent plane
        for id,p in zip(rim,fruit(.95,-.023)):m.v[id]=p
        band=[fruit(.95,-.023),fruit(1.14,.005),fruit(.87,.041)]
        def red(u,v):
            x=(u-.5)*2.4;y=(v-.5)*2.4
            z=spherepaint(x,y,[128,18,35],[241,47,29],[255,147,75])
            z+=C(18*ga((sqrt(x*x+y*y)-.63)*12)*sat(-y))
            z=mix(z,[255,230,162],spot((x+.26)/.19,(y-.31)/.19))
            z=mix(z,[255,255,210],spot((x+.41)/.073,(y-.26)/.073))
            z=mix(z,[125,26,21],1*spot(x/.32,(y-.583)/.098))
            z=mix(z,[108,55,34],smooth(.087,.038,abs(x-.25*(y-.59)))*smooth(.55,.61,y))
            return z
        key='apple'+str(k)
        paint(key,(270+k*40,700,40,72),red)
        ends=[rim]+[[m.put(p) for p in row] for row in band[1:]]
        tip=m.put(orig+d*.058)
        def proj(t,r):return [.5+.5*r*cos(b[t]),.5+.5*r*sin(b[t])]
        for t in range(8):
            h=(t+1)%8
            for l,(r1,r2) in enumerate([(1,.81),(.81,.56)]):
                m.add([ends[l][t],ends[l][h],ends[l+1][h],ends[l+1][t]],key,[proj(t,r1),proj(h,r1),proj(h,r2),proj(t,r2)])
            m.add([ends[-1][t],ends[-1][h],tip],key,[proj(t,.56),proj(h,.56),(.5,.5)])

def succulent(rows,u,v,num,flower=None,isarm=False):
    p,n=surface(rows,u,v)
    nx,ny,nz=n.transpose(2,0,1)
    x=u*num
    y=p[...,2]
    w=wrap(x)
    # Rounded ribs, pale ridges and staggered aureoles
    t=.44+.15*nz-.1*nx-.05*ny+.155*cos(w*P)-.08*ga((.5-abs(w))/.09)+.096*ga((w+.11)/.13)
    t+=.23*(y-.3)+.055*noise(x*6,y*8)
    t-=.23*ga(y/.115)
    if isarm:t-=.19*ga(v/.25)
    else:
        for cx,cy in [(.25,.33),(.75,.248)]:t-=.27*spot(wrap(u-cx)/.078,(y-cy)/.103)
    if flower:t-=.15*ga((y-flower[0])/.052)
    c=ramp(t,[10,75,65],[23,120,82],[55,162,104],[103,201,122],[191,233,143])
    unmarked=c
    # Painted spines
    sy=(y*10.5 if not isarm else v*3.95)+.5*(np.round(x)%2)
    dy=wrap(sy)
    rad=sqrt((w*6.6)**2+(dy*9.5)**2)
    c=mix(c,[19,105,66],.8*ga(rad-.25))
    c=mix(c,[255,237,155],smooth(1.1,.3,rad))
    c=mix(c,[254,255,200],smooth(.82,.03,abs(dy-.015)*8+abs(w)*2.7))
    if isarm:
        c=mix(unmarked,c,smooth(.075,.24,v)*smooth(.99,.9,v))
        c=mix(c,[26,99,74],.72*ga(v/.08))
    else:
        for cx,cy in [(.25,.33),(.75,.248)]:
            d=sqrt((wrap(u-cx)/.063)**2+((y-cy)/.095)**2)
            c=mix(c,unmarked,smooth(1.41,.88,d))
            c=mix(c,[26,99,74],.61*ga((d-1.03)/.33))
    if flower:
        bot,at,end=flower
        t=sat((v-at)/(end-at))
        x=wrap(u*(5 if num==10 else 4))
        a=.428+.26*cos(P*x)-.168*cos(2*pi*t)+.132*ga((x+.16)*12)+.162*ga((t-.59)/.077)
        petal=ramp(a,[116,20,61],[219,33,80],[255,72,117],[255,141,164],[255,200,173])
        c=mix(c,petal,smooth(at-.009,at+.014,v))
        c=mix(c,ramp(sat((t-.69)*3.4),[171,45,36],[254,156,32],[255,241,113]),smooth(.678,.742,t))
    return c+C(speck(u,v))
def tree1(m):
    a=circle(20)
    rows=[]
    spec=[(-.143,0),(-.10,.104),(-.012,.138),(.154,.143),(.248,.141),(.33,.139),(.414,.135),(.536,.131),(.648,.124),(.713,.114),(.752,.094),(.774,.048)]
    for j,(z,r) in enumerate(spec):
        shift=.009*sin(j*.75)*min(j,1)
        rows.append(polar(a+.042*sin(j*.56),r*(1+.064*cos(a*10)),z,shift))
    petal=cos(a*5)
    for j,(r,z,amp,h) in enumerate([(.082,.798,.16,.004),(.094,.839,.15,.008),(.071,.86,.225,.014),(.042,.84,.15,.008),(.034,.861,0,.003),(.034,.878,0,0),(0,.886,0,0)]):
        rows.append(polar(a+j*.052,r*(1+amp*petal),z+h*petal,.008))
    rows=A(rows)
    hv=A([0,.045,.117,.244,.323,.395,.47,.56,.64,.68,.718,.76,.797,.836,.885,.92,.947,.976,1])
    holes=[(5,5,-1),(15,4,1)]
    def cut(j,h,i,w):
        return any(abs(i+w*.5-x)<1 and abs(j+h*.5-y)<1 for x,y,s in holes)
    def main(u,v):
        return succulent(rows,u,np.interp(v,hv,np.linspace(0,1,len(rows))),10,(.775,11/18,1))
    paint('saguaro',(0,508,270,264),main)
    loops=m.loft('saguaro',rows,hv,skip=cut)
    for i,j,s in holes:
        idx=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
        rim=[loops[j+y][i+x] for x,y in idx]
        b=np.arange(8)*P/8
        z=spec[j][0]
        def section(x,h,r,theta,flute=.048,flair=0):
            rad=r*(1+cos(b*4)*flute)
            return np.stack([s*(x-rad*sin(b)*sin(theta)),s*rad*cos(b),z+h+rad*sin(b)*cos(theta)+cos(b*4)*flair],1)
        arm=[section(.122,0,.084,0),section(.173,-.007,.068,.035),section(.213,.001,.063,.43),section(.242,.037,.068,1.02),section(.247,.088,.071,pi/2),section(.25,.18,.066,pi/2)]
        if s<0:
            arm.extend([section(.257,.252,.063,pi/2),section(.258,.289,.045,pi/2),section(.258,.306,0,pi/2)])
            flower=None
        else:
            arm.extend([section(.246,.236,.052,pi/2),section(.245,.252,.028,pi/2),section(.245,.285,.047,pi/2,.18,.006),section(.245,.312,.03,pi/2,.18,.009),section(.245,.314,0,pi/2)])
            flower=(.50,.70,1)
        arm=A(arm)
        for id,p in zip(rim,arm[0]):m.v[id]=p
        key='arm'+str(s)
        paint(key,(270+122*int(s>0),508,122,192),lambda u,v:succulent(arm,u,v,4,flower,True))
        m.loft(key,arm,start=rim)

def tree3(m):
    a=circle(24)
    # A single ribbon from the underside through three tiers and the snow at the tip
    rows=[]
    spec=[(-.157,0),(-.112,.162),(-.02,.251),(.097,.325),(.163,.347),(.208,.35),(.258,.298),(.306,.244),(.329,.25),(.359,.281),(.414,.286),(.463,.252),(.507,.197),(.535,.181),(.563,.21),(.606,.225),(.65,.193),(.691,.134),(.726,.108),(.771,.09),(.834,.081),(.885,.052),(.922,0)]
    for j,(z,r) in enumerate(spec):
        k=0 if j<=7 else 1 if j<=13 else 2
        lobe=cos((8-k)*a+.27*sin(3*a)+1.75*k)
        side=sin(3*a+.33*j)
        t=min(1,r/.16)
        dz=(-.016*lobe+.008*side+.011*sin(2*a+k*2))*t*(.32 if j in [7,8,12,13,17,18] else 1)
        flare=.055 if j in [4,5,9,10,14,15] else .026
        rows.append(polar(a+.036*sin(j),r*(1+flare*lobe+.035*side),z+dz,.016*sin(j*.59)*min(j,1)-.045*smooth(18,22,j),.012*sin(j*.4)))
    rows=A(rows)
    def pine(u,v):
        p,n=surface(rows,u,v)
        x,y,z=n.transpose(2,0,1)
        j=v*22
        b=.522-.122*x-.043*y+.138*z+.16*v
        for k,f in enumerate([4,9,14,19]):
            t=j-f
            w=u*(8-k)+.276*k+.049*sin(3*u*P)+.128*sin(t*1.1)
            b+=ga(t/2.4)*(.105*cos(P*w)+.068*noise(w*10,j*2)+.055*cos(P*w*4))
            b-=.28*ga((t+.48)/.7)
        c=ramp(b,[9,48,62],[14,76,82],[20,125,111],[50,169,143],[137,219,179])
        for k,(f,g) in enumerate([(4,6.88),(9.25,11.91),(14.46,16.95),(18.9,24)]):
            w=u*(8-k)+.276*k+.049*sin(3*u*P)
            scallop=cos(w*P)
            drips=.31*scallop+.142*cos(P*2*w+.92)+.18*sin(P*u*3+k)
            edge=j-f+drips
            inner=g-j+.14*sin(P*w)
            shade=.598-.147*x-.054*y+.14*z+.04*scallop+.023*sin(w*P*3)+.034*noise(u*74,v*50)
            shade-=.46*ga((edge+.12)/.81)+.3*ga((inner+.14)/.78)
            shade+=.076*ga((edge-.58)/.33)+.038*sin(w*P*2.0+edge*.73)
            s=ramp(shade,[85,132,179],[137,182,224],[194,222,248],[245,251,255],[255,255,241])
            c=mix(c,[9,48,64],.67*ga((edge+.08)/.34))
            c=mix(c,s,smooth(-.06,.06,edge)*smooth(-.06,.06,inner))
            d=spot(wrap(w-.39)/.083,(edge+.55)/.19)
            c=mix(c,[210,242,255],.58*d)
            needle=.17*ga((edge+1.38)/.7)*ga(wrap(w*3+.25*cos(P*w)+edge*.31)/.123)
            c=mix(c,[163,230,177],needle)
            d=spot(wrap(w-.19)/.046,(edge-.715)/.093)
            c=mix(c,[255,255,248],d)
        return c+C(speck(u,v)*.72)
    paint('fir',(0,230,416,278),pine)
    m.loft('fir',rows)

def tree4(m):
    for k,(x,y,s,lean) in enumerate([(0,0,1,-.04),(-.21,-.165,.256,.17),(.217,.195,.322,-.22)]):
        a=circle(20 if not k else 8)
        spec=[(-.105,0),(-.069,.082),(.005,.112),(.088,.109),(.199,.081),(.281,.078),(.324,.113),(.308,.203),(.318,.278),(.348,.321),(.381,.343),(.446,.345),(.542,.305),(.635,.219),(.692,.117),(.709,0)]
        if k:spec=[(-.098,0),(.015,.105),(.202,.086),(.333,.088),(.316,.253),(.38,.331),(.547,.313),(.674,.176),(.717,0)]
        rows=[]
        for j,(z,r) in enumerate(spec):
            f=j/(len(spec)-1)
            radius=r*(1+.038*cos(a*5+f*3)+.032*sin(a*3+1))
            dz=(r>0)*(.012*cos(5*a)+.01*sin(3*a))*ga((z-.4)/.14)+r*(lean*sin(a)+.106*cos(a))
            rows.append(polar(a+.06*sin(5*f),s*radius,s*(z+dz),x+s*(.019*sin(z*10)-lean*z*.51),y+.014*s*sin(f*12)))
        rows=A(rows)
        def cap(u,v):
            p,n=surface(rows,u,v)
            nx,ny,nz=n.transpose(2,0,1)
            stem,gill,edge=(3/8,4/8,5/8) if k else (6/15,8/15,10/15)
            # Carved ivory stem and radiating lilac gills
            grain=u+.012*sin(12*v+.63*sin(P*u))
            b=.64-.114*nx-.075*ny+.062*cos(12*P*grain)+.047*noise(grain*69,v*9)
            b-=.55*smooth(.163,stem,v)+.49*ga(v/.184)
            c=ramp(b,[134,70,76],[186,115,90],[242,192,141],[255,239,199],[255,250,220])
            t=sat((v-stem)/(edge-stem))
            d=u*(20 if k else 40)+.09*sin(v*22+u*P*5)
            g=.11+.56*t+.14*cos(d*P)+.055*cos(2*d*P)+.125*ga((v-edge+.029)/.025)
            c=mix(c,ramp(g,[76,34,82],[160,83,131],[241,167,178],[255,232,200]),smooth(-.028,.014,v-stem))
            hem=v-edge+.009*cos(P*u*6)
            light=.33+.37*nz-.117*nx-.064*ny+.073*sin(u*P*3+v*13)+.043*cos(u*P*7+v*10)
            light+=.211*ga((hem-.018)/.015)+.15*ga((nz-.8)/.2)*ga((nx+.39)/.38)
            light-=.076*ga(hem/.011)
            light=mix(C(light),C(.822+.045*nz),smooth(.914,1,v))[...,0]
            top=ramp(light,[58,29,110],[84,37,157],[122,61,203],[161,93,233],[204,154,254]) if not k else ramp(light,[77,26,116],[147,63,196],[184,101,233],[240,175,253])
            c=mix(c,top,smooth(-.005,.005,hem))
            # Raised-looking milk spots are entirely painted
            spots=[(.042,.802,.054),(.16,.746,.026),(.21,.868,.063),(.322,.787,.049),(.364,.817,.02),(.405,.911,.036),(.479,.764,.026),(.536,.839,.066),(.613,.737,.028),(.702,.791,.057),(.806,.889,.066),(.793,.772,.019),(.907,.753,.045),(.959,.92,.024)] if not k else [(.09,.83,.051),(.28,.762,.037),(.44,.846,.052),(.56,.73,.035),(.72,.86,.058),(.88,.763,.049)]
            for i,(cx,cy,r) in enumerate(spots):
                ctr,nor=surface(rows,A(cx),A(cy))
                delt=(p-ctr)/(r*s)
                rad=np.linalg.norm(delt,axis=2)
                shift=delt[...,2]*.63-.34*delt[...,0]
                c=mix(c,[69,23,122],.54*ga((rad-.91+shift*.18)/.31))
                color=ramp(1+.29*shift-.7*rad**3,[191,126,204],[255,225,226],[255,255,250])
                c=mix(c,color,smooth(1.05,.85,rad))
            if not k:
                for i,(cx,cy,r) in enumerate(spots[::2]):
                    ctr,nor=surface(rows,A(cx),A(cy))
                    right=unit(np.cross([0,0,1],nor))
                    for tx,ty,sz in [(r+.021,.0,.012),(r+.03,.029,.008)]:
                        offset=ctr+right*tx+np.cross(nor,right)*ty
                        c=mix(c,[255,235,201],.94*ga(np.linalg.norm(p-offset,axis=2)/sz))
            return c+C(speck(u,v))
        key='bonnet'+str(k)
        paint(key,(416,230,360,228) if not k else (776+(k-1)*124,230,124,133),cap)
        m.loft(key,rows)

def cloud(m):
    # Sculpt a windblown bank with a smooth implicit field. Project a tube of
    # evenly spaced loops onto it, then redistribute the loops along the creases.
    pillows=A([[-1.195,.12,-.235,.278,.29,.237],[-.937,.127,-.08,.336,.385,.352],
        [-.62,.05,.095,.39,.452,.467],[-.705,-.167,-.176,.421,.368,.316],
        [-.235,.246,.075,.562,.542,.521],[.188,.085,.285,.463,.5,.537],
        [-.157,-.286,-.083,.436,.457,.411],[.468,.447,-.075,.465,.38,.373],
        [.65,-.06,-.01,.397,.475,.426],[.826,.148,-.217,.468,.48,.316],
        [1.226,.013,-.209,.292,.327,.222]])
    def field(p):
        d=4.
        for b in pillows:
            sd=(np.linalg.norm((p-b[:3])/b[3:],axis=-1)-1)*np.mean(b[3:])
            d=np.minimum(d,sd)-.023*sat(1-abs(sd-d)/.092)**2
        return d
    def normal(p):
        return unit(np.stack([field(p+e)-field(p-e) for e in np.eye(3)*.007],axis=-1))
    N=18; M=32
    a=np.linspace(0,pi,M+2)[:,None]
    x=.022-1.495*cos(a)
    origin=np.stack([x,.065-.05*x/1.5+.017*cos(5*x),-.225+.239*sin(a)**2],axis=-1)
    b=circle(N)-pi/2
    direction=A([np.zeros_like(b),-cos(b),-sin(b)]).T
    l=0;h=1.4
    for _ in range(18):
        r=(l+h)*.5
        d=field(origin+C(r)*direction)
        l=np.where(d<0,r,l);h=np.where(d<0,h,r)
    pts=origin+C(l)*direction
    pts[0]=origin[0];pts[-1]=origin[-1]
    for j in range(9):
        mid=pts[1:-1]
        mid+=.119*(pts[2:]+pts[:-2]+np.roll(mid,1,axis=1)+np.roll(mid,-1,axis=1)-4*mid)
        mid-=.68*C(field(mid))*normal(mid)
    def air(u,v):
        p,n=surface(pts,u,v)
        nn=normal(p)
        nx,ny,nz=unit(n+.74*nn).transpose(2,0,1)
        t=.567+.183*nz-.126*nx-.047*ny+.115*p[...,2]
        t+=.58*(field(p+n*.24)-field(p)-.24)*5.45
        # Warm light at the cap, cornflower bounce on the belly
        c=ramp(t,[120,149,206],[147,181,223],[188,216,244],[227,241,255],[255,254,253],[255,251,234])
        # A curled wisp on each side, softly sculpted into the cloud
        for cx,cy,r,sgn in [(.473,.458,.34,1),(.041,.581,.324,-1),(.26,.571,.28,-1),(.656,.304,.18,1),(.817,.687,.256,1)]:
            ctr,nor=surface(pts,A(cx),A(cy))
            right=unit(np.cross([0,0,1],nor))
            diff=(p-ctr)/r
            x=diff@right*sgn;y=diff@np.cross(nor,right)
            a=arctan2(y,x)
            rr=np.linalg.norm(diff,axis=2)
            f=rr+.114*a
            weight=ga((rr-.54)/.41)
            c+=C((-29*ga(wrap(f/.716-.14)*9)+24*ga(wrap(f/.716-.34)*5))*weight)*[1,.8,.41]
        c+=C(speck(u,v)*.39)
        return c
    paint('cumulus',(514,508,510,264),air)
    m.loft('cumulus',pts)

def tree5(m):
    from cottage import cottage
    cottage(m)
