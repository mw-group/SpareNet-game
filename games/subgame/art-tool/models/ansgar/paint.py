"""Bake in sRGB from multi-view paint studies plus analytic fabric, wear and illumination."""
import bpy,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import pi
from numpy import sin,cos,sqrt,exp,abs,maximum,minimum,clip
from loft import charts,rects
def load(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    print(path,w,h)
    a=np.empty((h,w,4),'f')
    im.pixels.foreach_get(a.ravel())
    bpy.data.images.remove(im)
    return 255*a[::-1,:,:3]
def sample(a,x,y):
    x=clip(x-.5,0,a.shape[1]-1.001);y=clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype('i');j=y.astype('i')
    u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def lerp(a,b,t):
    t=clip(t,0,1)[...,None]
    return a*(1-t)+b*t
def S(x,a,b):
    k=clip((x-a)/(b-a),0,1)
    return k*k*(3-2*k)
def G(x,r):
    return exp(-(x/r)**2)
def shade(a,s):return a*s[:,None]
def col(x):return np.array(x,dtype='f')
def normalize(a):
    return a / np.maximum(.0001,np.linalg.norm(a,axis=-1,keepdims=True))
def lighting(o,n):
    m=o.data
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices for p in m.polygons],all_triangles=True)
    dirs=[]
    for k in range(n):
        a=2*pi*.61803399*k;z=(k+.5)*2/n-1;r=sqrt(1-z*z)
        dirs.append(Vector((cos(a)*r,sin(a)*r,z)))
    val=[]
    for v in m.vertices:
        occ=0;total=.001
        p=v.co+v.normal*.003
        for vec in dirs:
            dp=vec.dot(v.normal)
            if dp<.01:continue
            total+=dp
            h,_,_,d=tree.ray_cast(p,vec,.24)
            if h:occ+=dp*(1-d/.24)**1.6
        val.append([*(v.co*1000),*v.normal,occ/total])
    return np.array(val,'f')
def bake(o,coords,q=1):
    global F,P
    F=load('face.png');P=load('portrait.png')
    m=o.data
    v=lighting(o,96 if q==2 else 40)
    ids=np.array([l.vertex_index for l in m.loops]).reshape(-1,3)
    uv=(np.array([l.uv[:] for l in m.uv_layers.active.data])*[1024,-1024]+[0,1024]).reshape(-1,3,2)*q
    labels=np.array([l.value for l in m.attributes['cloth'].data])
    p=np.zeros((1024*q,1024*q,3),'f')
    mask=np.zeros(p.shape[:2],bool)
    attrib=np.concatenate([v[ids],coords],axis=2)
    for name,index in charts.items():
        tri=np.where(labels==index)[0]
        for start in range(0,len(tri),100):
            idx=tri[start:start+100];t=uv[idx]
            bounds=np.floor(t.min(1)).astype(int)
            wh=np.ceil(t.max(1)).astype(int)-bounds
            size=wh[:,0]*wh[:,1]
            ind=np.repeat(np.arange(len(idx)),size)
            loc=np.arange(len(ind))-np.repeat(size.cumsum()-size,size)
            x=loc%wh[ind,0]+bounds[ind,0];y=loc//wh[ind,0]+bounds[ind,1]
            d1=t[:,1]-t[:,0];d2=t[:,2]-t[:,0]
            dx=x+.5-t[ind,0,0];dy=y+.5-t[ind,0,1]
            det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[ind]+1e-18
            u=(dx*d2[ind,1]-dy*d2[ind,0])/det
            w=(dy*d1[ind,0]-dx*d1[ind,1])/det
            ok=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1.000001)
            ix=idx[ind[ok]];u=u[ok,None];w=w[ok,None]
            at=attrib[ix,0]*(1-u-w)+u*attrib[ix,1]+w*attrib[ix,2]
            pixels=brush(name,at.astype('f'))
            p[y[ok],x[ok]]=pixels
            mask[y[ok],x[ok]]=True
    if q>1:
        p=p.reshape(1024,q,1024,q,3).sum((1,3))
        count=mask.reshape(1024,q,1024,q).sum((1,3))
        p/=maximum(1,count)[:,:,None]
        mask=count>0
    print("usage",round(100*mask.mean(),2))
    from bake import expand
    expand(p,mask.copy(),2)
    weld(p,ids,uv/q)
    expand(p,mask,10)
    p[~mask]=[109,77,52]
    return clip(p,0,255)
