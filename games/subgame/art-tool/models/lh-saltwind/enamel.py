"""Bake hand-authored livery, lighting, recessed seams and glass into a single sRGB atlas."""
import os
import numpy as np
from math import pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from time import monotonic
sqrt=np.sqrt
minimum=np.minimum
maximum=np.maximum
sin=np.sin
cos=np.cos
def sat(x):return np.clip(x,0.,1.)
def smooth(a,b,t):
    t=sat((t-a)/(b-a))
    return t*t*(3-2*t)
def G(t):return np.exp(-t*t)
def length(x,y):return sqrt(x*x+y*y)
def mix(a,b,t):
    return a+(np.asarray(b)-a)*t[...,None]
def rgb(*cs):return np.array(cs,dtype=np.float32)
def smin(a,b,k):
    h=sat(.5+(b-a)*.5/k)
    return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k):return -smin(-a,-b,k)
def box(x,y,w,h,r):
    u,v=abs(x)-w+r,abs(y)-h+r
    return minimum(0,maximum(u,v))+length(maximum(u,0),maximum(v,0))-r
def seg(x,y,a,b,c,d):
    x,y=x-a,y-b
    u,v=c-a,d-b
    t=sat((x*u+y*v)/(u*u+v*v))
    return length(x-u*t,y-v*t)
def rep(x,k):return (x+.5*k)%k-.5*k
rng=np.random.default_rng(370)
grain=rng.uniform(-1,1,(512,512)).astype(np.float32)
def noise(x,y):
    a,b=np.floor(x).astype(int),np.floor(y).astype(int)
    u,v=x-a,y-b
    u=u*u*(3-2*u)
    v=v*v*(3-2*v)
    return ((1-u)*grain[a%512,b%512]+u*grain[(a+1)%512,b%512])*(1-v)+((1-u)*grain[a%512,(b+1)%512]+u*grain[(a+1)%512,(b+1)%512])*v
def norm(arr):return arr/np.maximum(.0000001,np.linalg.norm(arr,axis=-1,keepdims=True))
def raster(uv,scale):
    res=int(1024*scale)
    tri=np.full((res,res),-1,np.int32)
    bc=np.empty((res,res,3),np.float32)
    clashes=0
    for i,a in enumerate(uv*scale):
        x0,y0=np.floor(a.min(0)).astype(int)
        x1,y1=np.ceil(a.max(0)).astype(int)
        yy,xx=np.mgrid[y0:y1,x0:x1]+.5
        m=np.linalg.inv((a[1:]-a[0]).T)
        dx,dy=xx-a[0,0],yy-a[0,1]
        j=m[0,0]*dx+m[0,1]*dy
        k=m[1,0]*dx+m[1,1]*dy
        inside=(j>=-1e-7)&(k>=-1e-7)&(1-j-k>=-1e-7)
        other=tri[y0:y1,x0:x1]
        clashes+=np.count_nonzero((other>=0)&(j>1e-6)&(k>1e-6)&(1-j-k>1e-6))
        other[inside]=i
        bc[y0:y1,x0:x1][inside]=np.stack([1-j-k,j,k],-1)[inside]
    assert clashes==0,('overlapping UVs',clashes)
    return tri,bc
def interp(arr,index,bary):
    return np.einsum('ijk,ij->ik',arr[index],bary)
def grow(A,valid,n):
    for _ in range(n):
        new=A.copy()
        masks=valid.copy()
        for dx,dy in ((1,1),(1,-1),(-1,-1),(-1,1),(0,-1),(-1,0),(0,1),(1,0)):
            add=np.roll(valid,(dy,dx),(0,1))&~valid
            new[add]=np.roll(A,(dy,dx),(0,1))[add]
            masks|=add
        valid=masks
        A=new
    return A
