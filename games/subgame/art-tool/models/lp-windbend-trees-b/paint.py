"""Bake the unlit palette and brushwork into one sRGB atlas. Coordinates here are
in texels from the bottom left. Packed rectangles include their bleed."""
import numpy as np, math
from forms import unit,vec,family
from math import pi,tau
D=1024
tiles={}
def layout():
    for i,name in enumerate(['boulder','rock','crag']):
        x=[0,341,682][i]
        tiles[name]=dict(foot=(x,0,341,45),sun=(x,45,341,116),
                east=(x,161,237,63),west=(x,224,237,56),
                suncap=(x+237,161,104,75),eastcap=(x+237,236,52,44),westcap=(x+289,236,52,44))
    tiles['pillar']=dict(foot=(0,280,576,96),sun=(0,376,374,244),east=(374,376,202,163),suncap=(374,539,110,81),eastcap=(484,539,92,81))
    tiles['bush']=dict(leaf=(576,280,448,340),bloom=(0,954,94,70),sepals=(304,954,70,70))
    tiles['tea']=dict(cushion=(626,620,243,258),end1=(869,620,155,129),end2=(869,749,155,129))
    tiles['cactus']=dict(stem=(0,620,230,334),left=(230,620,144,167),right=(230,787,144,167),leftcap=(94,954,70,70),rightcap=(164,954,70,70),bloom=tiles['bush']['bloom'],sepals=tiles['bush']['sepals'])
    tiles['dry']=dict(bark=(374,620,126,404),twig0=(500,620,126,134),twig1=(500,754,126,135),twig2=(500,889,126,135),cut=(234,954,70,70))
    tiles['fern']=dict(spear=(626,878,214,146),back=(840,878,184,146))
layout()
pad=5.5
def texcoords(m,name):
    uv=[]
    for k,p in zip(m.ch,m.uv):
        x,y,w,h=tiles[family(name)][k]
        q=p.copy()
        if k in ('spear','back'):q=q[:,::-1]
        px=(q*[w-pad*2,h-pad*2]+[x+pad,y+pad])/D
        uv.append(px)
    return np.array(uv)

def dot(a,b):return np.sum(a*b,axis=-1)
def norm(a):return np.sqrt(dot(a,a))
def normalize(a):return a/np.maximum(norm(a)[...,None],1.e-9)
def sat(x):return np.clip(x,0.,1.)
def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def blend(a,b,f):
    a=np.array(a);b=np.array(b)
    return a+(b-a)*np.asarray(f)[...,None]
def colors(f,stops):
    return np.stack([np.interp(sat(f)*(len(stops)-1),np.arange(len(stops)),ch) for ch in zip(*stops)],-1)
def noise(x,y):
    # interpolated dry brush chatter
    a=np.floor(x);b=np.floor(y)
    q=x-a;r=y-b
    def h(i,j):
        return (np.sin(i*127.1+j*311.7+32.)*43758.54)%1
    return (1-q)*((1-r)*h(a,b)+r*h(a,b+1))+q*((1-r)*h(a+1,b)+r*h(a+1,b+1))
def sq(x):return x*x
def pulse(x,s=1):return np.exp(-sq(x/s))
def arc(x):return np.abs((x+.5)%1-.5)*2
def hash1(x):return (np.sin(x*43.829+4.723)*41731.331)%1
def sharp(x):return np.maximum(0,x)
def light(n):return dot(n,unit(vec(-.47,-.38,.85)))
def grid(w,h):
    y,x=np.mgrid[0:h,0:w]
    return (x+.5-pad)/(w-2*pad),(y+.5-pad)/(h-2*pad)