def brush(name,at):
    x,y,z=at[:,:3].T
    nx,ny,nz=normalize(at[:,3:6]).T
    ao,u,v=at[:,6:9].T
    extra=at[:,9:].T
    key=clip(-.49*nx-.54*ny+.68*nz,-1,1)
    rim=S(nz,.25,.92)
    noise=np.random.default_rng(3717).normal(0,1,len(x)).astype('f')
    if name in ('face','locks'):
        h,py,d,r,s,i,row=extra[:7]
        t=i-7
        sg=np.sign(x)
        mid=np.interp(py,[15,110,203,235,309,390,445],[411,412,417,421,422,419,419])
        fx=mid+sg*h
        fy=py.copy()
        # hooded eyelids and a lightly lifted cheek
        fy+=.138*(fy-241)*G(fy-241,43)*G(h-78,67)
        fx+=np.where(x<0,1.5,-2.1)*G(fy-242,25)*G(h-80,33)
        wide=sample(P,fx,maximum(fy,18))
        # Two pinpoints of skylight catch steel-blue irises under heavy lids
        le=x<0
        cx=np.where(le,344.,499.);cy=np.where(le,242.,238.)
        dx=fx-cx;dy=fy-cy
        eye=G(dx,51)*G(dy,29)
        rad=sqrt(dx*dx+dy*dy)
        iris=S(rad,21.3,18)*S(fy,np.where(le,228,220),np.where(le,235,227))*S(fy,np.where(le,262,258),np.where(le,259,254))
        blue=lerp(col([42,58,68]),col([131,172,183]),.38+.45*dy/17+.17*cos(rad*.41)+.05*sin(dx*.92+dy*.61))
        blue=shade(blue,1-.36*S(rad,16,21))
        blue=lerp(blue,col([24,27,31]),S(rad,11,9))
        blue=lerp(blue,col([255,254,239]),S(sqrt((dx+5)**2+(dy+5)**2),5.,3.3))
        blue=lerp(blue,col([218,236,235]),S(sqrt((dx-7)**2+(dy-9)**2),2.2,.8))
        wide=lerp(wide,blue,iris*.93)
        # Ease the dark corner of the upper lid into crow's feet
        outer=S(h,116,136)*G(py-244,19)*S(h,164,140)
        wide=lerp(wide,col([165,94,60]),outer*S(wide[:,1],73,20)*.87)
        # Roll the outer part of the eye and temple into profile, over the
        # continuous surface. The trailing eyebrow comes to a point over skin.
        side=profile(t,r-15,row,d,sg)
        angle=S(t,-2.29,-.27)
        # Sweep the brow around the temple using its side study. Its last few
        # hairs recede over unbroken skin rather than out of the projection.
        lb=sample(P,clip(1117+t*41,956,1130),clip(r-15-np.where(le,6,-20)+6*sin(t+.1),58,231))
        brow=S(row,3.2,4.53)*S(row,7.06,6.12)*S(t,-3.16,-1.45)*S(t,.03,-.31)
        angle=angle*(1-S(row,9.45,10.75))+S(row,9.45,10.75)*S(t,-1.54,-.075)
        a=lerp(wide,side,angle)
        a=lerp(a,lb,brow)
        # Use a continuous 3D wash for the bald cap. Spots are fixed on
        # the skull and do not stretch into stripes at the texture boundaries.
        mask=S(z,1584,1642)*S(t,1.34,-.35)
        mask=maximum(mask,S(row,4.24,2.72)*S(t,-3,-1.1)*S(t,2.92,.42))
        mask=maximum(mask,S(row,3.35,1.95)*S(t,6.32,1.72))
        mask=maximum(mask,S(abs(x),140,127)*S(z,1604,1650))
        a=lerp(a,dome(x,y,z),mask)
        # Continuous profile through the lower part of the sideburn
        a=lerp(a,jawhair(x,y,z),S(y,-278,-228)*S(y,-76,-143)*S(z,np.where(le,1378,1404),np.where(le,1338,1377)))
        a=lerp(a,around_ear(x,y,z),S(y,-186,-149)*S(y,8,-21)*S(z,1560,1504)*S(z,1309,1358))
        # shade through the thin nose cartilage, over the zygoma and along the smile
        nose=G(h,54)*G(py-342,50)
        flush=G(h-116,36)*G(py-296,27)
        warmth=.94*nose+.30*flush+.25*G(h,103)*G(py-416,22)
        # warm nostril under the ala and the plane turning under the nose
        wing=S(h,24,38)*S(h,61,43)*S(py,291,336)*S(py,381,346)*S(t,-3,-4.4)
        face_y=py+9+12*S(h,47,23)
        face_x=845+2.21*h
        side_nose=sample(P,face_x,face_y)
        a=lerp(a,side_nose,wing*.35)
        a=tone(a,warmth,eye)
        # outward-facing edge of the moustache
        whisker=S(h,75,107)*S(py,295,346)*S(t,-.23,-1.79)
        curved=G(py-np.where(le,389+.0018*(h-121)**2,357-.51*(h-104)),19)
        a=shade(a,1+.058*whisker*curved)
        # deep warm brushstroke and light on the lower lip
        lip=418.2-4.45e-4*(fx-397)**2-.000009*maximum(fx-393,0)**3
        smile=S(fx,326,378)*S(fx,538,502)*S(t,-2,-3)
        a=shade(a,1-.21*smile*G(fy-lip,3.5)+.087*smile*G(fy-lip-10,4.))
        a=shade(a,1-.09*G(py-391,14)*G(h,35)*S(t,-2,-3))
        # lift the fine marks on the outside of the eye
        foot=S(t,-2.4,-1.83)*S(t,-.04,-.7)
        c=y+243
        crease=G(z-1488-.27*c,2.5)+G(z-1484+.032*c,2.2)+G(z-1477+.26*c,2.1)
        a=shade(a,1-.154*crease*foot*G(c-18,26))
        return shade(a,.962+.073*key+.045*rim-.165*ao)
    if name.startswith('ear'):
        # axis of the ear on the side study
        ex,ey=extra[:2]
        t=(ex-1005-(356-ey)*.19)/76
        k=(356-ey)/86
        px=1235+76*t+16*k
        py=304-90*k-8*t
        a=sample(P,px,py)
        pinna=around_ear(x,y,z)
        a=lerp(pinna,a,S(v,.16,.4))
        return shade(tone(a,.49*S(v,.03,.32),0),.968+.116*key-.265*ao)
    if name=='whiskers':
        px,py=extra[:2]
        phase=u/.725
        # The paint crosses the jaw from the same locations as the edge of
        # the smile. Follow each heavy lock on its own contour down to the knot.
        a=sample(P,px,py)
        s=phase*2-1
        # Roll around the side locks, reducing contrast under the chin
        roll=maximum(S(abs(s),.76,1.02),S(y,-278,-228)*S(v,173,38))
        a=lerp(a,jawhair(x,y,z),roll)
        # deepest occlusion just underneath the upturned moustache
        a=shade(a,1-.13*G(x-107,30)*G(z-1351,25)-.09*G(x+83,38)*G(z-1315,13))
        # Crisp dark troughs, a fine ridge of warm bounce on the sheltered sides
        track=np.interp(py,[410,480,527,570,609,640,680,714,745,767],[351,326,314,314,323,351,405,423,406,406])
        track2=np.interp(py,[387,430,476,501,531,566,592,622,654,692,727,760],[548,503,480,479,492,519,538,548,550,519,470,449])
        off=minimum(abs(px-track),abs(px-track2))
        a=shade(a,1-(.16*G(off,9)+.078*G(off,23)-.032*G(off-32,17))*(1-roll)*S(v,6,69)*S(v,298,234))
        # Groups of long brushstrokes turn with the changing width of
        # the locks. Follow the two curved partings into the gathering.
        # Trace the 3 large S-curves of the painting. Use a different guide
        # for each pocket, varying the width and tint of the fine marks.
        flow=px-43*sin((py-567)*.023)-16*cos((py-585)*.039)
        left=px-38*cos((py-417)*.018)
        right=px+39*cos((py-465)*.017)
        flow=np.where(px<track,left,np.where(px>track2,right,flow))
        strand=.41*flow+.52*sin(.19*flow+.013*py)+.24*sin(.052*py+flow*.10)
        brush=.021*cos(strand*1.8)+.024*sin(strand)+.015*cos(strand*.73)
        stroke=brush+.02*G(cos(strand*.93+.011*py)-.98,.17)-.035*G(cos(strand-.007*py)+.99,.17)
        a=shade(a,1+(.65*stroke-.026)*(1-roll)*S(v,1,19)*S(v,223,147))
        tail_y=np.interp(v,[297,346,395,432,468,485],[775,831,905,956,987,1004])
        width=np.interp(v,[297,346,395,432,468,485],[41,34,68,34,10,3])
        center=np.interp(v,[297,346,395,432,468,485],[419,417,417,398,400,414])
        tail=sample(P,center+sin(s*1.65)*width*.88,tail_y)
        tail=lerp(tail,sample(P,972+sin(23*u)*23,tail_y),S(u,.706,.78)*S(u,1,.935)*S(v,436,402))
        tail=lerp(tail,sample(P,978+sin((y+254)*.026)*46,clip(tail_y,826,937)),S(abs(s),.42,1.)*S(v,344,380)*S(v,468,421))
        a=lerp(a,tail,S(v,282,297))
        fibre=S(v,296,293)+S(v,346,350)
        a=lerp(a,tone(a,0,0),fibre)
        # Copper-red wrapping
        a=shade(a,1-.28*G(v-296,9)-.18*G(v-348,10))
        return shade(a,.932+.153*key-.235*ao+.043*rim)
    if name=='nape':
        a=sample(F,940+296*(.5-u)+sin(6*v)*12,clip(1016+60*v-116*abs(u-.5),931,1080))
        tip=sample(F,978+sin(5*u+v*2)*55,953+81*v+42*cos(12*u))
        a=lerp(a,tip,S(abs(u-.5),.32,.43))
        a=lerp(a,jawhair(x,y,z),S(y,-48,-142)*S(abs(x),44,92))
        a=lerp(a,around_ear(x,y,z),S(y,-186,-149)*S(y,8,-21)*S(z,1309,1358))
        return shade(tone(a,0,0),.951+key*.14-ao*.21-v*.13)
    return cloth(name,at,nx,ny,nz,ao,key,noise)

