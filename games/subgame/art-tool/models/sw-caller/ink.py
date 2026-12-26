"""Paint swatches, strokes, edge lights and costume graphics for the Caller.
Coordinates in the wash are from our front / side / back concept. Each UV
panel has its own grain direction along the anatomy or the cut of the cloth.
"""
import numpy as np
from numpy import sin,cos,abs,pi,exp,minimum as mn, maximum as mx,where as If,clip
from form import D,O,U
def sat(x):return clip(x,0,1)
def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,v):return a+(b-a)*v
def map1(x,*pairs):return np.interp(x,pairs[::2],pairs[1::2])
def read(img):
    global wash,grain
    img.colorspace_settings.name='Non-Color'
    w,h=img.size
    a=np.empty(w*h*4,np.float32);img.pixels.foreach_get(a)
    wash=(a.reshape(h,w,4)[::-1,:,:3]@[.30,.57,.13])*255
    grain=np.random.default_rng(451).normal(size=(256,256))
def sample(A,x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);s=x-i;t=y-j
    h,w=A.shape;i%=w;j%=h;k=(i+1)%w;l=(j+1)%h
    return mix(mix(A[j,i],A[j,k],s),mix(A[l,i],A[l,k],s),t)
def sw(x,y):return sample(wash,np.asarray(x),np.asarray(y))
def g(x,y):return sample(grain,x,y)
def bristle(x,y):
    return .61*g(x/3.4,y/6)+.54*g(x*1.4,y/3.2)+.32*g(x*1.9,y*1.2)
def broken(base,w,along,width,seed=0,light=245):
    # Broken taper and separate wisps in a loaded brush
    d=w/width+.33*g(along/6,seed+23)
    tex=bristle(d*5+seed,along)+.55*g(along/11,seed+3)
    amount=sat((1-abs(d)+.42*tex)*3.5)*sat(.93+tex*.94)
    return mix(base,mx(base,light+tex*8),amount)
