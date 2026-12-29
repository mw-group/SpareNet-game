"""Bake small strip materials in sRGB space. All coordinates are measured from the lower left."""
import bpy, numpy as np
from layout import sizes,pack
from pathlib import Path
rects=pack()
assert rects
def uv(name,s,t):
    x,y,rot=rects[name]
    w,h=sizes[name]
    a,b=.5+s*(w-1),.5+t*(h-1)
    if rot: a,b=b,a
    return ((x+a)/1024,(y+b)/1024)
def source(name):
    im=bpy.data.images.load(str(Path(name+'.png').absolute()))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    v=np.empty(w*h*4,'f')
    im.pixels.foreach_get(v)
    A=v.reshape(h,w,4)[::-1,:,:3]*255
    bpy.data.images.remove(im)
    return A
def sample(tex,box,u=None,v=None):
    # Crop in the design plate's 1254-square reference coordinates
    if u is None:u=x
    if v is None:v=y
    a,b,c,d=box
    def axis(p,n):
        p=np.clip(p*(n-1)/1253,0,n-1.01)
        i=p.astype('i')
        return i,(p-i)[...,None]
    i,fx=axis(a+(c-a)*u,tex.shape[1]); j,fy=axis(d+(b-d)*v,tex.shape[0])
    return ((tex[j,i]*(1-fx)+tex[j,i+1]*fx)*(1-fy)+(tex[j+1,i]*(1-fx)+tex[j+1,i+1]*fx)*fy)
def sat(n): return np.clip(n,0,1)
def col(a):return np.asarray(a)[...,None]
def mix(a,b,mask):
    alpha=col(sat(mask))
    return a*(1.-alpha)+b*alpha
def g(t,r):return np.exp(-(t/r)**2)
def ramp(t,pts):return np.interp(t,*zip(*pts))
def noise(period,vertical=None):
    nx=int(W/period)+2; ny=int(H/(vertical or period))+2
    k=rng.standard_normal((ny,nx))
    i=x*(nx-1.01); j=y*(ny-1.01)
    ii=i.astype('i'); jj=j.astype('i')
    fx=i-ii;fy=j-jj
    return (k[jj,ii]*(1-fx)+k[jj,ii+1]*fx)*(1-fy)+(k[jj+1,ii]*(1-fx)+k[jj+1,ii+1]*fx)*fy
def start(key):
    global W,H,x,y,px,py,S,D,F,N,O,rng,patina,wear,scr,iron,edge,ex,ey
    W,H=sizes[key]
    rng=np.random.default_rng(520+sum(map(ord,key)))
    py,px=np.mgrid[0:H,0:W]
    x=px/(W-1);y=py/(H-1)
    ex=np.minimum(px,W-1-px);ey=np.minimum(py,H-1-py);edge=np.minimum(ex,ey)
    S=noise(1); D=noise(3); F=noise(8); N=noise(21);O=noise(63)
    patina=.36*S+.6*D+.56*F+.39*N+.24*O
    scr=noise(1,23)
    iron=sample(vault,(641,615,1242,1232))
    wear=iron*.69+np.array([94,88,80])+col(S*17)
    return sample(surf,(637,644,1244,1242))
def store(key,img):
    assert img.shape==(sizes[key][1],sizes[key][0],3)
    X,Y,rot=rects[key]
    if rot:img=img.transpose(1,0,2)
    pad=np.pad(img,((4,4),(4,4),(0,0)),mode='edge')
    sub=atlas[Y-4:Y-4+len(pad),X-4:X-4+pad.shape[1]]
    assert sub.shape==pad.shape and np.all(sub==-1),key
    sub[:]=pad
def rust(im,damage,highlight=0):
    # Border between the oxide and exposed steel
    ox=np.array([116,64,38])+col(11*F+17*D+14*S)
    im=mix(im,ox,sat((damage+.16)*4)*.84)
    return mix(im,wear*.71+col(15*D+highlight),damage*3)
def bolt(im,u,v,r):
    a=px-u*(W-1);b=py-v*(H-1)
    t=np.hypot(a,b)
    base=im*col(1-.74*g(np.hypot(a,b+2),1.49*r))
    base=mix(base,[36,29,24],(r+1.65-t))
    steel=[113,109,99]+col(43*b/r+86*g(t-.8*r,1.2)*np.sign(b)+10*S)
    base=mix(base,steel,r+.5-t)
    return mix(base,[41,37,34],(r*.32+1-np.abs(a*.83-b*.55))*sat(.68*r-t))