def tone(a,warmth,eye):
    # Beach light, dusty rose accents and cooler pearly whites
    r,g,b=a.T
    ivory=S(g/(r+1),.64,.845)*S(r,83,167)
    base=col([.982,1,1])*a
    skin=base+np.stack([.026*(g-r),.265*(r-g),.315*(r-b)],1)
    skin=lerp(skin,base*col([1.05,.87,.96])+[4,1,5],warmth)
    white=lerp(a*col([1.005,1.043,1.122]),a*col([.982,1.025,1.135])+[0,3,8],S(g,224,91))
    return lerp(lerp(skin,white,ivory),a,S(np.asarray(eye),.2,.65)*S(b-r,-67,-12))

def around_ear(x,y,z):
    # One side painting spanning the ear, its hairline and the sideburn.
    # The tragus and helix turn into a separate set of brush coordinates
    # only when the surface turns inwards to form the bowl.
    ex=1234+1.205*(y+88)+.294*(abs(x)-175)
    ey=302-(z-1417)*1.23
    h=sample(P,ex,ey)
    h=lerp(h,sample(P,1186+19*sin(.033*y),338+19*sin(ey*.04)),S(ey,372,399)*S(ey,412,404)*G(ex-1210,29)*.23)
    side=jawhair(x,y,z)
    h=lerp(h,side,S(ey,360,422)*S(ex,1225,1170))
    back=sample(P,1371+30*sin(ex*.025),clip(ey-29,277,390))
    h=lerp(h,back,S(ey,376,431)*S(ex,1160,1240))
    return h