class Cage:
    def __init__(self,m):
        self.m=m
        P=np.array(m.p);F=np.array(m.t)
        self.F=F
        self.P=P
        a,b,c=P[F].transpose(1,0,2)
        cross=np.cross(b-a,c-a)
        self.N=N=normalize(cross)
        self.V=V=np.zeros_like(P)
        self.near=near=np.zeros((len(F),3),int)
        self.turn=turn=np.zeros((len(F),3))
        self.dist=dist=np.zeros((len(F),3))
        ed={}
        for j in range(3):
            a,b,c=np.roll(P[F],-j,axis=1).transpose(1,0,2)
            theta=np.arccos(dot(normalize(b-a),normalize(c-a)).clip(-1,1))
            np.add.at(V,F[:,j],theta[:,None]*N)
            dist[:,j]=norm(cross)/norm(c-b)
            for i,t in enumerate(F):
                u,v=t[(j+1)%3],t[(j+2)%3]
                ed[u,v]=(i,j)
                near[i,j]=i
                if (v,u) in ed:
                    k,l=ed[v,u]
                    near[i,j]=k;near[k,l]=i
                    turn[i,j]=turn[k,l]=np.sign(np.dot(P[t[j]]-P[u],-N[k]))*np.linalg.norm(N[i]-N[k])
        V[:]=normalize(V)
        # local sky obscuration. sample three points on each nearby triangle
        ao=np.zeros(len(P))
        for sample in (.2,.6,.85):
            ctr=((a+b+c)/3)*(1-sample)+a*sample
            ray=ctr[None,:,:]-P[:,None,:]
            r2=dot(ray,ray)
            omega=norm(cross)/2/(r2*pi+.42*norm(cross)+1e-8)
            angles=sharp(dot(V[:,None,:],ray))*sharp(dot(-N[None,:,:],ray))/(r2+1e-8)
            ao+=(omega*angles).sum(1)/3
        self.ao=sat(ao)
    def raster(self,k,w,h):
        u,v=grid(w,h)
        ids=np.where(np.array(self.m.ch)==k)[0]
        rid=np.full((h,w),-1,int);score=np.full((h,w),-1e9)
        bary=np.zeros((h,w,3))
        for i in ids:
            tri=self.m.uv[i]
            if k in ('spear','back'):tri=tri[:,::-1]
            pix=tri*[w-2*pad,h-2*pad]+[pad,pad]
            n=9
            x0,y0=np.maximum(np.floor(pix.min(0)-n).astype(int),0)
            x1,y1=np.minimum(np.ceil(pix.max(0)+n).astype(int),[w,h])
            sl=np.s_[y0:y1,x0:x1]
            xy=np.stack([u[sl],v[sl]],axis=-1)-tri[0]
            ab=xy@np.linalg.inv(tri[1:]-tri[0])
            b=np.concatenate([1-ab.sum(-1,keepdims=True),ab],axis=-1)
            alt=np.abs(np.linalg.det(pix[1:]-pix[0]))/norm(np.roll(pix,-1,0)-np.roll(pix,1,0))
            dv=(b*alt).min(-1)
            keep=dv>score[sl]
            score[sl][keep]=dv[keep]
            rid[sl][keep]=i;bary[sl][keep]=b[keep]
        bad=rid<0
        rid[bad]=ids[0];bary[bad]=[1.,0,0]
        b=sat(bary);b/=np.maximum(1e-8,b.sum(-1,keepdims=True))
        def interp(pts):return (pts[self.F[rid]]*b[...,None]).sum(-2)
        g=Surface()
        g.p=interp(self.P);g.n=self.N[rid];g.vn=normalize(interp(self.V))
        g.nn=self.N[self.near[rid]]
        g.ao=(self.ao[self.F[rid]]*b).sum(-1)
        g.d=self.dist[rid]*b;g.t=self.turn[rid]
        g.u=u;g.v=v;g.rid=rid;g.b=b;g.score=score
        g.k=k;g.mask=score>=-.01
        return g
class Surface:
    def bevel(self,r,soft=.45):
        a=np.exp(-(self.d/r)**1.5)
        n=normalize(self.n+np.sum(self.nn*a[...,None],axis=-2))
        return normalize(blend(n,self.vn,soft))
def spread(C,inside):
    # Pull edge colour through at least 6px, including outside concave UVs
    A=C.copy();M=inside
    for i in range(9):
        if M.all():break
        B=A*M[...,None];S=M.astype(float)
        for j in [0,1]:
            B=B+np.roll(B,1,j)+np.roll(B,-1,j)
            S=S+np.roll(S,1,j)+np.roll(S,-1,j)
        where=(S>0)&~M
        A[where]=B[where]/S[where,None]
        M=M|where
    return A

