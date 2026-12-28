"""Unlit colour bake. Work in display RGB like a painted cel, not linear lighting."""
import numpy as np
from math import pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from maps import unit,norm,dot,raster
from pathlib import Path
import hashlib
cache_preview=False
rng=np.random.default_rng(5582)
table=rng.random(65536,dtype=np.float32)*2-1

def sat(t):return np.clip(t,0.,1.)
def sc(a,b,t):
    t=sat((t-a)/(b-a))
    return t*t*(3-2*t)
def mix(c,d,f):
    return c+(np.asarray(d,dtype='f')-c)*f[...,None]
def gauss(t):
    return np.exp(-t*t)
def gradient(knots,value):
    g=np.array(knots)
    return np.stack([np.interp(value,g[:,0],channel) for channel in g[:,1:].T],-1).astype('f')
def noise(x,y,z,soft=True):
    # Interpolated pigment, occasionally broken into hard flecks.
    ix=np.floor(x).astype('i');iy=np.floor(y).astype('i');iz=np.floor(z).astype('i')
    k=ix+iy*197+iz*703
    u=x-ix;v=y-iy;w=z-iz
    if soft:
        u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w)
    def n(d):return table[(k+d)&65535]
    return (((n(0)*(1-u)+n(1)*u)*(1-v)+(n(197)*(1-u)+n(198)*u)*v)*(1-w)+
        ((n(703)*(1-u)+n(704)*u)*(1-v)+(n(900)*(1-u)+n(901)*u)*v)*w).astype('f')

def expand(pix,valid,count=8):
    for _ in range(count):
        new=np.zeros_like(valid)
        for axis in (0,1):
            for d in (-1,1):
                a=np.roll(valid,d,axis)
                ii,jj=np.where(a&~valid&~new)
                pix[ii,jj]=pix[(ii-d*(axis==0))%len(pix),(jj-d*(axis==1))%pix.shape[1]]
                new|=a
        valid|=new
    return pix

def interpolate(arr,xy):
    a,b=np.floor(xy).astype('i').T
    u,v=(xy-np.floor(xy)).T
    c=(a+1).clip(max=arr.shape[1]-1);d=(b+1).clip(max=arr.shape[0]-1)
    return mix(mix(arr[b,a],arr[b,c],u),mix(arr[d,a],arr[d,c],u),v)

def ao_rays(s,uv,normal):
    # Bake visibility of a large sky source and soft sun. Reuse between colour states.
    resolution=351
    key=hashlib.sha256(s.X.tobytes()+s.F.tobytes()+uv.tobytes()).hexdigest()[:14]
    cache=Path('tmp/sky'+key+'.npy')
    if cache_preview and cache.exists():return np.load(str(cache))
    xy,fi,bary=raster(uv[s.F[:s.cap]]*(resolution-1)+.5)
    pos=((s.X[s.F[fi]])*bary[:,:,None]).sum(1)
    bvh=BVHTree.FromPolygons(s.X,s.F[:s.cap],all_triangles=True)
    # Scatter a fixed Fibonacci hemisphere.
    h=(np.arange(64)+.5)/64.
    a=np.arange(len(h))*2.39996323
    dirs=np.c_[np.sin(a)*np.sqrt(1-h*h),np.cos(a)*np.sqrt(1-h*h),h]
    sun=unit(np.array([-.53,-.49,1.]))
    keylight=dirs@sun>.82
    vd=[Vector(d) for d in dirs]
    rays=[]
    for n in normal:
        wt=np.maximum(0,dirs@n+.14)
        w=np.stack([wt/(wt.sum()+.01),keylight*wt/((keylight*wt).sum()+.01)],1)
        rays.append([(vd[i],float(w[i,0]),float(w[i,1])) for i in range(len(vd)) if wt[i]>.0])
    cast=bvh.ray_cast
    occ=np.zeros((resolution,resolution,2),'f')
    valid=np.zeros((resolution,resolution),bool)
    for i,p in enumerate(pos+.006*normal[fi]):
        loc=Vector(p)
        ao=shadow=0.
        for d,w,l in rays[fi[i]]:
            dst=cast(loc,d,2.8)[3]
            if dst is not None:
                ao+=w/(1+dst*2.0);shadow+=l/(1+dst*.5)
        x,y=xy[i]
        occ[y,x]=ao,shadow
        valid[y,x]=True
    expand(occ,valid,5)
    v=(occ*4+sum(np.roll(occ,di,axis) for axis in (0,1) for di in (-1,1)))/8
    if cache_preview:np.save(str(cache),v)
    return v

