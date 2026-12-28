"""Garment shaders. Work in 8-bit sRGB paint values, without a display transform."""
import numpy as np
from source import shells

def mix(a,b,t):
    return a+(b-a)*np.asarray(t)[...,None]

def smooth(lo,hi,x):
    f=np.clip((x-lo)/(hi-lo),0,1)
    return f*f*(3-2*f)

def ramp(x,steps):
    table=np.asarray(steps)
    return np.stack([np.interp(x,table[:,0],v) for v in table.T[1:]],axis=-1)

def surface(a):
    """Rasterize object-space fabric positions, isolated by UV chart. Pixel centers.
    Return a map to the nearest shaded texel as well, for seam bleed."""
    uv=a.arr('TEXCOORD_0')*1024-.5
    xyz=a.arr('POSITION')
    owner=np.zeros(len(xyz),np.int16)
    for k,v in enumerate(shells(a)):
        owner[v]=k
    ids=np.full((1024,1024),-1,np.int16)
    pos=np.zeros((1024,1024,3),np.float32)
    for i,j,k in a.arr('idx').reshape(-1,3):
        t=uv[[i,j,k]]
        x0,y0=np.ceil(t.min(0)).astype(int)
        x1,y1=(np.floor(t.max(0))+1).astype(int)
        if x1<=x0 or y1<=y0: continue
        b,c=t[1]-t[0],t[2]-t[0]
        d=b[0]*c[1]-c[0]*b[1]
        if abs(d)<1e-6: continue
        y,x=np.ogrid[y0:y1,x0:x1]
        y=y-t[0,1];x=x-t[0,0]
        f=(x*c[1]-y*c[0])/d
        h=(y*b[0]-x*b[1])/d
        take=(f>=-1e-6)&(h>=-1e-6)&(h+f<=1.000001)
        ids[y0:y1,x0:x1][take]=owner[i]
        pos[y0:y1,x0:x1][take]=xyz[i]+(xyz[j]-xyz[i])*f[take,None]+(xyz[k]-xyz[i])*h[take,None]
    return ids,pos