sand=[(66,33,54),(125,54,59),(177,77,52),(217,106,58),(243,146,75),(255,182,99),(255,225,153)]
chalk=[(62,57,72),(108,94,96),(151,131,119),(185,165,137),(222,202,168),(247,232,196),(255,252,227)]
slate=[(34,37,67),(57,62,101),(86,94,130),(117,133,162),(159,172,193),(192,202,217),(244,236,216)]
def fracture(X,Y,pts):
    # variable-width irons, their corners graduating into a hairline
    d=np.full_like(X,1e3);side=np.zeros_like(d);width=np.zeros_like(d)
    for (a,b,r),(c,e,l) in zip(pts,pts[1:]):
        x,y=c-a,e-b
        t=sat(((X-a)*x+(Y-b)*y)/(x*x+y*y))
        ds=(X-a-t*x)**2+(Y-b-t*y)**2
        hit=ds<d
        side[hit]=np.sign((X[hit]-a)*y-(Y[hit]-b)*x)
        width[hit]=(r+t[hit]*(l-r))
        d=np.minimum(d,ds)
    return np.sqrt(d)*side,width

def mineral(g,name):
    pillar=name=='pillar';snow=name=='crag';limestone=name=='rock'
    scale=6.65 if pillar else 1.
    x,y,z=(g.p/scale).transpose(2,0,1)
    z0=z if not pillar else z*.69
    # Chisel bevel, intermittent rather than mechanically even
    a=x-.67*y
    scuff=noise(13*a,19*z)+.58*noise(32*(x+y),39*z)+.44*noise(64*a,64*z)
    n=g.bevel(scale*.057*(.56+.43*scuff[...,None]),.29)
    face=light(n)
    direct=smooth(-.36,.55,face)
    height=sat((z0+.22)/2.3)
    sky=smooth(-.8,.88,n[:,:,2])
    value=.131+.351*height+.191*face+.111*direct+.118*sky-.55*g.ao
    if pillar:value-=.16*sharp(-n[:,:,2])*smooth(.56,.85,z)
    value+=.039*sharp(n[:,:,0])*smooth(.12,-.76,face)
    value-=.092*smooth(.40,-.052,z)
    value+=.035*np.sin(.6+x*3-y*1.4+z*.85)
    # Broad flowing beds, stepped washes, fine ribbons of sediment.
    curve=z-.29*x+.23*y+.115*np.sin(x*2.6+z*1.47-y*1.9)+.039*arc(x*.81+y*.76+z*1.12)
    if pillar:curve=z-.16*x-.075*y+.13*np.sin(3*x+2*y+z*2.45)+.05*arc(x*1.4-y*.34+z*.46)
    if limestone:curve=z+.24*x+.18*y+.124*np.sin(x*3+z*2+y*.6)
    if snow:curve=z-.38*x-.16*y+.139*arc(x*.63+z*.63-y*.25)
    bed=curve*(1.6 if pillar else 1.39)+.12*noise((y-x)*1.17,curve*1.77)+.048*noise(a*3,curve*4)
    vein=.04*noise(x*7+y*9,z*6)+.022*noise(y*15-x*7,z*14)
    bed+=vein
    slow=noise(a*2.4+y*.63,bed*3.3)
    plate=noise(x*3.8+z*1.5,y*2.3-z*4.3)
    grain=noise(x*12+y*7,z*27)
    bands=.061*np.sin(tau*(bed+.02))+.068*((bed+.13)%1<.235)-.095*((bed+.31)%1<.122)
    bands+=.025*((bed*1.78+.51)%1<.15)-.038*((bed*3.05+.022)%1<.145)
    bands+=.094*pulse(arc(bed+.125+slow*.052),.087)*smooth(.34,.69,slow)
    bands+=.065*smooth(.55,.7,noise(a*1.6,bed*9))-.04*smooth(.7,.74,noise(-a*1.42,bed*6.9))
    bands*=(.51+.65*direct)
    value+=bands*(.42 if snow else .60 if limestone else .86)
    value+=(plate-.5)*.11+(slow-.5)*.08+.026*(grain-.5)
    value+=.020*(scuff-.95)
    # Reflect sky light under ledges and brush warm broken edges on salient ridges.
    turn=g.t;d=g.d/scale
    within=np.minimum(light(g.n)[...,None],light(g.nn))
    glint=sat(.35+.87*np.maximum(light(g.n)[...,None],light(g.nn)))
    chisel=.015+.055*sq(sat((scuff-.27)*.71))
    convex=smooth(.18,1.,turn)
    groove=smooth(-.14,-1.,turn)
    height_edge=(convex*glint*pulse(d,chisel[...,None])).max(-1)
    ridge=(convex*glint*pulse(d,.11)).max(-1)
    valley=(groove*pulse(d,.094)).max(-1)
    value+=.143*height_edge+.042*ridge-.20*valley
    value-=.066*sharp(.35-plate)
    value+=.039*(plate>.65)-.045*(plate<.25)
    # Marble threads and little mica flecks set into the larger planes
    speck=smooth(.69,.74,noise(16*a,bed*28))*smooth(.55,.64,grain)
    value+=speck*.075
    pen=chalk if limestone else slate if snow else sand
    dark=pen[0]
    tint=(255,235,176) if not snow else (234,239,255)
    C=colors(value,pen)
    # deliberately placed forked fissures
    veins=[
    [(-.78,-.20,0),(-.69,.34,.014),(-.35,.59,.028),(-.35,.68,.015),(-.47,.75,.036),(-.33,1.28,.025),(-.17,1.42,.036),(-.10,1.91,.0)],
    [(-.35,.68,.014),(-.09,.84,.021),(.22,.92,0)],
    [(1.72,-.11,0),(1.62,.28,.022),(1.70,.54,.01),(1.51,.85,.00)],
    [(.324,1.13,0),(.57,1.38,.023),(.55,1.73,.01),(.83,2.2,0)]]
    if pillar:
        veins=[
        [(-.91,.0,0),(-.66,.28,.021),(-.65,.55,.013),(-.53,.63,.03),(-.47,1.15,.018),(-.34,1.46,0)],
        [(-.65,.55,0),(-.92,.76,.022),(-1.1,.84,0)],
        [(.47,.02,0),(.39,.41,.02),(.56,.82,.039),(.54,1.14,.012),(.41,1.20,0)],
        [(-.21,1.39,0),(-.15,1.82,.02),(-.18,2.09,.029),(.06,2.23,.022),(.16,2.56,.011),(.14,2.73,0)],
        [(-.21,2.04,.023),(-.28,2.13,.012),(-.35,2.31,0)],
        [(-.62,3.29,0),(-.31,3.61,.034),(-.27,3.73,.023),(.11,3.93,0)],
        [(1.02,.77,0),(1.17,1.34,.022),(1.16,1.55,.012),(.96,1.77,0)]]
    if limestone:
        veins=[[(.183,.1,0),(.133,.29,.017),(-.158,.45,.018),(-.27,.73,.029),(-.44,.78,.016),(-.62,1.55,0)],
               [(-.27,.73,.016),(-.23,1.02,.012),(.015,1.37,0)],
               [(.59,1.1,0),(.467,1.65,.032),(.293,1.79,.006),(.27,1.93,0)]]
    if snow:
        veins=[[(.223,.48,0),(.09,.71,.016),(.248,1.22,.028),(.196,1.28,.013),(.292,1.84,.037)],
               [(.247,1.22,.018),(.514,1.41,.017),(.84,1.66,0)],
               [(-.854,-.28,0),(-.715,.53,.032),(-.56,.65,.023),(-.428,.85,0)]]
    uvx=x+.196*y if not snow else .92*x-.21*y
    if pillar:uvx=x+.137*y+.123
    for j,series in enumerate(veins):
        sd,w=fracture(uvx+.019*(grain-.5),z+.019*(plate-.5),series)
        valid=smooth(.04,.48,np.abs(g.vn[:,:,1]))*smooth(.002,.014,w)
        if pillar:valid*=.68
        C=blend(C,dark,pulse(sd,w+.008)*valid*.67)
        C=blend(C,tint,pulse(sd-1.50*w,w*.59+.012)*valid*(.18+.40*grain))
    C=blend(C,tint,height_edge**1.52*(.48+.39*sat(scuff-.55)))
    # snow with an indigo cast shadow, a lumpy receding edge and a sunlit cornice
    if snow:
        fall=np.minimum(arc(x*2.8-.2*y+.28),arc(y*3-x*.4))
        line=z-(1.51+.224*x+.15*y+.110*np.sin(x*4+y*4)+.081*np.cos(x*7.32-y*9)+.11*fall+.051*plate)
        line=np.maximum(line,z-1.94)
        line=np.maximum(line,z-(.662+.10*x+.075*y+.132*fall+.075*grain)-1.18*sat((1.247-x)*5))
        bank=smooth(-.009,.018,line)
        C=blend(C,[38,49,89],pulse(line+.04,.091)*.72)
        S=colors(.521+.246*face+.13*height_edge+.098*noise(a*2,z*3)-.29*pulse(line,.048),[(78,111,166),(159,189,231),(223,240,255),(255,254,247)])
        S=blend(S,[255,255,255],pulse(line-.035,.026)*.81)
        S=blend(S,[221,244,255],.42*pulse(z-1.81+.3*y,.036))
        C=blend(C,S,bank)
    return C

