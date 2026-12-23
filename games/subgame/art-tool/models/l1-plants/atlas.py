"""Bake the painted material studies into a single padded, opaque UV atlas.
Coordinates in this file are top-down. Geometry uses v=0 at the root.
"""
import numpy as np
from pathlib import Path
from math import pi
root=Path(__file__).resolve().parent
size=512
patch={
 'daisy':(0,0,92,100),'gold':(92,0,92,100),'blue':(184,0,92,100),
 'head':(276,0,116,100),'ruffle':(392,0,120,100),
 'pink':(0,100,134,134),'ivory':(134,100,134,134),'moss':(268,100,144,134),
 'sun':(412,100,100,80),'wood':(412,180,100,54),
 'hay':(0,234,308,152),'fern':(308,234,108,210),'ear':(416,234,60,168),
 'rush':(476,234,36,168),'stem':(416,402,32,110),'cane':(448,402,32,110),'bark':(480,402,32,110),
 'grass':(0,386,44,126),'glow':(44,386,44,126),'shade':(88,386,44,126),
 'leaf':(132,386,68,126),'mint':(200,386,64,126),'dry':(264,386,44,126),
 'shadowleaf':(308,444,108,68)
}
pad=5
def uv(k,u,v):
    x,y,w,h=patch[k]
    return ((x+pad+u*(w-2*pad))/512,1-(y+pad+(1-v)*(h-2*pad))/512)

def read(k):
    import bpy
    im=bpy.data.images.load(str(root/'paint'/(k+'.png')))
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    b=np.empty(4*w*h,'f')
    im.pixels.foreach_get(b)
    bpy.data.images.remove(im)
    return b.reshape(h,w,4)[::-1,:,:3]*255

def sample(a,x,y):
    # Bilinear lookup in the source painting
    x,y=np.broadcast_arrays(np.clip(x,0,a.shape[1]-1.001),np.clip(y,0,a.shape[0]-1.001))
    i=x.astype(int); j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)

def ch(a):return np.asarray(a)[...,None]
def sat(x):return np.clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def mix(a,b,t):return a*(1-ch(t))+b*ch(t)
def plant(c,v):
    return mix(np.array([129,179,72]),c,smooth((v-.016)*4.38))
def palette(c,mul,bias):
    return c*np.array(mul)+np.array(bias)

def radial(src,x,y,cx,cy,r,edge=True):
    # Extend the last painted texel out along each ray. This allows the
    # serrations to be cut by geometry with no black fringe or alpha test.
    a=np.arctan2(y,x)
    d=np.hypot(x,y)
    if edge:
        t=np.arange(1440)*2*pi/1440
        rs=np.arange(int(r*1.17))
        p=sample(src,cx+rs*np.cos(t[:,None]),cy-rs*np.sin(t[:,None]))
        mask=p.max(axis=2)<51
        length=np.where(mask.any(1),mask.argmax(1),r)
        length=np.minimum(r*1.07,length-4)
        length=np.maximum(length,r*.62)
        length=sum(np.roll(length,i) for i in range(-3,4))/7
        bound=length[np.rint(a*(1440/(2*pi))).astype(int)%1440]
        dist=np.minimum(bound,np.minimum(d,1)*r + smooth((d-.57)/.43)*(bound-r))
    else:dist=r*np.minimum(d,1)
    return sample(src,cx+np.cos(a)*dist,cy-np.sin(a)*dist)

