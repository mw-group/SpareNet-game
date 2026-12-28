"""Loft broken shelves with moving centres, then bake planes and brushwork into their shared chart."""
from model import *
from paint import grad,add,mul,mix,step,bell,sat,noise,per,funcs,sm
def hump(a,b,w):return math.exp(-((math.atan2(sin(a-b),cos(a-b))/w)**2))
def shape(n,k):
    stack=k=='stack'
    if not stack:
        # v,z,rx,ry,cx,angular shift, cap slope, strength of side spurs
        beds=[
        (0,-.38,.49,.36,.035,-.04,0,0),
        (.064,-.145,.701,.578,.004,-.12,.02,.66),
        (.124,.028,.789,.67,.012,-.086,.03,.94),
        (.216,.391,.807,.728,-.014,.008,.064,1),
        (.25,.485,.795,.728,-.014,.04,.066,.93),
        (.29,.54,.788,.72,-.031,.044,.062,.34),
        (.339,.64,.793,.743,-.018,.048,.079,.21),
        (.405,.875,.769,.764,-.013,.038,.068,.14),
        (.49,1.125,.77,.724,.016,.013,.034,.078),
        (.57,1.356,.749,.675,.046,-.02,.034,0),
        (.624,1.505,.718,.644,.063,-.027,.052,0),
        (.685,1.659,.682,.59,.093,-.06,.106,0),
        (.747,1.785,.64,.557,.125,-.09,.198,0),
        (.784,1.887,.606,.516,.149,-.09,.198,0),
        (.822,1.947,.558,.475,.168,-.072,.169,0),
        (.889,2.038,.434,.377,.19,-.04,.089,0),
        (.934,2.084,.346,.295,.193,-.037,.054,0),
        (1,2.132,.252,.21,.173,-.024,.03,0)]
    else:
        beds=[
        (0,-1.34,1.44,1.08,.033,.02,.041,.52),
        (.094,-.672,1.89,1.42,.043,-.08,.10,.874),
        (.191,.063,1.978,1.521,.082,-.03,.138,1),
        (.268,.67,1.896,1.553,.122,.01,.201,1),
        (.31,.989,1.848,1.53,.108,.039,.221,.875),
        (.35,1.178,1.81,1.529,.079,.052,.21,.392),
        (.387,1.285,1.777,1.481,.07,.026,.193,.272),
        (.467,1.952,1.702,1.476,.083,-.011,.142,.198),
        (.507,2.239,1.66,1.424,.08,.036,.16,.155),
        (.553,2.412,1.623,1.362,.052,.049,.178,.082),
        (.597,2.531,1.54,1.31,.051,.063,.174,.014),
        (.687,3.201,1.385,1.26,.036,.119,.148,0),
        (.731,3.441,1.349,1.225,.058,.116,.159,0),
        (.775,3.598,1.236,1.141,.115,.122,.183,0),
        (.879,4.306,1.12,1.039,.204,.16,.119,0),
        (.937,4.57,.984,.928,.244,.178,.102,0),
        (1,4.758,.876,.788,.257,.18,.062,0)]
    bluffs=[]
    for j,(v,z,rx,ry,cx,rot,tilt,s) in enumerate(beds):
        row=[]
        for i in range(n):
            a=tau*i/n
            theta=a+rot+.056*sin(3*a+v*4)+.034*sin(7*a+.87)
            rho=1+.043*sin(4*a+1.26)+.039*cos(7*a+4*v+.19)+.039*sin(3*a-5*v)+.018*cos(8*a+11*v)
            # carve flutes and break the silhouette of each shelf
            crest=.082*cos(3*a-.55)+.14*sin(5*a+.67)+.049*sin(9*a)
            if stack:
                rho-=.14*(hump(a,1.835,.196)+hump(a,4.19,.21)+hump(a,5.5,.18))*min(1,.56+s)
                rho+=.031*cos(10*a+.34)*sin(v*4)
                dx=-.818*hump(a,3.63,.651)+1.18*hump(a,.225,.58)
                dy=-1.07*hump(a,4.785,.495)+.594*hump(a,2.18,.67)-.26*hump(a,3.63,.56)
                q=hump(a,.34,.69)*[0,0,0,0,.1,.378,.45,.554,.581,.408,0,0,0,0,0,0,0][j]
                X=cx+rx*cos(theta)*rho+s*dx+q
                Y=ry*sin(theta)*rho+s*dy+.041*sin(v*5)
                Z=z+tilt*(.53*cos(a+2.8)+1.58*crest+.52*sin(2*a+v*6))+.12*sin(3*a-2*v)
            else:
                rho-=.097*hump(a,3.666,.167)+.071*hump(a,5.24,.16)
                dx=-.37*hump(a,3.24,.53)+.32*hump(a,-.21,.52)
                dy=.212*hump(a,2.46,.4)-.104*hump(a,4.01,.418)
                X=cx+rx*cos(theta)*rho+s*dx
                Y=ry*sin(theta)*rho+s*dy
                Z=z+tilt*(.97*cos(a+.685)+crest+.24*sin(3*a+.8))+.021*sin(3*a+v*6)
            row.append((X,Y,Z))
        bluffs.append(row)
    return np.array(bluffs),[b[0] for b in beds]
