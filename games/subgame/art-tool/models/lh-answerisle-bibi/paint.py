"""Texture-space paint. Each 'brush' is evaluated on the actual UV triangles."""
import bpy, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from math import sin as sn,cos as cs
from numpy import sin,cos,pi,maximum,minimum,exp,sqrt,abs
from sculpt import atlas
tau=pi*2
def sat(a):return np.clip(a,0,1)
def S(a):a=sat(a);return a*a*(3-2*a)
def ramp(x,a,b):return S((x-a)/(b-a))
def G(x):return exp(-x*x)
def dot(x,y,r,s=None):return sqrt((x/r)**2+(y/(r if s is None else s))**2)
def tile(x):return (x+.5)%1-.5
def vec(t):return np.asarray(t,dtype=np.float32)
def rgb(x):return np.asarray(x)[...,None]
def lerp(c,d,t):return c+(vec(d)-c)*rgb(t)
def setcol(c):global C; C=vec(c)*np.ones((len(u),3),np.float32)
def put(c,a=1):global C;C=lerp(C,c,sat(a))
def tint(col,t):global C;C+=vec(col)*rgb(t)
def mul(t):global C; C*=rgb(t)
def line(x,w=.004):return G(x/w)
def ell(x,y,rx,ry=None,b=.09):return ramp(dot(x,y,rx,ry),1+b,1-b)
def beam(x,y,X,Y,L,W):
    a=sqrt(X*X+Y*Y)
    return dot((x*X+y*Y)/a,(x*Y-y*X)/a,L,W)
def stamp(x,y,scale=1.0,n=6):
    # raised embroidered flowers, with slightly cupped, corded petals
    X=x/scale; Y=y/scale
    def rose(x,y):
        r=sqrt(x*x+y*y)
        t=tile(np.arctan2(x,-y)*n/tau)*tau/n
        a=r*sin(t); b=r*cos(t)
        return dot(a,b-.59,.218+.055*b,.438),a,b
    q,a,b=rose(X,Y)
    put((106,20,51),.68*ramp(rose(X,Y-.105)[0],1.36,.82))
    put((255,136,126),ramp(q,1.15,.79))
    put((255,220,166),ramp(q,.98,.60))
    tint((3,30,49),G((b-.74)/.245)*ramp(q,.91,.3))
    tint((0,-55,-30),G(a/.049)*G((b-.44)/.21))
    r=dot(X,Y,.295)
    put((172,57,44),ramp(r,1.27,.83))
    put((255,165,29),ramp(r,1.04,.62))
    put((255,248,119),ell(X+.052,Y+.064,.13,b=.45))
def leaf(x,y,X,Y,L=.51,W=.207):
    q=beam(x,y,X,Y,L,W)
    put((126,38,39),.62*ramp(beam(x,y-.112,X,Y,L,W),1.38,.79))
    put((255,149,49),ramp(q,1.2,.76))
    put((255,212,81),ramp(q,.99,.45))
    tint((0,35,38),G((x*Y-y*X-.065)/.069)*ramp(q,1,.57))
def vine(x,y,scale=1):
    a=abs(x)/scale;b=y/scale
    path=b-1.44+.46*a
    put((132,22,55),.66*line(path-.068,.1)*ramp(a,2.42,1.72))
    put((255,175,69),line(path,.067)*ramp(a,2.32,1.81))
    put((255,195,82),line(a,.081)*ramp(b,1.49,1.22)*ramp(b,.5,.85))
    leaf(a-1.01,b-1.19,1,-.24,.56,.183)
    leaf(a-1.35,b-.584,1,-.80,.529,.22)
    leaf(a-1.97,b-.461,1,-.55,.42,.179)
    stamp(x,y,scale)
    put((255,232,125),ell(a,b+1.34,.113,b=.35))
def piping(t,width=1,stitch=0):
    h=t/width
    put((124,32,34),.67*ramp(abs(h-.34),1.48,.98))
    put((246,128,35),ramp(abs(h),1.11,.85))
    put((255,191,50),ramp(abs(h+.12),.97,.44))
    put((255,241,134),.84*G((h+.42)/.265))
    if stitch:
        put((168,59,25),.68*G((h-.11)/.256)*G(tile(u*stitch)/.094))