def jawhair(x,y,z):
    # Register both side locks from temple to knot. Wrapping the rear
    # with the same coordinates keeps the surface continuous under the jaw.
    h=[1030,1052,1105,1160,1222,1293,1355,1412,1475]
    sy=np.interp(z,h,[774,766,687,622,552,473,398,329,256])
    back=np.interp(z,h,[1011,1022,1101,1166,1198,1194,1169,1162,1165])
    front=np.interp(z,h,[947,952,896,867,894,939,1008,1035,1062])
    y0=np.interp(z,h,[-280,-288,-322,-360,-376,-344,-315,-276,-264])
    y1=np.interp(z,h,[-218,-217,-193,-183,-166,-124,-136,-148,-143])
    s=clip((y-y0)/(y1-y0),0,1)
    sx=front+s*(back-front)
    sx+=sin(.021*z+1.12)*8*G(s-.65,.47)
    a=sample(P,sx,sy)
    return a

def dome(x,y,z):
    # broken clusters of pigment, on a warm ochre ground
    a=sin(.061*x+.072*z-.036*y)+.7*sin(.116*y+.09*x+.11*z)
    salt=.6*sin(.64*y+.77*x)*sin(.38*z-.71*x)+.48*sin(.924*y+.41*z-.37*x)
    # The intersections of the spot volumes with the dome stay rounded
    # at any viewing angle. Vary size, pigment and grouping independently.
    stain=np.zeros_like(x)
    valid=z>1542
    xx,yy,zz=x[valid],y[valid],z[valid]
    rng=np.random.default_rng(761)
    brush=np.zeros_like(xx)
    for i in range(194):
        t=rng.uniform(0,2*pi)
        phi=rng.uniform(.34,1.)
        dx=169*sqrt(1-phi**2)*sin(t)
        dy=-112-176*sqrt(1-phi**2)*cos(t)
        dz=1507+181*phi
        if dy>-100:dz+=8
        R=rng.uniform(3.6,9.3)
        wash=rng.uniform(.42,1.03)
        dist=(xx-dx)**2+(.9*(yy-dy))**2+(zz-dz)**2
        brush=maximum(brush,wash*S(dist,2.17*R**2,.14*R**2))
    stain[valid]=brush
    stain+=.15*S(sin(x*.21+y*.14)*sin(z*.086-y*.137)+a*.09,.81,1.07)
    f=.68+.14*cos((y+205)*.011)-.17*x/144-.15*S(y,-79,70)
    surface=lerp(col([179,83,41]),col([255,171,100]),f+.054*a+.038*salt-.232*stain)
    return surface

