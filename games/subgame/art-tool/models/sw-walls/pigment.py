"""Bake the brush paintings to modular trims. All light is in the sRGB JPEG."""
import bpy, numpy as np
from pathlib import Path
RECT={
    'a':(6,6,432,432),'b':(450,6,432,432),
    'rock':(6,450,432,438),'soil':(450,450,432,438),
    'beam':(6,900,432,118),'cap':(450,900,432,46),'sky':(450,956,432,62),
    'door':(894,6,124,372),'post':(894,390,124,428),
    'fa':(894,830,42,42),'fb':(944,830,42,42),
    'frock':(894,880,42,42),'fsoil':(944,880,42,42),
    'fcrown':(894,930,42,42),'fdoor':(994,830,24,72),
    'fpost':(994,910,24,62),'flow':(944,930,42,15),
    'fbeam':(944,953,42,19),'fsky':(894,980,60,14),
    'frocktop':(962,980,56,38),'fshade':(894,1002,60,16)
}
def uv(key,x,y):
    i,j,w,h=RECT[key]
    return ((i+0.5+(w-1)*x)/1024,(j+0.5+(h-1)*y)/1024)
def linear(a):
    return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a):
    return np.where(a<.0031308,a*12.92,1.055*np.maximum(a,0)**(1/2.4)-.055)
def read_image(name,raw=False):
    im=bpy.data.images.load(str(Path(name).resolve()),check_existing=False)
    if raw: im.colorspace_settings.name='Non-Color'
    w,h=im.size
    a=np.empty((h,w,4),np.float32)
    im.pixels.foreach_get(a.ravel())
    bpy.data.images.remove(im)
    return a[::-1].copy()
def write_image(name,a,quality=97):
    s=bpy.context.scene
    opts=s.render.image_settings
    opts.file_format='JPEG' if name.endswith('jpg') else 'PNG'
    opts.quality=quality
    opts.color_mode='RGB'
    w,h=a.shape[1],a.shape[0]
    im=bpy.data.images.new(name,width=w,height=h,alpha=True,float_buffer=True)
    data=np.ones((h,w,4),np.float32)
    data[:,:,:3]=a[::-1,:,:3]
    im.pixels.foreach_set(data.ravel())
    im.save_render(str(Path(name).resolve()),scene=s)
    bpy.data.images.remove(im)
def clip(a):return np.clip(a,0.,1.)
def mix(a,b,t):
    t=clip(t)
    return a+(b-a)*t
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.001)
    y=np.clip(y,0,im.shape[0]-1.001)
    i,j=np.int32(x),np.int32(y)
    return mix(mix(im[j,i],im[j,i+1],x-i),mix(im[j+1,i],im[j+1,i+1],x-i),y-j)
