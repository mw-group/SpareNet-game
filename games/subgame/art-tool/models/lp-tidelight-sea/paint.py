"""Paint the atlas in surface coordinates, in sRGB. y increases upward."""
import numpy as np, bpy
from numpy import sin,cos,pi,exp,sqrt,abs,arctan2,maximum as mx,minimum as mn
from math import tau
A=np.zeros((1024,1024,3),'f')+70
boxes={
 'sea':(6,6,850,170),'fire':(6,186,850,170),
 'float':(866,6,152,84),'metal':(866,100,152,72),
 'collar':(866,182,152,62),'lamp':(866,254,152,102),
 'deck':(6,366,594,180),'red':(610,366,288,180),
 'strut':(908,366,52,180),'stick':(970,366,48,180),
 'silk':(6,556,328,328),'boat':(6,894,328,124),
 'nacre':(344,556,322,158),'rose':(344,724,322,146),
 'pearl':(344,880,142,138),'bow':(496,880,82,60),'lemon':(496,950,82,68),
 'line':(588,880,78,50),'flag':(588,940,78,78),
 'canvas':(676,556,342,312),'floor':(676,878,342,82),'keel':(676,970,342,48)}
def uv(k,x,y):
    a,b,w,h=boxes[k]
    return ((a+w*x)/1024,(b+h*y)/1024)
def V(h):
    if isinstance(h,str):return np.array(list(bytes.fromhex(h)),np.float32)
    return h
def d(a):return np.asarray(a,dtype='f')[...,None]
def sat(a):return np.clip(a,0,1)
def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def G(x):return exp(-x*x)
def mix(a,b,t):
    return V(a)*(1-d(t))+V(b)*d(t)
def ramp(t,*c):
    m=np.asarray([V(i) for i in c[1::2]])
    return np.stack([np.interp(t,c[::2],a) for a in m.T],axis=-1).astype('f')
def tile(k,func,ss=2):
    a,b,w,h=boxes[k]
    y,x=np.mgrid[0:ss*h,0:ss*w].astype('f')
    color=func((x+.5)/(ss*w),(y+.5)/(ss*h))
    p=np.clip(color,0,255).reshape(h,ss,w,ss,3).mean((1,3))
    A[b-5:b+h+5,a-5:a+w+5,:]=np.pad(p,((5,5),(5,5),(0,0)),'edge')
def depth(c,t):
    return c+d(t)*np.array([1,.91,.75],'f')
def noise(x,y,seed=1):
    # Interpolated pigment and wood fibres
    i=np.floor(x).astype('i')
    j=np.floor(y).astype('i')
    f=x-i; g=y-j
    f=f*f*(3-2*f);g=g*g*(3-2*g)
    a=N[(j+seed*11)%512,(i+seed*17)%512]*(1-f)+N[(j+seed*11)%512,(i+1+seed*17)%512]*f
    b=N[(j+1+seed*11)%512,(i+seed*17)%512]*(1-f)+N[(j+1+seed*11)%512,(i+1+seed*17)%512]*f
    return (a*(1-g)+b*g).astype('f')
N=np.random.default_rng(3456).uniform(-1,1,(512,512)).astype('f')
def brush(x,y):
    u=x+.28*y
    v=y+.06*x+1.2*noise(.024*x,.034*y)
    return (9*noise(u/17,v/5)+6*noise(u/7,v/2,2)+3*noise(u/2,v/1.5,5)+9*noise(u/43,v/28,7))
def wood(x,y,q=1):
    x=x/q; y=y/q
    b=y+2.6*noise(x*.016,y*.046,2)+.7*noise(x*.04,y*.12,13)+1.45*sin(.056*x+.5*sin(.08*y))
    g=noise(.033*x,.85*b,5)
    return 12*noise(.027*x,b/3.2,2)+7*g+15*noise(.012*x,b/8,11)+18*G((g-.67)*6)-10*G((g+.78)*7)+brush(x,y)*.43
def wear(c,x,y,tone='e8a253',factor=1):
    n=noise(x/7,y/2.2,13)*.55+noise(x/17,y/6,2)*.53+noise(x/2,y,12)*.22
    a=smooth(.53,.69,n)*factor
    return mix(c,depth(V(tone),noise(x/6,y/3)*27),a)
def brass(t):
    return ramp(t,-1,'4b2033',0,'77351d',.17,'ae511d',.36,'e98614',.55,'ffb41b',.77,'ffdc58',.9,'fff39a',1,'fffee1')
def stud(c,x,y,r):
    x=x/r;y=y/r
    s=x*x+y*y
    t=sqrt(mx(0,1-s))
    c=mix(c,'401929',.75*G((x*x+(y+.24)**2)/1.6))
    b=brass(.17+.35*t+.42*y-.16*x+.5*G((x+.28)*3)*G((y-.4)*4)+.58*G((s-.82)*10))
    return mix(c,b,smooth(1.18,.9,s))
def star(c,x,y,r,n=5,inner=.51,hi=.0):
    x=x/r;y=y/r
    a=arctan2(x,y)
    b=pi/n
    a1=(a+b)%(2*b)-b
    u=abs(a1)
    R=sqrt(x*x+y*y)
    dist=R*(cos(u)+sin(u)*(1/inner-cos(b))/sin(b))
    c=mix(c,'361525',smooth(1.34,1.04,dist+y*.01)*.85)
    light=cos(a-a1+np.sign(a1)*1.16+.46)
    t=.47+.22*light+.09*(1-R)+.16*sin(4*R+x*1.2)+.23*G((dist-.89)*28)+.23*G(a1*R*56)-.45*smooth(.9,1.,dist)+hi
    return mix(c,brass(t),smooth(1.02,.986,dist))
def rope(u,v,n):
    a=v*2-1; q=sin(tau*(u*n+v*.33+.045*sin(v*pi)))
    return depth(ramp(v,0,'62312b',.1,'b76a30',.4,'e69e51',.66,'ffedb5',.85,'ffe9aa',1,'97603e'),q*23-39*G((q+1)*3)+12*sin(5*q))
def export_image():
    im=bpy.data.images.new('Tidelight',width=1024,height=1024,alpha=False)
    im.pixels.foreach_set(np.dstack((A/255,np.ones((1024,1024),'f'))).ravel())
    sc=bpy.context.scene; sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.quality=98
    sc.render.image_settings.color_mode='RGB'
    im.save_render(str(__import__('pathlib').Path('atlas.jpg').resolve()),scene=sc)
    bpy.data.images.remove(im)