def paint(models):
    atlas=np.full((D,D,3),[144,84,51],float)
    for name,tileset in tiles.items():
        m=models[name]
        cage=Cage(m)
        for k,(x,y,w,h) in tileset.items():
            if k in ('bloom','sepals') and name=='bush':continue
            g=cage.raster(k,w,h)
            if name in ('boulder','crag','pillar','rock'):c=mineral(g,name)
            else:c=flora(g,name,w,h)
            c=spread(c,g.mask)
            atlas[y:y+h,x:x+w]=c
    return np.clip(atlas,0,255)/255.

greens=[(10,39,51),(14,64,56),(28,94,56),(61,128,56),(111,165,50),(160,200,50),(212,231,80),(254,249,150)]
def leaf_paint(g,w,h,kind):
    n=g.bevel(.09,.76)
    z=g.p[:,:,2]
    u,v=grid(w,h)
    bush=kind=='leaf'
    lightness=light(n)
    if bush:
        base=.030+sat(z+.11)*.51+.180*lightness-.15*g.ao
        base-=.09*pulse(np.abs(u-.5)-.14,.04)*pulse(v-.5,.28)
    else:
        base=.093+.396*sat(z+.70)+.15*lightness-.103*pulse(z,.24)
    base+=.046*noise(u*10,v*7)+.052*noise(u*23,v*21)
    base-=.09
    out=colors(base*.85,greens)
    R=np.random.default_rng(8123)
    rnd=R.uniform
    # A lance drawn as two brushed surfaces around a swept midrib, with a thin
    # catchlight on the exposed side and a painted cast shadow below the tip.
    def leaf(x,y,angle,L,W,bend,key,variation,wrap=False):
        d=np.cos(angle);e=np.sin(angle)
        t=abs(W)+abs(bend)+6
        xa,xb=sorted([x,x+L*d]);ya,yb=sorted([y,y+L*e])
        a,b=max(0,int(xa-t)),max(0,int(ya-t))
        c,f=min(w,int(xb+t)),min(h,int(yb+t))
        if a>=c or b>=f:return
        sl=np.s_[b:f,a:c]
        Y,X=np.mgrid[b:f,a:c]
        i=X-x+.5;j=Y-y+.5
        s=(i*d+j*e)/L
        q=(-e*i+d*j)
        def shape(s,q):
            r=sat(s)
            bow=(4*r*(1-r))*(1.14-.29*r)
            spine=bend*bow
            width=W*(np.sin(r*pi)**.80)*(.82+.47*r)*(1+.11*np.sin(6*r+variation))
            return width,q-spine
        width,bias=shape(s,q)
        ex=-np.minimum(0,np.minimum(s,1-s))*L
        cov=smooth(-.64,.69,width-np.abs(bias)-ex)
        # cast to the bottom right with a fractional colour fringe
        ss=s+(-2*d+3.1*e)/L
        sx,sy=shape(ss,q+2*e+3.1*d)
        shadow=smooth(-3,3,sx-np.abs(sy)+1.7+np.minimum(0,np.minimum(ss,1-ss))*L)
        old=out[sl]
        old=blend(old,np.array([5,31,41]),shadow*.59)
        k=bias/np.maximum(1,width)
        facing=np.sign(d-.64*e+.12)
        a1=k*facing
        crease=smooth(-.10,.085,a1)
        s=sat(s)
        central=pulse(bias,1.15)*smooth(0,.63,s)
        tip=pulse(s-.76,.23)
        patch=base[sl]
        plane=smooth(.19,.52,1-np.abs(k))*.047+.10*crease
        shade=key+.050+.14*(s-.44)+plane+.059*tip-.112*pulse(s,.27)
        shade+=.026*(arc((s-np.abs(k)*.144)*4.8+variation)-.5)
        shade-=.040*pulse(a1+.20,.142)
        # chipped return edges, bright veins
        shade+=.092*pulse(a1-.86,.11)*smooth(.38,.68,s)
        shade+=.086*central+.087*pulse(a1-.42,.27)*pulse(s-.56,.26)*(variation>.43)
        shade+=.111*pulse(a1-.11,.059)*pulse(s-.31,.22)
        C=colors(shade+patch,greens)
        C=blend(C,[253,251,154],(.29*central+.16*pulse(a1-.9,.085)*tip)*smooth(.25,.65,patch+key))
        out[sl]=blend(old,C,cov)
    if bush:
        # crowns of different sizes lean outwards from the three growing points
        for layer,(nleaf,dist,ls) in enumerate([(34,142,52),(38,119,43),(31,99,44),(27,82,48),(23,60,52),(17,40,54),(12,20,52),(6,1,50)]):
            step=tau/nleaf
            for j in range(nleaf):
                a=(j+rnd(-.165,.165))*step+.67*layer
                d=dist+rnd(-9,9)
                x=w/2+d*1.30*np.cos(a);y=h/2+d*.97*np.sin(a)
                angle=a+.72*np.sin(3*a+.22)+rnd(-.43,.44)+.24
                if layer>=5:angle+=.51
                L=ls*rnd(.78,1.28)
                W=L*rnd(.19,.297)
                leaf(x,y,angle,L,W,rnd(-.17,.20)*L,rnd(-.101,.051)-.053*np.cos(a-.6),rnd())
        # curled sprays over each shoulder
        for x0,y0,theta in [(119,183,pi+.3),(315,144,-.60),(228,169,1.76)]:
            for r in range(10):
                a=theta+(r%5-1.8)*.48+rnd(-.18,.18)
                l=rnd(40,64) if r<5 else rnd(25,48)
                leaf(x0+rnd(-8,8),y0+rnd(-6,6),a,l,l*rnd(.14,.215),l*rnd(.08,.18),rnd(-.05,.06),rnd())
    elif kind=='cushion':
        for j in range(5):
            for sign in (-1,1):
                for i in range(17):
                    x=i*w/16+rnd(-6,6)
                    y=h*.5+sign*(113-j*23+rnd(-7,7))
                    l=rnd(28,47);w1=rnd(6,11)
                    angle=sign*pi/2+rnd(-.82,.91)+.29*np.sin(x/24+j)
                    leaf(x,y,angle,l,w1,rnd(-6,6),rnd(-.135,.055),rnd())
        for i in range(43):
            x=i*w/42;y=h*.5+rnd(-15,15)
            leaf(x,y,rnd(-.8,.8)+pi*(i%2),rnd(24,43),rnd(5,9),rnd(-6,6),rnd(-.116,.013),rnd())
    else:
        for j in range(6):
            for i in range(12):
                x=i*w/11+rnd(-6,6)
                y=16+j*22+rnd(-6,6)
                a=-pi*.5+rnd(-.74,.78)
                leaf(x,y,a,rnd(25,39),rnd(5,9),rnd(-6,6),rnd(-.114,.04),rnd())
    return out