def paint(k,U,V,P,N,A):
    global C,u,v
    u=U;v=V
    x,y,z=P.T
    nx,ny,nz=N.T
    # broad form light and small-scale bounced colour, fixed in the atlas
    key=sat(.45-.265*nx-.19*ny+.53*nz)
    vis=sat(A)
    a=(u-.5)*tau
    if k=='face':
        setcol((222,138,89))
        tint((34,38,22),key)
        tint((-26,-37,-22),ramp(z,1040,933))
        # project the concept front plate onto the orbital plane and smile
        ix=316+x*.49
        iy=292-(z-1134)*.498
        photo=sample(ix,iy)
        mask=ramp(abs(x),226,181)*ramp(z,1349,1321)*ramp(z,966+86*sat((abs(x)-79)/136)**2,1009+81*sat((abs(x)-79)/136)**2)
        # Keep the concept's painted scarf and hair outside the face projection.
        mask*=ramp(iy,201+maximum(0,-x-129)*.254,203.2+maximum(0,-x-129)*.254)
        mask*=1-ramp(photo[:,2]-photo[:,1],8,40)*ramp(z,1288,1305)
        mask*=ramp(abs(x),221-40*sat((z-1180)/102),192-35*sat((z-1180)/102))
        # feather the painted portrait smoothly above the eyes
        brow=ramp(photo[:,0],179,132)*ramp(photo[:,2]-photo[:,1],16,3)
        mask*=1-ramp(z,1252,1284)*(1-brow)
        put(photo*vec([.978,.937,.959]),mask)
        tint((15,13,6),G((z-1283)/52)*G(x/182)*(1-brow))
        tint((-36,-39,-27),ramp(z,1320,1374))
        tint((-18,-13,-8),G(v/.053))
        tint((-28,-36,-23),ramp(v,.81,1))
        tint((18,-14,-7),G((z-1075)/51)*G((abs(x)-191)/49))
        shade=ramp(abs(u-.5),.405,.498)
        put((87,39,52),shade*.5)
        tint((12,8,1),G((abs(u-.5)-.339)/.078))
        mul(1-.48*(1-vis))
    elif k.startswith('ear'):
        setcol((221,128,84));r=dot(u-.5,v-.5,.49)
        tint((36,39,19),G((r-.755)/.157))
        tint((-64,-62,-41),G((r-.24)/.291))
        tint((34,19,18),G((r-.16)/.18)*ramp(v,.47,.72))
        # star drops picked out on the lower lobe
        X=(u-.492)*2.4;Y=(v-.722)*2.7
        angle=np.arctan2(X,-Y)+.18
        R=sqrt(X*X+Y*Y)/(.361+.099*cos(angle*5))
        put((102,41,38),ramp(R,1.4,.78))
        put((253,148,22),ramp(R,1.12,.92))
        put((255,210,62),ramp(R,.94,.62))
        tint((3,32,67),ramp(R,1,.4)*(.5+.5*sin(5*angle)))
        put((255,253,184),.88*G(dot(X+.075,Y+.083,.121)))
    elif k=='hair':
        # Large overlapping waves. fine highlights sweep in the same direction as each lock
        q=u*36
        s=q; t=v
        a=s+.24*sin(11*t+s*1.032)+.134*sin(17*t-s*1.46+2*u)+.23*sin(8*t+14*u)
        setcol((51,28,48))
        light=key*.85+.39*nz+.26*sin(1.39*a)
        tint((22,12,21),light)
        glow=G((t-.246+.044*cos(.89*a)-.069*sin(u*19))/.081)+.84*G((t-.61+.06*cos(1.12*a+2)-.051*sin(u*12))/.078)
        broad=G((t-.29)/.155)+.89*G((t-.615)/.158)
        streak=.42*cos(10.9*a+sin(8*a))+.33*cos(25.1*a+1.4*t)+.27*cos(38*a-4*t)+.22*cos(5.7*a)
        body=.5+.5*sin(a*1.77-.42*sin(3.63*a))
        splits=G(tile((a+.31*sin(a*1.76))/3.1)/.053)
        tint((16,5,10),broad*(.32+.68*body))
        tint((52,20,30),glow*(.47+.55*body))
        tint((17,9,15),(.49+glow)*streak)
        tint((12,5,8),G((t-.315-.035*sin(26*u))/.028)*body)
        tint((-32,-17,-19),splits)
        tint((26,11,15),G(tile((a+.29)/3.1)/.031)*glow)
        mul(1-.31*ramp(t,.14,0)-.23*ramp(t,.71,.96))
        mul(.44+.56*vis)
    elif k=='wrap' or k=='top':
        setcol((122,56,165))
        if k=='wrap':
            # silk with two bias-cut folds
            h=ramp(v,.431,.488)
            t=np.where(v<.46,v/.457,(v-.46)/.54)
            tint((41,26,22),h)
            tint((47,39,42),G((t-.596)/.264))
            tint((20,14,16),G((t-.80)/.142))
            tint((-48,-27,-31),G((t-.028)/.19)+.67*G((t-1.)/.097))
            tint((29,18,29),key-.45)
            tint((17,11,17),sin(8*a+1.2*t)*.32+.31*sin(5*a-2*t))
            tint((22,16,27),G((t-.746+.047*sin(a*6))/.032)*(.5+.5*sin(5*a)))
            grain=sin(216*t+sin(23*a+t*6)+1.4*sin(81*a))+.6*sin(143*t+16*a+sin(60*a))
            tint((4,2,4),grain)
            tint((14,11,12),G((t-.832-.021*sin(8*a))/.046))
            tint((-18,-12,-16),G((t-.075)/.061))
            tint((11,7,9),sin(59*t+2*sin(12*a))*.22)
            mul(.52+.48*vis)
        else:
            X=(u-.5)/.49;Y=(v-.5)/.49
            r=sqrt(X*X+Y*Y)
            tint((49,31,50),ramp(r,.86,.3))
            tint((21,13,27),G((r-.528-.05*X)/.138))
            tint((-54,-27,-37),G((r-.865)/.086))
            tint((24,14,22),key-.63)
            tint((17,11,17),G((r-.60+.048*X)/.064)*(.67+.33*sin(Y*15)))
            tint((3,2,4),sin(233*r+1.8*sin(24*Y)+4*sin(23*X)))
    elif k=='gem':
        X=(u-.5)/.49; Y=(v-.5)/.49
        r=sqrt(X*X+Y*Y); th=np.arctan2(X,-Y)
        # The border of this patch shares the same violet fold as the wrap.
        seam=1417-x*.12
        h=ramp(z-seam,-8,10)
        setcol((127,61,161))
        tint((41,26,22),h)
        tint((53,40,40),G((abs(z-seam)-38)/24))
        tint((-42,-27,-35),G((z-seam)/11))
        D=dot(x,z-1414,51,61)
        tint((-48,-24,-27),G((D-1.04)/.144))
        put((245,135,15),ramp(D,1.023,.965))
        put((255,178,29),ramp(r,.829,.77))
        tint((54,90,126),G((r-.739)/.048)*(.55+.42*cos(3*th+.52)))
        tint((25,48,28),G((r-.8)/.082)*key)
        put((116,45,63),ramp(r,.684,.63))
        put((16,127,134),ramp(r,.63,.58))
        put((70,224,191),ramp(r,.57,.41))
        tint((47,20,28),G(dot(X+.18,Y+.15,.32)))
        tint((47,21,20),G((r-.477)/.043)*ramp(Y,0,.44))
        put((255,255,227),ell(X+.193,Y-.209,.102,.134,.178))
        put((255,255,218),ell(X-.235,Y+.249,.04,b=.3))
    elif k.startswith(('sleeve','skirt','bodice')):
        # Rose-dyed fabric
        setcol((203,29,95))
        tint((54,49,39),key)
        tint((24,15,22),G((nx+.24)/.52))
        t=sin(224*a+3*cos(18*v)+sin(78*a-v*5))+sin(144*a+2*cos(16*v)+2*sin(22*a-5*v))
        tint((3.45,2.3,2.95),t)
        if k=='skirt':
            a=10*a+.38*sin(3*a)+v*.28
            ridge=cos(a)
            gathers=G(tile(a/pi+.03*sin(41*u))/.14)*G((v-.04)/.19)
            folds=G((tile(a/tau-.5))/.152)+.19*G(tile(a/pi+.176)/.081)
            tint((-47,-28,-30),folds)
            tint((-36,-21,-24),gathers)
            tint((14,8,8),ridge)
            tint((21,10,12),G((v-.11)/.075)*G(tile(a/pi+.32)/.22))
            tint((-47,-27,-22),G(v/.049)+G((v-1.)/.048))
            tint((10,3,5),sin(11*a)*.14+.17*cos(18*a))
            tint((12,6,5),G((v-.45)/.29)*ridge)
            tint((-14,-5,-9),G((v-.836)/.089))
            vine(tile(u*12)*5.29,(v-.715)*10.7,.993)
            piping(v-.908,.029,100)
            tint((-17,-11,-14),G((v-.956)/.018))
            mul(.88+.12*vis)
        elif k=='bodice':
            tint((12,4,9),cos(14*a+1.6*sin(5*a+5*v)))
            tint((-42,-22,-21),G(tile((a*14+.2*sin(13*a)+.7*v)/tau)/.128)*ramp(v,.51,.94))
            tint((-38,-19,-28),G((v-.431)/.07)+.7*G((v-.954)/.043))
            piping(v-.966,.033,66)
            ys=.414-.082*ramp(abs(cos(a)),.89,.445)
            put((238,130,25),ramp(v-ys,.014,0))
            tint((20,53,6),G((v-.293)/.091))
            if v.min()<.43:
                x0=tile(2*u)*8.82
                y0=(v-.309)*12.15
                vine(x0,y0,.749)
            piping(v-ys,.017,47)
            side=ramp(abs(cos(a)),.54,.4)*ramp(v,.30,.4)*ramp(v,.72,.48)
            put((236,62,121),side)
            piping(v-.182,.031,48)
            put((201,105,69),ramp(v,.155,.136))
            tint((-39,-20,-23),G((v-.039)/.065))
            mul(.45+.55*vis)
        else:
            g=(u-2/14)*tau
            tint((13,7,9),sin(6*g+v*3.4+cos(2*g)))
            tint((-25,-12,-10),G((v-.36+.09*sin(g))/.062)*ramp(cos(g),.2,-1))
            tint((23,12,14),G((v-.45+.09*sin(g))/.069)*ramp(cos(g),.2,-1))
            # yoke piping follows the shoulder cut
            top=1-ramp(abs(tile(u-.143)),.129,.171)
            put((240,63,113),top*ramp(v,.056,.003))
            
            tint((-15,-9,-9),G((v-.79)/.075)*cos(7*g))
            tint((-34,-21,-19),G((v-.99)/.06))
            X=tile((u-.143)*3)*5.3
            Y=(v-.702)*10.6
            vine(X,Y,.93)
            piping(v-.928,.032,40)
            mul(.56+.44*vis)
    elif k=='lining':
        setcol((119,20,58));tint((63,24,37),abs(v-.5)*1.7)
    elif k.startswith(('palm','fingers')):
        setcol((211,127,82))
        tint((38,39,31),key)
        if 'palm' in k:
            tint((-53,-46,-27),G((v-.124)/.2))
            tint((13,1,5),G((v-.67)/.18))
            tint((11,7,4),G(tile(u*4.5)/.277)*ramp(v,.62,.96))
        else:
            T=tile((u-.08)/.21)
            tint((18,6,10),G((v-.74)/.24))
            put((255,192,151),.64*ell(T,v-.634,.103,.16,.35))
            tint((-25,-24,-14),G((v-.17)/.216))
        mul(.6+.40*vis)
    elif 'foot' in k:
        setcol((27,139,140));tint((16,36,23),key)
        tint((-18,-30,-39),ramp(v,.27,0))
        tint((3,5,6),sin(a*25))
        put((248,154,29),ramp(v,.407,.431))
        tint((17,52,42),G((v-.695)/.199)*(.64+key*.62))
        tint((-26,-29,-8),G((v-.815)/.089))
        tint((12,23,6),G((v-.732)/.09)*G((cos(a)-.81)/.29))
        tint((-3,-17,-1),G(tile(u*38)/.25)*G((v-.871)/.017))
        # little stitched tongues and a matching floral applique
        stamp(a*2.62,(v-.700)*12.6,.865,5)
        X=abs(a)
        leaf(X-.576,(v-.715)*4.7,.8,-.52,.17,.081)
        tint((-31,-17,-7),G((abs(a)-pi)/.045)*ramp(v,.452,.53)*ramp(v,.86,.78))
        tint((0,22,11),G((v-.661)/.082)*G(a/1.35))
        piping(v-.447,.029,40)
        h=G((abs(a)-1.01+.31*(v-.75))/.024)*ramp(v,.4,.49)*ramp(v,.873,.793)
        tint((-34,-40,-20),h)
        tint((0,25,35),G((abs(a)-1.052+.31*(v-.75))/.02)*ramp(v,.42,.49)*ramp(v,.873,.793))
        piping(v-.834,.022,48)
        put((226,119,27),ramp(v,.86,.876))
        tint((22,51,14),G((v-.903)/.051))
        tint((-32,-15,-15),G((v-.99)/.026))
        mul(.56+.44*vis)
    elif k.startswith('sole'):
        X=2*(u-.5);Y=2*(v-.5)
        r=sqrt(X*X+Y*Y)
        setcol((183,87,36))
        tint((50,36,22),G((r-.825)/.04))
        tint((39,32,10),ramp(r,.82,.62)*G(tile(6*Y-abs(X)*2)/.24))
        stamp(X,Y+.31,.26)
    else:raise Exception(k)
    return C

