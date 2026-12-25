"""Bespoke cylindrical unwrap and colour bake. All chart dimensions are in texels."""
import numpy as np, bpy,os
from math import pi
import model,bake
box={}
def put(name,x,y,w,h,rot=False):
    box[name]=x,y,w,h,rot
put('head',5,5,833,345)
for j,s in enumerate(('-1','1')):
    put('ear'+s,847,5+j*145,172,136)
    put('curl'+s,847+j*91,295,81,55)
put('apron',5,359,604,250)
put('shirt',618,359,401,250)
for j,n in enumerate('LR'):
    put('arm'+n,5+304*j,618,295,165,True)
    put('boot'+n,613+207*j,618,198,165)
put('iron',5,792,334,74,True)
put('tie',348,792,192,74)
put('cap',549,792,113,74)
put('jaw',671,792,348,74)
for j,n in enumerate('LR'):
    s=['-1','1'][j]
    x=5+512*j
    put('hand'+n,x,875,119,78)
    put('tail'+s,x+128,875,104,144)
    put('thumb'+n,x+241,875,52,78)
    put('under'+n,x+302,875,109,52)
    put('sole'+n,x+420,875,82,52)
    put('grip'+s,x+302,936,74,83)
    for i,k in enumerate([0,61,241,385]):
        put('digit'+n+str(i),x+k,962 if i!=3 else 936,52 if i!=3 else 53,57 if i!=3 else 83)
put('edge',452,936,53,83)
def unwrap(o):
    me=o.data
    d=me.uv_layers.active.data
    for p,f in zip(me.polygons,me.attributes['cloth'].data):
        tag=model.tags[f.value]
        x,y,w,h,rot=box[tag]
        for i in p.loop_indices:
            a,b=d[i].uv[:]
            if tag.startswith('arm'):b/=.822
            if tag=='head':b/=.938
            if tag=='tie':b/=.64
            if rot:a,b=b,a
            d[i].uv=((x+w*a)/1024,1-(y+h*b)/1024)
    me.update()