def flower(g):
    x,y=2*g.u-1,2*g.v-1
    theta=np.arctan2(y,x)
    l=np.sqrt(x*x+y*y)
    q=np.cos(theta*5)
    shade=.088+.59*l+.095*q+.136*pulse(x+y+.6,.34)+.16*pulse(l-.86,.085)
    C=colors(shade,[(97,14,63),(190,22,73),(241,53,93),(255,122,151),(255,190,202),(255,244,227)])
    C=blend(C,[255,246,222],.55*pulse(l-.68,.234)*pulse(arc(theta*5/tau+.10),.074))
    C=blend(C,[139,30,46],smooth(.42,.30,l+.046*np.cos(theta*10)))
    C=blend(C,[255,160,16],smooth(.34,.286,l+.035*np.cos(theta*10)))
    for i in range(6):
        a=i*tau/6
        d=np.sqrt(sq(x-.203*np.cos(a))+sq(y-.20*np.sin(a)))
        C=blend(C,[255,235,104],smooth(.11,.066,d))
    C=blend(C,[255,247,160],smooth(.136,.1,l))
    return C

def frond(g):
    x=2*g.v-1;t=g.u
    width=np.minimum(1.,sat((1-t)/.33))
    q=x/np.maximum(.1,width)
    k=np.abs(q)
    # bi-colour folded blade with branching parallel venation
    s=t-.19*k-.065*k*k+.031*np.sin(11*t)*k+.025*x
    shaft=.048+smooth(.0,.94,t)*.66
    val=shaft+.056*(x<0)+.047*pulse(q+.41,.37)
    val+=.076*smooth(.15,.86,(s*5)%1)+.117*pulse(arc(s*5),.116)-.108*pulse(arc(s*5+.113),.116)
    val+=.021*np.sin(s*138)
    val+=.128*pulse(k-.98,.062)-.088*pulse(k-.89,.081)+.047*pulse(k-.78,.12)
    val-=.108*pulse(q-.12,.064)
    val+=.23*pulse(q+.043,.065)+.105*pulse(q,.175)
    val+=.008*noise(x*44,t*42)
    if g.k=='back':val=val*.88-.062
    C=colors(val,greens)
    C=blend(C,[242,248,124],pulse(q,.026)*.57*smooth(.11,.94,t))
    return C