def profile(t,y,row,d,sg):
    # The seam between the face and hair islands lives inside this side
    # projection. The new study carries the skin and sideburn to the pinna.
    sx=np.interp(t,[-7,-3,-2,-1,0,1,2,3,4,5,6,7,8,9],
                  [979,1010,1056,1092,1128,1165,1230,1306,1376,1423,1460,1464,1464,1464])
    sy=y+S(t,-1.5,1.2)*np.interp(y,[30,100,190,236,263,340,445],[0,7,1,-12,-21,-17,-12])
    sx-=S(y,233,344)*19*S(t,2,0)
    # keep clear of the skin at the lower cheek and the rim of the ear
    sx+=S(y,275,340)*S(t,-.8,1.05)*S(t,2.6,1.6)*16
    sy-=S(t,.63,1.55)*S(t,4.46,3.1)*S(y,115,248)*34
    sx=clip(sx,1040,1447);sy=clip(sy,26,438)
    sx=maximum(sx,1108-68*S(sy,216,245))
    a=sample(P,sx,sy)
    # original swept wreath and back of the head
    v=np.interp(row,range(14),[0,22,61,97,128,168,194,232,265,302,336,369,404,443])
    back=sample(F,940+sg*np.interp(t,[0,1,2,3,4,5,6,7,8,9],[156,188,220,250,253,215,164,115,62,0])*S(v,-2,152),maximum(666,648+v*.975))
    sy2=y+25+9*sin(t*.79)*S(y,223,169)+60*S(y,239,102)
    sy2-=S(y,280,156)*26*G(t-4.3,1.2)
    old=sample(F,clip(908+np.interp(t,[0,1,2,3,4,5,6],[0,38,95,159,220,257,274]),879,1189),clip(sy2,98,410))
    old=lerp(old,back,S(t,3.9,6.4))
    swept=sample(F,clip(1097+(t-3)*40+sin(y*.026)*10,1088,1184),clip(y-12*cos(t*2),273,395))
    safe_back=sample(F,940+sg*np.interp(t,[3,4,5,6,7,8,9],[165,160,147,129,91,49,0]),clip(648+v*.962,891,1067))
    old=lerp(old,lerp(swept,safe_back,S(t,3.86,6.15)),S(t,1.7,2.96)*S(y,249,292))
    old=lerp(old,back,S(v,113,48)*S(t,2.5,4.8))
    old=lerp(old,sample(F,1110+24*sin(d*.013),220+34*cos(y*.022)),S(old[:,1],229,243)*S(v,41,90))
    backlock=sample(F,935+sg*(95-14*sin(.045*y)),928+.69*(y-324)+27*cos(t*1.55))
    old=lerp(old,backlock,S(t,2.4,3.35)*S(t,6.4,4.62)*S(y,328,384))
    a=lerp(a,old,S(t,2.55,4.37))
    a=lerp(a,sample(P,1253+20*sin(t)+21*cos(y*.023),123+17*t+20*sin(.027*y)),S(t,1.05,2.59)*S(t,5.3,3.8)*S(row,4.18,2.45))
    return a

