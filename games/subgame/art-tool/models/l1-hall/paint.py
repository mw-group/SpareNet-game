# Atlas design. All coordinates in this file refer to the upper left pixel.
import numpy as np
def readpic(p):
    im=bpy.data.images.load(os.path.abspath(p+'.png'))
    w,h=im.size[:]
    a=np.empty(w*h*4,'f');im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def writepic(p,a):
    h,w=a.shape[:2]
    im=bpy.data.images.new(p,w,h,alpha=False,float_buffer=True)
    b=np.ones((h,w,4),'f'); r=np.clip(a[::-1,:,:3]/255,0,1)
    b[:,:,:3]=np.where(r<=.04045,r/12.92,((r+.055)/1.055)**2.4)
    im.pixels.foreach_set(b.ravel());im.update()
    jpg=p.endswith('.jpg')
    sc.render.image_settings.file_format='JPEG' if jpg else 'PNG'
    sc.render.image_settings.quality=97
    im.save_render(os.path.abspath(p),scene=sc)
    bpy.data.images.remove(im)
    sc.render.image_settings.file_format='PNG'
def clamp(t):return np.clip(t,0,1)
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def mul(a,t):return a*np.asarray(t)[...,None]
def mirror(t):return 1-abs(t%2-1)
def decay(t):return np.exp(-np.maximum(0,t))
def get(A,x,y):
    x=np.clip(x,0,A.shape[1]-1.001);y=np.clip(y,0,A.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(A[j,i],A[j,i+1],x-i),mix(A[j+1,i],A[j+1,i+1],x-i),y-j)
def crop(a,b,c,d,e,u,v):return get(a,b+(d-b)*clamp(u),c+(e-c)*clamp(v))
TILES={}
atlas=np.zeros((1024,1024,3),'f')
def tile(key,x,y,w,h,fn):
    # 5 px dilation per edge. Sample down from 2x.
    X,Y=x+5,y+5; W,H=w-10,h-10
    TILES[key]=(X,Y,W,H)
    if fn is None:return
    v,u=np.mgrid[:2*H,:2*W].astype('f')+.5
    a=fn(u/(2*W),v/(2*H))
    t=a.reshape(H,2,W,2,3).mean(axis=(1,3))
    atlas[y:y+h,x:x+w]=np.pad(t,((5,5),(5,5),(0,0)),mode='edge')
def uv(k,u,v):
    x,y,w,h=TILES[k]
    return x+u*w,y+v*h
S,J,Q,R=map(readpic,('refs/surfaces','refs/joinery','quarry','relics'))
def rock(u,v,m=0):
    # Desaturate the terracotta bounce, cool darks, preserve buttery edges.
    b=crop(Q,1+627*m,1,625+627*m,625,u,v)
    return b*[.843,.87,.94]+[4,8,13]
def wall(u,v):
    c=rock(u,v)
    mo=rock(u,v,1)
    mask=clamp((v-.69)*12+.5*np.sin(7*u))
    mask=np.maximum(mask,clamp((.16-u)*9)*clamp((v-.2)*4))
    # transitions along the joints
    mask=np.where((v>.665)&(v<.828),1.,np.where(v>=.83,1.,np.where((u<.18)&(v>.336),1.,0.)))
    mask=np.where((v>=.5)&(u<.364),1,mask)
    c=mix(c,mo,mask)
    return mul(c,1.01-.46*decay(v*15)-.34*decay((1-v)*11)-.14*decay(u*11)-.16*decay((1-u)*13)+.032*np.sin(11*u+v*4))
tile('wall',0,0,448,464,wall)
def paver(u,v):return crop(Q,1,628,625,1252,u,v)*[.887,.93,1.045]+[5,6,10]
def meadow(u,v):
    a=crop(Q,629,630,1251,1251,u,v)
    return a*[.81,.978,.77]+[1,1,29]