def bake():
    import bpy
    f=read('flowers')
    l=read('leaves')
    h=read('straw')
    out=np.zeros((size,size,3),'f')
    radialinfo={'daisy':(206,205,205),'gold':(625,204,201),'blue':(1045,201,197),
                'head':(204,1025,199),'pink':(208,608,201),'ivory':(625,607,204),
                'moss':(1041,1027,192),'sun':(1044,613,194)}
    # Fill the small dark gaps between the painted fern teeth with a
    # shaded version of the lobe above. The gaps stay dark in the folds.
    fern=l[:,355:757,:].copy()
    fern[:970,:24]=0
    fern[:555,371:]=0
    fern[:300,330:]=0
    dark=fern.max(axis=2)<48
    for i in (8,16,30,42,65,83,100,140):
        q=np.roll(fern,i,axis=0)
        m=dark&(q.max(axis=2)>65)
        fern[m]=q[m]*[.43,.56,.52]+[8,16,8]
        dark[m]=False
    fern[dark]=[57,89,36]
    for k,(ix,iy,w,ht) in patch.items():
        sc=size//512
        # Four sub-samples, at final texel size.
        yy,xx=np.mgrid[0:ht*sc*2,0:w*sc*2]
        u=sat(((xx+.5)/(2*sc)-pad)/(w-2*pad))
        v=1-sat(((yy+.5)/(2*sc)-pad)/(ht-2*pad))
        x,y=2*u-1,2*v-1
        r=np.hypot(x,y)
        if k in radialinfo:
            if k in ('pink','ivory'):
                d=np.interp(r,[0,.546,.805,1],[0,.574,.883,1])
                rate=d/np.maximum(r,.00001)
                c=radial(f,x*rate,y*rate,*radialinfo[k])
            else:
                c=radial(f,x,y,*radialinfo[k])
            if k=='blue':
                c=palette(c,[.79,1.06,.97],[7,18,3])
            if k=='gold':c=palette(c,[.965,.96,.98],[7,6,9])
            if k=='moss':
                c=palette(c,[.88,.93,.82],[15,18,16])
                c*=ch(.49+.58*smooth((r-.25)*2)-.125*x+.055*y)
                c=mix(c,np.array([123,164,63]),smooth((r-.94)*16))
            if k=='head':c*=ch(1-.48*smooth((r-.60)*2.5))
            if k=='pink': c=palette(c,[1.015,.96,.836],[10,6,7])
            if k in ('ivory','pink'):
                low=smooth((r-.761)/.201)
                c=mix(c,np.array([175,41,55] if k=='pink' else [201,133,64]),low*.73)
                c*=ch(1-.401*low)
        elif k=='ruffle':
            # Map the complete scallop onto a fan of quads.
            py=1215-379*v
            half=np.interp(py,[836,870,930,995,1050,1110,1160,1215],[51,116,177,201,200,175,135,53])
            px=620+x*half
            c=sample(f,px,py)
            c=mix(c,sample(f,620+(px-620)*.81,py+14),smooth((55-c.max(2))*.08))
            c*=ch(.62+.44*smooth(v))
            c=mix(c,np.array([212,226,107]),.76*smooth((v-.88)*8.4))
        elif k in ('leaf','mint','grass','glow','shade','dry'):
            if k in ('leaf','mint'):
                py=1210-1180*v
                px=np.interp(py,[0,300,600,900,1210],[276,286,277,263,267])
                wid=np.interp(py,[30,185,320,590,810,955,1075,1210],[8,65,93,103,89,76,50,12])
            elif k=='dry':
                py=1240-1200*v
                px=np.interp(py,[40,326,850,1240],[1183,1174,1173,1171])
                wid=np.interp(py,[40,240,469,882,1240],[9,51,73,65,37])
            else:
                py=1210-1170*v
                px=np.interp(py,[40,330,881,1210],[88,79,77,84])
                wid=np.interp(py,[40,175,310,450,774,980,1210],[6,35,58,69,62,45,16])
            c=sample(l,px+wid*x,py)
            if k=='dry':
                c=plant(palette(c,[.97,.96,.88],[4,3,12])*ch(.79+.22*v),v)
            else:
                mul,bias={'grass':([.77,.94,.79],[10,13,29]),'glow':([.85,.93,.83],[13,16,33]),
                    'shade':([.48,.78,.72],[8,16,33]),'leaf':([.62,.86,.82],[13,18,28]),
                    'mint':([.79,.97,.72],[17,15,26])}[k]
                c=palette(c,mul,bias)
                c*=ch((.72+.33*smooth((v-.1)*1.79))*(1-.18*x*x-.10*x))
                c=mix(c,np.array([234,239,133]),.36*smooth((v-.86)/.14))
                c=plant(c,v) if k not in ('leaf','mint') else mix(np.array([127,179,74]),c,smooth(v*4))
        elif k=='fern':
            py=np.interp(v,[0,.256,.312,.466,.518,.681,.765,1],[1239,1027,968,833,782,640,565,281])
            wid=np.interp(v,[0,.256,.312,.466,.518,.681,.765,1],[227,258,214,174,171,162,177,214])
            c=sample(fern,201+x*wid,py)
            c=palette(c,[.81,.93,.72],[12,12,26])*ch(.56+.46*smooth(v*1.9))
        elif k=='ear':
            py=1241-1216*v
            center=np.interp(py,[0,200,500,800,1000,1241],[841,831,834,841,848,839])
            wid=np.interp(py,[25,90,158,244,476,840,1030,1100,1220,1241],[4,35,58,71,84,88,79,68,17,10])
            c=palette(sample(l,center+x*wid*.91,py),[.98,.96,.82],[2,6,14])
            c*=ch(1-.12*x*x)
        elif k=='rush':
            c=sample(l,1016+54*x,1189-1093*v)
            c=palette(c,[.79,.77,.73],[18,9,8])*ch(.72+.32*smooth(v*1.9))
        elif k=='hay':
            py=1020-1017*v+22*np.sin(6*pi*u)*np.sin(pi*v)
            # wrap on the rear axis, in the darkest part of a tuft
            s=(u+.04)%1
            c=sample(h,1535*(.07+.93*s),py)
            c=mix(c,sample(h,1535*(s-.93)*.93,py),smooth((s-.93)/.07))
            c=palette(c,[.95,.96,.86],[6,7,16])
            c=mix(c,sample(h,1535*(.045+.899*s),830-286*v+47*np.cos(14*pi*u)),.43*smooth((.24-v)*5.8))
            c+=ch(smooth((.51-v)*2.1))*np.array([16,36,13])
            c*=ch(.88+.12*np.cos(2*pi*(u-.39))+.03*y)
            c*=ch(1-.24*smooth((v-.93)*14))
        elif k=='shadowleaf':
            c=sample(l,272+x*(67+23*np.sin(pi*v)),955-688*v)
            c=palette(c,[.64,.79,.73],[8,15,25])*ch(.65+.38*v-.174*x*x)
        elif k=='wood':
            rho=r+.028*np.sin(8*x+7*y)+.013*np.sin(13*y-8*x)
            c=mix(np.array([163,83,38]),np.array([235,165,92]),.48+.32*np.cos(22*rho)+.2*y)
            c*=ch(1-.48*smooth((r-.79)*5))
        elif k=='bark':
            a=pi*2*u+.09*np.sin(6*v)
            grain=.46+.26*np.cos(a-2.3)+.12*np.sin(8*a+v)+.06*np.sin(11*a-2*v)+.06*np.cos(15*a+v)
            c=mix(np.array([76,33,23]),np.array([225,140,67]),grain)
            c*=ch(.66+.35*smooth(v*1.75))
        elif k in ('stem','cane'):
            c=sample(l,1170+39*x,1180-897*v) if k=='cane' else sample(l,82+39*x,930-541*v)
            c*=ch(.81+.2*np.cos(x*3+1))
            if k=='stem':c=palette(c,[.81,.87,.84],[4,4,23])
            c=plant(c,v)
        else:raise KeyError(k)
        if k in ("grass","glow","shade","ear","mint","leaf","dry"):
            c=mix(c,c[:,c.shape[1]//2,None,:],smooth((58-c.max(2))*.06))
        out[iy*sc:(iy+ht)*sc,ix*sc:(ix+w)*sc]=c.reshape(ht*sc,2,w*sc,2,3).mean((1,3))
    raw=np.ones((size,size,4),'f')
    raw[:,:,:3]=sat(out[::-1]/255)
    im=bpy.data.images.new('Valley',size,size,alpha=False,float_buffer=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(raw.ravel())
    im.update()
    scene=bpy.context.scene
    scene.view_settings.view_transform='Raw'
    settings=scene.render.image_settings
    settings.file_format='JPEG'
    settings.color_mode='RGB'
    settings.quality=98
    im.save_render(str(root/'tmp'/'atlas.jpg'),scene=scene)
    bpy.data.images.remove(im)
    scene.view_settings.view_transform='Standard'