def paint(tag,p,n,uv):
    x,y,z=p.T;nx,ny,nz=n.T;u,v=uv.T
    t=abs(x)
    if tag=='head' or tag.startswith('ear'):
        # Nose bridge, eye sockets and temples have independent landmarks
        h=map1(z,1280,138,1359,105,1396,84,1421,67,1461,42,1488,26,1500,20)
        a=283.4+x*.573
        fr=sw(a,clip(h,22,126))
        side=sw(895+(y+71)*.566,clip(h+1,23,147))
        back=sw(1382-x*.57,clip(h,23,143))
        val=mix(mix(fr,side,smooth(-129,-99,y)),back,smooth(-44,-6,y))
        if tag.startswith('ear'):
            val=sw(904+(y+77)*.70,100+(1367-z)*.597)
            val=mix(val,sw(932+(y+29)*.26,h),smooth(78,60,t))
        else:
            val=mix(val,sw(895+.53*x,29+g(u/6,v/5)*4),smooth(1482,1500,z))
            val-=12*smooth(1360,1310,z)
            val=broken(val,z-1498+.29*abs(x+10)+.13*(y+65),x*.5,6,43)
            val=broken(val,y-11+.003*(z-1440)**2,v,4,7,203)
            val=mix(val,sw(915+.22*x,122+9*sin(u/9)),smooth(1348,1310,z)*smooth(-116,-90,y)*.25)
    elif tag=='neck':
        h=map1(z,865,240,962,225,1048,205,1115,186,1208,153,1270,141,1320,130)
        xx=map1(z,865,897,1100,891,1250,891,1320,891)
        val=sw(clip(xx+(y+35)*.37+4*sin(z/30),877,910),h)
        val=mix(val,sw(1381-x*.45,h),smooth(-36,-6,y))
        val-=39*smooth(1225,1300,z)+34*smooth(938,886,z)
        val-=17*smooth(.53,1,nx)
        val=broken(val,y+4-4*cos(v/22),v,4.5,81)
        val=broken(val,x+13+4*sin(v/8),v,3.4,9,213)
        val=mix(val,57+12*g(u/6,v/3),smooth(1271,1305,z)*smooth(-95,-24,y))
    elif tag=='brass':
        a=(u-84)/158*2*pi
        h=cos(a)
        d=(p-O)@D
        r=map1(d,0,16,85,20,193,34,283,49,344,66,385,91,400,96)
        # Pigment from the profile, laid along the meridians of the shell
        yy=135+d*.198-h*r
        xx=843-d*.41-h*r*.178
        val=sw(xx,yy)
        streak=bristle(u,v)
        val=mn(val,54+155*smooth(.13,.96,h)+14*streak)
        val+=14*streak
        val=broken(val,h-.61+sin(v*.13)*.07,v,.085,8)
        val=broken(val,h-.94,v,.032,6)
        val=broken(val,h+.81,v,.032,3,111)
        val=mix(val,22+streak*8,smooth(431,436,v)*smooth(440,436,v))
        val=mix(val,55+105*(h*.5+.5)+streak*39,smooth(435,439,v))
        val=broken(val,v-441,u,3,4)
        val=mix(val,40+streak*18,smooth(444,447,v))
        chin=sw(283.4+x*.56,clip(19+.622*(1500-z),90,121))-9
        chin=mix(chin,sw(894+.565*(y+70),clip(19+.622*(1500-z),90,146)),smooth(-135,-105,y))
        val=mix(val,chin,smooth(346,336,v))
        val-=26*exp(-((v-343)/1.85)**2)
    elif tag=='bore':
        x1=(u-244.5)/70.38;y1=(v-410)/70.38
        r=np.hypot(x1,y1)
        a=np.arctan2(y1,x1)
        q=sw(284+x1*98,198+y1*81+12*r**2)
        br=bristle(90*r,a*67)
        val=mix(19+35*r,q*1.12+23+br*7,smooth(.035,.36,r))
        val+=smooth(.24,.59,r)*smooth(.1,-1,y1)*36
        val=mn(242+br*6,val)
        val=mix(val,217+br*18,smooth(.95,.99,r))
    elif tag=='coat':
        h=map1(z,288,682,376,613,453,564,514,520,578,478,650,424,744,364,794,322,824,292,889,243)
        front=sw(282.7+x*.605,mx(303,h))
        back=sw(1382-x*.606,h)
        br=bristle(u,v)
        val=mix(front,back,smooth(-49,18,y))
        val=mix(val,33+brit(u,v),smooth(525,444,z)*smooth(35,-30,y))
        val=mix(val,30+brit(u*.73,v),smooth(118,165,t)*smooth(474,373,z))
        val=mix(val,22+val*.29,smooth(70,143,t)*smooth(760,636,z)*smooth(400,540,z))
        # Worn collar, piping and the small bone buttons
        c=889-18*sat(-ny)**2-z
        val=mix(val,41+15*br-16*ny+6*nx,smooth(818,848,z)*smooth(30,-22,y))
        val=broken(val,c-4,u,4,12,207)
        val=broken(val,z-823+.29*(t-45),u,5,29)
        val+=24*sat(nz)*smooth(722,786,z)
        placket=smooth(-30,-69,y)
        val=mix(val,17+br*9,smooth(10,0,abs(x+4))*placket)
        for h0 in (542,588,736,776,815,849):
            d=np.hypot(x-3,z-h0)
            val=mix(val,14,placket*smooth(12,8,d))
            val=mix(val,130+75*sat((z-h0-x+3)/5),placket*smooth(7,5,d))
        # Enamel dial with a vacant centre, seated in a dark welt
        X=x-78;Z=z-699;d=np.hypot(X,Z);ang=np.arctan2(X,Z)
        on=smooth(-52,-88,y)
        val=mix(val,23+br*8,on*smooth(39,34,np.hypot(X-2,Z+4)))
        val=mix(val,119+70*(Z-X)/43+br*12,on*smooth(34,31,d))
        val=mix(val,22,on*smooth(32,28,d))
        val=mix(val,214+13*br,on*smooth(29,26,d))
        val=mix(val,48,on*smooth(14,19,d)*smooth(26,23,d)*smooth(.45,.82,cos(ang*12)))
        val=mix(val,62,on*smooth(4,1,d))
        val+=9*br
    elif tag=='seatcloth':
        val=19+brit(u,v)
    elif tag.startswith('sleeve'):
        s=1 if tag[-1]=='L' else -1
        off=99 if s==1 else 5
        a=(u-off)/84*pi*2
        h=sin(a);w=-cos(a)
        Y=map1(v,143,336,163,375,187,452,199,492,211,525,224,534,237,541,257,552)
        X=map1(v,143,356,163,362,187,364,199,368,211,371,224,357,237,335,257,329)
        front=sw(282+(X-282+22*w)*s,Y)
        back=sw(1381-(X-282+21*w)*s,Y-2)
        side=sw(945-33*h,Y)
        val=mix(mix(back,front,smooth(-.33,.32,h)),side,smooth(.26,.94,w))
        val*=.65+.34*smooth(-.85,.28,w)
        val+=brit(u,v)*1.63
        val=broken(val,v-148+3.47*(w-1),u,4,15)
        val=broken(val,u-off-39.5-2.5*cos(v/7),v,2.3,51)
        val=broken(val,u-off-47.5-2*sin(v/6),v,2.2,57,224)
        val=broken(val,u-off-20+3*sin(v/5),v,1.3,12,116)
        val=mix(val,sw(906+33*w,512-24*h),smooth(200,218,v)*.66)
        val=broken(val,u-off-28-2*sin(v/4),v,2.4,4)
        # turned cuffs with two studs
        c0=v-236+1.6*w
        band=sw(838-c0*3.2,555-h*34+(c0-10)*.55)+13*bristle(u,v)
        band*=.71+.29*smooth(-.85,.34,h)
        band=mix(band,185+brit(u,v),smooth(2,0,c0))
        band=mix(band,26,smooth(256,258,v))
        for q in (242,251):
            d=np.hypot(u-off-48,v-q)
            band=mix(band,21,smooth(2.8,2,d))
            band=mix(band,154+75*sat((q-v)*1.1),smooth(1.9,.98,d))
        band=broken(band,u-off-26+3.5*sin(v/6),u+v,3.8,5)
        val=mix(val,band,smooth(-1,1,c0))
        val=mix(val,18+brit(u,v),smooth(257,259,v))
        # The nail beds and articulated knuckles follow the bend around the knee.
        wf=clip((u-off-21)/20,-1,1)
        xx=map1(v,261,325,272,320,284,314,294,313,311,312)
        wid=map1(v,261,12,272,17,284,25,294,26,311,19)
        handx=282.9+(xx-282.9+wf*wid)*s
        handy=map1(v,261,540,272,559,284,583,294,609,311,647,316,648)
        hand=sw(handx,handy-wf**4*9)
        hand=mix(106+20*bristle(u,v),hand*1.06,smooth(-.39,.34,h))
        hand+=7*bristle(u,v)
        # split the four fingers with tapering ink strokes
        q=wf+.06*sin(v*.38)*smooth(295,283,v)
        for j in (-.54,-.04,.47):
            hand=mix(hand,27,smooth(.095,.018,abs(q-j))*smooth(281,292,v)*smooth(-.01,.32,h))
        hand=broken(hand,u-off-28-1.5*sin(v*.24),v,1.4,8,216)
        val=mix(val,hand,smooth(261,264,v))
    elif tag.startswith('leg'):
        s=1 if tag[-1]=='L' else -1
        off=291 if s==1 else 193
        a=((u-off)/88+.55)*2*pi;h=cos(a);w=sin(a)
        side=sw(clip(899+y*.54,676,884),clip(917-z*.77,598,681))
        val=side*(.7+.29*w)+brit(u,v)
        val=broken(val,u-off-57+4*sin(v/11),v,2.6,14)
        Y=map1(v,185,587,196,618,212,679,230,746,245,797,252,818,258,833,267,855,289,887,300,910,305,918)
        X=map1(v,190,324,211,322,252,309,267,309,300,316)
        W=map1(v,190,36,230,27,252,21,258,17,285,23,300,28)
        front=sw(clip(285+(X-285+W*w)*s,228,344),Y)
        back=sw(1382-(X-285+W*w)*s,Y-8)
        front=mix(front,front*.65,smooth(.2,-.4,h))
        shin=mix(front,back*.73,smooth(-.36,-.78,h))
        shoe=sw(clip(928+.614*y,627,764),clip(912-z*.77,823,910))
        shin=mix(shin,shoe,smooth(258,277,v)*smooth(.95,.33,h))
        shin=mix(shin,18+6*g(u/3,v),smooth(300,302,v))
        shin+=9*bristle(u,v)
        shin*=.68+.32*smooth(-1,-.4,w)
        shin*=.81+.19*smooth(197,221,v)
        shin=broken(shin,u-off-60+2*cos(v/6),v,2.7,77,245-137*smooth(250,266,v))
        shin=broken(shin,u-off-54+4*sin(v/11),v,1.6,4,164-68*smooth(250,266,v))
        shin=broken(shin,v-291-3*sin(u*.37),u,1.45,14,186)
        val=mix(val,shin,smooth(181,199,v))
    elif tag.startswith('tail'):
        s=1 if tag[-1]=='L' else -1;off=326 if s>0 else 421
        q=(u-off)/85
        a=map1(q,0,-1,.34,1,.52,1,.72,.28,.9,-1,1,-1)
        side=sw(clip(969+.33*y+.05*(300-z),907,1024),clip(925-.836*z,555,879))
        back=sw(1381-s*clip((t*.57),45,158),clip(910-.84*z,553,844))
        front=sw(283+s*clip(t*.564,96,157),clip(920-.82*z,575,845))
        val=mix(mix(side,back,smooth(.64,.42,q)),front,smooth(.77,.964,q))
        val=mix(val*.77+brit(u,v),17+brit(u,v),smooth(.42,.28,q))
        val+=13*bristle(u,v)+24*sat(nz)
        # Pull long angular pleats all the way to the tail.
        ridge=abs(q-.667-.035*sin(v/34))
        val*=.50+.50*smooth(0,.068,ridge)
        val+=smooth(.069,.011,abs(q-.708-.044*sin(v/34)))*(39+brit(u,v))
        val=broken(val,q-.885+.018*sin(v/16),v,.021,9)
        val=broken(val,q-.53+.033*cos(v/12),v,.019,16)
        val=broken(val,q-.776+.042*sin(v/25),v,.011,27,144)
    elif tag=='shim':
        val=sw(392+.31*(x-142),clip(906-z*.63,874,907))+22*bristle(u,v)+32*nz
    elif tag=='board':
        val=sw(800+np.mod(.44*x+.34*y,94),clip(722-(z-242)*.64,694,723))
        val+=12*bristle(v,u)-24
        val=broken(val,z-285,u,6,6,166)
        val=mix(val,21+brit(u,v),smooth(.1,.8,nz))
    else:
        val=sw(clip(818+(abs(x)-135)*.52,808,829),871-.53*z)
        val+=13*bristle(u,v)-10+18*nx
        val=broken(val,(u-5)%8.25-1,v,1,6,162)
        val*=1-.49*smooth(184,238,z)
    return clip(val,8,250)
def brit(u,v):return 8*bristle(u,v)