def baked_frame(s,uv):
    a,b,c=s.X[s.F[:s.cap]].transpose(1,0,2)
    fn=unit(np.cross(b-a,c-a))
    angles=np.empty((s.cap,3))
    edge=np.empty((s.cap,3))
    neigh={}
    for i,tri in enumerate(s.F[:s.cap]):
        for j,v in enumerate(tri):
            k,l=tri[(j+1)%3],tri[(j+2)%3]
            neigh[v,k]=i
            e,f=s.X[k]-s.X[v],s.X[l]-s.X[v]
            angles[i,j]=np.arccos(np.clip(unit(e)@unit(f),-1,1))
            edge[i,j]=norm(np.cross(e,f))/norm(e-f)
    normals=np.zeros_like(s.X)
    np.add.at(normals,s.F[:s.cap].ravel(),(angles[...,None]*fn[:,None,:]).reshape(-1,3))
    normals=unit(normals)
    bends=np.zeros_like(edge)
    for i,tri in enumerate(s.F[:s.cap]):
        for j,v in enumerate(tri):
            k,l=tri[(j+1)%3],tri[(j+2)%3]
            other=neigh.get((l,k),i)
            bends[i,j]=np.sign((s.X[v]-s.X[k])@fn[other])*-np.sqrt(max(0.,2-2*fn[i]@fn[other]))
    return fn,normals,edge,bends,ao_rays(s,uv,fn)