def sample(x,y):
    x0=x.astype(int);y0=y.astype(int)
    return lerp(lerp(plate[y0,x0],plate[y0,x0+1],x-x0),lerp(plate[y0+1,x0],plate[y0+1,x0+1],x-x0),y-y0)
def texture(me,fast=False):
    global plate
    ref=bpy.data.images.load(os.path.abspath('concept.png'))
    ref.colorspace_settings.name='Non-Color'
    w,h=ref.size
    arr=np.empty(w*h*4,dtype=np.float32)
    ref.pixels.foreach_get(arr)
    plate=arr.reshape((h,w,4))[::-1,:,:3]*255
    assert plate.shape==(1024,1536,3)
    # coarse soft occlusion bake on the cage
    vv=np.array([v.co[:] for v in me.vertices])*1000
    nn=np.array([v.normal[:] for v in me.vertices])
    ao=np.ones(len(vv))
    tree=BVHTree.FromPolygons(vv,[p.vertices[:] for p in me.polygons],all_triangles=True)
    count=32 if fast else 96
    for idx,(p,n) in enumerate(zip(vv,nn)):
        m=Vector(n);o=Vector(p)+m*1.5;r=m.to_track_quat('Z','Y')
        darkness=0.
        for i in range(count):
            t=2.399963*i;h=(i+.5)/count
            a=r@Vector((cs(t)*sqrt(h),sn(t)*sqrt(h),sqrt(1-h)))
            _,_,_,d=tree.ray_cast(o,a,235)
            if d is not None:darkness+=(1.-d/235)**1.3
        ao[idx]=1.-darkness/count
    size=1024
    # Store position, normal and accessibility on the atlas
    UV=np.array([tuple(t.uv) for t in me.uv_layers.active.data])*[1024,-1024]+[0,1024]
    pts=np.c_[vv,nn,ao]
    data=np.zeros((size,size,7),dtype=np.float32)
    hit=np.zeros((size,size),dtype=int)
    for p in me.polygons:
        tri=UV[p.loop_start:p.loop_start+3]
        x,y=np.floor(tri.min(axis=0)).astype(int)
        x1,y1=np.ceil(tri.max(axis=0)).astype(int)
        if x<0 or y<0 or x1>1024 or y1>1024:
            raise ValueError((p.index,x,y,x1,y1))
        r,c=np.mgrid[y:y1,x:x1]
        v0,v1,v2=tri
        A,B=(v1-v0);D,E=v2-v0
        det=A*E-B*D
        if abs(det)<1e-7:continue
        X=c+.5-v0[0]; Y=r+.5-v0[1]
        h=(X*E-Y*D)/det;t=(Y*A-X*B)/det
        ix=(h>=-1e-6)&(t>=-1e-6)&(h+t<=1.000001)
        a,b,d=pts[p.vertices[:],:]
        data[r[ix],c[ix]]=a+rgb(h[ix])*(b-a)+rgb(t[ix])*(d-a)
        hit[r[ix],c[ix]]+=1
    print('coverage',np.mean(hit>0),'shared edge pixels',np.sum(hit>1))
    canvas=np.zeros((size,size,3),dtype=np.float32)
    for k,(x,y,w,h) in atlas.items():
        pix=data[y:y+h,x:x+w]
        t,s=np.where(hit[y:y+h,x:x+w]>0)
        p=pix[t,s]; n=p[:,3:6];n/=np.maximum(.001,np.linalg.norm(n,axis=1,keepdims=True))
        canvas[y+t,x+s]=paint(k,(s+.5)/w,(t+.5)/h,p[:,:3],n,p[:,6])
    # Paint across the trim-to-silk UV cut to keep the edge of the setting invisible.
    pairs={}
    for poly in me.polygons:
        L=poly.loop_indices
        for i,li in enumerate(L):
            lj=L[i-1]
            a,b=me.loops[lj].vertex_index,me.loops[li].vertex_index
            p,q=UV[lj],UV[li]
            if (b,a) not in pairs:
                pairs[a,b]=(p,q)
                continue
            r,s0=pairs[b,a]
            if p[1]<300 or p[1]>405 or r[1]<300 or r[1]>405:continue
            if p[0]>905 and r[0]<705:A,B,E,F=p,q,s0,r
            elif p[0]<705 and r[0]>905:A,B,E,F=s0,r,p,q
            else:continue
            bot=np.floor(minimum(A,B)-8).astype(int)
            top=np.ceil(maximum(A,B)+8).astype(int)
            j,i=np.mgrid[bot[1]:top[1],bot[0]:top[0]]
            P=np.stack([i+.5,j+.5],-1)
            t=sat(((P-A)@(B-A))/sum((B-A)**2))
            d=np.linalg.norm(P-A-rgb(t)*(B-A),axis=-1)
            Q=E+(F-E)*rgb(t)
            Q+=(Q-vec((355.,379.)))/np.maximum(np.linalg.norm(Q-vec((355.,379.)),axis=-1,keepdims=True),1)*1.25
            x,y=Q.astype(int).transpose(2,0,1)
            w=(hit[j,i]>0)*ramp(d,6.2,.2)*(hit[y,x]>0)*ramp(dot(i-958.5,j-351.5,52,51),.826,.94)
            canvas[j,i]=lerp(canvas[j,i],canvas[y,x],w)
    canvas+=np.random.default_rng(93).normal(0,1.4,(size,size,1)).astype('f')
    mask=hit>0
    for _ in range(10):
        l=mask.copy()
        for d in [(1,0),(0,1),(-1,0),(0,-1)]:
            i=(~l)&np.roll(mask,d,(0,1))
            canvas[i]=np.roll(canvas,d,(0,1))[i]
            l|=i
        mask=l
    im=bpy.data.images.new('Bibi',1024,1024,alpha=False,float_buffer=True)
    srgb=np.clip(canvas[::-1]/255.,0,1)
    linear=np.where(srgb<.04045,srgb/12.92,((srgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(np.concatenate([linear,np.ones((size,size,1),dtype='f')],2).ravel())
    scene=bpy.context.scene
    settings=scene.render.image_settings
    settings.file_format='JPEG';settings.quality=99;settings.color_mode='RGB'
    scene.view_settings.view_transform='Standard'
    im.save_render(os.path.abspath('tmp/paint.jpg'),scene=scene)
    settings.file_format='PNG'
    return bpy.data.images.load(os.path.abspath('tmp/paint.jpg'))
