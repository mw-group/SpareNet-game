"""Layered colour bakes in atlas coordinates. Distances in texels."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np, math, random
from math import pi,sin,cos
np.random.seed(214)
random.seed(952)
def noise(scale=1):
    return np.asarray(Image.fromarray(np.random.randn(1024//scale,1024//scale).astype('f')).resize((1024,1024),Image.Resampling.BICUBIC))
grain=noise()
pore=noise(2)
scuff=noise(4)
oxide=noise(12)
cloud=noise(28)
large=noise(72)
def sat(x):return np.clip(x,0,1)
def ramp(x,k=1):return sat(.5+x/k)
def bell(x,k):return np.exp(-(x/k)**2)
def mask(d,k=1):return ramp(-d,k)
def put(a,b):
    global rgb
    rgb[:]+=(np.asarray(a) - rgb)*np.asarray(b)[...,None]
def lit(t,c=(1,1,1)):
    rgb[:]+=np.asarray(t)[...,None]*np.array(c)
def init(x0,y0,w,h,c=(49,54,60),amp=1):
    global rgb,X,Y,g,n,m,o,b,l,rx,ry,sw,sh
    rx,ry,sw,sh=x0,y0,w,h
    Y,X=np.mgrid[0:h,0:w].astype('f')
    g,n,m,o,b,l=[r[y0:y0+h,x0:x0+w] for r in (grain,pore,scuff,oxide,cloud,large)]
    rgb=np.zeros((h,w,3),np.float32)+np.array(c,dtype='f')
    lit(amp*(4*g+2.7*n+2*m+2*o+2*b+1.7*l))
    lit(amp*(1.6*b+1.6*o),(1,.32,-.45))
def save():
    p=np.clip(rgb,5,247).astype('uint8')
    # extrude by 5 into the gutters
    canvas.paste(Image.fromarray(np.pad(p,[(5,5),(5,5),(0,0)],mode='edge')),(rx-5,ry-5))
def box(x,y,w,h,r=0):
    a=abs(X-x-w*.5)-w*.5+r
    b=abs(Y-y-h*.5)-h*.5+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def oval(x,y,w,h=None):
    h=h or w
    return (np.hypot((X-x)/w,(Y-y)/h)-1)*min(w,h)
def seg(x1,y1,x2,y2,r=0):
    dx=x2-x1;dy=y2-y1
    t=sat(((X-x1)*dx+(Y-y1)*dy)/(dx*dx+dy*dy))
    return np.hypot(X-x1-t*dx,Y-y1-t*dy)-r
def relief(d,up=1,sz=2,wear=.55):
    gy,gx=np.gradient(d)
    facing=(-gy-.39*gx)*up
    # undercut and burnished edge
    lit(-bell(d-(sz+1)*up,sz*1.7)*(13-7*facing))
    lit(bell(d,sz)*(facing*37-2)+bell(d+sz*up,sz*.65)*facing*16)
    lit(wear*bell(d+.48*sz*up+.48*n,.86)*sat(.62+.45*m+.32*o+.17*b)*(76+36*facing),(1,.94,.82))
def panel(d,delta=0,up=1,sz=2,wear=.6):
    lit(delta*mask(d))
    relief(d,up,sz,wear)
def hole(d,sz=1.6):
    put((9,11,14),mask(d,1.5)*.96)
    relief(d,-1,sz,.53)
def pin(x,y,r,cut=True):
    d=oval(x,y,r)
    hole(d+1)
    panel(d+3,37,1,1,.9)
    if cut:hole(seg(x-r*.43,y+r*.24,x+r*.43,y-r*.24,.85),.6)
def bevel(x0,x1,sz=5):
    d=np.maximum(x0-Y,Y-x1)
    panel(d,-5,1,sz)
def seam(x,w=1.35):
    hole(abs(X-x)-w,1)
def stitches(d,t,c=(151,128,98),s=6):
    lit(-23*bell(d,1.35))
    put(c,bell(d,.64)*ramp(np.sin(t*2*pi/s)+.28,.56)*sat(.78+.26*n))
def cross(x,y):
    return np.sin(x+y)*np.sin(x-y)
def scratches(intensity=1):
    im=Image.new('L',(sw*2,sh*2))
    dr=ImageDraw.Draw(im)
    for i in range(int(sw*sh/370*intensity)):
        x=random.randrange(sw*2);y=random.randrange(sh*2)
        a=random.uniform(-.5,.3) if i%2 else random.uniform(-pi,pi)
        ll=random.expovariate(.045)+4
        dr.line((x,y,x+ll*math.cos(a),y+ll*math.sin(a)),fill=random.randrange(40,242),width=random.choice([1,1,2]))
    mk=np.asarray(im.resize((sw,sh),Image.Resampling.LANCZOS))/255
    lit((mk*76-np.roll(mk,1,0)*26)*sat(.65+.3*o+.21*m+.3*g),(1,.91,.76))
def dust():
    lit(sat(.48*o+.37*b+.28*l+.22*m+.18*g-.4)*18,(1,.65,.26))
def borders():
    d=np.minimum.reduce((X,Y,sw-1-X,sh-1-Y))
    lit(65*bell(d+n*.4,1.85)*sat(.5+.3*m+.32*o+.32*b),(1,.94,.87))
def topRail(N):
    lit(9+8*np.cos((Y-45)*.065))
    for a in (6,12,77,83):panel(abs(Y-a)-2,5,1,1,.55)
    q=abs(((X+.5)/sw*N+.5)%1-.5)*(sw/N)
    d=np.maximum(q-7.7,abs(Y-44.5)-28)
    lit(-23*mask(d))
    relief(d,-1,1.35,.76)
    lit(15*bell(q-11,1.5))
    lit(12*bell(Y-21,9)-6*bell(Y-63,10))
    borders();scratches(1.2);dust();save()
canvas=Image.new('RGB',(1024,1024),(33,32,31))
# frame: 2.6 px/mm along the receiver
init(6,6,650,145)
lit(7+Y*.02-19*(Y/145)**2)
lit(23*bell(Y-32,12)-11*bell(Y-65,13))
lit(8*np.sin(Y*.23))
bevel(15,122,3)
bevel(28,96,4)
panel(box(16,41,599,54,16),-4,1,2)
panel(box(54,47,521,40,13),-9,-1,3)
hole(box(80,53,461,28,9))
panel(box(88,56,206,22,5),29,1,1.3)
for x in range(114,274,10):lit(-12*mask(seg(x,61,x-4,72,1)))
panel(box(291,55,188,25,7),42,1,1.3)
for x in (303,312,450,458):panel(box(x,58,3,19,1),-17,-1,1)
for x in (24,598,627): pin(x,110,9)
for x in (29,605):pin(x,65,11)
for x in (11,45,613,640):seam(x)
panel(box(105,101,412,10,4),2,1,1)
for x in range(57,91,8):hole(seg(x,98,x+5,115,1))
dust();scratches(1.65);borders();save()
init(6,161,650,90,(54,60,66))
topRail(24)
init(6,261,514,150,(38,41,44),.85)
lit(32*bell(Y-22,17)+5-20*(Y/149)**1.75)
bevel(15,133,3)
panel(box(13,34,476,79,11),-1,1,4)
for x in range(31,469,43):
    hole(box(x,43,30,13,6))
    hole(box(x,93,30,12,5))
    panel(box(x+4,62,30,24,5),3,1,2,.25)
    lit(-6*mask(box(x+9,67,20,13,4)))
for x in (9,21,483,504):seam(x)
for x in (38,457):pin(x,74,11)
for x in (112,392):pin(x,74,7,False)
put((182,130,54),mask(abs(X+Y*.08-421)-11+m+o*1.5)*sat(.78+.14*g+.14*m+.14*b-.62*mask(25-rgb[:,:,0])))
dust();scratches();borders();save()
init(6,421,514,90,(46,51,56))
topRail(19)
# lower: D -58..154, U -18..-166
init(6,521,478,330,(47,51,55))
lit(9-18*Y/330+9*bell(Y-16,11))
bevel(6,65,2)
panel(box(27,16,229,40,13),2,1,3)
panel(box(272,7,194,92,11),-4,1,4)
panel(box(295,17,150,65,9),-6,-1,3)
for i in range(3):panel(box(313,30+i*14,108,8,3),-1,1,1.4,.5)
panel(box(260,96,218,14,3),5,1,2)
for x,y,r in [(53,28,14),(187,27,9),(215,42,7),(444,24,13),(253,28,18)]:
    pin(x,y,r,False)
for j in range(5):hole(seg(246,22+j*3,260,22+j*3,.4),.5)
d=oval(118,36,15)
panel(d,1,1,1.5)
panel(seg(118,36,87,49,8),14,1,2)
pin(118,36,8)
for i,(x,y) in enumerate(((90,26),(112,12),(141,19))):
    put([(171,67,39),(185,170,132),(205,183,143)][i],mask(oval(x,y,4))*sat(.9+.16*n))
panel(box(147,70,111,54,12),-22,-1,3)
# pistol grip overmould, sloping heel
u=X+.27*(Y-86)
d=np.maximum(abs(u-140)-42,np.maximum(86-Y,Y-293))
put((35,35,35),mask(d-13)*.67)
panel(d,0,1,3,.25)
d2=np.maximum(abs(u-140)-35,np.maximum(94-Y,Y-277))
lit((13*cross(u*.69,Y*.52)+g*4-5)*mask(d2))
for i in range(4):panel(np.maximum(abs(Y-116-i*42)-4,abs(u-140)-40),-1,1,1.5,.16)
dust();scratches(.7)
# feed lips and upper round in unused area beyond grip
X=X-165
d=box(112,190,121,73,6);put((18,18,19),mask(d))
panel(box(117,196,112,61,7),-10,-1,3)
d=seg(130,218,190,218,11)
put((143,104,57),mask(d));lit(mask(d)*(71*bell(Y-212,4)-46*bell(Y-226,5)))
lit(-42*bell(X-135,1.2)*mask(d));panel(seg(193,218,222,218,5),48,1,3)
for y in (202,244):panel(box(117,y,62,9,3),26,1,1)
save()
# magazine
init(666,6,196,406,(57,62,64))
lit(12*bell(X-37,50)-14*(X/196)**3-28*bell(Y-22,55))
bevel(12,385,3)
for x in (15,48,93,138,178):
    d=box(x-10,34,20,331,8)
    panel(d,-14,-1,3,.81)
    lit(10*bell(d+6,3))
for j in (77,292):
    lit(-13*bell(Y-j,4))
    lit(14*bell(Y-j+4,2))
for i in range(5):pin(116,212+i*26,5,False)
panel(box(1,382,194,19,3),-22,1,3)
put((154,119,65),mask(abs(Y-X*.06-344)-4+n*.83)*sat(.68+.2*o+.2*n))
dust();borders();scratches(1.8);save()
# adjustable stock
init(494,521,355,250,(39,41,44))
lit(29*bell(Y-38,16)+10*bell(Y-9,22)-17*bell(Y-76,9))
bevel(9,71,4)
panel(box(47,17,250,38,14),-2,1,4,.23)
panel(box(50,87,176,37,8),0,1,3)
hole(seg(66,93,86,93,6))
panel(seg(70,93,82,93,2),22,1,1)
for i in range(12):panel(seg(32,48+i*14,36,49+i*14,2),-4,-1,1,.3)
for i in range(10):
    d=seg(85+i*17,35,93+i*17,26,2.5)
    panel(d,0,1,1,.29)
panel(seg(193,100,250,82,7),-5,-1,2)
for x in range(6):panel(seg(202+x*7,95-x*2,205+x*7,101-x*2,1),1,1,1,.45)
for x in (63,289):pin(x,58,9)
for x in (20,29,314):seam(x)
for i in range(30):
    lit((8*bell((Y-i*8),2)-7*bell((Y-i*8-3),2))*mask(X-22))
d=seg(50,202,169,95,6)
panel(d,1,1,3,.35)
for j in range(4):panel(seg(241+j*15,86,252+j*15,100,2),0,1,1,.3)
pin(43,147,9)
dust();scratches(.7);save()
def lathe():
    s=Y/sh*2*pi
    lit(12*np.cos(s)+26*bell(np.sin(s)*1.13-.67,.23)*sat(np.cos(s)*3)+18*bell(np.sin(s)+.6,.19)*sat(np.cos(s)*3))
init(494,781,352,68,(36,40,46))
lathe()
for x in (12,39,79,144,242,298,318,328):seam(x,2)
scratches();save()
# sights, drum, bolt
init(872,6,146,146,(47,51,56))
lit(11*np.cos(Y/28))
d=oval(72.5,41,37)
panel(d,-6,1,2,1)
hole(d+13,2)
for j in range(24):
    t=pi*j/12
    lit(27*mask(seg(72+30*cos(t),41+30*sin(t),72+33*cos(t),41+33*sin(t),.88)))
bevel(91,139,3)
panel(box(37,101,72,25,5),-6,-1)
for x in (20,125): pin(x,114,12)
for x in (50,95):put((197,174,116),mask(oval(x,112,3)))
borders();scratches(2);save()
init(872,162,146,146,(44,49,53))
lit(6+8*np.cos(X*.16))
bevel(89,134,2)
pin(73,111,15)
for x in (17,129):panel(box(x-9,10,18,62,6),-4,-1)
put((216,162,67),mask(box(64,19,18,24,4))*sat(.93+.09*g))
borders();scratches();save()
init(530,261,126,150,(73,78,83))
lit(27*np.sin(Y*.116))
for x in (10,22,89,98,115):seam(x,2)
for y in (25,95):panel(box(33,y,48,25,9),-26,-1,2)
scratches();dust();save()
init(530,421,336,90,(41,45,50))
lathe()
for x in (8,21,25,80,99,109,264,277,311,322):seam(x)
dust();scratches();save()
init(872,318,146,108,(46,48,50))
lathe()
for y in range(0,109,18):hole(box(38,y-4,93,8,4))
for x in (10,22,30,137):seam(x)
scratches();save()
init(872,436,146,74,(38,41,44))
lathe()
for x in range(5,146,8):panel(abs(X-x)-1.4,0,1,1,.55)
save()
init(859,521,159,156,(51,54,57))
for j in range(32):
    t=pi*j/16
    panel(seg(79+66*cos(t),78+66*sin(t),79+77*cos(t),78+77*sin(t),3),3,1,1.8)
panel(oval(79,78,61),-12,-1,3)
pin(79,78,34)
scratches();borders();save()
init(859,687,159,162,(23,26,30))
d=oval(79,81,72)
panel(d,17,1,4)
hole(d+22,3)
scratches();save()
# Trim page: planar and curved edges
init(6,861,550,156,(46,50,54))
lit(11*np.cos((Y-49)*.043)+15*bell(Y-24,11))
for y in (5,27,55,101,140):
    lit(39*bell(Y-y+n*.5,1.38)*sat(.7+.3*o+.42*m))
    lit(-16*bell(Y-y-4,2))
dust();scratches(1.6);save()
init(566,861,452,156,(37,40,42))
lit(11*np.cos(Y*.071)-12*bell(Y-130,16))
for y in (21,72,137):panel(abs(Y-y)-3,0,1,2,.27)
lit((cross(X*.71,Y*.51)*11)*mask(abs(Y-104)-25))
scratches();borders();save()
canvas.save('tmp/carbine.jpg',quality=97,subsampling=0)
canvas=Image.new('RGB',(1024,1024),(40,33,31))
def woven():
    return (3.5*cross(X*1.43,Y*.84)+2*g+1.8*n+3*np.sin(X*2.2-Y*.9))
def leather(d,t,st=True):
    lit(-17*bell(d,4))
    lit(14*bell(d+2.6,1.2))
    lit(9*bell(d-3,1.8))
    if st:stitches(d+4,t)
def edgegrain(d,fac=1):
    lit(fac*sat(.45+.33*m+.32*o+.24*n+.27*g+.16*b)*bell(d,4)*(51+14*g),(1,.78,.5))
def tan():
    lit(3.7*o+4*m+1.8*g,(1,.65,.34))
def skin():
    lit(4*g+4*b+3*o,(1,.69,.48))
    lit(5*o+4*b,(.17,.53,1))
def tape(d,k):
    msk=mask(abs(d)-k)
    put((192,172,139),msk)
    lit((9*g+7*n+8*m+6*o+10*b+9*l+4.5*np.sin(d*2.6))*msk)
    lit((-27*bell(d-k,3)+18*bell(d+k-2,2)-19*bell(d-k+1,1))*msk)
    lit(-21*bell(d-k-1,1.5))
for rob in [False,True]:
    shift=rob*512
    cloth=(133,73,43) if rob else (37,48,68)
    hide=(62,44,33) if rob else (42,41,42)
    hand=(166,110,79)
    init(6,shift+6,414,500,cloth,1.12)
    # sleeve along increasing Y, inside seam on u=0
    x=X/413*2*pi
    v=Y+9*np.sin(x*2+Y*.027)+6*np.sin(x*4-Y*.02)
    lit(4+np.cos(x+3.5)*9+np.sin(x*3+Y*.02)*4+4*b)
    lit(woven())
    lit(10*(np.cos(X*.32)**18+np.cos(Y*.32)**18))
    for j,(y0,c,a,w) in enumerate([(57,35,1.3,11),(95,-25,.81,11),(135,-33,1.55,9),(162,36,.52,8),(192,12,.57,6),(226,-19,1.1,8),(251,16,1,12),(291,-48,1.41,11),(340,46,1.6,8),(365,18,1,7),(396,-15,1.5,10),(433,26,.8,10),(461,-16,2,6),(485,22,1.1,7)]):
        d=v-y0+c*np.sin(a*x+j*2.4)
        strength=sat(.6+.54*np.cos(x*1.66+j*.9))
        strength*=.17+.83*sat(np.minimum(X,413-X)/86)*sat((Y-12)/115)*(.25+.75*sat(abs(Y-380)/57))
        lit(strength*(-26*bell(d,w)+13*bell(d-w*1.7,w)+7*bell(d+w*1.4,w*.92)))
    for u in (35,):
        d=X-u+np.sin(.03*Y)*4
        lit(10*bell(d+5,2)-18*bell(d,2))
        stitches(d-4,Y,tuple(np.array(cloth)*1.6))
        stitches(d+6,Y,tuple(np.array(cloth)*1.5))
    if rob:
        tan()
        for y0 in (406,427,460,495):
            d=Y-y0+np.sin(x*2.0+.03*y0)*3
            lit(-37*bell(d,4)+24*bell(d-8,6))
            stitches(d-5,X)
    lit(-19*bell(Y-500,6))
    d=abs((Y+12)%24.96-12.48)
    lit(-bell(d,4)*2+2*bell(d-8,4))
    save()
    # glove: two supple goatskin panels
    init(430,shift+6,411,238,hide,1.2)
    x=X-205
    lit(12*np.cos(x/205*pi)+5*np.cos(x*.068+Y*.01))
    lit(4*n+3*m+4*o+7)
    d=np.maximum(abs(x+14)-74-.13*Y,np.maximum(27-Y,Y-116+22*np.cos(.022*x)))
    put((35,29,23) if rob else (28,30,33),mask(d)*.5)
    lit((15*cross(X*.82,Y*.61)+5*g)*mask(d))
    leather(d,Y+.8*X)
    edgegrain(d,.36)
    d=Y-102-20*np.cos(.017*x)+x*.16
    leather(d,X)
    d2=Y-194+18*np.sin(x*.015)
    leather(d2,X)
    zone=mask(-d)*mask(d2)
    lit((14+8*np.cos(X*.085)+7*np.sin(Y*.102))*zone)
    for a in [1,-1]:
        k=abs((x+a*Y*.9)%46-23)
        lit((8*bell(k-6,3)-22*bell(k,2.6))*zone)
        put((115,91,64),zone*bell(k,.82)*ramp(np.sin(Y*.9)))
    lit(19*bell(d-9,5)-20*bell(d-2,2))
    edgegrain(d2,.58)
    edgegrain(d,.46)
    if rob:
        tape(Y-176-.17*x+5*np.sin(.04*X),17)
        tape(Y-146+.14*x+7*np.sin(.028*X),16)
        tape(Y-193+.016*x+7*np.sin(.02*X),14)
    for i in range(4):
        lit(-26*bell(Y-240,26)*bell(abs(x)-(i+1)*49,10))
    lit(-18*bell(Y-238,8)-20*bell(Y,12))
    save()
    for num in range(2):
        init(430+num*188,shift+254,178,252,hide,1.17)
        x=X-88.5
        y=Y+6*np.cos(x*.07+num)
        d=abs(x)-26-np.sin(y*.052)*4
        lit((12*cross(X*.94,Y*.63)-6)*mask(d)*mask(y-147))
        leather(d,Y)
        lit(7*o+2*n)
        if rob:
            d=y-(74 if num else 85)
            put(hand,mask(-d))
            lit((4*g+4*n+3*o+3*b)*mask(-d))
            for j in (110,118,173,179):
                q=Y-j+2*np.sin(.1*x+j)+.1*x
                lit((-25*bell(q,1.6)+16*bell(q-3,2))*bell(x,25))
            nail=box(67,193,42,44,14)
            put((196,148,118),mask(nail,.94)*.78)
            lit(18*bell(Y-230,3)*mask(nail))
            lit(22*bell(X-82,6)*mask(nail))
            lit(-46*bell(nail,2))
            edgegrain(d,.5)
            leather(d+4,X)
            lit(-40*bell(d-1,4))
            if not num:tape(y-44,17)
        else:
            k=y-151+6*np.cos(x*.135)
            leather(k,X)
            lit(sat(.45+.34*g+.28*n+.35*o+.24*b+.13*l)*mask(-k,54)*59,(1,.73,.44))
            edgegrain(d,.5)
            edgegrain(k,.48)
            for j in (79,89,95,132,182):
                k=Y-j+2*np.sin(x*.08+.1*j)
                lit(-19*bell(k,2)+14*bell(k-4,2))
        lit(22*np.cos(x/88*pi)-26*bell(abs(x)-48,13)-16*bell(Y,21)-14*bell(Y-252,6))
        save()
    init(851,shift+184,167,322,hand if rob else cloth,1)
    if rob:
        skin()
        # veins and fine hair on forearm
        for i in range(6):
            d=Y-i*63-9*np.sin(i+X*.067)-X*.42
            lit(bell(d,5)*9-bell(d-6,3)*9)
            lit(-bell(d,4)*8,(1,0,0))
        for i in range(150):
            a=random.randrange(166);b0=random.randrange(321)
            lit(-18*bell(seg(a,b0,a-8,b0+5),.53))
        d=X-105+np.cos(Y*.054)*3
        lit(-35*bell(d-2,4))
        put((105,31,19),mask(abs(d)-3))
        lit((22+13*np.sin(Y*1.3+d*.9))*bell(d+1,1))
        lit(-23*bell(X,13)-34*bell(X-155,9))
    else:
        lit(woven())
        for a in (8,56):
            leather(X-a,Y,False)
            stitches(X-a-4,Y,(114,123,139))
        lit(-16*bell(X-63,5))
        put((39,36,31),mask(abs(X-110)-38,.62))
        lit((8*g+5*m+4*b+4*o)*mask(abs(X-110)-38))
        for a in (72,148):
            edgegrain(X-a,.56)
            leather(X-a,Y,False)
        for a in (78,142):stitches(X-a,Y)
        lit(-26*bell(Y-161,42))
        for k in range(5):hole(oval(110,24+16*k,3))
    put((48,34,27) if rob else (31,31,33),mask(154-X)*0+mask(154-X,1))
    lit(16*np.cos(Y*.0195-3.5))
    save()
    init(851,shift+6,167,168,(56,49,40))
    x=X-83;y=Y-83;r=np.hypot(x,y)
    if not rob:
        t=np.arctan2(y,x)
        for a in (80,75,68,63):
            lit(bell(r-a,1.7)*(54+47*np.cos(t*2+.8)+21*np.sin(t*7)))
            lit(-22*bell(r-a+2,1.6))
        put((190,172,139),mask(r-60))
        lit((g*5+n*3+o*4+b*4-48*bell(r-59,7))*mask(r-60))
        for i in range(60):
            length=14 if i%5==0 else 5
            a=i*pi/30
            put((43,34,25),mask(seg(56*cos(a)+83,56*sin(a)+83,(56-length)*cos(a)+83,(56-length)*sin(a)+83,2 if length>10 else .75)))
        for a,ll,width in [(3.99,36,3),(5.76,48,2)]:
            put((31,31,31),mask(seg(83,83,83+cos(a)*ll,83+sin(a)*ll,width)))
        put((146,47,22),mask(seg(86,66,74,134,1)))
        pin(83,83,6,False)
        lit(25*bell(x-y-12,37)*mask(r-62))
    else:
        # braided red cord trim
        put((115,32,20),1)
        lit(12*g+7*n+10*o+23*np.sin(.82*X+.36*Y)+18*np.cos(Y*.075))
    save()
canvas.save('tmp/arms.jpg',quality=97,subsampling=0)