# Deep mineral shadow, wet body, sunward planes, chalk and reflected sky.
palettes=[
[(54,39,60),(104,73,82),(161,120,107),(203,147,101),(241,181,113),(255,221,169),(255,240,202)],
[(62,29,52),(109,56,53),(146,77,54),(181,99,65),(214,125,77),(244,157,100),(255,185,112)],
[(21,24,54),(44,48,73),(66,74,103),(82,95,126),(97,112,147),(131,153,185),(166,190,205)],
[(35,47,59),(76,89,74),(107,126,87),(125,152,93),(144,178,94),(171,211,116),(212,231,134)],
[(75,33,57),(114,57,66),(157,83,75),(189,101,81),(224,125,92),(244,150,108),(255,186,133)],
[(12,18,48),(27,31,62),(38,45,83),(50,62,103),(57,79,125),(78,104,152),(108,139,181)]]
sky=[(105,183,180),(159,108,132),(86,152,183),(71,164,149),(154,101,133),(57,119,159)]
chalk=[(255,236,206),(255,196,138),(179,213,233),(204,232,150),(255,189,148),(141,176,215)]
def stone(s,frame,xy,fi,bary):
    fn,vn,edge,bend,occ=frame
    F=s.F[fi]
    p=(s.X[F]*bary[:,:,None]).sum(1).astype('f')
    n=fn[fi].astype('f');m=unit((vn[F]*bary[:,:,None]).sum(1)).astype('f')
    distance=edge[fi]*bary
    curves=bend[fi]
    x,y,z=p.T
    cavity,shadow=interpolate(occ,xy*(len(occ)-1)).T
    # Angled scumbling in layers ranging from broad planes to flecks of shell grit.
    X=(x-.48*z+.34*y);Y=(y+.22*z-.18*x)
    brush=noise(X*4,Y*4,z*3)
    swirl=noise(x*6-4,y*6,z*8)
    u=(X+.031*swirl);v=Y-.032*brush
    grain=noise(u*18,v*18,z*9,False)
    fine=noise(32*u,32*v,z*21)
    grit=noise(x*86,y*79,z*75)
    chip=sc(.035,.17,grain+.41*fine+.14*grit)
    irregular=.048*brush+.019*swirl+.014*grain+.008*fine
    level=z+irregular
    width=np.maximum(.015,.042+.018*grain+.02*swirl+.012*fine)
    ridge=(gauss(distance/width[:,None])*curves).max(1)
    crack=(-gauss(distance/(width[:,None]*1.15))*curves).max(1)
    broad=(gauss(distance/.115)*curves).max(1)
    # Slightly soften the angular low mesh while retaining large carved facets.
    N=unit(.62*n+.38*m)
    Nx,Ny,Nz=N.T
    sun=N@unit(np.array([-.62,-.48,.88]))
    topness=sc(.39,.94,Nz)
    low=sc(.94,.24,level)

    tide=level+.081*np.sin(5*x+3*y)+.055*swirl+.075*chip
    wash=sc(.86,.57,tide)
    value=.298+.191*sun+.154*Nz+.24*topness+.144*sc(.37,1.72,z)
    value-=.156*low+.117*wash+.13*sc(.25,0,z)
    value-=.090*sc(.64,.215,z)
    value-=.32*cavity+.14*shadow+.145*np.maximum(crack,0.)
    value+=.048*brush+.042*swirl+.032*grain+.018*fine+.034*(chip-.5)+.018*grit
    value+=.037*broad+.103*ridge
    # Twin swept silica seams. They thicken where the cliff bows out, then disappear.
    level2=z-.183*np.sin(2.87*x+1.57*y+.76)+.07*np.cos(3*y-1.78*x)+.021*swirl+.008*grain+.004*fine
    bed=level2-1.031+.10*np.sin(3.06*y-x+.8)
    if getattr(s,"island",False):
        bed=z-1.036-.178*x+.095*np.sin(3.15*x+2.43*y+.41)+.052*np.sin(4.9*y-x)+.019*swirl+.009*grain
        value+=.046*sc(.85,.39,z)-.077*gauss((z-.47)/.23)
        value+=.032*sc(.73,1.02,z)
    taper=.5+.5*np.sin(2.54*x-2.7*y-1)
    hair=bed+.061+.066*taper
    thick=.035+.046*taper
    strata=sc(thick+.012,thick-.012,abs(bed))+.79*sc(.028,.013,abs(hair))
    strata*=sc(.92,.38,Nz)*sc(-.61,.31,brush*.5+.45+np.sin(2.4*x-2.8*y)*.46)
    strata*=sc(.8,.25,cavity)*(.91+.15*grain+.066*fine)
    strata+=.18*gauss((bed-.065)/.096)
    strata+=.13*gauss((level2-.441)/.031)*sc(-.4,.7,swirl)
    # Brighter broken lips that catch sunlight along a chisel edge.
    glint=sat(ridge-.09)*(.5+.5*chip)*sc(-.52,.65,sun)*sc(.28,.9,z)
    reflect=(.33+.21*swirl+.13*grain)*sc(.27,-.17,sun)*sc(1.32,.45,level)
    reflect+=.4*sc(.79,.21,level+.12*swirl)*sc(-.22,.64,Nx+.64*Ny)
    reflect*=.49*sc(.8,.1,cavity)
    # Mineral blooms and small angular inclusions.
    flecks=sc(.49,.68,fine+.29*grit)*sc(-.08,.34,swirl)*.5
    moss=(.85*gauss(norm((p-[-.48,-.264,1.93])/[.27,.245,.14]))+
          .77*gauss(norm((p-[-.37,.274,1.952])/[.236,.114,.094]))+
          .60*gauss(norm((p-[-.918,-.632,1.153])/[.203,.169,.10]))+
          .64*gauss(norm((p-[-1.38,.35,1.005])/[.18,.153,.11])))
    patch=moss+.16*fine+.17*grain+.07*grit
    col=[]
    for id,palette in enumerate(palettes):
        c=gradient([(a,*color) for a,color in zip((-.21,.013,.225,.425,.635,.856,1.104),palette)],value)
        c=mix(c,sky[id],sat(reflect))
        c=mix(c,chalk[id],sat(strata)*(.62 if id<3 else .37))
        c=mix(c,[255,246,213],glint*(.62 if id<3 else .42)+flecks*.35)
        # Tiny clumps of saxicolous growth on the limestone. A grassy upper table on the green isle.
        if id in (0,3):
            q=patch.copy()
            if id==3:
                q+=.52*sc(.34,.73,Nz)+.21*sc(.97,1.72,z)
            alpha=sc(.38,.465,q)*sc(.21,.41,moss+(.8 if id==3 else 0))
            tufts=gradient([(0,76,75,39),(.37,95,125,34),(.65,143,179,45),(1,206,222,69),(1.24,239,242,116)],
               value*.75+.19*swirl+.12*grit+.12*fine+.14*grain+(.074 if id==0 else -.058)-.20*sc(.72,.41,q))
            c*=1-.16*gauss((q-.376)/.093)[:,None]*sc(.21,.41,moss+(.8 if id==3 else 0))[:,None]
            c=mix(c,tufts,alpha)
        col.append(c)
    return inclusions(chips(surf_marks(np.array(col,dtype="f"),xy),xy),p)