def occlusion(vs,ps,uv,fn):
    key='tmp/occlusion.npz'
    if os.path.exists(key):
        d=np.load(key)
        if np.array_equal(d['uv'],uv) and np.array_equal(d['vs'],vs) and np.array_equal(d['ps'],ps):return d['ao']
    tree=BVHTree.FromPolygons(vs.tolist(),ps.tolist(),all_triangles=True)
    which,bc=raster(uv,.375)
    ok=which>=0
    ids=which[ok]
    pos=interp(vs[ps],ids,bc[ok])
    field=np.zeros(which.shape,np.float32)
    rays=44
    dirs=[Vector((sqrt(1-z*z)*cos(i*2.39996),sqrt(1-z*z)*sin(i*2.39996),z)) for i in range(rays) for z in [2*(i+.5)/rays-1]]
    val=[]
    casts=tree.ray_cast
    for loc,n in zip(pos,fn[ids]):
        no=Vector(n)
        start=Vector(loc)+no*.002
        amount=0.
        for d in dirs:
            factor=no.dot(d)
            if factor<.01:continue
            hit=casts(start,d,2.0)[3]
            if hit!=None:
                amount+=factor*(.8/(1+hit*4.2)+.2*(1-hit*.5))
        val.append(amount*4/rays)
    field[ok]=val
    ao=grow(field,ok,3)
    for _ in range(2):ao=(ao*4+sum(np.roll(ao,s,i) for i in (0,1) for s in (1,-1)))*.125
    np.savez(key,vs=vs,ps=ps,uv=uv,ao=ao)
    return ao
def bake(mesh,vs,ps,kind,uvs,ss=2):
    sec=monotonic()
    fn=np.array([tuple(f.normal) for f in mesh.polygons],np.float32)
    vn=np.array([tuple(v.normal) for v in mesh.vertices],np.float32)
    n=vn[ps]
    # Recalculate smooth shading normals on each mechanical assembly to keep narrow fillets crisp
    for part in set(kind):
        mask=kind==part
        w=vs[ps[mask]]
        w0=norm(np.roll(w,1,1)-w)
        w1=norm(np.roll(w,-1,1)-w)
        angle=np.arccos(np.clip((w0*w1).sum(2),-1,1))
        N=np.zeros_like(vs)
        np.add.at(N,ps[mask],fn[mask,None,:]*angle[:,:,None])
        n[mask]=norm(N[ps[mask]])
        if part in ('body','nose','fin'):
            # let the crown, dorsal fillet and cowling roll into the adjoining skin
            blend=np.ones_like(w[:,:,0])
            if part=='body':
                blend=maximum(smooth(1.1,2.2,w[:,:,1]),smooth(-1.97,-2.45,w[:,:,1]))
            if part=='nose':blend=smooth(-2.54,-2.46,w[:,:,1])
            n[mask]=norm(mix(n[mask],vn[ps[mask]],blend))
    ao=occlusion(vs,ps,uvs,fn)
    print('AO done',round(monotonic()-sec,2))
    tri,bc=raster(uvs,ss)
    ok=tri>=0
    parts=np.array(list(dict.fromkeys(kind)))
    image=np.zeros((1024*ss,1024*ss,3),np.float32)
    for part in parts:
        yy,xx=np.where(np.r_[kind==part,False][tri])
        for i in range(0,len(xx),140000):
            x=xx[i:i+140000]
            y=yy[i:i+140000]
            idx=tri[y,x]
            bary=bc[y,x]
            p=interp(vs[ps].astype(np.float32),idx,bary)
            normals=norm(interp(n,idx,bary))
            u,v=(x+.5)/ss,(y+.5)/ss
            a,b=u*.375-.5,v*.375-.5
            l,h=a.astype(int),b.astype(int)
            a,b=a-l,b-h
            shade=(ao[h,l]*(1-a)+ao[h,l+1]*a)*(1-b)+(ao[h+1,l]*(1-a)+ao[h+1,l+1]*a)*b
            image[y,x]=paint(part,p,normals,shade,u,v)
        print(part,round(monotonic()-sec,2))
    img=image.reshape(1024,ss,1024,ss,3).sum(axis=(1,3))
    samples=ok.reshape(1024,ss,1024,ss).sum(axis=(1,3))
    img/=np.maximum(1,samples[:,:,None])
    img=grow(img,samples>0,7)
    return np.clip(img,0,255)/255.