def seam(a,dist,t,thread=(248,184,88),wide=1,regular=True):
    # Roll highlight with a line of individually pitched running stitches
    d=dist/wide
    a=shade(a,1-.42*G(d,2.7)+.21*G(d+4,3)+.06*G(d-6,4))
    if regular:
        step=((t+.5)%1-.5)*19
        ss=step+.6*sin(t*1.213)
        cross=(d+8+sin(t*1.795)+ss*.14)
        st=(maximum(0,abs(ss)-4.8)**2+cross*cross)**.5
        a=shade(a,1-.32*G(st,3.7))
        a=lerp(a,col(thread),S(st,3.1,1.3))
    return a
def cord(u,v,bump=0):
    # three laid strands, lit across and along their twist
    twist=2*pi*(u-.51*v+.026*sin(v*pi))
    yarn=.57+.43*cos(twist)
    high=G((v-.36),.34)
    value=.22+.52*high+.14*cos(twist-.49)+.067*cos(twist*2-1.1)-.15*G(yarn-.14,.115)
    value+=.027*cos(8*twist+.8*sin(twist))+.06*bump
    return lerp(lerp(col([72,33,17]),col([192,103,34]),value*1.72),col([255,198,98]),(value-.54)*2)
def cloth(name,at,nx,ny,nz,ao,key,noise):
    x,y,z=at[:,:3].T
    u,v=at[:,7:9].T
    a=2*pi*u
    # Brush drag and broken weave in three dimensions
    grain=(noise*2.15+sin(.51*x+.37*z-.43*y)*1.3+sin(z*1.04+cos(y*.42)+x*.12)*1.4+
           1.9*sin(x*.12+.19*y+.02*z)*cos(z*.136+.06*y)+1.5*cos(.21*x-.06*z+.28*y)*sin(y*.61+.39*z))
    bright=.41+.29*key+.085*nz-.55*ao+.028*cos(x*.043+y*.017)*sin(z*.04)
    rim=S(nz,.41,.88)
    skin=lerp(col([153,62,42]),col([255,177,111]),.66+.39*key-.59*ao+.09*rim)
    skin=lerp(skin,col([255,201,145]),.53*G(key-.9,.23))
    skin+=grain[:,None]*1.32
    smoke=G((sin(x*.19+y*.08)*sin(z*.27+x*.05))-.99,.04)
    skin=shade(skin,1-.17*smoke)
    def wool(f):
        return lerp(lerp(col([51,44,27]),col([123,129,49]),f*1.86),col([207,191,84]),(f-.52)*1.84)
    if name=='smock':
        # creases radiate from rope, with a deeper return in the skirt
        under=S(v,536,630)
        folds=a*9+.4*sin(3*a-1.4)+.38*sin(6*a+z*.012)+.2*cos(a*3-z*.019)
        crease=(.047*sin(folds)-.22*G(cos(folds)+1,.22)+.064*G(cos(folds)-1,.55))
        warp=v+15*sin(a*3)+7*cos(a*6)+10*sin(2*a+.005*z)
        bright+=crease*(.93*under+.64*G(v-368,85))
        bright+=.077*G(warp-387,20)-.115*G(warp-402,9)
        bright+=.052*G(warp-348,21)-.105*G(warp-332,8)
        bright-=.22*G(v-184,24)+.19*G(v-439,22)+.20*G(v-549,20)
        bright-=.27*G(x-94,76)*G(z-655,94)*S(y,-30,-95)
        bright+=.046*rim+.095*G(v-135,28)
        bright+=.045*cos(5*a+v*.009)*G(v-620,135)-.10*G(v-555,23)
        a1=wool(bright)
        a1=seam(a1,v-160,u*37)
        a1=seam(a1,v-736,u*50,wide=1.06)
        a1=shade(a1,1+.19*G(v-719,2.3)-.20*G(v-699,2.4)+.23*G(v-694,3.8))
        a1=lerp(a1,seam(a1,(abs(u-.5)-.25)*1000,v*.048,regular=False),S(v,256,290))
        a1=shade(a1,1-.71*S(v,739,760)-.18*G(v-553,19))
        # Faded twin rows of ochre thread, picked up from the elbow repairs
        a1=shade(a1,1+.17*G(v-130,2.4)-.16*G(v-134,2.4))
        # thick collar of ribbed blue-charcoal wool
        high=.35+.27*key+.17*G(v-37,22)-.42*ao
        high+=.08*cos(32*a+v*.048)-.075*G(cos(32*a+v*.048)+1,.32)
        roll=lerp(col([27,22,28]),col([85,94,96]),high)
        a1=lerp(a1,roll,S(v,74,66))
        r=(v-452)/47
        rr=cord(u*31+np.floor(r)*.33,r%1)
        rr=shade(rr,.97+.19*key-.42*ao-.17*G((r%1)-.98,.17))
        a1=lerp(a1,rr,S(v,447,454)*S(v,550,544))
        return a1+grain[:,None]
    if name.startswith('sleeve'):
        t=v+15*cos(2*a+.6)+12*sin(a+.34*v*.035)
        bright-=.22*G(v-286,18)+.10*G(t-151,9)+.23*G(t-218,8)+.19*G(t-256,8)
        bright+=.079*G(t-201,17)+.1*G(t-239,12)+.10*G(t-270,10)
        bright+=.086*G(v-322,24)-.18*G(v-353,13)
        a1=wool(bright)
        a1=seam(a1,v-346,u*20,wide=.85)
        a1=seam(a1,v-299,u*23,regular=False)
        a1=shade(a1,1-.31*G(v-361,10))
        a1=lerp(a1,seam(a1,abs(v-80)-3*cos(a),u*24,thread=(197,157,73),wide=.74),.48)
        a1=lerp(a1,seam(a1,(u-.635)*450,v/20,regular=False),S(v,308,270))
        # irregular oval elbow patches, blanket stitched
        xx=(u-.268)*450;yy=v-209
        d=((xx*.92)**2+(.86*yy)**2)**.5
        th=np.arctan2(xx,yy)
        edge=d-53+2.3*sin(3*th+.7)+1.2*cos(6*th)
        a1=shade(a1,1-.46*G(edge,6))
        patch=lerp(col([91,32,21]),col([215,86,43]),.55+.44*key-.3*ao+.12*sin(.082*t)+.1*G(edge+4,3))
        a1=lerp(a1,patch,S(edge,1,-1))
        st=maximum(0,abs(edge)-7)**2+(sin(th*7+edge*.023)*8)**2
        a1=shade(a1,1-.44*G(st,23))
        a1=lerp(a1,col([235,162,73]),S(st,18,4)*S(abs(edge),14,9))
        a1+=grain[:,None]*1.3
        skin=shade(skin,1-.44*G(v-366,24)+.08*G(v-412,27)*cos(4*a+.03*v))
        return lerp(a1,skin,S(v,365,371))
    if name.startswith('leg'):
        t=v+12*sin(a*2-.5)+16*cos(a+v*.02)
        b=.47+.23*key-.46*ao-.1*G(t-141,9)+.09*G(t-168,15)-.25*G(t-213,10)
        b+=.13*G(t-229,16)-.15*G(t-249,9)-.32*G(v-286,13)-.26*G(v,58)
        b+=.04*sin(6*a+.018*v)
        a1=lerp(col([25,22,34]),col([97,94,111]),b)
        a1=seam(a1,(u-.316)*416,v/15,thread=(166,123,85),wide=.78)
        cuff=lerp(col([55,41,43]),col([155,136,117]),b+.16*G(v-307,12)+.14*G(v-354,8))
        cuff=seam(cuff,v-358,u*20,thread=(205,158,99),wide=.85)
        a1=lerp(a1,cuff,S(v,291,298))
        a1=shade(a1,1-.58*S(v,359,382))+grain[:,None]
        skin=shade(skin,1-.5*G(v-392,25)-.18*G(v-485,19)+.063*sin(a*4+.5))
        return lerp(a1,skin,S(v,387,394))
    if name.startswith('clog'):
        # oil-rubbed cherry wood. Grain lines follow the rising prow, with darker end grain at sole.
        h=z-46*S(-y,132,254)**2
        line=.57*h+2*sin(y*.032)+sin(x*.078+y*.014)+sin(h*.067)*2.1
        rays=sin(line)*.033+sin(line*2.43)*.031-.08*G(sin(line*.77)+1,.13)+.049*sin(line*.38)
        level=.51+.36*key-.4*ao+.15*rim+.04*sin(x*.094)+rays
        level+=.22*G(v-148,16)*G(y+216,46)-.11*G(y+181,29)
        level-=.31*G(v-11,17)+.17*G(v-237,4)
        a1=lerp(lerp(col([91,38,19]),col([200,104,33]),level*1.8),col([255,191,85]),(level-.55)*1.95)
        scuff=(G(v-214-3*cos(a*4),3)+G(v-210+7*sin(a*2),2))*S(grain,0,4)
        a1=shade(a1,1+.16*scuff+.13*G(v-31,3)-.19*G(v-45,2)+.13*G(v-48,2)-.40*G(v-229,2.5)+.16*G(v-224,3))
        base=lerp(col([47,24,20]),col([158,80,34]),level+.1*G(v-240,4)-.25*G(v-264,5))
        a1=lerp(a1,base,S(v,230,235))
        a1=lerp(a1,shade(skin,.62*S(v,25,1)),S(v,22,9))
        return a1+grain[:,None]
    if name=='bell':
        # Bronze with directional reflections, cast lips, incised sea scroll
        ang=-a-pi*.10
        value=.38+.22*key-.23*ao+.17*nz+.31*G(sin(ang+.57),.30)
        value+=.095*sin(ang*3-.4)+.19*G(v-120,10)-.1*G(v-183,12)
        value+=.36*G(v-207,5)+.31*G(v-215,4)-.31*G(v-204,2)-.24*G(v-218,3)
        value+=.17*G(v-139,2)-.32*G(v-142,2)+.18*G(v-195,2)-.31*G(v-198,2)
        wave=abs(v-170-9*sin(ang*6))
        value+=.25*G(wave,3)-.25*G(wave-5,2)
        value+=.35*G(sin(ang*6)+1,.21)*G(v-178,4)+.30*G(sin(ang*6)-1,.21)*G(v-161,4)
        value-=.58*S(v,219,228)*S(v,285,270)+.26*G(v-106,10)
        value+=.45*G(v-294,8)
        a1=lerp(lerp(col([52,24,18]),col([183,88,32]),value*1.93),col([255,198,87]),(value-.49)*2.07)
        a1=lerp(a1,col([255,245,184]),S(value,.91,1.21))
        a1=lerp(a1,col([63,100,83]),.46*G(v-191,5)*S(grain,-2,3))
        r=cord(u*6+.017*v+.39*sin(a),v/66)
        r2=cord(u*4-.009*v,(v-38)/36)
        r=lerp(r,r2,S(v,42+10*sin(a),48+10*sin(a)))
        a1=lerp(a1,shade(r,.98+key*.20-.42*ao-.24*G(v-44-10*sin(a),5)),S(v,86,71))
        a1=shade(a1,1+.19*G(v-79,3)-.30*G(v-86,3)+.31*G(v-91,4))
        a1=lerp(a1,col([255,236,169]),.81*G(sin(ang+.56),.11)*(G(v-121,8)+G(v-210,6)))
        return a1+grain[:,None]*1.25
    if name.startswith('palm'):
        skin=lerp(skin,skin*[1.007,.83,.76],G(v-70,22)*(.48+.41*cos(10*a+2)))
        skin=shade(skin,1+.060*cos(5*a+v*.016)*S(v,5,23)-.06*G(v-12,3)+.05*G(v-71,9))
    else:
        skin=shade(skin,1-.082*G(v-2,14)-.074*G(v-34+2*cos(a),2)-.075*G(v-63,3)+.067*G(v-76,11))
        q=(u-(.125 if name.startswith('digit') else .43))*6
        dist=(q*q+((v-76)*.089)**2)**.5
        skin=shade(skin,1-.19*G(dist-1,.16))
        skin=lerp(skin,skin*[1.07,1.16,1.17]+5,S(dist,1,.78))
    return skin