def bake_planes(G,chart,u,v):
    # soft painted bevels track the actual changes of slope of the model
    h,n=G.shape[:2]
    s=u*n;t=np.interp(v,chart,np.arange(h))
    i=np.floor(s).astype(int)%n;j=np.minimum(t.astype(int),h-2)
    fu=s%1;fv=t-j
    def unit(a):return a/(np.linalg.norm(a,axis=2,keepdims=True)+1e-8)
    D=np.roll(G,-1,axis=1)-G
    A=G[1:]-G[:-1]
    N=unit(np.cross(D[1:]+D[:-1],A+np.roll(A,-1,axis=1)))
    def average(N,u,v):
        N1=np.roll(N,1,axis=1)
        return unit(N+N1+np.roll(N+N1,1,axis=0))
    padded=np.concatenate([N,N[-1:]])
    Ns=average(padded,u,v)
    a,b=j,j+1
    k=(i+1)%n
    def interp(V):
        x=V[a,i]*(1-fu[...,None])+V[a,k]*fu[...,None]
        y=V[b,i]*(1-fu[...,None])+V[b,k]*fu[...,None]
        return x+(y-x)*fv[...,None]
    L=np.array([-.48,-.262,.825])
    normal=unit(.40*interp(Ns)+.60*N[j,i])
    lit=normal@L
    # rim accent on convex strata, pale bounce from water
    dz=np.vstack([N[0:1,:,2],N[:,:,2],N[-1:,:,2]])
    bend=dz[1:]-dz[:-1]
    B=interp((.5*(bend+np.roll(bend,1,axis=1)))[...,None])[...,0]
    return .314*lit+.093*normal[...,2]+B*(.154+.36*bell(per(t),.162))
def flecks(l,u,v,seed):
    # thin angled chisel marks interrupted by cool planes
    x=u-.32*v
    y=v-.94*u
    d=noise(u,v,15,19,seed)
    l=l+.034*noise(u,v,5,8,seed+2)+.059*noise(u,v,13,9,seed)+.026*noise(x,v,27,10,seed+1)+.028*noise(u,y,18,65,seed+5)
    p=noise(u,y,33,139,seed+8)
    l+=.041*noise(u,y,55,172,seed+10)+.019*noise(u,y,74,288,seed+3)
    l+=.057*step(d+.23*p,-.1,.061)+.092*step(p,.595,.726)-.042*step(p,-.45,-.55)
    return l
def faults(c,x,y,seed):
    rng=np.random.default_rng(seed)
    for i in range(22):
        x0=(i+.4+rng.uniform(-.38,.38))/22
        y0=rng.uniform(.196,.821)
        h=rng.uniform(.095,.31)
        if i%4==0:h=.29
        f=(y-y0)/h
        slope=rng.uniform(.087,.249)*(-1 if i%4==1 else 1)
        d=per(x-x0-slope*(y-y0)-.012*abs(f-.113)+.003*abs(2.1*f-.67)-.009*abs(f+.32))+.0014*np.sin(y*75+i)
        w=step(abs(f),.73,.1)*rng.uniform(.49,1.)
        c=mul(c,1-.39*w*bell(d,.0022)-.156*w*bell(d-.006,.009)+.181*w*bell(d+.0035,.0028))
    return c
def shells(c,u,v,groups):
    for x,y,r in groups:
        for a,b,k in [(0,0,1),(.99,-.54,.63),(-.78,-.67,.525),(-1.52,-.46,.32)]:
            X=per(u-x-a*r*1.19)/r/k;Y=(v-y-b*r*2.1)/(r*k*1.644)
            R=np.sqrt(X*X+Y*Y)
            A=np.arctan2(Y,X)
            c=mul(c,1-.39*step(np.sqrt(X**2+(Y+.48)**2),1.51,.61))
            l=.73+.24*Y-.22*X-.32*step(R,.62,1)+.081*np.cos(A*7)-.73*step(np.sqrt((X+.084)**2+(Y-.21)**2),.414,.30)
            c=mix(c,grad(l,[(94,53,53),(171,110,72),(225,180,122),(255,224,163),(255,244,200)]),step(R+.049*np.sin(A*8),1.04,.921))
    return c