def bleed(ids,steps):
    # Nearest boundary coordinates. Keep a gutter on both sides of every cut.
    h,w=ids.shape
    i=np.arange(h*w).reshape(h,w).astype(np.int32)
    m=np.where(ids>=0,i,-1)
    for _ in range(steps):
        edge=np.pad(m,1,mode='edge')
        j,k=np.nonzero((m<0)&((edge[1:-1,:-2]>=0)|(edge[1:-1,2:]>=0)|
                       (edge[:-2,1:-1]>=0)|(edge[2:,1:-1]>=0)))
        if not len(j):break
        near=edge[j[:,None]+[0,1,2,1,0,2,2,0],k[:,None]+[1,2,1,0,0,0,2,2]]
        dist=np.where(near>=0,(j[:,None]-near//w)**2+(k[:,None]-near%w)**2,10**8)
        m[j,k]=near[np.arange(len(j)),dist.argmin(1)]
    return m

def gold(v):
    return ramp(v,[(0,80,29,30),(90,134,61,21),(132,190,100,18),
                   (172,233,151,17),(199,255,193,22),(221,255,215,46),
                   (238,255,230,90),(255,255,246,156)])
def cobalt(v):
    return ramp(v,[(0,8,10,38),(64,14,20,64),(100,18,33,106),
                   (137,26,52,158),(161,34,69,195),(178,43,84,221),
                   (197,62,105,243),(218,93,142,255),(255,140,192,255)])
def indigo(v):
    return ramp(v,[(0,5,8,24),(52,12,16,46),(91,19,31,78),
                   (125,25,45,107),(157,32,59,135),(182,40,75,156),
                   (215,51,100,189),(248,72,137,226),(280,99,174,248)])

# IDs follow connected index sets in descending vertex count, before any repack.
jersey_charts=[[2,3],[1],[3],[4,5],[1],[7,8]]
trunk_charts=[[10,11,22,23,39,40,42,43],[1,2,3],[1,2,6],[1],[1,11,12],[12,13,27,28]]
band_charts=[[16,17],[4,5],[4,5,0],[2,3],[3,4],[1,2]]

def cuffs(i,sh,u,v,x,y,z,r,g,b):
    if i==0: d=np.where(sh==16,u-118.5,u-8);end=30.5
    if i==1: d=v-590;end=38
    if i==2:
        d=np.where(sh==0,v-224,v-608.5)
        end=np.where(sh==0,31,36.5)
    if i==3: d=np.where(sh==2,u-283.5,v-417);end=np.where(sh==2,31.5,32)
    if i==4: d=v-126.5;end=33.5
    if i==5: d=v-np.where(sh==1,352,684)-.00074*(u-np.where(sh==1,582,681))**2;end=31
    a=smooth(-1.5,.75,d)*smooth(-1.5,.75,end-d)
    base=r*.3+g*.58+b*.12
    # Crisp edge of the rib knit, slight gold bounce on the lower welt.
    elastic=gold(base+4+2.3*np.sin(2.9*d))
    return elastic,a

def jerseys(i,sh,u,v,x,y,z,r,g,b):
    # Small hand-traced exclusion zones for exposed skin. These contours
    # overlap the middle of the piping, whose bright edge gives the final matte.
    h=g/np.maximum(r,1)
    q=b/np.maximum(r,1)
    def line(t,knots):
        return np.interp(t,*np.array(knots).T)
    near_skin=np.zeros(len(u),bool)
    if i==0:
        front=line(v,[(741,61),(756,55),(780,48),(800,49),(828,55),(846,61),(865,72),(873,90)])
        back=line(v,[(585,94),(600,73),(620,63),(640,54),(675,47),(696,54),(718,65)])
        near_skin=((sh==2)&(v<876)&(np.abs(u-736)>front))|((sh==3)&(v>585)&(np.abs(u-742)>back))
    if i==1:
        # Two racerback arcs, the binding, then a short strip of neck.
        d=np.abs((u-8+120.5)%241-120.5)
        edge=line(v,[(556,46),(565,61),(581,72),(604,85),(626,90),(632,88),(642,72),(650,43),(654,1)])
        near_skin=((v>=556)&(v<654)&(d<edge))|(v>664)
    if i==2:
        d=np.abs((u-5)%260-130)
        arm=line(v,[(507,35),(525,53),(535,68),(600,68),(615,56),(625,42),(633,15)])
        neck0=line(d,[(0,644),(31,642),(54,635),(85,613),(115,591),(130,587)])
        neck1=line(d,[(0,646),(40,641),(67,629),(83,613),(105,565),(130,553)])
        near_skin=((v>506)&(v<633)&(d<arm))|(v>np.where((u<135)|(u>395),neck0,neck1))
    if i==3:
        U=np.where(sh==4,u,u-208)
        V=np.abs(np.where(sh==4,v-465,v-240))
        near_skin=(U<line(V,[(0,416),(42,407),(66,393)])) | (V>line(U,[(360,52),(414,58),(456,56),(485,68),(500,81),(506,106),(509,130)]))
    if i==4:
        d=np.abs((u-491)%264-132)
        arm=line(v,[(717,0),(724,33),(738,53),(768,82),(800,76),(810,67),(824,34),(831,0)])
        neck=line(d,[(0,704),(48,706),(72,718),(89,739),(100,754),(109,766),(119,774),(132,777)])
        near_skin=((v>716)&(v<831)&(d<arm))|(v<neck)
    pale=smooth([.46,.525,.53,.55,.44,.5][i],[.64,.66,.66,.685,.615,.65][i],q)
    pale*=smooth([.53,.71,.705,.69,.52,.55][i],[.69,.819,.82,.81,.71,.74][i],h)
    mask=np.where(near_skin,pale,1.)
    trim=smooth(.498,.736,h)*smooth(.36,.57,q)
    low=smooth(.385,.503,h)*smooth(.265,.35,q)
    trim=np.where(y<1.102,low,trim)
    trim=np.where((y>.928)&(y<1.008),0,trim)
    if i==0: trim=np.where(((v>=475)&(v<549))|((v>916)&(v<988)),0,trim)
    if i==1: trim=np.where((v>=450)&(v<525),0,trim)
    if i==2: trim=np.where((v>=375)&(v<446),0,trim)
    if i==3: trim=np.where((y>.88)&(y<1.013),0,trim)
    if i==4: trim=np.where((v>=879)&(v<937),0,trim)
    if i==5: trim=np.where((y>.893)&(y<1.029),0,trim)
    if i==0: trim=np.where(y<.855,trim*smooth(102,158,r),trim)
    if i==1:
        trim=np.where(((v>=423)&(v<450))|((v>=525)&(v<544)),1.,trim)
    if i==2: trim=np.where((v>510)&(v<570)&((u<22)|(u>508)),smooth(.39,.65,h),trim)
    if i==5: trim=np.where(y<.864,low,trim)
    if i==0:
        mask=np.where((y<1.145)&(h<.445),1.,mask)
        mask=np.where(near_skin&(h<.41)&(r>154),smooth(.412,.344,h),mask)
    if i==1:
        mask=np.where((v>=561)&(v<652)&near_skin&(q<.623),0,mask)
    if i==4:
        mask=np.where((v<neck+1)&(np.abs(u-755)<84)&(h>.468)&(q<.434),0,mask)
    # Unmix sunlit scarlet, red penumbra and pale braid. Preserve the gradients
    # of the knit in both values, especially under the arms and at the waistband.
    blue=cobalt(.55*r+.42*g+.06*b+[0,-3,1,-4,-4,0][i])
    strap=gold(.38*r+.56*g+.06*b+3+np.where(y<1.102,0,5))
    col=mix(blue,strap,trim)
    if i==0:
        col=mix(col,indigo(r),smooth(.865,.848,y)*smooth(.37,.24,h))
    # Finish the binding into the side seam. The dark edge in the arm
    # shadow is not the same value as the piping at the shoulder.
    if i in (0,1):
        if i==0:
            # Turn the tape into the seam in a soft quarter arc. The crown
            # above the chest is a different UV chart from the back.
            face=sh==2
            dt=np.where(face,v-837,623-v)
            ulocal=np.where(face,np.abs(u-736.5),np.abs(u-742))
            sx=ulocal-np.where(face,59.,61.)
            # Closest point on a stitched path in the chart.
            controls=[(-3,-4),(0,4),(3,10),(7,15),(12,19),(18,21),(27,22),(42,23)]
            ifront=np.full(len(x),1e5)
            for (a0,b0),(a1,b1) in zip(controls,controls[1:]):
                da,db=a1-a0,b1-b0
                t=np.clip(((sx-a0)*da+(dt-b0)*db)/(da*da+db*db),0,1)
                ifront=np.minimum(ifront,np.hypot(sx-a0-t*da,dt-b0-t*db))
            skin_edge=(sx>line(dt,[(0,-1.5),(4,0),(10,3),(15,7),(19,12),(21,18),(22,27),(23,42),(24,70)]))
            fade=smooth(0,11,dt)*smooth(-16,-3,sx)*smooth(40,26,dt)*(dt<60)
            ribbon=smooth(3.4,1.5,ifront)
            shade=smooth(23,4,dt)
            skin=np.stack([149+41*shade,74+36*shade,54+15*shade],1)
            original=np.stack([r,g,b],axis=1)
            skin=mix(skin,original,smooth(.414,.49,h)*smooth(.54,.36,q))
            field=cobalt(145+35*shade)
            field=mix(field,blue,smooth(4,14,ifront)*smooth(.56,.35,h))
            base=mix(field,skin,skin_edge*1.)
            fabric=mix(base,gold(162+70*shade),ribbon)
            # Remove the previous upturned end of the trim entirely.
            tail=(dt>22)&(dt<41)&(sx>-6)&(sx<42)&(h>.365)
            fade=np.maximum(fade,tail*smooth(.365,.465,h))
            fabric=mix(fabric,cobalt(148+10*smooth(21,3,sx)),tail*smooth(25,32,dt)*smooth(.365,.485,h))
        else:
            left=np.abs((u-8+120.5)%241-120.5)
            dt=v-557
            edge=line(left,[(0,0),(40,0),(48,1),(52,3),(56,6),(61,11),(66,18),(71,26)])
            fade=smooth(-5,-1,dt)*smooth(18,8,dt)*smooth(68,59,left)
            ribbon=smooth(2.65,1.0,abs(dt-edge)/(1+.22*smooth(43,63,left)))
            shade=smooth(33,64,left)
            skin=mix(np.stack([144+81*shade,69+56*shade,56+23*shade],1),
                       np.stack([r,g,b],1),smooth(.38,.49,h)*smooth(.65,.55,q))
            base=mix(mix(cobalt(96+59*shade),blue,smooth(-1,-6,dt-edge)),skin,(dt>edge)*1.)
            fabric=mix(base,gold(153+76*shade),ribbon)
        col=mix(mix(np.stack([r,g,b],1),col,mask),fabric,fade)
        mask=np.ones_like(mask)
    # Screen printed club crest. Rebuild the underlying cloth locally from
    # its unprinted border, then project the same artwork onto all six backs.
    center=[1.206,1.201,1.173,1.207,1.173,1.208][i]
    tx=-x*1000; ty=(y-center)*1000
    zone=(z<-.044)&(abs(tx)<77)&(abs(ty)<58)
    X,Y=tx[zone],ty[zone]
    rgb=col[zone]
    width=[32,32,48,54,32,63][i]
    high=[33,31,40,46,28,41][i]
    area=np.maximum(abs(X)-width,abs(Y)-high)
    clean=(area>1)&(rgb[:,0]<75)&(rgb[:,2]>135)
    co=np.stack([np.ones(len(X)),X/80,Y/80,(X/80)**2,X*Y/6400,(Y/80)**2],axis=1)
    fit=co@np.linalg.lstsq(co[clean],rgb[clean],rcond=None)[0]
    rgb=mix(rgb,fit.clip(0,255),smooth(5,0,area))
    # A warm half sun behind two tapered crests and seven diamond-shaped rays.
    radius=np.hypot(X,Y)
    ax=np.abs(X)
    phase=np.sin(X*.071)
    swell=Y+phase*4.05
    sun=np.minimum(30-radius,swell-3)
    top=5.2*(1-(ax/54)**4)-abs(swell+5.4)
    low=4.15*(1-(ax/42)**4)-abs(swell+21.4)
    phi=np.arctan2(X,Y)
    ray=np.round(phi/.414)
    length=np.where(ray%2==0,20,14)
    spike=np.minimum(1-abs(radius-(36+length*.5))/(length*.5)-np.abs(phi-.414*ray)*8.7,3.5-abs(ray))*5.1
    line_weight=np.maximum.reduce((sun,top,low,spike))
    bright=gold(218+Y*.315-X*.06)
    ink=smooth(-1.32,1.32,line_weight)
    col[zone]=mix(rgb,bright,ink)
    mask[zone&(abs(ty)<54)&(abs(tx)<60)]=1.
    return col,mask

def trunks(i,sh,u,v,x,y,z,r,g,b):
    # Carry the folds and each athlete's individual water / flower print into
    # the blue fabric. The two-tone twill stitch follows the original seam.
    base=indigo(.97*r+.1*g+[0,2,9,3,4,4][i])
    tape=smooth(.52,.77,g/np.maximum(r,1))
    base=mix(base,ramp(g,[(0,12,21,48),(185,57,100,191),(255,106,167,241)]),tape)
    under=np.isin(sh,[[10,11],[2,3],[1,2],[1],[11,12],[12,13]][i])
    if i==1: under&=v<777
    if i==2: under&=v<765
    if i==4: under&=v>498
    # Wrap the sawtooth braid continuously around the outer ring, including
    # any split in its UVs. Angles are mirrored about the crotch, in metres.
    theta=np.arctan2(np.abs(x)-.115,z-[0,-.002,-.004,-.003,0,-.004][i])
    floor=[.464,.505,.516,.482,.478,.5][i]
    height=y-floor-[.004,.002,.003,.004,.001,.008][i]*np.sin(theta)
    phase=np.abs((theta*15/(np.pi*2)+.5)%1-.5)
    # Brighter along the top edge and less reflective on the inner thigh.
    light=211+11*np.cos(theta)-13*np.sin(theta)+13*(z/.11)+6*np.cos(2*theta)
    h=(height-.010)/.029
    tri=smooth(-.055,.055,h)*smooth(-.081,.081,1-h-2.17*phase)
    lining=smooth(.043,.037,height)*under
    base=mix(base,indigo(83+23*np.cos(theta)-10*np.sin(theta)+16*np.cos(2*theta)),lining*.91)
    base=mix(base,indigo(156+21*np.cos(theta)),under*.7*smooth(.003,.0004,np.abs(height-.008)))
    base=mix(base,gold(light-15+17*h),under*tri)
    return base

def paint(i,a,im):
    ids,p=surface(a)
    ya,xa=np.where(np.isin(ids,jersey_charts[i]+trunk_charts[i]+band_charts[i]))
    sh=ids[ya,xa];x,y,z=p[ya,xa].T
    u=xa+.5;v=ya+.5
    jersey=np.isin(sh,jersey_charts[i])
    shorts=np.isin(sh,trunk_charts[i])
    band=np.isin(sh,band_charts[i])
    if i==1:
        jersey&=v>=423
        shorts&=(v<423)|(v>682)&(v<783)
    if i==2:
        shorts&=v<775
    if i==4:
        jersey&=v<956
        shorts&=(v>=956)|(sh!=1)
    out=im.copy()
    for m,fn in ((jersey,jerseys),(shorts,trunks),(band,cuffs)):
        old=im[ya[m],xa[m]]
        res=fn(i,sh[m],u[m],v[m],x[m],y[m],z[m],*old.T)
        out[ya[m],xa[m]]=res if fn is trunks else mix(old,*res)
    edge=bleed(ids,8)
    take=(ids<0)&(edge>=0)&np.isin(ids.ravel()[edge],jersey_charts[i]+trunk_charts[i]+band_charts[i])
    out[take]=out.reshape(-1,3)[edge[take]]
    return out.clip(0,255),ids