def succulent(g):
    x,y,z=g.p.transpose(2,0,1)
    n=g.bevel(.047,.87)
    trunk=g.k=='stem';cap=g.k.endswith('cap')
    u,v=g.u,g.v
    t=n[:,:,2]
    face=dot(n,unit(vec(-.71,-.30,.73)))
    sky=smooth(-.55,.87,t)
    key=.205+.24*face+.245*sat((z+.14)/3.11)+.149*sky-.5*g.ao
    base=[(13,41,56),(19,68,65),(26,101,65),(63,139,63),(127,176,54),(190,211,63),(249,245,137)]
    if cap:
        a=np.sqrt((u-.5)**2+(v-.5)**2)
        return colors(.69+.092*np.cos(np.arctan2(v-.5,u-.5)*6)+.22*a,base)
    num=12 if trunk else 8
    r=u*num+.077*np.sin(6.73*v+2*pi*u*2)+.028*np.cos(13*v+18*pi*u)
    # recessed flutes following the elbow up to the crown
    freq=(r+.5)%1-.5
    deep=arc(r+.5)
    crest=arc(r)
    cavity=pulse(deep,.16)
    fill=pulse(freq+.15,.143)
    joint=(smooth(0,.27,v) if not trunk else (1-.75*pulse(np.abs(x)-.234,.104)*pulse(np.abs(y),.23)*pulse(z-1.63,.48)))
    shadow=.051*np.cos(tau*r)-.109*cavity-.044*pulse(freq-.335,.09)
    edge=.163*pulse(freq+.19,.075)+.053*pulse(freq+.28,.17)*sat(.79+face)
    key+=(shadow+edge+.044*fill)*joint
    key+=.052*pulse(z-3.11,.21)+.022*np.cos(r*tau*2+.6)
    key+=.025*(noise(r*6,v*18)-.48)+.019*(noise(r*20,z*55)-.5)
    key+=.09*sat(-face)*pulse(z-1.9,1.26)
    key-=.073*sat(.108-v)*9 if not trunk else 0
    key+=.12*(1-np.abs(2*v-1))*pulse(freq+.14,.036)
    C=colors(key,base)
    C=blend(C,[53,160,144],pulse(freq+.28,.065)*sat(-face)*.62)
    # Short honey-coloured bristles, painted in the same UV space as the flutes
    row=np.floor(r+.5)
    ry=(v*(7 if trunk else 4)+.43*(row%2)+.13*np.sin(2*pi*row/num))
    layer=np.floor(ry+.5)
    dx=freq*(1. if trunk else .87)
    dy=(ry-layer)*2.24
    allow=(layer>=1)&(layer<(7 if trunk else 4))&((row+layer)%3!=0)&(joint>.62)
    rr=np.sqrt(sq(dx)+sq(dy))
    ang=np.arctan2(dy,dx)
    shade=pulse(dx-.035,.184)*pulse(dy+.094,.143)
    C=blend(C,[25,41,36],shade*.95*allow)
    C=blend(C,[124,68,23],smooth(.18,.118,rr)*allow)
    spike=.056+.275*sq(sharp(np.cos(ang*3-.92)))
    C=blend(C,[249,164,51],smooth(spike+.028,spike-.033,rr)*allow)
    C=blend(C,[255,243,161],smooth(spike*.94,spike*.39,rr+.038*dx-.014*dy)*allow)
    C=blend(C,[255,248,183],pulse(dx+.032,.069)*pulse(dy-.047,.072)*allow)
    C=blend(C,[12,40,48],smooth(.48,-.17,z)*.53)
    return C