def strata(u,v,k,G,chart):
    big=k=='stack'
    lig=bake_planes(G,chart,u,v)
    y=v+.008*noise(u,v,15,13)+.004*noise(u,v,47,26)+.012*np.sin(tau*4*u+2*v)
    t=y+.025*np.sin(u*tau*2.0-v*3.0)
    l=.36+.185*v+lig-.31*step(v,.18,.041)+.063*bell(y-.247,.046)
    l=lerp(l,flecks(l,u,v,41 if big else 16),.73) + .067*noise(u-.23*v,v,10,6,8)
    l+=.12*bell(per(u*12+v*.44),.039)*step(noise(u,v,9,13),.06,.53)
    l-=.20*step(v,.907,1)+.066*bell(y-.142,.03)
    if big:
        l-=.136*bell(y-.317,.037)+.10*bell(y-.521,.045)+.16*bell(y-.713,.023)
        l+=.08*bell(y-.365,.018)+.068*bell(y-.58,.038)
    else:l-=.13*bell(y-.251,.032)
    col=grad(l,[(29,36,66),(49,50,89),(74,77,118),(101,105,151),(129,134,175),(170,169,202),(221,208,216),(255,232,207)])
    if not big:
        pale=grad(l,[(75,79,121),(120,124,170),(174,176,208),(214,209,220),(255,234,210)])
        col=mix(col,pale,step(t+.026*np.sin(u*tau*3),.743,.758)*.97)
    for f,width in ([(.323,.0095),(.548,.015),(.743,.012)] if big else [(.393,.009),(.467,.014)]):
        a=f+.029*np.sin(tau*u*2+f*5)+.011*np.cos(tau*5*u+.216)
        d=(.66*v+.34*y-a)
        w=width*(.76+.4*np.sin(tau*u*4+1.85)+.30*noise(u,v,7,5))
        vein=grad(l,[(67,55,76),(141,94,99),(204,149,127),(238,202,169),(255,242,198)])
        col=mix(col,vein,step(abs(d),w+.003,w-.002)*(.87 if big else .59))
        col=mix(col,vein,.54*bell(d+w+.007,.0028)*step(w,.004,.014))
        col=mul(col,1-.185*bell(d-w,.003))
    col=faults(col,u,v,91 if big else 33)
    col=shells(col,u,v,[(.192,.37,.015),(.758,.28,.011),(.917,.38,.009),(.43,.30,.011)] if big else [(.337,.337,.018),(.816,.34,.013),(.624,.315,.013),(.071,.3,.012)])
    fringe=.975+.013*np.sin(tau*6*u)+.01*np.sin(15*tau*u)-.020*noise(u,v,14,3)
    for i,loc in enumerate([.05,.246,.351,.592,.702,.741,.908]):
        fringe-=(.086+.076*abs(cos(i*2)))*bell(per(u-loc),.014+.008*sin(i+1)**2)
    def drape(col,d,alpha):
        light=.38+.22*step(d,-.04,.045)+.12*np.sin(21*tau*u)+.105*noise(u,v,31,11)+.083*noise(u,v,65,14)+.10*bell(d,.019)
        light+=.087*noise(u,v-.2*np.sin(u*tau*14),32,14,33)+.092*np.sin(tau*(u*38+.14*np.sin(v*94)))+.036*np.sin(tau*(v*21-u*7))-.17*step(v,.876,.966)
        d+=.009*noise(u,v,65,13,5)+.009*np.sin(38*tau*u)
        plant=grad(light,[(21,56,63),(39,98,74),(86,147,63),(141,190,62),(218,234,96)])
        col=mul(col,1-alpha*(.283*bell(d+.018,.02)+.143*bell(d+.027,.041)))
        return mix(col,plant,alpha*step(d,-.007,.006))
    col=mul(col,1-.24*step(v,.835,.984))
    col=drape(col,v-fringe,1.)
    if big:
        fern=.493+.029*np.sin(tau*14*u)-.069*bell(per(u-.046),.017)-.081*bell(per(u-.108),.013)
        col=drape(col,y-fern,step(abs(per(u-.044)),.116,.096)*step(v,.585,.551))
    else:
        # occlusion under the underside and arms of the starfish
        x=(u-5/24)*24/1.84
        z=(np.interp(v,chart,np.arange(len(chart)))-7.91)/1.58
        a=per((np.arctan2(z,x)-.225)*5/tau)*tau/5
        r=np.sqrt(x*x+z*z)
        col=mul(col,1-.50*step(r*(np.cos(a)+1.14*abs(np.sin(a))),1.23,.735))
    return col
def chart_paint():
    for k in ['rock','stack']:
        G,C=shape(21 if k=="stack" else 24,k)
        funcs[k]=lambda x,y,k=k,G=G,C=C:strata(x,y,k,G,C)