def bake():
    S=3
    paper=np.full((1024,1024,3),[148.,145.,140.])
    images={}
    def grid(key):
        i,j,w,h=RECT[key]
        v,u=np.mgrid[:h*S,:w*S]
        return (u+.5)/(w*S),(v+.5)/(h*S)
    def lay(key,a,heat=1,pad=6):
        i,j,w,h=RECT[key]
        val=a.reshape(h,S,w,S).mean(axis=(1,3))
        val=np.clip(val,78,193)
        images[key]=val
        rgb=val[...,None]+np.array([3,.0,-4.5])*heat
        paper[j-pad:j+h+pad,i-pad:i+w+pad]=np.pad(rgb,((pad,pad),(pad,pad),(0,0)),mode='edge')
        print(key,round(val.mean(),2),round(val.std(),1))
    def source(key):
        a=read_image('paint/quiet-'+key+'.png',True)[:,:,1]*255
        def brush(x,y):return sample(a,(a.shape[1]-1)*x,(a.shape[0]-1)*y)
        return brush
    wall,rock,soil,slab,wood=map(source,['wall','rock','soil','lintel','timber'])
    def ease(x):
        t=clip(x)
        return t*t*(3-2*t)
    def tiled(a,u,v,target=145,edgex=.098,edgey=.094):
        # Matched neutral return, with the wash still visible within the joint.
        x,y=np.minimum(u,1-u),np.minimum(v,1-v)
        # Crossing washes over the outermost band, turned back at the edge.
        # The border value wanders by less than four levels from the datum.
        sx=np.where(u<.5,u,u-1)
        sy=np.where(v<.5,v,v-1)
        dragged=wall(.47+.73*np.sin(5.2*sx)*.55,.32+.24*np.sin(5.7*sy))-152
        glint=rock(.49+.37*np.sin(6.283*sy),.38+.33*np.sin(6.283*sx))-158
        mark=dragged*.52+glint*.31
        falloff=.72+clip(mark*.071+.31)
        b=ease(x/(edgex*1.38*falloff))*ease(y/(edgey*1.44*falloff))
        through=mix(target+mark,a,.32+.68*b)
        return mix(target+3.55*np.tanh(mark*.28),through,ease(np.minimum(x,y)/.022))
    def glide(a,u,v,t=145):
        return mix(t,a,ease(np.minimum(u,1-u)*14))
    u,v=grid('a')
    # A few secondary glazes pulled from the exposed cliff and cut lintel.
    veil=rock(.08+u*.7,v)-158
    swath=slab(u*.58,.15+.70*v)-130
    a=145+(.98-.55*ease((.39-v)*5))*(wall(u,v)-152)+.41*veil+.061*swath
    a-=2*ease((v-.71)*4)
    lay('a',tiled(a,u,v))
    # The second wash keeps its own gravity. Turn just the fragment of ashlar.
    u,v=grid('b')
    v0=.06+.565*v
    b=145+1.08*(wall(1-u,v0)-152)+.33*(rock(1-u,.05+v*.85)-158)
    b+=.082*(slab(.63*(1-u),.24+.57*v)-130)
    block=wall(.88*(1-u),.585+1.08*v)
    b=mix(b,145+.95*(block-152)+.34*(rock(.28+.67*u,.05+v*.89)-157),ease((u-.445)*5)*ease((.395-v)*12))
    # Borrow the break and split light of the actual lintel, in two strokes.
    q=(v-.16)/.53
    x=(u-.14)/.69
    r=slab(x,1-q)
    cut=ease((.101-abs(x-(.657+q*.24)))*22)*ease(q*4)*ease((1-q)*6)
    b+=cut*(np.minimum(0,r-118)*.242+np.maximum(r-145,0)*.18)
    lay('b',tiled(b-2*ease((v-.72)*4),u,v))
    u,v=grid('rock')
    r=rock(u,v)
    a=149+(r-158)*1.14+.52*(wall(u*.91,.15+.44*v)-152)
    a+=.091*(slab(u*.62,.1+.74*v)-134)
    a+=5*ease((.33-v)*4)-6*ease((v-.71)*4)
    lay('rock',tiled(a,u,v,149,.11,.097))
    u,v=grid('soil')
    s=soil(u,v)
    a=144+(s-137)*(.56+.31*ease((u-.32)*7)*ease((.667-v)*7))+.46*(wall(1-u,v*.59)-152)
    a+=.23*(rock(.09+u*.63,.9-.7*v)-159)
    a=mix(a,144+.53*(wall(1-u,v*.48)-152)+.27*(rock(.86-u*.4,v)-156),
          ease((.54-u)*4)*ease((.6-v)*4)*.41)
    a+=.07*(slab(.61*u,.19+.56*v)-131)
    # A second, soft return through the wash is the bottom of the lip.
    # The buried flagstone belongs to the deep excavation only.
    strip=1-ease(abs(v-.735)/.061)
    a=mix(a,144+.86*(wall(.34+u*.4,.1+.5*v)-152),.79*strip)
    lay('soil',tiled(a-3*ease((v-.77)*4),u,v,144,.063,.047),1.65)
    u,v=grid('cap')
    # Coping and top plane. Separated by ten pixels of edge bleed.
    a=149+.42*(slab((u*3%1)*.61,v)-129)
    a+=.37*(wall(u,.61+.25*v)-152)
    # Separate the coping with a few rubbed vertical fractures.
    for f in [.257,.514,.748]:
        x=(u-f)*2.81+.82
        a=mix(a,151+.48*(slab(x,v)-130),ease((.064-abs(u-f))*60))
    lay('cap',glide(a,u,v),pad=5)
    u,v=grid('sky')
    a=163+.28*(slab(.62*(1-u),.19+v*.65)-139)
    a+=.49*(wall(u,.79+v*.13)-153)
    lay('sky',glide(a,u,v,145),pad=5)
    u,v=grid('beam')
    # Keep the cap of the gate neutral where the next wall sits.
    b=slab(u,(v-.238)/.665)
    a=145+1.28*(wall(1-u,.41+v*.21)-152)
    a=mix(a,149+(b-130)*.558,ease((v-.22)*65))
    a=mix(a,110+.19*(b-63),ease((v-.85)*15))
    a=glide(a,u,v)
    lay('beam',mix(145,a,ease(v*8)))
    u,v=grid('door')
    a=wood(u,v)
    # Slightly deeper ink in the iron, lighter on the blade of the planks.
    studs=np.maximum(ease((.042-abs(v-.206))*72),ease((.042-abs(v-.77))*72))
    plate=ease((.24-abs(u-.73)-3*abs(v-.454))*27)
    hoop=ease((.048-abs(np.hypot((u-.727),3*(v-.52))-.157))*50)
    a=143+.783*(a-119)-np.maximum.reduce([studs,plate,hoop])*14
    a-=11*ease((v-.91)*12)+15*ease((.045-v)*24)
    lay('door',a,1.1)
    u,v=grid('post')
    # Dark side at right doubles as the shaded stone of the doorway.
    p=rock(.04+.38*u,.95*v)
    a=140+(p-158)*1.07+.83*(wall(.412*u,v)-152)
    a+=.19*(slab(.04+.53*u,.14+.71*v)-135)
    old=slab(.15+u*.37,(v-.792)*6.25)
    a=mix(a,141+.445*(old-132),ease((v-.788)*130)*ease((.962-v)*70))
    a-=10*ease((v-.93)*17)
    a+=12*ease((.11-u)*22)-17*ease((u-.735)*7)
    a-=16*ease((.116-v)*15)
    lay('post',mix(137,a,ease(np.minimum(v,1-v)*29)))
    def mini(k,u,v):
        a=images[k]
        return sample(a,u*(a.shape[1]-1),v*(a.shape[0]-1))
    for key in ['a','b','rock','soil','door','post','beam','sky']:
        u,v=grid('f'+key)
        lay('f'+key,mini(key,u,v),1.65 if key=='soil' else 1,4)
    for key in ['fcrown','flow']:
        u,v=grid(key)
        h=.106 if key=='fcrown' else .255
        a=mini('a',1-u,.825*(1-v)/(1-h)) if key=='fcrown' else mini('a',u,.73+.27*(v-h)/(1-h))
        lay(key,np.where(v<h,mini('cap',u,v/h),a),pad=4)
    u,v=grid('fshade')
    lay('fshade',mini('post',.76+.24*v,.15+u*.59),pad=4)
    u,v=grid('frocktop')
    lay('frocktop',mini('rock',u,.7*v)+2,pad=4)
    write_image('tmp/ink.jpg',linear(paper/255),98)