def stroke(q,path):
    """Signed position and brush pressure along a tapered polyline in chart space."""
    a=np.array(path[0][:2]);r=path[0][2]
    closest=np.full(len(q),1000.)
    best=np.zeros(len(q))
    for px,py,rad in path[1:]:
        b=np.array([px,py])
        d=b-a
        t=sat((q-a)@d/dot(d,d))
        v=q-a-t[:,None]*d
        l=norm(v)
        m=l<abs(closest)
        closest[m]=np.where((v[m,0]*d[1]-v[m,1]*d[0])>0,l[m],-l[m])
        best[m]=r+(rad-r)*t[m]
        a=b;r=rad
    return closest,best
def surf_marks(col,xy):
    # Faults are drawn from the terminal chip into the spine of the chisel cut.
    # Units are 1/340 of the unpadded tile, with variable pigment width.
    q=xy*340
    faults=[
    [(160,167,0),(156,153,.52),(158,144,1.55),(155,133,1.24),(143,112,.62),(137,97,1.5),(131,94,.95),(119,83,.51),(112,71,1.12),(105,58,.54),(99,43,0)],
    [(137,97,.65),(144,95,.45),(151,89,0)],
    [(201,160,0),(204,145,1.7),(210,132,2.19),(207,124,1.08),(213,111,1.57),(210,96,.81),(199,84,.63),(188,58,0)],
    [(210,96,.53),(215,89,.41),(217,79,0)],
    [(133,151,0),(126,141,.92),(119,122,.33),(108,116,0)],
    [(104,89,0),(98,90,.82),(86,106,.87),(77,111,0)],
    [(156,182,0),(181,182,.48),(199,176,0)],
    [(178,187,0),(187,198,.46),(196,204,1.12),(200,214,1.88),(211,223,.93),(222,239,1.57),(230,251,.42),(234,265,0)],
    [(181,224,0),(166,236,.64),(155,261,1.0),(146,268,.74),(133,293,0)],
    [(155,261,.83),(164,262,.48),(175,271,0)],
    [(129,171,0),(119,178,.69),(115,193,.41),(100,204,.84),(94,231,0)],
    [(124,196,0),(122,202,.92),(128,217,0)],
    [(252,110,0),(265,97,.55),(280,77,1.63),(286,62,1.09),(287,41,0)],
    [(269,156,0),(286,144,.64),(293,138,1.08),(300,120,0)],
    [(238,286,0),(231,297,1.04),(229,319,0)],
    [(30,195,0),(39,214,1.28),(28,215,1.04),(17,220,0)],
    [(45,148,0),(42,142,.83),(35,131,.74),(19,119,0)],
    [(251,246,0),(246,225,.95),(239,213,0)],
    [(186,22,0),(180,37,.71),(165,63,0)],
    [(63,18,0),(71,43,.85),(79,51,.58),(81,68,0)]]
    for j,path in enumerate(faults):
        box=np.array(path)[:,:2]
        ids=np.where(((q>box.min(0)-8)&(q<box.max(0)+8)).all(1))[0]
        d,r=stroke(q[ids],path)
        weight=sc(0,.42,r)
        core=sc(r+.4,r-.32,abs(d))
        under=sc(-r-3.8,-r-.2,d)*sc(1.,-.05,d)*weight
        light=sc(r+2.1,r+.26,abs(d))*sc(-.1,r, d)
        c=col[:,ids]
        c=mix(c,[255,231,178],weight*light*.51)
        c=mix(c,c*[.86,.73,.79],under)
        opacity=np.array([1.,.92,.95,.78,.88,.79])[:,None]
        if j in [1,3,6,8,10,12,16,18]:opacity[3:]=.095
        col[:,ids]=mix(col[:,ids],mix(c,c*np.array([.52,.35,.45])+[14,3,9],core*weight*.84),opacity)
    # Broken sunlit arrises.
    edges=[
    [(127,143,0),(133,138,1.2),(142,136,.75),(153,134,0)],
    [(156,136,0),(164,132,1.2),(174,128,.78),(192,134,0)],
    [(197,136,0),(200,140,1.05),(202,143,0)],
    [(90,107,0),(99,92,1.16),(105,90,.64),(118,88,0)],
    [(137,214,0),(149,215,.93),(162,214,0)],
    [(184,212,0),(194,206,1.08),(199,215,0)],
    [(214,189,0),(219,177,.95),(213,152,0)],
    [(230,58,0),(247,59,1.12),(260,65,.85),(267,69,0)],
    [(286,78,0),(291,83,.76),(298,103,.82),(295,132,0)],
    [(288,141,0),(290,165,1.01),(279,181,0)],
    [(37,131,0),(49,111,1.15),(58,115,0)],
    [(37,161,0),(31,180,.87),(36,199,0)],
    [(202,308,0),(217,305,.94),(230,308,0)],
    [(33,235,0),(39,250,.91),(52,267,0)]]
    for path in edges:
        box=np.array(path)[:,:2]
        ids=np.where(((q>box.min(0)-5)&(q<box.max(0)+5)).all(1))[0]
        d,r=stroke(q[ids],path)
        v=sc(r+.48,r-.62,abs(d))*sc(0,.67,r)
        col[:,ids]=mix(col[:,ids],[255,250,217],v[None,:]*np.array([.94,.79,.68,.62,.72,.42])[:,None])
    return col