def weld(p,ids,uv):
    # Unify colours over four texels on either side of every UV cut
    edges={}
    src=p.copy()
    for k,face in enumerate(ids):
        for j in range(3):
            a,b=face[j-1],face[j]
            ab=min(a,b),max(a,b)
            line=uv[k,[j-1,j]] if a<b else uv[k,[j,j-1]]
            if ab not in edges:
                edges[ab]=line
                continue
            other=edges.pop(ab)
            if np.allclose(line,other):continue
            for one,two in [(line,other),(other,line)]:
                start,end=one; x0,y0=np.maximum(0,one.min(0).astype(int)-5)
                x1,y1=one.max(0).astype(int)+6
                dx,dy=end-start
                yy,xx=np.mgrid[y0:y1,x0:x1]
                along=clip(((xx+.5-start[0])*dx+(yy+.5-start[1])*dy)/(dx*dx+dy*dy),0,1)
                dist=((xx+.5-start[0]-dx*along)**2+(yy+.5-start[1]-dy*along)**2)**.5
                mask=dist<4.25
                x,y=xx[mask],yy[mask]
                t=along[mask]
                u1,v1=start[:,None]+(end-start)[:,None]*t
                u2,v2=two[0,:,None]+(two[1]-two[0])[:,None]*t
                correction=(sample(src,u2,v2)-sample(src,u1,v1))*.5
                p[y,x]+=correction*S(dist[mask],4.25,.15)[:,None]