def loadim(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    raw=np.empty(w*h*4,dtype=np.float32)
    im.pixels.foreach_get(raw)
    bpy.data.images.remove(im)
    return raw.reshape(h,w,4)[::-1,:,:3]*255.
def smooth(a,b,x):
    f=np.clip((x-a)/(b-a),0,1)
    return f*f*(3-2*f)
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def mul(a,f):return a*f[:,None]
def g(a,b,x):return np.exp(-((x-a)/b)**2)
def sample(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.001)
    y=np.clip(y,0,img.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(img[j,i],img[j,i+1],x-i),mix(img[j+1,i],img[j+1,i+1],x-i),y-j)
def B(x,y):return sample(costume,x,y)
def H(x,y):return sample(portrait,x,y)
def tone(c,a):
    return c+a[:,None]*[1.04,1,.84]
def skin_turn(xx,d,k):
    # Wrap the blush and crow's feet around the cheekbone. Neither the ear
    # nor the portrait's hair should be sampled by the cheek or the jaw.
    t=smooth(583,737,d)
    hd=d-t*(11+16*smooth(.7,3.5,k))
    screen=505+xx-6*g(450,85,d)
    boundR=np.interp(hd,[320,400,440,476,515,551,590,614,643,663,690,715],[699,699,704,711,718,716,709,697,679,651,603,561])
    boundL=np.interp(hd,[320,400,440,476,515,551,590,614,643,663,690,715],[292,287,288,283,280,282,294,302,326,344,372,418])
    def easeout(s,lim):
        a=np.maximum(0,s-lim+26)
        return s-a+26*(1-np.exp(-a/26))
    X=-easeout(-easeout(screen,boundR),-boundL)
    fg=H(X,hd)
    # cheek turn from a separate profile painting
    w=smooth(4.1,6.65,k)
    sy=hd+12+21*w
    xlow=np.interp(sy,[355,419,465,492,514,550,585,625,670,728],[1450,1421,1412,1427,1447,1455,1440,1400,1399,1390])
    xhi=np.interp(sy,[355,400,445,479,516,550,583,613,667,733],[1480,1490,1490,1521,1553,1542,1509,1542,1571,1587])
    at=mix1(.08+(k-4.4)/2.54,(k-2.84)/3.88,smooth(584,661,d))
    sx=xhi-(xhi-xlow)*np.clip(at,0,1)
    side=H(sx,sy)
    # Fade the very ends of the smile lines into cheek colour.
    side=mix(side,np.array([235.,146.,95.]),.50*g(448,34,d)*smooth(4.8,5.68,k))
    # Continue the rose-gold halftone behind the lock without sampling
    # the old painted ear. A little profile grain, then the reflected light.
    roll=H(1532-38*(k-5.0)+.11*(d-550),610+(d-555)*.53)
    base=mix(roll,np.array([229.,143.,91.]),.59)
    base=tone(base,-12*smooth(5.6,8.25,k)+6*g(514,52,d))
    side=mix(side,base,smooth(5.54,6.52,k))
    # Keep her original peaty thumbprint right to its ragged edge.
    a=mix1(4.46,2.48,smooth(580,681,d))
    a+=.62*g(551,38,d)*(xx>0)
    b=mix1(5.48,4.64,smooth(595,715,d))
    b+=.36*g(551,38,d)*(xx>0)
    c=mix(fg,side,smooth(a,b,k))
    c=mul(c,1-.056*smooth(4.5,6.89,k)-.08*smooth(6.95,8.72,k))
    # Shape the actual underside of the jaw. The colour break belongs to
    # a turning plane, unlike the vertical boundary behind the earlobe.
    edge=np.interp(k,[0,1,2,3,4,5,6,7,8,9],[733,730,725,716,708,697,676,663,647,672])
    q=d-edge
    low=H(1568-25*k+q*.13,715+np.sin(k*1.3)*6+q*.14)
    shadow=mix(low,np.array([151.,76.,43.]),.86)
    shadow=tone(shadow,6*g(48,29,q)+8*g(.4,2.3,k)-8*smooth(5.4,8.3,k))
    # A diffuse reflected fill along the jaw avoids stretching the
    # edge of the cheek painting as it turns under the chin.
    grain=H(1470+18*(5-k)+11*np.sin(d*.021),623+14*np.sin(k*3.7)+.45*(d-649))
    fill=mix(grain,np.array([226.,142.,93.]),.78)
    fill=mul(fill,1.-.102*smooth(4,6.9,k)-.074*smooth(6.95,8.4,k))
    c=mix(c,fill,smooth(587,655,d)*smooth(2.46,4.03,k)*.65)
    c=mix(c,shadow,smooth(-43,51,q))
    c=tone(c,3*g(-35,18,q)-10*g(29,26,q))
    c=c*[.97,.985,1.09]+[0,0,8]
    return c

def auburn(across,along,bright):
    # Follow each lock with tapered filaments. The darker reflected side
    # has a lower chroma, the highlights are cinnamon rather than white.
    q=across
    p=along
    t=q+.052*np.sin(4*p+q*3)+.035*np.cos(7*p+2*q)
    ridges=(6*np.sin(13*t+2*p)+5*np.sin(30*t-3*p)+4*np.sin(55*t+p))
    silk=g(.32,.08,t)*12+g(-.46,.06,t)*16+g(.53,.035,t)*12
    a=.86*g(-.15,.68,t)+.24*g(.52,.29,t)
    light=10+26*a+(66*a+silk)*bright+ridges*(.5+.46*bright)
    light-=15*g(.93,.13,abs(q))
    light+=bright*(17*g(-.41,.056,q+.08*np.sin(p*8))+12*g(.36,.067,q-.11*np.cos(p*5))
                  +13*g(.06,.032,q+.12*np.sin(p*7))-13*g(-.24,.04,q-.045*np.cos(p*4)))
    return np.array([47.,15.,12.])+light[:,None]*[1.05,.58,.39]

def wisps(c,k,d,xx):
    s=np.sign(xx)
    # Two separate, overlapping S curves. Finish each one in soft contact
    # with the cheek, well above the swell of the jaw.
    flow=6.28-.47*smooth(429,352,d)+.087*np.sin((d-456)*.042)+.04*s
    flow-=.117*g(534,22,d)
    flow+=.139*g(568,17,d)
    for j in (1,0):
        end=576+4*s-43*j
        mid=flow+j*(.48+.069*np.sin(.06*d))-.021*j*g(516,25,d)
        wide=(.276-.079*j)+(.22-.094*j)*smooth(487,390,d)
        wide*=1-.29*smooth(494,end,d)
        a=(k-mid)/wide
        r=np.hypot(a,np.maximum(0,d-end+12)/12)
        rim=smooth(1.19,.82,r)
        root=smooth(371,426,d)
        c=mul(c,1-.23*root*smooth(2.19,.86,np.hypot((a-.19),np.maximum(0,d-end+4)/16)))
        tone=g(466+32*j,23,d)*.99+g(542-21*j,25,d)*.92+.15
        lock=auburn(a,(d-400)/112,tone*(1-.14*j))
        c=mix(c,lock,root*rim)
    return c

def cheeks(c,xx,d,k):
    # Reuse only the centre of the front portrait, with its original gaze.
    jaw=skin_turn(xx,d,k)
    # Fall from the lower swept hairline into the loose strands.
    edge=np.interp(k,[4,5,5.45,5.89,6.28,6.66,7.05,7.75,8.4],[302,351,388,417,434,449,458,471,472])
    edge+=4*np.sin(k*6+.35)
    rise=smooth(4.22,5.1,k)*smooth(345,401,d)
    rise=np.maximum(rise,smooth(580,665,d)*smooth(1.14,2.98,k))
    rise=np.maximum(rise,smooth(662,710,d))
    c=mix(c,jaw,rise*smooth(9.7,9.01,k)*smooth(edge-9,edge+15,d))
    line=d-edge
    # Base layer of hair, dark at the hairline and lit along the crest.
    base=auburn(-.83-line/48,(k-4)/3,.22+.2*g(6.5,.5,k))
    mask=smooth(5.02,5.99,k)*smooth(381,423,d)*smooth(462,428,d)*smooth(8.47,7.51,k)
    c=mix(c,base,mask*smooth(4,-19,line))
    c=mul(c,1-.16*g(0,19,line)*smooth(4.52,5.93,k)*smooth(7.3,6.6,k))
    c=wisps(c,k,d,xx)
    # Flecks of light pick out a few fine hairs at each temple.
    t=k-6.19-.118*np.sin((d-456)*.039)-.047*np.sign(xx)
    fine=g(-.14,.046,t-.084*np.sin(d*.055))
    c=tone(c,32*fine*g(475,43,d))
    # Behind the lobe the hairline curves back into the nape.
    rear=7.98+.20*smooth(610,689,d)+.06*np.sin(.043*d+.32)
    rear+=.43*smooth(680,762,d)
    rear-=.51*smooth(617,604,d)
    a=k-rear
    a=np.minimum(a,(d-396)/28)
    c=mul(c,1-.24*g(-.047,.246,a)*smooth(417,478,d))
    wave=(k-8.7)*.73+.47*np.sin(d*.022+.28*k)+.000009*(d-590)**2
    hair=auburn(np.sin(2.5*wave),(k-8)*.32,.20+.34*g(9,.45,k))
    hair=mul(hair,.76+.27*g(671,39,d))
    # Roll the bottom silhouette back around the ear into the bun.
    arc=(d-671)/47+.77*(k-8.48)+.16*np.sin(d*.037)
    under=auburn(.85*np.sin(2.11*arc),k*.6,.48*g(8.74,.61,k))
    hair=mix(hair,under,smooth(639,720,d)*smooth(10.55,8.97,k)*.65)
    hair=mul(hair,1-.15*g(0,.22,a)-.13*smooth(713,754,d))
    c=mix(c,hair,smooth(-.035,.064,a)*smooth(8.6,7.1,k)*smooth(412,441,d)*smooth(502,471,d))
    c=mix(c,hair,smooth(-.06,.056,a)*smooth(10.98,9.54,k)*smooth(444,477,d))
    c=mix(c,hair,smooth(-.06,.054,a)*smooth(569,650,d)*smooth(13.09,11.71,k))
    return c

def face(x,y,z,u,v):
    d=(1570-z)/.577+10
    xx=(x+9-13*d/750)/.628
    yy=(y+17)/.595
    k=np.interp(abs(u-.5)*656,[0,23,46,70,94,118,147,174,196,220,241,263,284,306,328],range(15))
    # follow the jaw as its loops gather under the ears
    d=mix1(d,v*.938*793+10,smooth(555,642,d))
    # Pair of iris corrections. Frontal coordinates continue to the cheek turn.
    us=505+xx
    us-=np.sign(xx)*10*g(442,43,d)*g(120,49,abs(xx))
    us-=6*g(450,85,d)
    us=np.minimum(us,np.interp(d,[10,48,90,180,300,400,480,550,610,670,725,752],[436,513,578,723,754,777,765,750,718,690,577,515]))
    us=np.maximum(us,np.interp(d,[10,48,90,180,300,400,480,560,630,682,725,752],[390,307,236,176,76,86,127,182,257,322,430,486]))
    frontD=d-(np.maximum(0,d-600)/152)**2*np.interp(k,[0,1,2,3,4,6,8],[29,40,63,85,98,108,110])
    front=H(us,np.maximum(34,frontD))
    # Profile painting wrapped across the temples and along the jaw. Bring the same
    # locks over the far side in chestnut instead of the one silver streak.
    dy=np.clip(d,40,701)
    sx=1280-yy
    # hairline landmarks. At the eyebrow the two silhouettes meet under hair.
    rx=np.interp(k,[0,4,5,6,7,8,9,10,11,12,14],[1564,1463,1427,1378,1326,1272,1187,1105,1040,992,957])
    sx=mix1(sx,rx,smooth(535,397,d))
    sx=np.maximum(sx,np.interp(dy,[40,69,112,171,240,345,456,517,596,654,700],[1248,1173,1110,1058,1012,964,933,997,1017,1129,1190]))
    sx=np.minimum(sx,1569)
    sy=dy+11*g(312,85,d)*g(6,2,k)-9
    # allow for the turn of the forehead under the scarf
    sy=np.maximum(sy,np.interp(sx,[910,980,1040,1110,1215,1300],[386,246,149,87,51,35]))
    sy=np.minimum(sy,np.interp(sx,[900,990,1040,1180,1310,1380,1460,1530,1620],[442,492,578,629,668,674,662,670,688]))
    side=H(sx,sy)
    # prevent silver locks from being duplicated down the other parting
    # A gentle remap of light values leaves the right temple auburn throughout.
    m=smooth(476,355,d)*smooth(9.8,8.5,k)*smooth(4.6,5.9,k)*(xx>0)
    m*=smooth(228,277,d)
    brown=np.array([46,17,13])+np.minimum(side[:,1:2],211)*[.44,.24,.16]
    side=mix(side,brown,m)
    # no original portrait ear rims outside the modeled ear
    p=smooth(6.91,7.42,k)*smooth(9.97,9.05,k)*smooth(405,451,d)*smooth(672,598,d)
    side=mix(side,np.array([81,31,21]),p)
    # only the true profile draws the curls behind the ear
    t=smooth(4.45,6.08,k)
    t=mix1(t,smooth(4.65,7.06,k),smooth(340,434,d))
    t=mix1(t,smooth(4.4,7.42,k),smooth(600,725,d))
    front=mix(front,side,t)
    # Swept chestnut waves underneath the left edge of the scarf.
    # Light follows each curve from the parting back to the ear.
    roof=np.interp(k,[3,4,5,6,7,8,9,10],[124,144,163,184,227,260,318,396])
    depth=d-roof
    zone=smooth(4.17,5.54,k)*smooth(9.75,8.82,k)*smooth(0,34,depth)*smooth(467,412,d)*(xx>0)
    centre=188+114*smooth(4.31,6.92,k)-18*g(7.74,.72,k)+51*smooth(7.27,9.16,k)
    p=(d-centre)/(50-9*smooth(4.35,7.2,k))
    curl=auburn(p,k*.56,.25+.77*g(4.82,.72,k)+.72*g(7.12,.85,k))
    second=auburn((p-1.83)*1.13,k*.56,.13+.62*g(6.38,.71,k)+.24*g(8.32,.34,k))
    base=auburn((p+1.38)*1.9,k*.5,.16+.6*g(5.88,.73,k))
    wave=mix(mix(base,curl,smooth(-1.16,-.86,p)),second,smooth(.84,1.03,p))
    wave=mul(wave,.74+.26*smooth(7,41,depth))
    wave=tone(wave,12*g(6.49,.96,k)*g(.26,.67,p)+4*np.sin(p*34+k))
    # A few little reflected fine hairs across the crown of the wave.
    thread=34*g(-.52,.044,p+.19*np.sin(k*3.3))+27*g(.41,.057,p-.14*np.cos(k*3.4))
    thread+=55*g(.13,.032,p+.17*np.sin(k*3.7)) + 19*g(1.55,.063,p-.16*np.sin(k*3.5))
    wave=tone(wave,thread*g(6.72,1.64,k))
    # Rake a few copper strands through the swept wavy locks.
    flow=p+.059*np.sin(p*5+.6*k)+.074*np.sin(3.77*k)
    breakup=6*np.sin(flow*15.9+1.53*k)+7*np.cos(flow*29.5-.21*k)
    wave=tone(wave,breakup*g(6.71,1.76,k)*g(.57,1.19,p))
    front=mix(front,wave,zone)
    dx=np.interp(d,[10,45,111,171,250,320,432,540,650,750],[14,45,83,110,123,127,134,112,91,51])
    by=np.interp(d,[10,140,340,494,614,703,752],[14,47,105,163,210,226,241])
    dx=np.minimum(dx,np.interp(by,[14,27,50,75,100,144,172,201,242],[22,44,72,95,109,112,100,73,48]))
    back=B(1193-np.sign(xx)*dx*np.sin((14-k)*.292),by)
    front=mix(front,back,smooth(9.25,11.72,k))
    # Keep the light warm while taking some amber out of the complexion.
    region=smooth(0,1,1-smooth(5.88,7.45,k))*smooth(259,423,d)*smooth(745,692,d)
    skin=smooth(25,90,front[:,0]-front[:,2])*smooth(98,177,front[:,0])*region
    front=mix(front,front*[.968,.985,1.09]+[0,0,9],skin)
    return cheeks(front,xx,d,k)
def mix1(a,b,t):return a+(b-a)*t
def hair(u,v):
    p=(u-.125)*2*pi
    # chestnut highlights run along the length of each turned lock
    a=p+.35*np.sin(v*5.2)
    c=H(1100+43*np.sin(a),556+59*v)
    c=mix(c,np.array([81,32,19]),.72)
    grain=9*np.sin(a*5-2*v)+5*np.sin(13*a-v*6)+3*np.cos(a*22+v)
    c=tone(c,grain+15*np.cos(a+.55)+17*g(.44,.217,v)-15*g(.04,.175,v))
    highlights=np.maximum(0,np.sin(a*4+.9))**7*g(.43,.22,v)
    c=tone(mul(c,.84+.20*g(.5,.31,v)),15*highlights-18*smooth(.6,.9,v))
    strand=auburn(.92*np.sin(2.3*np.cos(a)-1.8*np.sin(a)+v*1.7),v,.83*g(.48,.21,v))
    # Roll the light around the lower curl, continuing the sweep of the nape.
    flow=a+.79*np.sin(v*3.74)-.42
    arc=(g(.13,.16,np.sin(flow-1.06))+g(.6,.066,np.sin(flow-.13)))
    line=20*arc+10*np.cos(flow*9)+4*np.sin(flow*19)
    return tone(mix(c,strand,.66),line*g(.482,.285,v))
def scarf(tag,u,v,x,y,z):
    if tag in ['cap','tie']:
        X=1186-(x-3)*.39
        Y=229+(1208-z)*.35
        return B(X,np.clip(Y,201,251))
    s=-1 if '-' in tag else 1
    a=2*pi*(u-1/6)
    # cut the two ends from one embroidered panel
    yy=245+v*106
    bx=np.interp(v,[0,.25,.52,.7,1],[22,35,44,51,57])
    ww=np.interp(v,[0,.28,.53,.79,1],[11,21,25,14,2])
    return B(1185-bx-ww*s*np.sin(a),yy)
def apron(x,y,z,u,v):
    a=(u-.5)*2*pi
    d=abs(a)
    h=np.interp(v,[0,.05,.18,.36,.576,.77,.89,.962,1],[449,460,493,541,610,690,761,818,821])
    half=np.interp(h,[448,478,511,526,600,680,706,744,777,818],[55,79,94,105,130,150,157,169,180,165])
    # measure from centre front by arc length to keep the pocket seam crisp
    side=half*np.minimum(1,d*.714+.046*np.sin(d*2.31))
    front=B(268+np.sign(a)*side,h)
    # skirt extends around hips with folds and a piped apron edge
    wid=np.interp(h,[448,478,526,600,680,706,744,777,818],[47,63,84,108,129,139,151,169,157])
    back=B(1177-np.sign(a)*wid*np.minimum(.93,(pi-d)*.77),h)
    # continuous brown pleats between the edges of the apron and the waist ties
    k=d+.09*np.sin(5*v+2*d)
    brown=B(1116+25*np.sin(k*5.2-v*.7),688+74*np.cos(v*6))
    rep=28*np.cos(k*11.35)+6*np.cos(22*k+.7)
    brown=tone(brown,rep+6*g(.285,.19,v))
    brown=mix(brown,B(1180+110*np.sin(2*d+.95),np.clip(h,680,810)),smooth(727,786,h))
    back=mix(back,brown,smooth(2.44,1.97,d)*smooth(449,462,h))
    seam=1.322+.045*np.sin(h/89)
    dr=d-seam
    fill=front
    fill=mul(fill,1-.22*smooth(.968,1.36,d))
    fill=tone(fill,18*g(-.039,.012,dr)-41*g(-.073,.009,dr)*smooth(.22,.43,np.cos(v*236)))
    back=mul(back,1-.32*g(.04,.118,dr))
    c=mix(fill,back,smooth(-.017,.008,dr))
    # Low contrast weave in the unembroidered linen. Grade the pink out of the sand.
    c=mix(c,c*[.952,1.02,1.148],smooth(65,108,c[:,1])*smooth(741,696,h))

    # lay a hem and a line of crossed running stitches on the skirt
    edge=.93+.008*np.cos(8*a+.6)
    freq=(a*15)%1
    dash=g(.015,.0039,abs(v-edge)+.029*abs(freq-.5))
    c=tone(c,(-29*g(.96,.012,v)+15*g(.949,.005,v)))
    c=mix(c,np.array([244,168,80]),dash*.91)
    return mul(c,1-.31*smooth(.959,.99,v))
def olive(c):
    return c*[.81,1.163,1.273]+[1,4,4]
def shirt(x,y,z,u,v):
    d=abs((u-.5)*2*pi)
    h=np.interp(v,[0,.14,.2,.3,.43,.57,.73,.825,.86,1],[257,277,294,319,351,379,403,420,426,450])
    wid=np.interp(h,[257,276,288,320,345,393,420,434,450],[17,19,34,58,65,58,53,54,58])
    a=np.minimum(d,pi-d)
    off=np.sign(u-.5)*np.sin(a)*wid
    h+=3*np.sin(2*d)*smooth(.6,.28,v)
    front=B(269+off,h)
    neck=H(480+28*np.cos(d*2),764+39*np.minimum(1,v/.25))
    front=mix(front,neck,smooth(.97,1.3,d)*smooth(.35,.147,v))
    ph=np.interp(v,[0,.14,.23,.36,.59,.8,.83,1],[305,316,333,345,376,411,421,450])
    back=B(1181-off*.71,ph)
    # the ribbon is geometry, take green for the yoke from below
    back=mix(back,B(1184+19*np.sin(4*d),373+6*np.sin(v*26)),smooth(.46,.35,v))
    back=mix(back,neck,smooth(.273,.197,v))
    c=mix(front,back,smooth(1.28,1.82,d))
    cloth=smooth(.85,.817,v)*smooth(.315-.088*abs(np.sin(d)),.346-.095*abs(np.sin(d)),v)
    # keep the chestnut buttons and oxblood thread in their original colour
    placket=smooth(.157,.11,d)*smooth(.804,.74,v)
    c=mix(c,olive(c),cloth*(1-placket*.85))
    # Weave the side of the bodice in the same linen as the sleeves.
    # Loose folds are pulled into the side seam and waistband.
    phase=d+.117*np.sin(v*4.6+1.43)+.20*(v-.48)
    stress=(v-.744)+.29*(d-1.13)**2
    field=-8-12*g(.75,.08,v)+7*g(.41,.147,v)
    field+=13*np.cos(11*phase)+4*np.sin(19*phase)
    field+=-19*g(1.45,.042,phase)+9*g(1.52,.079,phase)
    field+=16*g(.02,.033,stress)-22*g(-.024,.023,stress)
    field+=-18*g(.797,.018,v)+9*g(.772,.016,v)
    field+=11*np.cos(19*d+v*3)*g(.305,.071,v)
    field+=-23*g(.73,.094,v)*g(1.58,.47,d)
    panel=dye(field+nap(x,y,z))
    c=mix(c,panel,smooth(.60,1.07,d)*smooth(2.65,2.12,d)*smooth(.824,.803,v)*smooth(.206,.283,v))
    # Replace the occluded centre of the back yoke under the scarf knot.
    gather=dye(-4+14*np.cos(18*d+v*5)+nap(x,y,z))
    c=mix(c,gather,smooth(2.27,2.87,d)*smooth(.385,.301,v)*smooth(.226,.269,v))
    # embroidered edge along the scoop neckline and twin seams on the placket
    yoke=.325-.099*abs(np.sin(d))
    st=g(yoke+.03,.005,v)*smooth(.44,.21,abs((u*72)%1-.5))
    st+=g(.147,.008,d)*smooth(.42,.26,abs((v*32)%1-.5))*smooth(.4,.43,v)*smooth(.819,.79,v)
    c=mix(c,np.array([234,205,105]),st*.65*smooth(1.48,1.07,d))
    # Continue the bound edge of the neckline over both shoulders.
    shift=mix1(yoke,.224+.007*np.cos(3*d),smooth(.77,1.41,d))
    a=v-shift
    seam=15*g(.017,.015,a)-31*g(-.002,.005,a)-27*g(.038,.008,a)
    seam+=6*np.cos(17*d-4*v)*g(.058,.04,a)
    welt=dye(seam+nap(x,y,z))
    stitch=g(.023,.0038,a)*smooth(.49,.19,abs((u*72)%1-.5))
    welt=mix(welt,np.array([233.,196.,108.]),.89*stitch)
    edge=mix(tone(neck,-13*g(-.018,.02,a)),welt,smooth(-.006,.003,a))
    c=mix(c,edge,smooth(.68,1.06,d)*smooth(.07,.042,a)*smooth(-.077,-.026,a))
    c=mul(c,1-.215*g(.035,.088,v))
    return c
def nap(x,y,z):
    # The same scale of linen grain over all facets of the blouse.
    p=.93*x+.31*y-.17*z
    q=.86*z+.43*y+.23*x
    r=.93*y-.38*z+.07*x
    return (2.2*np.sin(p*.45+r*.25)*np.cos(q*.54)+
            1.7*np.sin(p*.74+r*.89+q*.16)+1.9*np.sin(q*.86-r*.77)+
            3.9*np.sin(p*.23-q*.18+.4*np.sin(r*.53))*np.cos(q*.26+r*.18)+
            2.*np.cos(r*.24-p*.16)*np.sin(.33*q+.34*p))
def dye(f):
    return np.array([110.,121.,54.])+f[:,None]*[1.,1.,.55]

def sleeve(n,u,v,x,y,z):
    a=(u-.1)*pi*2
    # A set-in sleeve. Radiating gathers ease out across the shoulder cap.
    # The two broad folds above the facing turn up towards the inner arm.
    b=v+.009*np.sin(a*3+.72)+.004*np.sin(a*5-.8)
    w=b+.014*np.sin(a*2-2.1)+.011*np.sin(12*v+3*a)
    fold=13*np.cos(a+.54)+3*np.sin(3*a-.45)
    for j,(q0,sz,curve,depth) in enumerate([
        (.003,.112,.048,26),(.139,.117,-.025,24),(.236,.086,.032,25),
        (.37,.104,.078,18),(.53,.098,-.045,20),(.70,.111,-.043,27),
        (.832,.135,-.026,34),(.94,.113,.021,23)]):
        h=v/sz
        p=(u-q0-curve*(1.25*h-.5*h*h)+.004*np.sin(13*h*.27+j)+.5)%1-.5
        width=.008+.013*h
        fold+=(.56*g(-.021,width*1.36,p)-g(0,width,p))*g(.5,.79,h)*depth
    fold+=-22*g(.066,.054,v)+14*g(.146,.082,v)+8*g(.184,.031,b)
    fold+=15*g(.198,.019,w)-33*g(.222,.011,w)+16*g(.246,.021,w)-12*g(.289,.017,w)
    fold+=-11*g(.274,.009,b)-25*g(.307,.034,v)+6*g(.278,.012,w)
    fold+=14*np.cos(5*a+.32)*g(.279,.035,v)+5*np.cos(8*a-.45)*g(.15,.16,v)
    # Narrow olive welt with a line of flax thread at the armhole
    fold=fold*smooth(.002,.042,v)-9+4*g(.124,.036,v)
    line=v-.024-.006*np.sin(4*a)
    fade=smooth(.435,.76,np.cos(a)*.5+.75)
    fold+=fade*(15*g(.011,.008,line)-31*g(0,.006,line)+7*g(-.008,.005,line))
    grain=nap(x,y,z)
    c=dye(fold+grain*1.57+7*g(.147,.058,v))
    stitch=fade*g(.013,.0033,line)*smooth(.42,.21,abs((u*31)%1-.5))
    c=mix(c,np.array([231.,199.,98.]),stitch*.84)
    roll=B(137+9*np.sin(a*3),399+15*np.clip((v-.32)/.1,0,1))
    b=v+.006*np.sin(a*3)
    roll=mix(roll,np.array([164,144,61]),.72)
    roll=tone(roll,-43*g(.309,.017,b)+26*g(.344,.018,b)-29*g(.367,.008,b)+26*g(.392,.016,b)-51*g(.429,.012,b))
    stitch=g(.408,.003,b)*smooth(.38,.12,abs((u*36)%1-.5))
    roll=mix(tone(roll,grain*.85),np.array([253,213,117]),stitch)
    c=mix(c,roll,smooth(.304,.315,b))
    # the inside and outside muscles of each forearm are lit as a single shape
    f=(v-.44)/.382
    q=2.4*np.sin(a+f*.7)
    arm=B(103+q*4-31*np.clip(f,0,1),462+41*np.clip(f,0,1))
    arm=mix(arm,np.array([219,138,92]),.66)
    arm=tone(arm,6*np.cos(a*2-2*f)+6*np.sin(3*a+1.4*f)-38*g(.01,.09,f)-10*g(.13,.056,f)+6*g(.46,.28,f))
    # sun spots, light catching the tendons, and the rubbed-in peat around her knuckles
    arm=tone(arm,7*np.sin(4*a+2*f)*g(.45,.42,f)+5*np.sin(7*a-1.5*f)*g(.88,.19,f))
    arm=mul(arm,.97+.023*np.cos(a-.5))
    arm=workmarks(arm,u,np.maximum(0,f),n,0)
    return mix(c,arm,smooth(.425,.437,v))
def workmarks(c,u,v,n,b):
    rng=np.random.default_rng((997 if n=='R' else 583)+b)
    x=u.copy()
    marks=np.zeros_like(u)
    for j in range(64):
        r=rng.uniform(.003,.009)
        marks+=g(rng.uniform(.015,.985),r,x)*g(rng.uniform(.04,.94),r*(1.9+b),v)*rng.uniform(.15,.49)
    return mix(c,np.array([108,52,28]),np.minimum(1,marks))
def hand(tag,u,v):
    a=np.cos((u-.1)*pi*2)
    c=np.tile([210.,129.,85.],(len(u),1))
    c=tone(c,6*a+4*np.cos(u*6*pi+v))
    if tag.startswith('digit') or tag.startswith('thumb'):
        c=tone(c,-11-12*g(.04,.08,v)-11*g(.47,.024,v)-9*g(.81,.032,v)+6*g(.21,.15,v))
        nail=g(.713,.12,v)*g(.132,.11,u)
        c=mix(c,np.array([105,56,39]),.55*g(.82,.166,v)*(.72+.28*np.sin(u*31)))
        c=mix(c,np.array([255,192,156]),.91*nail)
        c=tone(c,-17*g(.25,.025,u)-10*g(.65,.04,u))
    else:
        c=tone(c,-10*g(.12,.022,v)+7*g(.75,.21,v)+11*np.cos(4*pi*u)-9*g(.85,.042,v))
        c=workmarks(c,u,v,tag[-1],1)
        c=mul(c,1-.18*g(.86,.185,v)*(.5+.5*np.sin(u*38)))
    return c
def boot(n,u,v):
    a=np.cos(u*pi*2);t=np.sin(u*pi*2)
    h=np.interp(v,[0,.138,.19,.36,.4,.49,.64,.75,.88,1],[833,840,851,891,904,920,937,952,973,995])
    xh=np.interp(h,[833,842,894,912,937,954,974],[23,43,42,37,43,51,54])
    front=B(np.interp(h,[831,900,932,957],[196,193,189,180])+t*np.minimum(xh,33+.75*np.maximum(h-919,0)),h)
    rear=B(np.interp(h,[831,900,932,957],[1105,1102,1098,1086])-t*np.minimum(xh,32+.58*np.maximum(h-920,0)),h)
    cx=np.interp(h,[833,846,896,913,930,950,990],[726,727,724,714,705,699,699])
    width=np.interp(h,[833,844,890,914,939,954,990],[21,31,30,32,52,61,65])
    side=B(cx-width*a,h)
    c=mix(front,rear,smooth(.23,-.35,a))
    c=mix(c,side,.92*smooth(.77,.04,abs(a)))
    # pull-up leather collar, piping and saddle stitches
    c=tone(c,-27*g(.398,.018,v)+14*g(.34,.045,v)-32*g(.138,.015,v)-15*g(.87,.014,v))
    d=g(.334,.0065,v)*smooth(.435,.28,abs((u*33)%1-.5))
    return mix(c,np.array([226,167,100]),d*.82)
def iron(x,y,z,u,v,tag):
    if tag.startswith('grip'):
        return B(1457+(x-355)*.566,373-(z-1104)*.57)
    if tag=='edge':return B(1442+u*18,957+v*23)
    h=np.interp(z,[-20,10,271,284,310,436,814,1085],[987,957,743,738,704,655,473,392])
    w=np.interp(z,[-20,10,271,284,310,436,814,1085],[.415,.48,.67,.60,.399,.52,.54,.46])
    c=B(1456+(x-355)*w,h)
    # worn steel, cool strokes on the inner face and a turned cutting edge
    q=(u*8)%1
    ridge=(1-smooth(.03,.27,np.minimum(1-q,q)))
    side=B(1453+(q-.5)*49,850-93*np.clip((z-125)/146,-1,1))
    c=mix(c,side,smooth(.031,.095,abs(u-.00))*smooth(.56,.46,u)*smooth(284,266,z))
    wear=12*np.cos(u*19*pi)+7*np.sin(122*u+z*.028)+13*g(.27,.04,q)
    wear+=22*ridge-9*g(.83,.18,q)
    steel=tone(c*[.73,.83,1.03]+[8,18,22],wear)
    c=mix(c,steel,smooth(403,273,z)*smooth(16,104,z))
    c=tone(c,(21*g(353,7,x)-16*g(362,4,x))*smooth(145,205,z)*smooth(314,265,z))
    c=tone(c,44*g(-17,6,z)+30*g(277,5,z)-27*g(265,7,z))
    c=tone(c,11*g(435,3,z)+17*g(448,8,z)-24*g(424,5,z))
    # scattered islands of damp earth
    flecks=np.zeros_like(z)
    rng=np.random.default_rng(927)
    for j in range(44):
        r=rng.uniform(.006,.024)
        flecks+=g(rng.random(),r,u)*g(46+rng.exponential(29),r*285,z)
    c=mix(c,np.array([67,41,29]),smooth(.17,.77,flecks)*smooth(243,143,z)*.82)
    return c
def throat(x,y,z):
    angle=np.arctan2(x,-y-14)
    f=g(1120,42,z)
    t=H(501+51*np.sin(angle),784-(z-1110)*.44)
    c=mix(t,np.array([184.,98.,56.]),.71)
    c=tone(c,-22*f+6*np.cos(4*angle-.2)-9*g(.51,.31,abs(angle)))
    return c*[.943,.99,1.08]+[0,0,9]
def color(tag,x,y,z,u,v):
    if tag=='head':return face(x,y,z,u,v)
    if tag.startswith('ear'):
        ear=H(1271+(u-.5)*184,536+(v-.5)*213)
        r=np.hypot(u-.5,v-.5)
        # Skin at the earlobe and tragus, hair only at the upper root.
        a=np.arctan2(.5-u,.5-v)
        t=np.interp(abs(a),np.radians([0,42,59,91,139,180]),[444,444,480,533,614,614])
        k=8+np.interp(abs(a),np.radians([0,42,139,180]),[0,1,1,0])*np.sign(a)
        skin=np.tile(np.array([181.,103.,74.]),(len(u),1))
        root=mix(skin,np.array([66,25,16]),smooth(7.7,8.02,k))
        root=mix(root,np.array([73,31,20]),smooth(474,440,t))
        root=mix(root,np.array([78,35,23]),smooth(524,470,t)*smooth(7.54,7.02,k))
        return mix(ear,root,smooth(.335,.447,r))
    if tag.startswith('curl'):return hair(u,v)
    if tag.startswith(('tie','cap','tail')):return scarf(tag,u,v,x,y,z)
    if tag=='jaw':
        k=abs(u-.5)*28
        c=throat(x,y,z)
        # Soft bounce on the underside, then occlusion from the jaw.
        c=tone(c,-11*smooth(5,8,k)*smooth(1,.6,v)+19*g(0,1.96,k)*g(.12,.39,v))
        c=mix(c,np.array([62,26,18]),smooth(8.59,8.91,k-5.78*v)*smooth(.61,.35,v))
        return c
    if tag=='apron':return apron(x,y,z,u,v)
    if tag=='shirt':return mix(throat(x,y,z),shirt(x,y,z,u,v),smooth(.014,.157,v))
    if tag.startswith('arm'):return sleeve(tag[-1],u,v*.822,x,y,z)
    if tag.startswith(('hand','digit','thumb')):return hand(tag,u,v)
    if tag.startswith('boot'):return boot(tag[-1],u,v)
    if tag.startswith('sole'):return B(163+45*u,975+20*v)*.68
    if tag.startswith('under'):return B(1116+22*u,823+12*v)*.53
    return iron(x,y,z,u,v,tag)
def paint(o):
    global costume,portrait
    costume=loadim('ebba.png');portrait=loadim('portrait.png')
    print('colour sources',costume.shape,portrait.shape)
    attr=bake.surface_bake(o,o.data,samples=128)
    atlas=np.zeros((1024,1024,3),'f')
    used=attr[:,:,7]>0
    rng=np.random.default_rng(11)
    for tag,(x0,y0,w,h,rot) in box.items():
        j,i=np.nonzero(used[y0:y0+h,x0:x0+w])
        u=(i+.5)/w;v=(j+.5)/h
        if rot:u,v=v,u
        i+=x0;j+=y0
        x,y,z,nx,ny,nz,ao=attr[j,i,:7].T
        c=color(tag,x*1000,y*1000,z*1000,u,v)
        # bounced warm light, cool purple in occluded folds
        l=-.44*nx-.51*ny+.734*nz
        facearea=tag in ('head','ear1','ear-1')
        light=(.068 if facearea else .202)*l
        light-=(.42 if facearea else .58)*ao
        c=mul(c,1.038+light)
        c+=(-light)[:,None]*[2,1,17]
        c=(c-[109,78,63])*1.045+[109,78,63]
        c+=rng.normal(0,.78,(len(c),1))
        atlas[j,i]=c
    import polish;polish.unify(o,model.tags,atlas,used)
    return bake.expand(np.clip(atlas,0,255),used,8)
def material(o):
    unwrap(o)
    atlas=paint(o)
    mat=bake.material(o,atlas)
    mat.name='body'
    return mat