def starfish(c,x,y,angle):
    # Soft curved, tapering arms, raised centre and pearl-like tube feet.
    def sdf(x,y):
        a=np.arctan2(y,x)-angle
        r=np.hypot(x,y)
        a+=.145*r*r+.07*np.sin(3*a+.41)*r
        r*=1+.059*np.cos(2*a-.3)
        u=a-np.floor(a/(.4*pi)+.5)*.4*pi
        along=r*np.cos(u)
        dist=abs(r*np.sin(u))
        t=np.clip(along,0,.925)
        edge=np.hypot(along-t,dist)-(.245-.175*t+.063*sc(.59,.28,t))
        return edge,along,dist,r,u
    d,t,w,r,a=sdf(x,y)
    shadow=sdf(x-.028,y+.088)[0]
    c=mix(c,c*[.46,.31,.41],.83*sc(.154,-.01,shadow))
    val=.36+.33*sc(.006,-.099,d)+.19*gauss(w/.052)+.105*y-.081*x+.16*sc(.46,.06,r)
    val-=.125*sc(.39,.81,r)
    col=gradient([(0,125,33,40),(.43,201,45,26),(.67,248,81,24),(.9,255,139,35),(1.13,255,211,72)],val)
    dots=gauss(w/.045)*sc(.67,.97,np.cos((t-.26)*33))*sc(.92,.74,r)
    dots+=gauss((r-.172)/.033)*gauss((abs(a)-.43)/.12)
    dots+=gauss(r/.073)
    col=mix(col,[255,236,134],sat(dots)*.91)
    return mix(c,col,sc(.026,-.024,d))

def limpet(c,x,y,tint=0.):
    r=np.hypot(x,y);a=np.arctan2(y-.21,x+.08)
    ribs=np.cos(11*a+.38*np.sin(a*4))
    d=r-.902-.052*ribs+.038*np.cos(3*a)
    c=mix(c,c*[.43,.36,.48],.81*sc(1.28,.84,np.hypot(x-.08,y+.19)))
    f=.48+.235*y-.153*x+.15*ribs-.28*sc(-.21,.04,d)+.106*(1-r)-.28*gauss((r-.67)/.083)
    f+=.19*gauss((r-.79)/.071)+.14*gauss((r-.36)/.069)
    f+=.23*gauss((r-.22)/.12)-.32*gauss(np.hypot(x+.08,y-.21)/.16)
    col=gradient([(-.21,99,53,61),(.21,178,117,88),(.49,222,173,119),(.71,255,219,151),(.91,255,250,218)],f+tint)
    return mix(c,col,sc(.046,-.046,d))
