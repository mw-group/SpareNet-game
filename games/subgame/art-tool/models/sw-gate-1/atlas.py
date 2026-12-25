"""All coordinates in the shared trim sheet are in pixels from the top left."""
import bpy
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent
paper=np.array([221,215,204],dtype='f')
black=np.array([28,26,25],dtype='f')
box={}
sheet=np.zeros((1024,1024,3),'f')+black
occupied=np.zeros(sheet.shape[:2],bool)

def read(name):
    im=bpy.data.images.load(str(ROOT/name),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    ar=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(ar)
    bpy.data.images.remove(im)
    return ar.reshape(h,w,4)[::-1,:,:3].copy()*255

def write(name,ar,q=96):
    h,w,_=ar.shape
    im=bpy.data.images.new(name,width=w,height=h,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    raw=np.ones((h,w,4),'f')
    raw[:,:,:3]=np.clip(ar[::-1]/255,0,1)
    im.pixels.foreach_set(raw.ravel())
    # Raw, display-referred colors already contain all the lighting.
    sc=bpy.context.scene
    sc.view_settings.view_transform='Raw'
    sc.render.image_settings.file_format='JPEG' if name.endswith('.jpg') else 'PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=q
    sc.render.image_settings.compression=18
    im.save_render(str(ROOT/name),scene=sc)
    sc.view_settings.view_transform='Standard'
    bpy.data.images.remove(im)

def sample(im,x,y):
    h,w=im.shape[:2]
    x=np.clip(x,0,w-1.001)
    y=np.clip(y,0,h-1.001)
    u=x.astype('i');v=y.astype('i')
    dx=(x-u)[...,None];dy=(y-v)[...,None]
    return ((im[v,u]*(1-dx)+im[v,u+1]*dx)*(1-dy)+(im[v+1,u]*(1-dx)+im[v+1,u+1]*dx)*dy).astype('f')

def coords(w,h):
    y,x=np.mgrid[:h,:w].astype('f')
    return (x+.5)/w,(y+.5)/h

def crop(im,ext,w,h):
    l,t,r,b=ext
    x,y=coords(w*2,h*2)
    return sample(im,l+(r-l)*x,t+(b-t)*y).reshape(h,2,w,2,3).mean((1,3))

def warm(im):
    a=im@np.array([.27,.65,.08],dtype='f')
    return a[...,None]*[1.035,1,.976]+[.7,0,-.6]
def mix(a,b,f):
    f=np.clip(f,0,1)
    if np.ndim(f)==2:f=f[...,None]
    return a*(1-f)+b*f
def put(key,x,y,arr):
    h,w=arr.shape[:2]
    assert not occupied[y-4:y+h+4,x-4:x+w+4].any(),key
    occupied[y-4:y+h+4,x-4:x+w+4]=1
    sheet[y-4:y+h+4,x-4:x+w+4]=np.pad(np.clip(arr,10,255),((4,4),(4,4),(0,0)),mode='edge')
    box[key]=(x+.5,y+.5,w-1,h-1)
def uv(key,s,t):
    x,y,w,h=box[key]
    return ((x+w*s)/1024,1-(y+h*t)/1024)

def paint():
    p,w,q,f=[read('paint/'+s+'.png') for s in ['paving','ashlar','quarry','forge']]
    # The boundary passes through stone centres. Three mortar trails cross
    # every side at symmetric parameters. A shared sample stitches any turn.
    x,y=coords(820,820)
    e=np.minimum.reduce([x,1-x,y,1-y])
    sin=np.sin
    s=x+.009*sin(10*y)*sin(3.14159*x)
    t=y+(.009*sin(5*x+2.4*y)-.006*sin(17*x+y*2))*np.minimum(1,e*7)
    t=t+.003*sin(52*x+7)*sin(y*13)
    im=np.empty((820,820,3),'f')
    for lo,hi,Y0,Y1 in [(0,.225,651,779),(.225,.5,776,1028),(.5,.775,271,532),(.775,1,536,651)]:
        y0=(t-lo)/(hi-lo)
        xx=115+1020*s
        if lo==0 or hi==1:
            alt=np.interp(s,[0,.225,.5,.775,1],[112,360,557,1018,1180])
            xx=alt+(xx-alt)*np.clip(np.minimum(y,1-y)*5,0,1)**1.4
        fill=sample(p,xx,Y0+y0*(Y1-Y0))
        if lo==0:im=fill
        else:im=mix(im,fill,(t-lo)*406+.5)
    edge=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    b=np.where(np.minimum(x,1-x)<np.minimum(y,1-y),y,x)
    b=np.minimum(b,1-b)
    xx=np.interp(b,[0,.225,.50],[112,360,557])
    lip=sample(p,xx,651+e*640)
    paving=warm(mix(im,lip,1-e*55))*.86+31
    pavement=paving.reshape(410,2,410,2,3).mean((1,3))
    border=(pavement[0]+pavement[0,::-1])*.5
    pavement[0]=pavement[-1]=pavement[:,0]=pavement[:,-1]=border
    put('road',4,4,pavement)
    wall=warm(crop(w,(0,1,1253,1252),414,440))
    x,y=coords(414,440)
    wall=mix(wall,black,np.maximum((y-.75)*4.8, (.018-np.minimum(x,1-x))*55))
    put('wall',422,4,wall)
    leak=warm(crop(q,(40,316,1040,620),176,220))
    x,y=coords(176,220)
    put('rain',844,4,mix(leak,black,.20+y*.22))
    # Inside the arch the lip is lost in ink against a lighter passage.
    tunnel=warm(crop(w,(55,402,1180,1050),176,212))
    x,y=coords(176,212)
    put('vault',844,232,mix(tunnel*.7+36,black,.18+np.abs(x-.53)*1.53))
    for i in range(2):
        a=[(1,272,1252,535),(2,789,1253,1035)][i]
        t=warm(crop(p,a,410,48))
        x,y=coords(410,48)
        t=mix(t*.96+24,black,np.maximum(.24-1.6*y,0))
        scar=warm(crop(q,([0,923][i],629,[1240,10][i],682),410,48))
        t=mix(t,np.maximum(scar[::-1]*1.06,t*.78+58),(y-.75)*4)
        put('step'+str(i),4,422+56*i,t)
        stone=warm(crop(w,[(0,366,1252,586),(1252,799,0,1007)][i],410,24))
        x,y=coords(410,24)
        put('rise'+str(i),4,534+i*32,mix(stone*.77+34,black,.04+.32*y**3))
    wood=warm(crop(q,(1,945,1251,1252),410,58))
    # Wrought bands bolted around the beam, painted into the timber trim.
    for i in [27,367]:
        wood[:,i:i+23]=warm(crop(f,(61,319,199,581),23,58))
    put('beam',4,598,wood)
    rock=warm(crop(q,(2,627,1251,939),410,158))
    put('rock',4,664,rock)
    x,y=coords(410,190)
    cliff=warm(crop(q,(0,316,1251,622),410,190))
    put('wet',4,830,mix(cliff*.94,black,.11+.58*y**4))
    vous=warm(crop(q,(0,0,1253,312),598,148))
    x,y=coords(598,148)
    vous=mix(vous*1.07+4,black,np.clip((np.abs((4*x)%1-.5)-.471)*22,0,.90))
    put('vous',422,452,vous*.91+5)
    # Rest stone and plinth. Light falls on the right half and dies on the front.
    x,y=coords(186,102)
    seat=warm(crop(p,(367,286,880,504),186,102))
    flare=np.exp(-((x-.84)**2*4+(y-.48)**2*3))
    put('seat',422,608,mix(seat*.96,np.minimum(seat*.88+[119,62,0],[255,227,170]),flare*.95))
    rim=warm(crop(q,(3,627,1143,940),186,68))
    x,y=coords(186,68)
    put('litrock',422,718,rim+(np.exp(-((x-.84)**2*5+y**2*2))*np.clip(rim[:,:,1]/120,.2,1))[...,None]*[81,42,11])
    x,y=coords(62,96)
    foot=warm(crop(q,(98,701,360,925),62,96))
    put('foot',616,608,mix(foot,black,.51*y+.06)+((1-x)**1.3*(1-y))[...,None]*[92,52,21])
    put('ticket',616,712,mix(crop(f,(415,865,833,1253),62,74),warm(crop(f,(415,865,833,1253),62,74)),.55))
    put('twine',422,794,np.tile(crop(f,(0,608,1184,678),124,8),(2,1,1))*.92)
    put('red',422,818,crop(f,(0,779,1252,854),124,20)*[.92,.72,.66])
    put('rope',554,794,mix(crop(f,(0,607,1253,678),124,44),warm(crop(f,(0,608,1253,678),124,44)),.63)*.81)
    metal=crop(f,(0,1,1252,294),334,89)
    put('iron',686,608,mix(metal,warm(metal),.54))
    put('rivet',686,705,warm(crop(f,(1,316,1253,583),334,69)))
    x,y=coords(334,76)
    fire=crop(f,(0,0,1253,296),334,76)
    put('fire',686,782,fire+((.45+.55*np.sin(4.4*x-1))*y**2)[...,None]*[111,54,9])
    x,y=coords(142,154)
    glass=crop(f,(0,866,415,1253),142,154)
    glass=mix(glass, [255,224,136],np.exp(-((x-.5)**2*34+(y-.57)**2*22))*.63)
    # Black leading follows four bowed meridians of the lantern.
    bar=warm(crop(f,(3,320,1244,575),154,12)).transpose(1,0,2)
    glass[:,:6]=bar[:,6:];glass[:,-6:]=bar[:,:6]
    put('glass',686,866,glass)
    x,y=coords(184,154)
    flint=warm(crop(f,(837,869,1251,1251),184,154))
    put('weight',836,866,mix(flint*1.23+66,black,np.clip(.035+y**1.48+.08*x,0,.93))[:,:132])
    put('glowFar',976,866,np.vstack([crop(metal,(0,0,277,89),44,44),crop(glass,(0,1,141,153),44,87),crop(metal,(45,35,256,87),44,23)]))
