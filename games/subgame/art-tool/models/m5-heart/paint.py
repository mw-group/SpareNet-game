import bpy,os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi
from bake import expand
def mix(a,b,t):return a+(np.array(b)-a)*np.array(t)[...,None]
def clip(t):return np.clip(t,0.,1.)
def fade(x,a,b):
    u=clip((x-a)/(b-a));return u*u*(3-2*u)
def bell(t):return np.exp(-t*t)
def col(v):return np.array(v)[:,None]
def sample(a,x,y):
    x=np.clip(x,0,a.shape[1]-1.001);y=np.clip(y,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
class Pigments:
    def __init__(self):
        src=bpy.data.images.load(os.path.abspath('pigments.png'))
        a=np.zeros(src.size[0]*src.size[1]*4,'f')
        src.pixels.foreach_get(a)
        self.a=255*a.reshape(src.size[1],src.size[0],4)[::-1,:,:3].copy()
        self.centers=[(313,316),(934,314),(310,926),(931,923)]
        self.r=[]
        for k,(u,v) in enumerate(self.centers[:3]):
            t=np.arange(1440)[:,None]*pi/720;d=np.arange(235,355)[None,:]
            r,g,b=sample(self.a,u+np.cos(t)*d,v-np.sin(t)*d).transpose(2,0,1)
            ok=(r-b>79) if not k else (r-g>54)
            radius=235+np.argmax(~ok,axis=1)
            radius=np.where(radius==235,300,radius).astype(float)
            for _ in range(7):radius=.5*radius+.25*(np.roll(radius,1)+np.roll(radius,-1))
            self.r.append(radius)
    def rho(self,k,t):return self.r[k][np.round(t*720/pi).astype(int)%1440]
    def art(self,k,x,y):
        u,v=self.centers[k]
        if k<3:
            t=np.arctan2(y,x)
            s=np.minimum(1,(self.rho(k,t)-5)/np.sqrt(x*x+y*y+1e-7))
            x=x*s;y=y*s
        return sample(self.a,u+x,v-y)

def randomgrid(x,y):
    z=np.sin(x*127.1+y*311.7)*43758.5453
    return (z-np.floor(z))-.5
def noise(x,y):
    x=x.astype('d');y=y.astype('d')
    u=np.floor(x);v=np.floor(y);a=fade(x-u,0,1);b=fade(y-v,0,1)
    return ((1-a)*randomgrid(u,v)+a*randomgrid(u+1,v))*(1-b)+((1-a)*randomgrid(u,v+1)+a*randomgrid(u+1,v+1))*b
def grit(x,y):
    return 1.2*noise(x*8,y*7)+.84*noise(19*x+8*y,-6*x+16*y)+.67*noise(36*x,41*y)+.45*noise(-87*x,85*y)
def circle(x,y,r):return np.sqrt(x*x+y*y)-r
def line(x,y,d,e,w):return fade(np.abs(x-d),w,e)
def stamp(c,x,y,grain):
    # A little sky and sunset on a perforated blue stamp.
    a=x-.696;b=y-.717
    X=(a*.979-b*.207)*1.066;Y=(a*.207+b*.979)*1.066
    A=np.abs(X);B=np.abs(Y)
    border=np.maximum(A-.211,B-.215)
    mask=np.maximum(A-.211+.014*np.cos(132*Y),B-.215+.014*np.cos(132*X))
    c=mix(c,[112,46,18],.72*fade(mask,.026,-.007))
    c=mix(c,[255,238,183],fade(mask,.009,-.004))
    inner=np.maximum(A-.164,B-.164)
    blue=mix(np.array([75,112,158]),[140,191,197],clip(.57-3.4*Y))
    sun=circle(X+.027,Y-.021,.061)
    blue=mix(blue,[255,204,105],fade(sun,.006,-.004))
    hill=np.minimum.reduce([circle(X+.148,Y+.1,.117),circle(X+.065,Y+.135,.117),circle(X-.081,Y+.089,.107),circle(X-.161,Y+.08,.071)])
    blue=mix(blue,[248,222,166],fade(hill,.005,-.01))
    hill=np.minimum.reduce([circle(X+.129,Y+.14,.075),circle(X-.05,Y+.191,.116),circle(X-.17,Y+.159,.094)])
    blue=mix(blue,[85,136,160],fade(hill,.005,-.009))
    c=mix(c,[136,79,48],fade(abs(inner-.014),.008,.001))
    c=mix(c,blue+col(14*grain),fade(inner,.003,-.004))
    tx=x-.392;ty=y-.735
    r=circle(tx,ty,.151)
    ink=np.maximum(fade(abs(r),.011,.004),fade(abs(r+.044),.009,.002))
    ins=clip(1.-np.abs(ty+.16*tx)*74)*fade(abs(tx),.093,.07)
    ink=np.maximum(ink,ins)
    for t in [-.052,.014,.079]:
        u=ty-t-.12*tx-.022*np.sin(32*tx)
        ink=np.maximum(ink,fade(abs(u),.012,.004)*fade(tx,.084,.14)*fade(tx,.532,.482))
    c=mix(c,[74,45,51],ink*clip(.65+.3*grain))
    return c

def paper(tag,x,y,d,n,a,occ):
    nx,ny,nz=n.T
    X,Y,side,j=a[:,:4].T
    g=grit(x,y);dapple=g+noise(3*x+.46,3*y-.5)
    tone=clip(.50+.24*y-.10*x-.13*(x*x)+.056*dapple+.13*ny-.063*nx)
    c=mix(np.array([232,168,105]),[255,241,198],tone)
    c+=col(g)*[6,10,13]
    sideEdge=np.minimum(1.50-abs(x),1.05-abs(y))
    wear=fade(sideEdge+.028*g,.158,-.014)
    fold=tag=='lid'
    if tag=='lip':
        return mix(np.array([122,63,35]),[250,190,115],clip(.53+side*.46))
    # tide lines left by dried tears
    for u,v,r in [(-.736,.097,.125),(-.777,-.083,.084),(1.294,-.343,.16),(.568,-.58,.055),(-.354,.562,.081),(-1.159,-.568,.149)]:
        w=circle(x-u,(y-v)*.73,r)+.029*g+.012*noise(x*34,y*37)
        c-=col(.32*fade(w,.014,-.013)+.31*bell(w/.009))*[10,34,36]
    for u in [-.753,1.304,-.364]:
        t=bell((x-u+.012*np.sin(y*9)+.006*g)/.025)*bell((y-.19)/.47)
        c-=col(t)*[7,15,24]
        run=u+.012*np.sin(y*9)+.005*g
        c+=col(bell((x-run+.021)/.009)*bell((y-.22)/.53))*[11,15,21]
    if not fold:
        top=fade(nz,-.28,.44)
        # bottom folded seams, softened ridges and broad wrinkles
        yy=y+.994;xx=1.445-abs(x)
        f=(yy-xx*.765+.026*np.sin(x*4))*.81
        crease=(.74*bell(f/.016)+.42*bell((f-.019)/.05)+.21*bell((f-.027)/.128))*top
        c-=col(crease)*[79,81,58]
        c+=col((.89*bell((f+.022)/.013)+.24*bell((f+.079)/.09))*top)*[42,52,46]
        lid=np.interp(np.abs(x),[0,.255,.79,1.188,1.415],[-.235,-.11,.295,.613,.815])
        t=lid-y
        shadow=(.76*fade(t,.053,.0)+.63*fade(t,.159,.014)+.28*fade(t,.278,.1))*top*fade(abs(x),1.468,1.32)
        c-=col(shadow)*[81,89,61]
        # Back: a blind-embossed stationery border, double keyline and a small postage mark
        rr=np.minimum(1.35-abs(x),.894-abs(y))
        mark=(.53*bell(rr/.013)+.28*bell((rr-.039)/.009))*(1-top)
        c-=col(mark)*[82,86,57]
        c+=col(bell((rr+.018)/.012)*(1-top))*[18,22,21]
        c-=col((1-top)*fade(j,2,0))*[36,50,39]
        c-=col((1-top)*bell((y+.07)/.65)*.45)*[22,32,30]
        c+=col(fade(j,0,2)*.47)*[10,16,14]
        c-=col(fade(j,1.9,.1))*[38,54,40]
        c+=col(bell((j-1.77)/.25))*[18,24,23]
        c-=col(fade(j,.4,.0))*[46,40,32]
        # Tucked edges on the narrow side of the packet
        c-=col(bell((d-.043)/.018)*fade(sideEdge,.046,.0))*[71,72,42]
        c+=col(bell((d-.076)/.016)*fade(sideEdge,.046,.0))*[26,39,34]
        c-=col(wear)*[23,24,19]
        # Burnished directional rubs running in from the worn edge.
        scuff=fade(sideEdge,.241,.013)*fade(g+.24*noise(x*56,y*6),.025,.7)
        c-=col(scuff)*[13,22,30]
        c+=col(bell((sideEdge-.078-.018*dapple)/.013))*[14,20,20]
    else:
        f=(1-j)*(1.27-.76*abs(x))
        c+=col(.48+.44*bell((f-.03)/.21))*[17,19,21]
        c-=col(.74*bell((f-.151)/.121))*[8,10,7]
        c-=col(fade(f,.024,.002))*[55,70,48]
        c+=col(bell((f-.027)/.011))*[27,43,49]
        c-=col(bell((f-.061)/.008))*[24,31,26]
        c-=col(fade(side,0,-1))*[52,71,58]
        c-=col(fade(y,.98,1.079))*[36,52,41]
        c+=col(bell((y-1.008)/.023))*[20,24,22]
        c=stamp(c,x,y,g)
    # marks from compression at the fold
    for s in [-1,1]:
        w=1.47-s*x
        for a0,b0,t,k in [(.84,.25,.34,1),(-.94,-.4,.32,1),(.37,-.32,.20,.63),(.44,.07,.14,.55),(-.62,.13,.32,.8)]:
            l=y-a0+b0*w-.012*np.sin(16*w)
            intensity=fade(w,t,t*.14)*k
            c+=col((bell((l-.023)/.021)-bell(l/.015))*intensity)*[32,39,34]
    # Warm wax bloom, kept soft enough for the open state.
    r=circle(x-.03,y+.051,.506)
    c-=col(.79*bell(r/.064)+.38*bell(r/.14))*col(fade(d,.12,.3))*[49,69,61]
    c-=col(np.maximum(0.,g-.54)*11)*[.35,1.,1.46]
    return c*col(1.-.33*occ)

def pigment(source,tag,P,N,A,o):
    x,y,z=P.T;nx,ny,nz=N.T
    key=clip(.47+.54*ny-.30*nx+.23*nz)
    if tag in ['lid','paper','lip']:return paper(tag,x,y,z,N,A,o)
    if tag in ['petal','sepals']:
        X,Y,r,h,k,_=A.T
        out=np.zeros_like(P)
        if tag=='petal':
            for i in [0,1]:
                t=np.round(k)==i;out[t]=source.art(i+1,X[t],Y[t])
            out*=col(.71+.24*fade(h,2,2.85)+.12*key)
        else:
            f=clip(.52*key+.35*r+.19*np.sin(5*np.arctan2(Y,X)+h)-.17)
            out=mix(np.array([62,13,35]),[208,54,56],f)
            out+=col(bell((h-1.63)/.29)*f)*[34,26,14]
        return out*col(1.-.64*o)
    if tag=='billet':
        X,Y,h=A[:,:3].T
        return source.art(3,X*293,Y*206)*col(.69+.31*fade(h,.86,2))*col(1-.57*o)
    if tag in ['seal','amber']:
        X,Y,h,br,l,_=A.T
        if tag=='seal':
            t=source.art(0,X*292,Y*292)
            c=t*col(.835+.165*fade(h,.079,.111))
            c=mix(c,[255,214,97],.7*bell((br-.27)/.18))
            c=mix(c,[88,34,24],.95*fade(br,.41,.91))
        else:
            c=mix(np.array([86,34,21]),[225,116,18],clip(.29+.38*key+3.4*h-.41*br))
            c+=col(bell((h-.073)/.019)*(.47+.5*key))*[47,47,17]
        return c
    if tag=='leaf':
        u,v,r=A[:,:3].T
        b=grit(u*.25,v)
        val=clip(.52*key+.25*v+.12*r+.12*fade(u,.0,-.22)+.064*b)
        c=mix(np.array([14,30,40]),[115,155,72],val)
        ridge=bell(u/.088)
        lateral=bell(np.sin((v-.227*abs(u))*pi*4)/.20)*(1-abs(u))
        c+=col((.85*ridge+.36*lateral)*fade(v,1,.64))*[69,66,26]
        c-=col(bell((u-.127)/.064))*[21,23,16]
        c+=col(fade(abs(u),.84,1))*[27,30,19]
        return c*col(1-o*.63)
    t,a,b,r,h,s=A.T
    if tag in ['thorn','collar']:
        if tag=='collar':return mix(np.array([78,22,45]),[176,85,23],clip(.24*key+5*s))
        c=mix(np.array([151,68,17]),[255,194,47],clip(.93*key+.59*s-.32))
        c+=col(bell((key-.835)/.081)*.63+bell((s-.81)/.27)*.59)*[58,55,72]
        return (c+col(bell((s-.266)/.078))*[29,21,11])*col(1-o*.64)
    # Claret cambium. Sinuous streaks track the sweep even around a curl.
    streak=noise(a*8+2*np.sin(4*t),b*9+1.7*t)+.52*noise(18*a+np.cos(7*t),21*b+2*t)
    w=noise(4*a+t*2,b*4+t)
    key=clip(.38+.46*ny-.254*nx+.178*abs(nz)+.047*w+.043*streak)
    wine=mix(np.array([41,14,42]),[69,16,42],h)
    blush=mix(np.array([124,43,81]),[164,44,65],h)
    c=mix(wine,blush,clip(.8*key+.17*ny+.15*abs(nz)+.13*np.sin(2.6*t)-.108+.147*streak))
    c+=col(.58*fade(key,.60,1)+.27*bell((key-.91)/.135))*[46,23,24]
    highlight=clip(-.27*nx+.645*ny+.70*abs(nz)+.045*streak)
    streak2=bell((ny-.505+.12*nx+.113*w+.092*streak)/.107)*abs(nz)**.85
    c+=col(streak2*(.39+.133*np.sin(7*t)))*[92,67,64]
    c+=col(bell((ny+.68-.08*streak)/.21)*.19)*[92,40,80]
    c+=col((.62+.56*noise(4*a+3*t,b*4))*bell((highlight-.989)/.039)+.36*bell((highlight-1.)/.117))*[113,74,71]
    c+=col((1-abs(nz))**5*fade(ny,-.58,.34))*[26,13,17]
    c+=col(fade(r,.09,.024))*[33,7,8]
    # Catchlight along the winding grain.
    trail=bell((ny-.27-.16*nx-.125*streak)/.078)*abs(nz)**1.3
    c+=col(trail*(.34+.19*np.cos(t*5.03)))*[90,62,42]
    return c*col(1-.65*o)

def bake(ms,obs,source,boxes):
    lighting()
    h=w=1024
    dest=np.zeros((h,w,3),dtype='f');mask=np.zeros((h,w),dtype=bool)
    rng=np.random.default_rng(14)
    dirs=[]
    for k in range(96):
        a=2*pi*.61803399*k;z=(k+.5)/48-1;r=np.sqrt(1-z*z)
        dirs.append(Vector((np.cos(a)*r,np.sin(a)*r,z)))
    for m,obj in zip(ms,obs):
        me=obj.data;pts=np.array(m.p);attr=np.array(m.param)
        ns=np.array([(v.normal.x,v.normal.z,-v.normal.y) for v in me.vertices])
        occ=np.zeros(len(pts))
        if m.name=='letter':
            tree=BVHTree.FromPolygons(pts,[f[0] for f in m.f],all_triangles=True)
            for k,(pt,n) in enumerate(zip(pts,ns)):
                N=Vector(n);P=Vector(pt)+.008*N
                val=total=0
                for d in dirs:
                    dp=N.dot(d)
                    if dp<=.04:continue
                    point,_,idx,r=tree.ray_cast(P,d,.34)
                    if point:val+=dp*(1-r/.34)**1.35
                    total+=dp
                occ[k]=val/max(total,.001)
        for tag in sorted(set(f[3] for f in m.f)):
            fs=[f for f in m.f if f[3]==tag]
            ids=np.array([f[0] for f in fs]);q=np.array([f[2] for f in fs])
            lo=np.floor(q.min(1)).astype(int);wh=np.ceil(q.max(1)).astype(int)-lo
            sz=np.prod(wh,axis=1);idx=np.repeat(np.arange(len(ids)),sz)
            loc=np.arange(len(idx))-np.repeat(sz.cumsum()-sz,sz)
            i=loc%wh[idx,0]+lo[idx,0];j=loc//wh[idx,0]+lo[idx,1]
            delta=q[:,1:]-q[:,0:1]
            u,v=np.einsum('ni,nij->nj',np.c_[i+.5,j+.5]-q[idx,0],np.linalg.inv(delta)[idx]).T
            good=(u>=0)&(v>=0)&(u+v<=1)
            u=u[good];v=v[good];i=i[good];j=j[good];ix=ids[idx[good]]
            bary=np.c_[1.-u-v,u,v]
            def interp(arr):return np.einsum('ni,nij->nj',bary,arr[ix])
            N=interp(ns);N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],.00001)
            P=interp(pts);A=interp(attr)
            C=pigment(source,tag,P,N,A,interp(occ[:,None])[:,0])
            if m.name=='letter' and tag in ('wood','paper','lid','leaf','billet','sepals'):
                # Stratification on a two texel grid, then reconstruct across the chart
                ip=(i//2)*512+j//2
                _,used,recover=np.unique(ip,return_index=True,return_inverse=True)
                amt=contact(P[used],N[used],tree)[recover]
                if tag=='paper':amt*=np.where((P[:,2]>.1)&(A[:,3]>1.8),.28,.57)
                if tag=='lid':amt*=.49
                if tag in ('wood','leaf','sepals'):amt*=.81
                C=bounce(C,amt)
            dest[j,i]=np.clip(C+rng.normal(0,1.68,(len(C),1)),1,255)
            mask[j,i]=True
    expand(dest,mask,12)
    dest[~mask]=[95,39,53]
    img=bpy.data.images.new('The Unopened',width=w,height=h,alpha=False)
    data=np.ones((h,w,4),dtype='f');data[:,:,:3]=dest[::-1]/255
    img.pixels.foreach_set(data.ravel())
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=92
    img.save_render(os.path.abspath('tmp/heart.jpg'),scene=sc)
    bpy.data.images.remove(img)
    print('JPEG bytes',os.path.getsize('tmp/heart.jpg'))
    im=bpy.data.images.load(os.path.abspath('tmp/heart.jpg'),check_existing=False)
    im.pack()
    mat=bpy.data.materials.new('body');mat.use_nodes=True;mat.use_backface_culling=True
    nt=mat.node_tree;tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=im;nt.links.new(tex.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes.active=tex
    return mat

def bounce(vec,shade):
    # The broad leaves cast soft shadows, the rolled lip throws a tighter one.
    return vec*(1-shade[:,None]*[.70,.97,1.02])
def contact(p,ns,tree):
    shade=np.zeros(len(p),'f')
    for i,(q,n) in enumerate(zip(p,ns)):
        v=Vector(q);N=Vector(n)
        if not N.length:continue
        start=v+N*.008
        front=1 if n[2]>=0 else -1
        s=0.
        for d in SUN[front]:
            if N.dot(d)<.04:continue
            co,norm,j,dist=tree.ray_cast(start,d,.48)
            if co:s+=(1.-dist/.48)**1.4
        shade[i]=s/len(SUN[front])
    return shade
def lighting():
    global SUN
    SUN={k:[] for k in [1,-1]}
    for i in range(24):
        a=i*2.39996;r=np.sqrt((i+.5)/24)*1.29
        for k in [-1,1]:
            SUN[k].append(Vector((-.35+r*np.cos(a),.56+r*np.sin(a),k)).normalized())