def inclusions(col,p):
    # Clusters leave quiet stone between them. Projected across the sculpt so triangles
    # spanning a deposit do not split the shell pattern.
    x,y,z=p.T
    for a,b,r in [(-.37,.647,.113),(-.545,.724,.068),(-.56,.589,.099),(-.153,.58,.071),((-.038,.531,.045)),(1.135,.556,.056),(.569,.586,.037)]:
        ids=np.where((y<-.78)&(abs(x-a)<1.5*r)&(abs(z-b)<1.5*r))[0]
        for i in [0,2]:
            col[i,ids]=limpet(col[i,ids],(x[ids]-a)/r,(z[ids]-b)/(r*.84),-.03*i)
    for axis,back,mask,group in [
      (x,True,y>.51,[(-.638,.661,.126),(-.772,.539,.059),(-.497,.582,.061),(.167,.551,.072),(.302,.519,.046)]),
      (y,False,x>1.2,[(-.348,.642,.121),(-.154,.737,.067),(-.189,.556,.054),(.004,.666,.091)]),
      (y,True,x<-1.27,[(.25,.498,.072),(.473,.577,.089),(.432,.463,.051)])]:
        for a,b,r in group:
            ids=np.where(mask&(abs(axis-a)<1.6*r)&(abs(z-b)<1.6*r))[0]
            for i in [0,2]:
                col[i,ids]=limpet(col[i,ids],(axis[ids]-a)*(-1 if back else 1)/r,(z[ids]-b)/(r*.91),-.014*i)
    ids=np.where((y<-.87)&(abs(x-.829)<.34)&(abs(z-.701)<.34))[0]
    col[0,ids]=starfish(col[0,ids],(x[ids]-.82)/.238,(z[ids]-.705)/.238,.26)
    ids=np.where((y>.57)&(abs(x+1.024)<.28)&(abs(z-.685)<.28))[0]
    col[2,ids]=starfish(col[2,ids],-(x[ids]+1.024)/.192,(z[ids]-.693)/.192,.05)
    return col