tile('pave',448,0,288,288,paver)
# Both faces of the hall roof share the space once used by the turf.
tile('moss',736,0,288,184,meadow)
def ceiling(u,v):
    # Half-width, from the stonework to the middle of the bay. Lay the
    # planks across the beams, sampling the same grain as the cabinet.
    joints=np.array([0,.085,.191,.281,.393,.475,.553,.659,.752,.837,.928,1])
    i=np.searchsorted(joints,u)-1
    t=(u-joints[i])/(joints[i+1]-joints[i])
    t+=.015*np.sin(7*v+13*i)+.008*np.cos(14*v+2*i)
    x=.627+.097*np.sin(21*i)+(.365*v-.183)*np.where(i%3,1,-1)
    x=np.where(i==2,.115+.412*v,x)
    y=.50+(t-.5)*.677+.086*np.sin(6*x+i)
    wood=crop(S,628,984,1251,1108,x,y)
    wood=np.where((i%3==1)[...,None],crop(S,628,630,1251,740,1-x,y),wood)
    c=wood*[.733,.784,.912]+[8,6,11]
    c=mul(c,1+.09*np.sin(4.37*i)+.066*np.cos(7.41*i+v*2))
    # Warm bounced light, occlusion around each beam, a chipped catchlight
    # on the board edges, and the occasional recessed wooden peg.
    c=mul(c,1.03-.52*decay(7*v)-.45*decay(u*13)-.14*decay(v*38))
    c=mul(c,1-.62*decay(25*np.minimum(t,1-t))+.28*decay(abs(t-.074)*21)-.15*t)
    r=np.hypot((t-.38-.12*np.sin(i*3))*.267,v-.104-.011*np.cos(2.6*i))
    return mul(c,1-.53*decay(126*(r-.013))+.28*decay(161*abs(r-.022)))
tile('ceiling',736,184,288,104,ceiling)
def ledge(u,v):
    c=rock(u,(.01+.98*v)/6)
    return mul(c*[1.06,1.054,1.02]+[6,5,4],1.09-.21*v-.24*decay((1-v)*11)+.115*decay(abs(v-.14)*14))
def tread(u,v):
    return mul(paver(u,.04+v*.36),1.05-.36*decay(v*6))
def shoe(u,v):
    b=crop(S,2,628,625,831,u,v)*[.92,.952,1.06]+[3,6,9]
    return mul(b,.99-.24*decay(v*12)-.28*decay((1-v)*7))
tile('cap',448,288,400,60,ledge)
tile('foot',448,348,400,70,shoe)
tile('shade',448,418,400,46,lambda u,v:mul(rock(u,(v+1)/6),.39+.34*v))
def ivytex(u,v):
    c=crop(J,1280,54,1714,262,u,mirror(v*3.95))
    d=crop(J,1321,49,1697,231,mirror(u*1.4+.42),mirror(v*5.31+.18))
    c=mix(d,c,clamp((c[:,:,1]-31)/21))
    return mul(c*[.95,.962,.84]+[6,8,17],.77+.23*np.sin(v*3.34)-.24*decay(np.minimum(1-u,u)*14))
tile('ivy',848,288,176,176,ivytex)
def lime(u,v):
    a=crop(S,628,2,1250,625,u,v)
    return a*[.899,.915,.88]+[23,17,29]
def rendercoat(u,v):
    col=mix(lime(u,v),np.array([249,187,105]),.36)
    return mul(col,1.033-.43*decay(v*7)-.265*decay((1-v)*11)-.085*np.cos(2*pi*u)+.025*np.sin(8*u+v*4))+[4,1,5]
tile('plaster',0,464,304,352,rendercoat)
def flag(u,v):
    # unwrap fringe to a rectangular chart; tip drape is in the model
    x=94+359*u
    h=803+153*(1-abs(2*u-1))
    y=np.where(v<.7,31+616*v/.7,647+(v-.7)*(h-647)/.3)
    c=get(R,x,y)
    return c*[.98,1.02,1.062]+[3,4,6]
tile('flag',304,464,152,352,flag)
tile('post',456,464,208,144,lambda u,v:crop(R,574,30,960,272,u,v)*[1,.994,1.09]+[0,1,7])
def mail(u,v):
    x=np.interp(u,[0,1/3,2/3,1],[1065,1199,1335,1472])
    y=np.interp(v,[0,1/3,2/3,1],[510,639,766,903])
    return get(R,x,y)*[1,.975,.996]+[5,4,8]
tile('mail',456,608,208,208,mail)
def plank(u,v):
    c=crop(R,1038,23,1508,437,u,v)
    col=mul(c*[.87,.988,1.08]+[6,7,11],.99-.4*decay(v*9)-.4*decay((1-v)*10)-.365*decay(np.minimum(u,1-u)*15))
    for t in [.162]:
        col=mul(col,1-.38*decay(abs(v-t-.011)*56))
    return col
tile('boards',664,464,168,352,plank)
def entry(u,v,gold):
    col=crop(J,32,36,580,804,u,v)
    # recolour just the painted panels
    m=clamp((col[:,:,2]-col[:,:,0]+3)/21)
    a=col[:,:,[2,1,0]]*[1.47,1.21,1.04]+[49,10,1] if gold else col*[1.03,.924,1.1]+[9,3,12]
    return mix(col+[5,4,8],a,m)