def paint(part,p,n,ao,u,v):
    X,y,z=p.T
    x=abs(X)
    nx,ny,nz=n.T
    gold=rgb(255,186,41)
    jade=rgb(36,129,89)
    ink=rgb(22,65,60)
    paper=rgb(255,247,214)
    red=rgb(211,59,38)
    if part in ('wing','tail','light'):
        a,b=X,y+z*.5
    elif part in ('body','nose'):
        a,b=y+X*.61,z-X*.31
    else:
        a,b=y+X,z+X*.1
    mottle=noise(a*4,b*5)
    brush=noise(9*a+b*5,b*49+2*a+mottle*.62)
    fine=noise(a*48,b*128)
    marks=mottle*4+brush*4.2+fine*3.2+noise(a*86,b*85)*1.8
    # broad baked sunlight and coloured sky fill
    L=nx*(-.33)-ny*.38+nz*.782
    up=sat(.59+.43*nz+.105*L)
    high=sat(.34+.47*nz+.42*L)
    dark=sat(-L*.8-nz*.24)
    spec=G((L-.919)/.039)*.27+G((L-.894)/.113)*.14
    add=np.zeros_like(x)
    shine=np.zeros_like(x)
    soft=np.ones_like(x)
    c=np.broadcast_to(gold,p.shape).copy()
    def draw(col,w):
        nonlocal c
        c=mix(c,col,sat(w))
    def fill(col,d,aa=.004,opacity=1):
        draw(col,smooth(aa,-aa,d)*opacity)
    def shade(d,k=1):
        nonlocal soft
        soft*=1-k*d
    def glint(d,k=1):
        nonlocal shine
        shine+=d*k
    def seam(d,size=.006,amount=1):
        shade(G(d/(size*2.9)),.14*amount)
        shade(G(d/size),.42*amount)
        glint(G((d-size*1.42)/size),.37*amount)
    def studs(d,r=.012,amount=1):
        shade(G(d/r),.74*amount)
        glint(G((d-r*1.22)/(r*.595)),.24*amount)
    def bolt(a,b,r=.012,amount=1):
        studs(length(a,b),r,amount)
        glint(G(length(a,b-.48*r)/(.54*r)),.84*amount)
    def mail(a,b,r,stamp=True):
        # scalloped flight feathers and enamelled letter with vermilion seal
        a,b=abs(a/r),b/r
        radius=length(a,b)
        if stamp:
            fill(rgb(19,78,64),radius-1,.012)
            fill(rgb(25,96,72),radius-.953,.012)
            fill(rgb(255,215,123),abs(radius-.913)-.012,.015,.87)
        feather=minimum(minimum(box(a-.708,b-.16-.20*(a-.70),.282,.083,.065),
                box(a-.657,b+.037-.20*(a-.67),.216,.079,.062)),
                box(a-.608,b+.218-.20*(a-.62),.151,.071,.061))
        flap=box(a,b,.455,.331,.048)
        fill(ink,minimum(feather-.055,flap-.061),.014)
        fill(paper,feather,.014)
        fill(ink,flap-.047,.014)
        fill(paper,flap,.014)
        fill(rgb(255,221,159),maximum(flap,abs(b+.31)-.063),.014)
        fold=minimum(seg(a,b,.433,.298,.013,-.074)-.032,seg(a,b,.408,-.32,.131,.018)-.021)
        fill(ink,maximum(flap,fold),.017)
        fill(red,length(a,b+.046)-.091,.014)
        fill(rgb(255,180,77),length(a-.016,b+.019)-.029,.012)
    if part=='wing':
        t=abs(X)
        # painted chord coordinate follows taper, including outboard washout
        front=np.interp(t,[0,.54,.88,2.65,3.96,4.55,4.78,4.965,5.106,5.175,5.197],
                        [-.977,-.977,-.963,-.94,-.904,-.87,-.827,-.764,-.674,-.617,-.593])
        chord=np.interp(t,[0,.54,.88,2.65,3.96,4.55,4.78,4.965,5.106,5.175,5.197],
                        [1.54,1.54,1.505,1.424,1.34,1.26,1.19,1.074,.87,.68,.548])
        f=(y-front)/chord
        d=t-4.333+.11*(f-.35)
        fill(jade,-d)
        fill(paper,abs(d+.08)-.069)
        fill(paper,abs(d+.279)-.043)
        # alternating taut rib highlights
        rib=rep(t-.053,.403)
        add+=(-G((rib+.115)/.077)*5+G((rib-.005)/.025)*6+G((rib+.026)/.009)*4)*smooth(.09,.3,f)*smooth(.96,.81,f)
        add+=6*cos((t*.83+f*.2)*pi)+mottle*2+brush*2
        # rolling swaths of reflected sky on the cambered wing
        ramp=smooth(.05,.66,nz)
        shade(ramp*G((f-.699)/.133),.071)
        shade(G(t/.66),.09)
        glint(G((f-.264-.022*sin(3*t))/.154)*G((t-1.35)/2.1)*ramp,.23)
        cut=f-.136-.021*sin(2.6*t)-.0035*brush
        glint((G(cut/.031)+G((cut+.009)/.007))*(G((X+1.32)/.385)+G((X+3.31)/.22)+G((X-.19)/.55)+G((X-3.245)/.537))*ramp,.52)
        glint(G((cut-.065)/.009)*G((X+1.11)/.21)*ramp,.45)
        seam(t-.58,.008,.9)
        seam(t-.678,.006,.46)
        bolt(t-.633,rep(f-.03,.128)*1.48,.012,.76)
        for loc in [1.278,3.68,4.51]:
            seam(t-loc,.006,.65)
            bolt(t-loc+.033,rep(f-.027,.118)*chord,.01,.59)
        seam((f-.157)*chord,.005,.5)
        bolt(rep(t,.117),(f-.139)*chord,.009,.49)
        # inset flaps and hinges
        flap=maximum(abs(t-2.754)-1.86,(.778-f)*1.27)
        seam(flap,.010,1.09)
        seam(t-2.877,.009,.97*smooth(.77,.79,f))
        shade(G((f-.782)/.025)*smooth(.89,.94,t)*smooth(4.65,4.62,t),.205)
        for k in (1.06,2.68,3.08,4.43):
            pad=box(t-k,f-.781,.047,.03,.014)
            fill(rgb(219,139,35),pad,.005,.67)
            seam(pad,.004,.71)
            bolt(t-k,f-.781,.011,.88)
        # sharp sunlight along the rolled leading edge with smaller broken glints
        glint(G((f-.061)/.021)*smooth(.25,.7,nz),.28)
        glint(G((f-.048)/.006)*(smooth(-.1,.54,brush+.78*mottle)+.12),.51)
        shade(G((f-.99)/.019),.11)
        glint(G((f-.957)/.012),.17)
        top=(nz>.18)
        if np.any(top):
            ymark=(y+.329)/.963
            mail(t-2.42, np.where(top,-ymark,5.),.475)
        scuff=smooth(.77,1.23,brush+fine*.54+mottle*.41)*smooth(4.1,4.71,t)*smooth(.224,.03,f)
        draw(rgb(255,216,139),scuff)
    if part=='tail':
        edge=np.interp(x,[.19,.265,.94,1.254,1.413,1.534,1.602,1.623],[3.05,3.069,3.236,3.292,3.337,3.412,3.504,3.576])
        f=y-edge
        d=x-1.262+.138*(y-3.62)
        fill(jade,-d)
        fill(paper,abs(d+.047)-.038)
        fill(paper,abs(d+.167)-.026)
        seam(y-3.817+.028*x,.009,smooth(.213,.245,x)*smooth(1.48,1.46,x))
        seam(x-.255,.007,.9)
        seam(x-1.437,.005,.63)
        add+=G(rep(x-.049,.252)/.016)*8
        glint(G((f-.079)/.029)*smooth(0,.3,nz),.33)
        glint(G((f-.05)/.009)*smooth(.13,.73,mottle),.42)
        shade(G((x-.132)/.235),.33)
        glint(G((y-edge-.119)/.028)*G((x-.683)/.389)*smooth(.25,.68,nz),.4)
        bolt(rep(x-.247,.114),y-3.784,.011,.68)
    if part=='fin':
        le=np.interp(z,[.50,.583,.665,.84,1.22,1.422,1.541,1.613,1.642],[2.38,2.591,2.843,3.057,3.316,3.461,3.583,3.726,3.857])
        f=y-le
        d=z-1.332-(y-3.81)*.106
        fill(jade,-d)
        fill(paper,abs(d+.05)-.042)
        seam(y-4.079-.137*(z-.92),.007,.86)
        bolt(y-4.107-.137*(z-.92),rep(z,.098),.009,.62)
        seam(z-.578+.014*(y-3.1),.006,.62*smooth(2.73,2.96,y))
        glint(G((f-.052)/.018)*smooth(.535,.68,z),.38)
        add+=G(rep(y-z*.55,.224)/.016)*6
        mail((y-3.727)-.125*(z-.956),(z-.952)*1.04,.296)
        glint(G((z-1.577)/.024)*smooth(-.07,.55,brush+mottle),.29)
        shade(G((z-.449)/.219)*smooth(2.058,2.542,y),.222)
        glint(G((f-.11)/.014)*G((z-1.15)/.278),.33)
    if part=='light':
        c[:]=np.where((X>0)[:,None],rgb(255,71,47),rgb(50,247,145))
        draw(rgb(255,255,207),G((y+.464)/.038)*G((z-1.057)/.029)*.9)
        return c
    if part in ('body','nose'):
        # flowing stripe with a pinstriped upper edge
        t=sat((y+2.53)/6.69)
        crown=-.146+.594*t+.038*sin(pi*t*1.25)
        keel=crown-.078-.247*G((y+.28)/2.18)-.032*(1-t)
        draw(jade,smooth(crown+.003,crown-.003,z))
        draw(paper,smooth(keel+.003,keel-.003,z))
        fill(paper,abs(z-crown-.019)-(.012+.008*(1-t)))
        glint(G((z-keel-.013)/.005)*smooth(-2.53,-2.45,y),.18)
        add+=G((z-crown-.2)/.178)*7
        if part=='body':
            # cowl bands, piano hinges and screws
            seam(y+2.191,.007,.91)
            seam(y+2.443,.005,.57)
            seam(y+1.508,.007,.82)
            seam(y+1.399,.005,.51)
            for p0 in [-2.22,-1.542]:
                bolt(y-p0,rep(z+.087,.132),.012,.89)
            seam(X,.005,smooth(.20,.25,z)*smooth(-1.42,-1.6,y)*.66)
            glint(G((z-.261)/.028)*smooth(-1.28,-1.47,y)*smooth(-2.39,-2.21,y),.29)
            glint(G((z-.255)/.01)*smooth(-1.53,-1.62,y)*smooth(-1.99,-1.84,y),.51)
            glint(G((z-.312-.081*(y+2.1))/.014)*G((y+1.86)/.348),.66)
            glint(G((z-.304-.075*(y+2.1))/.049)*G((y+1.91)/.499),.35)
            # scattered dings along the exposed side of the ring
            wear=smooth(.58,.98,mottle*.5+brush*.61+fine*.51)*G((y+2.432)/.029)
            draw(rgb(255,237,183),wear)
            glint(G((z-crown+.022)/.009)*smooth(.34,.92,mottle+.13*brush)*G((y+1.2)/1.4),.19)
            shade(G((z-keel-.022)/.039),.067)
            # inset cooling louvers
            for loc in (-1.94,-1.841,-1.742):
                D=box(y-loc+.30*(z-.088),z-.092,.021,.074,.019)
                glint(G((D-.011)/.009),.62)
                fill(rgb(143,68,25),D,.005)
                fill(rgb(70,46,33),D+.006,.006)
            hatch=box(y+1.82-.4*(z+.397),z+.397,.235,.063,.043)
            low=smooth(.24,.36,x)
            seam(hatch,.006,low*.85)
            bolt(abs(y+1.82)-.18,abs(z+.397)-.034,.013,low*.9)
            # Door panel with rolled bottom corners and opposing latches
            panel=box(y+.461+.164*maximum(0,-z),z-.142,.579,.602,.107)
            mask=low*smooth(.32,.21,z)
            seam(panel,.008,mask)
            seam(y-.118,.007,low*smooth(.81,.728,z)*smooth(.16,.24,z))
            seam(y-1.169,.005,low*smooth(.7,.58,z)*smooth(-.402,-.169,z)*.77)
            for h in [1.871,2.757,3.827]:
                seam(y-h,.006,.53)
                bolt(y-h-.025,rep(z-.034,.097),.009,.7)
            D=box(y+.054,z-.145,.07,.016,.013)
            fill(ink,D,.004)
            fill(paper,box(y+.055,z-.152,.05,.009,.008),.005)
            bolt(y+.111,z-.153,.013,1)
            for q in (-.31,.11):
                seam(box(y+1.04+.164*max(0,-q),z-q,.02,.046,.008),.005,low*.82)
            # Postal flashes over the aft cargo bay
            for h in (1.281,1.439):
                D=box(y-h-.53*(z-.385),z-.394,.052,.095,.009)
                fill(red,D)
                glint(G((D+.007)/.004),.21)
            # Cuffs roll out from the fuselage above the paint break
            for ly,lz in [(-.21,-.339),(.105,-.294)]:
                ed=length((y-ly)*.79,z-lz)-.116
                a=smooth(.48,.61,x)
                fill(paper,ed,.004,a)
                seam(ed,.007,a*.86)
                shade(G((ed+.025)/.027),a*.25)
            mount=length((y+.03)*.88,(x-.37)*1.27)-.21
            seam(mount,.009,smooth(-.437,-.568,z)*.85)
            shade(G(mount/.049),smooth(-.44,-.52,z)*.26)
            shank=length((y+1.765)*.875,x)-.182
            seam(shank,.008,smooth(-.45,-.6,z))
            shade(G(shank/.044),smooth(-.45,-.6,z)*.19)
            # luggage door and quarter-turn locks
            h=box(y-.666,z+.331-.163*(y-.666),.319,.125,.05)
            seam(h,.006,low*.94)
            bolt(abs(y-.666)-.262,abs(z+.331-.163*(y-.666))-.081,.017,low)
            # Cabin glazing. The reflection is built in several planes inside the rubber surround.
            def glass(d,a,b,W):
                nonlocal c,soft,shine,marks
                seam(d-.045,.005,.91)
                glint(G((d-.026)/.009),.45)
                shade(G((d-.011)/.009),.47)
                fill(rgb(40,53,56),d-.016)
                fill(rgb(138,106,65),abs(d-.001)-.003)
                inner=d+.009
                g=smooth(.005,-.005,inner)
                h=sat(b)
                col=mix(rgb(28,74,109),rgb(71,164,208),smooth(.04,.63,h))
                col=mix(col,rgb(16,55,91),smooth(.49,1.03,h)*.95)
                col=mix(col,rgb(164,228,237),.12*G((b-.54)/.31))
                # cloudbank and blue reflected horizon
                for o,r,shift in [(.017,.58,.20),(.09,.87,-.65)]:
                    m=(a+shift)*1.31+.84*W+.12*np.sign(X)
                    cloud=smooth(.076,-.009,b-.187-.14*cos(m*5.2)-.08*sin(m*6.22)-o)
                    for cx,cy,rad in [(-.41,.23,.16),(-.25,.28,.215),(-.05,.201,.164),(.081,.19,.094),(.3,.19,.122),(.473,.227,.183)]:
                        cloud=maximum(cloud,smooth(.019,-.008,length(m-cx,(b-o-cy)*.71)-rad*.89))
                    col=mix(col,rgb(255,251,233),cloud*.765*sat(b*1.72+.07)*r)
                for cx,cy,rad in [(-.21,.47,.068),(-.08,.518,.065),(-.154,.515,.082),(-.286,.49,.037),(-.175,.572,.046)]:
                    D=length(a+.58*W+cx,(b-cy-.092*W)*.727)
                    col=mix(col,rgb(255,255,240),smooth(rad*1.1,rad*.66,D)*.46)
                # dashboard silhouettes under the reflections
                shadow=smooth(.024,-.019,b-.084-.129*G((a-.42)/.24)-.097*G((a+.31)/.206))
                col=mix(col,rgb(23,64,99),.72*shadow)
                refl=a-.27*(b-.5)+.035*sin(3*b)+.24*(W-.67)+.075*np.sign(X)
                col=mix(col,rgb(205,246,250),.30*G((refl+.31)/.198)+.18*G((refl-.41)/.065))
                col=mix(col,rgb(255,255,243),.82*smooth(.062,.034,abs(refl+.205))*smooth(-.1,.84,b)+.94*G((refl+.314)/.013)*smooth(.18,.71,b))
                col=mix(col,rgb(255,255,239),.9*G((refl+.26)/.017)*G((b-.718)/.17))
                col=mix(col,rgb(23,43,69),G((inner+.003)/.038)*(.53+.34*h))
                col=mix(col,rgb(204,242,247),.70*G((inner+.017)/.006)*(1-h))
                col=mix(col,rgb(239,250,241),.70*G((inner+.011)/.005)*W*smooth(.56,.85,h))
                draw(col,g)
                soft=soft*(1-g)+g
                shine=shine*(1-g)
                marks*=1-.64*g
                return g
            # windshield crosses both charts at spine
            rise=.55*(z-.408)+.45*(y+1.397)+.022*(x/.515)**2
            front=box(x-.271,rise-.219,.244,.209,.048)
            front=maximum(front,maximum(y+.795,.213-z))
            gl=glass(front,x/.524-.52,rise/.441,.32)
            # two side pieces with softened corners
            h=.754+.012*y
            d0=smax(-1.015+.693*(z-.218)-y,y-.034,.20)
            d1=smax(.225-z,h*-1+z,.112)
            d=smax(d0,d1,.171)
            d=maximum(d,.413-x)
            gl+=glass(d,y+.449,(z-.221)/.538,.69)
            h=.743-.113*(y-.192)
            d=smax(smax(.201-y,y-.991+.523*(z-.263),.16),smax(.251+.045*(y-.24)-z,z-h,.1),.182)
            d=maximum(d,.408-x)
            gl+=glass(d,(y-.568)*1.24,(z-.267)/.438,1.18)
            # skin fasteners along the window frames
            bolt(rep(y+.041,.144),z-.181,.008,smooth(-1.024,-.944,y)*smooth(.091,.02,y)*low*.8)
            # warm ambient shadow under roof and loading overhang
            shade(G((y+.103)/1.03)*G((z-.794)/.49),.18*(1-.65*gl))
            # Aft skylight recessed into the tumblehome behind the wing
            edge=box(X,y-1.024+.57*X**2,.331,.168,.108)
            edge=maximum(edge,.475-z)
            gl+=glass(edge,X/.645,(1.194-y-.57*X**2)/.33,.5)
            shade(G((y-.68)/.396)*G((z-.745)/.359),.27*(1-.59*gl))
            glint(G((x-.28)/.048)*smooth(.46,.62,z)*G((y-1.54)/.26),.25)
            glint(G((z-(.511-.11*(y-1.81)))/.033)*smooth(1.56,1.79,y)*smooth(2.95,2.38,y),.32)
            glint(G((z-(.488-.109*(y-1.81)))/.009)*smooth(1.56,1.79,y)*smooth(2.11,1.91,y),.45)
            shade(G((z-.449)/.219)*smooth(2.058,2.542,y)*smooth(.2,.46,z),.222)
            # Fillet surrounding the fixed stabiliser
            dist=box(y-3.525,z-.346-.009*sin((y-3.4)*4),.536,.091,.089)
            fillet=smooth(.037,.094,x)*smooth(.26,.391,z+abs(y-3.52)*.26)
            fill(gold,dist,.006,fillet)
            seam(dist,.005,fillet*.87)
            shade(G((dist+.009)/.049),fillet*.244)
            glint(G((y-2.879)/.57)*G((z-.466)/.031)*smooth(.126,.202,x),.25)
            glint(G((z-.537)/.012)*G((y-2.245)/.23)*G(x/.14),.28)
        else:
            gl=0.
            # gasket, inset spinner seat, twin teardrop intakes and chin scoop
            R=length(x,z+.17)
            D=R-.202
            fill(gold,D-.055)
            shade(G((D-.012)/.025),.49)
            fill(ink,D+.003)
            fill(jade,D+.018)
            seam(D-.018,.004,.9)
            shine+=G((D-.037)/.008)*.24
            rot=x-.271-.426*(z+.259)
            nostril=length(rot*1.17,z+.259)-.068
            seam(nostril-.015,.006,.83)
            fill(rgb(115,69,27),nostril-.006)
            fill(rgb(33,43,50),nostril)
            fill(rgb(17,32,41),nostril+.027)
            chin=box(X,z+.439-.068*(x/.244)**2,.154,.033,.029)
            seam(chin-.012,.004,.84)
            fill(ink,chin)
            fill(rgb(37,33,31),chin+.006)
            glint(G((z+.086)/.016)*G((X+.065)/.039),.57)
            glint(G((z+.055)/.026)*G((X+.068)/.058),.35)
            glint(G((z+.065)/.007)*G((X+.079)/.023),.75)
            glint(G((R-.301)/.013)*smooth(-.1,.112,z),.35)
    else:gl=0.
    if part=='brace':
        d=(u-628)%200/187
        draw(paper,d*0+1)
        e=minimum(d,1-d)
        fill(rgb(183,141,88),e-.081)
        fill(paper,e-.064)
        seam(e-.078,.008,1)
        seam(e-.14,.006,.88)
        shade(G(e/.151),.29)
        glint(G((e-.102)/.015),.49)
        glint(G((e-.315)/.218)*G((L-.45)/.267),.34)
        glint(G((d-.28)/.225),.168)
        f=((v-844)%50)/37
        glint(G((f-.94)/.053)*smooth(.06,.19,e),.43)
        shade(G((f-.546)/.17),.19)
        bolt(e-.048,rep(f-.164,.49)*.354,.016,.85)
    if part in ('mainleg','noseleg'):
        c[:]=jade
        if part=='mainleg':
            root=length((x-.411)*.95,z+.608)
            bolt0=length((z+1.084),y+.004)
            fill(paper,abs(root-.292)-.016)
            seam(root-.19,.009,.93)
            seam(z+1.002,.008,.92)
            shade(G((z+.65)/.15),.33)
            side=smooth(.53,.915,abs(nx))
            fill(ink,bolt0-.064,.005,side)
            fill(rgb(166,185,183),bolt0-.041,.005,side)
            fill(rgb(64,81,79),bolt0-.022,.005,side)
            glint(G((bolt0-.038)/.009)*smooth(-1.08,-1.052,z)*side,.66)
            glint(G((ny+.78)/.171)*G((z+.864)/.16)*smooth(-.13,.67,nz),.36)
            shade(G((z+1.259)/.084),.13)
            fill(ink,z+1.268+.25*(y-.062),.006,.66)
        else:
            seam(z+.753,.006,.94)
            seam(z+.951,.007,.94)
            fill(paper,abs(z+.929)-.013)
            bolt0=length(z+1.119,y+1.75)
            fill(ink,bolt0-.046,.005,smooth(.55,.9,abs(nx)))
            fill(rgb(166,185,183),bolt0-.031,.005,smooth(.55,.9,abs(nx)))
            glint(G((ny+.837)/.128)*G((z+.924)/.118),.26)
            shade(G((z+.828)/.07),.22)
    # warm bounce, low chroma blue shade, and separate high value daubs on enamel
    warm=sat((c[:,0]-c[:,2])*.008)
    light=.665+.269*up+.115*high-.062*dark
    light=light*(1-gl)+gl
    c=c*light[:,None]
    c[:,1]-=warm*(1-up)*21
    c[:,2]+=12*(1-high)
    c[:,1]+=smooth(132,183,c[:,0])*smooth(83,145,c[:,2])*(1-up)*10
    c[:,2]-=smooth(110,159,c[:,0])*smooth(83,145,c[:,2])*(1-up)*18
    c[:,0]+=warm*9
    c=c*soft[:,None]+(add+marks)[:,None]
    c=mix(c,rgb(255,253,217),sat(shine+spec*(1-gl)))
    c*= (1-.81*ao*(1-gl*.46))[:,None]
    c[:,2]+=ao*22
    c[:,0]+=ao*6
    return c