def paint(im,mask,tone,weight=1.):
    w=(patina+.25*scr)
    return mix(im,np.array(tone)+col(.24*(im.mean(-1)-98)+7*D+9*S),sat(mask)*sat(2.85-w*1.62)*weight)
def hardware():
    start('steel')
    m=iron*.68+np.array([18,17,14])+col(12*O+6*S+4*D)
    m*=col(ramp(y,[(0,.44),(.063,.9),(.09,.55),(.23,.7),(.77,1.03),(.91,1.55),(.99,.73)]))
    store('steel',rust(m,patina+.85*g(ey,3)-1.91))
    start('corner')
    d=np.minimum(ex,ey)
    m=iron*.61+np.array([16,14,10])+col(9*S+7*D+4*F+17*y)
    m=rust(m,patina+1.23*g(d,5)-1.62,35)
    m*=col(.85-.58*g(d,1.3)+.43*g(d-3,1.5)+.14*y)
    for u,v in [(.19,.25),(.81,.25),(.19,.75),(.81,.75)]:m=bolt(m,u,v,5.6)
    store('corner',m)
    start('pipe')
    m=iron*.54+col(ramp(y,[(0,-27),(.12,7),(.23,53),(.53,20),(.7,84),(.77,130),(.84,76),(1,-19)])+6*S+4*D)
    store('pipe',rust(m,patina-1.87))
    start('strap')
    m=paint(iron,.99,[192,121,39])
    m*=col(.87+.17*y-.52*g(ey,2)+.26*g(ey-3,1)+.05*np.sin(py*3)+.04*np.cos(px*3))
    m=mix(m,[30,31,25],g(ey-6,1.45)*.76)
    store('strap',m)
    start('wheel')
    t=np.hypot(x-.5,y-.5)*2
    m=np.array([24,22,21])+col(3*D+4*S+10*y+18*g(t-.82,.07)-12*g(t-.72,.013))
    m=mix(m,iron*.89+col(23+45*(y-.5)),(.56-t)*80)
    m=mix(m,[37,36,32],g(t-.41,.042))
    for a in np.arange(5)*np.pi*.4:m=bolt(m,.5+.155*np.cos(a),.5+.155*np.sin(a),2.7)
    store('wheel',bolt(m,.5,.5,6))