for i in range(2):tile('door'+str(i),832+i*96,464,96,176,lambda u,v:entry(u,v,i))
tile('sash',832,640,192,104,lambda u,v:crop(J,621,90,1197,449,u,v)+[5,4,8])
tile('horn',832,744,72,72,lambda u,v:crop(R,607,298,894,586,u,v)+[3,3,4])
def brass(u,v):
    c=crop(J,229,419,375,439,u,v*.56)
    return mul(c,.887+.081*np.sin(u*6)+.155*np.cos(v*8))
def strap(u,v):
    c=mul(lime(u,v),.645+.345*decay(v*5)+.38*decay(abs(v-.14)*17)-.22*v)*[1.0,.82,.547]
    for x in (.076,.5,.924):
        r=np.hypot((u-x)*9.92,(v-.51))
        stud=mul(c,1.41-.68*v+.087*np.sin(4*u))
        c=mix(mul(c,1-.66*decay((r-.22)*18)),stud,clamp((.239-r)*36))
    return c
tile('band',904,744,120,40,strap)
tile('gold',904,784,120,32,brass)
def paintstripe(u,v,red):
    col=rock(u,.166+.333*v)
    wash=lime(u,v)
    b=mix(col,wash,.73)
    c=b*[.853,.339,.371]+[2,2,6] if red else b*[.74,.85,.97]+[68,58,65]
    return mul(c,.992+.078*np.sin(u*6.28-1.58)-.067*decay(v*14))
for i in (0,1):tile('stripe'+str(i),0,816+i*104,144,104,lambda u,v:paintstripe(u,v,i))
def canvas(u,v):
    c=lime(u,v)*[.465,.68,.837]+[138,84,66]
    c=mul(c,1-.165*u-.14*decay((1-u)*9)-.119*decay(u*17)+.073*np.cos(5*u-1.91))
    for d,t in [(u-.044,v),(u-.946,v),(v*3.3-.128,u),(v*3.3-1.146,u),(v*3.3-2.181,u),(v*3.3-3.17,u)]:
        c=mul(c,1-.36*decay(abs(d-.022)*15))
        bar=mul(lime(u,v)*[.684,.512,.344],.75+.55*decay(abs(d+.015)*60))
        c=mix(c,bar,clamp(1.51-33*abs(d)))
        c=mul(c,1-.285*clamp(1-105*abs(d-.072))*(np.sin(t*137)>-.4))
    return c
tile('canvas',144,816,136,208,canvas)
def fern(u,v):
    c=crop(R,515,600,978,946,u,v)
    b=ivytex(u,v)*.74
    return mix(b,c*[.782,.952,1]+[2,2,14],clamp((c[:,:,1]-30)/26))
tile('fern',280,816,176,128,fern)
tile('walk',280,944,176,80,tread)
def shingle(u,v,blue):
    b=crop(S,123 if blue else 189,4,536 if blue else 406,410 if not blue else 310,u,v)
    col=b*[.431,.837,1.193]+[1,13,20] if blue else b*[1.21,.973,.48]+[14,5,1]
    col=mul(col,.96+.075*np.cos(6.28*u-2.65)+.04*np.sin(11*u+v*7))
    if blue:return col
    # Preserve the brushwork and scalloped edges while keying the two
    # principal planes of fired clay to #9a4526 and #c9603c in sRGB.
    level=np.minimum(col,255)@[.37,.51,.12]
    stops=[19,40,85,136,166,192]
    paint=np.array([[54,24,24],[84,35,24],[154,69,38],[201,96,60],
                    [230,130,78],[248,172,110]])
    return np.stack([np.interp(level,stops,p) for p in paint.T],axis=2)
tile('clay',456,816,208,120,lambda u,v:shingle(u,v,0))
tile('slate',456,936,208,88,lambda u,v:shingle(u,v,1))
def oak(u,v,kind):
    c=crop(S,628,744 if not kind else 986,1251,858 if not kind else 1105,u,v)
    return (c*[.898,.916,.96]+[5,4,10])*(1 if not kind else .637)
tile('oak',664,816,136,42,lambda u,v:oak(u,v,0))
tile('deep',664,858,136,42,lambda u,v:oak(u,v,1))
def recess(u,v):
    b=rock(u,v)
    return mul(b*[.94,.91,.917]+[3,2,5],.85-.41*decay(v*4)-.31*decay(np.minimum(u,1-u)*9))
tile('well',664,900,136,124,recess)
atlas=np.clip(atlas,0,255)