chart_paint()
def ochre_star(m,rows,B):
    # integrated embossed five-armed sea star set into four courses of the wall
    i0=5;j0=8
    def sample(i,j):
        i+=i0;j+=j0
        a=int(i);b=int(j)
        p=[m.verts[rows[y][a]].lerp(m.verts[rows[y][a+1]],i-a) for y in [b,b+1]]
        return p[0].lerp(p[1],j-b),uv('rock',i/24,lerp(B[b],B[b+1],j-b))
    def frame(theta,s):
        x=cos(theta)*s;y=sin(theta)*s
        return sample(x,y)
    outside=[(2,0),(2,1),(2,2),(1,2),(0,2),(-1,2),(-2,2),(-2,1),(-2,0),(-2,-1),(-2,-2),(-1,-2),(0,-2),(1,-2),(2,-2),(2,-1)]
    prev=[rows[y+j0][x+i0] for x,y in outside]
    tc=[sample(x,y)[1] for x,y in outside]
    # 20-sided star with softened tips, scalloped rays and a domed centre
    A=[];P=[];st=[];stex=[]
    for i in range(20):
        multiple=i//4
        a=tau*multiple/5+[-.289,.19,.412,.82][i%4]
        r=[.52,.949,.949,.46][i%4]
        A.append(a)
        p,t=sample(1.84*r*cos(a),1.58*r*sin(a))
        P.append(p)
        st.append(m.p(p+V((.001,.007,.001))))
        stex.append(t)
    i=0;j=0
    # zipper the containing patch onto the rim in terrain space
    while i<16 or j<20:
        if i<16 and (j==20 or (i+.5)/16 < ((j+.5)/20-.028)):
            m.poly([cycle(prev,i),cycle(prev,i+1),cycle(st,j)],[cycle(tc,i),cycle(tc,i+1),stex[j%20]])
            i+=1
        else:
            m.poly([cycle(prev,i),cycle(st,j),cycle(st,j+1)],[cycle(tc,i),stex[j%20],cycle(stex,j+1)])
            j+=1
    c=sample(0,0)[0]
    old=st
    last=[]
    for i,a in enumerate(A):
        r=[.454,1,1,.44][i%4]
        last.append(uv('star',.5+.5*r*cos(a),.5+.5*r*sin(a)))
    for scale,h in [(.925,.048),(.776,.088),(.387,.121)]:
        curr=[];tex=[]
        for i,a in enumerate(A):
            d=P[i]-c
            r=[.454,1,1,.44][i%4]
            q=scale if scale>.4 else (.24/r)
            pt=c+d*q+V((.02,h*(1.18-.26*r),.014))
            curr.append(m.p(pt))
            tex.append(uv('star',.5+.5*q*r*cos(a),.5+.5*q*r*sin(a)))
        for i in range(20):
            j=(i+1)%20
            m.poly([old[i],old[j],curr[j],curr[i]],[last[i],last[j],tex[j],tex[i]])
        last=tex;old=curr
    c=m.p(c+V((.03,.16,.01)))
    for i in range(20):
        j=(i+1)%20
        m.poly([old[i],old[j],c],[last[i],last[j],uv('star',.5,.5)])
def make_rock(k):
    if k=='coral':
        from branches import make_coral
        return make_coral()
    m=Sculpt()
    big=k=='stack'
    n=21 if big else 24
    G,C=shape(n,k)
    rows=[]
    for j,b in enumerate(G):
        row=[m.p(p) for p in b]
        rows.append(row)
        if j==0:
            tip(m,row,m.p((0,0,-1.47 if big else -.411)),k,.0,.037)
        else:between(m,rows[j-1],row,k,C[j-1],C[j],skip=() if big or j<=6 or j>10 else [3,4,5,6])
    if not big:ochre_star(m,rows,C)
    # top of each crown overhangs the rock in curl-edged tufts
    name='turf' if big else 'crown'
    c=center([m.verts[a] for a in row])
    s=2.5 if big else 1
    rad=1
    for scale,h,r in [(1.168,.065,.829),(.938,.146,.636),(.577,.197,.341)]:
        def leaf(i,a):
            d=m.verts[rows[-1][i]]-c
            factor=scale*(1+.107*cos(7*a+.42)+.063*cos(5*a+.68))
            if not big:factor=scale*(1.243+.169*cos(7*a+.42)+.093*cos(5*a+.68))
            pt=c+d*factor
            pt.z=c.z+d.z*.84+h*s+(.023*sin(7*a)+.016*cos(3*a))*s
            return pt
        new=m.ring(n,leaf)
        disk(m,row,new,name,rad,r)
        row=new;rad=r
    disk(m,row,m.p(c+V((0,0,s*.227))),name,rad,0)
    if big:m.fit((-2.5914,-2.5159,-1.4047),(3.1215,1.9,5.2572))
    else:m.fit((-1.062,-.7624,-.3892),(1.0497,.8298,2.3304))
    return m