def timber():
    for key in ['boards','rail','timber']:
        start(key)
        if key=='boards':
            m=sample(surf,(6,6,618,617),y,x)
            m=mix(m,sample(surf,(1,5,613,608),y,.31+.31*x),g(x-.75,.16)*g(y-.39,.14))
            m=mix(m,sample(surf,(2,8,614,613),y,.44+.35*x),g(x-.118,.119)*g(y-.27,.13)*.84)
            # Sawdust in deep, uneven tongue and groove joints
            m=m*.71+[14,15,16]+col(5*F+6*S+4*D)
            d=(px+1.8*noise(20,90)+.6*D)%(W/3)
            m*=col(.92+.08*np.cos((px//(W/3))*3.6)+.12*y+.04*O)
            m*=col(1-.66*g(np.minimum(d,W/3-d),1.84)+.28*g(d-3,1.4)-.18*g(W/3-d-3,3))
            m*=col((.99-.45*g(px,15)-.42*g(py,16)-.15*g(py,41))*(1+.082*D))
            m=mix(m,[51,39,25],g(py,18)*sat(.32*patina+.52)*.39)
            for u in [.165,.5,.84]:m=bolt(m,u,.093,2.8)
        else:
            m=sample(surf,(6,19 if key=='rail' else 303,615,192 if key=='rail' else 482))
            m=m*.76+[25,24,19]+col(6*S+6*D+5*F)
            m*=col(.88+.14*y-.51*g(ey,2.4)+.27*g(ey-4,1.51)+.06*N-.16*g(px,20))
            m=mix(m,[83,62,44],(patina-1.4+.75*g(ey,8))*.8)
            if key=='rail':
                for v in [.25,.74]:m=bolt(m,.105,v,4.1)
                m=paint(m,(.028-np.abs(x-.242)+D*.005)*240,[65,83,74],.92)
            else:
                for v in [.19,.77]:m=bolt(m,.12,v,3.3)
                m*=col((.85+.07*O)*(.54+.46*sat(y*3.4)))
                m*=col(1-.45*g(py-15,1.9)+.21*g(py-18,1.31)-.45*g(py-63,1.6)+.19*g(py-65,1.4))
        store(key,m)
def baggage():
    start('sack')
    m=sample(fit,(3,4,622,319))
    m=m*.89+[8,10,12]+col(S*7+4*D)
    m*=col((1-.36*g(ex,19))*(.96-.43*g(py,24)-.15*g(H-py,14)+.045*F+.044*N))
    store('sack',m)
    start('cloth')
    m=sample(fit,(634,14,1249,605))
    m=m*.98+[10,12,13]+col(S*6+F*5)
    m*=col(1-.26*g(ex,18)-.13*g(py,15)+.05*O+.065*y)
    store('cloth',m)
    start('money')
    # Map the gathered profile into a rectangular strip for the radial bag topology
    h=y*573
    width=ramp(h,[(0,296),(49,296),(128,273),(230,244),(303,203),(350,155),(400,99),(429,69),(464,76),(485,75),(542,118),(573,67)])
    m=sample(vault,(0,0,1253,1253),(933+(x*2-1)*width)/1253,(677+h)/1253)
    m*=col(.94-.55*g(py,23)-.24*g(ex,19)+.065*y+.06*F+.027*noise(6,14))
    m+=col(7*S+7*D+5*noise(2,18))
    store('money',m)
    start('bullion')
    m=sample(vault,(0,1,625,584))
    m=m*[.96,.95,.90]+col(S*4)
    store('bullion',m*col(.95-.27*g(py,22)+.08*y))
    start('handle');store('handle',sample(fit,(628,703,1253,1174)))
    start('latch');store('latch',sample(fit,(92,628,530,1246)))
def enamel():
    start('lid')
    m=sample(vault,(1,592,622,1235))
    store('lid',m)
    m=start('teal')
    m=m*[1.02,1.25,1.28]+[2,7,9]+col(5*D+3*F+6*S)
    # Baked broad sky reflections, two swaged chimes and an old ivory band
    m=paint(m,(.079-abs(y-.795)+.002*patina)*460,[220,207,166],.95)
    m=paint(m,(.011-abs(y-.89)+.0015*patina)*480,[229,161,49])
    m=paint(m,(.005-abs(y-.692)+.001*patina)*400,[209,193,160])
    m*=col((.73+.37*y-.4*g(py,31))*(.82+.29*x+.15*g(x-.78,.115)+.04*O))
    z=np.minimum(np.abs(py-149),np.abs(py-302))
    m=rust(m,patina+1.2*g(ey,19)+.99*g(z,6)+.23*scr-1.8,26)
    for v in [149,302]:
        d=py-v
        m*=col(1-.44*g(d+6,5)-.16*g(d+12,9)+.52*g(d-3,3)-.23*g(d-8,2))
    m=mix(m,iron*.65+col(40+8*S),sat(10-ey)*.86)
    m*=col(1+.62*g(ey-4,2)-.54*g(ey-11,2))
    store('teal',m)
    for key in ['green','ochre','lip']:
        m=start(key)
        m=m*.55+[55,54,33]+col(7*D+6*F+4*S+4*N)
        if key=='lip':
            m*=col(ramp(y,[(0,.46),(.12,.79),(.165,1.54),(.19,.39),(.245,.28),(.27,.87),(.35,1.04),(.39,1.62),(.43,.77),(.53,.92),(.94,1.12),(.98,1.52),(1,1.28)]))
            store(key,rust(m,patina+.91*g(ey,8)-1.77))
            continue
        if key=='ochre':m=paint(m,(.455-np.abs(x-.5)+.025*D)*45,[219,151,54],.95)
        dx=px-W*.5
        dy=(y-np.clip(y,.135,.865))*H
        r=np.hypot(dx,dy)-21
        m=rust(m,patina+.97*g(r,5)+1.22*g(py,22)+.32*scr-1.83,34)
        m*=col((.99+.07*y-.29*g(py,24)-.4*g(H-py,15))*(1-.16*sat(-r/4)-.38*g(r+2,4)+.22*g(r-3,2)-.29*g(r+6,6)*(dy/23+dx/55)+.06*O))
        store(key,m)
def boxcar():
    start('lever')
    plate=source('lever')
    # 0.40 m socket pitch, then a separate 0.188 m hasp.
    q=np.minimum(y/.665,1.)
    v=ramp(q,[(0,0),(.28,.102),(.55,.208),(.83,.278),(1,.329)])
    m=sample(plate,(6,0,1251,1252),x,np.where(y<.67,v,.346+(y-.67)*.96))
    m=m*[.85,.86,.89]+col(6*S+4*F+5*O)
    store('lever',m)
    start('red')
    m=sample(surf,(637,6,1247,620))*.85+[4,3,4]+col(4*S+6*F+3*N)
    m=rust(m,patina+1.2*g(ey,12)+.44*scr-1.92)
    m*=col(ramp(x,[(0,.68),(.221,.68),(.236,.45),(.255,.75),(.371,.87),(.386,1.42),(.406,1.04),(.787,1.04),(.803,1.33),(.816,.82),(.97,.62),(1,.68)]))
    m*=col(.94+.055*y+.035*O-.04*g(py,14))
    store('red',m)
    start('beam')
    m=sample(surf,(640,254,1240,423))*.76+[9,3,3]+col(6*D+4*S)
    m=rust(m,patina+1.03*g(ey,6)-1.63)
    m*=col(.74+.33*y-.52*g(ey,2)+.34*g(ey-5,2)-.24*g(py,19))
    for u in [.103,.898]:m=bolt(m,u,.46,4.5)
    store('beam',m)
    start('lock')
    m=iron*.67+col(8*D+7*S+20*y)
    r=np.hypot((x-.5)*W,np.maximum(abs(y-.5)-.137,0)*H)
    m=mix(m,[30,21,17],sat((25-r)*.52))
    m=mix(m,[10,10,9],sat((20-r)*.81))
    m*=col(1+.55*g(r-25,3)*(1-y*2)+.38*g(edge-3,2)-.48*g(edge,1.7))
    store('lock',m)
def cement():
    start('cast')
    m=sample(surf,(7,638,610,1243))
    m=m*.83+[9,10,11]+col(S*9+F*6+N*4+O*5)
    d=py-107+.63*noise(24,3)
    m*=col(.84+.2*y-.47*g(py,28)+.13*g(d-2,1.2)-.17*g(d,1.1)-.08*g(ex,2)+.05*noise(3,70))
    m=mix(m,[92,67,47],sat(patina-.54+1.28*g(py,27))*.45)
    for u,v in [(.228,.72),(.775,.72)]:
        a,b=px-u*W,py-v*H
        t=np.hypot(a,b)+patina*.67
        m*=col(1-.62*g(t,5.4)-.2*g(t,10)-.09*g(a,4)*sat(-b/10)*g(b,40)+.35*g(t-6,1.44)*sat(-b/5))
    m*=col(1+.14*g(H-py,13)+.085*g(py-146,47)-.085*g(py-83,14))
    store('cast',m)
    start('stripe')
    m=sample(surf,(5,748,614,1085))
    f=sat(86*np.sin((x*2+y*.43)*2*np.pi+.9)+D*.82)
    c=mix([39,38,35],[225,157,34],f)
    c+=col((m.mean(-1)-157)*.53+7*D+5*S)
    worn=sat((patina+.86*g(ey,9)+.33*scr-1.03)*2.7)
    m=mix(c,m*.97,worn)
    m*=col(.88+.16*y-.32*g(py,5)+.22*g(H-py,4)+.046*N)
    m=mix(m,[126,118,108],sat(.74*patina+.44*g(ey,12)-.58)*.73)
    store('stripe',m)
def bake():
    global surf,fit,vault,atlas
    surf=source('surfaces');fit=source('fittings');vault=source('vault')
    atlas=np.full((1024,1024,3),-1,'f')
    hardware();timber();baggage();enamel();boxcar();cement()
    atlas[atlas==-1]=49
    out=bpy.data.images.new('Station finishes',width=1024,height=1024,float_buffer=True,alpha=False)
    a=np.clip(atlas/255,0,1)
    rgba=np.ones((1024,1024,4),'f')
    rgba[:,:,:3]=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
    out.pixels.foreach_set(rgba.ravel())
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='JPEG'
    s.render.image_settings.quality=98
    s.render.image_settings.color_mode='RGB'
    path=str(Path('tmp/station.jpg').absolute())
    out.save_render(path,scene=s)
    bpy.data.images.remove(out)
    return bpy.data.images.load(path)