def timber(g):
    u,v=g.u,g.v
    x,y,z=g.p.transpose(2,0,1)
    n=g.bevel(.027,.61)
    trunk=g.k=='bark'
    pen=[(51,30,47),(81,41,42),(111,60,47),(148,84,56),(183,117,71),(218,157,93),(246,190,117),(255,227,165)]
    if g.k=='cut':
        r=np.hypot(u-.50,v-.51)+.026*np.sin(v*17-u*12)+.018*np.cos(u*31+v*4)
        return colors(.78-.14*arc(r*12)-.15*pulse(r-.44,.018)+.164*r,pen)
    count=9 if trunk else 5
    sc=v*(1. if trunk else .51)
    def drift(u,v):
        return .74*np.sin(v*8.46-.35)+.146*np.sin(13.6*v+tau*u)+.112*np.sin(12.2*v+tau*u*3)+.22*np.cos(7.9*v-2*tau*u)
    a=u*count+drift(u,sc)
    if trunk:
        for ku,kv in [(.78,.291),(.185,.53),(.436,.21),(.678,.73),(.01,.24)]:
            dx=((u-ku+.5)%1-.5)*8+.12*np.sin((v-kv)*15)
            dy=(v-kv)*8
            a+=.69*dx*pulse(dx,.74)*pulse(dy,.56)
    # long flaring ribbons of twisted grain
    b=a+.036*np.sin(a*4*pi+19*sc)
    cut=arc(b)
    flute=arc(b-.25)
    band=arc(a*2.29+.11*np.sin(v*24))
    r=noise(a*2,sc*7)
    face=dot(n,unit(vec(-.50,-.41,.86)))
    shade=.285+.238*sat(z*.41+.05)+.226*face-.49*g.ao
    shade+=.073*(r-.39)+.034*(noise(a*7,sc*44)-.5)+.042*np.cos(a*tau)
    shade-=.187*pulse(cut,.21)+.078*pulse(cut,.069)
    shade+=.184*pulse(flute,.28)+.12*pulse(flute,.076)
    shade-=.108*pulse(band,.119)*smooth(.2,.79,r)+.04*pulse(arc(a*3+v*1.6),.20)
    shade+=.096*pulse(arc(a*1.95+v*1.24),.079)
    shade+=.11*pulse(cut-.43,.094)*smooth(.42,.87,r)
    shade+=.189*smooth(.94,1.,v)
    C=colors(shade,pen)
    if trunk:
        for ku,kv in [(.78,.291),(.185,.53),(.436,.21),(.678,.73),(.01,.24)]:
            dx=((u-ku+.5)%1-.5)*8+.12*np.sin((v-kv)*15)
            dy=(v-kv)*8
            s=np.sqrt(sq(dx*1.36)+sq(dy*1.06))
            C=blend(C,[67,34,38],.74*pulse(s-.52,.051)+.95*smooth(.36,.16,s))
            C=blend(C,[252,183,104],.56*pulse(s-.417,.089)*smooth(.25,-.25,dx+dy))
    return blend(C,[52,26,42],smooth(.49,-.19,z)*.56)

def flora(g,name,w,h):
    if g.k=='bloom':return flower(g)
    if g.k=='sepals':
        x,y=g.u-.5,g.v-.5
        a=.054*np.cos(np.arctan2(y,x)*5)
        L=2*np.hypot(x,y)
        return colors(1.12*L-.27+a+.079*pulse(arc(np.arctan2(y,x)*5/tau-.26),.13),[(90,19,45),(158,21,56),(217,46,91),(249,87,121),(255,151,183)])
    if name in ('tea','bush'):return leaf_paint(g,w,h,g.k)
    if name=='cactus':return succulent(g)
    if name=='fern':return frond(g)
    return timber(g)