def surf(p):
    # Sweeping dry sand over a bleached bank, a band of scalloped wet sand and
    # shallow-water reflected colour. Keep the centre of the court quiet.
    x,y,z=p.astype('f').T
    r=np.hypot(x*.51,y)
    a=np.arctan2(y,x*.51)
    base=noise(x*.148,y*.193,z*.3)
    sand=noise(x*.61,y*.82,z*.4)
    grit=noise(4*x,5*y,z)
    tooth=noise(x*11,y*10,z*.3)
    stroke=noise(.48*x+.73*y,1.46*y-.356*x+base,z)
    shade=noise(.124*x,.24*y+.63*base,z*2)
    r2=-z*12.5+.35*base+.157*stroke+.226*sand+.072*grit
    wet=sc(7.9,12.84,r2)
    reef=sc(11.24,14.91,r2+1.5*shade+.36*base)
    windlayer=.61*shade+.57*base+.116*stroke
    mist=sat(.78*sc(.38,1.25,windlayer)+.36*gauss((r2-4.6)/1.9))
    c=mix(np.array([[255.,247.,226.]]),[251,220,172],sat(.31+windlayer*.51+mist*.54))
    c=mix(c,[243,195,145],sat(.33*gauss((r2-7.1)/3)+.225*windlayer)*sc(1.,6.5,r2))
    c=mix(c,[182,175,155],.60*wet)
    c=mix(c,[121,191,187],.79*reef)
    # Streamers left by the falling tide, with dry seams, broken foam and a fine dark lip.
    t=r2+.52*np.sin(3*a-.69*r)+.31*np.sin(9*a+.41*r)
    for level,width,power in [(3.43,.32,.31),(5.19,.91,.59),(7.61,.39,.59),(9.76,.56,.84),(12.22,.28,.88)]:
        d=t-level
        alpha=sc(.59,-.3,base+.577*stroke+np.sin(a*7+level)*.46)
        c-=np.array([6.,21.,29.])*gauss((d-width*.37)/.31)[:,None]*alpha[:,None]
        c=mix(c,[255,252,227],gauss((d+width*.3)/width)*alpha*power)
        c=mix(c,[255,249,217],gauss((d+width*1.86)/.124)*alpha*.42)
    phase=4.6*(y-.105*x+.967*np.sin(x*.402+y*.313+base*.89)+.525*base)
    strength=sc(.11,.95,shade+.59*sand)*sc(1.,8.3,r)
    c+=np.array([8.,14.,21.])*((np.sin(phase)+.34*np.sin(2*phase+.56))*strength)[:,None]
    c+=np.array([4.,5.,7.])*(.92*grit+.91*tooth+.665*stroke+.86*sand)[:,None]
    # Little wind-sorted drifts of flecks; these are painted into the bank.
    rng=np.random.default_rng(5106)
    for i in range(108):
        B=rng.uniform(0,2*pi)
        R=rng.uniform(3,19)
        u,v=1.96*R*np.cos(B),R*np.sin(B)
        ids=np.where((abs(x-u)<2.2)&(abs(y-v)<1.8))[0]
        for k in range(rng.integers(4,14)):
            dx,dy=rng.normal(0,[.776,.415])
            dx+=dy*.93
            size=rng.uniform(.038,.176)*(1 if R>7 else .63)
            d=(x[ids]-u-dx)/size;f=(y[ids]-v-dy)/size
            spot=np.hypot(d-.34*f,f*1.39)
            a0=.69 if R>7 else .32
            c[ids]=mix(c[ids],[183,119,83],sc(1.37,.31,spot)*a0)
            c[ids]=mix(c[ids],[255,255,241],sc(1.19,.49,np.hypot(d-.46,f-.65))*a0)
    # Sparse shell trails below the outer edge of the playing field.
    for px,py,k in [(-17,6.5,1),(22,1.7,0),(-6,-12.3,0),(15,-9.9,1),(-27,-3,0),(2,12.1,0)]:
        ids=np.where((abs(x-px)<3)&(abs(y-py)<2.3))[0]
        if k:c[ids]=starfish(c[ids],(x[ids]-px)/.784,(y[ids]-py)/.784,.2)
        for dx,dy,r0 in [(1.26,.39,.34),(1.84,.145,.212),(-1.29,-.41,.188)]:
            c[ids]=limpet(c[ids],(x[ids]-px-dx)/r0,(y[ids]-py-dy)/r0,.08)
    return c

def chips(col,q):
    # Snapped flake beds and salt pockets next to the larger fractures.
    q=q*340
    rng=np.random.default_rng(916)
    for x,y,r,n in [(162,108,2.25,4),(126,113,2.4,3),(107,58,1.9,3),(191,57,1.6,4),
                    (263,55,1.43,3),(259,126,2.1,4),(66,72,1.65,3),(212,227,2.9,3),
                    (131,242,2.7,4),(47,168,2.4,3),(191,163,1.6,3),(131,202,1.55,4),
                    (223,284,1.22,3),(183,268,1.72,4),(302,132,1.6,3),(295,182,1.63,4)]:
        ids=np.where(((abs(q-[x,y])<19).all(1)))[0]
        for i in range(n):
            a,b=0,0
            if i:
                a,b=rng.uniform(-8.5,8.5),rng.uniform(-5.5,5.5)
            u,v=(q[ids]-[x+a,y+b]).T/(r*(1 if not i else rng.uniform(.33,.68)))
            frac=rng.uniform(.54,.98)
            v=v/frac-u*.32
            d=np.sqrt(u*u+v*v)
            shade=sc(1.09,.64,d)*sc(-.91,-.24,v)
            light=sc(1.09,.62,np.hypot(u-.14,v+.49))*sc(.1,-.44,v)
            c=col[:,ids]
            c=mix(c,c*[.71,.60,.58],shade)
            c=mix(c,[255,243,189],light*.49)
            col[:,ids]=c
    return col
